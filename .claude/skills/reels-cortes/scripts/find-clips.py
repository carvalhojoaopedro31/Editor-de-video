#!/usr/bin/env python3
"""find-clips.py: acha os melhores trechos de um vídeo longo do YouTube para virar Reels.

Lê o transcript.json (Parakeet, palavras com tempo), monta frases e testa todo trecho que começa no início de uma
frase e termina no fim de outra, com duração entre --min e --max s. Pontua cada trecho por:
  gancho     a 1ª frase tem pergunta, número, "você", "nunca", "segredo", "erro", "ninguém", "como", "por que"...
  densidade  palavras por segundo (fala corrida segura mais que pausa)
  fecho      termina em frase completa com . ! ?
  pausas     desconta pausas longas dentro do trecho
e escolhe os --top melhores sem sobrepor. Escreve clips.json e CORTES.md (texto de cada corte para o João escolher).
É um filtro, não a decisão: o Claude lê os candidatos e confere se cada um se entende sozinho, sem contexto.

Uso: python3 find-clips.py --transcript W/transcript.json --out-dir W [--min 20] [--max 60] [--top 8]
"""
import argparse, json, os, re

HOOK = re.compile(r"\?|\d|\b(você|voce|nunca|ninguém|ninguem|segredo|erro|errado|verdade|como|por que|porque|"
                  r"pare|para de|cuidado|melhor|pior|maior|menor|jeito|truque|dinheiro|grátis|gratis|todo mundo|"
                  r"ninguém sabe|olha|imagina|sabia|descobri)\b", re.I)
WEAK_START = re.compile(r"^(e|mas|então|entao|aí|ai|né|tipo|porque|isso|esse|essa|ele|ela)\b", re.I)


def load_words(path):
    d = json.load(open(path))
    W = d["words"] if isinstance(d, dict) and "words" in d else d
    return [{"text": w["text"].strip(), "start": float(w["start"]), "end": float(w["end"])} for w in W if w["text"].strip()]


def sentences(words, pause=0.7):
    out, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        nxt = words[i + 1] if i + 1 < len(words) else None
        if nxt is None or re.search(r"[.!?…]$", w["text"]) or nxt["start"] - w["end"] >= pause:
            out.append({"start": cur[0]["start"], "end": cur[-1]["end"], "words": cur,
                        "text": " ".join(x["text"] for x in cur)})
            cur = []
    return out


def score(sents):
    first = sents[0]["text"]
    dur = sents[-1]["end"] - sents[0]["start"]
    n = sum(len(s["words"]) for s in sents)
    gaps = sum(max(0.0, b["start"] - a["end"] - 0.5) for a, b in zip(sents, sents[1:]))
    hook = min(3, len(HOOK.findall(first))) * 1.0
    if WEAK_START.search(first):
        hook -= 1.5                      # começa no meio de um raciocínio
    close = 1.0 if re.search(r"[.!?]$", sents[-1]["text"]) else 0.0
    return round(hook + min(3.5, n / dur) * 0.8 + close - gaps * 0.8, 2)


def candidates(sents, mn=20.0, mx=60.0):
    out = []
    for i in range(len(sents)):
        for j in range(i, len(sents)):
            d = sents[j]["end"] - sents[i]["start"]
            if d > mx:
                break
            if d >= mn:
                out.append({"start": round(sents[i]["start"], 2), "end": round(sents[j]["end"], 2), "dur": round(d, 1),
                            "score": score(sents[i:j + 1]), "hook": sents[i]["text"],
                            "text": " ".join(s["text"] for s in sents[i:j + 1])})
    return out


def best(cands, top=8):
    chosen = []
    for c in sorted(cands, key=lambda c: (-c["score"], c["dur"])):
        if all(c["end"] <= x["start"] or c["start"] >= x["end"] for x in chosen):
            chosen.append(c)
        if len(chosen) == top:
            break
    return sorted(chosen, key=lambda c: c["start"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--transcript", required=True); ap.add_argument("--out-dir", required=True)
    ap.add_argument("--min", type=float, default=20); ap.add_argument("--max", type=float, default=60)
    ap.add_argument("--top", type=int, default=8)
    a = ap.parse_args()
    clips = best(candidates(sentences(load_words(a.transcript)), a.min, a.max), a.top)
    os.makedirs(a.out_dir, exist_ok=True)
    for k, c in enumerate(clips, 1):
        c["id"] = f"corte-{k:02d}"
    json.dump(clips, open(os.path.join(a.out_dir, "clips.json"), "w"), ensure_ascii=False, indent=1)
    fmt = lambda t: f"{int(t // 60)}:{t % 60:04.1f}"
    with open(os.path.join(a.out_dir, "CORTES.md"), "w") as f:
        for c in clips:
            f.write(f"## {c['id']}  {fmt(c['start'])}–{fmt(c['end'])}  ({c['dur']} s, nota {c['score']})\n\n"
                    f"**Gancho:** {c['hook']}\n\n{c['text']}\n\n")
    print(f"{len(clips)} cortes: " + ", ".join(f"{c['id']} {c['dur']}s" for c in clips))


if __name__ == "__main__":
    main()
