# Resultados experimentais

Ensaios repetidos após a correção de áudio, em 15/12/2026, no host Windows `DESKTOP-L28534J`, Python 3.10.11, FFmpeg 7.0.2. CPU identificada: AMD Ryzen 5 5600, 6 núcleos/12 processadores lógicos. Emissor e receptor estavam no mesmo computador; fonte sintética `testsrc2` + `sine` com ganho 0,8; H.264/libx264 ultrafast, AAC 96 kb/s; MPEG-TS/UDP; bitrate de vídeo configurado em 1200 kb/s. Cada perfil foi repetido três vezes com duração de mídia de 4 s.

## Como o receptor automatizado funciona

O emissor envia datagramas UDP ao loopback. Um socket receptor local encaminha os bytes sem alteração para a entrada padrão de um processo FFmpeg. Esse FFmpeg identifica H.264/AAC, decodifica vídeo em saída `framemd5` e áudio em PCM. A contagem das linhas de quadro e o tamanho PCM demonstram decodificação real dos dois codecs. Tentativas iniciais de executar FFmpeg diretamente como receptor UDP e gravar os resultados não foram reproduzíveis; o harness usa o relay para automatizar a decodificação. Separadamente, a janela ffplay da aplicação mostrou as barras de cor em uma execução manual. As medições de desempenho abaixo continuam sem medir o custo/buffers específicos do ffplay.

Bitrate efetivo é a soma dos bytes de payload UDP recebidos multiplicada por oito e dividida pelo tempo efetivo de emissão. Inclui os pacotes MPEG-TS (vídeo, áudio e overhead do mux); exclui cabeçalhos UDP/IP/Ethernet. Não é a taxa física total da interface. CPU é a soma do tempo de CPU dos processos FFmpeg dividida pelo tempo do ensaio, em porcentagem de um núcleo lógico. Memória é o pico amostrado (intervalo aproximado de 100 ms) da soma dos working sets do emissor e receptor. O processo Python do relay e o sistema operacional não entram nessas duas medidas.

| Perfil | Repetições | Quadros decodificados por repetição | FPS recebido | Payload UDP médio | CPU média (faixa entre repetições) | Memória pico média |
|---|---:|---:|---:|---:|---:|---:|
| 480p (854×480), 15 FPS | 3 | 60, 60, 60 | 15 em todas | 1632,6 kb/s | 14,1% (6,6–22,1%) de um núcleo | 55,9 MB |
| 720p (1280×720), 30 FPS | 3 | 120, 120, 120 | 30 em todas | 1628,0 kb/s | 27,9% (6,7–49,6%) de um núcleo | 78,2 MB |
| 1080p (1920×1080), 30 FPS | 3 | 120, 120, 120 | 30 em todas | 1629,6 kb/s | 49,3% (22,9–98,0%) de um núcleo | 101,3 MB |

Todos os ensaios acima identificaram e decodificaram H.264 e AAC. O bitrate médio supera os 1200 kb/s configurados para vídeo porque inclui áudio AAC e pacotes MPEG-TS; o valor não inclui overhead de rede abaixo da camada UDP. A variação considerável de CPU entre repetições, em especial a 1080p, é mantida visível e impede concluir que esse perfil tenha custo estável a partir desta amostra curta. As métricas completas por repetição estão em [metricas.csv](../evidencias/metricas.csv), e os logs brutos do FFmpeg estão em `evidencias/logs/`.

## Interrupção e retomada

Um ensaio enviou dois segmentos sintéticos de 2 s pela mesma porta, com pausa de 0,75 s. O processo FFmpeg receptor e o relay permaneceram ativos. Foram observados 317 datagramas em cada segmento; no total foram decodificados 60 quadros de vídeo (15 FPS sobre 4 s de fonte) e 389120 bytes PCM. O teste passou o critério de retomada do harness. Ele comprova que o decodificador aceitou a segunda sequência de mídia; não comprova recuperação de perdas nem resume a experiência visual no ffplay.

## Reprodução perceptível observada

Em uma demonstração manual da GUI, com o receptor iniciado primeiro, o ffplay exibiu as barras sintéticas de cor. Em 15/12/2026, o usuário confirmou que ouviu o áudio junto com o vídeo nessa demonstração. Em uma tentativa exploratória separada iniciada com o emissor antes do receptor, a janela de mensagens mostrou erros H.264 de PPS ausente até chegar um quadro-chave com cabeçalhos. Os botões Iniciar/Interromper e os estados Parado, Aguardando fluxo UDP e Transmitindo foram inspecionados; ao parar o emissor, o estado permaneceu Parado após uma correção no monitor de processo. A confirmação A/V é uma verificação manual reportada pelo usuário, sem captura anexada e sem medição de latência. O ensaio ocorreu no mesmo computador; não é evidência de comunicação entre hosts.

## Matriz dos resultados

- **Decodificação automatizada:** verificada para os três perfis e AAC/H.264, via FFmpeg e saída de arquivo/PCM.
- **Transmissão UDP localhost:** verificada pelo recebimento de datagramas no socket relay do harness.
- **Reprodução perceptível no ffplay:** áudio e vídeo simultâneos confirmados pelo usuário numa demonstração em localhost; latência não medida.
- **Transmissão entre computadores físicos:** não verificada; requer ensaio LAN e configuração de firewall.
- **Latência ponta a ponta, perda, jitter e bitrate físico de interface:** não medidos. O bitrate de payload UDP não é latência ou taxa Ethernet.

Nenhuma das medições é generalizável para outra máquina ou rede. Não foi salva captura da demonstração manual nem foram simulados atraso e perda.
