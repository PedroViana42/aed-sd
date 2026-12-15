# Explicação técnica

O emissor cria uma fonte de vídeo e outra de áudio e as entrega ao FFmpeg. O encoder H.264 comprime quadros; AAC comprime áudio. O muxer MPEG-TS intercala os dois fluxos em pacotes de transporte e o protocolo UDP os entrega sem estabelecer conexão. O receptor escuta a porta, separa os fluxos, decodifica e reproduz.

UDP reduz a sobrecarga e evita bloqueio por retransmissão, mas datagramas perdidos não são recuperados. MPEG-TS preserva timestamps (PTS/DTS) das trilhas para que o demuxer entregue a linha temporal ao player. O ffplay usa áudio como relógio mestre por padrão; ajusta a apresentação do vídeo contra esse relógio e pode descartar quadros atrasados. Esse mecanismo explica como a sincronização é tratada, mas a reprodução deste projeto ainda não foi conferida perceptivelmente. Ver a [documentação oficial do FFplay](https://www.ffmpeg.org/ffplay.html). Sem RTCP, o protótipo não informa perdas/jitter de RTP nem sincroniza os relógios das máquinas.

O encoder configurado em 1200 kb/s não assegura tráfego de rede de exatamente 1200 kb/s: há áudio e overhead MPEG-TS, e taxa variável/complexidade do conteúdo pode alterar o valor. Neste ensaio, o valor efetivo é o payload UDP recebido por segundo, sem cabeçalhos IP/UDP/Ethernet.

O harness de validação recebe UDP num socket local e encaminha os bytes sem alteração ao FFmpeg por pipe. A saída `framemd5` comprova quadros de vídeo decodificados; o tamanho PCM comprova áudio AAC decodificado. Isso é diferente de visualizar/ouvir no ffplay e diferente de dois computadores físicos.

Para arguição, explique cada processo como independente, a porta UDP compartilhada, o encapsulamento MPEG-TS, a diferença entre taxa configurada e observada, e os limites do ensaio localhost. Consulte o código em `streaming.py`.
