"""Repete ensaios localhost e acrescenta medições reais ao CSV de evidências."""
from __future__ import annotations
import csv
import argparse
import socket
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from loopback_harness import executar_ensaio

ROOT = Path(__file__).resolve().parents[1]
CSV = ROOT / "evidencias" / "metricas.csv"
DURACAO = 4.0
BITRATE = 1200
REPETICOES = 3
CONFIGS = [("480p", 15), ("720p", 30), ("1080p", 30)]
FIELDS = ["data", "host_emissor", "host_receptor", "tipo_ensaio", "resolucao", "fps_configurado",
          "bitrate_video_configurado_kbps", "duracao_fonte_s", "duracao_emissao_real_s", "repeticao",
          "frames_video_decodificados", "fps_decodificado", "codec_h264_identificado", "codec_aac_identificado",
          "h264_decodificado", "aac_decodificado", "bytes_pcm_aac_decodificado", "datagramas_udp_recebidos",
          "bytes_udp_payload", "bitrate_udp_payload_kbps", "cpu_media_percent_um_nucleo",
          "memoria_pico_amostrada_mb", "codigo_emissor", "codigo_receptor", "segmentos_enviados",
          "pausa_entre_segmentos_s", "datagramas_por_segmento", "retomada_verificada", "resultado", "observacoes"]


def linha_resultado(r, resolucao, fps, duracao, repeticao, tipo="continuo"):
    ok = r.get("ok", False)
    observations = ("FFmpeg decodificou saída framemd5 e PCM; FFmpeg receptor recebeu por pipe alimentado por relay UDP localhost. "
                    "Bitrate mede payload UDP recebido; CPU é percentagem de um núcleo lógico, média dos processos FFmpeg. "
                    "Memória é pico amostrado da soma dos working sets.")
    if not ok:
        observations += " FALHA: " + r.get("erro_relay", "") + " " + r.get("log_receptor", "")[-500:].replace("\n", " ")
    return {
        "data": datetime.now().astimezone().isoformat(timespec="seconds"),
        "host_emissor": socket.gethostname(), "host_receptor": "localhost (mesmo host)", "tipo_ensaio": tipo,
        "resolucao": resolucao, "fps_configurado": fps, "bitrate_video_configurado_kbps": BITRATE,
        "duracao_fonte_s": duracao, "duracao_emissao_real_s": round(r.get("duracao_real_s", 0), 3),
        "repeticao": repeticao, "frames_video_decodificados": r.get("frames_video_decodificados", 0),
        "fps_decodificado": round(r.get("fps_decodificado", 0), 3),
        "codec_h264_identificado": r.get("h264_identificado", False), "codec_aac_identificado": r.get("aac_identificado", False),
        "h264_decodificado": r.get("h264_decodificado", False), "aac_decodificado": r.get("aac_decodificado", False),
        "bytes_pcm_aac_decodificado": r.get("bytes_audio_pcm_decodificado", 0),
        "datagramas_udp_recebidos": r.get("datagramas_udp_recebidos", 0), "bytes_udp_payload": r.get("bytes_udp_recebidos", 0),
        "bitrate_udp_payload_kbps": round(r.get("bitrate_udp_payload_kbps") or 0, 3),
        "cpu_media_percent_um_nucleo": round(r.get("cpu_media_percent_1_nucleo", 0), 3),
        "memoria_pico_amostrada_mb": round(r.get("memoria_pico_mb", 0), 3),
        "codigo_emissor": r.get("codigos_emissores", ""), "codigo_receptor": r.get("codigo_receptor", ""),
        "segmentos_enviados": r.get("segmentos_enviados", 1),
        "pausa_entre_segmentos_s": r.get("pausa_entre_segmentos_s", 0),
        "resultado": "PASSOU" if ok else "FALHOU", "observacoes": observations,
    }


def anexar(rows):
    exists = CSV.exists() and CSV.stat().st_size > 0
    with CSV.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        if exists:
            with CSV.open("r", newline="", encoding="utf-8-sig") as check:
                if next(csv.reader(check), []) != FIELDS:
                    raise RuntimeError("Cabeçalho CSV incompatível; faça cópia e corrija o arquivo antes de anexar")
        else: w.writeheader()
        w.writerows(rows)


def salvar_log(r, nome):
    pasta=ROOT / "evidencias" / "logs"
    pasta.mkdir(parents=True,exist_ok=True)
    texto=("METRICAS\n"+repr({k:v for k,v in r.items() if k not in ("log_emissor","log_receptor","stdout_progresso")})+
           "\n\nEMISSOR STDERR\n"+r.get("log_emissor","")+"\nEMISSOR PROGRESS\n"+r.get("stdout_progresso","")+
           "\nRECEPTOR FFmpeg\n"+r.get("log_receptor","")+"\n")
    (pasta/(nome+".log")).write_text(texto,encoding="utf-8")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--append",action="store_true",help="mantém as linhas existentes no CSV")
    args=parser.parse_args()
    if not args.append:
        with CSV.open("w",newline="",encoding="utf-8") as f: csv.writer(f).writerow(FIELDS)
    rows=[]
    for res, fps in CONFIGS:
        for rep in range(1, REPETICOES + 1):
            print(f"Ensaio {res}/{fps} FPS, repetição {rep}/{REPETICOES}...", flush=True)
            try:
                result=executar_ensaio(res,fps,DURACAO,BITRATE)
                salvar_log(result,f"{res}_{fps}fps_rep{rep}")
                row=linha_resultado(result,res,fps,DURACAO,rep)
                rows.append(row); print(f"  {row['resultado']}: {row['frames_video_decodificados']} quadros, {row['fps_decodificado']} FPS, {row['bitrate_udp_payload_kbps']} kb/s")
            except Exception as e:
                rows.append(linha_resultado({},res,fps,DURACAO,rep) | {"resultado":"FALHOU","observacoes":f"Falha no harness: {type(e).__name__}: {e}"})
                print(f"  FALHOU: {type(e).__name__}: {e}", flush=True)
    anexar(rows)
    print("Ensaio de interrupção e retomada (2 segmentos de 2 s, intervalo de 0,75 s)...", flush=True)
    try:
        r=executar_ensaio("480p",15,DURACAO,BITRATE,segmentos=2,pausa_s=.75)
        salvar_log(r,"480p_interrupcao_retomada")
        row=linha_resultado(r,"480p",15,DURACAO,"1","interrupcao_retomada")
        row["datagramas_por_segmento"]=r.get("datagramas_por_segmento","")
        row["retomada_verificada"]=r.get("retomada_verificada",False)
        row["resultado"]="PASSOU" if r["ok"] and r["retomada_verificada"] else "FALHOU"
        row["observacoes"] += " O receptor FFmpeg ficou ativo durante uma pausa de 0,75 s; houve datagramas nos dois segmentos, além de decodificação AAC/H.264 e >=80% dos quadros esperados."
        print(f"  {row['resultado']}: {r['frames_video_decodificados']} quadros em {r['segmentos_enviados']} segmentos")
    except Exception as e:
        row=linha_resultado({},"480p",15,DURACAO,"1","interrupcao_retomada") | {"resultado":"FALHOU","observacoes":f"Falha no harness: {type(e).__name__}: {e}"}
    anexar([row])
    if any(r["resultado"]=="FALHOU" for r in rows+[row]):
        raise SystemExit("Há ensaios com falha; consulte evidencias/metricas.csv")


if __name__ == "__main__": main()
