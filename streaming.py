"""Montagem e validação dos comandos FFmpeg do protótipo."""
from __future__ import annotations

import ipaddress
import shutil
import subprocess

RESOLUCOES = {"480p": (854, 480), "720p": (1280, 720), "1080p": (1920, 1080)}


def validar_porta(valor: str) -> int:
    try:
        porta = int(valor)
    except (TypeError, ValueError) as exc:
        raise ValueError("A porta deve ser um número inteiro.") from exc
    if not 1 <= porta <= 65535:
        raise ValueError("A porta deve estar entre 1 e 65535.")
    return porta


def validar_ip(valor: str) -> str:
    try:
        return str(ipaddress.ip_address(valor.strip()))
    except ValueError as exc:
        raise ValueError("Informe um endereço IPv4 ou IPv6 válido.") from exc


def ffmpeg_bin() -> str:
    caminho = shutil.which("ffmpeg")
    if not caminho:
        raise RuntimeError("FFmpeg não encontrado no PATH. Instale o FFmpeg e reinicie o programa.")
    return caminho


def comando_emissor(destino: str, porta: str, fonte: str = "sintetica",
                    resolucao: str = "480p", fps: int = 15, bitrate: int = 1200,
                    webcam: str = "Iriun Webcam", microfone: str = "Microfone (USB Audio Device)") -> list[str]:
    ip = validar_ip(destino)
    p = validar_porta(porta)
    if resolucao not in RESOLUCOES or fps not in (15, 24, 30, 60) or not 100 <= bitrate <= 20000:
        raise ValueError("Resolução, FPS ou bitrate fora dos valores aceitos.")
    w, h = RESOLUCOES[resolucao]
    args = [ffmpeg_bin(), "-hide_banner", "-loglevel", "warning", "-nostdin"]
    if fonte == "sintetica":
        args += ["-re", "-f", "lavfi", "-i", f"testsrc2=size={w}x{h}:rate={fps}",
                 "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=48000,volume=0.8"]
    elif fonte == "real":
        args += ["-f", "dshow", "-video_size", f"{w}x{h}", "-framerate", str(fps),
                 "-i", f"video={webcam}:audio={microfone}"]
    else:
        raise ValueError("Fonte deve ser 'sintetica' ou 'real'.")
    args += ["-map", "0:v:0", "-map", "1:a:0" if fonte == "sintetica" else "0:a:0",
             "-c:v", "libx264", "-preset", "ultrafast", "-tune", "zerolatency",
             "-pix_fmt", "yuv420p", "-b:v", f"{bitrate}k", "-g", str(fps * 2),
             "-c:a", "aac", "-b:a", "96k", "-ar", "48000", "-f", "mpegts",
             f"udp://{ip}:{p}?pkt_size=1316"]
    return args


def comando_receptor(porta: str, exibir: bool = True) -> list[str]:
    p = validar_porta(porta)
    exe = shutil.which("ffplay")
    if not exe:
        raise RuntimeError("ffplay não encontrado no PATH. Instale a distribuição completa do FFmpeg.")
    # Deixa o ffplay sondar o MPEG-TS para descobrir corretamente áudio e vídeo.
    args = [exe, "-hide_banner", "-loglevel", "warning", "-volume", "30",
            "-i", f"udp://0.0.0.0:{p}?fifo_size=1000000&overrun_nonfatal=1"]
    if not exibir:
        args += ["-nodisp", "-autoexit"]
    return args


def listar_dispositivos() -> str:
    exe = ffmpeg_bin()
    r = subprocess.run([exe, "-hide_banner", "-list_devices", "true", "-f", "dshow", "-i", "dummy"],
                       capture_output=True, text=True, timeout=10)
    return r.stderr
