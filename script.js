/* Feather Spintex: page behaviour. Plain JavaScript, no libraries.
   1 Settings  2 Navigation  3 Parallax  4 The thread  5 Reveals and counters
   6 Inquiry form  7 Catalog notice  8 Draft bar */
{
'use strict';

/* 1 Settings --------------------------------------------------------------- */
// Put the address of your form service here to make the inquiry form really send. Empty means "prepare and copy only".
const INQUIRY_ENDPOINT = '';

const $ = (sel, root = document) => root.querySelector(sel);
const $$ = (sel, root = document) => [...root.querySelectorAll(sel)];
const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));
const mix = (a, b, t) => a + (b - a) * t;
const calm = matchMedia('(prefers-reduced-motion: reduce)');
const small = matchMedia('(max-width: 760px)');

/* 2 Navigation ------------------------------------------------------------- */
const nav = $('.nav'), menu = $('.menu');
const setMenu = open => { nav.classList.toggle('open', open); menu.setAttribute('aria-expanded', open); };
menu.addEventListener('click', () => setMenu(!nav.classList.contains('open')));
$$('.links a, .logo').forEach(a => a.addEventListener('click', () => setMenu(false)));
nav.addEventListener('focusout', e => { if (e.relatedTarget && !nav.contains(e.relatedTarget)) setMenu(false); });
addEventListener('keydown', e => { if (e.key === 'Escape' && nav.classList.contains('open')) { setMenu(false); menu.focus(); } });

// Underline the link of the section in view
const navLinks = new Map($$('.links a:not(.btn)').map(a => [a.hash.slice(1), a]));
const sectionWatch = new IntersectionObserver(entries => entries.forEach(e => {
  const a = navLinks.get(e.target.id);
  if (a) e.isIntersecting ? a.setAttribute('aria-current', 'true') : a.removeAttribute('aria-current');
}), { rootMargin: '-50% 0px -50% 0px' });
navLinks.forEach((_, id) => sectionWatch.observe(document.getElementById(id)));

/* 3 Parallax ---------------------------------------------------------------
   Positions are measured once per layout, so scrolling only ever writes transforms.
   The scroll value is eased a little, which hides the steps of a mouse wheel; the page itself scrolls natively. */
let vw = 0, vh = 0, eased = scrollY, running = false, last = 0;
let layers = [];

// Document position of an element, ignoring any transform on it
function pageTop(el) { let y = 0; for (; el; el = el.offsetParent) y += el.offsetTop; return y; }

function measure() {
  vw = document.documentElement.clientWidth; vh = innerHeight;
  const travel = small.matches ? 0.5 : 1;          // phones: shorter drift, so text stays easy to read
  layers = $$('[data-speed], [data-rise], [data-zoom], [data-slide]').map(el => {
    const d = el.dataset, frame = el.closest('.plate') || el;
    const centred = getComputedStyle(frame).translate.includes('-50%');   // CSS already moved it up by half its height
    // Hero cotton may rise only until its cut stem reaches the bottom edge
    const cap = el.matches('.boll') && el.offsetParent ? el.offsetTop + el.offsetHeight - el.offsetParent.offsetHeight - 2 : Infinity;
    return { el, travel, cap, mid: pageTop(frame) + (centred ? 0 : frame.offsetHeight / 2), reach: frame.offsetHeight / 2 + vh * 1.1,
      speed: +d.speed || 0, slide: +d.slide || 0, rise: +d.rise || 0, zoom: +d.zoom || 0, hero: 'rise' in d || 'zoom' in d };
  });
  thread.measure();
}

function place(y) {
  for (const l of layers) {
    let t;
    if (l.hero) {                                    // hero layers: walk forward, cotton and headline rise
      if (y > vh * 1.8) continue;
      const p = clamp(y / vh, 0, 1.7);
      t = l.zoom ? `scale(${(1 + l.zoom * p * p * .5 + l.zoom * p * .5).toFixed(4)})` : `translate3d(0,${(-Math.min(l.rise * p * vh * .62, l.cap)).toFixed(1)}px,0)`;
    } else {
      const off = l.mid - (y + vh / 2);              // distance of the layer from the middle of the screen
      if (Math.abs(off) > l.reach) continue;
      const p = off / vh;
      t = `translate3d(${(l.slide * p * vw * l.travel).toFixed(1)}px,${(l.speed * p * vh * l.travel).toFixed(1)}px,0)`;
    }
    if (t !== l.last) l.el.style.transform = l.last = t;
  }
  nav.classList.toggle('solid', y > 90);
  thread.draw(y);
}

function frame(now) {
  const dt = Math.min(50, now - last); last = now;
  eased += (scrollY - eased) * (1 - Math.exp(-dt / 70));
  if (calm.matches || Math.abs(scrollY - eased) < .3 || Math.abs(scrollY - eased) > vh * 3) eased = scrollY;
  place(eased);
  if (eased !== scrollY) requestAnimationFrame(frame); else running = false;
}
function wake() { if (!running) { running = true; last = performance.now(); requestAnimationFrame(frame); } }

/* 4 The thread --------------------------------------------------------------
   One strand of fibers runs through all six stages. It is drawn fiber by fiber: loose loops at the bale,
   parallel after carding and drawing, thinner after roving, and tightly twisted once it is yarn. */
const thread = (() => {
  const canvas = $('#thread'), ctx = canvas.getContext('2d'), section = $('.timeline');
  const TAU = Math.PI * 2, STEP = 5;
  //            half-width, order (0 tangled, 1 parallel), twist per pixel; one entry per stage
  const STATE = [[34, 0, 0], [26, .35, .002], [17, .9, .004], [9, 1, .035], [3.2, 1, .16], [2, 1, .22]];
  const spare = () => small.matches ? 120 : 0;      // extra canvas for when a phone's address bar slides away
  let top = 0, height = 0, pts = [], dpr = 1, fibers = [], blank = true;

  function build() {
    const stages = $$('.stage', section), intro = $('.intro', section), route = [];
    const at = (r, v) => { const [x, y] = v.split(',').map(Number); return { x: r.x + r.w * x, y: r.y + r.h * y }; };
    stages.forEach((s, i) => {
      const o = $('.object', s), w = o.offsetWidth, h = o.offsetHeight, holder = o.offsetParent;
      const r = { x: pageLeft(holder) + o.offsetLeft - w / 2, y: pageTop(holder) - top + o.offsetTop - h / 2, w, h };
      const a = at(r, o.dataset.in), b = at(r, o.dataset.out);
      if (!i) route.push({ x: a.x + (small.matches ? 0 : vw * .10), y: Math.max(intro.offsetTop + intro.offsetHeight + 30, a.y - vh * .55), k: 0 });
      route.push({ ...a, k: Math.max(0, i - .35) }, { ...b, k: i + .1 });
      if (small.matches && i < stages.length - 1) {     // phones: down the margin beside the card
        const c = $('.card', s), y = pageTop(c) - top;
        route.push({ x: 22, y: Math.max(y + 40, b.y + 60), k: i + .3 }, { x: 22, y: y + c.offsetHeight, k: i + .5 });
      }
    });
    // Join the points with smooth curves, then sample them evenly
    pts = [];
    let twist = 0, len = 0, deepest = 0, px = route[0].x, py = route[0].y;
    for (let j = 1; j < route.length; j++) {
      const A = route[j - 1], B = route[j], dy = Math.max(40, Math.abs(B.y - A.y)) * .5, n = Math.ceil(Math.hypot(B.x - A.x, B.y - A.y) * 1.15 / STEP);
      for (let i = 0; i < n; i++) {
        const t = i / n, u = 1 - t, a = u * u * u, b = 3 * u * u * t, c = 3 * u * t * t, d = t * t * t;
        const x = a * A.x + b * A.x + c * B.x + d * B.x, y = a * A.y + b * (A.y + dy) + c * (B.y - dy) + d * B.y;
        const k = clamp(mix(A.k, B.k, t), 0, 5), q = Math.min(4, Math.floor(k)), f = k - q, s = STATE[q], e = STATE[q + 1];
        const step = Math.hypot(x - px, y - py); len += step; twist += mix(s[2], e[2], f) * step; deepest = Math.max(deepest, y);
        pts.push({ x, y, len, twist, deepest, half: mix(s[0], e[0], f) * (small.matches ? .5 : 1), order: mix(s[1], e[1], f) });
        px = x; py = y;
      }
    }
    pts.forEach((p, i) => { const a = pts[Math.max(0, i - 1)], b = pts[Math.min(pts.length - 1, i + 1)], l = Math.hypot(b.x - a.x, b.y - a.y) || 1; p.nx = -(b.y - a.y) / l; p.ny = (b.x - a.x) / l; });
  }
  function pageLeft(el) { let x = 0; for (; el; el = el.offsetParent) x += el.offsetLeft; return x; }

  // Fixed pseudo-random numbers, so the strand looks the same on every visit
  let seed = 7; const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647;
  const makeFibers = n => Array.from({ length: n }, (_, i) => ({ r: Math.sqrt(rnd()), a: rnd() * TAU, f1: mix(.012, .034, rnd()), f2: mix(.03, .075, rnd()), p1: rnd() * TAU, p2: rnd() * TAU, tone: i % 3 }));
  const TONES = ['#C86D51', '#A65238', '#DD8F76'];

  return {
    measure() {
      top = pageTop(section); height = section.offsetHeight;
      dpr = Math.min(devicePixelRatio || 1, 2);
      canvas.width = vw * dpr; canvas.height = (vh + spare()) * dpr; canvas.style.height = vh + spare() + 'px';
      seed = 7; fibers = makeFibers(small.matches ? 34 : 84);
      build();
    },
    draw(y) {
      const from = y - top, shown = from > -vh && from < height;
      if (!shown) { if (!blank) { ctx.clearRect(0, 0, canvas.width, canvas.height); blank = true; } return; }
      blank = false;
      // The browser moves the sticky canvas with the real scroll position, so the strand uses that too. Only its growing tip is eased.
      const tall = vh + spare(), stuck = clamp(scrollY - top, 0, height - tall), head = calm.matches ? Infinity : from + vh * .74;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.clearRect(0, 0, vw, tall); ctx.lineWidth = small.matches ? .8 : .9; ctx.globalAlpha = .62;
      let a = 0, b = pts.length;
      while (a < b && pts[a].deepest < stuck - 80) a += 8;
      let end = a; while (end < b && pts[end].deepest < Math.min(stuck + tall + 80, head)) end++;
      if (end - a < 2) return;
      const tip = pts[end - 1].len;
      for (let tone = 0; tone < 3; tone++) {
        ctx.strokeStyle = TONES[tone]; ctx.beginPath();
        for (const f of fibers) {
          if (f.tone !== tone) continue;
          const stop = head === Infinity ? tip : tip - f.r * f.r * 90;   // fibers end at different points, so the tip looks drawn out
          for (let i = a, first = true; i < end; i++) {
            const p = pts[i]; if (p.len > stop) break; if (p.len < f.r * f.r * 90) continue;
            const wild = 1 - p.order, s = p.len;
            const side = p.half * (wild * (.72 * Math.sin(s * f.f1 + f.p1) + .42 * Math.sin(s * f.f2 + f.p2)) + p.order * f.r * Math.sin(f.a + p.twist + s * .002 * (f.r - .5)));
            const along = wild * p.half * .9 * Math.sin(s * f.f2 * 1.3 + f.p1);
            const x = p.x + p.nx * side - p.ny * along, yy = p.y + p.ny * side + p.nx * along - stuck;
            first ? ctx.moveTo(x, yy) : ctx.lineTo(x, yy); first = false;
          }
        }
        ctx.stroke();
      }
    }
  };
})();

/* 5 Reveals and counters ----------------------------------------------------- */
function countUp(el) {
  const goal = +el.dataset.count, start = performance.now();
  const tick = now => { const t = clamp((now - start) / 1500, 0, 1); el.textContent = Math.round(goal * (1 - (1 - t) ** 4)).toLocaleString('en-US'); if (t < 1) requestAnimationFrame(tick); };
  requestAnimationFrame(tick);
}
if (!calm.matches && 'IntersectionObserver' in window) {
  document.documentElement.classList.add('motion');
  const reveal = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); reveal.unobserve(e.target); } }), { rootMargin: '0px 0px -8% 0px' });
  $$('.reveal').forEach(el => reveal.observe(el));
  const counters = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { countUp(e.target); counters.unobserve(e.target); } }), { threshold: .6 });
  // Hold each figure's final width (in em, so it still scales), then start from zero: the columns never shift
  document.fonts.ready.then(() => $$('[data-count]').forEach(el => {
    const s = el.closest('strong'); s.style.minWidth = s.offsetWidth / parseFloat(getComputedStyle(s).fontSize) + 'em'; el.textContent = '0'; counters.observe(el);
  }));
}

// Start: measure now, and again whenever the page changes size (images, fonts, rotation)
function refresh() { measure(); if (calm.matches) { layers.forEach(l => { l.el.style.transform = l.last = ''; }); layers = []; } eased = scrollY; place(eased); }
addEventListener('scroll', wake, { passive: true });
let pending = 0;
new ResizeObserver(() => { cancelAnimationFrame(pending); pending = requestAnimationFrame(refresh); }).observe(document.body);
addEventListener('resize', () => {
  if (small.matches && document.documentElement.clientWidth === vw && Math.abs(innerHeight - vh) < 120) return;   // only the address bar moved
  cancelAnimationFrame(pending); pending = requestAnimationFrame(refresh);
});
calm.addEventListener('change', () => location.reload());
refresh();

/* 6 Inquiry form --------------------------------------------------------------- */
const form = $('#inquiry'), problem = $('#problem'), ready = $('#ready'), summary = $('#summary'), copy = $('#copy');
const fields = $$('input, textarea', form), DRAFT = 'inquiry-draft';
const labelOf = f => $(`label[for="${f.id}"]`).textContent;
fields.filter(f => f.required).forEach(f => f.insertAdjacentHTML('afterend', `<span class="problem" id="${f.id}-problem" hidden>Please fill this in</span>`));
function flag(f, bad) {
  if (!f.required) return;
  f.nextElementSibling.hidden = !bad;
  if (bad) { f.setAttribute('aria-invalid', 'true'); f.setAttribute('aria-describedby', f.id + '-problem'); }
  else { f.removeAttribute('aria-invalid'); f.removeAttribute('aria-describedby'); }
}

// Keep an unfinished inquiry if the page reloads
try { const saved = JSON.parse(sessionStorage.getItem(DRAFT) || '{}'); fields.forEach(f => { if (saved[f.id]) f.value = saved[f.id]; }); } catch {}
form.addEventListener('input', e => {
  flag(e.target, false); problem.hidden = ready.hidden = true;
  try { sessionStorage.setItem(DRAFT, JSON.stringify(Object.fromEntries(fields.map(f => [f.id, f.value])))); } catch {}
});

// "Request a quote" on a yarn card names the yarn and keeps any count already typed
$$('[data-yarn]').forEach(a => a.addEventListener('click', () => {
  const f = $('#count'), old = $$('[data-yarn]').map(b => b.dataset.yarn + ', ').find(n => f.value.startsWith(n)) || '', typed = f.value.slice(old.length).trim();
  f.value = a.dataset.yarn + ', ' + (typed && typed !== 'Ne' ? typed : 'Ne '); f.dispatchEvent(new Event('input', { bubbles: true }));
  setTimeout(() => f.focus({ preventScroll: true }), 700);
}));

form.addEventListener('submit', async e => {
  e.preventDefault();
  const missing = fields.filter(f => f.required && (!f.value.trim() || / Ne$/.test(f.value.trim())));
  fields.forEach(f => flag(f, missing.includes(f)));
  problem.hidden = !missing.length; ready.hidden = true;
  if (missing.length) { problem.textContent = 'Please fill in: ' + missing.map(labelOf).join(', ').toLowerCase() + '.'; missing[0].focus(); return; }
  if (INQUIRY_ENDPOINT) {
    try {
      const res = await fetch(INQUIRY_ENDPOINT, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(Object.fromEntries(new FormData(form))) });
      if (!res.ok) throw new Error(res.status);
      $('h3', ready).textContent = 'Inquiry sent'; $('p', ready).textContent = 'Here is a copy of what you sent.';
      try { sessionStorage.removeItem(DRAFT); } catch {}
    } catch { problem.textContent = 'The inquiry could not be sent. Please try again, or copy it below and email it.'; problem.hidden = false; }
  }
  summary.textContent = fields.filter(f => f.value.trim()).map(f => `${labelOf(f)}: ${f.value.trim()}`).join('\n');
  ready.hidden = false; copy.textContent = 'Copy inquiry'; ready.scrollIntoView({ block: 'nearest' });
});
copy.addEventListener('click', async () => {
  try { await navigator.clipboard.writeText(summary.textContent); copy.textContent = 'Copied'; }
  catch { getSelection().selectAllChildren(summary); copy.textContent = 'Selected, now press copy'; }
});

/* 7 Catalog notice -------------------------------------------------------------- */
// When the PDF exists, replace the button in index.html with <a class="btn ghost" href="catalog.pdf" download>
const catalog = $('#catalog');
$('#catalog-open').addEventListener('click', () => catalog.showModal());
$('#catalog-close').addEventListener('click', () => catalog.close());
$('#catalog-quote').addEventListener('click', () => catalog.close());
catalog.addEventListener('click', e => {               // a click on the dark area around the notice closes it
  const r = catalog.getBoundingClientRect();
  if (e.target === catalog && (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom)) catalog.close();
});

/* 8 Draft bar --------------------------------------------------------------------- */
const marks = $$('.confirm, .todo'), bar = $('#draftbar');
if (document.body.classList.contains('draft') && marks.length) {
  let at = -1; bar.hidden = false;
  $('#draftnumber').textContent = marks.length;
  $('#draftnext').addEventListener('click', () => {
    document.body.classList.add('draft'); $('#drafthide').textContent = 'Hide marks';
    marks[at]?.classList.remove('spot'); at = (at + 1) % marks.length; marks[at].classList.add('spot');
    marks[at].scrollIntoView({ block: 'center', behavior: calm.matches ? 'auto' : 'smooth' });
  });
  $('#drafthide').addEventListener('click', e => {
    const on = document.body.classList.toggle('draft'); e.target.textContent = on ? 'Hide marks' : 'Show marks'; marks[at]?.classList.remove('spot');
  });
}
}
