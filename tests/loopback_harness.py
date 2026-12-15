"""Ensaio FFmpeg -> UDP localhost -> FFmpeg, com decodificação dos dois fluxos."""
from __future__ import annotations

import re
import socket
import subprocess
import threading
import tempfile
import time
from pathlib import Path

import psutil

from streaming import comando_emissor, ffmpeg_bin


def porta_livre() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _kill_wait(proc: subprocess.Popen, timeout: float = 3) -> None:
    if proc.poll() is None:
        proc.kill()
    try:
        proc.wait(timeout=timeout)
    except subprocess.TimeoutExpired:
        pass


def executar_ensaio(resolucao: str, fps: int, duracao_s: float = 3.0,
                    bitrate_kbps: int = 1200, segmentos: int = 1,
                    pausa_s: float = .75) -> dict:
    """Executa uma amostra e retorna métricas mais logs de diagnóstico.

    CPU é % de um núcleo lógico (soma dos tempos CPU dos processos / tempo
    decorrido). Memória é o pico amostrado da soma dos working sets.
    """
    if segmentos < 1 or duracao_s <= 0:
        raise ValueError("segmentos e duracao_s devem ser positivos")
    port = porta_livre()
    with tempfile.TemporaryDirectory(prefix="aed-stream-") as temp:
        video_md5 = Path(temp) / "video.framemd5"
        audio_pcm = Path(temp) / "audio.s16le"
        # Receptor FFmpeg decodifica um pipe alimentado pelo socket UDP local.
        # O relay existe para tornar a leitura de UDP determinística no Windows.
        receptor_cmd = [ffmpeg_bin(), "-hide_banner", "-loglevel", "info", "-nostats",
                        "-f", "mpegts", "-i", "pipe:0", "-map", "0:v:0", "-c:v", "rawvideo", "-f", "framemd5", str(video_md5),
                        "-map", "0:a:0", "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "1",
                        "-f", "s16le", str(audio_pcm)]
        receptor = subprocess.Popen(receptor_cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL,
                                    stderr=subprocess.PIPE)
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.bind(("127.0.0.1", port)); sock.settimeout(.1)
        stop_relay = threading.Event(); relay_stats = {"packets": 0, "bytes": 0, "error": ""}
        def relay_udp_to_ffmpeg():
            try:
                while not stop_relay.is_set():
                    try: data, _ = sock.recvfrom(65536)
                    except socket.timeout: continue
                    if not data: continue
                    receptor.stdin.write(data); receptor.stdin.flush()
                    relay_stats["packets"] += 1; relay_stats["bytes"] += len(data)
            except (OSError, ValueError, BrokenPipeError) as exc:
                relay_stats["error"] = str(exc)
        relay = threading.Thread(target=relay_udp_to_ffmpeg, daemon=True)
        relay.start()
        rp = psutil.Process(receptor.pid)
        cpu_inicial = {}; cpu_final = {}; pico_rss = 0; senders = []; ps_procs = [rp]; outs = []; errs = []; segment_packets = []
        try:
            t = rp.cpu_times(); cpu_inicial[rp.pid] = t.user + t.system
        except (psutil.Error, OSError): cpu_inicial[rp.pid] = 0.0
        inicio = time.perf_counter(); tempo_emissao = 0.0
        try:
            for seg in range(segmentos):
                packets_before = relay_stats["packets"]
                emissor_cmd = comando_emissor("127.0.0.1", str(port), "sintetica", resolucao, fps, bitrate_kbps)
                output = emissor_cmd.index("-f", emissor_cmd.index("-c:a"))
                emissor_cmd[output:output] = ["-t", str(duracao_s / segmentos), "-progress", "pipe:1", "-nostats"]
                emissor = subprocess.Popen(emissor_cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                           stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace")
                senders.append(emissor)
                ep = psutil.Process(emissor.pid)
                ps_procs.append(ep)
                try:
                    t = ep.cpu_times(); cpu_inicial[ep.pid] = t.user + t.system
                except (psutil.Error, OSError): cpu_inicial[ep.pid] = 0.0
                start_seg = time.perf_counter()
                while emissor.poll() is None:
                    rss = 0
                    for proc in (ep, rp):
                        try:
                            rss += proc.memory_info().rss
                            t = proc.cpu_times(); cpu_final[proc.pid] = t.user + t.system
                        except (psutil.Error, OSError): pass
                    pico_rss = max(pico_rss, rss)
                    if time.perf_counter() - inicio > duracao_s + segmentos * pausa_s + 20:
                        raise TimeoutError("emissor excedeu o timeout do ensaio")
                    time.sleep(.1)
                tempo_emissao += time.perf_counter() - start_seg
                out, err_emissor = emissor.communicate(timeout=3)
                outs.append(out); errs.append(err_emissor)
                segment_packets.append(relay_stats["packets"] - packets_before)
                if emissor.returncode != 0:
                    break
                if seg + 1 < segmentos: time.sleep(pausa_s)
            time.sleep(.2)
            try:
                t = rp.cpu_times(); cpu_final[rp.pid] = t.user + t.system
                pico_rss = max(pico_rss, rp.memory_info().rss + sum(ep.memory_info().rss for ep in ps_procs[1:] if ep.is_running()))
            except (psutil.Error, OSError): pass
            stop_relay.set(); relay.join(timeout=2); sock.close()
            receptor.stdin.close()
            try: receptor.wait(timeout=15)
            except subprocess.TimeoutExpired: _kill_wait(receptor)
            err_receptor = receptor.stderr.read().decode("utf-8", errors="replace")
            receptor.stderr.close()
        except Exception:
            for proc in senders: _kill_wait(proc)
            _kill_wait(receptor); stop_relay.set(); sock.close(); relay.join(timeout=1)
            raise
        md5_lines = video_md5.read_text(encoding="utf-8", errors="replace").splitlines() if video_md5.exists() else []
        video_frames = [line for line in md5_lines if line and not line.startswith("#")]
        audio_bytes = audio_pcm.stat().st_size if audio_pcm.exists() else 0
    elapsed = max(time.perf_counter() - inicio, .001)
    for pid, base in cpu_inicial.items():
        cpu_final.setdefault(pid, base)
    cpu_s = sum(max(0.0, cpu_final.get(pid, base) - base) for pid, base in cpu_inicial.items())
    video_decoded = bool(re.search(r"Stream #\d+:\d+ -> #\d+:\d+ \(h264 \(native\)", err_receptor)) and bool(video_frames)
    audio_decoded = bool(re.search(r"Stream #\d+:\d+ -> #\d+:\d+ \(aac \(native\)", err_receptor)) and audio_bytes > 0
    out = "".join(outs); err_emissor = "".join(errs)
    sizes = re.findall(r"(?m)^total_size=(\d+)\s*$", out)
    total_bytes = max(map(int, sizes), default=0)
    codec_video = bool(re.search(r"Video: h264", err_receptor, re.I))
    codec_audio = bool(re.search(r"Audio: aac", err_receptor, re.I))
    video_decoded = bool(re.search(r"Stream #\d+:\d+ -> #\d+:\d+ \(h264 \(native\)", err_receptor)) and bool(video_frames)
    audio_decoded = bool(re.search(r"Stream #\d+:\d+ -> #\d+:\d+ \(aac \(native\)", err_receptor)) and audio_bytes > 0
    return {
        "porta": port, "duracao_real_s": elapsed,
        "frames_video_decodificados": len(video_frames),
        "fps_decodificado": len(video_frames) / duracao_s,
        "bytes_audio_pcm_decodificado": audio_bytes,
        "h264_identificado": codec_video, "aac_identificado": codec_audio,
        "h264_decodificado": video_decoded, "aac_decodificado": audio_decoded,
        "bytes_mpegts_emissor": total_bytes,
        "datagramas_udp_recebidos": relay_stats["packets"],
        "bytes_udp_recebidos": relay_stats["bytes"],
        "bitrate_udp_payload_kbps": (relay_stats["bytes"] * 8 / max(tempo_emissao, .001) / 1000) if relay_stats["bytes"] else None,
        "erro_relay": relay_stats["error"],
        "cpu_media_percent_1_nucleo": cpu_s / elapsed * 100,
        "memoria_pico_mb": pico_rss / (1024 * 1024),
        "codigo_emissor": senders[-1].returncode if senders else -1, "codigos_emissores": ";".join(str(p.returncode) for p in senders), "codigo_receptor": receptor.returncode,
        "log_emissor": err_emissor, "log_receptor": err_receptor,
        "stdout_progresso": out,
        "segmentos_enviados": len(senders), "pausa_entre_segmentos_s": pausa_s if segmentos > 1 else 0,
        "datagramas_por_segmento": ";".join(map(str, segment_packets)),
        "retomada_verificada": segmentos == 1 or (len(segment_packets) == segmentos and all(n > 0 for n in segment_packets)
            and len(video_frames) >= fps * duracao_s * .8 and video_decoded and audio_decoded),
        "ok": bool(senders) and all(p.returncode == 0 for p in senders) and receptor.returncode == 0 and video_decoded and audio_decoded,
    }
