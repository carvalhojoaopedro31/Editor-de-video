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
# Parakeet: "not installed: ... install parakeet" também casa com "parakeet.*install", então
# o check antigo dava falso positivo. Agora exige que a linha NÃO diga "not installed".
PK_GH=https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-nemo-parakeet-tdt-0.6b-v3-int8.tar.bz2
PK_DIR="${HYPERFRAMES_CACHE_DIR:-$HOME/.cache/hyperframes}/parakeet-gh"
pk_list(){ npx -y hyperframes models list 2>/dev/null | grep -i "^parakeet"; }
if pk_list | grep -qvi "not installed"; then ok "Parakeet (oficial)"; else
  npx -y hyperframes models install parakeet >/dev/null 2>&1
  if pk_list | grep -qvi "not installed"; then ok "Parakeet instalado (oficial)"
  elif [ -f "$PK_DIR/encoder.int8.onnx" ]; then ok "Parakeet via GitHub (Hugging Face bloqueado): use node scripts/transcribe-offline.mjs"
  else
    echo "  Hugging Face inacessível; baixando o mesmo modelo do GitHub (~490 MB)..."
    T=$(mktemp -d) && curl -sfL -o "$T/m.tar.bz2" "$PK_GH" && tar xjf "$T/m.tar.bz2" -C "$T" \
      && mkdir -p "$PK_DIR" && mv "$T"/sherpa-onnx-nemo-parakeet-tdt-0.6b-v3-int8/{encoder.int8.onnx,decoder.int8.onnx,joiner.int8.onnx,tokens.txt} "$PK_DIR"/ \
      && ok "Parakeet via GitHub: use node scripts/transcribe-offline.mjs no lugar de 'hyperframes transcribe'" \
      || bad "Parakeet: sem Hugging Face nem GitHub. Transcreva no PC local"
    rm -rf "$T"
  fi
fi
echo "== hyperframes doctor"; npx -y hyperframes doctor 2>&1 | grep -E "✓|!|✗" | head -30
echo "== Testes da skill youtube-edit"
(cd "$(dirname "$0")/../.claude/skills/youtube-edit/scripts" && python3 -m unittest tests 2>&1 | tail -3)
