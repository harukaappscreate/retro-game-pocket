# 基板（KiCad 7 形式の .kicad_pcb）に部品を置き、ネットをつける。配線は route.py
import sys, json, pcbnew
sys.path.insert(0, '/home/claude/rbj/gen')
import design, place
from pcbnew import FromMM as MM, VECTOR2I

OUT = '/home/claude/rbj/proj/'
FPLIB = '/usr/share/kicad/footprints/'
records = json.load(open(OUT + 'symbol_records.json'))

def V(x, y): return VECTOR2I(MM(place.OX + x), MM(place.OY + y))

def build():
    b = pcbnew.BOARD()
    b.SetCopperLayerCount(2)
    ds = b.GetDesignSettings()
    ds.SetBoardThickness(MM(1.6))
    ds.m_TrackMinWidth = MM(0.15); ds.m_ViasMinSize = MM(0.6); ds.m_MinThroughDrill = MM(0.3)
    ds.m_MinClearance = MM(0.15); ds.m_CopperEdgeClearance = MM(0.3); ds.m_HoleClearance = MM(0.25)
    ds.m_HoleToHoleMin = MM(0.25); ds.m_SilkClearance = MM(0.0)
    # ネット
    nets = {}
    for Pt in design.PARTS:
        for k, n in Pt['pins'].items():
            if n and n not in nets:
                ni = pcbnew.NETINFO_ITEM(b, n); b.Add(ni); nets[n] = ni
    # 部品
    for Pt in design.PARTS:
        lib, name = Pt['fp'].split(':')
        path = '/home/claude/rbj/proj/lib/HandheldParts.pretty' if lib == 'HandheldParts' else FPLIB + lib + '.pretty'
        ALIAS = {'SW_SPST_PTS645Sx43SMTR92': 'SW_SPST_PTS645'}  # KiCad 7 の名前で読む
        fp = pcbnew.FootprintLoad(path, ALIAS.get(name, name))
        fp.SetFPID(pcbnew.LIB_ID(lib, name))
        fp.SetReference(Pt['ref']); fp.SetValue(Pt['value'])
        x, y, rot = place.P[Pt['ref']]
        fp.SetPosition(V(x, y)); fp.SetOrientationDegrees(rot)
        rec = records[Pt['ref']]
        fp.SetPath(pcbnew.KIID_PATH('/' + rec['sheet'] + '/' + rec['sym']))
        fp.SetProperty('Sheetname', rec['sheetname']); fp.SetProperty('Sheetfile', rec['sheetfile'])
        if Pt.get('mpn'): fp.SetProperty('MPN', Pt['mpn'])
        if Pt.get('nobom'): fp.SetAttributes(fp.GetAttributes() | pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES)
        for pad in fp.Pads():
            n = Pt['pins'].get(pad.GetNumber())
            if n: pad.SetNet(nets[n])
        fp.Reference().SetTextSize(VECTOR2I(MM(0.8), MM(0.8))); fp.Reference().SetTextThickness(MM(0.12))
        b.Add(fp)
    # 外形（角を丸めた長方形）
    r = 5.0; W, H = place.BW, place.BH
    def seg(x1, y1, x2, y2):
        s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetLayer(pcbnew.Edge_Cuts)
        s.SetStart(V(x1, y1)); s.SetEnd(V(x2, y2)); s.SetWidth(MM(0.1)); b.Add(s)
    def arc(cx, cy, sx, sy, ang):
        s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_ARC); s.SetLayer(pcbnew.Edge_Cuts)
        s.SetCenter(V(cx, cy)); s.SetStart(V(sx, sy)); s.SetArcAngleAndEnd(pcbnew.EDA_ANGLE(ang, pcbnew.DEGREES_T)); s.SetWidth(MM(0.1)); b.Add(s)
    seg(r, 0, W - r, 0); seg(W, r, W, H - r); seg(W - r, H, r, H); seg(0, H - r, 0, r)
    arc(r, r, 0, r, 90); arc(W - r, r, W - r, 0, 90); arc(W - r, H - r, W, H - r, 90); arc(r, H - r, r, H, 90)
    return b, nets

if __name__ == '__main__':
    b, nets = build()
    b.Save(OUT + 'retro-game-pocket_placed.kicad_pcb')
    # 重なりの確認（courtyard の箱どうし）
    fps = list(b.GetFootprints())
    boxes = []
    for f in fps:
        bb = f.GetBoundingBox(False, False)
        boxes.append((f.GetReference(), pcbnew.ToMM(bb.GetLeft()) - place.OX, pcbnew.ToMM(bb.GetTop()) - place.OY,
                      pcbnew.ToMM(bb.GetRight()) - place.OX, pcbnew.ToMM(bb.GetBottom()) - place.OY))
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            a, c = boxes[i], boxes[j]
            if a[1] < c[3] and c[1] < a[3] and a[2] < c[4] and c[2] < a[4]:
                print('overlap', a[0], c[0])
    for bx in boxes:
        if bx[1] < 0 or bx[2] < 0 or bx[3] > place.BW or bx[4] > place.BH: print('outside', bx)
    print('footprints', len(fps), 'nets', len(nets))
