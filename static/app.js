const $ = (id) => document.getElementById(id);
const state = { passages: [], sessions: [], session: null, strokes: [], tool: 'pen', drawing: null };

async function api(path, options = {}) {
  const response = await fetch(path, { headers: { 'Content-Type': 'application/json' }, ...options });
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || '요청에 실패했습니다.');
  return data;
}
const post = (path, data = {}) => api(path, { method: 'POST', body: JSON.stringify(data) });
function toast(message) { $('toast').textContent = message; $('toast').classList.add('show'); setTimeout(() => $('toast').classList.remove('show'), 3500); }
function draftKey() { return state.session ? `reading-trainer-draft-${state.session.id}` : ''; }
function saveDraft() {
  if (!state.session || state.session.closed_at) return;
  localStorage.setItem(draftKey(), JSON.stringify({ answer: $('answer').value, note: $('note').value, response: $('response').value, strokes: state.strokes }));
}
function latest(kind) { return [...state.session.events].reverse().find(e => e.kind === kind); }
function point(event) { const b = $('ink').getBoundingClientRect(); return [Math.max(0, Math.min(1000, (event.clientX - b.left) / b.width * 1000)), Math.max(0, Math.min(1000, (event.clientY - b.top) / b.height * 1000)), Date.now()]; }
function draw() {
  const svg = $('ink'); svg.replaceChildren();
  for (const stroke of state.strokes) {
    const path = document.createElementNS('http://www.w3.org/2000/svg', 'path');
    path.setAttribute('d', stroke.points.map((p, i) => `${i ? 'L' : 'M'}${p[0].toFixed(1)} ${p[1].toFixed(1)}`).join(' ') + (stroke.points.length === 1 ? ` l0.1 0.1` : ''));
    path.setAttribute('fill', 'none'); path.setAttribute('stroke', stroke.tool === 'marker' ? '#e6c958' : '#315b48');
    path.setAttribute('stroke-width', stroke.tool === 'marker' ? '25' : '3.5');
    path.setAttribute('stroke-opacity', stroke.tool === 'marker' ? '.38' : '.92');
    path.setAttribute('stroke-linecap', 'round'); path.setAttribute('stroke-linejoin', 'round'); svg.append(path);
  }
}
function eraseNear(p) {
  for (let i = state.strokes.length - 1; i >= 0; i--) {
    if (state.strokes[i].points.some(q => Math.hypot(q[0] - p[0], q[1] - p[1]) < 24)) { state.strokes.splice(i, 1); draw(); saveDraft(); break; }
  }
}
function renderLists() {
  $('passages').replaceChildren();
  state.passages.forEach((p, i) => { const b = document.createElement('button'); b.className = `passage-item ${state.session?.passage_id === p.id ? 'active' : ''}`; b.innerHTML = `<span class="num">0${i + 1}</span><strong></strong><small></small>`; b.querySelector('strong').textContent = p.title; b.querySelector('small').textContent = p.level; b.onclick = () => start(p.id); $('passages').append(b); });
  $('sessions').replaceChildren();
  state.sessions.forEach(s => { const b = document.createElement('button'); b.className = `session-item ${state.session?.id === s.id ? 'active' : ''}`; b.innerHTML = '<strong></strong><small></small>'; b.querySelector('strong').textContent = s.passage_title; b.querySelector('small').textContent = `${new Date(s.created_at).toLocaleDateString('ko-KR')} · ${s.closed_at ? '완료' : '진행 중'}`; b.onclick = () => openSession(s.id); $('sessions').append(b); });
}
async function refreshLists() { state.sessions = await api('/api/sessions'); renderLists(); }
async function start(id) {
  try { const existing = state.sessions.find(s => s.passage_id === id && !s.closed_at); state.session = existing ? await api(`/api/sessions/${existing.id}`) : await post('/api/sessions', { passage_id: id }); render(); await refreshLists(); } catch (e) { toast(e.message); }
}
async function openSession(id) { try { state.session = await api(`/api/sessions/${id}`); render(); renderLists(); } catch (e) { toast(e.message); } }
function render() {
  const s = state.session; if (!s) return;
  $('empty').hidden = true; $('work').hidden = false;
  $('passage-level').textContent = s.passage.level; $('passage-title').textContent = s.passage.title; $('question').textContent = s.passage.question;
  $('passage-text').replaceChildren(); s.passage.paragraphs.forEach(text => { const p = document.createElement('p'); p.textContent = text; $('passage-text').append(p); });
  const submission = latest('submission'); const draft = JSON.parse(localStorage.getItem(draftKey()) || 'null');
  $('answer').value = draft?.answer ?? submission?.payload.answer ?? ''; $('note').value = draft?.note ?? submission?.payload.note ?? '';
  $('response').value = draft?.response ?? ''; state.strokes = structuredClone(draft?.strokes ?? submission?.payload.strokes ?? []); draw();
  $('response-wrap').hidden = !submission; $('phase-badge').textContent = s.closed_at ? '완료된 회차' : submission ? '코칭 후 다시 생각하기' : '독립 풀이 중';
  $('submit').textContent = submission ? '수정한 풀이 제출하기 ↗' : '첫 풀이 제출하기 ↗'; $('submit').disabled = !!s.closed_at;
  $('submit-hint').textContent = submission ? '수정된 필기와 답은 원본과 구분해서 기록됩니다.' : '제출 전에는 분석이나 코칭이 시작되지 않습니다.';
  ['answer', 'note', 'response'].forEach(id => $(id).disabled = !!s.closed_at);
  const plan = latest('coaching_plan');
  const delivered = plan && s.events.some(e => e.kind === 'coaching_delivered' && e.payload.plan_event_id === plan.id);
  $('close-session').hidden = !submission || !!s.closed_at || !delivered; $('feedback').hidden = !submission; $('timeline').hidden = !submission;
  if (submission) renderFeedback(); renderTimeline();
  if (plan && !s.closed_at && !delivered) {
    post(`/api/sessions/${s.id}/delivered`, { plan_event_id: plan.id }).then(updated => {
      if (state.session?.id === updated.id) {
        state.session = updated; renderFeedback(); renderTimeline(); $('close-session').hidden = false;
      }
    }).catch(e => toast(e.message));
  }
}
function renderFeedback() {
  const analysis = latest('analysis')?.payload.result; const plan = latest('coaching_plan')?.payload.plan; if (!analysis || !plan) return;
  const card = $('feedback'); card.replaceChildren();
  const label = document.createElement('span'); label.className = 'eyebrow'; label.textContent = 'AFTER SUBMISSION · 데모'; card.append(label);
  const heading = document.createElement('h3'); heading.textContent = '다시 읽어볼 시간'; card.append(heading);
  for (const text of [analysis.observed, `살펴볼 부분: ${analysis.passage_criterion.focus}`, analysis.uncertainty]) { const p = document.createElement('p'); p.textContent = text; card.append(p); }
  const planEvent = latest('coaching_plan');
  const delivered = state.session.events.find(e => e.kind === 'coaching_delivered' && e.payload.plan_event_id === planEvent.id);
  const coaching = document.createElement('div'); coaching.className = 'coaching';
  coaching.textContent = delivered ? delivered.payload.actual_message : '질문을 기록하고 있습니다…'; card.append(coaching);
  const caution = document.createElement('p'); caution.className = 'caution'; caution.textContent = '현재 질문은 로컬 데모 규칙으로 제공됩니다. 독해 능력이나 답의 정오를 판정하지 않습니다.'; card.append(caution);
}
function renderTimeline() {
  const box = $('timeline'); box.replaceChildren(); const h = document.createElement('h3'); h.textContent = '이 회차의 기록'; box.append(h);
  for (const event of state.session.events) {
    const names = { submission: event.payload.phase === 'independent' ? '독립 풀이 제출' : '코칭 후 수정 제출', analysis: '분석 결과 기록', coaching_plan: '코칭 전략 선택', coaching_delivered: '질문 화면에 제공' };
    if (!names[event.kind]) continue;
    const row = document.createElement('div'); row.className = 'timeline-item'; const title = document.createElement('strong'); title.textContent = names[event.kind]; const date = document.createElement('small'); date.textContent = new Date(event.created_at).toLocaleString('ko-KR'); row.append(title, date); box.append(row);
  }
}
$('ink').addEventListener('pointerdown', e => { if (!state.session || state.session.closed_at) return; e.preventDefault(); $('ink').setPointerCapture(e.pointerId); const p = point(e); if (state.tool === 'eraser') return eraseNear(p); state.drawing = { tool: state.tool, points: [p] }; state.strokes.push(state.drawing); draw(); });
$('ink').addEventListener('pointermove', e => { if (!state.drawing) return; state.drawing.points.push(point(e)); draw(); });
for (const type of ['pointerup', 'pointercancel']) $('ink').addEventListener(type, () => { if (state.drawing) { state.drawing = null; saveDraft(); } });
document.querySelectorAll('.tool').forEach(b => b.onclick = () => { state.tool = b.dataset.tool; document.querySelectorAll('.tool').forEach(x => x.classList.toggle('active', x === b)); });
$('undo').onclick = () => { state.strokes.pop(); draw(); saveDraft(); };
for (const id of ['answer', 'note', 'response']) $(id).addEventListener('input', saveDraft);
$('submit').onclick = async () => {
  if (!state.session || state.session.closed_at) return;
  $('submit').disabled = true;
  try {
    state.session = await post(`/api/sessions/${state.session.id}/submit`, { answer: $('answer').value, note: $('note').value, response: $('response').value, strokes: state.strokes });
    localStorage.removeItem(draftKey()); render(); toast('풀이를 기록했습니다.');
  } catch (e) { toast(e.message); } finally { $('submit').disabled = !!state.session.closed_at; }
};
$('close-session').onclick = async () => { try { state.session = await post(`/api/sessions/${state.session.id}/close`); localStorage.removeItem(draftKey()); render(); await refreshLists(); toast('회차를 마쳤습니다.'); } catch (e) { toast(e.message); } };
$('new-session').onclick = () => { state.session = null; $('work').hidden = true; $('empty').hidden = false; renderLists(); toast('연습 지문을 선택해 주세요.'); };
Promise.all([api('/api/passages'), api('/api/sessions')]).then(([passages, sessions]) => { state.passages = passages; state.sessions = sessions; renderLists(); if (sessions.length) openSession(sessions[0].id); }).catch(e => toast(e.message));
