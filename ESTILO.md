# Guia de produção dos vídeos do @bernchick

## Formato
- Vertical 9:16, 1080x1920, 30 fps, MP4 (H.264 + AAC), 35 a 70 segundos.
- Desenho em código com cairocffi (fonte Inter), no estilo de `ferramentas/ep1_motor.py`:
  fundo em gradiente roxo escuro (#241a46 → #0e0b1c), selo amarelo no topo com o nome da série e o episódio,
  personagem animado com rosto (olhos, boca, humor muda por cena), balão de fala branco com o rótulo do personagem,
  etiqueta colorida embaixo com a etapa ("1/4 ADMISSÃO"), cena final com "Próximo episódio" + "Segue pra não perder" + pedido de comentário.
- O personagem é a própria peça ou coisa do tema, e ela se mexe de verdade (a peça funcionando de forma fiel).
- Humor leve, tom de conversa, a peça falando com o espectador ("você aí que só pisa no acelerador...").
- Explicação tecnicamente correta. Sem marcas, logos, personagens conhecidos ou pessoas reais.

## Áudio
- Narração: Kokoro (kokoro-onnx), voz `pm_alex`, velocidade 1.05, lang `pt-br` — ver `ferramentas/kok.py`.
  Modelo: https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx e voices-v1.0.bin.
- Cada cena dura a fala + 0,8 s; a fala entra 0,3 s depois do início da cena.
- Trilha original de `ferramentas/trilha.py` (pode variar bpm, acordes e semente por episódio), volume 0.32,
  abaixando sob a voz (sidechaincompress), fade in/out.
- Efeitos sonoros sintetizados quando cabem (ex.: "BUM" com ruído marrom + lowpass).
- Loudness final: loudnorm I=-14, TP=-1.5.

## Séries e pauta
- "Seu carro, se ele falasse": Ep. 1 motor (feito). Próximos: Ep. 2 turbo, Ep. 3 câmbio; depois embreagem, freio,
  radiador/arrefecimento, injeção eletrônica, alternador e bateria, suspensão, diferencial, vela e bobina, óleo do motor etc.
- O perfil também posta outros temas de humor (games, futebol, pesca), alternando com mecânica.
  Ex.: "Seu PC, se ele falasse" (PC com 8 GB de RAM sofrendo), "Pescador contando o tamanho do peixe",
  "Tipos de jogador na pelada de domingo" (sem citar clubes), "Expectativa x realidade no pesqueiro".
- Ritmo: ALTERNAR sempre — um de mecânica, o seguinte de outro nicho, e assim por diante (nunca dois de mecânica seguidos).
  Os outros nichos revezam entre si: games, futebol, pesca (um de cada vez, sem repetir o mesmo nicho em seguida).
  O perfil não é só de carro: cada nicho pode ter sua própria série com personagem falando (ex.: "Seu PC, se ele falasse",
  "A vara de pesca, se ela falasse", "A bola, se ela falasse"), no mesmo estilo visual e com a mesma voz.

## Legenda
- 1 linha engraçada + chamada para comentar + 5 a 7 hashtags do tema. Ex. do Ep. 1:
  "o pistão do teu carro trabalhando enquanto você só pisa no acelerador 😮‍💨🔧 comenta qual peça quer ver no próximo #mecanica #carros #motor #mecanicaautomotiva #curiosidades #humor"

## Publicação
- Subir o MP4 em `reels/` deste repositório (público) e publicar no Instagram pelo Windsor.ai com
  https://raw.githubusercontent.com/bernchick/videos/main/reels/ARQUIVO.mp4
- TikTok recusa esse link (só domínios verificados do Windsor): entregar o arquivo e a legenda para postar pelo app.
- Registrar cada post em `episodios.json`.

## Série "O parafuso que sobrou" (Parafusinho)
- Personagem próprio: um parafuso com rosto que sobrou na montagem do motor e roda o carro procurando de onde é.
- Código: `ferramentas/parafuso.py` (desenho), `parafuso_eps.py` (roteiros), `parafuso_mix.py` (mixagem), `musica.py` (trilha).
- Voz: pm_alex 1.05 pt-br com rubberband pitch=1.12 (voz mais aguda do personagem); boca sincronizada com a voz.
- 5 episódios prontos em reels/parafuso_*.mp4; `fila_parafuso.json` guarda os que faltam postar (1 por dia).
