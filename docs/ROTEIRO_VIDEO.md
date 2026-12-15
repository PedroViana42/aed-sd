# Roteiro para demonstração (até 2 minutos)

1. (0:00–0:15) Apresente os dois programas independentes e o teste em localhost.
2. (0:15–0:35) Inicie `python demo.py`; mostre o receptor e o emissor, fonte sintética e porta UDP comum.
3. (0:35–1:05) Inicie a recepção e a transmissão. Mostre a janela ffplay e confirme separadamente que o áudio é audível.
4. (1:05–1:25) Interrompa e retome a transmissão; explique H.264/AAC multiplexados em MPEG-TS/UDP.
5. (1:25–1:50) Mostre a tabela de medições: decoder FFmpeg recebeu datagramas via harness e decodificou todas as resoluções. Distinga esse resultado da reprodução observada no ffplay.
6. (1:50–2:00) Declare os limites ainda pendentes: ensaio entre computadores físicos, latência ponta a ponta e perda/jitter.

Grave depois de concluir as etapas manuais de reprodução perceptível. Não narre medições automatizadas como se fossem reprodução ou teste de LAN.
