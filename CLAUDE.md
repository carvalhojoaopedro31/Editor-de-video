# Editor de vídeos (João)

Este repositório é o meu estúdio de edição. Responda em português do Brasil, direto e sem bajulação.

## Como trabalhar
1. Rode `bash scripts/setup.sh` no início de qualquer sessão nova (ele confere/instala FFmpeg, auto-editor, Parakeet, yt-dlp, numpy e roda os testes).
2. Escolha a skill pelo tipo de vídeo (ou use o comando com o mesmo nome):
   | Vídeo | Skill / comando |
   |---|---|
   | YouTube horizontal, pessoa falando para a câmera | `youtube-edit` |
   | YouTube horizontal, canal dark (narração sobre gameplay, B-roll ou motion, sem rosto) | `youtube-dark` · `/youtube-dark` |
   | Instagram: repartir um vídeo longo do YouTube em vários Reels | `reels-cortes` · `/reels-cortes` |
   | Instagram: Reel de influenciador real falando (ou Reel só de motion) | `reels-edit` · `/reels-edit` |
   Leia o SKILL.md inteiro antes e siga o pipeline. `youtube-dark` e `reels-edit` têm um `ESTILO.md` que vence as outras regras (a `reels-cortes` usa o da `reels-edit`).
3. Para animações, títulos, legendas e render: use as skills do HyperFrames (`hyperframes`, `hyperframes-cli`, `media-use`, `hyperframes-registry`).

## Regras fixas
- Rascunhos e testes ficam fora de `Videos-Editados/` (use a pasta temporária da sessão).
- O vídeo FINAL só é salvo em `Videos-Editados/<nicho>/` DEPOIS da minha aprovação explícita. Mostre o resultado, peça aprovação e espere.
- Nichos: Seguros, Marketing-Digital, IA-e-Automacao, Outros. Se o vídeo não se encaixar, pergunte antes de criar nicho novo.
- Nunca commite vídeos (`.mp4/.mov/.webm` estão no .gitignore). O repositório é PÚBLICO: não suba material de clientes nem com direitos autorais.
- Entregue sempre: o que foi feito, o que ficou de fora, e como testou (dados reais, não só "rodou").
- Sessão em nuvem não tem GPU nem 4K rápido: avise quando um render for lento e sugira rodar local.
