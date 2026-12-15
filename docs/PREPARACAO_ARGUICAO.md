# Preparação para arguição técnica

- **Quais são as partes distribuídas?** O emissor captura/gera, codifica e envia. O receptor recebe, demultiplexa, decodifica e reproduz. São processos independentes que se comunicam por UDP na rede IP.
- **Qual formato e codecs?** Vídeo H.264 via libx264 e áudio AAC são multiplexados em MPEG-TS na mesma porta UDP.
- **Por que UDP?** Baixa sobrecarga e sem retransmissão bloqueante; datagramas perdidos não são recuperados pela aplicação.
- **O que o teste automático comprova?** Um socket de localhost recebeu datagramas gerados pelo emissor; um processo FFmpeg demultiplexou e decodificou H.264 em quadros framemd5 e AAC em PCM. Um relay encaminha os bytes ao stdin do decodificador para contornar a falta de reprodução reprodutível com entrada UDP direta do FFmpeg neste Windows.
- **O teste comprova a GUI?** Não. Não demonstra a janela/saída de áudio do ffplay, nem o receptor ffplay ligado diretamente ao UDP. Essa confirmação exige a demonstração manual.
- **Como o ffplay tenta sincronizar áudio e vídeo?** O MPEG-TS preserva PTS/DTS nas trilhas. O ffplay usa áudio como relógio mestre por padrão e agenda vídeo em relação a esse relógio, podendo descartar quadros atrasados. Isso explica o mecanismo; precisão não foi medida neste projeto.
- **O que representa o bitrate?** Os 1200 kb/s são alvo apenas do encoder de vídeo. O CSV mede bytes UDP recebidos por segundo, que também contêm áudio e overhead do MPEG-TS, mas excluem cabeçalhos de rede.
- **Quais resultados de desempenho?** Três repetições por perfil: 60 quadros a 15 FPS para 480p; 120 a 30 FPS para 720p e 1080p. CPU e memória aparecem em CSV com método descrito em `RESULTADOS.md`; CPU variou bastante entre repetições.
- **O que ainda não se sabe?** Latência ponta a ponta, perda/jitter controlados, reprodução percebida, captura real e funcionamento entre computadores.
- **Por que não GStreamer, RTP/RTCP?** O ambiente disponível tem FFmpeg. A implementação escolhida é FFmpeg + MPEG-TS/UDP; não há RTP/RTCP nessa arquitetura.
