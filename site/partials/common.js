// Shared by the tool pages: data lookups, escaping, tooltips and specialist provision.
const $ = s => document.querySelector(s);
const $$ = s => [...document.querySelectorAll(s)];
const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const P = Object.fromEntries(D.patterns.map(p => [p.id, p]));
const U = Object.fromEntries(D.users.map(u => [u.id, u.n]));
const G = Object.fromEntries(D.groups.map(g => [g.id, g.n]));
const SV = Object.fromEntries(D.services.map(s => [s.c, s]));
const RQ = Object.fromEntries(D.services.flatMap(s => s.r.map(r => [r.c, { ...r, s }])));
const SPECS = D.specs || [];
const isCol = s => s.u.length === 1 && s.u[0] === 'colleagues';
const audOk = (s, aud) => aud === 'all' || (aud === 'colleagues' ? isCol(s) : !isCol(s));
const dc = d => d ? 'enab' : 'homes';
const nAct = a => a.s.reduce((m, f) => m + f.a.length, 0);
const pct = (n, d) => d ? Math.round(100 * n / d) : 0;
const suggest = where => D.repo ? `${D.repo}/issues/new?template=suggest-a-change.yml&where=${encodeURIComponent(where)}` : '';
const spNames = sp => (sp || []).map(i => SPECS[i].n).join(', ');
const spBadge = sp => (sp && sp.length) ? `<span class="spb" data-tip="${esc(`<b>Specialist: ${esc(spNames(sp))}</b><small>Only some providers offer this</small>`)}">Specialist</span>` : '';
// Every function and activity, flat, with its area
const FN = [], ACT = {};
D.areas.forEach((a, ai) => a.s.forEach(f => { FN.push({ ...f, a: f.a, area: a, ai }); f.a.forEach((n, k) => { ACT[`${f.c}.${k + 1}`] = { c: `${f.c}.${k + 1}`, n, f, area: a, ai }; }); }));
const FNI = Object.fromEntries(FN.map(f => [f.c, f]));
const layer = id => (D.layers || []).find(l => l.id === id);
const fieldOf = (ly, id) => ly ? ly.fields.findIndex(f => f.id === id) : -1;

document.body.insertAdjacentHTML('beforeend', '<div class="tip" id="tip" hidden></div>');
const tipEl = $('#tip');
// Tooltips that work for everyone: hover with a mouse, tap on a touchscreen, or move focus with a keyboard.
// Escape or tapping elsewhere closes one. Screen readers get the same text in place, as hidden text.
const TIPSEL = '[data-tip],[data-ac]';
const tipHtml = t => (t.dataset.ac && typeof actTip === 'function') ? actTip(t.dataset.ac) : t.dataset.tip;
const tipPlace = (x, y, below) => { const r = tipEl.getBoundingClientRect(); if (x + r.width > innerWidth - 8) x = Math.max(8, innerWidth - r.width - 8); if (y + r.height > innerHeight - 8) y = below ? below - r.height - 8 : y - r.height - 28; tipEl.style.left = x + 'px'; tipEl.style.top = Math.max(8, y) + 'px'; };
let tipFrom = null; // the element a keyboard or tap tooltip belongs to, so it can follow it when the page scrolls
const tipShowFor = t => { tipFrom = t; tipEl.innerHTML = tipHtml(t); tipEl.hidden = false; const r = t.getBoundingClientRect(); tipPlace(r.left, r.bottom + 8, r.top); };
const tipHide = () => { tipEl.hidden = true; tipFrom = null; };
tipEl.setAttribute('aria-hidden', 'true');
document.addEventListener('pointermove', e => { if (e.pointerType !== 'mouse') return; const t = e.target.closest && e.target.closest(TIPSEL); if (!t) { tipHide(); return; } tipFrom = null; tipEl.innerHTML = tipHtml(t); tipEl.hidden = false; tipPlace(e.clientX + 14, e.clientY + 14); });
document.addEventListener('pointerup', e => { if (e.pointerType === 'mouse') return; const t = e.target.closest && e.target.closest(TIPSEL); if (t) tipShowFor(t); else tipHide(); });
document.addEventListener('focusin', e => { const t = e.target.closest && e.target.closest(TIPSEL); if (t && t === e.target) tipShowFor(t); else tipHide(); });
document.addEventListener('focusout', tipHide);
document.addEventListener('keydown', e => { if (e.key === 'Escape') tipHide(); });
document.addEventListener('scroll', () => { if (!tipFrom) { tipHide(); return; } const r = tipFrom.getBoundingClientRect(); if (r.bottom < 0 || r.top > innerHeight) tipHide(); else tipPlace(r.left, r.bottom + 8, r.top); }, { passive: true });
const tipText = h => { const d = document.createElement('div'); d.innerHTML = h || ''; d.querySelectorAll('br').forEach(b => b.replaceWith('. ')); d.querySelectorAll('small').forEach(x => x.prepend('. ')); return d.textContent.replace(/\s+/g, ' ').trim(); };
const srTips = root => (root.querySelectorAll ? root : document).querySelectorAll('[data-tip]:not([data-sr])').forEach(t => { t.dataset.sr = ''; const s = tipText(t.dataset.tip); if (s && s !== t.textContent.trim()) t.insertAdjacentHTML('beforeend', `<span class="vh"> (${esc(s)})</span>`); });
new MutationObserver(ms => ms.forEach(m => m.addedNodes.forEach(n => n.nodeType === 1 && (n.matches('[data-tip]') ? srTips(n.parentElement || n) : srTips(n))))).observe(document.body, { childList: true, subtree: true });
srTips(document);
// A short spoken message when something on the page changes
document.body.insertAdjacentHTML('beforeend', '<div class="vh" id="announce" role="status" aria-live="polite"></div>');
let sayT; const say = msg => { clearTimeout(sayT); const a = document.getElementById('announce'); a.textContent = ''; sayT = setTimeout(() => { a.textContent = msg; }, 120); };

// Segmented controls: <div class="seg" data-seg="name"><button data-v="x" aria-pressed>
function seg(name, onChange) {
  const el = document.querySelector(`[data-seg="${name}"]`);
  el.addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return;
    el.querySelectorAll('button').forEach(x => x.setAttribute('aria-pressed', x === b));
    onChange(b.dataset.v);
  });
  return () => el.querySelector('[aria-pressed="true"]').dataset.v;
}
