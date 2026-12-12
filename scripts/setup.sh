#!/usr/bin/env bash
# Instala/confere tudo que o editor precisa. Seguro para rodar varias vezes.
set -u
ok(){ printf "  ✓ %s\n" "$1"; }; bad(){ printf "  ✗ %s\n" "$1"; }
echo "== Conferindo dependências do editor de vídeos"
command -v node >/dev/null && ok "Node $(node -v)" || bad "Node ausente (instale Node 22+)"
if command -v ffmpeg >/dev/null; then ok "FFmpeg"; else
  echo "  instalando FFmpeg..."; (apt-get install -y ffmpeg >/dev/null 2>&1 || brew install ffmpeg >/dev/null 2>&1) && ok "FFmpeg instalado" || bad "FFmpeg: instale manualmente"; fi
PIP="python3 -m pip install -q --break-system-packages"
python3 -c "import numpy" 2>/dev/null && ok "numpy" || { $PIP numpy && ok "numpy instalado"; }
command -v auto-editor >/dev/null && ok "auto-editor" || { $PIP auto-editor && ok "auto-editor instalado"; }
command -v yt-dlp >/dev/null && ok "yt-dlp" || { $PIP yt-dlp && ok "yt-dlp instalado"; }
if npx -y hyperframes models list 2>/dev/null | grep -qi "parakeet.*install"; then ok "Parakeet"; else
  npx -y hyperframes models install parakeet >/dev/null 2>&1 && ok "Parakeet instalado" || bad "Parakeet falhou"; fi
echo "== hyperframes doctor"; npx -y hyperframes doctor 2>&1 | grep -E "✓|!|✗" | head -30
echo "== Testes da skill youtube-edit"
(cd "$(dirname "$0")/../.claude/skills/youtube-edit/scripts" && python3 -m unittest tests 2>&1 | tail -3)
echo "== Testes da skill reels-edit"
(cd "$(dirname "$0")/../.claude/skills/reels-edit/scripts" && python3 -m unittest tests 2>&1 | tail -3)
echo "== Testes da skill youtube-dark"
(cd "$(dirname "$0")/../.claude/skills/youtube-dark/scripts" && python3 -m unittest tests 2>&1 | tail -3)
echo "== Testes da skill reels-cortes"
(cd "$(dirname "$0")/../.claude/skills/reels-cortes/scripts" && python3 -m unittest tests 2>&1 | tail -3)
