"""Gera a grade de movimento da Mirage (256x256, célula 0,6 m) a partir do nav
mesh oficial do CS2.

  python tools/build_mirage_grid.py NAV.json GRADE_ANTIGA.json SAIDA.json

Regras:
- célula livre = a até 0,45 m de uma área do nav (o nav marca onde fica o CENTRO
  do jogador; o jogo põe a folga do corpo por conta própria);
- altura = plano da área (mínimos quadrados nos cantos);
- dois andares: onde a grade antiga era livre fica o andar mais perto da altura
  antiga (mantém as rotas); onde era parede fica o andar de cima (Escadas,
  Varanda...);
- só fica livre o que se alcança a pé dos spawns (sobe até 1,35 m por passo);
- buraco pequeno e fechado no nav = caixa/pilar ('3'), resto = parede ('#').
"""
import json, sys, base64, math
from collections import deque
import numpy as np
from shapely.geometry import Polygon, Point
from shapely.strtree import STRtree

NAV, OLD, OUT = sys.argv[1:4]
N, CELL, HALF = 256, 0.6, 76.8
nav = json.load(open(NAV))
old = json.load(open(OLD))
oHT = np.array(old["HT"], dtype=np.float32).reshape(N, N)
oS = np.array(old["S"], dtype=np.uint8).reshape(N, N)


def g(x, y, z):
    return ((x + 3230) / 5120 * 153.6 - 76.8, 0.03 * z + 10.5829, (1713 - y) / 5120 * 153.6 - 76.8)


polys, planes = [], []
for a in nav:
    pts = [g(*p) for p in a["c"]]
    if len(pts) < 3:
        continue
    poly = Polygon([(p[0], p[2]) for p in pts]).buffer(0)
    if poly.is_empty or poly.area < 1e-4:
        continue
    A = np.array([[p[0], p[2], 1] for p in pts]); b = np.array([p[1] for p in pts])
    pl = np.linalg.lstsq(A, b, rcond=None)[0]
    polys.append(poly); planes.append(pl)
tree = STRtree(polys)
R = 0.45
# a grade antiga foi feita na escala da Dust2 (4,4 em vez de 5,0): 14% maior e
# deslocada. Célula nova (r,c) -> célula antiga equivalente:
SC, DC, DR = 1.14, -3.75, -0.5
def oldrc(r, c):
    oc = int(math.floor((c + .5 - 128) * SC + 128 + DC)); orr = int(math.floor((r + .5 - 128) * SC + 128 + DR))
    return min(N - 1, max(0, orr)), min(N - 1, max(0, oc))

new_h = np.zeros((N, N), np.float32)
free = np.zeros((N, N), bool)
multi = 0
for r in range(N):
    z = (r + 0.5) * CELL - HALF
    for c in range(N):
        x = (c + 0.5) * CELL - HALF
        pt = Point(x, z)
        cand = []
        for i in tree.query(pt.buffer(R)):
            d = polys[i].distance(pt)
            if d <= R:
                px, pz = (x, z) if d == 0 else polys[i].exterior.interpolate(polys[i].exterior.project(pt)).coords[0]
                pl = planes[i]
                cand.append((pl[0] * px + pl[1] * pz + pl[2], d))
        if not cand:
            continue
        hs = sorted(h for h, _ in cand)
        levels = [[hs[0]]]
        for h in hs[1:]:
            if h - levels[-1][-1] > 1.0:
                levels.append([h])
            else:
                levels[-1].append(h)
        lv = [max(l) for l in levels]   # topo de cada andar
        if len(lv) > 1:
            multi += 1
        orr, occ = oldrc(r, c)
        if oS[orr, occ] != 1:
            h = min(lv, key=lambda v: abs(v - oHT[orr, occ]))
        else:
            h = lv[-1]
        new_h[r, c] = h
        free[r, c] = True

# alcance a pé a partir dos spawns (8 vizinhos, sobe <= 1,35, desce qualquer altura)
def cell(cx, cr):   # coordenada grossa antiga (128) -> célula nova
    x = ((cx + .5) * 1.2 - HALF + 2.25) / SC; z = ((cr + .5) * 1.2 - HALF + 0.3) / SC
    return int((x + HALF) / CELL), int((z + HALF) / CELL)

seeds = [cell(115, 38), cell(118, 47), cell(34, 88), cell(37, 98)]
seen = np.zeros((N, N), bool)
dq = deque()
for c, r in seeds:
    # semente: célula livre mais próxima
    best = None
    for rr in range(r - 6, r + 7):
        for cc in range(c - 6, c + 7):
            if 0 <= rr < N and 0 <= cc < N and free[rr, cc]:
                d = (rr - r) ** 2 + (cc - c) ** 2
                if best is None or d < best[0]:
                    best = (d, rr, cc)
    seen[best[1], best[2]] = True; dq.append((best[1], best[2]))
while dq:
    r, c = dq.popleft()
    for dr in (-1, 0, 1):
        for dc in (-1, 0, 1):
            rr, cc = r + dr, c + dc
            if (dr or dc) and 0 <= rr < N and 0 <= cc < N and free[rr, cc] and not seen[rr, cc]:
                if new_h[rr, cc] - new_h[r, c] <= 1.35:
                    seen[rr, cc] = True; dq.append((rr, cc))
unreach = free & ~seen
print("livres", int(free.sum()), "alcançáveis", int(seen.sum()), "ilhas", int(unreach.sum()), "células com 2 andares", multi)

# parede x caixa: componentes do que não é livre
walk = seen
S = np.ones((N, N), np.uint8)
S[walk] = 0
lab = -np.ones((N, N), np.int32); comps = []
for r in range(N):
    for c in range(N):
        if walk[r, c] or lab[r, c] >= 0:
            continue
        q = [(r, c)]; lab[r, c] = len(comps); border = False; k = 0
        while k < len(q):
            a, b = q[k]; k += 1
            if a in (0, N - 1) or b in (0, N - 1):
                border = True
            for da, db in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                aa, bb = a + da, b + db
                if 0 <= aa < N and 0 <= bb < N and not walk[aa, bb] and lab[aa, bb] < 0:
                    lab[aa, bb] = lab[r, c]; q.append((aa, bb))
        comps.append((len(q), border, q))
nbox = 0
for n, border, q in comps:
    if not border and n <= 110:
        nbox += 1
        for a, b in q:
            S[a, b] = 3
print("caixas/pilares", nbox)

# altura das paredes/caixas: herda a do vizinho livre (o jogo suaviza depois)
H = new_h.copy()
H[~walk] = 0
HMAX = float(max(14.0, math.ceil(H.max() + .5)))
q = deque((r, c) for r in range(N) for c in range(N) if walk[r, c]); got = walk.copy()
while q:
    r, c = q.popleft()
    for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        rr, cc = r + dr, c + dc
        if 0 <= rr < N and 0 <= cc < N and not got[rr, cc]:
            got[rr, cc] = True; H[rr, cc] = H[r, c]; q.append((rr, cc))
Hq = np.clip(np.round(np.clip(H, 0, HMAX) / HMAX * 255), 0, 255).astype(np.uint8)
oldrows = old.get("rows")
rows = []
for r in range(N):
    s = []
    for c in range(N):
        v = S[r, c]
        ch = '#' if v == 1 else '3' if v == 3 else ' '
        if ch == ' ' and oldrows and oldrows[oldrc(r, c)[0]][oldrc(r, c)[1]] == ',':
            ch = ','
        s.append(ch)
    rows.append(''.join(s))
HTf = np.clip(H, 0, HMAX)
json.dump({"N": N, "HT": [round(float(v), 3) for v in Hq.astype(np.float32).ravel() / 255 * HMAX], "S": [int(v) for v in S.ravel()]}, open(OUT.replace('.json', '_grid.json'), 'w'))
json.dump({"rows": rows, "ht": base64.b64encode(Hq.tobytes()).decode(), "hmax": HMAX,
           "neg": float(min(0, new_h[walk].min()))}, open(OUT, "w"))
print("hmax", HMAX, "min h", float(new_h[walk].min()))
