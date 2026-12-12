---
name: reels-cortes
description: Reparte um vídeo longo do YouTube (horizontal) em vários Reels verticais de 20 a 60 s, em pt-BR, com HyperFrames. Escolhe os melhores trechos, reenquadra para 1080x1920, põe gancho, legenda e capa. Use quando o João disser "corta esse vídeo em Reels", "faz cortes do vídeo do canal", "transforma o YouTube em Reels" ou "quero X cortes desse vídeo". Para editar uma pessoa falando gravada direto em pé use reels-edit.
---

# Cortes: vídeo do YouTube → vários Reels

Pega um vídeo horizontal já pronto (do canal dark ou de alguém falando) e tira dele de 3 a 10 Reels que funcionam
sozinhos, sem quem assiste ter visto o vídeo inteiro.

Variáveis: `SK=".claude/skills/reels-cortes"`, `RE=".claude/skills/reels-edit"`, `W="$(mktemp -d)/<nome>"`.

## 0. Antes de tudo

1. Ler **`$RE/ESTILO.md`** (o estilo dos Reels é um só, para as duas skills de Instagram). Ele vence as regras daqui.
2. Material só do João (vídeo do canal dele ou gravação dele). Vídeo de outro canal não vira corte: é repost de
   trabalho alheio e o repositório é público.
3. Vídeo acima de 400 MB não passa pela pasta do Projeto: mandar só o áudio + os trechos, ou rodar no PC dele.

## Regras fixas dos Reels (as mesmas da reels-edit)

1080x1920, 30 fps, H.264/AAC, BT.709; pt-BR (`--engine parakeet --language pt`); texto e legenda entre **y 220 e
1500** e **x 60 e 940**; algo acontece em **1 a 3 s** e o quadro 0 é a capa; troca na tela a cada **2 a 4 s**; montagem
com HyperFrames; música e efeitos só grátis; entrega em `renders/<nome>-corte-NN.mp4`.

## Fluxo por etapas (pare em cada uma)

### Etapa 1: escolher os cortes

```bash
mkdir -p "$W" && ffmpeg -i longo.mp4 -ac 1 -ar 16000 "$W/audio16k.wav"
npx hyperframes transcribe "$W/audio16k.wav" --engine parakeet --language pt -d "$W"   # sem HF: transcribe-offline.mjs
python3 "$SK/scripts/find-clips.py" --transcript "$W/transcript.json" --out-dir "$W" --min 20 --max 60 --top 10
```

- `find-clips.py` filtra por gancho, densidade de fala e frase fechada. **Depois o Claude lê cada candidato** e só
  mantém o que passa nos 4 testes:
  1. **Se entende sozinho?** Sem "como eu disse antes", "esse aí", nome que não foi apresentado.
  2. **A primeira frase prende?** Se não, procurar uma frase-gancho mais adiante e começar nela, ou abrir com um
     título na tela que faça a pergunta.
  3. **Tem pagamento?** O corte entrega o que o gancho promete antes de acabar.
  4. **Termina limpo?** Fim de frase, sem palavra cortada.
- Ajuste fino de início/fim pelo áudio: `tighten-cut.py` e `edge-audit.py` (em `$RE/scripts`).
- Mostrar ao João: lista dos cortes (início–fim, duração, gancho, por que funciona) + texto da legenda corrigido de
  cada um. **Parar e esperar ele escolher quais seguem.**

### Etapa 2: reenquadrar, montar e mostrar

```bash
# Pessoa falando: faixa 9:16 que segue a pessoa (centro de 0 a 1, com tempos para acompanhar o movimento)
python3 "$SK/scripts/reframe-vertical.py" --in longo.mp4 --start 125.4 --end 168.0 --out "$W/corte-01.mp4" --mode crop --x "0:0.45,12:0.6"
# Gameplay, tela, mapa: quadro inteiro no meio com o próprio vídeo desfocado atrás (título em cima, legenda embaixo)
python3 "$SK/scripts/reframe-vertical.py" --in longo.mp4 --start 300 --end 342 --out "$W/corte-02.mp4" --mode fit
```

- Achar o `--x` da pessoa: tirar quadros a cada 2 s do trecho e ver onde está o rosto; o rosto fica no terço de cima,
  nunca cortado. Fonte 1080p no modo crop amplia 1,78x e fica um pouco mole: avisar; fonte 4K fica nítida.
- Composição HyperFrames 1080x1920 por corte, com o vídeo reenquadrado de fundo: título do gancho (1 a 3 s), legenda
  palavra a palavra pela regra do ESTILO, 1 elemento novo a cada 2 a 4 s (punch-in, número, card ou print), CTA no fim ("vídeo completo no canal" / "comenta PALAVRA").
- `npx hyperframes lint`, `check --safe-zone reels` (aviso, não erro: vale 220–1500), `snapshot` no quadro 0, no gancho,
  no meio e no CTA de cada corte.
- Mostrar ao João: roteiro segundo a segundo de cada corte + imagens. **Parar e esperar a aprovação.**

### Etapa 3: render (só depois do "aprovado")

```bash
npx hyperframes render --quality delivery -o "$W/corte-01-render.mp4"
ffmpeg -i "$W/corte-01-render.mp4" -vf "fps=30,format=yuv420p" -c:v libx264 -crf 18 -preset slow \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 192k -ar 48000 -movflags +faststart \
  "renders/<nome>-corte-01.mp4"
python3 "$RE/scripts/check-reel.py" "renders/<nome>-corte-01.mp4"
```

- Um corte de 40 s na nuvem leva alguns minutos; 10 cortes podem passar de meia hora: avisar e oferecer rodar no PC dele.
- Entrega: lista dos arquivos, o que ficou de fora (cortes descartados e por quê), como testou.
- Aprovados → `Videos-Editados/<nicho>/`. Nunca commitar vídeo.

## Dicas

- **Corte bom nasce do gancho, não do trecho.** Se o melhor conteúdo começa morno, abra com a frase mais forte dele
  (mesmo que seja do meio) e volte, ou ponha a pergunta como título na tela.
- **Um assunto por corte.** Dois assuntos = dois cortes.
- **Descrição do Reel:** escrever junto (1 linha de gancho + CTA + 3 a 5 hashtags do nicho) para o João colar.
- Testes: `cd $SK/scripts && python3 -m unittest tests`.
