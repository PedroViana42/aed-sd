# Arquitetura

## Estrutura e responsabilidades

`emissor.py` valida parâmetros, monta e supervisiona o processo FFmpeg e oferece CLI/Tkinter. `receptor.py` inicia/paralisa ffplay para receber e reproduzir. `streaming.py` concentra validação e construção de argumentos como listas (sem shell), evitando interpolação em shell. O processo externo mantém a interface responsiva; a interface agenda a leitura do processo e encerra com timeout.

```mermaid
flowchart LR
  subgraph Emissor
    C[Webcam ou testsrc2] --> E[FFmpeg: H.264]
    A[Microfone ou sine] --> E
    E --> M[Mux MPEG-TS]
  end
  M -->|UDP: porta configurada| N[Rede IP]
  N --> R[ffplay: demux e decodificação]
  R --> V[Janela de vídeo]
  R --> S[Saída de áudio]
```

```mermaid
sequenceDiagram
  actor U as Operador
  participant G as GUI emissor
  participant F as FFmpeg
  participant UDP as Rede UDP
  participant P as ffplay receptor
  U->>P: Inicia recepção na porta
  U->>G: Inicia transmissão com IP/porta
  G->>F: Cria processo com parâmetros validados
  F->>UDP: Envia MPEG-TS (H.264 + AAC)
  UDP->>P: Entrega datagramas
  P-->>U: Reproduz áudio e vídeo
  U->>G: Interrompe
  G->>F: terminate; timeout; kill se necessário
```

## Fluxo, portas e protocolos

Captura real usa DirectShow no Windows; modo sintético usa `testsrc2` e `sine`. H.264 `libx264` em preset ultrafast/zerolatency e AAC 96 kb/s são multiplexados em MPEG-TS, enviado por UDP ao endereço/porta escolhidos (padrão 5000). A mesma porta carrega ambos os fluxos. O receptor faz demux, decodifica e envia áudio/vídeo aos dispositivos locais. Em outro sistema operacional, a fonte real requer adaptação do backend de captura.

## Buffers, jitter e sincronização

UDP não retransmite datagramas perdidos. Filas pequenas reduzem atraso, mas podem aumentar descarte sob jitter; filas maiores suavizam variações à custa de latência. O ffplay usa probing padrão para detectar as trilhas de áudio e vídeo e inicia com `-volume 30`; a fila UDP de recepção permanece configurada para tolerar variações curtas.

O muxer MPEG-TS transporta os timestamps de apresentação/decodificação (PTS/DTS) associados às trilhas de áudio e vídeo. O demuxer do FFmpeg recupera as trilhas e seus tempos. No ffplay, o relógio mestre padrão é o de áudio; o relógio mestre orienta a sincronização A/V, e o player pode descartar quadros de vídeo atrasados quando áudio é mestre. Esse é o mecanismo previsto pelo player, não uma garantia de sincronização precisa. [Documentação do FFplay](https://www.ffmpeg.org/ffplay.html) descreve o relógio mestre e a opção de descarte de quadros; [documentação dos formatos FFmpeg](https://ffmpeg.org/ffmpeg-formats.html) descreve as opções de timestamps do MPEG-TS.

O teste automatizado valida decodificação de ambas as trilhas, mas encaminha o datagrama pelo relay e não reproduz no ffplay. Assim, ele não mede sincronismo percebido. Não há RTCP, feedback de perda ou sincronização dos relógios dos hosts; a precisão A/V da aplicação só pode ser confirmada após reprodução visual/sonora manual e medição apropriada.

## Decisões e limitações

O ambiente tinha FFmpeg e não GStreamer/PyGObject. Foi escolhida a ferramenta já instalada, usando MPEG-TS/UDP para manter áudio e vídeo juntos num fluxo simples e reproduzível. Isso diverge da preferência por RTP/RTCP, H.264/Opus: áudio é AAC e não há RTCP. RTP separado para cada mídia teria exigido negociação e sincronização adicional. A reprodução abre janela ffplay externa. A escolha de dispositivo real é atualmente padrão e deve ser adaptada se o nome local diferir. Não há descoberta de dispositivos na GUI, TLS, criptografia, autenticação, congestion control ou suporte a internet pública.
