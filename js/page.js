/* The page over the film: scrolling, the cards and their glass, the menu, the thread between the stages, the counting figures. */
import { Film } from './film.js';
import { SHOTS } from './shots.js';
import { Pace } from './pace.js';
import { setupForm } from './form.js';

const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)], clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), out = t => 1 - (1 - t) ** 3;
const root = document.documentElement, calm = matchMedia('(prefers-reduced-motion: reduce)'), net = navigator.connection || {}, touch = matchMedia('(hover: none)'), dpr = devicePixelRatio || 1;
const small = !!net.saveData || /2g|3g/.test(net.effectiveType || '') || (navigator.deviceMemory || 8) <= 2;       // old phones, slow lines and data saver get pictures of half the size

export class Page {
  constructor(film) {
    Object.assign(this, { film, y: scrollY, now: 0, still: 0, aim: [0, 0], menu: 0 }); this.scenes = $$('.scene'); this.stage0 = this.scenes.findIndex(e => e.dataset.room === 'open');
    this.cards = $$('.card').map(el => ({ el, scene: this.scenes.indexOf(el.closest('.scene')), from: +el.dataset.from, to: +el.dataset.to, count: $('[data-count]', el) }));
    this.nav = { el: $('.nav') }; this.sheet = { el: $('.sheet') }; this.rail = $('.rail'); this.knots = $$('.rail li');
    addEventListener('resize', () => this.refit()); new ResizeObserver(() => this.refit()).observe(film.canvas); addEventListener('scroll', () => { this.still = 0; }, { passive: true }); document.fonts?.ready.then(() => this.measure()); this.measure();
    if (touch.matches) addEventListener('deviceorientation', e => { if (e.gamma == null) return; const now = [e.gamma, e.beta]; this.level = (this.level || now).map((v, i) => v + (now[i] - v) * .01); this.aim = now.map((v, i) => clamp((v - this.level[i]) / 16, -1, 1)); });
    else addEventListener('pointermove', e => { this.aim = [e.clientX / innerWidth * 2 - 1, 1 - e.clientY / innerHeight * 2]; this.still = 0; }, { passive: true });
  }

  /* sizes are read here and nowhere else, so scrolling never has to ask the browser for them */
  measure() {
    const f = this.film; f.resize(); this.size = f.cssW + 'x' + f.cssH; this.vh = f.cssH; this.places = this.scenes.map(s => ({ top: s.offsetTop, h: s.offsetHeight })); const desk = $('.desk'); this.desk = desk && desk.getBoundingClientRect().top + scrollY;
    for (const c of [...this.cards, this.nav, this.sheet]) { const s = c.el.style, old = s.transform, gone = c.el.hidden; s.transform = 'none'; c.el.hidden = false; const r = c.el.getBoundingClientRect(); s.transform = old; c.el.hidden = gone; Object.assign(c, { w: r.width, h: r.height, cx: r.left + r.width / 2, cy: r.top + r.height / 2, rad: parseFloat(getComputedStyle(c.el).borderTopLeftRadius) || 0 }); }
    const box = this.rail.getBoundingClientRect(), at = this.knots.map(k => { const r = k.getBoundingClientRect(); return [r.left - box.left + r.width / 2, r.top - box.top + r.height / 2]; }), across = box.width > box.height; let d = `M${at[0]}`; for (let i = 1; i < at.length; i++) { const [a, b] = [at[i - 1], at[i]], s = (i % 2 ? 1 : -1) * 9; d += across ? `C${a[0] + (b[0] - a[0]) * .35} ${a[1] + s},${a[0] + (b[0] - a[0]) * .65} ${b[1] - s},${b}` : `C${a[0] + s} ${a[1] + (b[1] - a[1]) * .35},${b[0] - s} ${a[1] + (b[1] - a[1]) * .65},${b}`; }
    $$('path', this.rail).forEach(p => p.setAttribute('d', d)); this.spun = $('.spun', this.rail); this.length = this.spun.getTotalLength(); this.spun.style.strokeDasharray = this.length;
  }

  /* the phone was turned or the window resized: stay in the same place of the film, or at the same line of the form. A browser bar sliding away changes nothing here */
  refit() {
    const c = this.film.canvas, size = c.clientWidth + 'x' + c.clientHeight; if (size === this.size) return; const line = this.desk && scrollY + this.vh * .5 > this.desk ? scrollY - this.desk : null, s = this.now, typing = document.activeElement?.closest?.('.desk') && document.activeElement;
    this.measure(); scrollTo({ top: line === null ? this.scrollFor(s) : this.desk + line, behavior: 'instant' }); typing?.scrollIntoView({ block: 'center', behavior: 'instant' }); this.y = scrollY; this.still = 0;
  }

  /* scroll position -> place in the film: 2.4 is room 2, 40% through. The last room holds still behind the form */
  place(y) { const p = this.places; let i = 0; while (i < p.length - 1 && y >= p[i + 1].top) i++; return i + clamp((y - p[i].top) / (i === p.length - 1 ? Math.max(this.vh, p[i].h - this.vh) : p[i].h), 0, .9999); }
  scrollFor(s) { const i = Math.floor(s), p = this.places[i]; return p.top + (s - i) * (i === this.places.length - 1 ? Math.max(this.vh, p.h - this.vh) : p.h); }

  tick(dt) {
    const f = this.film, still = calm.matches; this.y += (scrollY - this.y) * (still ? 1 : 1 - Math.exp(-dt * 8.5)); if (Math.abs(scrollY - this.y) < .3) this.y = scrollY; this.still += dt; const s = this.now = this.place(this.y);
    for (const i of [0, 1]) f.sway[i] += ((still ? 0 : this.aim[i]) - f.sway[i]) * (1 - Math.exp(-dt * 3)); this.lay(s, dt); return f.draw(s, dt, still);
  }

  lay(s, dt) {
    const f = this.film, list = [], still = calm.matches, tall = f.shape === 'tall', shine = Math.sin(s * 5) * .5 + f.sway[0] * .4;
    for (const c of this.cards) {
      const u = s - c.scene, a = c.from < 0 ? 1 : clamp((u - c.from) / .09), b = clamp((c.to - u) / .07), show = Math.min(out(a), out(b)), away = show <= 0; if (away !== c.away) { c.away = away; c.el.classList.toggle('on', !away); if (away) c.el.style.opacity = 0; } if (away) { if (c.count && u < c.from) this.count(c, 0); continue; }
      if (c.count) this.count(c, out(clamp((u - c.from) / .10)));
      const k = 1 - out(a), l = 1 - out(b), side = c.cx > f.cssW / 2 ? 1 : -1, m = still ? {} : tall ? { y: k * 190 - l * 130, rx: k * -.7 + l * .5, z: -k * 160 - l * 140 } : { x: side * (k * 190 + l * 60), y: k * 30 - l * 70, ry: -side * (k * .85 + l * .4), z: -k * 180 - l * 180 }, p = f.pane(c, m);
      c.el.style.transform = p.css; c.el.style.opacity = show.toFixed(3); list.push({ k: p.k, w: c.w, h: c.h, rad: c.rad, show, shine });
    }
    f.veil = this.behind(); const over = !!this.desk && this.y + this.nav.cy + this.nav.h / 2 > this.desk; if (over !== this.over) root.classList.toggle('over', this.over = over); if (this.nav.w) list.push({ k: f.pane(this.nav).k, w: this.nav.w, h: this.nav.h, rad: this.nav.rad, show: 1, shine: shine * .6, tone: .30 });
    this.menu += ((this.open ? 1 : 0) - this.menu) * (1 - Math.exp(-dt * 16)); if (Math.abs(this.menu - (this.open ? 1 : 0)) < .004) { this.menu = this.open ? 1 : 0; if (!this.open && !this.sheet.el.hidden) this.sheet.el.hidden = true; } if (this.menu > 0) { const q = this.menu, p = f.pane(this.sheet, { y: (1 - q) * -26, rx: (1 - q) * .35 }); this.sheet.el.style.transform = p.css; this.sheet.el.style.opacity = q.toFixed(3); list.push({ k: p.k, w: this.sheet.w, h: this.sheet.h, rad: this.sheet.rad, show: q, shine, tone: .55 }); }
    const stage = s - this.stage0, on = this.stage0 > -1 && stage > .02 && stage < 5.98 && !this.open; this.rail.classList.toggle('on', on); if (on) { const t = clamp((stage - .1) / 5.4); this.spun.style.strokeDashoffset = this.length * (1 - t); this.knots.forEach((k, i) => { k.classList.toggle('done', i < Math.floor(stage)); k.classList.toggle('now', i === Math.floor(stage)); }); }
    f.glass = list;
  }
  /* 0..1: how far the picture goes out of focus, because the form lies over it on a phone */
  behind() { return this.film.shape === 'tall' && this.desk ? clamp((this.y + this.vh * .86 - this.desk) / (this.vh * .36)) : 0; }
  count(c, t) { const n = Math.round(+c.count.dataset.count * t); if (n !== c.n) { c.n = n; c.count.textContent = n.toLocaleString('en-US'); } }
}

function wire(page) {
  const button = $('.menu'), sheet = $('.sheet'), set = v => { page.open = v; if (v) { sheet.hidden = false; page.still = 0; } button.setAttribute('aria-expanded', v); };
  button.addEventListener('click', () => set(!page.open)); addEventListener('keydown', e => { if (e.key === 'Escape' && page.open) { set(false); button.focus(); } }); addEventListener('scroll', () => page.open && Math.abs(scrollY - (page.from ?? scrollY)) > 60 && set(false), { passive: true }); button.addEventListener('click', () => { page.from = scrollY; });
  const go = (id, jump) => { const el = document.getElementById(id); if (!el) return; const scene = el.closest('.scene'), i = page.scenes.indexOf(scene); let y = 0; if (id === 'quote') y = page.desk - page.vh * (page.film.shape === 'tall' ? .115 : .26); else if (el.classList.contains('mark')) y = page.places[i].top + parseFloat(getComputedStyle(el).getPropertyValue('--at') || .5) * page.places[i].h; scrollTo({ top: y, behavior: jump || calm.matches || Math.abs(y - scrollY) > page.vh * 5 ? 'instant' : 'smooth' }); };
  addEventListener('click', e => { const a = e.target.closest?.('a[href^="#"]'); if (!a || !root.classList.contains('live')) return; e.preventDefault(); set(false); const id = a.hash.slice(1); page.film.load(page.scenes.indexOf(document.getElementById(id)?.closest('.scene'))); go(id); history.replaceState(null, '', a.hash); });
  if (location.hash) go(location.hash.slice(1), true);
  const show = el => { const c = page.cards.find(c => c.el.contains(el)); if (c) scrollTo({ top: page.scrollFor(c.scene + (Math.max(0, c.from) + c.to) / 2), behavior: 'instant' }); return !!c; };
  addEventListener('focusin', e => { const c = page.cards.find(c => c.el.contains(e.target)); if (c?.away) show(e.target); }); addEventListener('showmark', e => { if (show(e.target)) e.preventDefault(); });
}

async function start() {
  if ($('#inquiry')) setupForm(); let film; if (!root.classList.contains('live')) { $('#no3d').hidden = false; window.filmReady = true; return; }
  try { film = new Film($('#film'), $$('.scene').map(e => SHOTS[e.dataset.room]), { small, ratio: touch.matches ? Math.min(dpr, small ? 1.5 : (navigator.deviceMemory || 8) <= 4 ? 2 : 2.5) : small ? 1 : Math.max(Math.min(dpr, 2), navigator.hardwareConcurrency >= 8 ? 1.5 : 1.25) }); } catch (e) { console.warn(e.message); root.classList.remove('live'); $('#no3d').hidden = false; window.filmReady = true; return; }
  const page = window.page = new Page(film); window.film = film; wire(page); film.onback = () => { page.at = -1; }; film.onlost = () => root.classList.remove('open'); page.y = scrollY; const first = Math.floor(page.place(scrollY)); await film.load(first); if (film.rooms[first]?.plates) { film.rooms[first].born = -9; root.classList.add('open'); }      // the first room takes over from the still picture without a fade from black
  const pace = new Pace(film); let last = performance.now(), skip = false; const loop = now => {
    requestAnimationFrame(loop); if (window.hold) return; const idle = page.still > 4 && Math.abs(scrollY - page.y) < 1 && !page.open; skip = idle && !skip; if (skip) return;      // nobody is scrolling: every second picture is enough
    const ms = now - last; last = now; page.tick(Math.min(.05, ms / 1000)); if (!window.keepQuality && !idle) pace.frame(ms); const i = Math.floor(page.now); if (i !== page.at) { page.at = i; film.load(i)?.then(() => { if (film.rooms[i]?.plates) root.classList.add('open'); return film.load(i + 1); })?.then(() => film.load(i - 1)); film.keep(i, 1); }
  }; requestAnimationFrame(loop); window.filmReady = true;
}
start();
