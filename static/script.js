/* ---------- komunikasi ke backend Flask (app.py) ---------- */
async function api(url, body) {
  const opt = body ? { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) } : undefined;
  let res, data = {};
  try { res = await fetch(url, opt); } catch (e) { throw new Error('Cannot reach the server. Is app.py running?'); }
  try { data = await res.json(); } catch (e) {}
  if (!res.ok) throw new Error(data.error || 'Something went wrong. Please try again.');
  return data;
}

// script.js - alur halaman Veriscan (semua teks dari server ditampilkan via textContent agar aman dari XSS)
const $ = s => document.querySelector(s);
const state = { sim: false, picked: null, scenario: null, result: null, rating: 0 };

function go(id) {
  document.querySelectorAll('.screen').forEach(s => s.classList.toggle('active', s.id === id));
  toggleMenu(false);
  window.scrollTo(0, 0);
  const chip = $('#pageChip'), nm = state.sim ? 'Simulation' : 'Scenario';
  const label = { 's-input': 'Scenario', 's-sim-list': 'Scenario', 's-sim-q': 'Simulation', 's-result': nm, 's-receipt': nm }[id];
  chip.hidden = !label; if (label) chip.textContent = label;
  if (id === 's-input') $('#nowTime').textContent = new Date().toLocaleTimeString('en-US', { hour: 'numeric', minute: '2-digit' }).toLowerCase();
  if (id === 's-input') { $('#inputText').value = ''; $('#count').textContent = 0; $('#inputErr').textContent = ''; }
  if (id === 's-sim-list') loadScenarios();
}
function el(tag, text, cls) { const e = document.createElement(tag); if (text !== undefined) e.textContent = text; if (cls) e.className = cls; return e; }

/* ---------- menu hamburger ---------- */
function toggleMenu(open) {
  const m = $('#menu'); const willOpen = open === undefined ? m.hidden : open;
  m.hidden = !willOpen; $('#menuBtn').setAttribute('aria-expanded', willOpen);
}
$('#menuBtn').addEventListener('click', e => { e.stopPropagation(); toggleMenu(); });
document.addEventListener('click', e => { if (!e.target.closest('#menu')) toggleMenu(false); });
document.addEventListener('keydown', e => { if (e.key === 'Escape') { toggleMenu(false); closeModal(); } });
$('#menuFeedback').addEventListener('click', e => { e.preventDefault(); toggleMenu(false); openModal(); });

document.addEventListener('click', e => {
  const g = e.target.closest('[data-go]');
  if (!g) return;
  e.preventDefault();
  if (g.id !== 'btnStartSim') go(g.dataset.go);
  if (g.dataset.scroll) $('#' + g.dataset.scroll).scrollIntoView({ behavior: 'smooth' });
});

/* ---------- Scenario Input ---------- */
$('#inputText').addEventListener('input', e => $('#count').textContent = e.target.value.length);
$('#btnAnalyze').addEventListener('click', async () => {
  $('#inputErr').textContent = '';
  try {
    state.sim = false;
    state.result = await api('/api/analyze', { text: $('#inputText').value });
    renderResult();
  } catch (err) { $('#inputErr').textContent = err.message; }
});

/* ---------- Simulation Case ---------- */
async function loadScenarios() {
  const box = $('#scenarioList');
  try {
    const list = await api('/api/scenarios');
    box.replaceChildren();
    list.forEach((s, i) => {
      const lab = el('label', undefined, 'opt');
      const r = el('input'); r.type = 'radio'; r.name = 'sc'; r.value = s.id; r.checked = i === 0;
      const t = el('div'); t.append(el('b', `Scenario ${s.id} · ${s.title}`), el('small', s.teaser));
      lab.append(r, t); box.append(lab);
    });
  } catch (err) { box.replaceChildren(el('p', err.message, 'error')); }
}
$('#btnStartSim').addEventListener('click', async () => {
  const r = document.querySelector('input[name=sc]:checked');
  if (!r) return;
  try {
    state.scenario = await api('/api/scenarios/' + r.value);
    $('#simTitle').textContent = `Scenario ${state.scenario.id} - ${state.scenario.title}`;
    $('#simSender').textContent = state.scenario.sender;
    $('#simText').textContent = state.scenario.text;
    $('#simErr').textContent = '';
    go('s-sim-q');
  } catch (err) { alert(err.message); }
});
document.querySelectorAll('[data-answer]').forEach(b => b.addEventListener('click', async () => {
  try {
    state.sim = true;
    state.result = await api('/api/simulation/answer', { scenario_id: state.scenario.id, answer: b.dataset.answer });
    renderResult();
  } catch (err) { $('#simErr').textContent = err.message; }
}));

/* ---------- Hasil & struk ---------- */
function renderResult() {
  const r = state.result, sim = state.sim && r.sim;
  $('#rLabel').textContent = sim ? 'Your score is' : 'Risk score';
  $('#rNum').textContent = sim ? r.sim.user_score : r.score;
  const ok = sim && r.sim.user_score === 100;
  const LV = { high: 'This looks highly suspicious!', medium: 'This looks suspicious.', low: 'This looks mostly safe, stay alert.', none: 'No risk indicator found.' };
  $('#rBadge').textContent = sim ? (ok ? 'YOU\u2019RE A \u201CFRAUD FIGHTER\u201D!' : 'YOU\u2019RE \u201CEASILY HOOKED\u201D!') : LV[r.level];
  $('#rMax').hidden = sim;
  const g = $('#rGut'); g.hidden = !sim;
  g.textContent = ok ? 'Your gut feeling is spot on!' : 'Keep practising, you will spot it next time!';
  $('#rAdvice1').textContent = sim ? `${ok ? 'Nice, you got it right!' : 'Not quite.'}\nSystem risk score: ${r.score}/100 (${r.category}).` : r.advice.join('\n');
  $('#rCat').textContent = r.category.toUpperCase();
  const ul = $('#rInd'); ul.replaceChildren();
  if (!r.indicators.length) ul.append(el('li', 'No indicator found'));
  r.indicators.forEach(i => { const li = el('li', i.label); li.append(el('b', '+' + i.weight)); ul.append(li); });

  // struk
  $('#recDate').textContent = new Date().toLocaleDateString('en-GB');
  const items = $('#recItems'); items.replaceChildren();
  r.indicators.forEach(i => { const d = el('div', undefined, 'row'); d.append(el('span', i.label), el('span', '+' + i.weight)); items.append(d); });
  $('#recTotal').textContent = r.score; $('#recBar').style.width = r.score + '%';
  $('#recClsRow').hidden = !sim;
  if (sim) { $('#recClass').textContent = ok ? 'AWARE' : 'HOOKED'; $('#recFighter').textContent = `\u201C${r.sim.classification.toUpperCase()}\u201D`; }
  $('#recCap').textContent = r.level === 'none' ? 'NO RISK INDICATOR FOUND' : `LIKELY A ${r.category.toUpperCase()}-LEVEL SCAM`;
  const st = $('#recAdvice'); st.replaceChildren(); r.advice.forEach(a => st.append(el('li', a)));
  go('s-result');
}

/* ---------- Feedback ---------- */
function openModal() {
  state.rating = 0; $('#fbText').value = ''; $('#fbErr').textContent = '';
  document.querySelectorAll('#stars button').forEach(b => b.classList.remove('on'));
  const b = $('#btnFeedback'); b.textContent = 'Submit feedback'; b.disabled = false;
  $('#fbForm').hidden = false; $('#fbThanks').hidden = true;
  $('#modal').hidden = false;
}
function closeModal() { $('#modal').hidden = true; }
$('#btnFinish').addEventListener('click', openModal);
$('#rFinish').addEventListener('click', openModal);
$('#fbClose').addEventListener('click', () => { closeModal(); go('s-home'); });   // tombol silang: kembali ke HOME
$('#stars').addEventListener('click', e => {
  const b = e.target.closest('button'); if (!b) return;
  state.rating = +b.dataset.v;
  document.querySelectorAll('#stars button').forEach(x => x.classList.toggle('on', +x.dataset.v <= state.rating));
});
$('#btnFeedback').addEventListener('click', async () => {
  const btn = $('#btnFeedback');
  try {
    await api('/api/feedback', { rating: state.rating, comment: $('#fbText').value });
    $('#fbErr').textContent = '';
    $('#fbForm').hidden = true; $('#fbThanks').hidden = false;   // tampilkan layar Thank you
  } catch (err) { $('#fbErr').textContent = err.message; }
});