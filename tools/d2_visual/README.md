# Visual da Dust2 a partir dos arquivos do CS2

Gera `d2-full.bin` e `d2-lite.bin` (malha oficial simplificada, cor por material) usados pelo jogo no modo "planta limpa".

1. Baixar `game/csgo/maps/de_dust2.vpk` do CS2 (app 730, depot 2347770) — usamos `steam-user` (npm) com login anônimo.
2. Exportar o mundo com o Source2Viewer-CLI (ValveResourceFormat):
   `Source2Viewer-CLI -i de_dust2.vpk -f maps/de_dust2/world.vwrld_c -o out/ --gltf_export_format glb`
3. `glbload.py`: lê o `world.glb` (aplica as transformações dos nós) e grava `d2world.pkl` (nome, vértices, triângulos, em metros).
4. `mkbin.py`: tira fios/postes/vegetação, simplifica (fast_simplification), converte para coordenadas do jogo,
   pinta por material e separa o que fica sobre a rua (teto/arco). Precisa de `gridnow_dust2.json` (grade do jogo: S, HT).
5. `mkgame.py`: fica só com a parte "base", compacta vértices e comprime (deflate-raw) → `d2-full.bin`, `d2-lite.bin`.

Formato: `CLD2` + deflate-raw de `[nv, ni]` uint32, posições uint16 (x,z: q/65535·160−80; y: q/65535·60−20), cores uint8 RGB, preenchimento até 4 bytes, índices uint32.
