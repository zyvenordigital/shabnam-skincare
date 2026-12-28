// The opening. A real photo stays still while the dropper frames play with the scroll, then it changes to the family photo.
const $ = (s) => document.querySelector(s), story = $('#story'), canvas = $('#c'), g = canvas.getContext('2d'), panels = [...document.querySelectorAll('.panel')];
const SHOTS = { L: { w: 1600, h: 900, box: [.6, 0, .32, .88] }, P: { w: 900, h: 1600, box: [.12, 0, .88, .58] } }, FRAMES = 16; // box: where the dropper frames sit in the photo
const ease = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const load = (src) => { const i = new Image(); i.src = src; return i; }, ok = (i) => i && i.complete && i.naturalWidth;
const sets = {}, set = (k) => (sets[k] ||= { base: load(`img/hero-${k}.webp`), family: load(`img/family-${k}.webp`), seq: Array.from({ length: FRAMES }, (_, i) => load(`img/lift/${k}${String(i + 1).padStart(2, '0')}.webp`)) });
let W = 0, H = 0, raf = 0;
const progress = () => { const r = story.getBoundingClientRect(); return Math.min(1, Math.max(0, -r.top / (r.height - innerHeight))); };
const wake = () => { raf ||= requestAnimationFrame(draw); };
function draw() {
  raf = 0; const p = progress(), k = p < .3 ? 0 : p < .68 ? 1 : 2; panels.forEach((n, i) => { n.classList.toggle('on', i === k); n.inert = i !== k; });
  const key = W / H > 1 ? 'L' : 'P', S = SHOTS[key], s = set(key); if (!ok(s.base)) { s.base.onload = wake; return; }
  const scale = Math.max(W / S.w, H / S.h), dw = S.w * scale, dh = S.h * scale, dx = key === 'L' ? (W - dw) * .72 : (W - dw) / 2, dy = key === 'L' ? H - dh : 0;
  const f = Math.round(ease(.1, .5, p) * FRAMES), fade = ease(.62, .76, p); g.globalAlpha = 1; g.drawImage(s.base, dx, dy, dw, dh);
  if (f) { let i = f - 1; while (i > 0 && !ok(s.seq[i])) i--; const im = s.seq[i]; if (ok(im)) { const [x, y, w, h] = S.box; g.drawImage(im, dx + x * dw, dy + y * dh, w * dw, h * dh); } if (!ok(s.seq[f - 1])) s.seq[f - 1].onload = wake; }
  if (fade && ok(s.family)) { g.globalAlpha = fade; g.drawImage(s.family, dx, dy, dw, dh); } else if (fade) s.family.onload = wake;
  story.classList.add('ready');
}
const size = () => { const d = Math.min(devicePixelRatio, 2); W = canvas.clientWidth; H = canvas.clientHeight; canvas.width = W * d; canvas.height = H * d; g.setTransform(d, 0, 0, d, 0, 0); g.imageSmoothingQuality = 'high'; draw(); };
addEventListener('resize', size); addEventListener('scroll', wake, { passive: true }); size();
