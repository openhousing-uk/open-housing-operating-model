// Shared by the atlas and the Where to look page: one landlord's published TSM results, compared with other
// landlords. Keeping the picker, peer groups, quartiles and falls in one place means the two pages always agree.
// Needs D and esc. Each page sets RES.onLoad, RES.onPick and RES.onChange to redraw itself.
const TSMLY = (D.layers || []).find(l => l.kind === 'measures' && l.res);
const RES = { data: null, loading: null, err: '', who: null, year: null, ten: 'R', cmp: 'all', onLoad: null, onPick: null, onChange: null };
const MEAS = TSMLY ? Object.fromEntries(TSMLY.register.map(m => [m.id, m])) : {};
// Which direction is worse for each measure, from measures.yaml: lower, higher, or unclear (never rated or called a fall)
const worseOf = mid => (MEAS[mid] || {}).w || 'lower';
const isRate = mid => !String((MEAS[mid] || {}).u || '').startsWith('%');
const QN = ['Bottom quarter', 'Lower middle', 'Upper middle', 'Top quarter'];
function loadRes() {
  if (RES.data || !TSMLY) return Promise.resolve(RES.data);
  if (!RES.loading) RES.loading = fetch(TSMLY.res).then(r => { if (!r.ok) throw new Error(r.status); return r.json(); })
    .then(d => { RES.data = d; RES.err = ''; if (!d.years.includes(RES.year)) RES.year = d.years[d.years.length - 1]; if (RES.who && !d.L.some(x => x[0] === RES.who)) RES.who = null; if (RES.onLoad) RES.onLoad(); return d; })
    .catch(() => { RES.err = "The landlord results couldn't be loaded. If you opened this page as a file, open it through a web server instead."; RES.loading = null; });
  return RES.loading;
}
const resLi = () => RES.data ? RES.data.L.findIndex(x => x[0] === RES.who) : -1;
const resKeys = mid => RES.data ? RES.data.k.map((k, i) => ({ k, i })).filter(x => x.k === mid || x.k.startsWith(mid + '.')) : [];
const resCol = (year, ki) => { const v = RES.data.v[year]; if (!v) return null; return v[RES.ten][ki] || v.A[ki] || null; };
const resHas = (year, i) => Object.values(RES.data.v[year] || {}).some(t => t.some(col => col && col[i] != null));
// The landlords this one is compared with: all of them, the same size band, or the same type, that published results that year
const resGroup = (li, year = RES.year, cmp = RES.cmp) => { const L = RES.data.L, me = L[li]; return L.map((x, i) => i).filter(i => resHas(year, i)).filter(i => cmp === 'size' ? L[i][3] === me[3] : cmp === 'type' ? L[i][2] === me[2] : true); };
const median = vals => { const n = vals.length; return !n ? null : n % 2 ? vals[(n - 1) / 2] : (vals[n / 2 - 1] + vals[n / 2]) / 2; };
// A landlord's result for one measure (or part) in one year: its value, the group's middle, and its quarter.
// p is the share of the group with a worse result, so 0 is the worst and 1 the best.
function resRate(mid, ki, li, year = RES.year, cmp = RES.cmp) {
  const col = resCol(year, ki); if (!col) return null; const v = col[li]; if (v == null) return null;
  const vals = resGroup(li, year, cmp).map(i => col[i]).filter(x => x != null).sort((a, b) => a - b); const n = vals.length;
  const med = median(vals);
  if (worseOf(mid) === 'unclear' || n < 5) return { v, n, med, q: null, p: null, vals };
  const low = worseOf(mid) === 'higher'; let worse = 0, same = -1;
  vals.forEach(x => { if (x === v) same++; else if (low ? x > v : x < v) worse++; });
  const p = (worse + same / 2) / (n - 1);
  return { v, n, med, q: p < 0.25 ? 0 : p < 0.5 ? 1 : p < 0.75 ? 2 : 3, p, vals };
}
// Whether a change from last year counts as a fall, using the thresholds in the TSM layer.yaml: percentage points for
// percentages, a share of last year's figure for rates. Measures where higher isn't clearly better or worse never fall.
function resFall(mid, v, prev) {
  if (v == null || prev == null) return null;
  const d = Math.round((v - prev) * 100) / 100, w = worseOf(mid), f = (TSMLY && TSMLY.falls) || {};
  if (w === 'unclear') return { d, fell: false, unclear: true };
  const worseBy = w === 'higher' ? d : -d, rate = isRate(mid);
  const size = rate ? (prev ? Math.round(10000 * worseBy / Math.abs(prev)) / 100 : 0) : worseBy;
  return { d, fell: size >= (rate ? f.rate : f.percent), size, rate };
}
const resPrevYear = (year = RES.year) => { const ys = RES.data.years; return ys[ys.indexOf(year) - 1] || null; };
const resMeasure = mid => { const li = resLi(); if (li < 0) return []; return resKeys(mid).map(({ k, i }) => { const r = resRate(mid, i, li, RES.year) || {}; const y = resPrevYear(); const c = y && resCol(y, i); const prev = c ? c[li] : null; return { k, ki: i, ...r, prev, fall: resFall(mid, r.v, prev) }; }).filter(x => x.v != null); };
const resQ = mid => { const qs = resMeasure(mid).map(x => x.q).filter(q => q != null); return qs.length ? Math.min(...qs) : null; };
const fmtV = (k, v) => v == null ? '–' : /^(CH01|NM01)/.test(k) ? `${v.toFixed(1)} per 1,000` : `${v.toFixed(1)}%`;
const partN = k => ({ 'CH01.1': 'Stage one', 'CH01.2': 'Stage two', 'CH02.1': 'Stage one', 'CH02.2': 'Stage two', 'RP02.1': 'Non-emergency', 'RP02.2': 'Emergency', 'NM01.1': 'All ASB', 'NM01.2': 'Hate incidents' })[k] || '';
const QCOL = ['--q0', '--q1', '--q2', '--q3'];
// A quartile label, coloured; with symbols on, it also carries the quartile's shape (see .qchip in base.css)
const qChip = q => q == null ? '' : `<span class="qchip" data-q="${q}" style="--lc:var(${QCOL[q]})">${QN[q]}</span>`;
const yearN = y => String(y).replace('-', '/');
// Symbols and larger squares: remembered for next time, and on by default for people who ask their device for more contrast
const symWant = () => { try { const q = new URL(location.href).searchParams.get('symbols'); if (q) return q === '1'; const s = localStorage.getItem('ohom-sym'); if (s) return s === '1'; } catch (e) {} return matchMedia('(prefers-contrast: more), (forced-colors: active)').matches; };

// The landlord picker: a searchable list of landlords, the year, who to compare with, and tenants or shared owners
function resControls(label) {
  const L = RES.data.L, li = resLi(), me = L[li];
  const hasO = li >= 0 && Object.values(RES.data.v[RES.year].O).some(col => col && col[li] != null);
  if (!hasO && RES.ten === 'O') RES.ten = 'R';
  return `<div class="lpick"><label class="lwho">${esc(label || "See a landlord's results")} <input id="llIn" list="llList" autocomplete="off" placeholder="Start typing a landlord's name" value="${me ? esc(me[1]) : ''}"><datalist id="llList">${L.map(x => `<option value="${esc(x[1])}"></option>`).join('')}</datalist></label>${me ? `<button type="button" class="lclear" id="llClear">Clear<span class="vh"> the landlord</span></button>` : ''}
  <label>Year <select id="llYear">${RES.data.years.map(y => `<option${y === RES.year ? ' selected' : ''}>${yearN(y)}</option>`).join('')}</select></label>
  <label>Compare with <select id="llCmp"><option value="all"${RES.cmp === 'all' ? ' selected' : ''}>All landlords</option><option value="size"${RES.cmp === 'size' ? ' selected' : ''}>Same size band</option><option value="type"${RES.cmp === 'type' ? ' selected' : ''}>Same type of landlord</option></select></label>
  ${hasO ? `<div class="seg" id="llTen" role="group" aria-label="Whose results"><button type="button" data-ten="R" aria-pressed="${RES.ten === 'R'}">Tenants</button><button type="button" data-ten="O" aria-pressed="${RES.ten === 'O'}">Shared owners</button></div>` : ''}</div>`;
}
const resCmpName = me => ({ all: 'all landlords', size: `landlords with ${esc(me ? me[3] : '')} homes`, type: `other ${me && /^LA/.test(me[2]) ? 'councils' : 'housing associations'}` })[RES.cmp];
function pickLandlord(code) {
  RES.who = code || null;
  try { if (RES.who) localStorage.setItem('ohom-tsm-landlord', RES.who); else localStorage.removeItem('ohom-tsm-landlord'); } catch (e) {}
  try { const u = new URL(location.href); if (RES.who) u.searchParams.set('landlord', RES.who); else u.searchParams.delete('landlord'); history.replaceState(null, '', u); } catch (e) {}
  if (RES.onPick) RES.onPick();
}
document.addEventListener('change', e => {
  if (e.target.id === 'llIn') { const x = RES.data && RES.data.L.find(l => l[1].toLowerCase() === e.target.value.trim().toLowerCase()); if (x) pickLandlord(x[0]); }
  if (e.target.id === 'llYear') { RES.year = e.target.value.replace('/', '-'); if (RES.onChange) RES.onChange('year'); }
  if (e.target.id === 'llCmp') { RES.cmp = e.target.value; if (RES.onChange) RES.onChange('cmp'); }
});
document.addEventListener('click', e => {
  if (e.target.closest('#llClear')) pickLandlord(null);
  const t = e.target.closest('#llTen button'); if (t) { RES.ten = t.dataset.ten; if (RES.onChange) RES.onChange('ten'); }
});
