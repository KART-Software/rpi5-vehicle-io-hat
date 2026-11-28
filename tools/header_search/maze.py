"""ヘッダまわりの線の経由点を探す道具 (3 層の 0.05 mm 格子の上の、向き付きの A*)。
ここで求めた経由点を trunks.py の _header() に書き写してある。基板を作るときには使わない (trunks.py の表が正)。
使い方は plan.py の先頭。

間隔の取り方: 線どうしは 0.15 mm ちょうど (0.3 mm ピッチで 2 本並べられる)、パッド・ビアなど丸い物は +0.008 mm。
角の丸いパッドは外接の四角として扱い (route.py の判定に合わせる)、2 端子の部品のパッドのあいだは通さない。
同じネットでも SMD のパッドから 0.1 mm 以内にはビアを打たない。"""
import sys, heapq, math, json, time, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geo import load
import shapely
from shapely.geometry import Point, LineString, box
from shapely.ops import unary_union

P = 0.05
import os
X0, Y0, X1, Y1 = [float(v) for v in os.environ.get("MAZE_WIN", "5.5 12.0 64.6 55.65").split()]
NX, NY = int(round((X1 - X0) / P)) + 1, int(round((Y1 - Y0) / P)) + 1
LAYERS = "FIB"
W, CL, VR = 0.15, 0.15, 0.25
MT = W / 2 + CL - 0.002          # 線の中心が他の銅から離れる距離
MV = VR + CL + 0.004             # ビアの中心が他の銅から離れる距離
def pin(k): return (round(8.37 + 2.54 * ((k - 1) // 2), 2), 51.23 if k % 2 else 53.77)
def ij(x, y): return int(round((x - X0) / P)), int(round((y - Y0) / P))
def xy(i, j): return round(X0 + i * P, 3), round(Y0 + j * P, 3)

class Grid:
    def __init__(self, path, free_pins):
        D = load(path)
        self.geo = {l: {} for l in LAYERS}          # layer -> net -> [geom] (線)
        self.geo_r = {l: {} for l in LAYERS}        # layer -> net -> [geom] (パッド・ビア。余裕を多めに取る)
        def add(l, n, g): self.geo[l].setdefault(n, []).append(g)
        def addr(l, n, g): self.geo_r[l].setdefault(n, []).append(g)
        twopad = {}
        for t in D["tracks"]:
            if t["layer"] in LAYERS: add(t["layer"], t["net"], LineString([t["a"], t["b"]]).buffer(t["w"] / 2))
        for v in D["vias"]:
            for l in LAYERS: addr(l, v["net"], Point(v["p"]).buffer(v["size"] / 2))
        for p in D["pads"]:
            if p["layer"] not in LAYERS: continue
            n = p["net"]
            if p["ref"] == "J1" and int(p["num"]) in free_pins: n = "__pin%s" % p["num"]
            if not n: n = "__nc_%s_%s" % (p["ref"], p["num"])
            poly = p["poly"]
            if p["smd"]:                         # 角の丸い四角のパッドは、外接の四角として扱う (基板を組む道具の判定に合わせる)
                bb = box(*poly.bounds)
                if poly.area > 0.8 * bb.area: poly = bb
                twopad.setdefault((p["ref"], p["layer"]), []).append(bb)
            addr(p["layer"], n, poly)
        # 2 端子の部品 (抵抗・コンデンサ) のパッドのあいだは通さない
        for (ref, l), bbs in twopad.items():
            if len(bbs) == 2:
                (ax0, ay0, ax1, ay1), (bx0, by0, bx1, by1) = bbs[0].bounds, bbs[1].bounds
                mx, my = (ax0 + ax1 + bx0 + bx1) / 4, (ay0 + ay1 + by0 + by1) / 4
                if abs((ax0 + ax1) - (bx0 + bx1)) > abs((ay0 + ay1) - (by0 + by1)):      # 横に並ぶ: すきまを縦の線で塞ぐ
                    h = max(0.01, (ay1 - ay0) / 2 - MT); add(l, "__gap", LineString([(mx, my - h), (mx, my + h)]).buffer(0.01))
                else:
                    h = max(0.01, (ax1 - ax0) / 2 - MT); add(l, "__gap", LineString([(mx - h, my), (mx + h, my)]).buffer(0.01))
        for hx, hy in ((3.5, 3.5), (3.5, 52.5), (61.5, 3.5), (61.5, 52.5)):
            for l in LAYERS: add(l, "__keep", box(hx - 3.0 + MT, hy - 3.0 + MT, hx + 3.0 - MT, hy + 3.0 - MT))
        self.ct = {l: np.zeros((NY, NX), np.int16) for l in LAYERS}
        self.cv = {l: np.zeros((NY, NX), np.int16) for l in LAYERS}
        self.own = {}                                # net -> [(layer, kind, slices, mask)]
        self.pen = np.zeros((NY, NX), np.float32)    # 通ると割高になる範囲 (歩の費用に掛ける 1 + pen)
        for l in LAYERS:
            for n, gs in self.geo[l].items():
                self.stamp(l, n, unary_union(gs))
            for n, gs in self.geo_r[l].items():
                self.stamp(l, n, unary_union(gs), extra=0.008)
        # 同じネットでも、SMD のパッドから 0.1 mm 以内にはビアを打たない (この基板の決まり)。自分のネットを外しても残る禁止
        for p in D["pads"]:
            if p["smd"] and p["layer"] in LAYERS:
                gb = p["poly"].buffer(VR + 0.1 + 0.004)
                bx0, by0, bx1, by1 = gb.bounds
                i0, j0 = max(0, int((bx0 - X0) / P)), max(0, int((by0 - Y0) / P))
                i1, j1 = min(NX - 1, int((bx1 - X0) / P) + 1), min(NY - 1, int((by1 - Y0) / P) + 1)
                if i1 < i0 or j1 < j0: continue
                XX, YY = np.meshgrid(X0 + np.arange(i0, i1 + 1) * P, Y0 + np.arange(j0, j1 + 1) * P)
                self.cv[p["layer"]][j0:j1 + 1, i0:i1 + 1] += shapely.contains_xy(gb, XX, YY).astype(np.int16)
    def stamp(self, l, n, g, sign=1, extra=0.0):
        for kind, m, arr in (("t", MT, self.ct[l]), ("v", MV, self.cv[l])):
            gb = g.buffer(m + extra)
            bx0, by0, bx1, by1 = gb.bounds
            i0, j0 = max(0, int((bx0 - X0) / P)), max(0, int((by0 - Y0) / P))
            i1, j1 = min(NX - 1, int((bx1 - X0) / P) + 1), min(NY - 1, int((by1 - Y0) / P) + 1)
            if i1 < i0 or j1 < j0: continue
            xs = X0 + np.arange(i0, i1 + 1) * P; ys = Y0 + np.arange(j0, j1 + 1) * P
            XX, YY = np.meshgrid(xs, ys)
            mask = shapely.contains_xy(gb, XX, YY)
            if not mask.any(): continue
            arr[j0:j1 + 1, i0:i1 + 1] += sign * mask.astype(np.int16)
            self.own.setdefault(n, []).append((l, kind, (slice(j0, j1 + 1), slice(i0, i1 + 1)), mask))
    def masks(self, nets):
        """nets の銅を除いた禁止の配列 (線用 3 層) と、ビアを打てる配列。"""
        bt = {l: self.ct[l].copy() for l in LAYERS}; bv = {l: self.cv[l].copy() for l in LAYERS}
        for n in nets:
            for l, kind, sl, mask in self.own.get(n, []):
                (bt if kind == "t" else bv)[l][sl] -= mask.astype(np.int16)
        blocked = np.stack([bt[l] > 0 for l in LAYERS])
        viaok = ~np.any(np.stack([bv[l] > 0 for l in LAYERS]), axis=0)
        return blocked, viaok

DIRS = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]
T45, T90 = 4.0, 14.0
HUG_Y = int(round((50.3 - Y0) / P))        # これより北 (ピンの列のあいだ) だけ、壁沿いを安くする (1 すきまに 2 本通すため)


def route(grid, nets_own, starts, goals, via_cost, layer_cost=(1.0, 1.0, 1.0), max_exp=6_000_000, goal_layers=None):
    """向き付きの A*。starts: [(l, i, j)]、goals: {(i, j): 名前} (どの層でも可)。戻り: (名前, [(l, i, j)...], 展開数) か None"""
    blocked, viaok = grid.masks(nets_own)
    near = np.zeros_like(blocked)
    for l in range(3):
        b = blocked[l]
        d = b.copy(); d[1:] |= b[:-1]; d[:-1] |= b[1:]; d[:, 1:] |= b[:, :-1]; d[:, :-1] |= b[:, 1:]
        near[l] = d & ~b
        keep = np.zeros_like(b); keep[max(0, HUG_Y):] = True
        (ci0, cj0), (ci1, cj1) = ij(26.5, 30.0), ij(31.2, 45.0)       # U1001 の横の通りも、壁沿いに詰める
        keep[max(0, cj0):max(0, cj1), max(0, ci0):max(0, ci1)] = True
        near[l] &= keep
    N = NX * NY
    dist = np.full(3 * N * 9, np.inf, np.float32); prev = np.full(3 * N * 9, -1, np.int32)
    gl = list(goals)
    def h(i, j):
        m = 1e9
        for gi, gj in gl:
            dx, dy = abs(gi - i), abs(gj - j)
            d = (dx + dy) - 0.586 * min(dx, dy)
            if d < m: m = d
        return m
    heap = []
    for l, i, j in starts:
        k = (l * N + j * NX + i) * 9 + 8; dist[k] = 0; heapq.heappush(heap, (h(i, j), k))
    bl = blocked.reshape(-1); nr = near.reshape(-1); vo = viaok.reshape(-1); pn = grid.pen.reshape(-1)
    goalset = {gj * NX + gi: name for (gi, gj), name in goals.items()}
    gls = goal_layers
    exp = 0
    push, pop = heapq.heappush, heapq.heappop
    while heap:
        f, k = pop(heap)
        c, dcur = divmod(k, 9)
        l, r = divmod(c, N); j, i = divmod(r, NX)
        d0 = dist[k]
        hh = h(i, j)
        if f > d0 + hh + 1e-3: continue
        if r in goalset and (gls is None or l in gls):
            path = []
            while k >= 0:
                c2 = k // 9; l2, r2 = divmod(c2, N); j2, i2 = divmod(r2, NX)
                if not path or path[-1] != (l2, i2, j2): path.append((l2, i2, j2))
                k = prev[k]
            return goalset[r], path[::-1], float(d0)
        exp += 1
        if exp > max_exp: return None
        lc = layer_cost[l]
        for d2 in range(8):
            if dcur == 8: turn = 0.0
            else:
                t = (d2 - dcur) % 8
                if t == 0: turn = 0.0
                elif t == 1 or t == 7: turn = T45
                elif t == 2 or t == 6: turn = T90
                else: continue
            di, dj = DIRS[d2]
            i2, j2 = i + di, j + dj
            if not (0 <= i2 < NX and 0 <= j2 < NY): continue
            c2 = l * N + j2 * NX + i2
            if bl[c2]: continue
            step = 1.4142 if di and dj else 1.0
            nd = d0 + step * lc * (0.9 if nr[c2] else 1.0) * (1.0 + pn[j2 * NX + i2]) + turn
            k2 = c2 * 9 + d2
            if nd < dist[k2]:
                dist[k2] = nd; prev[k2] = k; push(heap, (nd + h(i2, j2), k2))
        if vo[r]:
            for l2 in range(3):
                if l2 == l: continue
                c2 = l2 * N + r
                if bl[c2]: continue
                nd = d0 + via_cost
                k2 = c2 * 9 + 8
                if nd < dist[k2]:
                    dist[k2] = nd; prev[k2] = k; push(heap, (nd + hh, k2))
    return None


def simplify(cells):
    """[(l, i, j)] → [("path", layer, [(x, y)...]) | ("via", (x, y))]"""
    out = []; seg = [cells[0]]
    for c in cells[1:]:
        if c[0] != seg[-1][0]:
            out.append(seg); out.append(("via", xy(c[1], c[2]))); seg = [c]
        else: seg.append(c)
    out.append(seg)
    res = []
    for s in out:
        if isinstance(s, tuple): res.append(s); continue
        if len(s) < 2: continue
        keep = [s[0]]
        for q in range(1, len(s) - 1):
            a0, a1, a2 = s[q - 1], s[q], s[q + 1]
            if (a1[1] - a0[1], a1[2] - a0[2]) != (a2[1] - a1[1], a2[2] - a1[2]): keep.append(a1)
        keep.append(s[-1])
        res.append(("path", LAYERS[s[0][0]], [xy(c[1], c[2]) for c in keep]))
    return res


def region(g, arr_set, rects, v):
    for x0, y0, x1, y1 in rects:
        (i0, j0), (i1, j1) = ij(x0, y0), ij(x1, y1)
        for a in arr_set: a[max(0, j0):j1 + 1, max(0, i0):i1 + 1] += v


def do(g, net, targets, pins, own_pins, via=160, avoid=(), max_exp=6_000_000):
    """1 本引く。戻り: None か {"pin", "cost", "segs", "vias", "len"}"""
    own = {net} | {"__pin%d" % k for k in own_pins}
    starts = []
    for x, y, ls in targets:
        i, j = ij(x, y)
        for l in ls: starts.append((LAYERS.index(l), i, j))
    goals = {ij(*pin(k)): k for k in pins}
    def apply(sign):           # avoid: [x0, y0, x1, y1] (全層) か [x0, y0, x1, y1, "層"] ("V" はビアだけ禁止)
        for e in avoid:
            for l in (e[4] if len(e) > 4 else "FIB"):
                region(g, [g.cv["F"]] if l == "V" else [g.ct[l]], [e[:4]], sign)
    apply(1)
    r = route(g, own, starts, goals, via, max_exp=max_exp)
    apply(-1)
    if r is None: return None
    k, cells, cost = r
    segs = simplify(cells)
    return {"pin": k, "cost": cost, "segs": segs, "vias": sum(1 for s in segs if s[0] == "via"),
            "len": sum(LineString(s[2]).length for s in segs if s[0] == "path")}


def commit(g, net, res):
    for s in res["segs"]:
        if s[0] == "via":
            for l in LAYERS: g.stamp(l, net, Point(s[1]).buffer(VR), extra=0.008)
        else:
            g.stamp(s[1], net, LineString(s[2]).buffer(W / 2))
