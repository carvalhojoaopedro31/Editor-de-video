#!/usr/bin/env python3
"""pick-footage.py: escolhe um trecho de gameplay para cada batida da narração.

Entrada: beats.json (narration-beats.py) e um ou mais activity.json (screen-activity.py da youtube-edit, um por
arquivo de gameplay: [[segundo, movimento], ...]). Para cada batida, procura a janela com MAIS movimento médio do
tamanho da batida (da fala até a próxima, pausa incluída; ou do --shot-max, quebrando a batida em planos), sem reusar trecho já usado (+ --gap s de folga)
e fora dos trechos --avoid (menu, loading, tela preta). Escreve edl.json:
  [{"beat", "file", "src_start", "src_end", "out_start", "out_end", "score"}]
O EDL é um rascunho: o Claude revisa no olho (quadros) e troca o que não combina com a fala.

Uso: python3 pick-footage.py --beats W/beats.json --activity gp1.mp4=W/act1.json [gp2.mp4=W/act2.json]
       --out W/edl.json [--shot-max 4] [--gap 2] [--avoid gp1.mp4:120-180] [--min-activity 1.0]
"""
import argparse, json


def windows(act, length):
    """Média de movimento para cada início possível (passo = amostragem do activity)."""
    if not act:
        return []
    step = act[1][0] - act[0][0] if len(act) > 1 else 0.5
    n = max(1, round(length / step))
    out = []
    for i in range(0, len(act) - n + 1):
        seg = act[i:i + n]
        out.append((seg[0][0], seg[0][0] + length, sum(d for _, d in seg) / len(seg)))
    return out


def overlaps(a0, a1, ranges, gap):
    return any(a0 < r1 + gap and a1 > r0 - gap for r0, r1 in ranges)


def pick(beats, acts, shot_max=4.0, gap=2.0, avoid=None, min_activity=0.0, tail=0.6):
    used = {f: list((avoid or {}).get(f, [])) for f in acts}
    edl = []
    for j, b in enumerate(beats):
        # a batida cobre da sua fala até a próxima (pausas incluídas), e a primeira começa no 0: sem buraco na imagem
        t0 = 0.0 if j == 0 else b["start"]
        t1 = beats[j + 1]["start"] if j + 1 < len(beats) else b["end"] + tail
        span = t1 - t0
        n = int(max(1, -(-span // shot_max))) if shot_max else 1
        shot = span / n
        for k in range(n):
            best = None
            for f, act in acts.items():
                for s0, s1, sc in windows(act, shot):
                    if sc < min_activity or overlaps(s0, s1, used[f], gap):
                        continue
                    if best is None or sc > best[3]:
                        best = (f, s0, s1, sc)
            if best is None:
                raise SystemExit(f"sem trecho livre para a batida {b['i']}: grave mais gameplay ou diminua --gap")
            f, s0, s1, sc = best
            used[f].append((s0, s1))
            o0 = t0 + k * shot
            edl.append({"beat": b["i"], "file": f, "src_start": round(s0, 2), "src_end": round(s1, 2),
                        "out_start": round(o0, 2), "out_end": round(o0 + shot, 2), "score": round(sc, 2)})
    return edl


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--beats", required=True); ap.add_argument("--activity", nargs="+", required=True)
    ap.add_argument("--out", required=True); ap.add_argument("--shot-max", type=float, default=4.0)
    ap.add_argument("--gap", type=float, default=2.0); ap.add_argument("--avoid", nargs="*", default=[])
    ap.add_argument("--min-activity", type=float, default=0.0)
    a = ap.parse_args()
    acts = {}
    for spec in a.activity:
        f, p = spec.split("=", 1); acts[f] = json.load(open(p))
    avoid = {}
    for spec in a.avoid:
        f, r = spec.rsplit(":", 1); s, e = r.split("-"); avoid.setdefault(f, []).append((float(s), float(e)))
    edl = pick(json.load(open(a.beats)), acts, a.shot_max, a.gap, avoid, a.min_activity)
    json.dump(edl, open(a.out, "w"), indent=1)
    print(f"{len(edl)} planos para {len(set(e['beat'] for e in edl))} batidas; movimento médio "
          f"{sum(e['score'] for e in edl) / max(1, len(edl)):.2f}")


if __name__ == "__main__":
    main()
