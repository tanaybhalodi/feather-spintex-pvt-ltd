/* The inquiry form, the catalog notice and the draft note. */
// Paste the address that should receive inquiries (a form service or your own server). While it is empty, nothing is sent and the page says so.
const INQUIRY_ENDPOINT = '';

const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)], calm = matchMedia('(prefers-reduced-motion: reduce)');

export function setupForm() {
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
    } catch { problem.textContent = 'The inquiry could not be sent. Please try again, or copy it below and email it.'; problem.hidden = false; $('h3', ready).textContent = 'Not sent yet'; $('p', ready).textContent = 'Copy your inquiry to keep it.'; }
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
$$('[data-catalog]').forEach(b => b.addEventListener('click', () => catalog.showModal()));
$('#catalog-close').addEventListener('click', () => catalog.close());
$('#catalog-quote').addEventListener('click', () => catalog.close());
catalog.addEventListener('click', e => {               // a click on the dark area around the notice closes it
  const r = catalog.getBoundingClientRect();
  if (e.target === catalog && (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom)) catalog.close();
});

/* 8 Draft note ----------------------------------------------------------------------- */
const marks = $$('.confirm, .todo'), bar = $('#draftbar'), open = $('#draftopen');
if (document.body.classList.contains('draft') && marks.length) {
  let at = -1; $('#draftnote').hidden = false; $('#draftnumber').textContent = marks.length;
  const next = () => {
    marks[at]?.classList.remove('spot'); at = (at + 1) % marks.length; marks[at].classList.add('spot'); $('#draftat').textContent = `${at + 1} of ${marks.length}`;
    if (marks[at].dispatchEvent(new CustomEvent('showmark', { bubbles: true, cancelable: true }))) marks[at].scrollIntoView({ block: 'center', behavior: calm.matches ? 'auto' : 'smooth' });   // page.js answers for marks on pinned panels
  }, show = v => { bar.hidden = !v; document.body.classList.toggle('marks', v); if (!v) marks[at]?.classList.remove('spot'); };
  open.addEventListener('click', () => { at = -1; show(true); next(); $('#draftnext').focus({ preventScroll: true }); });
  $('#draftnext').addEventListener('click', next);
  $('#drafthide').addEventListener('click', () => { show(false); open.focus({ preventScroll: true }); });
}
}
