# Testes automatizados e seus limites

Execute os testes de regressão e a decodificação integrada:

```powershell
python -m unittest discover -s tests -v
```

`test_loopback_decode.py` inicia emissor FFmpeg sintético e um receptor FFmpeg. O UDP localhost é capturado pelo socket do harness e encaminhado sem alteração ao stdin binário do FFmpeg. O receptor demultiplexa MPEG-TS, identifica AAC/H.264, decodifica vídeo em framemd5 e áudio em PCM. A contagem de quadros e os bytes PCM são as verificações de decodificação efetiva.

Para três repetições de cada perfil e teste de interrupção/retomada:

```powershell
python -m pip install -r requirements.txt
python tests/benchmark_streaming.py
```

O script usa os perfis 480p/15, 720p/30 e 1080p/30 por 4 s de mídia; coleta frames/FPS, bytes de payload UDP, CPU e memória; guarda CSV e logs em `evidencias/`. O ensaio de retomada mantém o receptor aberto, interrompe o emissor por 0,75 s e inicia um novo processo emissor.

Limites: o harness confirma transporte UDP localhost e decodificação no FFmpeg por pipe relay. A entrada UDP direta do FFmpeg no teste isolado não foi reproduzível; em uma execução manual separada, a GUI ffplay exibiu vídeo pela porta UDP, mas isso não mede seu desempenho. Audição, captura real, dois hosts físicos, latência ponta a ponta e perda/jitter requerem os passos em `ROTEIRO_PRINTS.md`.
