# Diagnóstico do ambiente

Levantamento realizado em 14/12/2026 neste computador Windows.

| Item | Resultado observado |
|---|---|
| Sistema operacional | Windows 10.0.26300 (PowerShell 7.6.9) |
| Python | 3.10.11 |
| Tkinter | Disponível, versão Tcl/Tk 8.6 |
| PyGObject (`gi`) | Ausente |
| GStreamer (`gst-inspect`, `gst-launch`) | Não localizado no PATH; plugins não verificáveis |
| FFmpeg / ffplay | FFmpeg 7.0.2 full build; `libx264`, `libopus`, AAC e ffplay disponíveis |
| CPU | AMD Ryzen 5 5600, 6 núcleos e 12 processadores lógicos |
| Captura DirectShow | ffmpeg lista Iriun Webcam e microfones USB Audio Device e Iriun Webcam |
| Git | 2.49.0 |
| Wireshark/tshark/tcpdump | Não localizados no PATH |

Não foi aberto fluxo real da câmera ou microfone. A listagem do DirectShow apenas demonstra que o FFmpeg os enumera, não que a captura foi validada. Nenhuma configuração global foi alterada. Não é necessário sudo no Windows.

## Decisão decorrente

Como GStreamer e bindings não estão instalados, o protótipo usa FFmpeg já disponível. Uma implementação GStreamer exigiria instalação e validação adicional no ambiente do aluno. Verifique `ffmpeg -version`, `ffmpeg -encoders` e `ffmpeg -list_devices true -f dshow -i dummy` em outra máquina antes da demonstração.
