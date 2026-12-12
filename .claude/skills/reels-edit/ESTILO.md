# ESTILO.md (fonte única do estilo do João)

> Vence qualquer outra regra das skills `reels-edit` e `reels-cortes` e das skills do HyperFrames. Ler inteiro antes de cada edição.
> **Versão 0 (11/12/2026).** Feita a partir de 2 referências: gravações de tela de um carrossel de exemplos de motion
> design feitos com Claude ("História estilo Vox" sobre Gêngis Khan e "Sua loja em comercial", campanha conceitual do
> Mercado Livre Full), repostado no story do @apolice_seg. As duas não têm narração nem legenda: tudo que fala de voz e
> legenda abaixo é **padrão proposto**, marcado com (a confirmar), até o João aprovar ou corrigir num vídeo real.

## 1. O estilo em uma frase

Motion design editorial de 15 a 30 s: um objeto ou ideia por vez, grande e recortado no centro, que **se transforma
na próxima cena** a cada 1 a 3 s, com tipografia pesada, paleta de 2 cores + 1 de destaque e fechamento com a marca.

## 2. Princípios (o porquê de cada regra)

1. **Um herói por vez.** No celular o olho não tem tempo de escolher; um objeto grande no centro é lido em meio segundo.
2. **Continuidade em vez de corte seco.** Nas duas referências o elemento viaja: o tênis vira card de compra, a caixa,
   a porta, a entrega; o mapa dá zoom, a data vira retrato, o território cresce. Quem vê quer saber "no que isso vira",
   e isso segura o dedo.
3. **Mudança visível a cada 1 a 3 s.** Medido nas referências: viradas grandes em média a cada ~1,6 s (comercial) e
   ~2,5 s (história), com movimento contínuo entre elas. Nunca mais de 4 s parado.
4. **Texto curto e enorme.** 1 a 3 palavras por tela ("Seu próximo", "Do clique", "1206", "GÊNGIS KHAN"). Texto é
   título, não parágrafo: o que precisa ser lido em 1 s.
5. **Paleta pequena, um destaque com função.** Fundo + tinta + 1 cor que sempre significa a mesma coisa (o verde é a
   marca/benefício; o vermelho é o território/crescimento). Destaque usado em todo lugar deixa de destacar.
6. **Profundidade barata.** Recorte + sombra suave + paralaxe leve dão "produção cara" sem 3D.
7. **Prova real > desenho.** Produto real, mapa real, retrato histórico real. Desenha só o que não tem fonte.
8. **Fecha com a marca e uma ordem.** Última cena = logo/selo + frase-promessa + CTA curto ("Procure pelo selo Full").

## 3. O visual

### Cores (dois kits; escolha um por vídeo, não misture)

| Kit | Fundo | Tinta (texto) | Destaque 1 | Destaque 2 | Apoio |
|---|---|---|---|---|---|
| **Comercial** (produto, serviço, oferta) | amarelo `#FFE600` | azul-marinho `#2D3277` | verde `#00A650` (marca, benefício, "Full") | branco `#FFFFFF` (cards) | papelão `#B07A45`, sombra `rgba(0,0,0,.18)` |
| **Editorial** (história, explicação, dados) | papel `#E9DFCB` com textura sutil | preto `#141414` | vermelho `#C8432F` (crescimento, perigo) | marca-texto `#F2CE4E` (atrás de data/nome) | linhas de mapa `#8FA3AD`, etiquetas `#FFFFFF` |

Cores medidas nos quadros das referências e arredondadas (amarelo lido `#FBE100`, marinho `#2F3572`, vermelho
`#C5463A`, papel `#E7DDC9`). Para a marca própria do João, trocar só a linha do kit, nunca o princípio 5.

### Fontes (todas livres, Google Fonts)

- **Títulos e chamadas:** Poppins ExtraBold/Black (o "Do clique" é Poppins ExtraBold Itálico); números e datas no kit
  editorial: **Playfair Display Black** (o "1206" serifado).
- **Etiquetas** (nome, lugar, data pequena): Poppins Bold em CAIXA ALTA, 22 a 28 px, sobre retângulo branco com leve
  rotação (-2° a 2°) e sombra curta.
- **Legenda:** Poppins ExtraBold (a confirmar).

### Legenda (a confirmar no primeiro vídeo com voz)

- Tamanho: 64 a 72 px, contorno ou sombra escura de 6 px para ler em qualquer fundo.
- Posição: centralizada em x 540, linha de base entre **y 1250 e 1350** (dentro da área segura 220–1500, abaixo do herói).
- Palavras: **2 a 4 por bloco, 1 linha** (no máximo 2), trocando no ritmo da fala; a palavra-chave do bloco na cor de destaque.
- Corrigida à mão (nomes, marcas, números por extenso só quando falados assim). Nunca legenda em cima do herói.

### Título de abertura

- Entra no quadro 0 ou até 0,5 s: 1 a 3 palavras, 110 a 150 px, tinta do kit, alinhado à esquerda em x 60–80, y ~300
  ("Seu próximo..."), ou número gigante (180 a 220 px) com marca-texto atrás (kit editorial).
- Pode se completar em etapas ("Seu" → "Seu próximo" → "Seu próximo favorito.") enquanto o herói troca embaixo.

### Câmera

- Zoom de abertura de perto para longe (mapa: começa no detalhe, recua até o território).
- Push-in lento (100 → 108% em 2 a 4 s) no herói parado; nunca mais de 4 s sem mudança de escala ou posição.
- Transição por **match** (o objeto vira o próximo) ou **slide com rastro** (linhas de velocidade, como a caixa
  passando). Sem flip 3D, sem quique exagerado, sem whoosh em texto.
- Entradas 0,3 a 0,45 s `power3.out`; saídas 0,25 a 0,35 s `power2.in`.

### Ritmo

- Virada grande a cada **1,5 a 3 s**; algo se mexendo o tempo todo entre as viradas.
- Duração alvo: 15 s (motion puro) a 30–45 s (com fala). Reel acima de 60 s só se o conteúdo pagar.

### Som

- Música grátis (biblioteca do HyperFrames, Pixabay, YouTube Audio Library) com batida marcada; viradas no tempo da
  batida quando der.
- Efeito só quando algo na tela faz aquele barulho (caixa caindo, clique, carimbo no mapa, "pop" do logo). Nada de
  whoosh em texto. Normalizar cada efeito a -3 dBFS antes de mixar.
- Com voz: voz em ~-14 LUFS, música abaixada ~16 dB sob a voz.

## 4. Formatos e receitas

**Comercial de produto/serviço (15 s, kit Comercial)**
0–1,5 s título "Seu próximo..." + produto 1 → 1,5–3 s troca de produto (3 produtos em sequência no centro) →
3–5 s produto vira card da loja/preço → 5–6 s "compra confirmada"/benefício → 6–8 s logo do benefício →
8–12 s jornada (caixa anda, "Do clique", "à sua porta", porta abre) → 12–15 s lockup: marca + promessa + CTA.

**História / explicação estilo Vox (15–30 s, kit Editorial)**
0–2 s detalhe de mapa antigo, câmera recua → 2–4 s região contornada + data gigante com marca-texto →
4–7 s retrato recortado + etiqueta com o nome ("NOME DE NASCIMENTO" → "TEMÜJIN") → 7–9 s etiqueta troca
(o nome vira o título) → 9–14 s território cresce em vermelho, ano mudando no canto (1206 → 1209 → 1223), setas e
rótulos de lugar → fim: o número ou a frase que fecha a história.

**Lista (Top N, 20–40 s)** (a confirmar)
Gancho com o número ("3 erros que...") no quadro 0 → cada item 3 a 6 s: número grande + 1 imagem herói + 2 a 4
palavras → item mais forte por último → CTA "comenta PALAVRA".

**Tutorial / passo a passo (30–45 s)** (a confirmar)
Resultado final no quadro 0 (prova antes do método) → passos numerados, 1 por tela, tela gravada com zoom no ponto
clicado → resultado de novo + CTA.

**Fala para câmera (talking head)** (a confirmar)
Corte seco sem respiração, punch-in 100 → 115% nas frases-chave, legenda pela regra acima, 1 elemento de motion
(número, logo, print) a cada 3 a 4 s ocupando a metade de cima.

## 5. O que eu NUNCA faço

- Nunca começo com tela preta, logo sozinho, "oi, gente" ou saudação.
- Nunca deixo mais de 4 s sem nada mudando.
- Nunca ponho texto ou legenda fora de y 220–1500 / x 60–940.
- Nunca uso parágrafo na tela; mais de 6 palavras numa tela é roteiro mal cortado.
- Nunca misturo os dois kits de cor nem uso mais de 1 destaque por tela.
- Nunca uso música ou efeito pago, de outro Reel ou sem licença.
- Nunca uso whoosh em texto, flip 3D ou transição de "PowerPoint".
- Nunca entrego 4K, 60 fps ou HEVC: é 1080x1920, 30 fps, H.264/AAC, BT.709.
- Nunca republico trabalho de outro criador (inclusive as referências): referência serve para estudar a gramática.
- Nunca deixo texto em inglês ou com erro de português na tela.

## 6. Notas (cresce a cada vídeo)

- 12/12/2026: este arquivo passa a valer também para a `reels-cortes` (cortes de vídeo do YouTube). No modo `fit` (gameplay no meio, fundo desfocado), título fica acima do vídeo e legenda abaixo, ambos dentro de 220–1500.

- 11/12/2026: versão 0 escrita a partir de 2 referências sem voz e sem legenda. Itens "(a confirmar)" dependem do
  primeiro Reel com fala. As referências são de outro criador e de uma marca real (Mercado Livre); não entram no repo.
