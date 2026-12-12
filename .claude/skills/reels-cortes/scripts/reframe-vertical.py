#!/usr/bin/env python3
"""reframe-vertical.py: recorta um trecho de vídeo horizontal e entrega em pé (1080x1920, 30 fps, H.264/AAC, BT.709).

Modos:
  crop    corta uma faixa 9:16 do quadro e amplia. --x é o centro da faixa (0 = esquerda, 0.5 = meio, 1 = direita)
          ou uma lista "t:x,t:x" (segundos do trecho : centro) para seguir a pessoa ou a ação, interpolada.
          Bom para pessoa falando. Fonte 1080p fica um pouco mole (amplia 1,78x); 4K fica nítido.
  fit     o quadro inteiro 16:9 no meio, largura total (1080x608), com o próprio vídeo desfocado e escurecido
          atrás. Sobra espaço em cima (título) e embaixo (legenda) dentro da área segura. Bom para gameplay e tela.
Uso: python3 reframe-vertical.py --in longo.mp4 --start 125.4 --end 168.0 --out W/corte-01.mp4 [--mode crop|fit]
       [--x 0.5 | --x "0:0.45,12:0.6"] [--center-y 960]
"""
import argparse, json, subprocess


def x_expr(spec, dur):
    """'0:0.4,10:0.6' -> expressão ffmpeg de 0..1 em função de t, interpolação linear, travada nas pontas."""
    pts = sorted((float(a), float(b)) for a, b in (p.split(":") for p in spec.split(",")))
    if len(pts) == 1:
        return f"{pts[0][1]}"
    expr = f"{pts[-1][1]}"
    for (t0, x0), (t1, x1) in reversed(list(zip(pts, pts[1:]))):
        expr = f"if(lt(t,{t1}),{x0}+({x1}-{x0})*(t-{t0})/({t1}-{t0}),{expr})"
    return f"if(lt(t,{pts[0][0]}),{pts[0][1]},{expr})"


def build_filter(mode, src_w, src_h, x="0.5", dur=0, center_y=960):
    if mode == "crop":
        cw = int(src_h * 9 / 16) // 2 * 2
        ex = x_expr(str(x), dur) if ":" in str(x) else str(x)
        return (f"crop={cw}:{src_h}:'max(0,min(iw-{cw},({ex})*iw-{cw}/2))':0,"
                "scale=1080:1920:flags=lanczos,fps=30,format=yuv420p,setsar=1")
    h = int(1080 * src_h / src_w) // 2 * 2
    y = max(0, min(1920 - h, center_y - h // 2))
    return (f"split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:2,"
            f"eq=brightness=-0.18[bg];[b]scale=1080:{h}:flags=lanczos[fg];[bg][fg]overlay=0:{y},fps=30,format=yuv420p,setsar=1")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="src", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--start", type=float, required=True); ap.add_argument("--end", type=float, required=True)
    ap.add_argument("--mode", choices=["crop", "fit"], default="crop"); ap.add_argument("--x", default="0.5")
    ap.add_argument("--center-y", type=int, default=960)
    a = ap.parse_args()
    s = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                   "stream=width,height", "-of", "json", a.src], capture_output=True, text=True).stdout)["streams"][0]
    dur = a.end - a.start
    vf = build_filter(a.mode, s["width"], s["height"], a.x, dur, a.center_y)
    flag = "-filter_complex" if a.mode == "fit" else "-vf"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(a.start), "-i", a.src, "-t", f"{dur:.3f}", flag, vf,
                    "-c:v", "libx264", "-crf", "17", "-g", "15", "-color_primaries", "bt709", "-color_trc", "bt709",
                    "-colorspace", "bt709", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart",
                    a.out], check=True)
    print(f"{a.out}: {dur:.1f} s, modo {a.mode}")


if __name__ == "__main__":
    main()
