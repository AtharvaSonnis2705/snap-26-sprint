(() => {
'use strict';
// ---------------------------------------------------------------- utils
const $ = s => document.querySelector(s);
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const pad = n => String(n).padStart(2, '0');
const dstr = (d = new Date()) => `${d.getFullYear()}-${pad(d.getMonth()+1)}-${pad(d.getDate())}`;
const addDays = (s, n) => { const [y,m,d] = s.split('-').map(Number); return dstr(new Date(y, m-1, d+n)); };
const fmt = s => { s = Math.max(0, Math.round(s)); return `${pad(Math.floor(s/60))}:${pad(s%60)}`; };
const rid = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 6);
const shuffle = a => { a = a.slice(); for (let i = a.length-1; i > 0; i--) { const j = Math.floor(Math.random()*(i+1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
const L4 = 'ABCD';
const SECS = ['GE','LR','QA','EMV'];
const SECN = {GE:'General English', LR:'Logical Reasoning', QA:'Quant, DI & DS', EMV:'Ethics & Values'};
const PLANSEC = {EMV:6, GE:7, LR:22, QA:22};
const EXAM = new Date(2026, 11, 26);
const LS = {
  get(k, d) { try { const v = localStorage.getItem('s26.'+k); return v == null ? d : JSON.parse(v); } catch { return d; } },
  set(k, v) { try { localStorage.setItem('s26.'+k, JSON.stringify(v)); return true; } catch { return false; } },
  del(k) { try { localStorage.removeItem('s26.'+k); } catch {} }
};

// Daily difficulty ladder: the n-th full mock of the day is level n (capped at 4)
const LEVELS = {
  1: { name: 'Medium', mix: 'Real SNAP 2026 level: about 30% easy (E), 55% medium (M), 15% hard (H). Each question solvable in 30-75 seconds.' },
  2: { name: 'Hard', mix: 'Upper SNAP level: about 10% easy, 50% medium, 40% hard. Quant needs two steps; critical-reasoning options sit closer together; grammar blanks test subtler rules.' },
  3: { name: 'Harder', mix: "SNAP's toughest level: no easy items, 35% medium, 65% hard. Multi-step arithmetic that combines two concepts (TSD + ratio, faulty balance + discount, CI + growth), P&C/probability with a twist, syllogisms with three statements, series with two interleaved patterns, critical reasoning with two very close options, grammar with confusable words and tense sequence, ethics dilemmas where two options sound ethical but only one uses the proper channel." },
  4: { name: 'Hardest', mix: 'Above SNAP (CAT-lite): no easy items, 20% medium, 80% hard. Two-to-three-concept quant (work + wages, CI + instalments, mixtures + replacement, quadratic word problems), data sufficiency where combining is a trap, inference/assumption questions with very close distractors, 4-person binary logic, idioms and figures of speech that are easily confused. Still solvable in under 2.5 minutes each; numbers stay calculator-free.' }
};
const lvName = l => LEVELS[l]?.name || 'Starter';

// SNAP 2026 Test 1 topic mix used for AI mocks
const SPEC = {
  GE: [['Prepositions',1],['Articles',1],['Tenses',1],['Conjunctions',1],['Subject-Verb Agreement',1],['Adverbs',1],['Idioms',1],['Contextual Vocabulary',1],['Figures of Speech',1],['Active & Passive Voice',1]],
  LR: [['Critical Reasoning',6],['Course of Action',2],['Cause & Effect',2],['Syllogism',2],['Series',2],['Blood Relations',1],['Analogy',1],['Binary Logic',1],['Calendar',1],['Clocks',1],['Direction Sense',1]],
  QA: [['Percentages',1],['Profit & Loss (Faulty Balance)',2],['Time & Work',2],['Time, Speed & Distance',2],['Simple & Compound Interest',1],['Ratio & Mixtures',1],['Quadratic Equations',2],['Mensuration',2],['Number System',2],['Logarithms',1],['Permutation & Combination',1],['Probability',1],['Venn Diagrams',1],['Data Interpretation',1]],
  EMV: [['Choice of Action',9],['Conflict of Interest',1]]
};
const FORMATS = `Fixed option formats (use exactly, in this order, when the chapter needs them):
- Syllogism / Course of Action conclusions: ["Only I follows","Only II follows","Both I and II follow","Neither I nor II follows"] (Syllogism may use "Either I or II follows" in place of "Both" for complementary pairs)
- Cause & Effect: ["I is the cause and II is its effect","II is the cause and I is its effect","I and II are independent causes","I and II are effects of a common cause"]
- Data Sufficiency: ["Statement I alone is sufficient","Statement II alone is sufficient","Both statements together are needed","Neither is sufficient even together"]
- Statement-Assumption: ["Only I is implicit","Only II is implicit","Both I and II are implicit","Neither I nor II is implicit"]`;
const PCT = [[36,75],[45,95],[47,97],[48.25,98],[49.5,99]];
const pctl = n => { if (n < 36) return 'below ~75th'; if (n >= 49.5) return '~99th';
  for (let i = 0; i < PCT.length-1; i++) { const [a,p] = PCT[i], [b,q] = PCT[i+1]; if (n >= a && n < b) return '~' + Math.round(p + (q-p)*(n-a)/(b-a)) + 'th'; } return ''; };

const LADDER = [1,2,3,4].map(l => ['full', `Full mock ${l} · ${LEVELS[l].name}`]);
const PLAN = [['2026-12-17',[['full','Diagnostic full mock'],['rev','Analyse it: review every wrong and slow question']]]];
for (const d of ['2026-12-18','2026-12-19','2026-12-20']) PLAN.push([d,[LADDER[0],LADDER[1],['ch','Chapter mock: weakest chapter'],['ch','Chapter mock: 2nd weakest chapter']]]);
for (const d of ['2026-12-21','2026-12-22','2026-12-23','2026-12-24']) PLAN.push([d,[LADDER[0],LADDER[1],LADDER[2],LADDER[3]]]);
PLAN.push(['2026-12-25',[['full','Full mock 1 · Medium at 2:00 PM'],['full','Full mock 2 · Hard at 4:30 PM'],['rev','Formula flash list + mistake notebook. Sleep by 11.']]]);
PLAN.push(['2026-12-26',[['rev','Flash list + 10 warm-up questions'],['rev','SNAP Test 3 — best of luck']]]);

// ---------------------------------------------------------------- state
const S = {
  view: 'boot', bank: [], byId: new Map(), lib: [], db: null, uid: null, remote: false, sample: null, downloads: null,
  pid: LS.get('pid', null), pname: '', profiles: [], ready: false,
  attempts: [], mistakes: {}, mocks: [], board: [], live: null, last: null, reviewQs: null, filter: 'all', libSec: 'all', chLevel: 2,
  sect: null, sectSec: 'QA', gen: { state: 'idle', msg: '', pct: 0 }, aiOk: LS.get('aiok', false), modal: null, chat: {}, loading: null
};
const ticksKey = () => 'ticks.' + S.pid, liveKey = () => 'live.' + S.pid;

// ---------------------------------------------------------------- storage
// private: data/users/<uid>/p-<pid>/<collection>/<doc> in db, else this browser's localStorage
// shared:  pool/<mock>, poolq/<mock-k>, board/<uid>: readable by everyone the page is shared with
const withTimeout = (p, ms = 10000) => Promise.race([p, new Promise((_, r) => setTimeout(() => r(new Error('timeout')), ms))]);
const ppath = (c, id) => `data/users/${S.uid}/p-${S.pid}/${c}${id ? '/' + id : ''}`;
const lkey = c => `c.${S.pid}.${c}`;
function goLocal(e) { if (S.remote) { console.warn('db write refused; saving in this browser instead', e); S.remote = false; } }
const store = {
  async list(c) {
    if (S.remote) { try { const s = await withTimeout(S.db.collection(ppath(c)).get()); return s.docs.map(d => d.data()); } catch (e) { console.warn('db list', c, e); } }
    return Object.values(LS.get(lkey(c), {}));
  },
  async get(c, id) {
    if (S.remote) { try { const s = await withTimeout(S.db.doc(ppath(c, id)).get()); if (s.exists) return s.data(); } catch (e) { console.warn('db get', e); } }
    return LS.get(lkey(c), {})[id] ?? null;
  },
  async put(c, id, v) {
    v = { ...v, id };
    if (S.remote) { try { await S.db.doc(ppath(c, id)).set(v); return; } catch (e) { goLocal(e); } }
    const m = LS.get(lkey(c), {}); m[id] = v; LS.set(lkey(c), m);
  }
};
const shared = {
  async list(c) { if (!S.db) return []; try { const s = await withTimeout(S.db.collection(c).get()); return s.docs.map(d => ({ ...d.data(), id: d.id })); } catch (e) { console.warn('shared list', c, e); return []; } },
  async get(c, id) { if (!S.db) return null; try { const s = await withTimeout(S.db.doc(`${c}/${id}`).get()); return s.exists ? s.data() : null; } catch { return null; } },
  async put(c, id, v) { if (!S.remote) return false; try { await S.db.doc(`${c}/${id}`).set(v); return true; } catch (e) { console.warn('shared put', c, e); return false; } }
};

// ---------------------------------------------------------------- analytics
function seenIds() { const s = new Set(); for (const a of S.attempts) for (const x of a.ans) s.add(x.qid); return s; }
function chStats() {
  const m = {};
  for (const a of S.attempts) for (const x of a.ans) {
    const s = m[x.ch] ??= { ch: x.ch, sec: x.sec, n: 0, c: 0, w: 0, s: 0, slow: 0, time: 0 };
    s.n++; s.time += x.time || 0;
    if (x.c == null) s.s++; else if (x.c === x.a) s.c++; else s.w++;
    if ((x.time || 0) > 1.5 * (x.t || 60)) s.slow++;
  }
  return m;
}
function weakChapters() {
  return Object.values(chStats()).filter(s => s.n >= 2)
    .map(s => ({ ...s, bad: (s.w + 0.5*s.slow + 0.25*s.s) / s.n }))
    .filter(s => s.bad > 0).sort((a, b) => b.bad - a.bad).slice(0, 5);
}
const libFor = ch => S.lib.find(l => l.chs.includes(ch));
function score(ans) {
  const by = {}; let C = 0, W = 0, K = 0;
  for (const x of ans) {
    const s = by[x.sec] ??= { c: 0, w: 0, s: 0, n: 0, time: 0 };
    s.n++; s.time += x.time || 0;
    if (x.c == null) { s.s++; K++; } else if (x.c === x.a) { s.c++; C++; } else { s.w++; W++; }
  }
  for (const s of Object.values(by)) s.net = s.c - 0.25*s.w;
  return { c: C, w: W, s: K, n: ans.length, net: C - 0.25*W, by };
}
const dueList = () => Object.values(S.mistakes).filter(m => !m.done && m.due <= dstr()).sort((a, b) => a.due.localeCompare(b.due));
const fullToday = () => S.attempts.filter(a => a.type === 'full' && a.date === dstr() && a.mockId !== 'bank-A').length;
const nextLevel = () => Math.min(4, fullToday() + 1);
const taken = () => new Set(S.attempts.map(a => a.mockId).filter(Boolean));
const readyFor = l => S.mocks.filter(m => m.status === 'ready' && m.level === l && !taken().has(m.id)).sort((a, b) => a.created - b.created);

// ---------------------------------------------------------------- AI engine
const okQ = x => x && typeof x.q === 'string' && x.q.length > 8 && Array.isArray(x.o) && x.o.length === 4 &&
  x.o.every(o => typeof o === 'string' && o.trim()) && new Set(x.o.map(o => o.trim().toLowerCase())).size === 4 &&
  Number.isInteger(x.a) && x.a >= 0 && x.a < 4 && Array.isArray(x.h) && x.h.length >= 3;
const fixedFormat = o => o.some(t => /^(Only I|Only II|Both I|Neither I|Either I|I is the|II is the|I and II|Statement I)/.test(t));
function normalize(x, sec, id) {
  let o = x.o.map(String), a = x.a;
  if (!fixedFormat(o)) { const c = o[a]; o = shuffle(o); a = o.indexOf(c); }
  return { id, sec, ch: String(x.ch || ''), diff: ['E','M','H'].includes(x.diff) ? x.diff : 'M',
    t: Math.min(180, Math.max(20, Number(x.t) || (sec === 'QA' ? 60 : sec === 'LR' ? 50 : 30))),
    q: String(x.q), o, a, h: x.h.slice(0, 3).map(String), trick: String(x.trick || ''), trap: String(x.trap || ''), ai: 1 };
}
function examplesFor(sec) { return shuffle(S.bank.filter(q => q.sec === sec)).slice(0, 2).map(({ ch, diff, t, q, o, a, h, trick, trap }) => ({ ch, diff, t, q, o, a, h, trick, trap })); }
function genPrompt(sec, spec, avoid, level) {
  const n = spec.reduce((k, [, c]) => k + c, 0);
  return `You are a senior SNAP exam paper-setter (Symbiosis SNAP 2026 pattern: 60 questions in 60 minutes, +1/-0.25, 4 options).
Write ${n} NEW, original multiple-choice questions for the section "${SECN[sec]}".
Chapters and exact counts: ${spec.map(([c, k]) => `${c} x${k}`).join('; ')}.
DIFFICULTY — level ${level} of 4 ("${LEVELS[level].name}"): ${LEVELS[level].mix}
${sec === 'GE' ? 'Most items should be fill-in-the-blank sentences with one blank (___), as in SNAP 2026.' : ''}${sec === 'EMV' ? 'Write realistic everyday/workplace/academic dilemmas (bribes vs lawful fees, gifts, copyright, confidentiality, academic integrity, harassment, honesty). Exactly one option must be lawful, honest, transparent, through proper channels and proportionate; the others should be tempting but dishonest, extreme or passive.' : ''}
Rules:
- exactly 4 distinct, plausible options; exactly ONE correct; never "None of these"/"All of these"
- clean numbers, no calculator needed; work out every answer carefully and double-check it before writing
- "a" is the 0-based index of the correct option
- "h" = 3 hints: [nudge: what to notice, without giving the answer; method: the shortcut to apply, no final value; solution: short worked steps ending in the answer]
- "trick" = one-line fastest method; "trap" = the most tempting wrong option and why
- "t" = realistic target seconds for a strong student at this level (GE/EMV 25-45, LR 35-100, QA 40-150)
- "ch" must be one of the chapter names given above
${FORMATS}
${avoid.length ? 'Do not repeat these existing questions: ' + avoid.join(' | ') : ''}
Format examples (for format only; the difficulty must follow the level above, not these): ${JSON.stringify(examplesFor(sec))}
Return ONLY JSON: {"items":[{"ch":"","diff":"M","t":45,"q":"","o":["","","",""],"a":0,"h":["","",""],"trick":"","trap":""}]}`;
}
const verifyPrompt = items => `Solve each multiple-choice question independently and carefully (work it out; do not guess). For each, return the 0-based index of the single correct option and your confidence ("high", "medium" or "low"). If a question is ambiguous, has no correct option or has more than one, return answer -1.
Questions: ${JSON.stringify(items.map((x, i) => ({ i, q: x.q, o: x.o })))}
Return ONLY JSON: {"answers":[{"i":0,"answer":0,"confidence":"high"}]}`;
const getItems = v => Array.isArray(v) ? v : Array.isArray(v?.items) ? v.items : [];

async function callJSON(prompt, opts) {
  try { const v = await S.sample.json(prompt, opts); S.aiOk = true; LS.set('aiok', true); return v; }
  catch (e) { const code = e?.code || 'error'; if (code === 'not_granted') { S.aiOk = false; LS.set('aiok', false); } throw Object.assign(new Error(e?.message || code), { code }); }
}
function chunkSpec(spec) {
  const chunks = []; let cur = [];
  for (const [c, k] of spec) for (let i = 0; i < k; i++) { cur.push(c); if (cur.length === 10) { chunks.push(cur); cur = []; } }
  if (cur.length) chunks.push(cur);
  return chunks.map(ch => Object.entries(ch.reduce((m, c) => (m[c] = (m[c] || 0) + 1, m), {})));
}
// generate + verify one section; one top-up round for questions the checker dropped
async function genSection(sec, spec, idBase, level, onStep) {
  const avoid = S.bank.filter(q => q.sec === sec).slice(0, 8).map(q => q.q.split(' ').slice(0, 7).join(' '));
  const out = []; let n = 0;
  const run = async sp => {
    onStep(`Writing ${SECN[sec]} questions (${lvName(level)})…`);
    const raw = getItems(await callJSON(genPrompt(sec, sp, avoid, level), { modelTier: level >= 3 ? 'complex' : 'default' })).filter(okQ);
    const items = raw.map(x => normalize(x, sec, `${idBase}-${sec}-${n++}`));
    if (!items.length) return;
    onStep(`Double-checking ${SECN[sec]} answers…`);
    let ver = [];
    try { ver = (await callJSON(verifyPrompt(items), { modelTier: 'complex' }))?.answers ?? []; } catch (e) { if (e.code === 'rate_limited') throw e; }
    const vm = new Map((Array.isArray(ver) ? ver : []).map(v => [Number(v.i), v]));
    for (const [i, x] of items.entries()) { const v = vm.get(i); if (v && Number(v.answer) === x.a && v.confidence !== 'low') out.push(x); }
  };
  for (const sp of chunkSpec(spec)) await run(sp);
  const want = spec.reduce((k, [, c]) => k + c, 0);
  if (out.length < want) {
    const have = out.reduce((m, x) => (m[x.ch] = (m[x.ch] || 0) + 1, m), {});
    const short = []; let left = want - out.length;
    for (const [c, k] of spec) { const miss = Math.max(0, k - (have[c] || 0)); if (miss && left > 0) { const t = Math.min(miss, left); short.push([c, t]); left -= t; } }
    if (short.length) { try { await run(short); } catch (e) { if (e.code === 'rate_limited') throw e; } }
  }
  return out;
}
function fillFromBank(sec, spec, items) {
  const want = spec.reduce((k, [, c]) => k + c, 0), seen = seenIds(), have = new Set(items.map(x => x.id));
  const res = items.slice(0, want);
  const pool = S.bank.filter(q => q.sec === sec && !have.has(q.id));
  const r = new Map(pool.map(q => [q.id, (seen.has(q.id) ? 2 : 0) + (spec.some(([c]) => c === q.ch) ? 0 : 1) + Math.random()*0.5]));
  for (const q of pool.sort((a, b) => r.get(a.id) - r.get(b.id))) { if (res.length >= want) break; res.push(q); }
  return res;
}
function weightedSpec(sec) {
  const spec = SPEC[sec].map(([c, k]) => [c, k]);
  const weak = weakChapters().filter(w => w.sec === sec).slice(0, 2);
  for (const w of weak) {
    const i = spec.findIndex(([c]) => c === w.ch), j = spec.reduce((b, [c, k], idx) => (k > 1 && !weak.some(x => x.ch === c) && (b < 0 || k > spec[b][1]) ? idx : b), -1);
    if (i >= 0 && j >= 0) { spec[i][1]++; spec[j][1]--; }
  }
  return spec;
}
function setGen(msg, pct) {
  S.gen.msg = msg; if (pct != null) S.gen.pct = pct;
  for (const id of ['#genmsg', '#loadmsg']) { const el = $(id); if (el) el.textContent = msg; }
  for (const id of ['#genbar', '#loadbar']) { const el = $(id); if (el) el.style.width = S.gen.pct + '%'; }
}
async function genMock(level) {
  if (!S.sample) throw new Error('AI is not available in this view');
  if (S.gen.state === 'running') return S.gen.p;
  const id = 'ai-' + rid(); S.gen = { state: 'running', msg: `Starting a ${lvName(level)} mock…`, pct: 2, level };
  S.gen.p = (async () => {
    let done = 0; const bump = m => setGen(m, Math.min(95, 5 + (done / 4) * 90));
    try {
      const parts = await Promise.all(SECS.map(async sec => {
        const spec = weightedSpec(sec); let items = [];
        try { items = await genSection(sec, spec, id, level, bump); } catch (e) { if (e.code === 'not_granted') throw e; console.warn('gen', sec, e); }
        done++; bump(`${done} of 4 sections ready…`);
        return fillFromBank(sec, spec, items);
      }));
      const qs = parts.flat(), aiN = qs.filter(q => q.ai).length;
      if (aiN < 20) throw Object.assign(new Error('too few questions passed the answer check'), { code: aiN ? 'thin' : 'empty' });
      const chunks = []; for (let i = 0; i < qs.length; i += 15) chunks.push(qs.slice(i, i + 15));
      const meta = { status: 'ready', created: Date.now(), n: qs.length, ai: aiN, k: chunks.length, level, by: S.pname };
      let src = 'pool';
      for (const [k, items] of chunks.entries()) if (!(await shared.put('poolq', `${id}-${k}`, { mock: id, items }))) { src = 'own'; break; }
      if (src === 'pool' && !(await shared.put('pool', id, meta))) src = 'own';
      if (src === 'own') { for (const [k, items] of chunks.entries()) await store.put('mockq', `${id}-${k}`, { mock: id, items }); await store.put('mocks', id, meta); }
      S.mocks.push({ ...meta, id, src });
      S.gen = { state: 'ready', msg: `${lvName(level)} mock ready: ${aiN} fresh AI questions${aiN < qs.length ? ` + ${qs.length - aiN} from the bank` : ''}.`, pct: 100 };
      return id;
    } catch (e) {
      S.gen = { state: 'error', msg: e.code === 'rate_limited' ? 'Claude is busy or your Claude usage limit is reached. Try again later; the bank and the shared pool still work.' : e.code === 'not_granted' ? 'AI is switched off for this page.' : 'Could not generate a mock (' + (e.message || 'error') + ').', pct: 0 };
      throw e;
    } finally { if (S.view === 'today') render(); }
  })();
  if (S.view === 'today') render();
  return S.gen.p;
}
async function stockDay() {
  for (const l of [1, 2, 3, 4]) { if (readyFor(l).length) continue; try { await genMock(l); } catch { break; } }
}
async function loadMockQs(id) {
  const m = S.mocks.find(x => x.id === id); const out = [];
  for (let k = 0; k < (m?.k || 4); k++) { const d = m?.src === 'own' ? await store.get('mockq', `${id}-${k}`) : await shared.get('poolq', `${id}-${k}`); if (Array.isArray(d?.items)) out.push(...d.items.filter(okQ)); }
  return out;
}
function prefetch(level) {
  if (!S.sample || !S.aiOk || S.gen.state === 'running' || readyFor(level).length) return;
  genMock(level).catch(() => {});
}

// ---------------------------------------------------------------- live test engine
function bankSet(set) { const qs = S.bank.filter(q => q.set === set); return SECS.flatMap(s => qs.filter(q => q.sec === s)); }
function begin(qs, type, mode, title, mockId, level, mins = 60) {
  const now = Date.now();
  S.live = { id: 'att-' + rid(), type, mode, title, mockId: mockId || null, level: level || 0, qs,
    ans: qs.map(() => ({ c: null, m: false, v: false, t: 0, n: 0, h: 0, chk: false })),
    cur: 0, start: now, end: mode === 'exam' ? now + mins * 60 * 1000 : null, mins, qStart: now, order: [qs[0]?.sec] };
  S.live.ans[0].v = true; S.live.ans[0].n = 1;
  S.view = 'exam'; S.modal = null; saveLive(); render();
  if (type === 'full') prefetch(Math.min(4, (level || 0) + 1));
}
function saveLive() { if (S.live && S.pid) LS.set(liveKey(), S.live); }
function account() { const L = S.live, now = Date.now(); L.ans[L.cur].t += (now - L.qStart) / 1000; L.qStart = now; }
function go(i) {
  const L = S.live; if (!L || i < 0 || i >= L.qs.length) return;
  account(); L.cur = i; const a = L.ans[i]; a.v = true; a.n++;
  const s = L.qs[i].sec; if (L.order[L.order.length - 1] !== s) L.order.push(s);
  saveLive(); render();
}
async function finish() {
  const L = S.live; if (!L) return; account();
  const ans = L.qs.map((q, i) => { const a = L.ans[i]; return { qid: q.id, sec: q.sec, ch: q.ch, t: q.t, a: q.a, c: a.c, time: Math.round(a.t), n: a.n, h: a.h, m: a.m }; });
  const att = { type: L.type, mode: L.mode, title: L.title, mockId: L.mockId, level: L.level || 0, date: dstr(new Date(L.start)), start: L.start, end: Date.now(), order: L.order, sum: score(ans), ans, id: L.id, ...(L.type === 'sec' ? { mins: L.mins || 22 } : {}) };
  S.attempts.push(att); S.last = att; S.reviewQs = new Map(L.qs.map(q => [q.id, q]));
  S.live = null; LS.del(liveKey()); S.view = 'results'; S.modal = null; render();
  await store.put('att', att.id, att);
  const extra = L.type === 'sec' ? [] : L.qs.filter(q => !S.byId.has(q.id));
  for (let k = 0; k * 15 < extra.length; k++) await store.put('attq', `${att.id}-${k}`, { att: att.id, items: extra.slice(k * 15, k * 15 + 15) });
  const today = dstr();
  for (const [i, q] of L.qs.entries()) {
    const a = L.ans[i]; if (a.c == null) continue;
    const wrong = a.c !== q.a, slow = a.t > 1.5 * q.t || a.h >= 2, prev = S.mistakes[q.id];
    let m = null;
    if (wrong || slow) m = { q, wrong: (prev?.wrong || 0) + (wrong ? 1 : 0), slow: (prev?.slow || 0) + (slow ? 1 : 0), stage: 0, due: addDays(today, 1), last: today, done: false };
    else if (prev && !prev.done) m = { ...prev, stage: prev.stage + 1, due: addDays(today, 3), last: today, done: prev.stage + 1 >= 2 };
    if (m) { S.mistakes[q.id] = { ...m, id: q.id }; await store.put('mistakes', q.id, m); }
  }
  if (att.type === 'full' || att.type === 'sec') { await publishBoard(); if (S.view === 'results') render(); }
}
async function startFull() {
  const fulls = S.attempts.filter(a => a.type === 'full');
  if (!fulls.length) return begin(bankSet('A'), 'full', 'exam', 'Diagnostic mock (starter set A)', 'bank-A', 0);
  const level = nextLevel(), title = `Full mock · ${lvName(level)} (level ${level} of 4)`;
  for (const ready of readyFor(level)) { const qs = await loadMockQs(ready.id); if (qs.length >= 50) return begin(qs, 'full', 'exam', title, ready.id, level); }
  if (S.sample) {
    S.view = 'loading'; S.loading = { title: `Building a ${lvName(level)} full mock`, note: 'This takes 3–6 minutes. Next time it will be ready: the next, harder mock is prepared while you take this one.' }; render();
    try { const id = await genMock(level); if (S.view !== 'loading') return; const qs = await loadMockQs(id); return begin(qs, 'full', 'exam', title, id, level); }
    catch { if (S.view === 'loading') { S.view = 'today'; render(); } return; }
  }
  if (!taken().has('bank-B')) return begin(bankSet('B'), 'full', 'exam', 'Full mock (starter set B — easier than your level)', 'bank-B', 0);
  const mix = SECS.flatMap(s => fillFromBank(s, SPEC[s], []));
  begin(mix, 'full', 'exam', 'Mixed bank mock (repeats — no fresh mock available)', 'bank-mix-' + rid(), 0);
}
async function startChapter(libId, n = 15) {
  const lib = S.lib.find(l => l.id === libId); if (!lib) return;
  const level = S.chLevel;
  const due = dueList().filter(m => lib.chs.includes(m.q.ch)).slice(0, 5).map(m => m.q);
  const seen = seenIds(), have = new Set(due.map(q => q.id));
  const bank = shuffle(S.bank.filter(q => lib.chs.includes(q.ch) && !have.has(q.id))).sort((a, b) => seen.has(a.id) - seen.has(b.id));
  let qs = [...due, ...(S.sample ? [] : bank.filter(q => !seen.has(q.id)))].slice(0, n);
  if (qs.length < n && S.sample) {
    S.view = 'loading'; S.loading = { title: `Building a ${n}-question ${lib.name} test (${lvName(level)})`, note: 'Claude writes the questions, then solves each one again blind. Any question where the two answers disagree is dropped.' }; S.gen.pct = 10; render();
    const need = n - qs.length, spec = lib.chs.map((c, i) => [c, Math.floor(need / lib.chs.length) + (i < need % lib.chs.length ? 1 : 0)]).filter(([, k]) => k > 0);
    try { const items = await genSection(lib.sec, spec, 'ch-' + rid(), level, m => setGen(m, Math.min(90, S.gen.pct + 15))); qs.push(...items); }
    catch (e) { console.warn(e); }
    if (S.view !== 'loading') return;
  }
  if (qs.length < n) qs.push(...bank.filter(q => !qs.includes(q)).slice(0, n - qs.length));
  if (!qs.length) { S.view = 'library'; render(); return; }
  begin(qs.slice(0, n), 'ch', 'practice', `${lib.name} · chapter test · ${lvName(level)}`, null, level);
}
function startRetry() {
  const qs = dueList().slice(0, 20).map(m => m.q);
  if (qs.length) begin(qs, 'ch', 'practice', 'Retry queue · mistakes due today', null, 0);
}

// ---------------------------------------------------------------- scoreboard
async function publishBoard() {
  if (!S.remote || !S.uid) return;
  const fulls = S.attempts.filter(a => a.type === 'full').sort((a, b) => a.start - b.start)
    .map(a => ({ m: a.mockId, d: a.date, l: a.level || 0, net: a.sum.net, c: a.sum.c, w: a.sum.w }));
  const cur = (await shared.get('board', S.uid)) || { people: {} };
  const people = { ...(cur.people || {}) }; people[S.pid] = { name: S.pname, mocks: fulls, sec: secBoard(), at: Date.now() };
  if (await shared.put('board', S.uid, { people })) await loadBoard();
}
async function loadBoard() {
  const docs = await shared.list('board');
  S.board = docs.flatMap(d => Object.entries(d.people || {}).map(([pid, p]) => ({ key: d.id + ':' + pid, me: d.id === S.uid && pid === S.pid, name: String(p?.name || 'Someone'),
    mocks: (Array.isArray(p?.mocks) ? p.mocks : []).filter(m => m && typeof m.net === 'number'),
    sec: (Array.isArray(p?.sec) ? p.sec : []).filter(m => m && typeof m.m === 'string' && typeof m.net === 'number') })));
}


// ---------------------------------------------------------------- Quant & LR sectionals (fixed set, 20 questions, 22 minutes)
let sectLoading = null;
function loadSect() {
  if (S.sect) return Promise.resolve(true);
  return sectLoading ??= fetch('sectionals.json').then(r => r.json()).then(d => { S.sect = Array.isArray(d) ? d.map(m => ({ ...m, qs: (m.qs || []).filter(okQ) })) : []; return true; })
    .catch(e => { console.warn('sectionals', e); sectLoading = null; return false; });
}
const secTries = id => S.attempts.filter(a => a.type === 'sec' && a.mockId === 'sec-' + id).sort((a, b) => a.start - b.start);
function secBoard() {
  const by = {}; for (const a of S.attempts.filter(x => x.type === 'sec').sort((a, b) => a.start - b.start)) (by[a.mockId] ??= []).push(a);
  return Object.entries(by).map(([m, l]) => ({ m: m.replace(/^sec-/, ''), net: l[0].sum.net, best: Math.max(...l.map(a => a.sum.net)), n: l.length, d: l[0].date }));
}
async function startSect(id) {
  if (!(await loadSect())) return;
  const m = S.sect.find(x => x.id === id); if (!m || m.qs.length < 20) return;
  const n = secTries(id).length;
  begin(m.qs.slice(), 'sec', 'exam', `${m.title} · ${m.level}${n ? ` · retake ${n}` : ''}`, 'sec-' + id, 0, m.mins || 22);
}
function secResultNote(a) {
  const s = a.sum, mins = Math.round((a.end - a.start) / 60000), tries = secTries(a.mockId.replace(/^sec-/, ''));
  const first = tries[0], isFirst = first?.id === a.id;
  const band = s.net >= 15 ? 'On track for 95+ in this section (the plan needs about 15 here).' : s.net >= 12 ? 'Close: the plan needs about 15 net in this section. Cut wrong answers first.' : 'Below the section target of about 15 net. Review the wrong ones, then drill those chapters.';
  return `<p class="note">${band} You used ${mins} of ${a.mins || 22} minutes.${isFirst ? '' : ` First attempt at this paper: <b>${first.sum.net.toFixed(2)}</b> (retakes repeat the same questions, so the first score is the honest one).`}</p>`;
}
function viewSectionals() {
  if (!S.sect) return `${nav()}<section class="band"><div class="wrap load"><h1>Quant & LR sectionals</h1><p class="muted">Loading the 30 papers…</p></div></section>`;
  const sec = S.sectSec, list = S.sect.filter(m => m.sec === sec);
  const others = S.board.filter(p => !p.me);
  const f = v => v == null ? '—' : v.toFixed(2);
  const done = list.filter(m => secTries(m.id).length).length, next = list.find(m => !secTries(m.id).length);
  const firsts = list.map(m => secTries(m.id)[0]).filter(Boolean).map(a => a.sum.net), avg = firsts.length ? firsts.reduce((a, b) => a + b, 0) / firsts.length : null;
  const chips = [['QA', 'Quant (15)'], ['LR', 'Logical Reasoning (15)']].map(([k, t]) => `<button class="chip ${sec === k ? 'on' : ''}" data-act="sectsec" data-f="${k}">${t}</button>`).join('');
  const rows = list.map(m => {
    const t = secTries(m.id), first = t[0], best = t.length ? Math.max(...t.map(a => a.sum.net)) : null, last = t[t.length - 1];
    const riv = others.map(p => { const e = p.sec.find(x => x.m === m.id); return e ? `${esc(p.name)} ${e.net.toFixed(2)}` : ''; }).filter(Boolean).join(' · ');
    return `<tr${next === m ? ' style="font-weight:800"' : ''}><td>${m.n}</td><td>${esc(m.level)}</td><td>${first ? `<b>${f(first.sum.net)}</b>/20${t.length > 1 ? ` <span class="small muted">(best ${f(best)}, ${t.length} tries)</span>` : ''}` : '<span class="muted">Not taken</span>'}</td><td class="small">${riv || '<span class="muted">—</span>'}</td>
      <td><div class="row" style="gap:6px;margin:0">${t.length ? `<button class="btn sm" data-act="open" data-id="${esc(last.id)}">Results</button><button class="btn sm" data-act="sect" data-id="${esc(m.id)}">Retake</button>` : `<button class="btn sm ${next === m ? 'red' : 'ink'}" data-act="sect" data-id="${esc(m.id)}">Start</button>`}</div></td></tr>`;
  }).join('');
  return `${nav()}<section class="band"><div class="wrap hero">
    <div class="big">${done}<small>of 15 ${sec === 'QA' ? 'Quant' : 'LR'} papers done</small></div>
    <div><h1>Quant & LR sectionals</h1>
      <p class="muted">30 fixed papers, 20 questions each, <b>22 minutes</b>, +1 / −0.25, no hints: the same time the exam plan gives each section. Papers 1–5 are real SNAP level, 6–10 upper SNAP level, 11–15 SNAP's toughest. Every answer was checked by a script. Both of you get the identical paper, so scores compare directly.</p>
      <p>${avg == null ? 'Section target: about <b>15 net</b> in 22 minutes (that is the 95th-percentile plan).' : `Average first-attempt score: <b>${avg.toFixed(2)}</b>/20 · target about <b>15</b>.`}</p>
      <div class="row">${next ? `<button class="btn red" data-act="sect" data-id="${esc(next.id)}">Start ${esc(next.title)}</button>` : '<span class="small"><b>All 15 done.</b> Retake the ones you scored lowest on.</span>'}</div>
    </div></div></section>
  <section class="band"><div class="wrap"><div class="chips" style="margin-bottom:16px">${chips}</div>
    <div class="scroll"><table class="hist"><thead><tr><th>#</th><th>Level</th><th>Your score</th><th>Others</th><th></th></tr></thead><tbody>${rows}</tbody></table></div>
    <p class="small muted" style="margin-top:12px">Your score is your first attempt. Wrong and slow answers go to your mistake notebook, and full solutions, tricks and traps are in the review after each paper.${S.db && !S.remote ? ' Scores from this view are saved in this browser only, so others do not see them.' : ''}</p></div></section>`;
}

// ---------------------------------------------------------------- views
const NAV = [['today','Today'],['sectionals','Quant & LR sectionals'],['library','Chapters & videos'],['mistakes','Mistake notebook'],['strategy','Exam strategy']];
const nav = () => `<nav class="top"><span class="brand">SNAP 26 Sprint</span>${NAV.map(([h, t]) => `<a href="#${h}" class="${S.view === h ? 'on' : ''}">${t}</a>`).join('')}${S.pid ? `<button class="who" data-act="who" title="Switch person">${esc(S.pname)} ▾</button>` : ''}</nav>`;
function daysLeft() { const t = new Date(); t.setHours(0,0,0,0); return Math.round((EXAM - t) / 864e5); }
function slotsFor(day) {
  const p = PLAN.find(([d]) => d === day); if (!p) return [];
  const ticks = LS.get(ticksKey(), {});
  const done = { full: S.attempts.filter(a => a.date === day && a.type === 'full').length, ch: S.attempts.filter(a => a.date === day && a.type === 'ch').length };
  return p[1].map(([k, label], i) => { const ok = k === 'rev' ? !!ticks[day + i] : done[k]-- > 0; return { k, label, ok, i }; });
}
function dayTitle(d, short) {
  const [y, m, dd] = d.split('-').map(Number), dt = new Date(y, m - 1, dd);
  const w = dt.toLocaleDateString('en-IN', { weekday: short ? 'short' : 'long', day: 'numeric', month: 'short' });
  const i = PLAN.findIndex(([x]) => x === d);
  if (short) return w;
  return i < 0 ? w : i === 0 ? `${w}: diagnostic night` : i <= 3 ? `${w}: fix weak chapters` : i <= 7 ? `${w}: build speed` : i === 8 ? `${w}: taper` : `${w}: exam day`;
}
function boardHTML() {
  if (!S.db) return '<p class="muted">The scoreboard appears when this page is opened on claude.ai.</p>';
  const rows = S.board.filter(p => p.mocks.length || p.me);
  const st = p => { const n = p.mocks.map(m => m.net), l3 = n.slice(-3); return { n: n.length, best: n.length ? Math.max(...n) : null, last: n.length ? n[n.length - 1] : null, avg3: l3.length ? l3.reduce((a, b) => a + b, 0) / l3.length : null, today: p.mocks.filter(m => m.d === dstr()).length }; };
  const f = v => v == null ? '—' : v.toFixed(2);
  const by = {}; for (const p of S.board) for (const m of p.mocks) if (m.m && !String(m.m).startsWith('bank-mix')) (by[m.m] ??= []).push({ name: p.name, net: m.net, l: m.l, d: m.d });
  const same = Object.entries(by).filter(([, v]) => v.length > 1).slice(-6).reverse();
  return `${rows.length ? `<div class="scroll"><table class="hist"><thead><tr><th>Name</th><th>Mocks</th><th>Best</th><th>Last</th><th>Avg of last 3</th><th>Today</th></tr></thead><tbody>${rows.map(p => { const s = st(p); return `<tr${p.me ? ' style="font-weight:800"' : ''}><td>${esc(p.name)}${p.me ? ' (you)' : ''}</td><td>${s.n}</td><td>${f(s.best)}</td><td>${f(s.last)}</td><td>${f(s.avg3)}</td><td>${s.today}</td></tr>`; }).join('')}</tbody></table></div>` : '<p class="muted">Nobody has finished a full mock yet.</p>'}
  ${same.length ? `<h3 style="margin-top:18px">Same paper, head to head</h3><ul class="weak">${same.map(([, v]) => `<li><div><b>${esc(v[0].d)} · ${esc(lvName(v[0].l))}</b><div class="small">${v.map(x => `${esc(x.name)} ${x.net.toFixed(2)}`).join(' · ')}</div></div></li>`).join('')}</ul>` : ''}
  ${!S.remote ? '<p class="note small">Your scores are saved only in this browser, so they are not on the scoreboard. To appear here, the page owner invites you by email as an Editor from the Share menu.</p>' : ''}
  <p class="small muted">Only net scores are shared. Answers, mistakes and chapter stats stay private to each person.</p>`;
}
function viewToday() {
  const day = dstr(), dl = daysLeft(), slots = slotsFor(day), full = S.attempts.filter(a => a.type === 'full').sort((a, b) => a.start - b.start);
  const weak = weakChapters(), due = dueList().length, lv = nextLevel();
  const best = full.reduce((m, a) => Math.max(m, a.sum.net), -Infinity), lastF = full[full.length - 1];
  const readyN = [1, 2, 3, 4].map(l => readyFor(l).length);
  const nextLbl = !full.length ? 'Start diagnostic mock' : `Start today's full mock ${fullToday() + 1} · ${lvName(lv)}${readyN[lv - 1] ? ' (ready)' : ''}`;
  const readyLine = `Ready for you: ${[1, 2, 3, 4].map(l => `<b>${lvName(l)}</b> ${readyN[l - 1]}`).join(' · ')}`;
  const ai = !S.sample ? `<p class="small">${readyLine}</p><p class="small muted">AI is off in this view, so full mocks come from the shared pool (mocks someone already prepared), then the starter bank.${readyN.some(x => x) ? '' : ' The pool is empty: ask the page owner to tap "Prepare today\'s 4 mocks".'}</p>`
    : `<p class="small">${readyLine}</p><p id="genmsg" class="small">${esc(S.gen.msg || (S.aiOk ? 'When you start a mock, the next, harder one is prepared in the background. Prepared mocks go into a shared pool, so anyone this page is shared with can take the same paper.' : 'Turn on AI mocks once (Claude asks for permission). AI uses your own Claude usage.'))}</p>
       ${S.gen.state === 'running' ? `<div class="prog"><i id="genbar" style="width:${S.gen.pct}%"></i></div>` : `<div class="row"><button class="btn sm ink" data-act="stock">${S.aiOk ? "Prepare today's 4 mocks" : 'Turn on AI mocks'}</button></div><p class="small muted">Makes one mock at each level (Medium, Hard, Harder, Hardest), one after another: about 15–25 minutes in all. You can keep studying meanwhile.</p>`}`;
  return `${nav()}
  <section class="band"><div class="wrap hero">
    <div class="big">${dl > 0 ? dl : dl === 0 ? 'Today' : '—'}<small>${dl > 0 ? `day${dl > 1 ? 's' : ''} to SNAP Test 3 · Sat 26 Dec` : dl === 0 ? 'Exam day. Breathe. Trust the work.' : 'Test 3 is done'}</small></div>
    <div>
      <h1>${esc(dayTitle(day))}</h1>
      <p class="muted">Target: <b>45+ net</b> (about the 95th percentile). ${full.length ? `Best so far <b>${best.toFixed(2)}</b>, last <b>${lastF.sum.net.toFixed(2)}</b>.` : 'Your first full mock sets your baseline.'} Each day's full mocks climb: Medium → Hard → Harder → Hardest.</p>
      <div class="row"><button class="btn red" data-act="full">${nextLbl}</button>
        ${weak[0] && libFor(weak[0].ch) ? `<button class="btn" data-act="chapter" data-id="${libFor(weak[0].ch).id}">Chapter mock: ${esc(libFor(weak[0].ch).name)}</button>` : ''}
        ${due ? `<button class="btn" data-act="retry">Retry queue (${due} due)</button>` : ''}</div>
      ${slots.length ? `<ul class="slots">${slots.map(s => `<li class="${s.ok ? 'done' : ''}">${s.k === 'rev' ? `<button class="dot" data-act="tick" data-k="${day + s.i}" aria-label="Mark done">${s.ok ? '✓' : ''}</button>` : `<span class="dot">${s.ok ? '✓' : ''}</span>`}<span>${esc(s.label)}</span></li>`).join('')}</ul>` : ''}
    </div></div></section>
  <section class="band"><div class="wrap grid2">
    <div class="card"><h2>Score trend</h2><svg class="trend" id="trend" role="img" aria-label="Net score of each full mock against the 45 target"></svg>
      <p class="small muted">Each dot is one full mock (net out of 60), labelled with its level: M, H, H+, H++. The dashed line is the 45 target. Harder mocks are meant to score lower, so compare mocks of the same level.</p></div>
    <div class="card"><h2>Scoreboard</h2>${boardHTML()}</div>
  </div></section>
  <section class="band"><div class="wrap grid2">
    <div class="card"><h2>Fresh AI mocks</h2>${ai}</div>
    <div class="card"><h2>Weakest chapters</h2>${weak.length ? `<ul class="weak">${weak.map(w => { const l = libFor(w.ch); return `<li><div><b>${esc(w.ch)}</b><div class="small muted">${w.c}/${w.n} right · ${w.w} wrong · ${w.slow} slow · avg ${Math.round(w.time / w.n)}s</div></div>${l ? `<button class="btn sm" data-act="chapter" data-id="${l.id}">Drill</button>` : ''}<div class="bar"><i style="width:${Math.round(w.bad * 100)}%"></i></div></li>`; }).join('')}</ul>` : '<p class="muted">Take the diagnostic mock: your weakest chapters appear here, ranked by marks lost and time wasted.</p>'}</div>
  </div></section>
  <section class="band"><div class="wrap grid2">
    <div class="card"><h2>Plan to 26 Dec</h2><div class="scroll"><table class="hist"><tbody>${PLAN.map(([d, sl]) => { const s = slotsFor(d), k = s.filter(x => x.ok).length; return `<tr${d === day ? ' style="font-weight:800"' : ''}><td>${esc(dayTitle(d, true))}</td><td>${k}/${s.length}</td><td class="muted small">${esc(sl.map(x => x[1]).join(' · '))}</td></tr>`; }).join('')}</tbody></table></div></div>
    <div class="card"><h2>Past attempts</h2>${S.attempts.length ? `<div class="scroll"><table class="hist"><thead><tr><th>Date</th><th>Test</th><th>Net</th><th></th></tr></thead><tbody>${S.attempts.slice().sort((a, b) => b.start - a.start).slice(0, 15).map(a => `<tr><td>${esc(a.date)}</td><td>${esc(a.title)}</td><td><b>${a.sum.net.toFixed(2)}</b>/${a.sum.n}</td><td><button class="btn sm" data-act="open" data-id="${esc(a.id)}">Results</button></td></tr>`).join('')}</tbody></table></div>` : '<p class="muted">No attempts yet.</p>'}</div>
  </div></section>`;
}
function drawTrend() {
  const svg = $('#trend'); if (!svg) return;
  const W = svg.clientWidth || 600, H = 220, P = 34;
  const at = S.attempts.filter(a => a.type === 'full').sort((a, b) => a.start - b.start), pts = at.map(a => a.sum.net);
  const y = v => H - P - (Math.max(0, v) / 60) * (H - 2 * P), x = i => P + (pts.length < 2 ? (W - 2 * P) / 2 : i * (W - 2 * P) / (pts.length - 1));
  let g = `<line x1="${P}" x2="${W - 10}" y1="${y(45)}" y2="${y(45)}" stroke="var(--red)" stroke-dasharray="6 5" stroke-width="2"/><text x="${W - 12}" y="${y(45) - 6}" text-anchor="end" fill="var(--red)" font-size="13" font-weight="700">target 45</text>`;
  for (const v of [0, 20, 40, 60]) g += `<text x="${P - 6}" y="${y(v) + 4}" text-anchor="end" fill="var(--grey)" font-size="12">${v}</text><line x1="${P}" x2="${W - 10}" y1="${y(v)}" y2="${y(v)}" stroke="var(--line)"/>`;
  if (pts.length) {
    const tag = ['', 'M', 'H', 'H+', 'H++'];
    g += `<polyline fill="none" stroke="var(--ink)" stroke-width="3" points="${pts.map((v, i) => `${x(i)},${y(v)}`).join(' ')}"/>`;
    g += pts.map((v, i) => `<circle cx="${x(i)}" cy="${y(v)}" r="5" fill="var(--ink)"/>${pts.length <= 16 && at[i].level ? `<text x="${x(i)}" y="${y(v) + 18}" text-anchor="middle" fill="var(--grey)" font-size="11">${tag[at[i].level]}</text>` : ''}`).join('');
    const l = pts.length - 1; g += `<text x="${Math.min(x(l), W - 40)}" y="${y(pts[l]) - 10}" fill="var(--ink)" font-size="14" font-weight="800">${pts[l].toFixed(2)}</text>`;
  } else g += `<text x="${W / 2}" y="${H / 2}" text-anchor="middle" fill="var(--grey)" font-size="14">No full mocks yet</text>`;
  svg.setAttribute('viewBox', `0 0 ${W} ${H}`); svg.innerHTML = g;
}
const trendRO = new ResizeObserver(() => drawTrend());

function palState(a) { if (!a.v) return 'nv'; if (a.c != null) return a.m ? 'am' : 'an'; return a.m ? 'mk' : 'na'; }
function viewExam() {
  const L = S.live, q = L.qs[L.cur], a = L.ans[L.cur], prac = L.mode === 'practice', locked = prac && a.chk;
  const secs = SECS.filter(s => L.qs.some(x => x.sec === s));
  const tabs = secs.map(s => { const idx = L.qs.findIndex(x => x.sec === s), n = L.qs.filter(x => x.sec === s).length, d = L.qs.reduce((k, x, i) => k + (x.sec === s && L.ans[i].c != null), 0); return `<button class="tab ${q.sec === s ? 'on' : ''}" data-act="go" data-i="${idx}">${SECN[s]} <small>${d}/${n}</small></button>`; }).join('');
  const pal = secs.map(s => `<h4>${SECN[s]}</h4>` + L.qs.map((x, i) => x.sec !== s ? '' : `<button class="pb ${palState(L.ans[i])} ${i === L.cur ? 'cur' : ''}" data-act="go" data-i="${i}" aria-label="Question ${i + 1}">${i + 1}</button>`).join('')).join('');
  const cnt = k => L.ans.filter(x => palState(x) === k).length;
  const opts = q.o.map((o, k) => { let c = a.c === k ? 'sel' : ''; if (locked) c = k === q.a ? 'right' : a.c === k ? 'wrong' : ''; return `<button class="opt ${c}" data-act="pick" data-k="${k}" ${locked ? 'disabled' : ''}><b>${L4[k]}</b><span>${esc(o)}</span></button>`; }).join('');
  const hints = prac ? `<div class="hints">
      ${q.h.slice(0, a.h).map((h, i) => `<div class="hint ${i === 2 ? 'sol' : ''}"><b>${['Nudge', 'Method', 'Solution'][i]}:</b> ${esc(h)}</div>`).join('')}
      ${locked ? `<div class="hint"><b>Fastest trick:</b> ${esc(q.trick)}</div><div class="hint sol"><b>Trap:</b> ${esc(q.trap)}</div>` : ''}
      <div class="row">${a.h < 3 ? `<button class="btn sm" data-act="hint">Show ${['nudge', 'method', 'full solution'][a.h]}</button>` : ''}${!locked ? `<button class="btn sm ink" data-act="check" ${a.c == null ? 'disabled' : ''}>Check answer</button>` : `<span class="small"><b>${a.c === q.a ? 'Correct.' : 'Not quite.'}</b> Answer: ${L4[q.a]}</span>`}</div></div>` : '';
  return `<div class="exam">
    <div class="ehead"><span class="ttl">${esc(L.title)}</span><span class="small muted">${esc(S.pname)} · ${prac ? 'Practice · hints on' : 'Exam mode · no hints · +1 / −0.25'}</span><span class="clock" id="clock">--:--</span><button class="btn sm red" data-act="submit">Submit</button></div>
    <div class="tabs">${tabs}</div>
    <div class="qpane">
      <div class="qmeta"><b>Question ${L.cur + 1} of ${L.qs.length}</b><span>${SECN[q.sec]}</span>${prac ? `<span>${esc(q.ch)} · target ${q.t}s</span>` : ''}${a.m ? '<span style="color:var(--red)">Marked for review</span>' : ''}</div>
      ${prac ? `<div class="tbar" id="tbar"><i style="width:0%"></i></div>` : ''}
      <p class="qtext">${esc(q.q)}</p>
      <div class="opts">${opts}</div>
      <div class="ctrl">
        <button class="btn" data-act="prev" ${L.cur === 0 ? 'disabled' : ''}>Previous</button>
        <button class="btn" data-act="clear" ${a.c == null || locked ? 'disabled' : ''}>Clear</button>
        <button class="btn" data-act="mark">Mark for review & next</button>
        <button class="btn ink" data-act="next">${L.cur === L.qs.length - 1 ? 'Save' : 'Save & next'}</button>
      </div>
      ${hints}
      <p class="small muted" style="margin-top:22px">Keys: 1–4 choose · N next · P previous · M mark · C clear${prac ? ' · H hint' : ''}</p>
    </div>
    <aside class="side">
      <div class="legend"><span>■ Answered ${cnt('an') + cnt('am')}</span><span style="color:var(--red)">□ Not answered ${cnt('na')}</span><span>◌ Marked ${cnt('mk') + cnt('am')}</span><span>Not visited ${cnt('nv')}</span></div>
      <div class="pal">${pal}</div>
    </aside></div>${S.modal === 'submit' ? submitModal() : ''}`;
}
function submitModal() {
  const L = S.live, rows = SECS.filter(s => L.qs.some(x => x.sec === s)).map(s => { const idx = L.qs.map((x, i) => [x, i]).filter(([x]) => x.sec === s); const ans = idx.filter(([, i]) => L.ans[i].c != null).length; return `<tr><td>${SECN[s]}</td><td>${ans}/${idx.length}</td><td>${idx.filter(([, i]) => L.ans[i].m).length}</td></tr>`; }).join('');
  return `<div class="modal" role="dialog" aria-modal="true"><div><h2>Submit this test?</h2><table class="hist"><thead><tr><th>Section</th><th>Answered</th><th>Marked</th></tr></thead><tbody>${rows}</tbody></table>
  <p class="small muted">Remember the guessing rule: once you can strike out one option, an answer is worth more than a blank.</p>
  <div class="row"><button class="btn red" data-act="confirm">Submit now</button><button class="btn" data-act="cancel">Back to test</button></div></div></div>`;
}
function tick() {
  const L = S.live, el = $('#clock'); if (!L || !el || S.view !== 'exam') return;
  const now = Date.now();
  if (L.mode === 'exam') {
    const rem = (L.end - now) / 1000; el.textContent = fmt(rem); el.classList.toggle('low', rem < 300);
    if (rem <= 0 && S.loaded && !S.finishing) { S.modal = null; S.finishing = true; Promise.resolve(finish()).finally(() => { S.finishing = false; }); }
  } else {
    el.textContent = fmt((now - L.start) / 1000);
    const bar = $('#tbar'); if (bar) { const q = L.qs[L.cur], spent = L.ans[L.cur].t + (now - L.qStart) / 1000; bar.firstElementChild.style.width = Math.min(100, spent / q.t * 100) + '%'; bar.classList.toggle('over', spent > q.t); }
  }
}

function viewResults() {
  const a = S.last, s = a.sum, full = a.type === 'full';
  const secs = SECS.filter(x => s.by[x]);
  const sinks = a.ans.map((x, i) => ({ ...x, i })).filter(x => x.time > 90).sort((p, q) => q.time - p.time).slice(0, 8);
  const lost = {}; for (const x of a.ans) if (x.c != null && x.c !== x.a) lost[x.ch] = (lost[x.ch] || 0) + 1.25;
  const lostL = Object.entries(lost).sort((p, q) => q[1] - p[1]);
  const gap = 45 - s.net, sec = a.type === 'sec';
  const rivals = full && a.mockId ? S.board.filter(p => !p.me).flatMap(p => p.mocks.filter(m => m.m === a.mockId).map(m => `${esc(p.name)}: ${m.net.toFixed(2)}`)) : [];
  return `${nav()}<section class="band"><div class="wrap hero">
    <div><div class="score">${s.net.toFixed(2)}</div><div class="muted">net out of ${s.n}${a.level ? ` · ${lvName(a.level)}` : ''}</div></div>
    <div><h1>${esc(a.title)}</h1>
      <p>${s.c} right · ${s.w} wrong · ${s.s} skipped · accuracy ${s.c + s.w ? Math.round(s.c / (s.c + s.w) * 100) : 0}%${full ? ` · percentile ${pctl(s.net)} <span class="muted small">(rough estimate from CareerLauncher's 2026 score table, which assumes real-SNAP difficulty${a.level >= 2 ? '; this mock was harder than the real paper, so the real percentile would likely be higher' : ''})</span>` : ''}</p>
      ${rivals.length ? `<p><b>Same paper:</b> ${rivals.join(' · ')}</p>` : ''}
      ${sec ? secResultNote(a) : ''}
      ${full ? `<p class="note">${gap > 0 ? `You are <b>${gap.toFixed(2)}</b> marks from 45. ${s.w > 4 ? `Cutting wrong answers from ${s.w} to 4 alone is worth ${((s.w - 4) * 1.25).toFixed(2)}.` : 'Accuracy is good: add attempts in your strongest section.'}` : 'At or above the 45 target. Keep this accuracy under time pressure.'}</p>` : ''}
      <div class="row"><button class="btn ink" data-act="review" data-f="all">Review all</button><button class="btn" data-act="review" data-f="wrong">Wrong only</button><button class="btn" data-act="review" data-f="slow">Slow only</button>${sec ? '<a class="btn" href="#sectionals">Back to sectionals</a>' : '<a class="btn" href="#today">Back to today</a>'}</div>
    </div></div></section>
  <section class="band"><div class="wrap grid2">
    <div class="card"><h2>By section</h2>${secs.map(k => { const b = s.by[k]; return `<div class="secrow"><b>${SECN[k]}</b><div class="stack3" title="right, wrong, skipped"><i class="c" style="width:${b.c / b.n * 100}%"></i><i class="w" style="width:${b.w / b.n * 100}%"></i></div><span><b>${b.net.toFixed(2)}</b>/${b.n} · ${fmt(b.time)}${full ? `<span class="muted small"> vs ${PLANSEC[k]}:00</span>` : sec ? `<span class="muted small"> vs ${a.mins || 22}:00</span>` : ''}</span></div>`; }).join('')}
      <p class="small muted">Black = right, red = wrong, grey = skipped. Section order you took: ${esc(a.order.join(' → '))}.</p></div>
    <div class="card"><h2>Where marks went</h2>${lostL.length ? `<ul class="weak">${lostL.map(([c, v]) => `<li><div><b>${esc(c)}</b><div class="small muted">−${v.toFixed(2)} vs answering right</div></div>${libFor(c) ? `<button class="btn sm" data-act="chapter" data-id="${libFor(c).id}">Drill</button>` : ''}</li>`).join('')}</ul>` : '<p>No wrong answers.</p>'}
      <h3 style="margin-top:22px">Time sinks (over 90 s)</h3>${sinks.length ? `<ul class="weak">${sinks.map(x => `<li><div>Q${x.i + 1} · ${esc(x.ch)}<div class="small muted">${x.time}s vs ${x.t}s target · ${x.c == null ? 'skipped' : x.c === x.a ? 'right' : 'wrong'}</div></div></li>`).join('')}</ul>` : '<p class="muted">None. Good pacing.</p>'}</div>
  </div></section>`;
}
function viewReview() {
  const a = S.last, f = S.filter;
  const list = a.ans.map((x, i) => ({ x, i, q: S.reviewQs?.get(x.qid) || S.byId.get(x.qid) })).filter(({ x, q }) => q &&
    (f === 'all' || (f === 'wrong' && x.c != null && x.c !== x.a) || (f === 'skipped' && x.c == null) || (f === 'slow' && x.time > 1.5 * x.t)));
  const chips = [['all', 'All'], ['wrong', 'Wrong'], ['skipped', 'Skipped'], ['slow', 'Slow']].map(([k, t]) => `<button class="chip ${f === k ? 'on' : ''}" data-act="filter" data-f="${k}">${t}</button>`).join('');
  return `${nav()}<section class="band"><div class="wrap"><div class="row" style="justify-content:space-between"><h1>Review: ${esc(a.title)}</h1><button class="btn" data-act="results">Back to results</button></div><div class="chips">${chips}</div>
  ${list.length ? list.map(({ x, i, q }) => `<article class="rq" id="r-${esc(q.id)}"><div class="qmeta"><b>Q${i + 1}</b><span>${SECN[q.sec]} · ${esc(q.ch)}</span><span>${x.time}s / target ${q.t}s</span><span style="color:${x.c == null ? 'var(--grey)' : x.c === q.a ? 'inherit' : 'var(--red)'}"><b>${x.c == null ? 'Skipped' : x.c === q.a ? 'Right' : 'Wrong'}</b></span>${x.h ? `<span>${x.h} hint${x.h > 1 ? 's' : ''} used</span>` : ''}</div>
    <p class="qtext">${esc(q.q)}</p><div class="opts">${q.o.map((o, k) => `<div class="opt ${k === q.a ? 'right' : x.c === k ? 'wrong' : ''}"><b>${L4[k]}</b><span>${esc(o)}</span></div>`).join('')}</div>
    <dl class="kv"><dt>Nudge</dt><dd>${esc(q.h[0])}</dd><dt>Method</dt><dd>${esc(q.h[1])}</dd><dt>Solution</dt><dd>${esc(q.h[2])}</dd><dt>Fastest trick</dt><dd>${esc(q.trick)}</dd><dt>Trap</dt><dd>${esc(q.trap)}</dd></dl>
    ${S.sample ? `<div class="chat" id="chat-${esc(q.id)}">${(S.chat[q.id] || []).map(m => `<div class="m ${m.role === 'user' ? 'u' : ''}">${esc(m.role === 'user' ? m.show : m.content)}</div>`).join('')}
      <div class="row"><input type="text" id="ask-${esc(q.id)}" placeholder="Ask Claude about this question (e.g. 'Why is C wrong?')" style="flex:1 1 260px"><button class="btn sm ink" data-act="ask" data-id="${esc(q.id)}">Ask Claude</button></div></div>` : ''}
  </article>`).join('') : '<p class="muted" style="margin-top:20px">Nothing in this filter.</p>'}</div></section>`;
}
function viewLibrary() {
  const st = chStats();
  const chips = [['all', 'All'], ...SECS.map(s => [s, SECN[s]])].map(([k, t]) => `<button class="chip ${S.libSec === k ? 'on' : ''}" data-act="libsec" data-f="${k}">${t}</button>`).join('');
  const lvChips = [1, 2, 3, 4].map(l => `<button class="chip ${S.chLevel === l ? 'on' : ''}" data-act="chlevel" data-l="${l}">${lvName(l)}</button>`).join('');
  const cards = S.lib.filter(l => S.libSec === 'all' || l.sec === S.libSec).map(l => {
    const s = l.chs.map(c => st[c]).filter(Boolean).reduce((m, x) => ({ n: m.n + x.n, c: m.c + x.c, w: m.w + x.w, time: m.time + x.time }), { n: 0, c: 0, w: 0, time: 0 });
    const yt = 'https://www.youtube.com/results?search_query=' + encodeURIComponent(`SNAP ${l.name} tricks shortcuts`);
    return `<article class="card lib"><div class="row" style="justify-content:space-between"><h3>${esc(l.name)}</h3><span class="stat">${SECN[l.sec]}</span></div>
      <p class="stat">${s.n ? `${s.c}/${s.n} right · ${s.c + s.w ? Math.round(s.c / (s.c + s.w) * 100) : 0}% accuracy · avg ${Math.round(s.time / s.n)}s` : 'Not attempted yet'}</p>
      <ul>${l.tips.map(t => `<li>${esc(t)}</li>`).join('')}</ul>
      ${l.formulas.length ? `<div class="fx">${l.formulas.map(f => `<code>${esc(f)}</code>`).join('')}</div>` : ''}
      <div class="vids">${l.vids.map(v => `<a href="${esc(v.u)}" target="_blank" rel="noopener">▶ ${esc(v.t)}</a>`).join('')}<a href="${esc(yt)}" target="_blank" rel="noopener">▶ Find a video on this chapter (YouTube search)</a></div>
      <div class="row" style="margin-top:10px"><button class="btn sm ink" data-act="chapter" data-id="${l.id}">15-question test</button><button class="btn sm" data-act="chapter" data-id="${l.id}" data-n="10">Quick 10</button></div></article>`;
  }).join('');
  return `${nav()}<section class="band"><div class="wrap"><h1>Chapters, tricks and videos</h1><p class="muted">Chapter tests run in practice mode: hints unlock one step at a time (nudge, then method, then solution). Every hint you open is logged.${S.sample ? '' : ' Without AI in this view, chapter tests use the starter bank only (a few questions per chapter).'}</p>
  ${S.sample ? `<div class="row" style="margin-bottom:10px"><span class="small"><b>Chapter test level:</b></span><div class="chips">${lvChips}</div></div>` : ''}
  <div class="chips" style="margin-bottom:24px">${chips}</div><div class="libgrid">${cards}</div></div></section>`;
}
function viewMistakes() {
  const all = Object.values(S.mistakes).filter(m => !m.done).sort((a, b) => a.due.localeCompare(b.due)), due = dueList();
  return `${nav()}<section class="band"><div class="wrap"><div class="hero"><div class="big">${due.length}<small>due today</small></div><div><h1>Mistake notebook</h1>
  <p class="muted">Every wrong answer, and every right one that took over 1.5× the target time or needed 2+ hints, is saved here. It comes back tomorrow, then 3 days later, and is retired after 2 clean solves.</p>
  <div class="row"><button class="btn red" data-act="retry" ${due.length ? '' : 'disabled'}>Start retry test (${Math.min(20, due.length)})</button><button class="btn" data-act="csv" ${all.length ? '' : 'disabled'}>Export CSV</button></div><p id="csvmsg" class="small muted"></p></div></div>
  ${all.length ? `<div class="scroll" style="margin-top:24px"><table class="hist"><thead><tr><th>Due</th><th>Chapter</th><th>Question</th><th>Wrong</th><th>Slow</th></tr></thead><tbody>${all.map(m => `<tr><td>${esc(m.due)}</td><td>${esc(m.q.ch)}</td><td>${esc(m.q.q.slice(0, 90))}${m.q.q.length > 90 ? '…' : ''}</td><td>${m.wrong}</td><td>${m.slow}</td></tr>`).join('')}</tbody></table></div>` : '<p class="muted" style="margin-top:24px">Empty for now. It fills up after your first mock.</p>'}</div></section>`;
}
function viewStrategy() {
  const order = [['EMV', 6, 'Very easy. Answer first and don\'t overthink: lawful + honest + proper channel + proportionate.'], ['GE', 7, 'Fill-in-the-blanks: read the whole sentence, find the grammar rule, move on.'], ['LR', 22, 'Critical reasoning first (8 questions), then the quick ones (calendar, clocks, series), then sets.'], ['QA', 22, 'Arithmetic first, then modern maths. Skip a long DI if it is over 90 s.'], ['Buffer', 3, 'Revisit marked questions; guess any where you have eliminated an option.']];
  return `${nav()}<section class="band"><div class="wrap"><h1>Exam-day strategy</h1><p class="muted">The default plan. Change it after Day 3 if your results say so (the results page shows your time per section).</p>
  ${order.map(([s, m, t]) => `<div class="secrow"><b>${SECN[s] || s}</b><div class="stack3"><i class="c" style="width:${m / 22 * 100}%"></i></div><span><b>${m} min</b></span><p class="small muted" style="grid-column:1/-1;margin:0">${esc(t)}</p></div>`).join('')}
  <div class="grid2" style="margin-top:30px">
   <div class="card"><h2>Rules that protect your score</h2><ul>
    <li><b>The 90-second rule:</b> if you are not close to the answer at 90 s, mark it and move on.</li>
    <li><b>Guessing maths:</b> a blind guess is worth +0.06 on average; after striking out one option, +0.17; after two, +0.38. Never leave a question blank once you've eliminated an option.</li>
    <li><b>Wrong answers cost 1.25</b> compared with getting them right. Four careless errors are 5 marks, which is the gap between the 85th and 95th percentile.</li>
    <li><b>Score plan for 45+:</b> EMV 10 + GE 9 + LR 15 + QA 13 = 47 right, at most 4 wrong.</li>
    <li>No section time limits: you can go in any order. Practise one fixed order so you never have to decide on the day.</li></ul></div>
   <div class="card"><h2>Last-day flash list</h2><div class="fx">${['a+b+ab/100','x/(100+x)','2ab/(a+b)','ab/(a+b) days','D₂ = Pr²/10⁴','(1+r)ⁿ','−b/a · c/a','b² = 4ac','HCF×LCM = a×b','2486 · 3971 · 7931 · 8426','digits = ⌊n log a⌋+1','n!/(p!q!)','1 − P(none)','A+B−both','θ=|30H−5.5M|','odd days 1/2 · 5/3/1/0','EJOTY · 27−n','L + R − 1'].map(f => `<code>${esc(f)}</code>`).join('')}</div>
    <h3 style="margin-top:18px">Exam-day checklist</h3><ul><li>Admit card + photo ID; check your slot time and reach 60 minutes early.</li><li>Morning: flash list + 10 warm-up questions only. No new topics.</li><li>Eat light; water; no full mock on exam day.</li><li>In the hall: EMV → GE → LR → QA, watch the clock at 13, 35 and 57 minutes.</li></ul></div></div>
  </div></section>`;
}
function viewLoading() {
  const l = S.loading || {};
  return `${nav()}<section class="band"><div class="wrap load"><h1>${esc(l.title || 'Working…')}</h1><p class="muted">${esc(l.note || '')}</p><div class="prog"><i id="loadbar" style="width:${S.gen.pct || 5}%"></i></div><p id="loadmsg">${esc(S.gen.msg || 'Starting…')}</p><button class="btn" data-act="home">Cancel and go back</button></div></section>`;
}
function viewWho() {
  return `<nav class="top"><span class="brand">SNAP 26 Sprint</span></nav><section class="band"><div class="wrap load"><h1>Who's studying?</h1>
  <p class="muted">Each person gets their own mocks, scores, mistake notebook and difficulty ladder. Names and net scores appear on the shared scoreboard; answers and mistakes stay private.</p>
  ${S.profiles.length ? `<div class="row" style="margin:18px 0">${S.profiles.map(p => `<button class="btn ${p.pid === S.pid ? 'ink' : ''}" data-act="pick-who" data-id="${esc(p.pid)}">${esc(p.name)}</button>`).join('')}</div>` : ''}
  <form id="whoform" class="row" style="margin-top:12px"><input type="text" id="whoname" maxlength="24" placeholder="${S.profiles.length ? 'Add another person' : 'Your first name'}" style="flex:1 1 220px" autocomplete="given-name" aria-label="Name"><button class="btn red" type="submit">${S.profiles.length ? 'Add and start' : 'Start'}</button></form>
  ${S.pid ? '<p style="margin-top:18px"><a href="#today" data-act="home">Back</a></p>' : ''}
  ${S.db && !S.remote ? '<p class="note small">This view can\'t save to a claude.ai account (you were probably invited as a Viewer), so progress is kept in this browser only.</p>' : ''}</div></section>`;
}

function render() {
  const app = $('#app'); trendRO.disconnect();
  const v = S.view;
  if (v === 'boot') return;
  app.innerHTML = v === 'who' ? viewWho() : v === 'exam' && S.live ? viewExam() : v === 'results' && S.last ? viewResults() : v === 'review' && S.last ? viewReview()
    : v === 'sectionals' ? viewSectionals() : v === 'library' ? viewLibrary() : v === 'mistakes' ? viewMistakes() : v === 'strategy' ? viewStrategy() : v === 'loading' ? viewLoading() : viewToday();
  if ($('#trend')) { drawTrend(); trendRO.observe($('#trend')); }
  if (v === 'exam') tick();
}

// ---------------------------------------------------------------- profiles
async function loadProfiles() {
  if (S.remote) { try { const s = await withTimeout(S.db.doc(`data/users/${S.uid}/profiles`).get()); if (s.exists) return (s.data().list || []).filter(p => p?.pid && p?.name); } catch (e) { console.warn('profiles', e); } }
  return LS.get('profiles', []);
}
async function saveProfiles() {
  LS.set('profiles', S.profiles);
  if (S.remote) { try { await S.db.doc(`data/users/${S.uid}/profiles`).set({ list: S.profiles }); } catch (e) { goLocal(e); } }
}
async function migrateLocal() {
  // carry data from the single-person version, and anything saved in this browser while db was unavailable, into this profile
  for (const c of ['att', 'attq', 'mistakes', 'mocks', 'mockq']) {
    const legacy = LS.get('c.' + c, null), mine = S.remote ? LS.get(lkey(c), null) : null, recs = { ...(legacy || {}), ...(mine || {}) };
    if (!Object.keys(recs).length) continue;
    for (const [id, v] of Object.entries(recs)) await store.put(c, id, v);
    if (legacy) LS.del('c.' + c);
    if (mine && S.remote) LS.del(lkey(c));
  }
  const oldLive = LS.get('live', null); if (oldLive && !LS.get(liveKey(), null)) LS.set(liveKey(), oldLive); LS.del('live');
  const oldTicks = LS.get('ticks', null); if (oldTicks) { LS.set(ticksKey(), oldTicks); LS.del('ticks'); }
}
async function loadMine() {
  const [att, mis, own] = await Promise.all([store.list('att'), store.list('mistakes'), store.list('mocks')]);
  S.attempts = att.filter(a => a && a.sum && Array.isArray(a.ans));
  S.mistakes = Object.fromEntries(mis.filter(m => m?.q).map(m => [m.id, m]));
  const pool = await shared.list('pool');
  S.mocks = [...pool.filter(m => m.status === 'ready' && m.level).map(m => ({ ...m, src: 'pool' })), ...own.filter(m => m?.status === 'ready' && m.level).map(m => ({ ...m, src: 'own' }))];
  await loadBoard();
  S.loaded = true;
}
async function usePerson(pid) {
  const p = S.profiles.find(x => x.pid === pid); if (!p) return;
  S.pid = pid; S.pname = p.name; LS.set('pid', pid);
  S.view = 'boot'; $('#app').innerHTML = `<div class="band"><h1>SNAP 26 Sprint</h1><p>Loading ${esc(p.name)}'s mocks…</p></div>`;
  S.last = null; S.chat = {};
  await migrateLocal();
  await loadMine();
  S.live = LS.get(liveKey(), null);
  if (S.live) {
    S.live.qStart = Date.now(); S.view = 'exam'; render();
    if (S.live.mode === 'exam' && Date.now() >= S.live.end) await finish();
    return;
  }
  S.view = 'today'; if (location.hash !== '#today') history.replaceState(null, '', location.pathname + location.search + '#today'); render(); scrollTo(0, 0);
}

// ---------------------------------------------------------------- actions
async function openAttempt(id) {
  const a = S.attempts.find(x => x.id === id); if (!a) return;
  const m = new Map();
  for (let k = 0; k < 6; k++) { const d = await store.get('attq', `${id}-${k}`); if (!d?.items) break; for (const q of d.items) m.set(q.id, q); }
  if (a.type === 'sec' && await loadSect()) { const sm = S.sect.find(x => x.id === a.mockId.replace(/^sec-/, '')); for (const q of sm?.qs || []) m.set(q.id, q); }
  S.last = a; S.reviewQs = m; S.view = 'results'; render(); scrollTo(0, 0);
}
async function ask(id) {
  const inp = $('#ask-' + CSS.escape(id)); const text = inp?.value.trim(); if (!text) return;
  const q = S.reviewQs?.get(id) || S.byId.get(id), x = S.last.ans.find(y => y.qid === id);
  const hist = S.chat[id] ??= [];
  const ctx = hist.length ? '' : `You are an expert SNAP exam coach helping a student review one question. Keep replies under 150 words, plain text, focused on the fastest exam method and why the wrong options are wrong.
Question (${SECN[q.sec]} / ${q.ch}): ${q.q}
Options: ${q.o.map((o, i) => `${L4[i]}) ${o}`).join(' | ')}
Correct answer: ${L4[q.a]}. Student chose: ${x?.c == null ? 'nothing (skipped)' : L4[x.c]}. Time taken: ${x?.time ?? '?'}s (target ${q.t}s).
Reference solution: ${q.h[2]}

Student's question: `;
  hist.push({ role: 'user', content: ctx + text, show: text }, { role: 'assistant', content: '…' });
  render(); const box = $('#chat-' + CSS.escape(id)); box?.scrollIntoView({ block: 'nearest' });
  const out = () => $('#chat-' + CSS.escape(id))?.querySelectorAll('.m')[hist.length - 1];
  try {
    const r = await S.sample(hist.slice(0, -1).map(({ role, content }) => ({ role, content })), { cache: false, onText: ({ text }) => { hist[hist.length - 1].content = text; const el = out(); if (el) el.textContent = text; } });
    hist[hist.length - 1].content = r.text;
  } catch (e) { hist[hist.length - 1].content = e?.code === 'rate_limited' ? 'Claude is busy or your usage limit is reached; try again later.' : 'Could not reach Claude (' + (e?.code || 'error') + ').'; }
  const el = out(); if (el) el.textContent = hist[hist.length - 1].content;
}
async function exportCSV() {
  const rows = [['due', 'section', 'chapter', 'question', 'options', 'answer', 'wrong', 'slow', 'trick']].concat(Object.values(S.mistakes).filter(m => !m.done).map(m => [m.due, m.q.sec, m.q.ch, m.q.q, m.q.o.join(' | '), L4[m.q.a], m.wrong, m.slow, m.q.trick]));
  const csv = rows.map(r => r.map(c => `"${String(c).replace(/"/g, '""')}"`).join(',')).join('\n');
  const msg = $('#csvmsg');
  try { if (!S.downloads) throw 0; await S.downloads.save({ filename: 'snap-mistakes.csv', data: new Blob([csv], { type: 'text/csv' }) }); if (msg) msg.textContent = 'Saved.'; }
  catch { try { await navigator.clipboard.writeText(csv); if (msg) msg.textContent = 'Download is unavailable here, so the CSV was copied to your clipboard.'; } catch { if (msg) msg.textContent = 'Could not export from this view.'; } }
}
const ACT = {
  full: () => startFull(), retry: () => startRetry(),
  chapter: d => startChapter(d.id, Number(d.n) || 15),
  stock: () => stockDay(),
  home: () => { S.view = 'today'; location.hash = '#today'; render(); },
  who: () => { if (S.live) return; S.view = 'who'; render(); },
  'pick-who': d => usePerson(d.id),
  tick: d => { const t = LS.get(ticksKey(), {}); t[d.k] = !t[d.k]; LS.set(ticksKey(), t); render(); },
  go: d => go(Number(d.i)),
  pick: d => { const L = S.live, a = L.ans[L.cur]; if (L.mode === 'practice' && a.chk) return; a.c = Number(d.k); saveLive(); render(); },
  clear: () => { const L = S.live, a = L.ans[L.cur]; if (L.mode === 'practice' && a.chk) return; a.c = null; saveLive(); render(); },
  mark: () => { const L = S.live; L.ans[L.cur].m = !L.ans[L.cur].m; if (L.cur < L.qs.length - 1) go(L.cur + 1); else { saveLive(); render(); } },
  next: () => { const L = S.live; if (L.cur < L.qs.length - 1) go(L.cur + 1); else { saveLive(); render(); } },
  prev: () => go(S.live.cur - 1),
  hint: () => { const a = S.live.ans[S.live.cur]; if (a.h < 3) a.h++; saveLive(); render(); },
  check: () => { const a = S.live.ans[S.live.cur]; if (a.c != null) { a.chk = true; saveLive(); render(); } },
  submit: () => { S.modal = 'submit'; render(); }, cancel: () => { S.modal = null; render(); }, confirm: () => finish(),
  results: () => { S.view = 'results'; render(); scrollTo(0, 0); },
  review: d => { S.filter = d.f; S.view = 'review'; render(); scrollTo(0, 0); },
  filter: d => { S.filter = d.f; render(); },
  libsec: d => { S.libSec = d.f; render(); },
  chlevel: d => { S.chLevel = Number(d.l); render(); },
  sect: d => startSect(d.id), sectsec: d => { S.sectSec = d.f; render(); },
  open: d => openAttempt(d.id), ask: d => ask(d.id), csv: () => exportCSV()
};
document.addEventListener('click', e => { const ln = e.target.closest('a[href^="#"]'); if (ln && !ln.dataset.act && ln.getAttribute('href') === location.hash) { e.preventDefault(); route(); return; } });
document.addEventListener('click', e => { const b = e.target.closest('[data-act]'); if (!b || b.disabled) return; const f = ACT[b.dataset.act]; if (f) { e.preventDefault(); f(b.dataset, b); } });
document.addEventListener('submit', async e => {
  if (e.target.id !== 'whoform') return; e.preventDefault();
  const name = $('#whoname').value.trim().replace(/\s+/g, ' ').slice(0, 24); if (!name) return;
  const ex = S.profiles.find(p => p.name.toLowerCase() === name.toLowerCase());
  if (ex) return usePerson(ex.pid);
  const pid = (name.toLowerCase().replace(/[^a-z0-9]+/g, '').slice(0, 12) || 'p') + '-' + Math.random().toString(36).slice(2, 6);
  S.profiles.push({ pid, name }); await saveProfiles(); await usePerson(pid);
});
document.addEventListener('keydown', e => {
  if (e.target.matches('input,textarea')) { if (e.key === 'Enter' && e.target.id?.startsWith('ask-')) ask(e.target.id.slice(4)); return; }
  if (S.view !== 'exam' || !S.live || S.modal || e.metaKey || e.ctrlKey || e.altKey) return;
  const k = e.key.toLowerCase();
  if ('1234'.includes(k) && k.length === 1) ACT.pick({ k: Number(k) - 1 });
  else if (k === 'n' || k === 'arrowright') ACT.next(); else if (k === 'p' || k === 'arrowleft') ACT.prev();
  else if (k === 'm') ACT.mark(); else if (k === 'c') ACT.clear(); else if (k === 'h' && S.live.mode === 'practice') ACT.hint(); else return;
  e.preventDefault();
});
addEventListener('beforeunload', e => { if (S.live) { account(); saveLive(); e.preventDefault(); e.returnValue = ''; } });
function route() {
  if (!S.ready) return;
  if (S.live) { S.view = 'exam'; render(); return; }
  if (!S.pid) { S.view = 'who'; render(); return; }
  const h = location.hash.slice(1); S.view = NAV.some(([k]) => k === h) ? h : 'today'; render(); scrollTo(0, 0);
  if (S.view === 'sectionals' && !S.sect) loadSect().then(() => { if (S.view === 'sectionals') render(); });
}
addEventListener('hashchange', route);
let beat = 0; setInterval(() => { tick(); if (S.live && ++beat % 5 === 0) saveLive(); }, 1000);

// ---------------------------------------------------------------- boot
async function boot(hotData) {
  try {
    const [b, l] = await Promise.all([fetch('bank.json').then(r => r.json()), fetch('library.json').then(r => r.json())]);
    S.bank = b; S.lib = l; S.byId = new Map(b.map(q => [q.id, q]));
  } catch (e) { $('#app').innerHTML = '<div class="band"><h1>SNAP 26 Sprint</h1><p>Could not load the question bank. Reload the page.</p></div>'; return; }
  // an exam in progress resumes at once, before storage answers
  if (S.pid) {
    S.live = LS.get(liveKey(), null) || (hotData?.pid === S.pid ? hotData.live : null) || null;
    if (S.live) { S.live.qStart = Date.now(); S.pname = LS.get('profiles', []).find(p => p.pid === S.pid)?.name || ''; S.view = 'exam'; render(); }
  }
  window.claude?.hot?.snapshot?.(() => ({ live: S.live, pid: S.pid }));
  const use = n => (window.claude?.use ? window.claude.use(n).catch(() => null) : Promise.resolve(null));
  use('sample').then(x => { S.sample = x; if (x && S.view === 'today') render(); });
  use('downloads').then(x => { S.downloads = x; });
  const [db, user] = await Promise.all([use('db'), use('user')]);
  S.db = db;
  try { S.uid = user ? await user.id() : null; } catch { S.uid = null; }
  let canWrite = null; try { canWrite = user?.can ? await user.can('data.write') : null; } catch { canWrite = null; }
  S.remote = !!(db && S.uid && canWrite !== false);
  S.profiles = await loadProfiles();
  if (!S.profiles.length && LS.get('profiles', []).length) { S.profiles = LS.get('profiles', []); await saveProfiles(); }
  S.ready = true;
  const known = S.profiles.find(p => p.pid === S.pid);
  if (!known) { S.pid = null; S.live = null; S.view = 'who'; render(); return; }
  S.pname = known.name;
  await migrateLocal();
  await loadMine();
  if (S.live && S.live.mode === 'exam' && Date.now() >= S.live.end) { S.view = 'exam'; render(); await finish(); return; }
  if (S.view !== 'results') route();
}
const hot = window.claude?.hot;
if (hot?.ready) hot.ready(d => boot(d)); else boot(hot?.data ?? {});
})();
