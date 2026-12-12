#!/usr/bin/env python3
"""narration-beats.py: quebra a narração em "batidas" (beats) para o vídeo dark.

Lê o transcript.json do Parakeet (lista de palavras {text,start,end} ou {"words": [...]}) e escreve:
  beats.json  [{"i", "start", "end", "dur", "text"}]   uma batida = uma frase (ou pedaço de frase longa)
  BEATS.md    tabela para ler e revisar
Regra: frase termina em . ! ? ou numa pausa >= --pause s. Batida maior que --max s é quebrada na vírgula
ou na maior pausa entre palavras mais perto do meio, até todas caberem (cada batida = uma troca de imagem).

Uso: python3 narration-beats.py --transcript W/transcript.json --out-dir W [--max 6] [--pause 0.6]
"""
import argparse, json, os, re


def load_words(path):
    d = json.load(open(path))
    W = d["words"] if isinstance(d, dict) and "words" in d else d
    return [{"text": w["text"].strip(), "start": float(w["start"]), "end": float(w["end"])} for w in W if w["text"].strip()]


def sentences(words, pause=0.6):
    out, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        nxt = words[i + 1] if i + 1 < len(words) else None
        if nxt is None or re.search(r"[.!?…]$", w["text"]) or nxt["start"] - w["end"] >= pause:
            out.append(cur); cur = []
    return out


def split_long(chunk, max_dur):
    dur = chunk[-1]["end"] - chunk[0]["start"]
    if dur <= max_dur or len(chunk) < 2:
        return [chunk]
    mid = chunk[0]["start"] + dur / 2

    def score(k):  # corte entre chunk[k-1] e chunk[k]
        gap = chunk[k]["start"] - chunk[k - 1]["end"]
        comma = 1.0 if re.search(r"[,;:]$", chunk[k - 1]["text"]) else 0.0
        return comma + gap * 2 - abs(chunk[k]["start"] - mid) / dur
    k = max(range(1, len(chunk)), key=score)
    return split_long(chunk[:k], max_dur) + split_long(chunk[k:], max_dur)


def beats(words, max_dur=6.0, pause=0.6):
    out = []
    for s in sentences(words, pause):
        for c in split_long(s, max_dur):
            st, en = c[0]["start"], c[-1]["end"]
            out.append({"i": len(out) + 1, "start": round(st, 2), "end": round(en, 2), "dur": round(en - st, 2),
                        "text": " ".join(w["text"] for w in c)})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--transcript", required=True); ap.add_argument("--out-dir", required=True)
    ap.add_argument("--max", type=float, default=6.0); ap.add_argument("--pause", type=float, default=0.6)
    a = ap.parse_args()
    b = beats(load_words(a.transcript), a.max, a.pause)
    os.makedirs(a.out_dir, exist_ok=True)
    json.dump(b, open(os.path.join(a.out_dir, "beats.json"), "w"), ensure_ascii=False, indent=1)
    with open(os.path.join(a.out_dir, "BEATS.md"), "w") as f:
        f.write("| # | início | fim | dur | texto |\n|---|---|---|---|---|\n")
        for x in b:
            f.write(f"| {x['i']} | {x['start']:.2f} | {x['end']:.2f} | {x['dur']:.1f} | {x['text']} |\n")
    longest = max((x["dur"] for x in b), default=0)
    print(f"{len(b)} batidas, maior {longest:.1f} s, média {sum(x['dur'] for x in b) / max(1, len(b)):.1f} s")


if __name__ == "__main__":
    main()
