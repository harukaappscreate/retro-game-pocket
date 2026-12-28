#!/usr/bin/env python3
"""Makes images/play.gif and docs/card.png from the page (needs Playwright with Chromium, NumPy, Pillow and gifsicle)."""
import io, pathlib, subprocess, tempfile
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
ROOT = pathlib.Path(__file__).resolve().parent.parent
ARGS = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']
frames = []


def colours(sheet, n=160):
    """A palette in which rare colours (the gold, the blocks of the tune) are not swallowed by the big dark areas."""
    q = np.asarray(sheet).reshape(-1, 3) >> 2; u, c = np.unique(q, axis=0, return_counts=True); u = u.astype(float) * 4 + 2; w = c ** 0.4
    m = u[np.random.default_rng(1).choice(len(u), n, replace=False, p=w / w.sum())]
    for _ in range(14):
        k = np.concatenate([((u[i:i + 4000, None] - m[None]) ** 2).sum(2).argmin(1) for i in range(0, len(u), 4000)])
        for j in range(n):
            s = k == j
            if s.any(): m[j] = (u[s] * w[s, None]).sum(0) / w[s].sum()
    p = Image.new('P', (1, 1)); p.putpalette(np.clip(m.round(), 0, 255).astype(np.uint8).tobytes() + bytes(3 * (256 - n))); return p


with sync_playwright() as p:
    b = p.chromium.launch(args=ARGS); c = b.new_page(viewport=dict(width=1200, height=630)); c.goto((ROOT / 'docs/index.html').as_uri()); c.wait_for_timeout(1000)
    c.add_style_tag(content='#lang,#keys,footer{visibility:hidden!important}#v,#sky{transform:translateX(190px)}#say{display:none}.words{font-size:24px;line-height:1.45;margin-top:22px;text-wrap:pretty}header{width:420px!important;padding:60px 0 0 44px!important}h1 svg{height:26px!important}')
    c.evaluate('__hold=1;__t.g.go("play");__t.g.auto=true;for(let i=0;i<420;i++)__t.step();for(let i=0;i<30;i++)__t.frame(.1);__t.paint();__t.frame(.02);const w=document.createElement("p");w.className="words";document.getElementById("say").after(w);w.textContent="A handheld game made of one circuit board. Draw a hero, make a tune, and the tune becomes the path. Design only, not built yet."')
    c.screenshot(path=str(ROOT / 'docs/card.png')); c.close(); g = b.new_page(viewport=dict(width=480, height=700)); g.goto((ROOT / 'docs/index.html').as_uri()); g.wait_for_timeout(1000); ev = g.evaluate
    g.add_style_tag(content='header,footer{height:0!important;padding:0!important;overflow:hidden!important}footer{background:none!important}'); ev('__hold=1;dispatchEvent(new Event("resize"));for(let i=0;i<40;i++)__t.frame(.1)')
    def shot(steps, n=1, before=''):
        for _ in range(n):
            ev(before + f';for(let i=0;i<{steps};i++)__t.step();__t.paint();__t.frame({steps}/60)'); frames.append(Image.open(io.BytesIO(g.screenshot())).convert('RGB'))
    def tap(k, n=2): ev(f"__t.fingers.set(9,'{k}')"); shot(3, 1); ev('__t.fingers.delete(9)'); shot(3, n)
    ev("__t.g.go('draw')"); shot(3, 4)
    # a small scarf for the hero, dot by dot
    ev("__t.g.cx=5;__t.g.cy=9") if ev("'cx' in __t.g") else None
    for i in range(6): tap('a', 0); tap('right', 0)
    shot(3, 5); tap('select', 3)
    for k in ('right', 'up', 'up', 'a'): tap(k, 0)
    shot(3, 5); ev("__t.g.auto=true;__t.g.go('play')"); shot(5, 66)
    ev('__t.set({view:"back"})'); shot(5, 22); ev('__t.set({view:"front",open:true})'); shot(5, 26); ev('__t.set({open:false})'); shot(5, 12); b.close()
with tempfile.TemporaryDirectory() as d:
    size = (384, 560); small = [f.resize(size, Image.LANCZOS) for f in frames]
    sheet = Image.new('RGB', (size[0] * 6, size[1])); [sheet.paste(small[i * (len(small) - 1) // 5], (i * size[0], 0)) for i in range(6)]; pal = colours(sheet)
    out = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in small]; raw = pathlib.Path(d) / 'a.gif'
    out[0].save(raw, save_all=True, append_images=out[1:], duration=80, loop=0, disposal=1, optimize=False)
    subprocess.run(['gifsicle', '-O3', '--lossy=30', str(raw), '-o', str(ROOT / 'images/play.gif')], check=True)
print(len(frames), 'frames', round((ROOT / 'images/play.gif').stat().st_size / 1e6, 2), 'MB')
