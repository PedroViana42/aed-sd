# AED — Live Streaming

Protótipo didático de transmissão ao vivo entre dois computadores na mesma rede. Emissor e receptor são programas independentes; a mídia usa MPEG-TS sobre UDP, com vídeo H.264 e áudio AAC.

## Ambiente deste desenvolvimento

O diagnóstico foi registrado em [docs/AMBIENTE.md](docs/AMBIENTE.md). Neste computador há Python 3.10, Tkinter e FFmpeg 7.0.2, com `libx264`, `aac` e `ffplay`. GStreamer/PyGObject não estão disponíveis; para entregar um protótipo executável sem instalação global, o backend usa FFmpeg. A escolha e as limitações constam em [docs/ARQUITETURA.md](docs/ARQUITETURA.md).

## Requisitos

- Python 3.10 ou superior e Tkinter.
- FFmpeg completo no PATH (com `ffmpeg` e `ffplay`). A interface não usa pacotes Python de terceiros.
- `psutil` é necessário somente para o harness de CPU/memória: `python -m pip install -r requirements.txt`.
- A causa provável e o ajuste aplicado ao áudio estão em [docs/ALTERACOES_AUDIO.md](docs/ALTERACOES_AUDIO.md). A confirmação final de som audível é manual.
- Em rede, liberar a porta UDP escolhida no firewall do receptor. Não exponha a porta à internet.

## Executar

Abra dois terminais na pasta do projeto:

```powershell
python receptor.py
python emissor.py
```

No receptor, inicie a recepção na porta 5000. No emissor, use o IP do receptor, porta igual e fonte sintética para a primeira verificação. O vídeo e áudio são reproduzidos em uma janela separada do ffplay. Para teste em um computador, use `127.0.0.1`.

Demonstração local com uma única chamada: `python demo.py`. O script abre as duas GUIs já configuradas para fonte sintética em localhost; inicie primeiro a recepção, depois a transmissão.

CLI:

```powershell
python receptor.py --porta 5000
python emissor.py --destino 127.0.0.1 --porta 5000 --fonte sintetica --resolucao 480p --fps 15 --bitrate 1200
```

Parar com Ctrl+C no terminal ou pelo botão da interface. A fonte real usa os dispositivos DirectShow padrão identificados no diagnóstico. Caso seu nome seja diferente, edite os parâmetros `webcam` e `microfone` na chamada `comando_emissor` em `emissor.py`, usando a saída `ffmpeg -list_devices true -f dshow -i dummy`.

## Verificação e entrega acadêmica

`python -m unittest discover -s tests -v` testa validações e decodificação automatizada dos fluxos em localhost. Para as três repetições por resolução e a interrupção/retomada, execute `python tests/benchmark_streaming.py` (usa psutil, listado em `requirements.txt`). O harness recebe UDP num socket local e encaminha os bytes ao FFmpeg por pipe; tentativas de automatizar um receptor FFmpeg direto em UDP não foram reproduzíveis. A reprodução A/V perceptível no ffplay foi confirmada manualmente em localhost; as medições não avaliam buffering nem latência do player. A transmissão entre hosts físicos ainda requer ensaio próprio. Veja [docs/RESULTADOS.md](docs/RESULTADOS.md) e [docs/ROTEIRO_PRINTS.md](docs/ROTEIRO_PRINTS.md).

Demais documentos, critérios e procedimentos estão em `docs/`. [ARTIGO_BASE.md](docs/ARTIGO_BASE.md) contém um rascunho com os resultados medidos e precisa ser adaptado ao template acadêmico escolhido.

O pacote para revisão é `aed-live-streaming-review.zip`, na raiz do projeto.
