#!/usr/bin/env python3
"""base-from-edl.py: monta o vídeo-base do canal dark (gameplay cortado + narração) a partir do edl.json.

Cada plano do EDL é recortado do arquivo de gameplay, padronizado (1920x1080, 30 fps, sem barras), colado na ordem
e coberto pela narração. O som do jogo entra baixo (--game-db, padrão -22 dB; use 'off' para mudo) e a mistura é
normalizada a -14 LUFS. Saída: H.264 + AAC com tags BT.709, keyframe a cada 15 quadros (pronta para o HyperFrames
colocar títulos, legendas e cards por cima).

Uso: python3 base-from-edl.py --edl W/edl.json --narration W/narracao.wav --out W/base.mp4 [--game-db -22|off]
       [--width 1920 --height 1080]
"""
import argparse, json, os, subprocess, tempfile


def run(cmd):
    subprocess.run(cmd, check=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--edl", required=True); ap.add_argument("--narration", required=True)
    ap.add_argument("--out", required=True); ap.add_argument("--game-db", default="-22")
    ap.add_argument("--width", type=int, default=1920); ap.add_argument("--height", type=int, default=1080)
    a = ap.parse_args()
    edl = sorted(json.load(open(a.edl)), key=lambda e: e["out_start"])
    W, H = a.width, a.height
    vf = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps=30,format=yuv420p,setsar=1"
    with tempfile.TemporaryDirectory() as d:
        parts = []
        for i, e in enumerate(edl):
            p = os.path.join(d, f"p{i:04d}.mp4")
            dur = e["out_end"] - e["out_start"]
            run(["ffmpeg", "-v", "error", "-y", "-ss", str(e["src_start"]), "-i", e["file"], "-t", f"{dur:.3f}",
                 "-vf", vf, "-af", "aresample=48000,aformat=channel_layouts=stereo", "-c:v", "libx264", "-crf", "18",
                 "-g", "15", "-c:a", "aac", "-ar", "48000", "-shortest", p])
            parts.append(p)
        lst = os.path.join(d, "list.txt")
        open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
        joined = os.path.join(d, "joined.mp4")
        run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", joined])
        # o EDL começa no 0 e é contínuo (pick-footage.py), então a narração entra sem atraso
        if a.game_db == "off":
            fc = "[1:a]loudnorm=I=-14:TP=-1.5:LRA=11[a]"
        else:
            fc = (f"[0:a]volume={a.game_db}dB[g];[1:a]anull[n];"
                  "[g][n]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]")
        run(["ffmpeg", "-v", "error", "-y", "-i", joined, "-i", a.narration, "-filter_complex", fc,
             "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-crf", "18", "-g", "15", "-pix_fmt", "yuv420p",
             "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
             "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart", a.out])
    print(f"{a.out}: {len(edl)} planos")


if __name__ == "__main__":
    main()
