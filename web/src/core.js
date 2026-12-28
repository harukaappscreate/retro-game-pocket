// The three small programs on the screen: draw a hero, make a tune, play the tune with the hero's feet.
// No Pyxel in here. It only borrows the size of the screen (320 x 240) and the idea of 16 colours.
export const W = 320, H = 240;
export const PAL = [0x000000, 0x2b335f, 0x7e2072, 0x19959c, 0x8b4852, 0x395c98, 0xa9c1ff, 0xeeeeee, 0xd4186c, 0xd38441, 0xe9c35b, 0x70c6a9, 0x7696de, 0xa3a3a3, 0xff9798, 0xedc7b0];
export const KEY = { up: 1, down: 2, left: 4, right: 8, a: 16, b: 32, x: 64, y: 128, start: 256, select: 512 };
export const FONT = {}; // five columns for each letter, the lowest bit is on top
const RAW = " 0000000000!00005F0000'0005030000(001C224100)0041221C00*14083E0814+08083E0808,0050300000-0808080808.0060600000/201008040203E5149453E100427F40002426151494632141454B3141814127F105274545453963C4A49493070171090503836494949369064949291E:0036360000<0814224100=1414141414>0041221408?0201510906A7E1111117EB7F49494936C3E41414122D7F4141221CE7F49494941F7F09090901G3E4149497AH7F0808087FI00417F4100J2040413F01K7F08142241L7F40404040M7F020C027FN7F0408107FO3E4141413EP7F09090906Q3E4151215ER7F09192946S4649494931T01017F0101U3F4040403FV1F2040201FW3F4038403FX6314081463Y0708700807Z6151494543";
for (let i = 0; i < RAW.length; i += 11) FONT[RAW[i]] = [0, 1, 2, 3, 4].map((k) => parseInt(RAW.substr(i + 1 + k * 2, 2), 16));
const BAYER = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5];
export const NONE = 16; // see-through
const HERO = `................
.....111111.....
....11111111....
...1111111111...
...1117711771...
...1117011701...
...1117711771...
...1111a99a11...
..1111779977 1..
..1117777777 1..
.11117777777 11.
.1.117777777 1..
...117777777 1..
...1117777711...
....11111111....
....99a..99a....`.replace(/ /g, '1').split('\n').map((r) => (r + '................').slice(0, 16)).join('');
export const HERO0 = [...HERO].map((c) => (c === '.' ? NONE : parseInt(c, 16)));
export const NAMES = ['C', 'D', 'E', 'F', 'G', 'A', 'B', '>C'], R = -1;
export const TUNES = [[0, 2, 4, 2, 5, 4, 2, R, 1, 3, 5, 3, 4, 2, 0, R], [0, 1, 2, 3, 4, 5, 6, 7, 7, 6, 5, 4, 3, 2, 1, 0], [7, 4, 5, 2, 3, 0, 1, 2, 4, R, 4, 5, 4, 3, 1, R], [0, 4, 2, 4, 0, 4, 3, 4, 1, 5, 3, 5, 6, 4, 7, R], [4, R, 2, 4, 5, R, 7, 5, 4, R, 2, 1, 0, R, 0, 2]];
export const NOTE = [60, 62, 64, 65, 67, 69, 71, 72], COLOR = [8, 9, 10, 11, 3, 4, 2, 14];
export function mml(tune, tempo = 120) { let s = `T${tempo} L8 O4 `, up = false; for (const n of tune) { if (n < 0) s += 'R'; else if (n === 7) { if (!up) s += '>'; up = true; s += 'C'; } else { if (up) s += '<'; up = false; s += NAMES[n]; } } return s; }

const STEP = 40, FLOOR = 208, topOf = (n) => (n < 0 ? 999 : 188 - n * 18), LEAD = 6, LAPS = 8, HX = 88, HOP = 74, tempoOf = (lap) => 108 + lap * 6;
const column = (g, i) => (i < LEAD || i >= LEAD + 16 * LAPS ? R : g.tune[(i - LEAD) & 15]);

// One picture of the run: 1/60 second. Everything that moves the hero is in here, so the helper can think ahead with it
function move(p, g, jump, drop) {
  const lap = Math.max(0, Math.min(LAPS - 1, Math.floor((p.x / STEP - LEAD) / 16))), was = Math.floor(p.x / STEP); p.x += (STEP * tempoOf(lap) * 2) / 3600; const i = Math.floor(p.x / STEP); if (i !== was) p.got = false;
  const n = column(g, i), top = topOf(n), beat = 1800 / tempoOf(lap), up = 0.45 * beat, G = (2 * HOP) / (up * up); // a hop takes as long as a note, however fast the tune is
  if (jump && p.jumps < 2) { p.vy = -G * up; p.jumps++; p.on = false; p.hop = 1; }
  if (drop && !p.on) p.vy = Math.max(p.vy, G * up);
  if (p.on && i !== was) { if (n >= 0 && p.y - top <= 20 && p.y - top >= 0) p.y = top; else if (p.y < FLOOR) p.on = false; }
  if (!p.on) {
    const from = p.y; p.vy += G; p.y += p.vy; if (p.jumps === 0) p.jumps = 1;
    if (n >= 0 && ((from <= top + 1 && p.y >= top) || (p.y > top && p.y - top <= 18 && from > top))) land(p, top); else if (p.y >= FLOOR) land(p, FLOOR);
  }
  if (p.on && n >= 0 && Math.abs(p.y - top) < 1 && !p.got) { p.got = true; return n; }
  return R;
}
function land(p, y) { p.y = y; p.vy = 0; p.on = true; p.jumps = 0; p.hop = 0; }

// The helper: tries what would happen in the next notes, and takes what plays the most of them
const PLANS = [[99, 99, 99], [99, 99, 0]]; for (const j of [0, 1, 2, 4, 6, 8, 11, 14, 18]) { for (const k of [99, 2, 4, 6, 9, 13]) for (const d of [99, 2, 4, 7, 10, 14, 19]) if (k === 99 || d === 99 || d > k) PLANS.push([j, k === 99 ? 99 : j + k, d === 99 ? 99 : j + d]); if (j) PLANS.push([99, 99, j]); }
function think(p, g) {
  let best = -1e9, take = 0;
  for (const [j, k, d] of PLANS) { const q = { ...p }; let v = 0; for (let t = 0; t < 60; t++) if (move(q, g, t === j || t === k, t === d) >= 0) v += 100 - t * 0.2; v -= (j < 99) * 2 + (k < 99) + (d < 99) + (q.y >= FLOOR ? 5 : 0); if (v > best + 0.001) { best = v; take = j === 0 ? 1 : d === 0 ? 2 : 0; } }
  return take;
}

export function create(saved) {
  const g = { screen: 'title', hero: saved?.hero?.slice() || HERO0.slice(), tune: saved?.tune?.slice() || TUNES[0].slice(), example: 0, color: 8, cx: 7, cy: 7, tx: 0, ty: 7, frame: 0, held: 0, wait: {}, events: [], auto: false, run: null, sparks: [], best: 0 };
  const px = (g.pixels = new Uint8Array(W * H));
  const start = () => { g.run = { x: 0, y: FLOOR, vy: 0, on: true, jumps: 0, got: false, hop: 0, played: 0, total: g.tune.filter((n) => n >= 0).length * LAPS, row: 0, bestRow: 0, seen: -1, glow: {} }; g.sparks = []; };
  const go = (s) => { g.screen = s; g.beat = 0; g.last = -1; if (s === 'title' || s === 'play') start(); };
  go('title');

  // ---------- drawing
  const rect = (x, y, w, h, c) => { x |= 0; y |= 0; for (let j = Math.max(0, y); j < Math.min(H, y + h); j++) px.fill(c, j * W + Math.max(0, x), j * W + Math.max(0, Math.min(W, x + w))); };
  const dither = (x, y, w, h, c, f) => { x |= 0; for (let j = Math.max(0, y); j < Math.min(H, y + h); j++) { const v = f(j); for (let i = Math.max(0, x); i < Math.min(W, x + w); i++) if (BAYER[(j & 3) * 4 + (i & 3)] < v) px[j * W + i] = c; } };
  const print = (s, x, y, c, k = 1) => { for (const ch of String(s)) { const f = FONT[ch] || FONT['?']; for (let i = 0; i < 5; i++) for (let j = 0; j < 7; j++) if ((f[i] >> j) & 1) rect(x + i * k, y + j * k, k, k, c); x += 6 * k; } };
  const wide = (s, k = 1) => String(s).length * 6 * k - k, mid = (s, y, c, k = 1) => print(s, (W - wide(s, k)) / 2, y, c, k);
  const boxed = (s, y, c, k = 1) => { const w = wide(s, k); rect((W - w) / 2 - 6, y - 5, w + 12, 7 * k + 10, 1); mid(s, y, c, k); };
  const sprite = (x, y, k = 1, lean = 0) => { for (let j = 0; j < 16; j++) for (let i = 0; i < 16; i++) { const c = g.hero[j * 16 + i]; if (c !== NONE) rect(x + i * k + (lean ? Math.round(((7 - j) * lean) / 7) : 0), y + j * k, k, k, c); } };
  function world() {
    const p = g.run, left = p.x - HX; rect(0, 0, W, H, 6); dither(0, 0, W, 130, 12, (y) => 16 - y / 8.2);
    for (let i = 0; i < 5; i++) { const x = ((i * 97 - left * 0.22) % 400 + 460) % 400 - 60, y = 18 + ((i * 53) % 70); rect(x + 8, y, 26, 4, 7); rect(x, y + 4, 44, 6, 7); dither(x + 4, y + 10, 36, 3, 7, () => 8); }
    rect(0, FLOOR, W, H - FLOOR, 1); dither(0, FLOOR, W, 10, 5, (y) => 15 - (y - FLOOR) * 1.5);
    for (let i = Math.floor(left / STEP); i <= (left + W) / STEP; i++) { const n = column(g, i); if (n < 0) continue; const x = Math.round(i * STEP - left), t = topOf(n), c = COLOR[n], on = p.glow[i] || 0; dither(x + 1, t + 6, STEP - 2, FLOOR - t - 6, c, (y) => 15 - ((y - t) / (FLOOR - t)) * 11); rect(x + 1, t, STEP - 2, 6, c); rect(x + 1, t, STEP - 2, 2, on ? 7 : 1); if (on) dither(x + 1, t + 2, STEP - 2, FLOOR - t - 2, 7, () => on / 5); print(NAMES[n], x + STEP / 2 - (n === 7 ? 6 : 2), FLOOR + 14, on ? 10 : 13); }
    for (const s of g.sparks) rect(s.x - left, s.y, 2, 2, s.c);
    const bob = p.on && Math.floor(p.x / 14) & 1 ? 1 : 0; sprite(HX - 8, Math.round(p.y) - 16 - bob, 1, p.on ? 0 : p.vy < 0 ? 1 : -1);
  }

  // ---------- one step of 1/60 second. keys: the buttons that are down
  g.step = (keys) => {
    g.frame++; g.events.length = 0; const down = keys & ~g.held; g.held = keys; const hit = (k) => !!(down & k);
    const again = (k) => { if (!(keys & k)) { g.wait[k] = 0; return false; } g.wait[k]++; return g.wait[k] === 1 || (g.wait[k] > 15 && g.wait[k] % 4 === 0); };
    if (hit(KEY.start)) { go(g.screen === 'title' || g.screen === 'play' || g.screen === 'end' ? 'play' : 'play'); g.events.push({ t: 'ok' }); }
    if (hit(KEY.select)) { go({ title: 'draw', draw: 'tune', tune: 'draw', play: 'draw', end: 'draw' }[g.screen]); g.events.push({ t: 'ok' }); }
    if (g.screen === 'draw') {
      if (again(KEY.left)) g.cx = (g.cx + 15) & 15; if (again(KEY.right)) g.cx = (g.cx + 1) & 15; if (again(KEY.up)) g.cy = (g.cy + 15) & 15; if (again(KEY.down)) g.cy = (g.cy + 1) & 15;
      if (again(KEY.x)) g.color = (g.color + 1) & 15; if (again(KEY.y)) g.color = (g.color + 15) & 15; const at = g.cy * 16 + g.cx, c = keys & KEY.a ? g.color : keys & KEY.b ? NONE : -1; if (c >= 0 && g.hero[at] !== c) { g.hero[at] = c; g.changed = true; g.events.push({ t: 'dot', c }); }
    } else if (g.screen === 'tune') {
      if (again(KEY.left)) g.tx = (g.tx + 15) & 15; if (again(KEY.right)) g.tx = (g.tx + 1) & 15; if (again(KEY.up)) g.ty = Math.min(7, g.ty + 1); if (again(KEY.down)) g.ty = Math.max(0, g.ty - 1);
      if (hit(KEY.a)) { g.tune[g.tx] = g.tune[g.tx] === g.ty ? R : g.ty; g.changed = true; if (g.tune[g.tx] >= 0) g.events.push({ t: 'note', n: g.ty, d: 0.2 }); } if (hit(KEY.b)) { g.tune[g.tx] = R; g.changed = true; }
      if (hit(KEY.x) || hit(KEY.y)) { g.example = (g.example + (hit(KEY.x) ? 1 : TUNES.length - 1)) % TUNES.length; g.tune = TUNES[g.example].slice(); g.changed = true; g.beat = 0; g.last = -1; }
      const s = Math.floor(g.beat / 15) & 15; g.beat++; if (s !== g.last) { g.last = s; g.events.push({ t: 'tick', s }); if (g.tune[s] >= 0) g.events.push({ t: 'note', n: g.tune[s], d: 0.22 }); }
    } else if (g.screen === 'play' || g.screen === 'title') {
      const p = g.run, self = g.auto || g.screen === 'title'; let jump = hit(KEY.a) || hit(KEY.up) || hit(KEY.x), drop = hit(KEY.b) || hit(KEY.down) || hit(KEY.y); if (self) { const t = think(p, g); jump = t === 1; drop = t === 2; }
      const was = Math.floor(p.x / STEP), landed = p.on; const n = move(p, g, jump, drop), i = Math.floor(p.x / STEP), quiet = g.screen === 'title';
      if (jump && p.hop === 1 && !quiet) g.events.push({ t: 'hop' }); p.hop = p.hop === 1 ? 2 : p.hop;
      if (i !== was) { if (!quiet) g.events.push({ t: 'tick', s: (i - LEAD) & 15 }); if (was >= LEAD && column(g, was) >= 0 && p.seen !== was) p.row = 0; }
      if (n >= 0) { p.seen = i; p.played++; p.row++; p.bestRow = Math.max(p.bestRow, p.row); p.glow[i] = 40; if (!quiet) g.events.push({ t: 'note', n, d: 30 / tempoOf(0) }); for (let k = 0; k < 6; k++) g.sparks.push({ x: p.x + (k - 2.5) * 3, y: p.y - 2, vx: (k - 2.5) * 0.5, vy: -1.6 - (k % 3) * 0.5, c: k & 1 ? 7 : COLOR[n], life: 26 }); }
      for (const k in p.glow) if (--p.glow[k] <= 0) delete p.glow[k]; g.sparks = g.sparks.filter((s) => { s.x += s.vx; s.y += s.vy; s.vy += 0.12; return --s.life > 0; });
      if (p.x > STEP * (LEAD + 16 * LAPS + 4)) { if (quiet) start(); else { g.last_ = { played: p.played, total: p.total, row: p.bestRow, auto: g.auto }; if (!g.auto) g.best = Math.max(g.best, p.played); go('end'); g.events.push({ t: 'end', all: p.played === p.total }); } }
    }
  };
  g.draw = () => {
    if (g.screen === 'title') { world(); boxed('DRAW IT. TUNE IT. PLAY IT.', 22, 7, 2); boxed('START: PLAY   SELECT: DRAW, TUNE', 56, 10); }
    else if (g.screen === 'play') { world(); const p = g.run, lap = Math.max(0, Math.min(LAPS - 1, Math.floor((p.x / STEP - LEAD) / 16))); rect(0, 0, W, 17, 1); print(`${p.played} NOTES`, 8, 5, 7); mid(p.row > 7 ? `${p.row} IN A ROW` : g.auto ? 'IT PLAYS BY ITSELF' : 'A: JUMP, TWICE  B: DROP', 5, 10); const s = `ROUND ${lap + 1} OF ${LAPS}`; print(s, W - wide(s) - 8, 5, 7); if (p.x < STEP * LEAD) boxed('THE NOTES ARE THE PATH', 70, 7); }
    else if (g.screen === 'end') { rect(0, 0, W, H, 1); dither(0, 0, W, H, 5, (y) => (y - 60) / 11); const e = g.last_, k = e.total ? e.played / e.total : 0; mid('YOUR TUNE', 34, 6, 2); mid(`${e.played} OF ${e.total}`, 66, 7, 4); mid('NOTES PLAYED', 104, 6); mid(k === 1 ? 'EVERY SINGLE NOTE!' : `LONGEST ROW: ${e.row}`, 124, 10); sprite(136, 146, 3); mid('START: AGAIN   SELECT: DRAW, TUNE', 214, 7); }
    else if (g.screen === 'draw') {
      rect(0, 0, W, H, 1); print('DRAW YOUR HERO', 16, 10, 7, 1); const X = 16, Y = 28, S = 12; for (let j = 0; j < 16; j++) for (let i = 0; i < 16; i++) { const c = g.hero[j * 16 + i], x = X + i * S, y = Y + j * S; if (c === NONE) { rect(x, y, S, S, 6); dither(x, y, S, S, 12, () => ((i + j) & 1 ? 5 : 3)); } else rect(x, y, S, S, c); }
      const f = (x, y, s, c) => { rect(x, y, s, 2, c); rect(x, y + s - 2, s, 2, c); rect(x, y, 2, s, c); rect(x + s - 2, y, 2, s, c); }; f(X + g.cx * S - 2, Y + g.cy * S - 2, S + 4, 1); f(X + g.cx * S - 1, Y + g.cy * S - 1, S + 2, 7);
      for (let c = 0; c < 16; c++) { const x = 224 + (c & 3) * 20, y = 28 + (c >> 2) * 20; rect(x + 1, y + 1, 18, 18, c); if (c === 1 || !c) f(x + 1, y + 1, 18, 5); if (c === g.color) f(x - 1, y - 1, 22, 7); }
      rect(224, 118, 80, 38, 6); dither(224, 118, 80, 38, 12, (y) => 14 - (y - 118) / 3); rect(224, 150, 80, 6, 11); const t = g.frame % 160, x = 224 + (t / 160) * 64; sprite(x, 134 - (Math.floor(t / 8) & 1)); ['A  PAINT', 'B  RUB OUT', 'X Y  COLOUR', 'SELECT  TUNE', 'START  PLAY'].forEach((s, i) => print(s, 224, 166 + i * 11, i < 3 ? 6 : 10));
    } else {
      rect(0, 0, W, H, 1); print('MAKE YOUR TUNE', 26, 10, 7); print('IT IS ALSO THE PATH', 196, 10, 12); const X = 26, Y = 28, S = 18, now = Math.floor((g.beat - 1) / 15) & 15;
      for (let r = 0; r < 8; r++) { const n = 7 - r; print(NAMES[n], n === 7 ? 8 : 14, Y + r * S + 6, COLOR[n] === 4 || COLOR[n] === 2 ? 13 : COLOR[n]); for (let i = 0; i < 16; i++) { const x = X + i * S, y = Y + r * S; rect(x + 1, y + 1, S - 2, S - 2, 5); if (i === now) dither(x + 1, y + 1, S - 2, S - 2, 12, () => 9); if (g.tune[i] >= 0 && g.tune[i] > n) dither(x + 1, y + 1, S - 2, S - 2, COLOR[g.tune[i]], () => 4); if (g.tune[i] === n) { rect(x + 1, y + 1, S - 2, S - 2, COLOR[n]); rect(x + 1, y + 1, S - 2, 2, 7); } } }
      const x = X + g.tx * S, y = Y + (7 - g.ty) * S; for (const [d, c] of [[-1, 1], [0, 7]]) { const s = S - 2 * d; rect(x + d, y + d, s, 2, c); rect(x + d, y + d + s - 2, s, 2, c); rect(x + d, y + d, 2, s, c); rect(x + d + s - 2, y + d, 2, s, c); }
      print(mml(g.tune), 26, 182, 10); print('A NOTE   B REST   X Y EXAMPLES', 26, 202, 6); print('START  PLAY IT    SELECT  DRAW', 26, 216, 6);
    }
  };
  g.go = go; return g;
}
