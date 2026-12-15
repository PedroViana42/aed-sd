# Requisitos e evidência de validação

Estados descrevem as verificações executadas neste ambiente. Decodificação por arquivo não equivale a reprodução perceptível no ffplay.

| ID | Requisito | Critério objetivo | Verificação | Estado observado |
|---|---|---|---|---|
| RF01 | Capturar webcam | Quadro real chega ao receptor | Teste com câmera e ffplay | Pendente; apenas enumeração DirectShow disponível |
| RF02 | Capturar microfone | Áudio real é reproduzido | Teste com microfone e saída local | Pendente; apenas enumeração DirectShow disponível |
| RF03 | Configurar destino | IP válido aceita; inválido rejeita | Unitário | Validação IP verificada |
| RF04 | Configurar porta | Porta igual e válida nas duas pontas | Unitário + teste localhost | Verificado no harness; uma porta transporta o mux |
| RF05 | Iniciar/interromper | Encerrar e retomar fluxo | Harness de retomada + parada pelos botões da GUI | Verificado no host; sem teste entre máquinas |
| RF06 | Receber/reproduzir vídeo | H.264 decodifica e imagem visível no player | FFmpeg framemd5 + observação manual ffplay | Decodificação verificada; barras de cor vistas numa execução exploratória |
| RF07 | Receber/reproduzir áudio | AAC decodifica e som audível | PCM + confirmação auditiva manual do usuário | Verificado em localhost junto com o vídeo; confirmação reportada em 15/12/2026 |
| RF08 | Informar estado | GUI apresenta estados de execução | Exercício manual das duas GUIs | Verificado em inspeção: Parado, Aguardando fluxo UDP e Transmitindo |
| RF09 | Resolução e taxa | 4 s em cada perfil, três repetições | 480p/15, 720p/30, 1080p/30 | Verificado; todos atingiram o FPS configurado neste host |
| RF10 | Fontes sintéticas | Fluxos de vídeo/áudio sintéticos decodificam | Socket UDP + FFmpeg | Verificado para as fontes sintéticas |
| RNF01 | Baixa latência | Meta <= 500 ms em LAN | Latência audiovisual ponta a ponta | Pendente; não medida |
| RNF02 | Fluidez | >= 90% do FPS configurado | Quadros decodificados/tempo de mídia | Verificado para decodificação localhost; ffplay pendente |
| RNF03 | Banda | Medir bitrate efetivo e alvo do encoder | Bytes de payload UDP/tempo ativo | Payload medido; taxa de fio não medida |
| RNF04 | Uso de recursos | Registrar CPU e memória durante fluxo | `psutil` nos processos FFmpeg | Verificado neste host; relay Python excluído |
| RNF05 | Perda e jitter | Medir efeitos e recuperação | Injeção de perda/jitter | Pendente |
| RNF06 | Facilidade de uso | Iniciar em até 5 ações | Observação por operador | Pendente |
| RNF07 | Tratamento de erros | Rejeitar entrada inválida e encerrar processos | Unitários e harness | Parcial; validação e lifecycle do harness verificados, GUI/dispositivos pendentes |
| RNF08 | Rede local | Dois computadores reproduzem mídia | Teste LAN/firewall | Pendente; apenas localhost |

Bitrate de vídeo configurado (1200 kb/s) não é bitrate da rede. Os valores medidos são payload UDP e incluem áudio AAC e MPEG-TS, mas excluem cabeçalhos UDP/IP/Ethernet. RTP/RTCP não fazem parte desta implementação.
