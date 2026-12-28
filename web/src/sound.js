// Two square waves and a soft tick. Silent until the visitor asks for sound, and never loud
import { NOTE } from './core.js';
let ac = null, out = null; const hz = (m) => 440 * 2 ** ((m - 69) / 12);
export const sound = { on: false };
export function toggle() { sound.on = !sound.on; if (sound.on && !ac) { ac = new (window.AudioContext || window.webkitAudioContext)(); out = ac.createGain(); const soft = ac.createBiquadFilter(), hold = ac.createDynamicsCompressor(); soft.type = 'lowpass'; soft.frequency.value = 5200; out.connect(soft).connect(hold).connect(ac.destination); } if (ac) { ac.resume(); out.gain.setTargetAtTime(sound.on ? 0.22 : 0, ac.currentTime, 0.08); } return sound.on; }
function tone(type, f, d, v, f2) { const t = ac.currentTime + 0.005, o = ac.createOscillator(), g = ac.createGain(); o.type = type; o.frequency.setValueAtTime(f, t); if (f2) o.frequency.exponentialRampToValueAtTime(f2, t + d); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(v, t + 0.006); g.gain.setTargetAtTime(v * 0.45, t + 0.02, 0.07); g.gain.setTargetAtTime(0, t + d, 0.03); o.connect(g).connect(out); o.start(t); o.stop(t + d + 0.25); }
export function play(e) {
  if (!sound.on || !ac) return; if (e.t === 'note') { tone('square', hz(NOTE[e.n]), e.d, 0.34); tone('triangle', hz(NOTE[e.n] - 12), e.d, 0.4); }
  else if (e.t === 'tick') { if (e.s >= 0) tone('sine', e.s % 4 ? 1500 : 900, 0.012, e.s % 4 ? 0.035 : 0.07); } else if (e.t === 'hop') tone('triangle', 240, 0.07, 0.16, 420); else if (e.t === 'dot') tone('square', 500 + e.c * 40, 0.02, 0.09); else if (e.t === 'ok') tone('triangle', 520, 0.06, 0.2); else if (e.t === 'end') [60, 64, 67, 72].forEach((m, i) => setTimeout(() => sound.on && tone('square', hz(m), i === 3 ? 0.5 : 0.12, 0.24), i * 120));
}
