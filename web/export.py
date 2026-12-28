"""Pictures of both sides of the board and the list of its parts, out of the finished KiCad board.    python3 export.py   ->  src/data.json   (KiCad 7 or later with its Python, rsvg-convert, numpy, opencv)"""
import base64, json, os, re, subprocess, tempfile
import cv2, numpy as np, pcbnew
H = os.path.dirname(os.path.abspath(__file__)); PCB = H + '/../retro-game-pocket.kicad_pcb'; Z = 22; T = tempfile.mkdtemp(); BW, BH = 92, 140
def layer(name):
    f = f'{T}/{name}.svg'; subprocess.run(['kicad-cli', 'pcb', 'export', 'svg', '--layers', name + ',Edge.Cuts', '--black-and-white', '--exclude-drawing-sheet', '--page-size-mode', '2', '-o', f, PCB], check=True, stdout=subprocess.DEVNULL)
    s = open(f).read(); w = float(re.search(r'width="([\d.]+)mm"', s)[1]); xs = [float(a) for a in re.findall(r'[ML]([\d.]+) [\d.]+', s.split('stroke-width:0.1000')[-1])] if name == 'x' else None
    subprocess.run(['rsvg-convert', '-w', str(round(w * Z)), '-b', 'white', '-o', f + '.png', f], check=True); return 255 - cv2.imread(f + '.png', 0)
e = subprocess.run(['kicad-cli', 'pcb', 'export', 'svg', '--layers', 'Edge.Cuts', '--black-and-white', '--exclude-drawing-sheet', '--page-size-mode', '2', '-o', T + '/e.svg', PCB], check=True, stdout=subprocess.DEVNULL); P = [(float(a), float(b)) for a, b in re.findall(r'[ML]([\d.]+) ([\d.]+)', open(T + '/e.svg').read())]; X0, Y0 = min(a for a, _ in P), min(b for _, b in P)
def side(s):
    L = {n: layer(f'{s}.{n}')[round(Y0 * Z):round((Y0 + BH) * Z), round(X0 * Z):round((X0 + BW) * Z), None].astype(float) / 255 for n in ('Cu', 'Mask', 'Silkscreen')}; c = lambda *v: np.array(v[::-1], float)
    im = c(21, 22, 25) * (1 - L['Cu']) + c(31, 33, 37) * L['Cu']; opened = c(58, 54, 44) * (1 - L['Cu']) + c(212, 172, 84) * L['Cu']; im = im * (1 - L['Mask']) + opened * L['Mask']; k = L['Silkscreen'] * (1 - L['Mask']); im = im * (1 - k) + c(236, 236, 230) * k
    im = im[:, ::-1] if s == 'B' else im; return 'data:image/webp;base64,' + base64.b64encode(cv2.imencode('.webp', im.round().astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 84])[1].tobytes()).decode(), im
b = pcbnew.LoadBoard(PCB); o = b.GetBoardEdgesBoundingBox(); mm = lambda v: round(v / 1e6, 3); parts = []
for f in b.GetFootprints():
    p = f.GetPosition(); n = f.GetFPIDAsString().split(':')[-1]; parts.append([f.GetReference(), f.GetValue(), n, round(mm(p.x - o.GetX()) - .05, 3), round(mm(p.y - o.GetY()) - .05, 3), f.GetOrientationDegrees()])
F, fi = side('F'); B, bi = side('B'); json.dump(dict(front=F, back=B, parts=sorted(parts)), open(H + '/src/data.json', 'w'))
cv2.imwrite('/tmp/pf.png', np.hstack([fi, bi]).astype(np.uint8)); print(len(parts), 'parts;', round(os.path.getsize(H + '/src/data.json') / 1e6, 2), 'MB')
