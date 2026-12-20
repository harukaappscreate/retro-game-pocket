# 配線図（layout_*.png）：kicad-cli の色つき SVG（lay_f.svg / lay_b.svg）を暗い背景に重ねる
# 使い方：python3 layout.py <svg のフォルダ> <出力フォルダ>
import io, sys
import numpy as np
import cairosvg
from PIL import Image

BG = np.array([16, 16, 20], np.float32)

def one(svg):
    png = cairosvg.svg2png(url=svg, output_width=1400)
    a = np.asarray(Image.open(io.BytesIO(png)).convert('RGBA')).astype(np.float32)
    al = a[:, :, 3:4] / 255.0
    c = BG * (1 - al) + a[:, :, :3] * al
    out = np.dstack([np.clip(c, 0, 255).astype(np.uint8), np.full(c.shape[:2], 255, np.uint8)])
    return Image.fromarray(out, 'RGBA')

if __name__ == '__main__':
    src, dst = sys.argv[1], sys.argv[2]
    f = one(src + '/lay_f.svg'); b = one(src + '/lay_b.svg')
    f.save(dst + '/layout_front.png'); b.save(dst + '/layout_back.png')
    both = Image.new('RGB', (f.width + 20 + b.width, f.height), tuple(int(v) for v in BG))
    both.paste(f.convert('RGB'), (0, 0)); both.paste(b.convert('RGB'), (f.width + 20, 0))
    both.save(dst + '/layout_both.png')
