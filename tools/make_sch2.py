# 回路図（KiCad 7 形式）を、ブロックごとのシートに分けて作る。最初のページは構成図
#   - ピンから短い線を出して、その先にラベル（ほかのシートとつながるものはグローバルラベル）
#   - GND は GND の記号
import uuid, copy, json
from sexp import *
import libinfo, design

PROJ = 'retro-game-pocket'
OUT = '/home/claude/rbj/proj/'
G = 2.54
def U(): return str(uuid.uuid4())
def snap(v, g=1.27): return round(v / g) * g
def S(x): return Sym(x)
def font(sz=1.27, extra=None, bold=False):
    f = [S('font'), [S('size'), sz, sz]]
    if bold: f.append(S('bold'))
    e = [S('effects'), f]
    if extra: e += extra
    return e

# ---------- Stamp-P4 の記号（make_sch.py と同じ） ----------
def make_stamp_symbol():
    left = list(range(1, 20)) + [None] + list(range(39, 46))
    right = list(range(20, 39)) + [None] + list(range(46, 66))
    rows = max(len(left), len(right))
    top = (rows - 1) * G / 2
    w = 33.02
    body = [S('symbol'), 'Stamp-P4_0_1',
            [S('rectangle'), [S('start'), -w / 2, top + G], [S('end'), w / 2, -top - G],
             [S('stroke'), [S('width'), 0.254], [S('type'), S('default')]], [S('fill'), [S('type'), S('background')]]]]
    pins = [S('symbol'), 'Stamp-P4_1_1']
    for side, lst in ((0, left), (1, right)):
        for i, n in enumerate(lst):
            if n is None: continue
            name, typ = design.STAMP_PINS[n]
            y = top - i * G
            x = -w / 2 - G if side == 0 else w / 2 + G
            pins.append([S('pin'), S(typ), S('line'), [S('at'), x, y, 0 if side == 0 else 180], [S('length'), G],
                         [S('name'), name, font()], [S('number'), str(n), font()]])
    return [S('symbol'), 'Stamp-P4', [S('pin_names'), [S('offset'), 1.016]], [S('in_bom'), S('yes')], [S('on_board'), S('yes')],
            [S('property'), 'Reference', 'U', [S('at'), 0, top + 2 * G, 0], font()],
            [S('property'), 'Value', 'Stamp-P4', [S('at'), 0, -top - 2 * G, 0], font()],
            [S('property'), 'Footprint', 'HandheldParts:Stamp-P4', [S('at'), 0, 0, 0], font(extra=[S('hide')])],
            [S('property'), 'Datasheet', 'https://docs.m5stack.com/en/core/Stamp-P4', [S('at'), 0, 0, 0], font(extra=[S('hide')])],
            [S('property'), 'ki_description', 'M5Stack Stamp-P4 (ESP32-P4NRW32, 16MB Flash, 32MB PSRAM). Pin map from M5Stack docs', [S('at'), 0, 0, 0], font(extra=[S('hide')])],
            body, pins]

STAMP_SYM = make_stamp_symbol()
lib = [S('kicad_symbol_lib'), [S('version'), S('20220914')], [S('generator'), S('kicad_symbol_editor')], STAMP_SYM]
open(OUT + 'lib/HandheldParts.kicad_sym', 'w').write(dump(lib) + '\n')

def get_sym(libname, name):
    if libname == 'HandheldParts': return copy.deepcopy(STAMP_SYM)
    return copy.deepcopy(libinfo.resolve(libname, name))

def sym_extent(sym):
    ps = libinfo.pins(sym)
    if not ps: return (-2.54, -2.54, 2.54, 2.54)
    xs = [p['x'] for p in ps]; ys = [p['y'] for p in ps]
    return (min(xs), min(ys), max(xs), max(ys))

# ---------- シート ----------
SHEETS = [  # (ブロック名, シート名, ファイル, 見出し, 色)
    ('POWER', 'Power', 'power', 'Power: battery charger, reverse-battery protection, 5.1 V boost, 3.3 V LDO, test points', (255, 236, 214)),
    ('MCU', 'MCU', 'mcu', 'MCU: M5Stack Stamp-P4 (ESP32-P4), RESET / BOOT, EXT header', (222, 236, 255)),
    ('LCD', 'LCD', 'lcd', 'LCD: 2.8" SPI module socket (ILI9341) and backlight switch', (226, 247, 230)),
    ('AUDIO', 'Audio', 'audio', 'Audio: I2S class-D amplifier (MAX98357A)', (247, 230, 247)),
    ('SD', 'microSD', 'sd', 'microSD: 4-bit SD bus with pull-ups', (255, 250, 214)),
    ('BUTTONS', 'Buttons', 'buttons', 'Buttons: D-pad, A / B / X / Y, START, SELECT (to GND, internal pull-ups)', (236, 236, 236)),
    ('MECH', 'Mechanical', 'mech', 'Mechanical: mounting holes (board corners) and LCD module holes (M3)', (236, 236, 236)),
]
root_uuid = U()
sheet_uuid = {b: U() for b, *_ in SHEETS}

# どのネットがどのシートに出てくるか
net_sheets = {}
for Pt in design.PARTS:
    for n in Pt['pins'].values():
        if n: net_sheets.setdefault(n, set()).add(Pt['block'])
for n in design.PWR_FLAGS: net_sheets.setdefault(n, set()).add('POWER')

ANG_VEC = {0: (1, 0), 90: (0, -1), 180: (-1, 0), 270: (0, 1)}  # 画面の向き（90 = 上）
records = {}

def build_sheet(block, title, sheetname, fname, page):
    items = []; lib_symbols = [S('lib_symbols')]; seen = set(); pwr_n = [0]
    def add_lib(lib_id, sym):
        if lib_id not in seen:
            s = copy.deepcopy(sym); s[1] = lib_id; lib_symbols.append(s); seen.add(lib_id)
    path = '/' + root_uuid + '/' + sheet_uuid[block]
    def wire(x1, y1, x2, y2):
        items.append([S('wire'), [S('pts'), [S('xy'), x1, y1], [S('xy'), x2, y2]], [S('stroke'), [S('width'), 0], [S('type'), S('default')]], [S('uuid'), U()]])
    def label(net, x, y, ang):
        just = S('left') if ang in (0, 90) else S('right')
        if net == 'GND':
            sym = get_sym('power', 'GND'); add_lib('power:GND', sym)
            rot = {270: 0, 0: 90, 90: 180, 180: 270}[ang]
            pwr_n[0] += 1
            ref = f'#PWR_{block}_{pwr_n[0]:02d}'
            items.append([S('symbol'), [S('lib_id'), 'power:GND'], [S('at'), x, y, rot], [S('unit'), 1], [S('in_bom'), S('no')], [S('on_board'), S('no')], [S('dnp'), S('no')],
                          [S('uuid'), U()],
                          [S('property'), 'Reference', ref, [S('at'), x, y + 6, 0], font(extra=[S('hide')])],
                          [S('property'), 'Value', 'GND', [S('at'), x, y + 3.8, 0], font(1.0, extra=[S('hide')])],
                          [S('property'), 'Footprint', '', [S('at'), x, y, 0], font(extra=[S('hide')])],
                          [S('property'), 'Datasheet', '', [S('at'), x, y, 0], font(extra=[S('hide')])],
                          [S('pin'), '1', [S('uuid'), U()]],
                          [S('instances'), [S('project'), PROJ, [S('path'), path, [S('reference'), ref], [S('unit'), 1]]]]])
        elif len(net_sheets.get(net, ())) > 1:
            items.append([S('global_label'), net, [S('shape'), S('bidirectional')], [S('at'), x, y, ang], [S('fields_autoplaced')],
                          font(extra=[[S('justify'), just]]), [S('uuid'), U()],
                          [S('property'), 'Intersheetrefs', '${INTERSHEET_REFS}', [S('at'), x, y, 0], font(extra=[[S('justify'), just], S('hide')])]])
        else:
            items.append([S('label'), net, [S('at'), x, y, ang], [S('fields_autoplaced')], font(extra=[[S('justify'), just, S('bottom')]]), [S('uuid'), U()]])
    def place(Pt, X, Y, sym, show_val=True):
        lib_id = f"{Pt['lib']}:{Pt['sym']}"
        add_lib(lib_id, sym)
        ex = sym_extent(sym); sid = U()
        inst = [S('symbol'), [S('lib_id'), lib_id], [S('at'), X, Y, 0], [S('unit'), 1],
                [S('in_bom'), S('no' if Pt.get('nobom') else 'yes')], [S('on_board'), S('yes')], [S('dnp'), S('no')], [S('uuid'), sid],
                [S('property'), 'Reference', Pt['ref'], [S('at'), X + ex[2] + 1.27, Y - ex[3] - 1.27, 0], font(extra=[[S('justify'), S('left')]])],
                [S('property'), 'Value', Pt['value'], [S('at'), X + ex[2] + 1.27, Y - ex[1] + 2.54, 0], font(extra=[[S('justify'), S('left')]])],
                [S('property'), 'Footprint', Pt['fp'], [S('at'), X, Y, 0], font(extra=[S('hide')])],
                [S('property'), 'Datasheet', '~', [S('at'), X, Y, 0], font(extra=[S('hide')])]]
        if Pt.get('mpn'): inst.append([S('property'), 'MPN', Pt['mpn'], [S('at'), X, Y, 0], font(extra=[S('hide')])])
        pins = libinfo.pins(sym)
        for p in pins: inst.append([S('pin'), p['num'], [S('uuid'), U()]])
        inst.append([S('instances'), [S('project'), PROJ, [S('path'), path, [S('reference'), Pt['ref']], [S('unit'), 1]]]])
        items.append(inst)
        done = set()
        for p in pins:
            px, py = X + p['x'], Y - p['y']
            key = (round(px, 2), round(py, 2))
            net = Pt['pins'].get(p['num'])
            if key in done: continue
            done.add(key)
            ang = int((p['rot'] + 180) % 360)
            dx, dy = ANG_VEC[ang]
            if net:
                L = 2.54
                ex_, ey_ = px + dx * L, py + dy * L
                wire(px, py, ex_, ey_)
                label(net, ex_, ey_, ang)
            elif p['type'] != 'no_connect':
                items.append([S('no_connect'), [S('at'), px, py], [S('uuid'), U()]])
        records[Pt['ref']] = dict(sheet=sheet_uuid[block], sym=sid, sheetname=sheetname, sheetfile=fname)
    # 部品を並べる（左上から、行に詰める）
    x0, y0, bw = 25.4, 40.64, 370
    cx = cy = rh = 0
    for Pt in [p for p in design.PARTS if p['block'] == block]:
        sym = get_sym(Pt['lib'], Pt['sym']); ex = sym_extent(sym)
        w = (ex[2] - ex[0]) + 48; h = (ex[3] - ex[1]) + 22
        if cx + w > bw and cx > 0: cx = 0; cy += rh; rh = 0
        X = snap(x0 + cx + 22 - ex[0], 2.54); Y = snap(y0 + cy + ex[3] + 8, 2.54)
        place(Pt, X, Y, sym); cx += w; rh = max(rh, h)
    if block == 'POWER':
        fy = snap(y0 + cy + rh + 10, 2.54)
        for i, net in enumerate(design.PWR_FLAGS):
            sym = get_sym('power', 'PWR_FLAG'); add_lib('power:PWR_FLAG', sym)
            X = snap(50 + i * 30, 2.54); ref = f'#FLG0{i+1}'
            items.append([S('symbol'), [S('lib_id'), 'power:PWR_FLAG'], [S('at'), X, fy, 0], [S('unit'), 1], [S('in_bom'), S('no')], [S('on_board'), S('no')], [S('dnp'), S('no')],
                          [S('uuid'), U()],
                          [S('property'), 'Reference', ref, [S('at'), X, fy - 5, 0], font(extra=[S('hide')])],
                          [S('property'), 'Value', 'PWR_FLAG', [S('at'), X, fy - 3.8, 0], font(1.0)],
                          [S('property'), 'Footprint', '', [S('at'), X, fy, 0], font(extra=[S('hide')])],
                          [S('property'), 'Datasheet', '~', [S('at'), X, fy, 0], font(extra=[S('hide')])],
                          [S('pin'), '1', [S('uuid'), U()]],
                          [S('instances'), [S('project'), PROJ, [S('path'), path, [S('reference'), ref], [S('unit'), 1]]]]])
            wire(X, fy, X, fy + 2.54); label(net, X, fy + 2.54, 270)
    items.append([S('text'), title, [S('at'), 25.4, 25.4, 0], font(2.5, [[S('justify'), S('left'), S('bottom')]], bold=True), [S('uuid'), U()]])
    sch = [S('kicad_sch'), [S('version'), S('20230121')], [S('generator'), S('eeschema')], [S('uuid'), U()], [S('paper'), 'A3'],
           [S('title_block'), [S('title'), 'haruka_apps RETRO GAME POCKET - ' + sheetname], [S('date'), '2026-12-20'], [S('rev'), '0.3'],
            [S('company'), 'haruka_apps'], [S('comment'), 1, 'Unofficial handheld board for Pyxel - not tested'], [S('comment'), 2, 'License: MIT (c) 2026 haruka_apps']],
           lib_symbols] + items
    open(OUT + fname, 'w').write(dump(sch) + '\n')

for page, (block, sheetname, short, title, color) in enumerate(SHEETS, start=2):
    build_sheet(block, title, sheetname, f'{PROJ}-{short}.kicad_sch', page)

# ---------- 最初のページ：構成図 ----------
items = []
def text(t, x, y, sz=1.8, bold=False, just='left'):
    items.append([S('text'), t, [S('at'), x, y, 0], font(sz, [[S('justify'), S(just), S('bottom')]], bold=bold), [S('uuid'), U()]])
def line(pts, w=0.4):
    items.append([S('polyline'), [S('pts')] + [[S('xy'), x, y] for x, y in pts], [S('stroke'), [S('width'), w], [S('type'), S('default')]], [S('uuid'), U()]])
def arrow(x1, y1, x2, y2, lab=None, both=False):
    line([(x1, y1), (x2, y2)])
    import math
    a = math.atan2(y2 - y1, x2 - x1)
    for (px, py, aa) in ([(x2, y2, a)] + ([(x1, y1, a + math.pi)] if both else [])):
        l = 2.5
        line([(px - l * math.cos(aa - 0.45), py - l * math.sin(aa - 0.45)), (px, py), (px - l * math.cos(aa + 0.45), py - l * math.sin(aa + 0.45))])
    if lab: text(lab, (x1 + x2) / 2 + 1.5, (y1 + y2) / 2 - 1.0, 1.6)

POS = {  # シートの箱の場所（x, y, w, h）
    'POWER': (40, 70, 70, 40), 'MCU': (175, 80, 70, 60), 'LCD': (300, 45, 70, 30),
    'AUDIO': (300, 95, 70, 30), 'SD': (300, 145, 70, 30), 'BUTTONS': (175, 175, 70, 30), 'MECH': (40, 175, 70, 30),
}
for page, (block, sheetname, short, title, color) in enumerate(SHEETS, start=2):
    x, y, w, h = POS[block]
    items.append([S('sheet'), [S('at'), x, y], [S('size'), w, h], [S('fields_autoplaced')],
                  [S('stroke'), [S('width'), 0.3], [S('type'), S('solid')]],
                  [S('fill'), [S('color'), color[0], color[1], color[2], 1.0]],
                  [S('uuid'), sheet_uuid[block]],
                  [S('property'), 'Sheetname', sheetname, [S('at'), x, y - 0.7, 0], font(2.0, [[S('justify'), S('left'), S('bottom')]])],
                  [S('property'), 'Sheetfile', f'{PROJ}-{short}.kicad_sch', [S('at'), x, y + h + 0.6, 0], font(1.27, [[S('justify'), S('left'), S('top')]])],
                  [S('instances'), [S('project'), PROJ, [S('path'), '/' + root_uuid, [S('page'), str(page)]]]]])
DESC = {
    'POWER': ['1S LiPo + MCP73831 charger (500 mA)', 'Q3: reverse-battery protection', 'MT3608 boost 5.1 V -> Stamp VIN', 'AP2112K 3.3 V for LCD / microSD'],
    'MCU': ['M5Stack Stamp-P4 (ESP32-P4)', '16 MB flash / 32 MB PSRAM', 'USB-C on the module:', 'programming + charging'],
    'LCD': ['ILI9341 240x320, SPI', 'Q2 backlight switch'],
    'AUDIO': ['MAX98357A, I2S', '8 ohm 1 W speaker (JST-PH)'],
    'SD': ['4-bit SD bus', 'card detect'],
    'BUTTONS': ['10 x 6 mm tact switches'],
    'MECH': ['4 x M2.5 (corners)', '4 x M3 (LCD module)'],
}
for b, lines in DESC.items():
    x, y, w, h = POS[b]
    for i, t in enumerate(lines): text(t, x + 3, y + 9 + i * 4.2, 1.5)
# つながり
arrow(110, 85, 175, 95, 'VIN 5.1 V')
arrow(175, 105, 110, 98, 'USB 5 V (charge)')
arrow(175, 120, 110, 105, 'SYS_5V')
arrow(245, 95, 300, 60, 'SPI')
arrow(245, 110, 300, 110, 'I2S')
arrow(245, 125, 300, 160, 'SDMMC 4-bit')
arrow(210, 175, 210, 140, 'GPIO x 10')
arrow(110, 100, 300, 70, None)
text('3V3_P', 200, 78, 1.6)
text('haruka_apps RETRO GAME POCKET', 40, 30, 4.0, bold=True)
text('Unofficial handheld game board for Pyxel  (rev 0.3, 2026-12-20)', 40, 37, 2.0)
notes = [
    'Not affiliated with Pyxel, its author, M5Stack, or fabPlane. Not manufactured or tested yet. No warranty.',
    'Stamp-P4 pin map: from M5Stack docs (pin map image and SCH_Stamp-P4 2026-03-16). Pads from M5Stack M5_Hardware Stamp-P4.kicad_mod (MIT).',
    'Inside the Stamp-P4, VIN and USB 5 V are joined by ideal diodes (CH213K) into SYS_5V. Q1 turns the boost off while USB is plugged in.',
    'Use a 1S LiPo with a protection circuit. Q3 protects against a reversed battery connector.',
    'Firmware is not part of this design yet (plan: port of pyxel-tab5).',
]
for i, t in enumerate(notes): text(t, 40, 225 + i * 5.5, 1.6)
root = [S('kicad_sch'), [S('version'), S('20230121')], [S('generator'), S('eeschema')], [S('uuid'), root_uuid], [S('paper'), 'A3'],
        [S('title_block'), [S('title'), 'haruka_apps RETRO GAME POCKET (unofficial Pyxel handheld)'], [S('date'), '2026-12-20'], [S('rev'), '0.3'],
         [S('company'), 'haruka_apps'], [S('comment'), 1, 'Retro Board Jam 2026 entry - not tested'], [S('comment'), 2, 'License: MIT (c) 2026 haruka_apps']],
        [S('lib_symbols')]] + items + [[S('sheet_instances'), [S('path'), '/', [S('page'), '1']]]]
open(OUT + PROJ + '.kicad_sch', 'w').write(dump(root) + '\n')
json.dump(records, open(OUT + 'symbol_records.json', 'w'), indent=1)
json.dump({'root': root_uuid}, open(OUT + 'root_uuid.json', 'w'))
print('sheets', len(SHEETS), 'symbols', len(records))
