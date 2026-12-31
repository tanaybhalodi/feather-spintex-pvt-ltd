// The inquiry form, and the yarn that a visitor picked on the way to it.
{
/* Paste the address that receives inquiries (a form service or your own server). While it is empty nothing is sent, and the page says so */
const INQUIRY_ENDPOINT = '';

const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const form = $('#inquiry'), problem = $('#problem'), ready = $('#ready'), summary = $('#summary'), copy = $('#copy'), fields = $$('input, textarea', form), DRAFT = 'inquiry-draft';
const labelOf = f => $(`label[for="${f.id}"]`).textContent;
fields.filter(f => f.required).forEach(f => f.insertAdjacentHTML('afterend', `<span class="problem" id="${f.id}-problem" hidden>Please fill this in</span>`));
const flag = (f, bad) => { if (!f.required) return; f.nextElementSibling.hidden = !bad; if (bad) { f.setAttribute('aria-invalid', 'true'); f.setAttribute('aria-describedby', f.id + '-problem'); } else { f.removeAttribute('aria-invalid'); f.removeAttribute('aria-describedby'); } };

/* keep an unfinished inquiry if the page reloads */
try { const saved = JSON.parse(sessionStorage.getItem(DRAFT) || '{}'); fields.forEach(f => { if (saved[f.id]) f.value = saved[f.id]; }); } catch {}
form.addEventListener('input', e => { flag(e.target, false); problem.hidden = ready.hidden = true; try { sessionStorage.setItem(DRAFT, JSON.stringify(Object.fromEntries(fields.map(f => [f.id, f.value])))); } catch {} });

/* "Request a Quote" on a yarn names that yarn in the form and keeps a count that is already typed */
$$('[data-yarn]').forEach(a => a.addEventListener('click', () => { const f = $('#count'), old = $$('[data-yarn]').map(b => b.dataset.yarn + ', ').find(n => f.value.startsWith(n)) || '', typed = f.value.slice(old.length).trim(); f.value = a.dataset.yarn + ', ' + (typed && typed !== 'Ne' ? typed : 'Ne '); f.dispatchEvent(new Event('input', { bubbles: true })); }));

const send = async () => {
  const missing = fields.filter(f => f.required && (!f.value.trim() || / Ne$/.test(f.value.trim()))); fields.forEach(f => flag(f, missing.includes(f))); problem.hidden = !missing.length; ready.hidden = true;
  if (missing.length) { problem.textContent = 'Please fill in: ' + missing.map(labelOf).join(', ').toLowerCase() + '.'; missing[0].focus(); return; }
  if (INQUIRY_ENDPOINT) {
    try { const res = await fetch(INQUIRY_ENDPOINT, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(Object.fromEntries(new FormData(form))) }); if (!res.ok) throw new Error(res.status); $('h3', ready).textContent = 'Inquiry sent'; $('p', ready).textContent = 'Here is a copy of what you sent.'; try { sessionStorage.removeItem(DRAFT); } catch {} }
    catch { problem.textContent = 'The inquiry could not be sent. Please try again, or copy it below and email it.'; problem.hidden = false; $('h3', ready).textContent = 'Not sent yet'; $('p', ready).textContent = 'Copy your inquiry to keep it.'; }
  }
  summary.textContent = fields.filter(f => f.value.trim()).map(f => `${labelOf(f)}: ${f.value.trim()}`).join('\n'); ready.hidden = false; copy.textContent = 'Copy inquiry'; ready.scrollIntoView({ block: 'nearest' });
};
/* the button and the Enter key both arrive here as a click. It also works where a page may not submit forms, such as in a preview frame */
$('[type=submit]', form).addEventListener('click', e => { e.preventDefault(); send(); }); form.addEventListener('submit', e => { e.preventDefault(); send(); });
copy.addEventListener('click', async () => { try { await navigator.clipboard.writeText(summary.textContent); copy.textContent = 'Copied'; } catch { getSelection().selectAllChildren(summary); copy.textContent = 'Selected, now press copy'; } });
}
