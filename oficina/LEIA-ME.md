# Oficina — série de histórias animadas do @bernchick

Desde 20/12/2026 o perfil posta **somente esta série de história**. As postagens automáticas antigas
(3x ao dia) e o especial de Natal foram desligados a pedido do dono do perfil.

## Como os episódios são feitos
1. **Imagens dos personagens e cenas:** geradas pelo dono no ChatGPT (estilo 3D tipo Pixar, vertical 9:16, sem logos).
2. **Animação:** cada cena gerada no Gemini/Google Flow (Veo), ~8–10 s por cena, já com as falas em português.
   O Gemini e o ChatGPT têm limite diário de geração.
3. **Montagem:** `ferramentas/montar.py CONFIG.json` junta os clipes, corta trechos com erro, sobe para 1080p,
   põe título na abertura, música baixa e o final.
   - Padrão pedido pelo dono: **sem legenda, sem pedido de "segue o perfil"**; o final mostra só
     **"SEGUE PRA VER A PARTE 2"** (ou a próxima parte). Episódios com **~1:20**.
   - Volume final −14 LUFS, pico abaixo de −1,5 dBTP.

## Estado em 20/12/2026
- `aposta_cronometro/fila_oficina.py` — **próxima história a gerar: "A Aposta do Cronômetro"**, 9 cenas (~1:24),
  com os personagens **Boca Abertinha** (rapaz, cabelo bagunçado, regata branca, short roxo, pano de microfibra),
  **Bernardinho** (pintinho amarelo mecânico, boné vermelho pra trás, macacão azul),
  **Neném** (vira-lata caramelo pequeno, orelha caída) e **Cara de Pato** (rival magro, cabelo lambido, nariz comprido,
  sorriso torto, jaqueta preta). Os personagens se chamam pelo nome nas falas.
  Uso: `python fila_oficina.py status` / `next` / `set-status S01 aprovado --output clips/S01.mp4`.
- `galo_cromado/` — história anterior ("O Desafio do Galo Cromado"): trailer pronto, prévia da Parte 1 (cenas 1–3)
  e os clipes brutos do Gemini.
- `ep_classico/` — episódio "O resgate do clássico" (imagens do ChatGPT animadas com câmera virtual, vozes clonadas).
- `personagens/` — fichas de personagem, estilos testados e o pôster feito no ChatGPT.

A voz clonada do dono **não** fica neste repositório (ele é público).
