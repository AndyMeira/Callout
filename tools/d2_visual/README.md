# Visual da Dust2 a partir dos arquivos do CS2

Gera `d2-full.bin` e `d2-lite.bin` (malha oficial simplificada, cor por material) usados pelo jogo no modo "planta limpa".

1. Baixar `game/csgo/maps/de_dust2.vpk` do CS2 (app 730, depot 2347770) — usamos `steam-user` (npm) com login anônimo.
2. Exportar o mundo com o Source2Viewer-CLI (ValveResourceFormat):
   `Source2Viewer-CLI -i de_dust2.vpk -f maps/de_dust2/world.vwrld_c -o out/ --gltf_export_format glb`
3. `glbload.py`: lê o `world.glb` (aplica as transformações dos nós) e grava `d2world.pkl` (nome, vértices, triângulos, em metros).
4. `mkbin.py`: tira fios/postes/vegetação, simplifica (fast_simplification), converte para coordenadas do jogo,
   pinta por material, marca o id de textura de cada vértice (classe pelo nome do nó) e separa o que fica sobre a rua (teto/arco).
   Uso: `python3 mkbin.py dust2|mirage`. Precisa de `gridnow_*.json` (grade do jogo: S, HT) e `navH_*.npy`.
   v315: peça em que o jogador pisa (degrau, piso) não é simplificada quando isso abre buraco no chão. Usa `grade_*.json` (`grade.js dust2|mirage`: chão do jogo por célula, nos dois andares).
5. `mkgame.py dust2|mirage`: fica só com a parte "base", compacta vértices e comprime (deflate-raw) → `d2-*.bin` / `mir-*.bin`.
6. `packtex.py`: com as partes do `pak01` do CS2 que têm as texturas (baixadas pelo `steam-user`), decodifica as texturas de cor
   (Source2Viewer-CLI `-d`), reduz para 512², realça o detalhe e monta uma tira vertical em JPEG → `d2-tex.jpg`, `mir-tex.jpg`
   (camada = id de material). O jogo monta um `DataTexture2DArray` e aplica projeção triplanar no shader (WebGL2).

Formato: `CLD3` + deflate-raw de `[nv, ni]` uint32, posições uint16 (x,z: q/65535·160−80; y: q/65535·60−20), cores uint8 RGB,
id de material uint8 (254 = sem textura, 255 = genérico: o shader escolhe chão/parede pela normal), preenchimento até 4 bytes, índices uint32.
(`CLD2` é o mesmo sem o id de material; o jogo aceita os dois.)
