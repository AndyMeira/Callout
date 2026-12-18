"""Gera mirage-city.json: chão, quarteirões, muros e objetos da Mirage a partir da
malha de navegação oficial do CS2 (awpy-data, de_mirage.nav) e dos volumes de
local (callouts.json), já nas coordenadas do Callout.

Entrada:  mirage_nav.json  (áreas: cantos em unidades Hammer + nome do local)
          mirage_grid.json (grade da simulação: HT e solid, exportada do jogo)
Saída:    mirage-city.json

Só visual: os bots continuam andando pela grade do jogo.
"""
import json
import sys
import numpy as np
import mapbox_earcut as ec
from shapely.geometry.polygon import orient
from shapely.geometry import Polygon, box, LineString, Point
from shapely.ops import unary_union
from shapely import STRtree

NAV, GRID, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
GEO = sys.argv[4] if len(sys.argv) > 4 else None   # geo-mirage.bin: altura REAL das paredes
N, CELL, HALF = 256, 0.6, 76.8
ROOF = 1.8      # telhado acima do nível de rua mais alto que o prédio toca
TSTEP = 1.5     # degrau mínimo entre terraços do miolo
INNER = 1.3     # miolo do mapa: prédio baixo (maquete, como a Dust2) pra câmera ver a rua
LOWMAX = 1.1    # mureta real: até aqui (fica abaixo do prédio do miolo)
BAND = 7.0      # profundidade do quarteirão na borda externa do mapa (m)
PIECE = 4.8     # tamanho máximo de cada prédio (m) antes de juntar iguais


def g(p):
    return ((p[0] + 3230) / 5120 * 153.6 - 76.8, 0.03 * p[2] + 10.5829, (1713 - p[1]) / 5120 * 153.6 - 76.8)


nav = json.load(open(NAV))
grid = json.load(open(GRID))
HT = np.array(grid["HT"], dtype=float).reshape(N, N)
SOL = np.array(grid["S"], dtype=int).reshape(N, N)


def cell(x, z):
    c, r = int((x + HALF) / CELL), int((z + HALF) / CELL)
    return min(N - 1, max(0, r)), min(N - 1, max(0, c))


# ---- topo real da geometria por célula (malha oficial)
TOP = None
if GEO:
    import zlib, struct
    b = open(GEO, 'rb').read()
    nV, nF = struct.unpack('<II', b[4:12]); x0, x1, y0, y1, z0, z1 = struct.unpack('<6d', b[12:60])
    raw = zlib.decompress(b[60:], -15)
    qv = np.frombuffer(raw, dtype='<u2', count=nV * 3).reshape(-1, 3).astype(np.float64)
    fo = -(-nV * 6 // 4) * 4
    F = np.frombuffer(raw, dtype='<u4', offset=fo, count=nF * 3).reshape(-1, 3)
    wx = x0 + qv[:, 0] * (x1 - x0) / 65535; wy = y0 + qv[:, 1] * (y1 - y0) / 65535; wz = z0 + qv[:, 2] * (z1 - z0) / 65535
    P = np.stack([(wx + 3230) / 5120 * 153.6 - 76.8, .03 * wz + 10.5829, (1713 - wy) / 5120 * 153.6 - 76.8], 1)
    TOP = np.full((N, N), -9.0)
    for f in F:
        A, B, C = P[f[0]], P[f[1]], P[f[2]]
        L = max(np.linalg.norm(B - A), np.linalg.norm(C - A), np.linalg.norm(C - B))
        n = max(1, min(400, int(np.ceil(L / .25))))
        u, v = np.meshgrid(np.arange(n + 1) / n, np.arange(n + 1) / n)
        m = (u + v) <= 1.0
        u, v = u[m], v[m]
        Q = A + np.outer(u, B - A) + np.outer(v, C - A)
        cc = ((Q[:, 0] + HALF) / CELL).astype(int); rr = ((Q[:, 2] + HALF) / CELL).astype(int)
        k = (cc >= 0) & (cc < N) & (rr >= 0) & (rr < N)
        np.maximum.at(TOP, (rr[k], cc[k]), Q[k, 1])
    print("topo real pronto")

places = sorted({a["p"] for a in nav if a["p"]})
pidx = {p: i + 1 for i, p in enumerate(places)}

# ---- áreas em coordenadas do jogo
areas = []
for a in nav:
    pts = [g(p) for p in a["c"]]
    poly = Polygon([(p[0], p[2]) for p in pts])
    if not poly.is_valid or poly.area < 1e-4:
        poly = poly.buffer(0)
    if poly.is_empty:
        continue
    areas.append({"id": a.get("id"), "pts": pts, "poly": poly, "y": sum(p[1] for p in pts) / len(pts), "pl": pidx.get(a["p"], 0)})

# ---- só áreas alcançáveis a pé (lista do gerador da grade); topo de caixa só de pulo sai
REACH = sys.argv[5] if len(sys.argv) > 5 else None
if REACH:
    ok_ids = set(json.load(open(REACH)))
    n0 = len(areas); areas = [a for a in areas if a["id"] in ok_ids]
    print("áreas", len(areas), "fora (só de pulo)", n0 - len(areas))
# ---- andar de cima: área com outra área bem embaixo (Varanda, Sala da Escada) — desenhada translúcida
tree = STRtree([a["poly"] for a in areas])
for i, a in enumerate(areas):
    cen = a["poly"].representative_point()
    a["up"] = any(j != i and areas[j]["poly"].contains(cen) and a["y"] - areas[j]["y"] > 2.5 for j in tree.query(cen))
print("áreas de andar de cima", sum(a["up"] for a in areas))

# ---- chão: triangula cada área com a altura real de cada canto
fp, fi, fc, fu = [], [], [], []
for a in areas:
    base = len(fp) // 3
    for x, y, z in a["pts"]:
        fp += [round(x, 3), round(y, 3), round(z, 3)]
        fc.append(a["pl"])
    flat = np.array([[p[0], p[2]] for p in a["pts"]], dtype=np.float32)
    tri = ec.triangulate_float32(flat, np.array([len(flat)], dtype=np.uint32))
    (fu if a.get("up") else fi).extend(int(t) + base for t in tri)

# pontos de altura (cantos) para consultar a rua mais próxima
CP = np.array([[p[0], p[2], p[1]] for a in areas for p in a["pts"]])


def street_h(x, z, rad=1.6, how=max):
    d = np.hypot(CP[:, 0] - x, CP[:, 1] - z)
    m = d < rad
    if not m.any():
        return float(CP[np.argmin(d), 2])
    return float(how(CP[m, 2]))


U = unary_union([a["poly"].buffer(0.05) for a in areas]).buffer(0.1).buffer(-0.1).simplify(0.06)
WORLD = box(-HALF, -HALF, HALF, HALF)
rest = WORLD.difference(U)
rest = [rest] if rest.geom_type == "Polygon" else list(rest.geoms)

blocks, objs, holes = [], [], []
FILL = unary_union([Polygon(g.exterior) for g in ([U] if U.geom_type == 'Polygon' else list(U.geoms))])
near = U.buffer(BAND)
for p in rest:
    if p.area < 0.05:
        continue
    if p.intersects(WORLD.exterior):          # faixa externa: só um quarteirão de profundidade
        q = p.intersection(near)
        for part in ([q] if q.geom_type == "Polygon" else list(getattr(q, "geoms", []))):
            if part.geom_type == "Polygon" and part.area > 0.3:
                blocks.append(part)
        continue
    # dentro do mapa: caixa/pilar (pequeno, solid 2/3/4 ou pilar) ou quarteirão
    cs = []
    minx, minz, maxx, maxz = p.bounds
    for r in range(cell(0, minz)[0], cell(0, maxz)[0] + 1):
        for c in range(cell(minx, 0)[1], cell(maxx, 0)[1] + 1):
            x, z = (c + 0.5) * CELL - HALF, (r + 0.5) * CELL - HALF
            if p.contains(Polygon([(x - .2, z - .2), (x + .2, z - .2), (x + .2, z + .2), (x - .2, z + .2)]).centroid):
                cs.append((r, c))
    typ = [SOL[r, c] for r, c in cs]
    box_like = typ and sum(t in (2, 3, 4) for t in typ) >= 0.12 * len(typ)
    free_hole = typ and sum(t == 0 for t in typ) >= 0.9 * len(typ)
    if p.area < 40 and box_like:
        hs = sorted((TOP[r, c] if TOP is not None and TOP[r, c] > -9 else HT[r, c]) for r, c in cs if SOL[r, c] in (2, 3, 4))
        t = max(set(typ), key=typ.count)
        ts = [t for t in typ if t in (2, 3, 4)]
        objs.append((p, hs[len(hs) // 2] if hs else None, int(max(set(ts), key=ts.count))))
    elif p.area < 40 and free_hole:
        holes.append(p)   # buraco do nav que a grade considera livre: vira chão (fase 2 decide)
    else:
        blocks.append(p)

# ---- quebra quarteirões em prédios; altura = rua mais alta que o prédio toca
pieces = []
for b in blocks:
    minx, minz, maxx, maxz = b.bounds
    for x0 in np.arange(minx, maxx, PIECE):
        for z0 in np.arange(minz, maxz, PIECE):
            q = b.intersection(box(x0, z0, x0 + PIECE, z0 + PIECE))
            for part in ([q] if q.geom_type == "Polygon" else list(getattr(q, "geoms", []))):
                if part.geom_type != "Polygon" or part.area < 0.05:
                    continue
                ring = part.exterior
                touch = ring.intersection(U.buffer(0.3))
                if touch.is_empty:
                    pieces.append([part, None, b, None])
                    continue
                hs = [street_h(pt[0], pt[1], 1.2) for pt in list(ring.segmentize(0.6).coords) if U.distance(Point(pt)) < 0.4]
                pieces.append([part, max(hs) if hs else None, b, min(hs) if hs else None])
# prédio sem rua encostada herda do vizinho do mesmo quarteirão
for it in range(6):
    for pc in pieces:
        if pc[1] is None:
            nb = [q[1] for q in pieces if q[2] is pc[2] and q[1] is not None and q[0].distance(pc[0]) < 0.01]
            if nb:
                pc[1] = max(nb)
for pc in pieces:
    if pc[1] is None:
        pc[1] = street_h(pc[0].centroid.x, pc[0].centroid.y, 30)
    if pc[3] is None:
        pc[3] = pc[1]
# junta vizinhos de altura parecida (menos costuras)
merged = []
byb = {}
for pc in pieces:
    byb.setdefault(id(pc[2]), []).append(pc)
for lst in byb.values():
    lst.sort(key=lambda q: q[1])
    groups = []
    for pc in lst:
        for gr in groups:
            if abs(gr[1] - pc[1]) < 0.6 and abs(gr[2] - pc[3]) < 0.6 and gr[0].distance(pc[0]) < 0.01:
                gr[0] = gr[0].union(pc[0])
                gr[1] = max(gr[1], pc[1])
                gr[2] = min(gr[2], pc[3])
                break
        else:
            groups.append([pc[0], pc[1], pc[3]])
    # borda externa = fora do contorno cheio das áreas jogáveis (pátio/quarteirão
    # cercado por rua é miolo, mesmo que o bloco encoste na borda do mapa)
    merged += [(gp, gh, gm, gp.intersection(FILL).area < 0.5 * gp.area) for gp, gh, gm in groups]

# ---- malhas
rp, ri, rc, wp, wi, wc = [], [], [], [], [], []
rng = np.random.default_rng(7)


def add_roof(poly, y, tint):
    """y: altura fixa ou função (x, z) -> altura (telhado que acompanha a rua)"""
    yf = y if callable(y) else (lambda x, z: y)
    if callable(y):
        poly = poly.segmentize(1.2)
    polys = [poly] if poly.geom_type == "Polygon" else [q for q in getattr(poly, "geoms", []) if q.geom_type == "Polygon"]
    for q in polys:
        q = q.buffer(0)
        if q.is_empty or q.geom_type != "Polygon":
            continue
        q = orient(q, -1.0)   # anel externo horário: normal das paredes aponta para a rua
        rings = [list(q.exterior.coords)[:-1]] + [list(h.coords)[:-1] for h in q.interiors]
        flat = np.array([pt for rr in rings for pt in rr], dtype=np.float32)
        ends = np.cumsum([len(rr) for rr in rings]).astype(np.uint32)
        tri = ec.triangulate_float32(flat, ends)
        base = len(rp) // 3
        for x, z in flat:
            rp.extend([round(float(x), 3), round(yf(x, z), 3), round(float(z), 3)])
            rc.append(tint)
        ri.extend(int(t) + base for t in tri)
        for rr in rings:
            for k in range(len(rr)):
                a, b2 = rr[k], rr[(k + 1) % len(rr)]
                mx, mz = (a[0] + b2[0]) / 2, (a[1] + b2[1]) / 2
                d = U.distance(LineString([a, b2]))
                lo = (street_h(mx, mz, 1.6, min) - 0.4) if d < 1.0 else -2.3
                ya, yb = yf(*a), yf(*b2)
                if lo >= min(ya, yb) - 0.05:
                    continue
                o = len(wp) // 3
                wp.extend([a[0], lo, a[1], b2[0], lo, b2[1], b2[0], round(yb, 3), b2[1], a[0], round(ya, 3), a[1]])
                wc.extend([round(tint * .62, 3)] * 2 + [round(tint, 3)] * 2)
                wi.extend([o, o + 1, o + 2, o, o + 2, o + 3])


def terraces(part, tint):
    """miolo: degraus que seguem a rua MAIS PRÓXIMA (cada lado do quarteirão
    fica baixo em relação à sua rua; o desnível vira degrau no meio)"""
    minx, minz, maxx, maxz = part.bounds
    cells = []
    for r in range(cell(0, minz)[0], cell(0, maxz)[0] + 1):
        for c in range(cell(minx, 0)[1], cell(maxx, 0)[1] + 1):
            x, z = (c + .5) * CELL - HALF, (r + .5) * CELL - HALF
            if part.intersects(box(x - .3, z - .3, x + .3, z + .3)):
                d = np.hypot(CP[:, 0] - x, CP[:, 1] - z)
                near = d < d.min() + 0.9
                cells.append((x, z, float(CP[near, 2].max())))
    if not cells:
        return
    hs = np.array([q[2] for q in cells])
    # níveis: agrupa alturas a menos de TSTEP (rua em rampa não vira escadinha)
    lv = []
    for h in sorted(set(np.round(hs, 2))):
        if lv and h - lv[-1][0] < TSTEP:
            lv[-1][1].append(h)
        else:
            lv.append([h, [h]])
    # do nível mais alto pro mais baixo: cada degrau é a sobra suavizada
    # (contorno redondo, sem serrilhado de célula) do que os de cima não pegaram
    left = part
    for i, (base, members) in enumerate(reversed(lv)):
        top = max(min(members) + INNER, max(members) + 0.4) - INNER   # baixo, mas acima de toda rua do degrau
        if i == len(lv) - 1:
            q = left
        else:
            sq = [box(x - .3, z - .3, x + .3, z + .3) for x, z, h in cells if round(h, 2) >= base - 1e-6]
            q = unary_union(sq).buffer(0.9, quad_segs=4).buffer(-0.9, quad_segs=4).buffer(-0.6).buffer(0.6)
            q = q.intersection(left).simplify(0.25)
        if q.is_empty:
            continue
        left = left.difference(q).buffer(-0.05).buffer(0.05)
        add_roof(q, top + INNER, tint)
        if left.is_empty:
            break


# baixo (mureta/caixa, dá pra atirar por cima) x alto: pela altura REAL de cada célula
LOWU = None
if TOP is not None:
    rel = TOP - HT
    cells = [box((c * CELL - HALF), (r * CELL - HALF), ((c + 1) * CELL - HALF), ((r + 1) * CELL - HALF))
             for r in range(N) for c in range(N) if SOL[r, c] != 0 and -9 < TOP[r, c] and rel[r, c] < 1.6]
    LOWU = unary_union(cells).buffer(0.05).buffer(-0.05).simplify(0.08) if cells else None


def rel_stats(part, h):
    minx, minz, maxx, maxz = part.bounds
    vs = []
    for r in range(cell(0, minz)[0], cell(0, maxz)[0] + 1):
        for c in range(cell(minx, 0)[1], cell(maxx, 0)[1] + 1):
            x, z = (c + .5) * CELL - HALF, (r + .5) * CELL - HALF
            if TOP[r, c] > -9 and part.contains(Point(x, z)):
                vs.append(TOP[r, c] - h)
    return np.array(vs)


nlow = 0
for poly, h, hmin, ext in merged:
    tint = round(float(0.9 + 0.15 * rng.random()), 3)
    if LOWU is None:
        (add_roof(poly, h + ROOF, tint) if ext else terraces(poly, tint))
        continue
    for part, low in ((poly.intersection(LOWU), True), (poly.difference(LOWU), False)):
        if part.is_empty or part.area < 0.15:
            continue
        vs = rel_stats(part, h)
        if low:
            y = h + (float(np.clip(np.percentile(vs, 70), 0.35, LOWMAX)) if len(vs) else 1.0)
            nlow += 1
        else:
            y = (h + (float(np.clip(np.percentile(vs, 50), 1.8, 2.8)) if len(vs) else ROOF)) if ext else \
                max(hmin + INNER, h + 0.5)   # miolo: baixo (maquete), mas nunca abaixo da rua mais alta que encosta
        if low or ext:
            add_roof(part, y, tint)
        else:
            terraces(part, tint)
print("partes baixas", nlow, "| miolo", sum(1 for m in merged if not m[3]), "borda", sum(1 for m in merged if m[3]), "| U partes", (1 if U.geom_type=="Polygon" else len(U.geoms)), "| buracos de U", sum(len(g.interiors) for g in ([U] if U.geom_type=="Polygon" else U.geoms)))

# buracos livres: tampa com chão plano na altura da grade
for poly in holes:
    flat = np.array(list(poly.exterior.coords)[:-1], dtype=np.float32)
    tri = ec.triangulate_float32(flat, np.array([len(flat)], dtype=np.uint32))
    y = street_h(poly.centroid.x, poly.centroid.y, 3, min)
    base = len(fp) // 3
    for x, z in flat:
        fp += [round(float(x), 3), round(y, 3), round(float(z), 3)]
        fc.append(-1)
    fi += [int(t) + base for t in tri]

op, oi, ot = [], [], []
for poly, top, t in objs:
    poly = poly.buffer(0).simplify(0.12)
    if poly.geom_type != 'Polygon' or poly.area / poly.convex_hull.area > 0.75:
        poly = poly.convex_hull   # caixa: casca convexa (sem buraco de triangulação)
    poly = orient(poly, -1.0)
    if top is None:
        top = street_h(poly.centroid.x, poly.centroid.y, 3) + 1.2
    rings = [list(poly.exterior.coords)[:-1]]
    flat = np.array(rings[0], dtype=np.float32)
    tri = ec.triangulate_float32(flat, np.array([len(flat)], dtype=np.uint32))
    lo = street_h(poly.centroid.x, poly.centroid.y, 3, min) - 0.3
    top = float(min(max(top, lo + 0.8), lo + 4.3))   # caixa/pilar: altura real (v194: até 4 m, estrutura do B), limitada
    base = len(op) // 3
    for x, z in flat:
        op.extend([round(float(x), 3), round(top, 3), round(float(z), 3)])
        ot.append(t)
    oi.extend(int(q) + base for q in tri)
    n = len(flat)
    for k in range(n):   # laterais
        a, b2 = flat[k], flat[(k + 1) % n]
        o = len(op) // 3
        op.extend([float(a[0]), lo, float(a[1]), float(b2[0]), lo, float(b2[1]), float(b2[0]), top, float(b2[1]), float(a[0]), top, float(a[1])])
        ot.extend([t] * 4)
        oi.extend([o, o + 1, o + 2, o, o + 2, o + 3])


def r3(v):
    return [round(float(x), 3) for x in v]


json.dump({"places": places, "floor": {"p": fp, "i": fi, "iu": fu, "pl": fc},
           "roof": {"p": r3(rp), "i": ri, "c": rc}, "wall": {"p": r3(wp), "i": wi, "c": wc},
           "obj": {"p": r3(op), "i": oi, "t": ot}}, open(OUT, "w"), separators=(",", ":"))
print("chão tris", len(fi) // 3, "| prédios", len(merged), "telhado tris", len(ri) // 3, "| paredes", len(wi) // 6, "| objetos", len(objs), "| buracos", len(holes))
