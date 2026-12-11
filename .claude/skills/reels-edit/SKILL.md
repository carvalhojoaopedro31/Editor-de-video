---
name: reels-edit
description: Edita um Reel do Instagram (vertical 1080x1920, 30 fps, pt-BR) de ponta a ponta no Claude Code, com HyperFrames. Use quando o João mandar um vídeo (câmera, tela, gameplay) ou uma ideia e pedir "edita esse Reel", "faz um Reel", "vídeo vertical", "corta pro Instagram", ou quando for fazer um Reel só de motion design. Para vídeo horizontal de YouTube use a skill youtube-edit.
---

# Editor de Reels (vertical)

Cópia da `youtube-edit` adaptada para Instagram Reels. Os scripts de corte (`scripts/`) são os mesmos; o que muda é o
formato, o idioma, a área segura, o ritmo e a montagem (HyperFrames direto, sem `compose.py`).

Variáveis: `SK=".claude/skills/reels-edit"`, `W="$(mktemp -d)/<nome>"` (rascunho fora do repositório),
`R="renders"` (saída). `<nome>` = nome do projeto em minúsculas com hífen.

## 0. Antes de qualquer edição: ler `ESTILO.md`

`$SK/ESTILO.md` é a fonte única do estilo do João. **Ele vence qualquer outra regra** deste arquivo e das skills do
HyperFrames. Leia inteiro antes de começar, escolha o formato (lista, história, tutorial, comercial...) pela receita
dele e, ao final de cada vídeo, acrescente o que foi aprendido na seção "Notas".

## Regras fixas do Reel (só o ESTILO.md muda isto)

| Item | Regra |
|---|---|
| Formato | em pé, **1080x1920**, **30 fps** constante, **H.264** (`yuv420p`) + **AAC** 48 kHz, cores **BT.709** com tags. Nada de 4K. |
| Idioma | tudo em português do Brasil. Transcrição: `--engine parakeet --language pt`. Todo texto na tela em pt-BR, revisado (acento, crase, vírgula). |
| Área segura do Instagram | todo texto e legenda entre **y 220 e 1500** e **x 60 e 940**. Fora dela só fundo e textura (a barra de ações fica na direita, a descrição embaixo). |
| Gancho | algo acontece entre **1 e 3 s**. O **quadro 0** é uma imagem com sentido (vira a capa): nunca preto, nunca logo sozinho, nunca transição pela metade. |
| Ritmo | algo muda na tela a cada **2 a 4 s** (corte, zoom, texto, objeto, mapa, número). Mais de 4 s parado = defeito. |
| Montagem | **skills do HyperFrames** (`hyperframes`, `hyperframes-cli`, `hyperframes-registry`, `media-use`). **Não usar `compose.py`** (só faz 1920x1080; foi removido desta cópia). |
| Música e efeitos | **só grátis**: biblioteca do HyperFrames (`media-use`), Pixabay, YouTube Audio Library. Guardar a fonte/licença de cada arquivo em `$W/creditos.txt`. Nunca música de outro Reel ou de artista sem licença. |
| Entrega | `renders/<nome>.mp4` (fora do git). Só depois da aprovação do João o final é copiado para `Videos-Editados/<nicho>/` (regra do CLAUDE.md). |

A checagem `npx hyperframes check --safe-zone reels` usa uma faixa mais estreita (288–1248 px). Vale a do João
(220–1500); trate o aviso do `check` como alerta, não como erro, e confira no olho no snapshot.

## Fluxo por etapas (pare em cada uma)

O João aprova por etapas. **Não renderize o vídeo final sem a aprovação da Etapa 2.**

### Etapa 1: corte + legenda corrigida

```bash
mkdir -p "$W" && cp "<arquivo>" "$W/raw.mov"
ffprobe -v error -show_streams -show_format "$W/raw.mov"        # resolução, fps, rotação, duração, áudio
# Normaliza: 30 fps constante, keyframes densos (senão o render trava no seek)
ffmpeg -i "$W/raw.mov" -vf "fps=30" -c:v libx264 -crf 16 -g 30 -pix_fmt yuv420p -c:a aac -ar 48000 "$W/src.mp4"
ffmpeg -i "$W/src.mp4" -ac 1 -ar 16000 "$W/audio16k.wav"
npx hyperframes transcribe "$W/audio16k.wav" --engine parakeet --language pt -d "$W"   # grava $W/transcript.json
#   sem Hugging Face (nuvem): node scripts/transcribe-offline.mjs "$W/audio16k.wav" -d "$W"  (PR #2 do repo)
```

- Com fala: use o "Cut stage" da `youtube-edit` com os scripts daqui (`$SK/scripts/paper-cut.py`, `hand-cut.py`,
  `tighten-cut.py`, `dead-air.py`, `edge-audit.py`, `apply-cut.py`). Reel corta mais seco que YouTube: respiração
  máxima de 0,25 s entre frases, sem "é...", "né", repetição ou retomada.
- Sem fala (gameplay, tela, só música): o corte é por ação. Marque os momentos com `screen-activity.py` e escolha os
  trechos de 1 a 3 s que mostram algo acontecendo.
- Fonte horizontal: **recompor** (sujeito centrado, recorte que segue a ação ou tela empilhada), nunca esticar nem
  fazer crop no centro às cegas.
- Mostrar ao João: lista do corte (de/até, duração total) e **o texto da legenda já corrigido** em pt-BR, bloco a
  bloco, com o tempo de cada bloco e quantas palavras (regra de palavras do ESTILO.md). Erros do Parakeet
  (nomes próprios, marcas, números) corrigidos à mão e listados.
- **Pare e espere a aprovação.**

### Etapa 2: roteiro segundo a segundo + imagens

- Tabela com uma linha por momento: `tempo | o que se ouve | o que se vê (cena, texto, legenda) | movimento/câmera | som`.
  Confira que nenhuma janela de 4 s fica sem mudança e que o quadro 0 funciona como capa.
- Monte a composição HyperFrames 1080x1920 (`npx hyperframes init "$W/hf" --skip-skills`, `data-width="1080"`
  `data-height="1920"` `data-fps="30"`). Antes de desenhar à mão um efeito, título ou legenda, procure no registry
  (`hyperframes-registry`).
- `npx hyperframes lint`, `npx hyperframes check`, depois `npx hyperframes snapshot --at <t1,t2,...>` nos momentos
  principais (quadro 0, gancho, cada virada, CTA). Leia cada PNG: texto dentro da área segura, legível no celular,
  sem corte, sem sobreposição.
- Mostrar ao João: o roteiro + as imagens (contact sheet). **Pare e espere a aprovação.**

### Etapa 3: render (só depois do "aprovado")

```bash
mkdir -p renders
npx hyperframes render --quality delivery -o "$W/render.mp4"
# Re-encode/tag final: 30 fps, H.264 yuv420p, AAC, BT.709 (o render deixa as tags como "unknown")
ffmpeg -i "$W/render.mp4" -vf "fps=30,format=yuv420p" -c:v libx264 -crf 18 -preset slow -profile:v high \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 192k -ar 48000 -movflags +faststart \
  "renders/<nome>.mp4"
python3 "$SK/scripts/check-reel.py" "renders/<nome>.mp4"     # código 1 = não entregue
```

- Depois do check: extrair 4 a 6 quadros do arquivo final e olhar (cor, texto, capa), conferir o volume
  (voz em torno de -14 LUFS, pico abaixo de -1 dB).
- Na nuvem não tem GPU: um Reel de 30 s simples leva alguns minutos; com muito vídeo de fundo pode passar de 10 min.
  Avise antes e sugira rodar no PC do João se for longo.
- Entrega: o que foi feito, o que ficou de fora, como foi testado (saída do `check-reel.py` e quadros vistos).
- Final aprovado → copiar para `Videos-Editados/<nicho>/` (Seguros, Marketing-Digital, IA-e-Automacao, Outros;
  nicho novo só perguntando). Nunca commitar vídeo.

## O que vem da youtube-edit (e o que não vem)

- **Vem:** os scripts de corte e checagem, as regras de som (silêncio por padrão, som só quando algo na tela faz
  aquele barulho, normalizar antes de mixar), as armadilhas de render e a doutrina de "ler o vídeo, não só a
  transcrição". Consulte `.claude/skills/youtube-edit/SKILL.md` para esses trechos.
- **Não vem:** 4K, `compose.py` e o `storyboard.json` dele, o visual de vidro claro com DM Sans, a câmera ancorada na
  cabeça como regra fixa e o inglês. O visual é o do `ESTILO.md`.

## Mantendo a skill do João

- Nota do João que vale para sempre ("legenda maior", "sem whoosh") → vira uma regra curta no `ESTILO.md` (na seção
  certa, ou em "Notas" com a data). Regra nova que contradiz uma antiga substitui a antiga.
- Formato que deu certo → vira uma receita na seção 4 do `ESTILO.md`.
- Testes dos scripts: `cd $SK/scripts && python3 -m unittest tests`.
