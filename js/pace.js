/* Keeps scrolling smooth. When pictures take too long, a coarser one is tried. If that does not help, size was not the brake
   (battery saver holds many phones at 30 pictures a second), so the full sharpness comes back and stays. */
const STEPS = [1, .8, .64, .5], SLOW = 22;       // share of the full size, and milliseconds per picture

export class Pace {
  constructor(film) { this.film = film; this.level = this.n = this.sum = this.good = 0; }
  set(level) { this.level = level; this.film.ratio = this.film.maxRatio * STEPS[level]; this.film.resize(); this.n = this.sum = 0; }
  frame(ms) {
    if (this.steady || ms > 400 || ++this.n < 8) return; this.sum += Math.min(ms, 120); if (this.n < 48) return; const time = this.sum / (this.n - 7), slow = time > SLOW; this.n = this.sum = 0;       // judged every 40 pictures, after 8 to settle
    if (slow) {
      this.good = 0;
      if (!this.level) { this.before = time; this.set(this.again ? 1 : 2); if (this.again) this.steady = true; }
      else if (this.level === 2 && !this.holds && time > this.before * .85) { this.set(0); this.steady = true; }
      else if (this.level === 1) { this.set(2); this.holds = this.back = true; }
      else if (this.level < 3) this.set(3); else this.steady = true;
    } else if (this.level === 2 && !this.back) { this.back = true; this.holds = true; this.set(1); }
    else if (++this.good > 24 && this.level === 1 && !this.again) { this.again = true; this.good = 0; this.set(0); }
  }
}
