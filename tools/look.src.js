/* Light or dark. Starts with the system's setting; a click is kept in this browser only and sent nowhere. The button: the sun, an eclipse, the moon. */
(() => {
const D = document, R = D.documentElement, S = D.currentScript, KEY = 'nizho-theme', A = Math, dark = matchMedia('(prefers-color-scheme: dark)'), calm = matchMedia('(prefers-reduced-motion: reduce)');
const metas = [...D.querySelectorAll('meta[name=theme-color]')], tint = metas.map(m => m.content), fade = (S.dataset.fade || '').split(' ').filter(Boolean);
let kept = null, btn, x, v = 0, goal, mid, id = 0, last;
try { kept = localStorage.getItem(KEY); } catch (e) {}
if (kept !== 'dark' && kept !== 'light') kept = null;
const look = d => { R.dataset.theme = d ? 'dark' : 'light'; metas.forEach(m => { m.media = ''; m.content = tint[+d]; }); dispatchEvent(new Event('look')); };
const name = () => { btn.title = goal ? 'Switch to light' : 'Switch to dark'; btn.setAttribute('aria-label', btn.title); };
goal = x = +(kept ? kept === 'dark' : dark.matches); look(goal);
/* p = 0 the sun with its rays, .5 the thin ring, 1 the crescent (the system's Eclipse.js draws the same) */
const n = q => +q.toFixed(3), mix = (a, b, f) => a + (b - a) * f, arc = (r, big, way, X, Y) => `A${n(r)} ${n(r)} 0 ${big} ${way} ${n(X)} ${n(Y)}`, disc = (X, Y, r) => `M${n(X - r)} ${n(Y)}${arc(r, 1, 1, X + r, Y)}${arc(r, 1, 1, X - r, Y)}Z`;
function shape(p) {
  const a = A.min(1, p * 2), b = A.max(0, p * 2 - 1), c = 12, q = A.SQRT1_2, r = mix(mix(4.6, 8, a), 8.6, b), m = mix(mix(4.6, 6.5, a), 7.4, b), s = p < .5 ? mix(-9.2, 0, a) : mix(0, 4.6, b), d = A.abs(s), g = A.min(1, p / .32), f = mix(7.4, 7.9, g), t = mix(10.1, 7.9, g), w = A.max(0, A.min(1, (.24 - A.abs(p - .5)) / .16));
  let body = disc(c, c, r), rays = '';
  if (d <= r - m) body += disc(c + s * q, c - s * q, m);
  else if (d < r + m) { const k = (d * d + r * r - m * m) / (2 * d), u = s < 0 ? -q : q, h = A.sqrt(A.max(0, r * r - k * k)) * u, X = c + k * u, Y = c - k * u; body = `M${n(X - h)} ${n(Y - h)}${arc(r, +(k > 0), 0, X + h, Y + h)}${arc(m, +(k > d), 1, X - h, Y - h)}Z`; }
  if (g < 1) for (let i = 0; i < 8; i++) { const C = A.cos(i * A.PI / 4), s = A.sin(i * A.PI / 4); rays += `M${n(c + C * f)} ${n(c + s * f)}L${n(c + C * t)} ${n(c + s * t)}`; }
  return { body, rays, ray: g < 1 ? n(1.6 * (1 - g * g)) : 0, warm: n(w * w * (3 - 2 * w)) };
}
function draw() { const s = shape(A.max(0, A.min(1, x))), [b, r] = btn.firstChild.children; b.setAttribute('d', s.body); r.setAttribute('d', s.rays); r.setAttribute('stroke-width', s.ray); btn.firstChild.style.color = s.warm ? `color-mix(in srgb, var(--warn) ${s.warm * 100}%, var(--ink))` : ''; }
/* words change colour late and quickly, so that they are never as grey as the ground */
/* one spring, as on the desktop: to the ring, then on. Turned round on the way it keeps its place and its speed. */
function step(now) {
  const dt = last ? A.min((now - last) / 1000, .1) : .016, w = 13, to = mid ? .5 : goal, d = x - to, b = v + w * d, e = A.exp(-w * dt); last = now;
  x = to + (d + b * dt) * e; v = (b - w * (d + b * dt)) * e;
  if (mid && A.abs(x - .5) < .015) mid = false;
  if ((goal ? x > .36 : x < .64) && (R.dataset.theme === 'dark') !== !!goal) look(goal);
  const rest = !mid && A.abs(x - goal) < .004 && A.abs(v) < .12; if (rest) { x = goal; v = 0; }
  draw(); id = rest ? 0 : requestAnimationFrame(step); if (rest) R.style.transition = '';
}
function go(to) {
  goal = to; name();
  if (calm.matches) { cancelAnimationFrame(id); id = 0; x = goal; v = 0; look(goal); return draw(); }
  mid = (x - .5) * (goal - .5) < 0; R.style.transition = fade.map(q => q + (/ink|accent|fg/.test(q) ? ' .08s linear .18s' : ' .45s linear')).join();
  if (!id) { last = 0; id = requestAnimationFrame(step); }
}
dark.addEventListener('change', () => { if (!kept && btn) go(+dark.matches); });
if (CSS.registerProperty) fade.forEach(q => { try { CSS.registerProperty({ name: q, syntax: '<color>', inherits: true, initialValue: '#000' }); } catch (e) {} });
addEventListener('DOMContentLoaded', () => {
  btn = D.createElement('button'); btn.type = 'button'; btn.className = 'look';
  btn.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" fill-rule="evenodd"/><path fill="none" stroke="currentColor" stroke-linecap="round"/></svg>';
  D.querySelector('header nav').after(btn); name(); draw();
  btn.onclick = () => { go(1 - goal); kept = goal ? 'dark' : 'light'; try { localStorage.setItem(KEY, kept); } catch (e) {} };
});
})();
