# 自作の配線（格子の上の A*）。部品を置いた基板を読み、配線・ビア・GND のベタを足して保存する
import sys, ctypes, math, time, os
import numpy as np
import pcbnew
from pcbnew import FromMM as MM, ToMM, VECTOR2I
sys.path.insert(0, '/home/claude/rbj/gen')
import place, design

G = 0.1                     # 格子の細かさ (mm)
CLR = 0.2                   # 計算に使う間隔（ルールの 0.15 mm に余裕を足した）
VIA_D, VIA_DRILL = 0.6, 0.3
EDGE = 0.35                 # 基板の端からの距離
W = int(round(place.BW / G)) + 1
H = int(round(place.BH / G)) + 1
N = W * H

WIDTH = {}
for n in ['VBAT', 'BAT_RAW', 'VSW', 'BOOST_SW', 'VBOOST']: WIDTH[n] = 0.6
WIDTH['VBUS_5V'] = 0.4
for n in ['SYS_5V', '3V3_P', 'LCD_LED']: WIDTH[n] = 0.3
for n in ['SPK_P', 'SPK_N']: WIDTH[n] = 0.25
DEFAULT_W = 0.2
CLASSES = [0.2, 0.25, 0.3, 0.4, 0.6]
GND_STUB_W = 0.3

lib = ctypes.CDLL('/home/claude/rbj/gen/libastar.so')
P32 = np.ctypeslib.ndpointer(dtype=np.int32, flags='C_CONTIGUOUS')
P8 = np.ctypeslib.ndpointer(dtype=np.uint8, flags='C_CONTIGUOUS')
lib.astar.argtypes = [ctypes.c_int, ctypes.c_int, P32, P32, ctypes.c_int32, P8, P8, ctypes.c_int, ctypes.c_int,
                      P32, P32, ctypes.c_int, P32, ctypes.c_int, ctypes.c_int]
lib.astar.restype = ctypes.c_int

XS = np.arange(W) * G
YS = np.arange(H) * G

class Grid:
    def __init__(self):
        self.own = {c: np.zeros((2, H, W), np.int32) for c in CLASSES}
        self.vown = np.zeros((2, H, W), np.int32)
        # 基板の端（角の丸み 5 mm を考える）
        X, Y = np.meshgrid(XS, YS)
        d = np.minimum.reduce([X, place.BW - X, Y, place.BH - Y])
        r = 5.0
        for cx, cy in [(r, r), (place.BW - r, r), (r, place.BH - r), (place.BW - r, place.BH - r)]:
            m = (np.abs(X - cx) <= r) & (np.abs(Y - cy) <= r) & ((X - cx) * (cx - place.BW / 2) > 0) & ((Y - cy) * (cy - place.BH / 2) > 0)
            dd = r - np.hypot(X - cx, Y - cy)
            d = np.where(m, np.minimum(d, dd), d)
        self.edge_d = d
        for c in CLASSES:
            self.own[c][:, d < EDGE + c / 2] = -1
        self.vown[:, d < EDGE + VIA_D / 2] = -1

    @staticmethod
    def _mark(arr, mask, net):
        cur = arr[mask]
        arr[mask] = np.where(cur == 0, net, np.where(cur == net, net, -1))

    def mark_dist(self, layers, net, distfn, bbox, extra):
        """distfn(X, Y) -> 物からの距離（中は 0 以下）。extra は物の半分の太さ"""
        x0, y0, x1, y1 = bbox
        for c in CLASSES + ['via']:
            R = (c / 2 if c != 'via' else VIA_D / 2) + CLR + extra
            M = R + 0.8   # 物の大きさ（ビアの半径や線の太さ）の分も含める
            i0, i1 = max(0, int((x0 - M) / G) - 1), min(W, int((x1 + M) / G) + 2)
            j0, j1 = max(0, int((y0 - M) / G) - 1), min(H, int((y1 + M) / G) + 2)
            if i0 >= i1 or j0 >= j1: continue
            X, Y = np.meshgrid(XS[i0:i1], YS[j0:j1])
            m = distfn(X, Y) <= R
            for L in layers:
                arr = (self.own[c] if c != 'via' else self.vown)[L, j0:j1, i0:i1]
                self._mark(arr, m, net)

def seg_dist(X, Y, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    L2 = dx * dx + dy * dy
    if L2 == 0: return np.hypot(X - ax, Y - ay)
    t = np.clip(((X - ax) * dx + (Y - ay) * dy) / L2, 0, 1)
    return np.hypot(X - (ax + t * dx), Y - (ay + t * dy))

def poly_dist(X, Y, pts):
    d = np.full(X.shape, 1e9)
    n = len(pts)
    inside = np.zeros(X.shape, bool)
    for i in range(n):
        ax, ay = pts[i]; bx, by = pts[(i + 1) % n]
        d = np.minimum(d, seg_dist(X, Y, ax, ay, bx, by))
        cond = ((ay > Y) != (by > Y)) & (X < (bx - ax) * (Y - ay) / ((by - ay) if by != ay else 1e-12) + ax)
        inside ^= cond
    return np.where(inside, -1.0, d)

def b2mm(v):  # KiCad の座標 → 基板の mm
    return ToMM(v.x) - place.OX, ToMM(v.y) - place.OY

def pad_poly(pad, layer):
    ps = pcbnew.SHAPE_POLY_SET()
    pad.TransformShapeToPolygon(ps, layer, 0, MM(0.005))
    out = ps.COutline(0)
    return [b2mm(out.CPoint(i)) for i in range(out.PointCount())]

def main(src, dst):
    t0 = time.time()
    board = pcbnew.LoadBoard(src)
    grid = Grid()
    netid = {}
    for name, ni in board.GetNetsByName().items():
        name = str(name)
        if name: netid[name] = ni.GetNetCode()
    # パッド
    pads_by_net = {}
    uid = 5000
    for fp in board.GetFootprints():
        for pad in fp.Pads():
            n = pad.GetNetname()
            nid = netid.get(n, 0)
            if not nid: uid += 1; nid = uid
            layers = [L for L, lid in ((0, pcbnew.F_Cu), (1, pcbnew.B_Cu)) if pad.IsOnLayer(lid)]
            if pad.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
                cx, cy = b2mm(pad.GetPosition()); rr = ToMM(pad.GetDrillSize().x) / 2 + 0.1
                grid.mark_dist([0, 1], -1, lambda X, Y, cx=cx, cy=cy, rr=rr: np.hypot(X - cx, Y - cy) - rr, (cx - rr, cy - rr, cx + rr, cy + rr), 0)
                continue
            if not layers: continue
            pts = pad_poly(pad, pcbnew.F_Cu if 0 in layers else pcbnew.B_Cu)
            xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
            grid.mark_dist(layers, nid, lambda X, Y, pts=pts: poly_dist(X, Y, pts), (min(xs), min(ys), max(xs), max(ys)), 0)
            if n:
                pads_by_net.setdefault(n, []).append(dict(ref=fp.GetReference(), num=pad.GetNumber(), layers=layers, pts=pts,
                                                         c=b2mm(pad.GetPosition()), fc=b2mm(fp.GetPosition())))
    print('pads rasterized %.1fs' % (time.time() - t0))

    tracks = []  # (net, layer, x1, y1, x2, y2, w)
    stub_cells = {}
    vias = []    # (net, x, y)

    def pad_mask(p):
        xs = [q[0] for q in p['pts']]; ys = [q[1] for q in p['pts']]
        i0, i1 = max(0, int(min(xs) / G)), min(W, int(max(xs) / G) + 2)
        j0, j1 = max(0, int(min(ys) / G)), min(H, int(max(ys) / G) + 2)
        X, Y = np.meshgrid(XS[i0:i1], YS[j0:j1])
        m = poly_dist(X, Y, p['pts']) <= 0
        out = np.zeros((2, H, W), np.uint8)
        for L in p['layers']: out[L, j0:j1, i0:i1] |= m
        for (i, j) in stub_cells.get((p['ref'], p['num']), []): out[0, j, i] = 1
        return out

    def add_path(net, w, path):
        nid = netid[net]
        cells = [(c // N, (c % N) % W, (c % N) // W) for c in path]
        # 層が変わるところにビア、同じ層では向きが同じ間をまとめる
        segs = []; cur = [cells[0]]
        for a in cells[1:]:
            if a[0] != cur[-1][0]:
                if len(cur) > 1: segs.append(cur)
                vias.append((net, a[1] * G, a[2] * G))
                grid.mark_dist([0, 1], nid, lambda X, Y, x=a[1] * G, y=a[2] * G: np.hypot(X - x, Y - y) - VIA_D / 2,
                               (a[1] * G, a[2] * G, a[1] * G, a[2] * G), 0)
                cur = [a]
            else:
                cur.append(a)
        if len(cur) > 1: segs.append(cur)
        for s in segs:
            L = s[0][0]
            pts = [s[0]]
            for i in range(1, len(s) - 1):
                d1 = (s[i][1] - pts[-1][1], s[i][2] - pts[-1][2]); d2 = (s[i + 1][1] - s[i][1], s[i + 1][2] - s[i][2])
                if d1[0] * d2[1] - d1[1] * d2[0] != 0 or (d1[0] * d2[0] + d1[1] * d2[1]) < 0: pts.append(s[i])
            pts.append(s[-1])
            for a, b in zip(pts, pts[1:]):
                x1, y1, x2, y2 = a[1] * G, a[2] * G, b[1] * G, b[2] * G
                tracks.append((net, L, x1, y1, x2, y2, w))
                grid.mark_dist([L], nid, lambda X, Y, x1=x1, y1=y1, x2=x2, y2=y2: seg_dist(X, Y, x1, y1, x2, y2) - w / 2,
                               (min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2)), 0)

    def run(net, w, start, target, tpts, costB=20, viacost=150, maxexp=30_000_000):
        c = min([k for k in CLASSES if k >= w - 1e-9])
        tx = np.array([int(round(p[0] / G)) for p in tpts], np.int32)
        ty = np.array([int(round(p[1] / G)) for p in tpts], np.int32)
        out = np.zeros(200000, np.int32)
        n = lib.astar(W, H, grid.own[c].reshape(-1), grid.vown.reshape(-1), netid[net], start.reshape(-1), target.reshape(-1),
                      costB, viacost, tx, ty, len(tx), out, len(out), maxexp)
        return None if n < 0 else out[:n][::-1].tolist()

    failed = []
    # 1) GND のビア（パッドのすぐそばから裏のベタへ）
    ep = [p for p in pads_by_net.get('GND', []) if p['ref'] == 'U5' and p['num'] == '17']
    for p in pads_by_net.get('GND', []):
        if p['layers'] != [0]: continue
        if p['ref'] == 'U5' and p['num'] in ('3', '11', '15') and ep:
            (x1, y1), (x2, y2) = p['c'], ep[0]['c']
            tracks.append(('GND', 0, x1, y1, x2, y2, 0.2))
            grid.mark_dist([0], netid['GND'], lambda X, Y, x1=x1, y1=y1, x2=x2, y2=y2: seg_dist(X, Y, x1, y1, x2, y2) - 0.1,
                           (min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2)), 0)
            continue
        st = pad_mask(p)
        tg = np.zeros((2, H, W), np.uint8)
        cx, cy = p['c']
        i0, i1 = max(0, int((cx - 2.5) / G)), min(W, int((cx + 2.5) / G))
        j0, j1 = max(0, int((cy - 2.5) / G)), min(H, int((cy + 2.5) / G))
        tg[1, j0:j1, i0:i1] = 1
        path = run('GND', GND_STUB_W, st, tg, [p['c']], costB=10, viacost=5, maxexp=400000)
        if path: add_path('GND', GND_STUB_W, path)
        else: failed.append(('GND-fanout', p['ref'], p['num']))
    print('gnd fanout done %.1fs, vias %d' % (time.time() - t0, len(vias)))
    import os
    for spec in os.environ.get('DBG', '').split(','):
        if not spec: continue
        ref, num, cls = spec.split('.')[0], spec.split('.')[1], float(spec.split('.', 2)[2])
        for nn, lst in pads_by_net.items():
            for p in lst:
                if p['ref'] == ref and p['num'] == num:
                    m = pad_mask(p); o = grid.own[cls]
                    vals = o[m.astype(bool)]
                    print('DBG', spec, nn, netid[nn], 'cells', m.sum(), 'free/own', int(((vals == 0) | (vals == netid[nn])).sum()), 'others', sorted(set(vals.tolist()))[:6], 'center', p['c'])

    # 1.5) 混みあう部品のパッドから、先に短い線を出しておく（逃げ道の確保）
    STUB = {'U1': (1.2, 'out'), 'U5': (0.7, 'out'), 'J4': (2.2, 'in'), 'J2': (1.6, 'right'), 'J5': (1.6, 'left')}
    stub_cells = {}
    for net, lst in pads_by_net.items():
        if net == 'GND': continue
        w = WIDTH.get(net, DEFAULT_W)
        c = min([k for k in CLASSES if k >= w - 1e-9])
        for p in lst:
            if p['ref'] not in STUB: continue
            ln, mode = STUB[p['ref']]
            (px, py), (fx, fy) = p['c'], p['fc']
            dx, dy = px - fx, py - fy
            if mode == 'right': ux, uy = 1, 0
            elif mode == 'left': ux, uy = -1, 0
            else:
                ux, uy = (1 if dx > 0 else -1, 0) if abs(dx) > abs(dy) else (0, 1 if dy > 0 else -1)
                if mode == 'in': ux, uy = -ux, -uy
            L = 0
            nid = netid[net]
            best = 0
            for k in range(1, int(ln / G) + 1):
                x, y = px + ux * k * G, py + uy * k * G
                i, j = int(round(x / G)), int(round(y / G))
                if not (0 <= i < W and 0 <= j < H): break
                v = grid.own[c][0, j, i]
                if v not in (0, nid): break
                best = k
            if best * G < 0.5: continue
            x2, y2 = px + ux * best * G, py + uy * best * G
            x1, y1 = round(px / G) * G, round(py / G) * G
            if ux == 0: x2 = x1
            else: y2 = y1
            tracks.append((net, 0, x1, y1, x2, y2, w))
            grid.mark_dist([0], nid, lambda X, Y, x1=x1, y1=y1, x2=x2, y2=y2: seg_dist(X, Y, x1, y1, x2, y2) - w / 2,
                           (min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2)), 0)
            cells = []
            n_ = int(round(max(abs(x2 - x1), abs(y2 - y1)) / G))
            for k in range(n_ + 1):
                cells.append((int(round((x1 + (x2 - x1) * k / max(n_, 1)) / G)), int(round((y1 + (y2 - y1) * k / max(n_, 1)) / G))))
            stub_cells[(p['ref'], p['num'])] = cells

    if os.environ.get('DUMP'):
        cx, cy = 70.05, 117.05
        i0, j0 = int((cx - 4) / G), int((cy - 4) / G)
        np.save('/tmp/own025.npy', grid.own[0.25][0, j0:j0 + 80, i0:i0 + 80]); np.save('/tmp/own02.npy', grid.own[0.2][0, j0:j0 + 80, i0:i0 + 80])
        print('NETIDS', {k: netid[k] for k in ['SPK_P', 'SPK_N', 'I2S_LRCK', 'GND', 'SYS_5V']})
    # 2) ほかのネット（太いもの → 短いもの の順）
    def span(n):
        cs = [p['c'] for p in pads_by_net[n]]
        return (max(c[0] for c in cs) - min(c[0] for c in cs)) + (max(c[1] for c in cs) - min(c[1] for c in cs))
    nets = [n for n in pads_by_net if n != 'GND' and len(pads_by_net[n]) >= 2]
    nets.sort(key=lambda n: (-WIDTH.get(n, DEFAULT_W), span(n)))
    prio = [n for n in os.environ.get('PRIO', '').split(',') if n]
    nets = [n for n in prio if n in nets] + [n for n in nets if n not in prio]
    FIRST = {'3V3_P': 'U4', 'SYS_5V': 'U1', 'VBUS_5V': 'U1', 'VBOOST': 'D2', 'VSW': 'SW3', 'VBAT': 'Q3', 'BAT_RAW': 'J1'}
    for net in nets:
        w = WIDTH.get(net, DEFAULT_W)
        pads = pads_by_net[net][:]
        first = FIRST.get(net)
        pads.sort(key=lambda p: 0 if p['ref'] == first else 1)
        conn = pad_mask(pads[0]); rest = pads[1:]
        ok = True
        while rest:
            tg = np.zeros((2, H, W), np.uint8)
            masks = [pad_mask(p) for p in rest]
            for m in masks: tg |= m
            path = run(net, w, conn, tg, [p['c'] for p in rest])
            if not path:
                failed.append((net, [p['ref'] + '.' + p['num'] for p in rest])); ok = False; break
            add_path(net, w, path)
            endc = path[-1]
            hit = [i for i, m in enumerate(masks) if m.reshape(-1)[endc]]
            i = hit[0]
            conn |= masks[i]
            for c in path: conn.reshape(-1)[c] = 1
            rest.pop(i)
        print(f'{net:12s} {"ok" if ok else "FAIL"} {time.time() - t0:.1f}s')

    for spec in os.environ.get('PROBE', '').split(';'):
        if not spec: continue
        x, y, L = [float(v) for v in spec.split(',')]
        i, j = int(round(x / G)), int(round(y / G))
        print('PROBE', x, y, int(L), {c: int(grid.own[c][int(L), j, i]) for c in CLASSES}, 'via', int(grid.vown[int(L), j, i]))
    gv = [v for v in vias if v[0] == 'GND']
    print('first GND vias', gv[:3], 'count', len(gv))
    # 先がどこにもつながっていない線を縮める・消す（基板に書く前に、Python のリストの上で）
    def on_seg(p, t, tol):
        ax, ay, bx, by = t[2], t[3], t[4], t[5]
        dx, dy = bx - ax, by - ay; L2 = dx * dx + dy * dy
        u = 0 if L2 == 0 else max(0, min(1, ((p[0] - ax) * dx + (p[1] - ay) * dy) / L2))
        return math.hypot(p[0] - ax - u * dx, p[1] - ay - u * dy) <= tol + 1e-6
    def in_pad(net, L, p):
        for d in pads_by_net.get(net, []):
            if L in d['layers']:
                X = np.array([[p[0]]]); Y = np.array([[p[1]]])
                if poly_dist(X, Y, d['pts'])[0, 0] <= 0: return True
        return False
    T = [list(t) + [False] for t in tracks]
    removed = shortened = 0
    changed = True
    while changed:
        changed = False
        for t in T:
            if t[7]: continue
            for which in (0, 1):
                E = (t[2], t[3]) if which == 0 else (t[4], t[5]); A = (t[4], t[5]) if which == 0 else (t[2], t[3])
                if math.hypot(E[0] - A[0], E[1] - A[1]) < 1e-6: t[7] = True; changed = True; break
                ok = any(o is not t and not o[7] and o[0] == t[0] and o[1] == t[1] and on_seg(E, o, o[6] / 2) for o in T)
                ok = ok or any(v[0] == t[0] and math.hypot(E[0] - v[1], E[1] - v[2]) <= VIA_D / 2 for v in vias)
                ok = ok or in_pad(t[0], t[1], E)
                if ok: continue
                cands = [A]
                for o in T:
                    if o is t or o[7] or o[0] != t[0] or o[1] != t[1]: continue
                    for q in ((o[2], o[3]), (o[4], o[5])):
                        if on_seg(q, t, t[6] / 2): cands.append(q)
                for v in vias:
                    if v[0] == t[0] and on_seg((v[1], v[2]), t, t[6] / 2): cands.append((v[1], v[2]))
                for d in pads_by_net.get(t[0], []):
                    if t[1] in d['layers'] and on_seg(d['c'], t, t[6] / 2): cands.append(d['c'])
                best = min(cands, key=lambda q: math.hypot(q[0] - E[0], q[1] - E[1]))
                if math.hypot(best[0] - E[0], best[1] - E[1]) < 1e-6: continue
                if math.hypot(best[0] - A[0], best[1] - A[1]) < 1e-6: t[7] = True; removed += 1
                else:
                    if which == 0: t[2], t[3] = best
                    else: t[4], t[5] = best
                    shortened += 1
                changed = True
                break
    tracks = [tuple(t[:7]) for t in T if not t[7]]
    print('dangling: removed', removed, 'shortened', shortened)

    # 基板に書き込む
    for net, L, x1, y1, x2, y2, w in tracks:
        t = pcbnew.PCB_TRACK(board)
        t.SetStart(VECTOR2I(MM(place.OX + x1), MM(place.OY + y1))); t.SetEnd(VECTOR2I(MM(place.OX + x2), MM(place.OY + y2)))
        t.SetWidth(MM(w)); t.SetLayer(pcbnew.F_Cu if L == 0 else pcbnew.B_Cu); t.SetNet(board.FindNet(net)); board.Add(t)
    for net, x, y in vias:
        v = pcbnew.PCB_VIA(board)
        v.SetPosition(VECTOR2I(MM(place.OX + x), MM(place.OY + y))); v.SetWidth(MM(VIA_D)); v.SetDrill(MM(VIA_DRILL))
        v.SetNet(board.FindNet(net)); board.Add(v)
    board.Save(dst)
    print('tracks', len(tracks), 'vias', len(vias), 'failed', failed)
    print('FAILED_NETS=' + ','.join(f[0] for f in failed if not f[0].startswith('GND')))

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
