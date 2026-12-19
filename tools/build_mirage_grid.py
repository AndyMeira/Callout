"""Gera a grade de movimento da Mirage (256x256, célula 0,6 m) em DOIS ANDARES a
partir do nav mesh oficial do CS2 (áreas, conexões e escadas de mão).

  python tools/build_mirage_grid.py NAV2.json GRADE_ANTIGA.json SAIDA.json

NAV2.json: lista de áreas {id, c:[[x,y,z] Hammer], p:lugar, n:[conexões],
la:[escadas acima], lb:[escadas abaixo]} (exportada com awpy.NavMesh).

Regras:
- só entram áreas alcançáveis a pé dos spawns pelo grafo do nav (sobe até
  1,35 m por conexão, desce até 4,2 m; escada de mão liga os dois lados) —
  topo de caixa só de pulo fica de fora;
- célula livre = a até 0,45 m de uma área (o nav marca o CENTRO do jogador;
  o jogo põe a folga do corpo);
- andares: alturas da célula separadas por mais de 2 m. Camada 0 = andar de
  baixo, camada 1 = andar de cima; célula de um andar só é igual nas duas;
- buraco pequeno e fechado = caixa/pilar ('3'), resto = parede ('#').
"""
import json, sys, base64, math
from collections import deque, defaultdict
import numpy as np
from shapely.geometry import Polygon, Point
from shapely.strtree import STRtree
from shapely.ops import nearest_points

NAV, OLD, OUT = sys.argv[1:4]
N, CELL, HALF = 256, 0.6, 76.8
R, GAP, UP, DOWN = 0.45, 2.0, 1.35, 4.2
nav = json.load(open(NAV))
old = json.load(open(OLD))
SC, DC, DR = 1.14, -3.75, -0.5   # grade antiga (escala errada) -> nova, só para o tom ',' do chão


def g(p):
    return ((p[0] + 3230) / 5120 * 153.6 - 76.8, 0.03 * p[2] + 10.5829, (1713 - p[1]) / 5120 * 153.6 - 76.8)


A = {}
for a in nav:
    pts = [g(p) for p in a["c"]]
    poly = Polygon([(p[0], p[2]) for p in pts]).buffer(0)
    if poly.is_empty or poly.area < 1e-4:
        continue
    M = np.array([[p[0], p[2], 1] for p in pts])
    pl = np.linalg.lstsq(M, np.array([p[1] for p in pts]), rcond=None)[0]
    A[a["id"]] = dict(poly=poly, pl=pl, n=a["n"], la=a["la"], lb=a["lb"], p=a["p"])


def hat(i, x, z):
    pl = A[i]["pl"]
    return pl[0] * x + pl[1] * z + pl[2]


lad = defaultdict(lambda: {"b": [], "t": []})
for i, a in A.items():
    for l in a["la"]:
        lad[l]["b"].append(i)
    for l in a["lb"]:
        lad[l]["t"].append(i)


def step_ok(i, j):
    p, q = nearest_points(A[i]["poly"], A[j]["poly"])
    ha, hb = hat(i, p.x, p.y), hat(j, q.x, q.y)
    return hb - ha <= UP and ha - hb <= DOWN


def find(x, z, h):
    best = None
    for i, a in A.items():
        if a["poly"].distance(Point(x, z)) < .3:
            d = abs(hat(i, x, z) - h)
            if best is None or d < best[0]:
                best = (d, i)
    return best[1]


seeds = [find(57.6, -19.6, 4.7), find(-26.9, 18.8, 4.0)]
seen = set(seeds); q = list(seeds)
while q:
    i = q.pop()
    nb = [j for j in A[i]["n"] if j in A and step_ok(i, j)]
    for l in A[i]["la"] + A[i]["lb"]:
        nb += [j for j in lad[l]["b"] + lad[l]["t"] if j != i]
    for j in nb:
        if j not in seen:
            seen.add(j); q.append(j)
ids = sorted(seen)
json.dump(ids, open(OUT.replace(".json", "_reach.json"), "w"))   # áreas alcançáveis (para o gerador da cidade)
print("áreas", len(A), "alcançáveis", len(ids))
tree = STRtree([A[i]["poly"] for i in ids])

H = np.zeros((2, N, N), np.float32)
F = np.zeros((2, N, N), bool)
nlev = defaultdict(int)
for r in range(N):
    z = (r + .5) * CELL - HALF
    for c in range(N):
        x = (c + .5) * CELL - HALF
        pt = Point(x, z); hs = []
        for k in tree.query(pt.buffer(R)):
            i = ids[k]; poly = A[i]["poly"]; d = poly.distance(pt)
            if d <= R:
                if d == 0:
                    hs.append(hat(i, x, z))
                else:
                    px, pz = poly.exterior.interpolate(poly.exterior.project(pt)).coords[0]
                    hs.append(hat(i, px, pz))
        if not hs:
            continue
        hs.sort(); lv = [[hs[0]]]
        for h in hs[1:]:
            if h - lv[-1][-1] > GAP:
                lv.append([h])
            else:
                lv[-1].append(h)
        nlev[len(lv)] += 1
        lo, hi = max(lv[0]), max(lv[-1])
        H[0, r, c], H[1, r, c] = lo, hi
        F[0, r, c] = F[1, r, c] = True
print("células por nº de andares", dict(nlev))

# escadas de mão: célula do pé (camada da altura de baixo) e do topo
ladders = []
for l, e in lad.items():
    bs = [i for i in e["b"] if i in seen]; ts = [i for i in e["t"] if i in seen]
    if not bs or not ts:
        continue
    best = None
    for i in bs:
        for j in ts:
            p, qq = nearest_points(A[i]["poly"], A[j]["poly"])
            d = p.distance(qq)
            if best is None or d < best[0]:
                best = (d, i, j, p, qq)
    _, i, j, p, qq = best
    hb, ht = hat(i, p.x, p.y), hat(j, qq.x, qq.y)
    ladders.append({"bx": round(p.x, 2), "bz": round(p.y, 2), "bh": round(hb, 2), "tx": round(qq.x, 2), "tz": round(qq.y, 2), "th": round(ht, 2)})
print("escadas de mão", ladders)

# tipo do que não é livre (camada 0): caixa/pilar pequeno e fechado = 3, resto parede
def classify(free):
    S = np.ones((N, N), np.uint8); S[free] = 0
    lab = np.full((N, N), -1, np.int32); nid = 0
    for r in range(N):
        for c in range(N):
            if free[r, c] or lab[r, c] >= 0:
                continue
            qq = [(r, c)]; lab[r, c] = nid; border = False; k = 0
            while k < len(qq):
                a, b = qq[k]; k += 1
                if a in (0, N - 1) or b in (0, N - 1):
                    border = True
                for da, db in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    aa, bb = a + da, b + db
                    if 0 <= aa < N and 0 <= bb < N and not free[aa, bb] and lab[aa, bb] < 0:
                        lab[aa, bb] = nid; qq.append((aa, bb))
            if not border and len(qq) <= 110:
                for a, b in qq:
                    S[a, b] = 3
            nid += 1
    return S


S0, S1 = classify(F[0]), classify(F[1])
HMAX = 14.0


def fillH(h, free):
    h = h.copy(); got = free.copy()
    dq = deque((r, c) for r in range(N) for c in range(N) if free[r, c])
    while dq:
        r, c = dq.popleft()
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            rr, cc = r + dr, c + dc
            if 0 <= rr < N and 0 <= cc < N and not got[rr, cc]:
                got[rr, cc] = True; h[rr, cc] = h[r, c]; dq.append((rr, cc))
    return np.clip(np.round(np.clip(h, 0, HMAX) / HMAX * 255), 0, 255).astype(np.uint8)


Q0, Q1 = fillH(H[0], F[0]), fillH(H[1], F[1])
orows = old.get("rows")


def rows(S):
    out = []
    for r in range(N):
        s = []
        for c in range(N):
            v = S[r, c]
            ch = '#' if v == 1 else '3' if v == 3 else ' '
            if ch == ' ' and orows:
                oc = min(N - 1, max(0, int(math.floor((c + .5 - 128) * SC + 128 + DC))))
                orr = min(N - 1, max(0, int(math.floor((r + .5 - 128) * SC + 128 + DR))))
                if orows[orr][oc] == ',':
                    ch = ','
            s.append(ch)
        out.append(''.join(s))
    return out


two = int((F[0] & (np.abs(H[1] - H[0]) > .5)).sum())
print("células de dois andares", two)
json.dump({"rows": rows(S0), "ht": base64.b64encode(Q0.tobytes()).decode(),
           "rowsU": rows(S1), "htU": base64.b64encode(Q1.tobytes()).decode(),
           "hmax": HMAX, "lad": ladders}, open(OUT, "w"))
# grade (camada 0) para o gerador da cidade
json.dump({"N": N, "HT": [round(float(v), 3) for v in Q0.astype(np.float32).ravel() / 255 * HMAX], "S": [int(v) for v in S0.ravel()]},
          open(OUT.replace('.json', '_grid.json'), 'w'))
