"""Elementos da Mirage (caixas, pilhas, a casinha do B, bancos...) a partir da
malha REAL do CS2 (geo-mirage.bin), no lugar dos blocos genéricos.

Para cada célula da grade marcada como caixa/pilar/mureta (solid 2/3/4) lê o
topo real da malha numa grade fina de 0,3 m, relativo à rua ao lado, e
extruda colunas retangulares (células vizinhas de mesma altura viram um só
bloco). Pilha de caixas sai em degraus, como no jogo.

Uso: python3 tools/build_mirage_props.py geo-<mapa>.bin grid.json saida.json
     grid.json = {"S": solid[N*N], "HT": HT[N*N], "car": [células do carro]}
     exportado do jogo. Mirage: saida = mirage-city.json (reescreve só "obj").
     Dust2: saida = dust2-props.json (só {"obj": ...}).
"""
import json, sys, zlib, struct
import numpy as np

GEO, GRID, CITY = sys.argv[1:4]
N, CELL, HALF = 256, 0.6, 76.8
M, FC = 512, 0.3            # grade fina
MINH = 0.25                 # altura mínima de um elemento acima da rua
WOOD_AREA, WOOD_H = 14.0, 4.0

# ---- topo real por célula fina
b = open(GEO, 'rb').read()
nV, nF = struct.unpack('<II', b[4:12]); x0, x1, y0, y1, z0, z1 = struct.unpack('<6d', b[12:60])
raw = zlib.decompress(b[60:], -15)
qv = np.frombuffer(raw, dtype='<u2', count=nV * 3).reshape(-1, 3).astype(np.float64)
fo = -(-nV * 6 // 4) * 4
F = np.frombuffer(raw, dtype='<u4', offset=fo, count=nF * 3).reshape(-1, 3)
wx = x0 + qv[:, 0] * (x1 - x0) / 65535; wy = y0 + qv[:, 1] * (y1 - y0) / 65535; wz = z0 + qv[:, 2] * (z1 - z0) / 65535
# mesma transformação do jogo (index.html, R_)
R = dict(px=-3230, py=1713, sc=5.0, e=.03, o=10.5829) if 'mirage' in GEO else dict(px=-2476, py=3239, sc=4.4, e=.034101, o=5.9287)
W = 1024 * R['sc']
P = np.stack([(wx - R['px']) / W * 153.6 - 76.8, R['e'] * wz + R['o'], (R['py'] - wy) / W * 153.6 - 76.8], 1)
TOP = np.full((M, M), -9.0)
for f in F:
    A, B, C = P[f[0]], P[f[1]], P[f[2]]
    L = max(np.linalg.norm(B - A), np.linalg.norm(C - A), np.linalg.norm(C - B))
    n = max(1, min(400, int(np.ceil(L / .12))))
    u, v = np.meshgrid(np.arange(n + 1) / n, np.arange(n + 1) / n)
    m = (u + v) <= 1
    Q = A + np.outer(u[m], B - A) + np.outer(v[m], C - A)
    cc = ((Q[:, 0] + HALF) / FC).astype(int); rr = ((Q[:, 2] + HALF) / FC).astype(int)
    k = (cc >= 0) & (cc < M) & (rr >= 0) & (rr < M)
    np.maximum.at(TOP, (rr[k], cc[k]), Q[k, 1])

# ---- altura da rua por célula da grade (BFS a partir do chão livre, empate = a mais baixa)
g = json.load(open(GRID))
S = np.array(g['S'], dtype=int)
HT = np.array(g['HT'], dtype=float)
STH = np.zeros(N * N); D = np.full(N * N, -1)
q = [k for k in range(N * N) if S[k] == 0]
for k in q:
    STH[k] = HT[k]; D[k] = 0
h = 0
while h < len(q):
    k = q[h]; h += 1; c, r = k % N, k // N
    for nk in (k - 1 if c > 0 else -1, k + 1 if c < N - 1 else -1, k - N if r > 0 else -1, k + N if r < N - 1 else -1):
        if nk < 0:
            continue
        if D[nk] < 0:
            D[nk] = D[k] + 1; STH[nk] = STH[k]; q.append(nk)
        elif D[nk] == D[k] + 1 and STH[k] < STH[nk]:
            STH[nk] = STH[k]
S2, STH2 = S.reshape(N, N), STH.reshape(N, N)
CAR = np.zeros(N * N, bool); CAR[g.get('car', [])] = True
CAR2 = np.repeat(np.repeat(CAR.reshape(N, N), 2, 0), 2, 1)

# ---- máscara fina: célula de elemento (ou colada nela) com topo real acima da rua
par = np.repeat(np.repeat(S2, 2, 0), 2, 1)
base = np.repeat(np.repeat(STH2, 2, 0), 2, 1)
isP = np.isin(par, (2, 3, 4))
near = isP.copy()
for dr in (-1, 0, 1):
    for dc in (-1, 0, 1):
        near |= np.roll(np.roll(isP, dr, 0), dc, 1)
# rua da célula colada = a do elemento vizinho
rel = TOP - base
# célula de rua colada só entra sem nada por cima (telhado/arco acima da rua
# não vira coluna); célula do próprio elemento com topo muito alto (pilar até o
# telhado) fica limitada a CLAMP, pra não tampar a câmera de cima
CLAMP = 4.5
mask = near & (par != 1) & ~CAR2 & (rel >= MINH) & ((rel <= 6.0) | isP)
rel0 = rel.copy()
rel = np.minimum(rel, CLAMP)

# componentes 8-conexas
comp = np.full((M, M), -1); comps = []
for r0 in range(M):
    for c0 in range(M):
        if not mask[r0, c0] or comp[r0, c0] >= 0:
            continue
        st = [(r0, c0)]; comp[r0, c0] = len(comps); cells = []
        while st:
            r, c = st.pop(); cells.append((r, c))
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    rr, cc = r + dr, c + dc
                    if 0 <= rr < M and 0 <= cc < M and mask[rr, cc] and comp[rr, cc] < 0:
                        comp[rr, cc] = len(comps); st.append((rr, cc))
        comps.append(cells)

# elemento baixo (até CLAMP): os TRIÂNGULOS reais da malha (caixa girada fica
# certa, sem degrau de grade); alto (pilar): colunas limitadas, abaixo
MESHMAX = 6.0   # malha real até aqui (casinha do B: beiral 4,8 m, vaso 5,5 m)
tall = [max(rel0[r, c] for r, c in cells) > MESHMAX for cells in comps]
ctype = []
for cells in comps:
    area = len(cells) * FC * FC
    ctype.append(2 if (area <= WOOD_AREA and max(rel[r, c] for r, c in cells) <= WOOD_H) else 3)
compD = comp.copy()
for dr in (-1, 0, 1):
    for dc in (-1, 0, 1):
        sh = np.roll(np.roll(comp, dr, 0), dc, 1)
        compD = np.where(compD < 0, sh, compD)
TRI = P[F]                       # (nF,3,3)
cen = TRI.mean(1)
cc = ((cen[:, 0] + HALF) / FC).astype(int).clip(0, M - 1); rr = ((cen[:, 2] + HALF) / FC).astype(int).clip(0, M - 1)
lab = compD[rr, cc]; bs = base[rr, cc]
keep = (lab >= 0) & (cen[:, 1] > bs + .05) & (TRI[:, :, 1].max(1) <= bs + MESHMAX + .3)
keep &= np.array([len(comps[l]) >= 3 and not tall[l] if l >= 0 else False for l in lab])
mp, mt = [], []
for f in np.nonzero(keep)[0]:
    for v in TRI[f]:
        mp.extend(round(float(x), 3) for x in v)
    mt.append(ctype[lab[f]])
print('triângulos reais', len(mt))

op, oi, ot = [], [], []
QH = np.round(rel / 0.1).astype(int)
nb = 0
for ci, cells in enumerate(comps):
    if len(cells) < 3 or not tall[ci]:
        continue
    area = len(cells) * FC * FC
    hmax = max(rel[r, c] for r, c in cells)
    t = 2 if (area <= WOOD_AREA and hmax <= WOOD_H) else 3
    lo = min(base[r, c] for r, c in cells) - 0.05
    used = set()
    for r, c in sorted(cells):
        if (r, c) in used:
            continue
        qh = QH[r, c]
        ok = lambda rr, cc: comp[rr, cc] == ci and QH[rr, cc] == qh and (rr, cc) not in used
        w = 1
        while c + w < M and ok(r, c + w):
            w += 1
        hh = 1
        while r + hh < M and all(ok(r + hh, c + j) for j in range(w)):
            hh += 1
        for a in range(hh):
            for j in range(w):
                used.add((r + a, c + j))
        X0, X1 = c * FC - HALF, (c + w) * FC - HALF
        Z0, Z1 = r * FC - HALF, (r + hh) * FC - HALF
        y1 = round(float(base[r, c] + qh * 0.1), 3)
        quads = [[(X0, y1, Z0), (X0, y1, Z1), (X1, y1, Z1), (X1, y1, Z0)],
                 [(X0, lo, Z1), (X1, lo, Z1), (X1, y1, Z1), (X0, y1, Z1)],
                 [(X1, lo, Z0), (X0, lo, Z0), (X0, y1, Z0), (X1, y1, Z0)],
                 [(X1, lo, Z1), (X1, lo, Z0), (X1, y1, Z0), (X1, y1, Z1)],
                 [(X0, lo, Z0), (X0, lo, Z1), (X0, y1, Z1), (X0, y1, Z0)]]
        for qd in quads:
            o = len(op) // 3
            for p in qd:
                op.extend(round(float(v), 3) for v in p)
                ot.append(t)
            oi.extend([o, o + 1, o + 2, o, o + 2, o + 3])
        nb += 1

import os
city = json.load(open(CITY)) if os.path.exists(CITY) and 'mirage' in CITY else {}
city['obj'] = {"p": op, "i": oi, "t": ot, "m": {"p": mp, "t": mt}}
json.dump(city, open(CITY, 'w'), separators=(',', ':'))
print('elementos', sum(1 for c in comps if len(c) >= 3), '| blocos', nb, '| tris', len(oi) // 3)
