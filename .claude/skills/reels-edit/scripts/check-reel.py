#!/usr/bin/env python3
"""check-reel.py: confere se um MP4 está no padrão do Reel (1080x1920, 30 fps, H.264 + AAC, BT.709).

Uso: python3 check-reel.py renders/<nome>.mp4 [--max-seconds 90]
Sai com código 1 e lista o que falhou. Código 0 = pode entregar.
Para consertar só as tags de cor sem re-encodar:
  ffmpeg -i in.mp4 -c copy -bsf:v h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1 \
         -color_primaries bt709 -color_trc bt709 -colorspace bt709 out.mp4
"""
import json, subprocess, sys
from fractions import Fraction


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path],
                         capture_output=True, text=True, check=True).stdout
    return json.loads(out)


def problems(info, max_seconds=90.0):
    errs = []
    v = [s for s in info["streams"] if s["codec_type"] == "video"]
    a = [s for s in info["streams"] if s["codec_type"] == "audio"]
    if len(v) != 1:
        return [f"esperava 1 faixa de vídeo, achei {len(v)}"]
    v = v[0]
    if (v.get("width"), v.get("height")) != (1080, 1920):
        errs.append(f"resolução {v.get('width')}x{v.get('height')} (precisa 1080x1920)")
    if v.get("codec_name") != "h264":
        errs.append(f"vídeo {v.get('codec_name')} (precisa h264)")
    fps = Fraction(v.get("avg_frame_rate", "0/1") or "0/1") if v.get("avg_frame_rate") != "0/0" else Fraction(0)
    if abs(float(fps) - 30) > 0.05:
        errs.append(f"{float(fps):.2f} fps (precisa 30)")
    if v.get("pix_fmt") != "yuv420p":
        errs.append(f"pix_fmt {v.get('pix_fmt')} (precisa yuv420p para o Instagram)")
    for key in ("color_primaries", "color_transfer", "color_space"):
        if v.get(key) != "bt709":
            errs.append(f"{key}={v.get(key, 'ausente')} (precisa bt709)")
    if len(a) != 1:
        errs.append(f"esperava 1 faixa de áudio, achei {len(a)}")
    elif a[0].get("codec_name") != "aac":
        errs.append(f"áudio {a[0].get('codec_name')} (precisa aac)")
    dur = float(info["format"].get("duration", 0))
    if not 0 < dur <= max_seconds:
        errs.append(f"duração {dur:.1f} s (limite {max_seconds:.0f} s)")
    return errs


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__); return 2
    path, max_s = argv[0], 90.0
    if "--max-seconds" in argv:
        max_s = float(argv[argv.index("--max-seconds") + 1])
    errs = problems(probe(path), max_s)
    if errs:
        print("REPROVADO:"); [print("  -", e) for e in errs]; return 1
    print("OK: 1080x1920, 30 fps, H.264/AAC, BT.709"); return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
