# Stamp-P4 のどのピンをどの信号に使うかを、部品の場所から決める（線が短くなるように）
import sys, json, math
import numpy as np
from scipy.optimize import linear_sum_assignment
import pcbnew
sys.path.insert(0, '/home/claude/rbj/gen')
import design, place

FIXED = {13: 'GND', 38: 'GND', 42: 'GND', 14: 'VBOOST', 15: 'VBUS_5V', 39: 'SYS_5V', 34: 'CHIP_EN', 36: 'BOOT',
         30: 'U0_TX', 32: 'U0_RX'}
ADC_PINS = {10, 12, 20, 21, 22, 23, 24, 25, 26, 27}   # G50, G49, G23..G16
USABLE = [p for p, (name, t) in design.STAMP_PINS.items()
          if p not in FIXED and t == 'bidirectional'
          and not any(name.startswith(s) for s in ('G34', 'G35', 'G36', 'G24', 'G25', 'USB2', 'DSI', 'G37', 'G38'))]
SIGNALS = ['LCD_SCK', 'LCD_MOSI', 'LCD_CS', 'LCD_DC', 'LCD_RST', 'LCD_BL_N',
           'I2S_BCLK', 'I2S_LRCK', 'I2S_DOUT', 'AMP_SD', 'BAT_ADC',
           'SD_CLK', 'SD_CMD', 'SD_D0', 'SD_D1', 'SD_D2', 'SD_D3', 'SD_DET',
           'BTN_UP', 'BTN_DOWN', 'BTN_LEFT', 'BTN_RIGHT', 'BTN_A', 'BTN_B', 'BTN_X', 'BTN_Y', 'BTN_START', 'BTN_SELECT',
           'EXT_SCL', 'EXT_SDA']

def abs_pads():
    F = '/usr/share/kicad/footprints/'
    out = {}
    for Pt in design.PARTS:
        lib, name = Pt['fp'].split(':')
        path = '/home/claude/rbj/proj/lib/HandheldParts.pretty' if lib == 'HandheldParts' else F + lib + '.pretty'
        ALIAS = {'SW_SPST_PTS645Sx43SMTR92': 'SW_SPST_PTS645'}
        fp = pcbnew.FootprintLoad(path, ALIAS.get(name, name))
        x, y, r = place.P[Pt['ref']]
        fp.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y))); fp.SetOrientationDegrees(r)
        for pad in fp.Pads():
            out.setdefault((Pt['ref'], pad.GetNumber()), []).append((pcbnew.ToMM(pad.GetPosition().x), pcbnew.ToMM(pad.GetPosition().y)))
    return out

pads = abs_pads()
# 各信号の行き先（Stamp 以外のパッド）の中心
dest = {}
for Pt in design.PARTS:
    if Pt['ref'] == 'U1': continue
    for k, n in Pt['pins'].items():
        if n in SIGNALS:
            for p in pads[(Pt['ref'], k)]: dest.setdefault(n, []).append(p)
cost = np.zeros((len(SIGNALS), len(USABLE)))
for i, s in enumerate(SIGNALS):
    cx = np.mean([p[0] for p in dest[s]]); cy = np.mean([p[1] for p in dest[s]])
    for j, pin in enumerate(USABLE):
        px, py = pads[('U1', str(pin))][0]
        c = math.hypot(px - cx, py - cy)
        if s == 'BAT_ADC' and pin not in ADC_PINS: c += 1000
        cost[i, j] = c
r, c = linear_sum_assignment(cost)
amap = {USABLE[j]: SIGNALS[i] for i, j in zip(r, c)}
for pin in sorted(amap): print(pin, design.STAMP_PINS[pin][0], '->', amap[pin])
nets = dict(FIXED); nets.update(amap)
json.dump({str(k): v for k, v in nets.items()}, open('/home/claude/rbj/gen/stamp_assign.json', 'w'), indent=1)
print('total length %.0f mm' % cost[r, c].sum())
