# Editor de vídeos (João)

Este repositório é o meu estúdio de edição. Responda em português do Brasil, direto e sem bajulação.

## Como trabalhar
1. Rode `bash scripts/setup.sh` no início de qualquer sessão nova (ele confere/instala FFmpeg, auto-editor, Parakeet, yt-dlp, numpy e roda os testes).
2. Para editar vídeo de YouTube: use a skill `youtube-edit` (`.claude/skills/youtube-edit/SKILL.md`). Leia o SKILL.md inteiro antes e siga o pipeline dele.
   - Na nuvem do Claude o Hugging Face é bloqueado e `hyperframes models install parakeet` falha. O setup baixa o mesmo modelo do GitHub; aí troque `npx hyperframes transcribe <arquivo> -d <dir> --engine parakeet --json` por `node scripts/transcribe-offline.mjs <arquivo> -d <dir>` (mesmo `transcript.json`).
3. Para animações, títulos, legendas e render: use as skills do HyperFrames (`hyperframes`, `hyperframes-cli`, `media-use`, `hyperframes-registry`).

## Regras fixas
- Rascunhos e testes ficam fora de `Videos-Editados/` (use a pasta temporária da sessão).
- O vídeo FINAL só é salvo em `Videos-Editados/<nicho>/` DEPOIS da minha aprovação explícita. Mostre o resultado, peça aprovação e espere.
- Nichos: Seguros, Marketing-Digital, IA-e-Automacao, Outros. Se o vídeo não se encaixar, pergunte antes de criar nicho novo.
- Nunca commite vídeos (`.mp4/.mov/.webm` estão no .gitignore). O repositório é PÚBLICO: não suba material de clientes nem com direitos autorais.
- Entregue sempre: o que foi feito, o que ficou de fora, e como testou (dados reais, não só "rodou").
- Sessão em nuvem não tem GPU nem 4K rápido: avise quando um render for lento e sugira rodar local.
