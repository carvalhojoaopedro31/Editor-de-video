---
name: youtube-dark
description: Edita vídeo horizontal de canal dark do YouTube (sem ninguém falando para a câmera) com HyperFrames, em pt-BR. Narração (voz do João ou ElevenLabs) sobre gameplay do PS5, B-roll, mapas ou motion design. Use quando o João disser "edita o vídeo do canal", "monta o vídeo dark", "vídeo do Rota de Fuga", "junta a narração com a gameplay" ou mandar narração + gravações. Para youtuber falando para a câmera use a youtube-edit; para Reels use reels-edit ou reels-cortes.
---

# Editor de canal dark (YouTube, horizontal)

Monta vídeo de narração sem rosto: a voz conduz, a imagem troca a cada batida da fala. A `youtube-edit` foi feita para
quem fala para a câmera (matte, câmera ancorada na cabeça, corte de retomada); aqui nada disso se aplica.

Variáveis: `SK=".claude/skills/youtube-dark"`, `YE=".claude/skills/youtube-edit/scripts"` (scripts reaproveitados),
`W="$(mktemp -d)/<nome>"` (rascunho fora do repositório).

## 0. Antes de tudo

1. Ler `$SK/ESTILO.md` inteiro. Ele vence qualquer outra regra deste arquivo.
2. Conferir o que chegou: **narração** (wav/mp3/m4a), **roteiro** (opcional, ajuda a corrigir a transcrição),
   **gravações** (gameplay, B-roll, imagens). Faltando a narração, ela é gerada no ElevenLabs só com o "pode gerar" do
   João: custa crédito (~1 crédito por caractere) e o áudio não baixa pela nuvem (proxy bloqueia). Ele baixa no site e
   manda o arquivo.
3. Gameplay com mais de 400 MB não passa pela pasta do Projeto: cortar no PC dele em partes ou mandar só os trechos.

## Regras fixas (só o ESTILO.md muda isto)

| Item | Regra |
|---|---|
| Formato | 1920x1080, 30 fps, H.264 `yuv420p` + AAC 48 kHz, BT.709 com tags. 4K só renderizado no PC dele (nuvem não tem GPU). |
| Idioma | tudo em pt-BR. Transcrição `--engine parakeet --language pt`, corrigida pelo roteiro. Texto na tela revisado. |
| Gancho | os primeiros 5 a 10 s mostram o resultado ou a pergunta do vídeo; o quadro 0 já é imagem forte (vira opção de miniatura). Nada de logo, vinheta ou "fala, galera" antes do gancho. |
| Ritmo | a imagem troca a cada batida da narração: **3 a 6 s** por plano. Mais de 8 s no mesmo plano só com movimento interno (zoom lento, mapa crescendo). |
| Áudio | narração em -14 LUFS (pico abaixo de -1 dB). Som do jogo baixo (-22 dB) ou mudo. **Rádio do jogo desligado** (música licenciada gera reivindicação). Música só grátis (biblioteca do HyperFrames, YouTube Audio Library, Pixabay), 16 a 20 dB abaixo da voz. |
| Conteúdo | só gameplay gravado pelo João; nunca de outro criador. Sem final do jogo nem virada de história (regra da Rockstar). |
| Entrega | `renders/<nome>.mp4` (fora do git); final aprovado vai para `Videos-Editados/<nicho>/`. |

## Fluxo por etapas (pare em cada uma)

### Etapa 1: narração em batidas + plano de imagens

```bash
mkdir -p "$W" && ffmpeg -i narracao.m4a -ac 1 -ar 16000 "$W/narracao16k.wav" && ffmpeg -i narracao.m4a -ar 48000 "$W/narracao.wav"
npx hyperframes transcribe "$W/narracao16k.wav" --engine parakeet --language pt -d "$W"      # $W/transcript.json
#   sem Hugging Face: node scripts/transcribe-offline.mjs "$W/narracao16k.wav" -d "$W"  (PR #2)
python3 "$SK/scripts/narration-beats.py" --transcript "$W/transcript.json" --out-dir "$W" --max 6   # beats.json + BEATS.md
for g in gameplay*.mp4; do python3 "$YE/screen-activity.py" --video "$g" --out "$W/act-${g%.mp4}.json"; done
python3 "$SK/scripts/pick-footage.py" --beats "$W/beats.json" --activity gameplay1.mp4="$W/act-gameplay1.json" \
  --out "$W/edl.json" --shot-max 5 --avoid gameplay1.mp4:0-15        # tire menus, loading e tela preta
```

- `pick-footage.py` dá um rascunho pelo movimento. **Revisar no olho**: tirar um quadro de cada plano
  (`ffmpeg -ss <src_start+1> -i <arquivo> -frames:v 1`) e trocar o que não combina com a frase (fala de carro, mostra
  carro). O que a fala cita tem que estar na tela na hora em que é dita.
- Batida que pede algo que a gameplay não tem (mapa, número, comparação, lista) vira card ou motion na Etapa 2.
- Mostrar ao João: `BEATS.md` corrigido + a lista de planos (batida, frase, trecho escolhido, quadro) e o que vai
  virar motion. **Parar e esperar a aprovação.**

### Etapa 2: base + camada de motion + imagens dos momentos

```bash
python3 "$SK/scripts/base-from-edl.py" --edl "$W/edl.json" --narration "$W/narracao.wav" --out "$W/base.mp4" --game-db -22
```

- Composição HyperFrames 1920x1080 a 30 fps com `base.mp4` como vídeo de fundo (`npx hyperframes init "$W/hf"
  --skip-skills`). Por cima: título do gancho, cards de número/lista, mapa, setas, nome de lugar, legenda (se o
  ESTILO pedir). Antes de desenhar à mão, procurar no `hyperframes-registry`.
- Cada elemento entra **na palavra** (`phrase-times.py` da youtube-edit dá o tempo exato) e sai antes do próximo.
- `npx hyperframes lint`, `check`, `snapshot --at` no quadro 0, no gancho, em cada card e no final. Ler cada PNG.
- Mostrar ao João: roteiro segundo a segundo (`tempo | fala | imagem | texto/card | som`) + as imagens.
  **Parar e esperar a aprovação.**

### Etapa 3: render (só depois do "aprovado")

```bash
npx hyperframes render --quality delivery -o "$W/render.mp4"
ffmpeg -i "$W/render.mp4" -c:v libx264 -crf 18 -preset slow -pix_fmt yuv420p -r 30 -color_primaries bt709 \
  -color_trc bt709 -colorspace bt709 -c:a aac -b:a 192k -movflags +faststart "renders/<nome>.mp4"
python3 "$YE/verify-render.py" --render "renders/<nome>.mp4" --res 1920x1080 --min-mbps 32 --index "$W/hf/index.html"
```

- 10 min de vídeo na nuvem é render lento (CPU, sem GPU): avisar e propor rodar no PC dele ou por partes
  (`window-patch.py`) antes de começar.
- Entrega: o que foi feito, o que ficou de fora, como testou (saída do verify, quadros vistos, loudness medido).

## Dicas que valem ouro aqui

- **Prova visual > narração.** Se a voz diz "olha o que acontece", a coisa tem que acontecer na tela nesse segundo.
- **Variedade de plano.** Não repetir a mesma rua/carro/ângulo em sequência; o `--gap` do `pick-footage.py` evita
  reusar trecho, o olho evita repetir assunto.
- **Conteúdo inautêntico (YouTube):** o risco é vídeo genérico em série, não voz de IA. Cada vídeo precisa de opinião,
  teste ou descoberta do João; o editor não "enche linguiça" com gameplay solto.
- **Miniatura:** separar 3 quadros candidatos durante a Etapa 2 (ação no auge, rosto do personagem, contraste alto).

## Mantendo a skill

- Nota do João que vale para sempre → regra curta no `ESTILO.md` (seção certa ou "Notas" com data).
- Testes: `cd $SK/scripts && python3 -m unittest tests`.
