// The scrolling opening. One bottle, then the dropper lifts, then the four steps line up.
import { T, make, studio, slice, dew } from './pack.js';
import { PRODUCTS } from './products.js';
const $ = (s) => document.querySelector(s), get = (id) => PRODUCTS.find((p) => p.id === id);
const story = $('#story'), canvas = $('#c'), panels = [...document.querySelectorAll('.panel')], calm = matchMedia('(prefers-reduced-motion: reduce)');
const FIELD = ['#D6EE3A', '#FFC93F', '#8FE0CB'].map((c) => new T.Color(c));
const ease = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); }, mix = (a, b, t) => a + (b - a) * t;
const progress = () => { const r = story.getBoundingClientRect(); return Math.min(1, Math.max(0, -r.top / (r.height - innerHeight))); };
// Words and background work even when 3D cannot start.
const paint = (p) => { const k = p < .33 ? 0 : p < .68 ? 1 : 2; panels.forEach((n, i) => { n.classList.toggle('on', i === k); n.inert = i !== k; }); const c = FIELD[0].clone().lerp(FIELD[1], ease(.24, .38, p)).lerp(FIELD[2], ease(.6, .74, p)); story.style.setProperty('--field', '#' + c.getHexString()); };
paint(progress());
async function start() {
  await Promise.all([500, 700, 800].map((w) => document.fonts.load(w + ' 80px Gabarito')));
  const R = new T.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: 'high-performance' }); R.toneMapping = T.NeutralToneMapping; R.toneMappingExposure = 1.05;
  const S = new T.Scene(); S.environment = studio(R); const sun = new T.DirectionalLight('#fff', 2.1); sun.position.set(-3, 5, 5); S.add(sun, new T.HemisphereLight('#fff', '#cfd8c8', .9)); const C = new T.PerspectiveCamera(24, 1, .1, 60);
  const star = make(get('malta-serum')), others = ['kheera-gel', 'tarbooz-cream', 'aam-sun'].map((id) => make(get(id))); S.add(star, ...others);
  const bits = [[-1.5, 1.95, -.7, .5, 0], [1.35, .5, .35, .36, 1], [-1.15, .3, .5, .28, 2], [1.5, 2.15, -1.1, .42, 3]].map(([x, y, z, r, k]) => { const s = slice('#FF7A14', '#FF9C2E', r); s.userData = { x, y, z, k }; S.add(s); return s; });
  const beads = Array.from({ length: 6 }, (_, i) => { const m = dewBead(.03 + (i % 4) * .022); m.userData = { a: i * 1.9 + .6, r: 1 + (i % 5) * .22, y: .1 + (i * .37 % 1) * 2.3 }; S.add(m); return m; });
  function dewBead(r) { const m = new T.Mesh(new T.SphereGeometry(r, 24, 18), new T.MeshPhysicalMaterial({ color: '#FF8A1E', roughness: .06, clearcoat: 1, envMapIntensity: .7, emissive: '#FF7A14', emissiveIntensity: .35 })); return m; }
  const shade = (() => { const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d'), d = g.createRadialGradient(128, 128, 8, 128, 128, 126); d.addColorStop(0, 'rgba(30,60,20,.42)'); d.addColorStop(.5, 'rgba(30,60,20,.14)'); d.addColorStop(1, 'rgba(30,60,20,0)'); g.fillStyle = d; g.fillRect(0, 0, 256, 256); return new T.CanvasTexture(c); })();
  const shadow = (w) => { const m = new T.Mesh(new T.PlaneGeometry(w, w * .62), new T.MeshBasicMaterial({ map: shade, transparent: true, depthWrite: false })); m.rotation.x = -Math.PI / 2; m.position.y = -.01; m.renderOrder = -1; return m; }; star.add(shadow(2.4)); others.forEach((o) => o.add(shadow(2.3)));
  let W = 0, H = 0, wide = true, shown = progress(), seen = true, raf = 0, drag = 0, spin = 0;
  const size = () => { W = canvas.clientWidth; H = canvas.clientHeight; wide = W / H > 1; R.setPixelRatio(Math.min(devicePixelRatio, W < 800 ? 1.75 : 2)); R.setSize(W, H, false); C.aspect = W / H; C.updateProjectionMatrix(); };
  const frame = (t) => {
    raf = 0; const target = progress(); shown = calm.matches ? target : mix(shown, target, .14); if (Math.abs(shown - target) < .0004) shown = target; const p = shown, time = calm.matches ? 0 : t / 1000; paint(target);
    const lift = ease(.3, .46, p) * (1 - ease(.62, .72, p)), row = ease(.64, .82, p);
    // Where the group sits: right of the words on wide screens, above them on phones.
    const half = Math.tan(12 * Math.PI / 180), one = wide ? 3.15 : 4.7, all = wide ? Math.max(6.4, 10.6 / C.aspect) : 6.5, need = mix(mix(one, one + 1.25, lift), all, row), dist = wide ? Math.max(need / 2 / half, 0) : Math.max(need / 2 / half, mix(mix(2.75, 3.2, lift), 4.75, row) / 2 / half / C.aspect);
    const vw = 2 * half * dist * C.aspect, vh = 2 * half * dist, cx = wide ? -vw * mix(.22, .235, row) : 0, cy = wide ? 1.08 + lift * .52 : 1.1 - vh * mix(mix(.215, .2, lift), .2, row) + lift * .45;
    C.position.set(cx, cy + .42, dist); C.lookAt(cx, cy, 0);
    const spread = wide ? Math.min(1.36, vw * .128) : 1.05;
    star.position.set(row * -spread * (wide ? .5 : .5), Math.sin(time * 1.1) * .035 * (1 - row), row * .3); spin = mix(spin, drag, .1); star.rotation.set(0, -.16 + Math.sin(time * .5) * .1 + ease(.02, .3, p) * Math.PI * 2 + spin, mix(.07, 0, row) * (1 - lift));
    const { top, drop } = star.userData; top.position.y = lift * 1.02; const f = lift > .95 ? (time * .55) % 1 : 0; drop.scale.setScalar(lift > .6 ? (f < .55 ? .25 + f * 1.5 : 1.05) : .001); drop.position.y = .22 - (f > .55 ? Math.pow((f - .55) / .45, 2) * .8 : 0); drop.visible = lift > .6;
    others.forEach((o, i) => { const e = ease(.66 + i * .03, .82 + i * .04, p); o.visible = e > .001; const x = wide ? [-1.5, .5, 1.5][i] * spread : [-1.5, .5, 1.5][i] * spread; o.position.set(x, (1 - e) * -3.6, i === 1 ? .5 : 0); o.rotation.y = mix(2.2, -.12 + i * .06, e) + spin * .4; const k = wide ? 1 : .86; o.scale.setScalar(k * (i === 1 ? .84 : 1)); }); star.scale.setScalar(mix(1, wide ? .95 : .82, row));
    bits.forEach((b) => { const u = b.userData, away = row * 5 + lift * .25; b.scale.setScalar(Math.max(.001, 1 - row * 1.9)); b.visible = row < .55; b.position.set(u.x * (wide ? (u.x < 0 ? .72 : .95) : .8) * (1 + away * (wide && u.x < 0 ? .12 : .7)), u.y + Math.sin(time * .8 + u.k * 2) * .06 + p * (u.k % 2 ? 1.1 : -.5), u.z); b.rotation.set(.3 + Math.sin(time * .4 + u.k) * .16, u.k * .9 + p * 5, time * .1 + u.k); });
    beads.forEach((b) => { const u = b.userData, a = u.a + time * .12 + p * 3, r = (u.r + lift * .1) * (wide ? .92 : 1) + row * .4; b.scale.setScalar(Math.max(.001, 1 - row * 1.6)); b.visible = row < .6; b.position.set(Math.sin(a) * r, u.y + Math.sin(time + u.a) * .05 + lift * .2, Math.cos(a) * r * .4 - .95); });
    R.render(S, C); if (seen && !document.hidden && !calm.matches) raf = requestAnimationFrame(frame);
  };
  const wake = () => { if (!raf && seen && !document.hidden) raf = requestAnimationFrame(frame); };
  size(); frame(0); story.classList.add('ready'); addEventListener('resize', () => { size(); wake(); }); addEventListener('scroll', wake, { passive: true }); document.addEventListener('visibilitychange', wake); calm.addEventListener('change', wake); new IntersectionObserver(([e]) => { seen = e.isIntersecting; wake(); }).observe(story);
  let from = null; story.addEventListener('pointerdown', (e) => { if (!e.target.closest('a,button')) from = [e.clientX, drag]; }); addEventListener('pointermove', (e) => { if (from) { drag = from[1] + (e.clientX - from[0]) * .008; wake(); } }); for (const n of ['pointerup', 'pointercancel']) addEventListener(n, () => { from = null; });
}
addEventListener('scroll', () => paint(progress()), { passive: true });
start().catch(() => story.classList.add('flat'));
