# Roteiro de capturas manuais

As capturas abaixo só devem ser feitas durante execução real. Os ensaios automatizados não criaram capturas de tela nem provam reprodução perceptível.

## Demonstração sintética localhost

1. Na raiz do projeto, execute `python demo.py`. O script abre as GUIs de receptor e emissor já configuradas para localhost, porta 5000, fonte sintética e 480p/15.
2. Na GUI do receptor, clique **Iniciar recepção**. Na GUI do emissor, clique **Iniciar transmissão**.
3. Capture as GUIs em execução e a janela ffplay com o padrão de teste. Confirme também ouvindo o tom de áudio e registre essa confirmação; a imagem não comprova áudio.
4. Clique **Interromper** nos dois aplicativos. Capture o estado parado; inicie novamente e confirme que o fluxo retoma.
5. Para 720p/30 e 1080p/30, ajuste os controles na GUI e repita. Anote engasgos, erros e temperatura/carga percebidos, sem tratá-los como métricas quantitativas.

## Evidência automatizada

Execute `python -m unittest discover -s tests -v` e capture a saída com o teste de decodificação AAC/H.264 aprovado. Para desempenho, execute `python tests/benchmark_streaming.py`; a evidência estruturada já fica em `evidencias/metricas.csv` e logs FFmpeg em `evidencias/logs/`.

## Dois computadores físicos

1. Registre sistema operacional e IP privado de cada computador.
2. No receptor, execute `python receptor.py`, escolha a porta e inicie recepção.
3. Libere temporariamente essa porta UDP no firewall do receptor, em perfil de rede privada.
4. No emissor, execute `python emissor.py --destino IP_DO_RECEPTOR --porta 5000 --fonte sintetica --resolucao 480p --fps 15 --bitrate 1200`.
5. Confirme visual e auditivamente a recepção; registre configuração e falhas. Remova a regra temporária de firewall depois.

Salve imagens PNG em `evidencias/` com perfil/data no nome. Relacione cada captura ao RF correspondente em `RESULTADOS.md`. Não apresente resultados localhost como teste de dois computadores.
