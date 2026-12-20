# 層ごとの SVG を重ねて、基板の見た目の絵を作る（緑のレジスト、金色のパッド、白いシルク）
import io, sys
import numpy as np
import cairosvg
from PIL import Image, ImageDraw, ImageFilter

WPX = 1400
def layer(name, mirror=False):
    png = cairosvg.svg2png(url=f'/tmp/rl/{name}.svg', output_width=WPX)
    im = Image.open(io.BytesIO(png)).convert('RGBA')
    a = np.asarray(im)[:, :, 3].astype(np.float32) / 255.0
    rgb = np.asarray(im)[:, :, :3].astype(np.float32).mean(axis=2) / 255.0
    m = a * (1 - rgb)   # 黒く描かれたところ = 1
    if mirror: m = m[:, ::-1]
    return m

def board_mask(shape, mirror=False):
    # 角の丸い長方形（基板の外形）。SVG の外枠は基板の外形にぴったり合う
    h, w = shape
    im = Image.new('L', (w, h), 0)
    r = int(round(5.0 / 92.0 * w))
    ImageDraw.Draw(im).rounded_rectangle([0, 0, w - 1, h - 1], radius=r, fill=255)
    return np.asarray(im).astype(np.float32) / 255.0

def compose(side):
    pre = 'F' if side == 'front' else 'B'
    mir = side == 'back'
    cu = layer(f'{pre}.Cu', mir); mask = layer(f'{pre}.Mask', mir); silk = layer(f'{pre}.SilkS', mir)
    bm = board_mask(cu.shape)
    h, w = cu.shape
    img = np.zeros((h, w, 3), np.float32)
    bg = np.array([10, 10, 12], np.float32)
    sm = np.array([24, 24, 28], np.float32)        # レジスト（マットブラック）
    sm_cu = np.array([44, 44, 52], np.float32)     # 銅の上のレジスト
    gold = np.array([212, 175, 90], np.float32)
    white = np.array([240, 240, 232], np.float32)
    img[:] = bg
    base = sm[None, None, :] * (1 - cu[:, :, None]) + sm_cu[None, None, :] * cu[:, :, None]
    img = img * (1 - bm[:, :, None]) + base * bm[:, :, None]
    exposed = np.clip(mask * cu, 0, 1)
    img = img * (1 - exposed[:, :, None]) + gold[None, None, :] * exposed[:, :, None]
    # 穴（マスクは開いているが銅がない = 穴の中）
    hole = np.clip(mask - cu, 0, 1) * bm
    img = img * (1 - hole[:, :, None]) + bg[None, None, :] * hole[:, :, None]
    s = np.clip(silk * (1 - mask), 0, 1) * bm
    img = img * (1 - s[:, :, None]) + white[None, None, :] * s[:, :, None]
    out = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    pad = 40
    canvas = Image.new('RGB', (w + 2 * pad, h + 2 * pad), (238, 236, 232))
    shadow = Image.new('L', (w + 2 * pad, h + 2 * pad), 0)
    ImageDraw.Draw(shadow).rounded_rectangle([pad + 8, pad + 10, pad + w + 8, pad + h + 10], radius=int(5 / 92 * w), fill=120)
    shadow = shadow.filter(ImageFilter.GaussianBlur(10))
    canvas.paste((180, 180, 175), (0, 0), shadow)
    m = Image.fromarray((bm * 255).astype(np.uint8))
    canvas.paste(out, (pad, pad), m)
    return canvas

if __name__ == '__main__':
    f = compose('front'); b = compose('back')
    f.save(sys.argv[1] + '/render_front.png'); b.save(sys.argv[1] + '/render_back.png')
    both = Image.new('RGB', (f.width + b.width, f.height), (245, 245, 242))
    both.paste(f, (0, 0)); both.paste(b, (f.width, 0))
    both.save(sys.argv[1] + '/render_both.png')
    print(f.size)
