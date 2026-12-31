// Text, scroll position and buttons. Works with or without the 3D (world.js).
{
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)], root = document.documentElement; root.classList.remove('flat');
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), ss = (a, b, x) => { if (a === b) return x >= a ? 1 : 0; const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
const calm = matchMedia('(prefers-reduced-motion:reduce)').matches;

/* ---------- where are we? whole number = scene, fraction = how far through it ---------- */
const secs = $$('[data-scene]').map(el => ({ el, id: el.id.slice(2), at: +(el.dataset.at || 0), parts: $$('[data-r]', el).map(e => ({ e, r: e.dataset.r.split(' ').map(Number) })) })), N = secs.length, AT = Object.fromEntries(secs.map((s, i) => [s.id, i]));
let vh = innerHeight, stamp = 0, sig = '';
/* where each scene's text starts, so the 3D can keep its object above it on tall screens */
const texts = Object.fromEntries(secs.map(s => [s.id, s.parts.map(p => p.e)]));
const measure = () => { vh = innerHeight; const g = [innerWidth, vh, $('.head').offsetHeight, ...Object.values(texts).flat().map(e => e.offsetTop)].join(); if (g !== sig) { sig = g; stamp++; } for (const s of secs) { s.top = s.el.getBoundingClientRect().top + scrollY; s.end = Math.max(s.top + 1, s.top + s.el.offsetHeight - vh); } };
const where = () => { const y = scrollY; for (let i = N - 1; i >= 0; i--) { const s = secs[i]; if (y >= s.top - .5 || !i) { if (i === N - 1) return i + clamp((y - s.top) / (s.end - s.top)); if (y <= s.end) return i + .8 * clamp((y - s.top) / (s.end - s.top)); return i + .8 + .2 * clamp((y - s.end) / (secs[i + 1].top - s.end)); } } return 0; };
$('#gauge').innerHTML = secs.map((s, i) => `<a href="#${s.id}" style="top:${i / (N - 1) * 100}%" aria-label="${s.el.dataset.scene}"><span>${s.el.dataset.scene}</span></a>`).join('');

/* ---------- the six stages. data-glass on a scene = the color of the header and the buttons while it is on ---------- */
const STAGES = ['open', 'card', 'draw', 'rove', 'spin', 'wind'], GLASS = secs.map(s => s.el.dataset.glass || ''), COLORS = [...new Set(GLASS)].filter(Boolean);
const bars = $$('.steps').map(e => { const n = STAGES.indexOf(e.dataset.step); e.setAttribute('aria-label', `Stage ${n + 1} of 6`); e.innerHTML = STAGES.map(() => '<b><i></i></b>').join('') + `<span>Stage ${n + 1} of 6</span>`; return { n, s: secs[AT[e.dataset.step]], i: $$('i', e) }; });
const chips = $$('[data-on]').map(e => ({ at: e.dataset.on.split(' ').map(Number), c: [...e.children], s: secs.find(s => s.el.contains(e)) }));
$$('.kind').forEach(e => { const n = +e.dataset.kind; e.innerHTML = '<span>Yarns We Spin</span>' + [1, 2, 3, 4].map(i => `<i${i === n ? ' class="on"' : ''}></i>`).join('') + `<span class="sr">Yarn ${n} of 4</span>`; });
/* figures count up when their object comes into view. The room for the final number is kept, so nothing moves */
const figures = $$('[data-count]').map(e => ({ e, li: e.closest('li'), to: +e.dataset.count, on: false, run: 0 })), write = (f, v) => { f.e.textContent = Math.round(v).toLocaleString('en-US'); };
const count = (f, on) => { if (f.on === on) return; f.on = on; cancelAnimationFrame(f.run); write(f, f.to); if (!on || calm) return; const t0 = performance.now(), step = (t) => { const k = clamp((t - t0) / 1300); write(f, f.to * (1 - Math.pow(1 - k, 4))); if (k < 1) f.run = requestAnimationFrame(step); }; write(f, 0); f.run = requestAnimationFrame(step); };

/* the menu marks the part you are in: from its own scene to the scene of the next entry */
const tabs = $$('.head nav a').map((a, i, all) => ({ a, from: AT[a.hash.slice(1)], to: all[i + 1] ? AT[all[i + 1].hash.slice(1)] : N - 1 }));

/* ---------- cards come and go, bars fill, labels light up ---------- */
let first = true, glass; const gauge = $('#gauge'), flat = () => root.classList.contains('flat');
const paint = () => {
  const T = where(), y = scrollY, now = GLASS[Math.min(N - 1, Math.floor(T + .10))]; gauge.style.setProperty('--t', (T >= N - 1 ? 1 : T / (N - 1)).toFixed(4)); if (now !== glass) { glass = now; for (const c of COLORS) root.classList.toggle(c, c === now); }
  for (const t of tabs) { const on = T > t.from - .2 && T < t.to - .2; if (on !== t.on) { t.on = on; on ? t.a.setAttribute('aria-current', 'true') : t.a.removeAttribute('aria-current'); } } if (flat()) return;
  for (const s of secs) { if (!first && (y < s.top - vh * 1.1 || y > s.end + vh * 1.1)) continue; const p = clamp((y - s.top) / (s.end - s.top)), en = clamp(1 - (s.top - y) / vh), out = clamp((y - s.end) / vh);
    for (const { e, r } of s.parts) { const a = ss(r[0], r[1], p - (1 - en) * .3), b = ss(r[2], r[3], p + out * .1), o = a * (1 - b); e.style.opacity = o.toFixed(3); e.style.visibility = o < .02 ? 'hidden' : 'visible'; e.style.transform = calm ? 'none' : `translate3d(0,${((1 - a) * 70 - b * 90).toFixed(1)}px,0)`; }
    for (const b of bars) if (b.s === s) b.i.forEach((e, i) => e.style.setProperty('--p', i < b.n ? 1 : i > b.n ? 0 : Math.max(.06, p).toFixed(3))); for (const k of chips) if (k.s === s) k.c.forEach((e, i) => { e.classList.toggle('on', p >= k.at[i] && en > .6); e.classList.toggle('now', p >= k.at[i] && !(p >= k.at[i + 1])); }); for (const f of figures) if (s.el.contains(f.e)) count(f, en > .82 && f.li.classList.contains('on')); } first = false; };
let ask = 0; const onScroll = () => { if (!ask) ask = requestAnimationFrame(() => { ask = 0; paint(); }); };
addEventListener('scroll', onScroll, { passive: true }); addEventListener('resize', () => { measure(); paint(); }); new ResizeObserver(() => { measure(); onScroll(); }).observe($('main'));

/* ---------- links and buttons ---------- */
const go = (h, jump) => { measure(); const s = secs.find(s => s.id === h), form = s && $('form', s.el); if (s) scrollTo({ top: form ? form.getBoundingClientRect().top + scrollY - $('.head').getBoundingClientRect().bottom - 14 : flat() ? s.top : s.top + (s.end - s.top) * s.at, behavior: jump || calm ? 'auto' : 'smooth' }); };
document.addEventListener('click', e => { const a = e.target.closest('a[href^="#"]'); if (a) { e.preventDefault(); try { if (location.hash !== a.hash) history.replaceState(null, '', a.hash); } catch {} go(a.hash.slice(1)); } if (e.target.closest('[data-catalog]')) $('#note').showModal(); if (e.target.closest('[data-close]') || e.target === $('#note')) $('#note').close(); });
addEventListener('hashchange', () => go(location.hash.slice(1) || 'home'));

/* ---------- menu on phones ---------- */
const menu = $('.menu'), sheet = $('#sheet'); let from = 0; const drop = (on) => { sheet.hidden = !on; menu.setAttribute('aria-expanded', on); from = scrollY; };
menu.addEventListener('click', () => drop(sheet.hidden)); document.addEventListener('click', e => { if (!sheet.hidden && !e.target.closest('.menu') && (e.target.closest('#sheet a') || !e.target.closest('#sheet'))) drop(false); }); addEventListener('keydown', e => { if (e.key === 'Escape' && !sheet.hidden) { drop(false); menu.focus(); } }); addEventListener('scroll', () => { if (!sheet.hidden && Math.abs(scrollY - from) > 60) drop(false); }, { passive: true });

/* ---------- hand over to the 3D ---------- */
let done = false; const open = () => { if (done) return; done = true; measure(); paint(); $('#load').classList.add('go'); if (location.hash) go(location.hash.slice(1), true); };
window.MILL = { where, at: AT, last: secs[N - 1].id, free: () => (secs[N - 1].end - secs[N - 1].top) / vh, stamp: () => stamp, head: () => { const r = $('.head').getBoundingClientRect(); return r.bottom + r.height * .22; }, low: (id, i) => { const e = texts[id][i] || texts[id][0]; return e ? e.offsetTop : vh * .6; },
  panels: () => secs.flatMap((s, at) => texts[s.id].filter(e => e.offsetWidth && (e.matches('.glass') || e.querySelector('.glass'))).map(e => { const g = e.matches('.glass') ? e : e.querySelector('.glass'), r = s.parts.find(p => p.e === e).r; let x = 0, y = 0; for (let n = g; n && !n.matches('.pin'); n = n.offsetParent) { x += n.offsetLeft; y += n.offsetTop; } return { at, r, x, y, w: g.offsetWidth, h: g.offsetHeight }; })),
  ready: open,
  /* still pictures instead of the 3D. late = the 3D did run, but the device took it away */
  flat: (late) => { if (done && !late) return; const at = Math.min(N - 1, Math.max(0, Math.round(where() - .2))); root.classList.add('flat'); bars.forEach(b => b.i.forEach((e, i) => e.style.setProperty('--p', i <= b.n ? 1 : 0))); chips.forEach(k => k.c.forEach(e => { e.classList.add('on'); e.classList.remove('now'); })); figures.forEach(f => { cancelAnimationFrame(f.run); write(f, f.to); }); if (done) { measure(); scrollTo({ top: secs[at].top, behavior: 'instant' }); } else open(); } };
addEventListener('unhandledrejection', () => MILL.flat()); addEventListener('error', e => { if (!done && /world|three|kit|fiber|parts|stages|views|cone|plant/.test(e.filename || '')) MILL.flat(); }); setTimeout(() => MILL.flat(), 25000);
if (!document.createElement('canvas').getContext('webgl2')) MILL.flat();
measure(); paint();
}
