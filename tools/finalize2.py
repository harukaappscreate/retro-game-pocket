# 配線した基板に、GND のベタ、シルク（ドット文字・アイコン・QR コード）を足して、DRC をかける
import sys, pcbnew
import numpy as np
from pcbnew import FromMM as MM, VECTOR2I
sys.path.insert(0, '/home/claude/rbj/gen')
import place

SRC, DST, REPORT = sys.argv[1], sys.argv[2], sys.argv[3]
REPO = 'https://github.com/harukaappscreate/retro-game-pocket'
b = pcbnew.LoadBoard(SRC)
def V(x, y): return VECTOR2I(MM(place.OX + x), MM(place.OY + y))
FS, BS = pcbnew.F_SilkS, pcbnew.B_SilkS

# --- GND のベタ（表と裏）。SMD パッドはべったり、スルーホールだけサーマル ---
gnd = b.FindNet('GND')
for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
    z = pcbnew.ZONE(b); z.SetLayer(layer); z.SetNet(gnd)
    ol = z.Outline(); ol.NewOutline()
    m = 0.5
    for x, y in [(m, m), (place.BW - m, m), (place.BW - m, place.BH - m), (m, place.BH - m)]:
        ol.Append(MM(place.OX + x), MM(place.OY + y))
    z.SetLocalClearance(MM(0.25)); z.SetMinThickness(MM(0.25))
    z.SetThermalReliefGap(MM(0.3)); z.SetThermalReliefSpokeWidth(MM(0.4))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THT_THERMAL)
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    b.Add(z)

# --- 描く道具 ---
def text(s, x, y, size=1.0, layer=FS, bold=False, just=0):
    t = pcbnew.PCB_TEXT(b); t.SetText(s); t.SetPosition(V(x, y)); t.SetLayer(layer)
    t.SetTextSize(VECTOR2I(MM(size), MM(size))); t.SetTextThickness(MM(size * (0.2 if bold else 0.15)))
    if layer == BS: t.SetMirrored(True)
    if just < 0: t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT)
    elif just > 0: t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_RIGHT)
    b.Add(t)
def rect(x0, y0, x1, y1, layer=FS, w=0.15, fill=False):
    s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_RECT); s.SetLayer(layer)
    s.SetStart(V(x0, y0)); s.SetEnd(V(x1, y1)); s.SetWidth(MM(w if not fill else 0.01)); s.SetFilled(fill); b.Add(s)
def line(x0, y0, x1, y1, layer=FS, w=0.15):
    s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetLayer(layer)
    s.SetStart(V(x0, y0)); s.SetEnd(V(x1, y1)); s.SetWidth(MM(w)); b.Add(s)
def circle(cx, cy, r, layer=FS, w=0.15):
    s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_CIRCLE); s.SetLayer(layer)
    s.SetStart(V(cx, cy)); s.SetEnd(V(cx + r, cy)); s.SetWidth(MM(w)); b.Add(s)
def bits(bm, x0, y0, px, layer=FS, mirror=False):
    """1 ビットの絵（2 次元の 0/1）を、横につながった点ごとに長方形で描く。mirror は裏から見て正しい向きにする"""
    bm = np.asarray(bm, bool)
    h, w = bm.shape
    for j in range(h):
        i = 0
        while i < w:
            if bm[j, i]:
                k = i
                while k + 1 < w and bm[j, k + 1]: k += 1
                a, c = (w - 1 - k, w - 1 - i) if mirror else (i, k)
                rect(x0 + a * px, y0 + j * px, x0 + (c + 1) * px, y0 + (j + 1) * px, layer=layer, fill=True)
                i = k + 1
            else:
                i += 1

# 5x7 のドット文字
FONT = {
    'A': ['.###.', '#...#', '#...#', '#####', '#...#', '#...#', '#...#'],
    'C': ['.###.', '#...#', '#....', '#....', '#....', '#...#', '.###.'],
    'E': ['#####', '#....', '#....', '####.', '#....', '#....', '#####'],
    'G': ['.###.', '#...#', '#....', '#.###', '#...#', '#...#', '.###.'],
    'K': ['#...#', '#..#.', '#.#..', '##...', '#.#..', '#..#.', '#...#'],
    'M': ['#...#', '##.##', '#.#.#', '#.#.#', '#...#', '#...#', '#...#'],
    'O': ['.###.', '#...#', '#...#', '#...#', '#...#', '#...#', '.###.'],
    'P': ['####.', '#...#', '#...#', '####.', '#....', '#....', '#....'],
    'R': ['####.', '#...#', '#...#', '####.', '#.#..', '#..#.', '#...#'],
    'T': ['#####', '..#..', '..#..', '..#..', '..#..', '..#..', '..#..'],
    ' ': ['...', '...', '...', '...', '...', '...', '...'],
}
def pixel_text(s, cx, y0, px, layer=FS, mirror=False):
    cols = []
    for ch in s:
        g = FONT[ch]
        for c in range(len(g[0])): cols.append([g[r][c] == '#' for r in range(7)])
        cols.append([False] * 7)
    cols = cols[:-1]
    bm = np.array(cols).T
    bits(bm, cx - bm.shape[1] * px / 2, y0, px, layer, mirror)
    return bm.shape[1] * px

BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
def swatch(x0, y0, sub, k, layer=FS, frame=True):
    if frame: rect(x0 - 0.06, y0 - 0.06, x0 + 4 * sub + 0.06, y0 + 4 * sub + 0.06, layer=layer, w=0.08)
    bm = [[(BAYER[j][i] < k + 1 and k > 0) for i in range(4)] for j in range(4)]
    bits(bm, x0, y0, sub, layer)

ARROW = ['...#...', '..###..', '.#####.', '#######']
def arrow(cx, cy, direction, px=0.32):
    a = np.array([[c == '#' for c in r] for r in ARROW])
    if direction == 'down': a = a[::-1]
    elif direction == 'left': a = a.T
    elif direction == 'right': a = a.T[:, ::-1]
    bits(a, cx - a.shape[1] * px / 2, cy - a.shape[0] * px / 2, px)

# ===================== 表 =====================
# 液晶モジュール（MSP2807 互換）の場所
for (cx, cy, dx, dy) in [(3.5, 1.0, 1, 1), (89.5, 1.0, -1, 1), (3.5, 51.0, 1, -1), (89.5, 51.0, -1, -1)]:
    line(cx, cy, cx + 5 * dx, cy); line(cx, cy, cx, cy + 5 * dy)
text('2.8" SPI LCD MODULE (ILI9341 / MSP2807) - 4 x M3 SPACERS', 48, 2.9, 0.9)
text('PIN 1', 7.8, 9.5, 0.8, just=-1)

# タイトル
text('haruka_apps', 46, 55.4, 1.0)
pixel_text('RETRO GAME', 46, 56.6, 0.36)
pixel_text('POCKET', 46, 59.9, 0.6)
for k in range(16):
    swatch(46 - 8 * 1.25 + k * 1.25, 65.2, 0.27, k, frame=False)
text('for Pyxel - unofficial', 46, 68.4, 0.8)
FACE = np.load('/home/claude/rbj/logo/face_bits.npy')
fpx = 0.225
bits(FACE, 46 - FACE.shape[1] * fpx / 2, 69.8, fpx)

# ボタン
for ref, d in [('SW10', 'up'), ('SW11', 'down'), ('SW12', 'left'), ('SW13', 'right')]:
    x, y, _ = place.P[ref]; arrow(x, y + 4.9, d)
for ref, ch in [('SW14', 'A'), ('SW15', 'B'), ('SW16', 'X'), ('SW17', 'Y')]:
    x, y, _ = place.P[ref]; circle(x, y + 5.2, 1.35); text(ch, x, y + 5.2, 1.2, bold=True)
for ref, label in [('SW18', 'START'), ('SW19', 'SELECT')]:
    x, y, _ = place.P[ref]; rect(x - 4.2, y + 3.9, x + 4.2, y + 5.9, w=0.12); text(label, x, y + 4.9, 0.9, bold=True)
for ref, label in [('SW1', 'RESET'), ('SW2', 'BOOT')]:
    x, y, _ = place.P[ref]; text(label, x, y - 3.9, 0.8)

# 電源まわりの印
text('ON', 3.6, 96.3, 0.8, just=-1)
text('CHG', 11.5, 93.2, 0.8)
text('PWR', 22.7, 133.0, 0.8, just=-1)
text('BATT', 2.2, 113.2, 0.8, just=-1)
for ref, lab in [('TP1', 'BAT'), ('TP2', '5V1'), ('TP3', 'SYS'), ('TP4', '3V3'), ('TP5', 'GND')]:
    x, y, _ = place.P[ref]; text(lab, x, y - 2.0, 0.8)
text('SPK', 83.0, 116.0, 0.8)
text('EXT', 84.0, 86.6, 0.8)
for i, s in enumerate(['3V3', 'GND', 'SCL', 'SDA', 'TX', 'RX']):
    text(s, 86.3, 89.0 + i * 2.54, 0.8, just=1)
text('microSD', 80.5, 33.5, 0.8)
text('USB-C ON STAMP-P4', 46, 108.0, 0.8)

# ===================== 裏 =====================
BIG = np.load('/home/claude/rbj/logo/big_bits.npy')
bpx = 0.3
bits(BIG, 46 - BIG.shape[1] * bpx / 2, 4.0, bpx, layer=BS, mirror=True)
text('haruka_apps', 46, 52.6, 1.1, layer=BS)
pixel_text('RETRO GAME POCKET', 46, 54.0, 0.34, layer=BS, mirror=True)
info = ['rev 0.3  (2026-12-20)  -  Retro Board Jam 2026', 'Unofficial handheld for Pyxel. Not affiliated with Pyxel or M5Stack.',
        'MIT License  (c) 2026 haruka_apps', 'BATTERY: 1S LiPo with protection circuit, JST-PH (pin 1 = +)',
        'SPEAKER: 8 ohm 1 W, JST-PH', 'github.com/harukaappscreate/retro-game-pocket']
for i, s in enumerate(info):
    text(s, 46, 59.6 + i * 1.9, 0.9, layer=BS)
# 電池を貼る場所
for (cx, cy, dx, dy) in [(14, 74, 1, 1), (78, 74, -1, 1), (14, 108, 1, -1), (78, 108, -1, -1)]:
    line(cx, cy, cx + 4 * dx, cy, layer=BS); line(cx, cy, cx, cy + 4 * dy, layer=BS)
text('BATTERY HERE (1S LiPo, double-sided tape)', 46, 91, 1.0, layer=BS)
# QR コード（白いシルクが明るいところ、黒いレジストが暗いところ）
import qrcode
q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, border=2); q.add_data(REPO); q.make(fit=True)
qm = np.array(q.get_matrix(), bool)
qpx = 0.5
qx0 = 20 - qm.shape[1] * qpx / 2; qy0 = 112.5
bits(~qm, qx0, qy0, qpx, layer=BS, mirror=True)
# 16 段の網目、MML、ねこ
for k in range(16):
    col, row = k % 8, k // 8
    swatch(54 + (7 - col) * 2.6, 113.5 + row * 3.0, 0.55, k, layer=BS)  # 裏から見て左から右へ濃くなる
text('16 STEPS OF DITHER', 64.2, 121.8, 0.8, layer=BS)
text('T120 L8 O4 CDEFGAB>C', 64.2, 124.4, 0.9, layer=BS)
CAT = ['.#.....#.', '##.....##', '#########', '#.#####.#', '#########', '###.#.###', '.#######.', '..#####..']
bits([[c == '#' for c in r] for r in CAT], 64.2 - 4.5 * 0.6, 126.0, 0.6, layer=BS, mirror=True)

# 記号を消すもの
for fp in b.GetFootprints():
    r = fp.GetReference()
    if r.startswith('SW1') or r in ('SW1', 'SW2') or r.startswith('H') or r.startswith('TP') or r[0] in 'RCDQL' or r == 'J5':
        fp.Reference().SetVisible(False)
    if r == 'U1': fp.Reference().SetPosition(V(46, 112.8))

b.GetDesignSettings().SetAuxOrigin(V(0, place.BH))
b.GetDesignSettings().SetGridOrigin(V(0, place.BH))
filler = pcbnew.ZONE_FILLER(b); filler.Fill(b.Zones())
b.Save(DST)
pcbnew.WriteDRCReport(b, REPORT, pcbnew.EDA_UNITS_MILLIMETRES, True)
print('saved', DST, 'qr', qm.shape)
