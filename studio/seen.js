// node seen.js <room-shape ...>   which parts of every layer does the camera ever see? Walks the whole way through each room, with the picture leaning to every side, and notes it.
// Writes out/seen/<room-shape>.json. grade.py leaves out what is never seen, so the page loads faster. Run it on rooms graded with "grade.py full ..." first.
const { chromium } = require('playwright'); const http = require('http'), fs = require('fs'), path = require('path');
const root = path.join(__dirname, process.env.ROOT || '..'), T = { '.html': 'text/html', '.css': 'text/css', '.js': 'text/javascript', '.webp': 'image/webp', '.json': 'application/json', '.woff2': 'font/woff2' }, out = path.join(__dirname, 'out/seen'); fs.mkdirSync(out, { recursive: true });
const srv = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]), p = path.join(root, u === '/' ? 'index.html' : u); fs.readFile(p, (e, d) => { r.writeHead(e ? 404 : 200, { 'content-type': T[path.extname(p)] || 'application/octet-stream' }); r.end(d); }); }).listen(0, async () => {
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  for (const shape of ['tall', 'wide']) {
    const names = process.argv.slice(2).filter(n => n.endsWith(shape)); if (!names.length) continue; const [w, h] = shape === 'tall' ? [400, 800] : [1346, 800];      // the lens at its widest and its highest at once
    const c = await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 1, isMobile: shape === 'tall', hasTouch: shape === 'tall' }), p = await c.newPage(); p.on('pageerror', e => console.log('ERR', e.message));
    await p.goto(`http://localhost:${srv.address().port}/`); await p.waitForFunction('window.filmReady', null, { timeout: 60000 }); await p.evaluate(() => { window.hold = true; film.hurry = true; });
    for (const name of names) {
      const t0 = Date.now(), res = await p.evaluate(async ([name, w, h]) => {
        const N = 256, i = film.shots.findIndex(s => name === s.id + '-' + film.shape); if (i < 0) return { error: 'shape is ' + film.shape }; film.rooms.forEach((r, k) => { if (r && k !== i) { film.unload(r); film.rooms[k] = undefined; } }); await film.load(i); const room = film.rooms[i], gl = film.gl;
        const keep = room.shot; room.shot = { ...keep, dust: 0, beams: [], [film.shape]: { ...keep[film.shape], beams: [] } };
        for (const [k, l] of room.plates.entries()) {      // every layer gets a picture that tells its own number and place
          const pic = await film.picture(`film/${name}-${l.id}.webp`), cv = new OffscreenCanvas(pic.width, pic.height), g = cv.getContext('2d', { willReadFrequently: true }); g.drawImage(pic, 0, 0); const im = g.getImageData(0, 0, cv.width, cv.height), d = im.data, al = new Uint8Array(cv.width * cv.height);
          for (let y = 0, q = 0; y < cv.height; y++) for (let x = 0; x < cv.width; x++, q += 4) { const v = l.solid ? 255 : d[q + 3]; al[q >> 2] = v; d[q] = Math.floor((x + .5) / cv.width * N); d[q + 1] = Math.floor((y + .5) / cv.height * N); d[q + 2] = 120 + k * 12; d[q + 3] = v > 250 ? 255 : 0; }
          const put = async () => { g.putImageData(im, 0, 0); return film.texture(await createImageBitmap(cv, { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }), { mips: false, mirror: true }); }; gl.deleteTexture(l.pic);
          l.full = await put(); for (let q = 0; q < al.length; q++) d[q * 4 + 3] = al[q] > 4 ? 255 : 0; l.soft = await put(); for (let q = 0; q < al.length; q++) if (al[q] > 4 && al[q] <= 250) { d[q * 4] = d[q * 4 + 1] = d[q * 4 + 2] = 0; d[q * 4 + 3] = 4; } l.veil = await put();      // full: only what hides the things behind it. soft: with the fine threads and soft edges too. veil: what shines through them, which is only what was drawn before them
        }
        const seen = room.plates.map(() => new Uint8Array(N * N)), t = film.target(w, h, true), px = new Uint8Array(w * h * 4); film.w = w; film.h = h; film.aspect = w / h; let shots = 0;
        for (let u = i ? -.2 : 0; u <= 1.0001; u += .04) for (const s of [[0, 0], [1.15, 1.15], [-1.15, 1.15], [1.15, -1.15], [-1.15, -1.15]]) {
          film.sway = s; film.t = 40 + shots++ * 1.7;
          for (const kind of ['full', 'soft', 'veil']) {
            room.plates.forEach(l => { l.pic = l[kind]; }); film.room(room, u, t); gl.bindFramebuffer(gl.FRAMEBUFFER, t.fb); gl.readPixels(0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, px);
            for (let q = 0; q < px.length; q += 4) { const v = px[q + 2], k = Math.ceil((v - 120) / 12), f = v / (120 + 12 * k); if (k < 0 || k >= seen.length || (kind !== 'veil' && f !== 1) || f < .95) continue; const at = e => Math.min(255, Math.round(px[q + e] / f)); seen[k][at(1) * N + at(0)] = 1; }
          }
        }
        room.plates.forEach(l => { gl.deleteTexture(l.full); gl.deleteTexture(l.soft); gl.deleteTexture(l.veil); l.pic = null; });
        film.drop(t); film.sway = [0, 0]; const o = {}; room.plates.forEach((l, k) => { let s = ''; for (let q = 0; q < N * N; q += 8) { let v = 0; for (let e = 0; e < 8; e++) v |= seen[k][q + e] << (7 - e); s += String.fromCharCode(v); } o[l.id] = { crop: l.crop, bits: btoa(s), part: Math.round(seen[k].reduce((a, v) => a + v, 0) / N / N * 100) }; });
        film.unload(room); film.rooms[i] = undefined; film.resize(); return { o, shots };
      }, [name, w, h]);
      if (res.error) { console.log(name, res.error); continue; } fs.writeFileSync(path.join(out, name + '.json'), JSON.stringify(res.o)); console.log(name, res.shots, 'pictures', Date.now() - t0, 'ms, seen %:', Object.entries(res.o).map(([k, v]) => k + ' ' + v.part).join(', '));
    }
    await c.close();
  }
  await b.close(); srv.close();
});
