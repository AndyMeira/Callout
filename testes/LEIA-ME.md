# Testes do Callout

Playwright e Chromium já vêm no ambiente. Cada medição roda bots contra bots sem desenhar, em outro navegador por processo: até 4 ao mesmo tempo numa máquina de 4 núcleos. Para medir outra versão, copie o repositório para uma pasta e use `CROOT=/pasta`.

| Arquivo | O que mede | Uso |
|---|---|---|
| `equilibrio.js` | quem vence, plant, 1ª morte, custo por passo | `node equilibrio.js MAPA SEG SAIDA.jsonl` e `python3 equilibrio.py SAIDA.jsonl` |
| `mira.js` | o bot já olhava para onde o inimigo aparece? em quanto tempo atira? | `node mira.js MAPA SEG pre_MAPA_1.json` e `python3 mira.py pre` |
| `olhar.js` | a mira de quem anda ou está parado bate com a dos prós no mesmo lugar? (`pros_olhar.json`: 16.530 instantes de 6 demos) | `node olhar.js MAPA METODO` |
| `granadas.js` | flash que cega, dano, colega entra atrás | `node granadas.js MAPA SEG pre_MAPA_1.json` e `python3 granadas.py pre` |
| `primeira.js` | primeira morte do round: parado, olhando para onde, onde | `node primeira.js MAPA SEG pasta/MAPA.1.json` e `python3 primeira.py pasta` |
| `fiscal.js` | joga como a pessoa joga e conta erros por regra (meu / rival) | `node fiscal.js MAPA LADO SEG pasta/MAPA_LADO.json` e `python3 fiscal.py pasta` |
| `igual.js` | duas versões jogam idêntico? (sorte fixa) | `node igual.js ARQUIVO.html MAPA 13 11` |
| `falas.js` | tudo o que o rádio fala, com sorte fixa: compara duas versões fala por fala | `node falas.js ARQUIVO.html MAPA LADO 9 SEMENTE SAIDA.json` |
| `prova.js` | ordens e granadas da tática saem | `node prova.js MAPA LADO tat\|real` |

`MAPA`: dust2 ou mirage. `LADO`: T ou CT.

## Limites para uma versão sair
- Regra escrita antes de medir. Não afrouxar, não repetir até dar certo.
- CT vence 45 a 55% na Dust2 (2.800 rounds ou mais) e 45 a 62,3% na Mirage (1.450 ou mais). Zero erros.
- Fiscal: nenhuma regra piora mais de 0,5 por 10 rounds. Custo por passo no máximo 5% maior.

## Referência dos prós (6 demos, 129 rounds)
| | Dust2 | Mirage |
|---|---|---|
| Já olhava para o lugar certo, TR / CT | 77 / 88% | 74 / 85% |
| Da linha limpa ao tiro, mira no lugar | 0,31 a 0,41 s | 0,31 a 0,41 s |
| Flash que cega um inimigo 1 s ou mais, TR / CT | 54 / 33% | 48 / 48% |
| TR atravessa a smoke do CT antes do plant | 10% (6 a 15) | 10% (6 a 15) |
| CT morre primeiro (765 mapas, 16.105 rounds) | 44% (43 a 45) | 43% (42 a 44) |
| Andando de fuzil, mira a até 15° de outros prós no mesmo lugar e rumo, TR / CT | 61 / 67% | 61 / 57% |
| Andando de fuzil, mira a até 15° do próprio rumo, TR / CT | 17 / 15% | 17 / 16% |
