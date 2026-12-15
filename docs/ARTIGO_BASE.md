# Protótipo de transmissão audiovisual em tempo real por UDP

**Pedro Augusto Bandeira Viana — PUC Goiás — CMP1896 — 2026/2**

> Rascunho técnico com resultados medidos do protótipo atual. Para submissão, aplicar template IEEE ou SBC e manter até seis páginas. Não apresentar o teste com relay como reprodução perceptível nem como teste entre hosts.

## Resumo

Este trabalho implementa um emissor e um receptor independentes para transmissão audiovisual por rede IP. O vídeo é codificado em H.264, o áudio em AAC, e ambos são multiplexados em MPEG-TS enviado por UDP. Em três repetições por perfil, um harness em localhost recebeu datagramas UDP e encaminhou os bytes a um processo FFmpeg, que identificou e decodificou as duas trilhas. Foram decodificados 60 quadros a 15 FPS em 480p e 120 quadros a 30 FPS em 720p e 1080p por ensaio de quatro segundos. O procedimento valida transporte no loopback e decodificação, mas não valida reprodução perceptível via ffplay nem operação entre computadores físicos.

**Palavras-chave:** sistemas distribuídos; vídeo em tempo real; MPEG-TS; UDP; FFmpeg.

## 1. Introdução

Transmissão audiovisual em tempo real requer captura, codificação, transporte e reprodução com atraso limitado. O objetivo deste protótipo didático é implementar os papéis de emissor e receptor como programas separados, expondo configuração de destino, porta, resolução e taxa de quadros. Para reduzir dependências, o sistema usa processos FFmpeg/FFplay e GUI Tkinter. A avaliação nesta versão concentra-se em fontes sintéticas e decodificação automatizada em localhost.

## 2. Arquitetura e implementação

No emissor, `testsrc2`/`sine` ou DirectShow fornecem vídeo/áudio. FFmpeg codifica vídeo H.264 com libx264 e áudio AAC e os multiplexa em MPEG-TS. O contêiner segue por uma porta UDP. O receptor da aplicação inicia ffplay, que demultiplexa, decodifica e envia vídeo/áudio às saídas locais. Não são utilizados GStreamer, RTP, RTCP, banco de dados, contêineres ou serviços externos.

MPEG-TS transporta timestamps PTS/DTS das trilhas. O FFplay usa áudio como relógio mestre por padrão e agenda a apresentação do vídeo em relação a esse relógio [1]. Essa explicação descreve o mecanismo disponível no player; sincronização perceptível no protótipo não foi medida.

Para a avaliação automatizada, o emissor envia datagramas ao loopback. Um socket UDP do harness captura o payload e o encaminha sem alteração ao stdin de FFmpeg. O processo identifica H.264/AAC, escreve quadros de vídeo no muxer framemd5 e decodifica áudio PCM. Tentativas iniciais de automatizar um receptor FFmpeg diretamente no socket UDP não foram reprodutíveis, por isso os ensaios quantitativos usam relay. Em uma demonstração manual separada, a GUI ffplay exibiu vídeo usando a entrada UDP direta; o harness não inicia nem mede esse player.

## 3. Metodologia

Ambiente: Windows 10.0.26300, Python 3.10.11, FFmpeg 7.0.2, processador AMD Ryzen 5 5600 (6 núcleos/12 processadores lógicos). Fonte sintética em todos os ensaios; o tom foi atenuado com `volume=0.8`. Bitrate de vídeo configurado em 1200 kb/s, H.264 ultrafast/zerolatency e AAC 96 kb/s. Foram realizadas três repetições de quatro segundos por perfil: 854×480/15 FPS, 1280×720/30 FPS e 1920×1080/30 FPS.

Frames/FPS foram contados a partir da saída framemd5 do decodificador. AAC foi confirmado por identificação da trilha, mapeamento do decoder nativo e bytes PCM produzidos. Bitrate efetivo corresponde aos bytes recebidos no socket UDP por tempo efetivo de emissão; exclui cabeçalhos UDP/IP/Ethernet. CPU é tempo total de CPU do emissor e receptor FFmpeg dividido pelo tempo de ensaio, como porcentagem de um núcleo lógico. Memória é o pico amostrado da soma de working sets FFmpeg; o relay Python não entra nessas duas medidas. A latência ponta a ponta, perda/jitter e sincronismo perceptível não foram medidos.

## 4. Resultados e discussão

| Perfil | Quadros em cada repetição | FPS decodificado | Payload UDP médio | CPU média; faixa | Memória pico média |
|---|---|---:|---:|---:|---:|
| 480p/15 | 60, 60, 60 | 15 | 1632,6 kb/s | 14,1%; 6,6–22,1% | 55,9 MB |
| 720p/30 | 120, 120, 120 | 30 | 1628,0 kb/s | 27,9%; 6,7–49,6% | 78,2 MB |
| 1080p/30 | 120, 120, 120 | 30 | 1629,6 kb/s | 49,3%; 22,9–98,0% | 101,3 MB |

Os codecs foram identificados e decodificados nas nove execuções. A taxa de payload é maior que o alvo de vídeo de 1200 kb/s porque inclui AAC e encapsulamento MPEG-TS. A variação da CPU, particularmente a 1080p, indica que estas execuções curtas não estabelecem uma carga estável. Em ensaio adicional, dois segmentos de dois segundos, separados por pausa de 0,75 s, geraram 318 datagramas em cada segmento e 60 quadros decodificados pelo receptor que permaneceu ativo.

Os resultados de tabela medem decodificação automatizada a partir do payload recebido por UDP localhost, não sincronismo A/V percebido. Em uma demonstração manual separada, foi observada imagem no ffplay; o áudio audível não foi confirmado nem cronometrado. Não foi realizada comunicação entre dois computadores. Os dados completos e logs estão em `evidencias/`.

## 5. Conclusão

O protótipo gerou e transportou fluxos sintéticos H.264/AAC em MPEG-TS sobre UDP e decodificou ambos os codecs em três resoluções no host ensaiado. Permanecem necessárias a verificação manual de reprodução no ffplay, a captura real de dispositivos, a comunicação entre máquinas e a medição de latência, perda e jitter. Esses passos são necessários antes de afirmar qualidade audiovisual ou viabilidade de uso em LAN.

## Referências

[1] FFmpeg Project, “FFplay Documentation,” opções `-sync` e `-framedrop`. [Online]. Disponível: https://www.ffmpeg.org/ffplay.html. Acesso em: 14 dez. 2026.

[2] FFmpeg Project, “FFmpeg Formats Documentation,” muxer/demuxer MPEG-TS e opções de timestamps. [Online]. Disponível: https://ffmpeg.org/ffmpeg-formats.html. Acesso em: 14 dez. 2026.
