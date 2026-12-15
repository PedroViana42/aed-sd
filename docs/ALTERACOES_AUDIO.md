# Correção do áudio sintético

## Causa identificada

O comando antigo do emissor acrescentava `-re` às duas entradas sintéticas. No comando manual que funcionou, `-re` aparece somente antes da fonte de vídeo; a fonte de áudio é lida sem um segundo limitador de relógio. O segundo limitador era uma diferença desnecessária e podia prejudicar o alinhamento temporal.

O receptor antigo iniciava ffplay com `-fflags nobuffer`, `-flags low_delay`, `-probesize 32` e `-analyzeduration 0`. Essas opções agressivas reduziam a análise do fluxo MPEG-TS e podiam impedir a descoberta confiável da trilha AAC. O comando manual funcional deixa o probing padrão habilitado. Esta restrição de probing é a causa mais provável para o vídeo aparecer sem áudio; as alterações foram aplicadas juntas, então o teste não isola individualmente o efeito de cada opção.

## Alterações

- Mantido `-re` apenas na entrada de vídeo sintético, seguindo o comando validado manualmente.
- Mantido o áudio sintético em 48 kHz/AAC e acrescentado um ganho de entrada moderado (`volume=0.8`).
- Removidas as opções de probing/baixa latência do ffplay; ele usa o probing padrão para identificar AAC e H.264 no MPEG-TS.
- Definido `-volume 30` no ffplay, igual ao nível do seu comando de recepção funcional, sem alterar o volume do sistema.
- Preservados Tkinter, FFmpeg/FFplay, H.264, AAC, MPEG-TS e UDP.

## Validação

Os testes automatizados confirmam identificação/decodificação das trilhas com a nova linha de comando. Em 15/12/2026, o usuário confirmou a reprodução audível simultânea com o vídeo na demonstração local. A causa foi tratada e a reprodução foi confirmada nesse ambiente.
