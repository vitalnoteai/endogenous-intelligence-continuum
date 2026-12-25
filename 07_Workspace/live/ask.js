'use strict';
// One conversation with EIC. The page shows what the system understood, what it lacks and how well it knows the answer.
const talk = { items: [], at: -1, rows: [['', '']], inside: null, wrong: null, loaded: false, poll: 0 };
const asking = () => selected?.name === 'eic.request';
const here = () => talk.items[talk.at];
const settled = ['delivered', 'confirmed', 'refuted', 'recheck'];
const percent = (v) => (v == null ? '' : Math.round(100 * v) + '%');
const capital = (v) => String(v || '').replace(/^./, (c) => c.toUpperCase());

async function send(skill, body) {
  const reply = await fetch('/api/skills/' + skill, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ project: currentProject, ...body }),
  });
  const data = await reply.json();
  if (!reply.ok) throw new Error(data.detail || 'EIC did not answer.');
  return data.result.data;
}

// Each request stays with the project it was asked in, whichever project is open now.
const about = (item, body) => send('eic.request', { project: item.project, regarding: item.id, ...body });

function shown(rows) {
  return rows.map((r) => r.map((v) => v.trim())).filter((r) => r[0] && r[1]);
}

function tag(item) {
  const v = item.view;
  if (!v) return '';
  if (v.status === 'confirmed') return `<span class="tag good">${icon('CircleCheck', 14)}You confirmed this</span>`;
  if (v.status === 'refuted') return `<span class="tag warn">${icon('CircleAlert', 14)}You marked this wrong. EIC is learning from it.</span>`;
  if (v.basis?.skill) return `<span class="tag">${icon('Plug', 14)}Answered by ${esc(v.basis.skill)}</span>`;
  if (v.basis?.standing === 'told') return `<span class="tag good">${icon('CircleCheck', 14)}You gave this answer</span>`;
  if (v.status === 'recheck' || v.basis?.standing === 'withdrawn') return `<span class="tag warn">${icon('CircleAlert', 14)}In doubt · ${percent(v.confidence)} sure</span>`;
  if (v.verified) return `<span class="tag good">${icon('BadgeCheck', 14)}Tested method · ${percent(v.confidence)} sure</span>`;
  if (v.basis?.standing === 'thought out') return `<span class="tag ${v.confidence >= 0.8 ? 'good' : v.confidence >= 0.5 ? '' : 'warn'}">${icon(v.confidence >= 0.8 ? 'CircleCheck' : v.confidence >= 0.5 ? 'CircleHelp' : 'CircleAlert', 14)}${percent(v.confidence)} sure</span>`;
  return `<span class="tag warn">${icon('CircleAlert', 14)}${v.basis?.standing === 'guess' ? 'Only a guess' : 'Provisional'} · ${percent(v.confidence)} sure</span>`;
}

// Answers come as text with simple marks. Everything is escaped before any mark is turned into a tag.
function written(text) {
  const inline = (s) => esc(s).replace(/`([^`]+)`/g, '<code>$1</code>').replace(/\*\*(?=\S)([^*]+?)\*\*/g, '<b>$1</b>').replace(/(^|[\s(])\*(?=\S)([^*\n]+?)\*(?=[\s).,;:!?]|$)/g, '$1<i>$2</i>');
  return String(text).split(/^```[^\n]*\n([\s\S]*?)^```[^\n]*$/m).map((part, i) => {
    if (i % 2) return `<pre class="code">${esc(part.replace(/\n$/, ''))}</pre>`;
    let out = '', list = '';
    const close = () => { if (list) out += `</${list}>`; list = ''; };
    for (const line of part.split('\n')) {
      const item = line.match(/^\s*(?:([-*•])|(\d+)[.)])\s+(.*)$/), head = line.match(/^#{1,6}\s+(.*)$/);
      if (item) {
        const kind = item[1] ? 'ul' : 'ol';
        if (list !== kind) { close(); out += kind === 'ol' ? `<ol start="${item[2]}">` : '<ul>'; list = kind; }
        out += `<li>${inline(item[3])}</li>`;
      } else {
        close();
        if (head) out += `<h4>${inline(head[1])}</h4>`;
        else if (line.trim()) out += `<p>${inline(line)}</p>`;
      }
    }
    close();
    return out;
  }).join('');
}

// What EIC has done for a request so far, one line for each step, in the order in which it happened.
const DID = { survey: 'Measured what the files hold', outline: 'Took the work apart', part: 'Wrote a function and tried it out', version: 'Wrote, ran and mended the program for the whole work', target: 'Settled how the results are measured', agreement: 'Held two methods against each other', understanding: 'Understood', 'look up': 'Looked up', compute: 'Wrote and ran a program', tool: 'Used a tool it made', skill: 'Used a skill', draft: 'Wrote an answer', opinion: 'Worked it out again, step by step', prove: 'Tested the result against your request', rule: 'Looked for the rule behind your examples', examples: 'Tried its reading on your own examples', explore: 'Tried out how it works', mend: 'Put faults right', guess: 'First thought', check: 'Checked the answer', measure: 'Measured the answer', gap: 'Found what is missing' };
function trail(v) {
  const said = (s) => {
    const about = s.how === 'check' || s.how === 'measure' ? (s.status === 'passed' ? 'It holds.' : (s.faults || []).join(' ')) : s.how === 'draft' ? s.result || '' : [s.what, s.result && s.how !== 'understanding' ? '→ ' + s.result : s.status === 'nothing' ? '→ nothing found' : s.status === 'failed' ? '→ it did not work' : ''].filter(Boolean).join(' ');
    return `<li class="${['failed', 'nothing', 'refuted'].includes(s.status) ? 'missed' : ''}"><b>${DID[s.how] || esc(capital(s.how))}</b> <span>${esc(about.length > 260 ? about.slice(0, 260) + '…' : about)}</span></li>`;
  };
  return (v.steps || []).length ? `<ol class="trail">${v.steps.map(said).join('')}</ol>` : '';
}

function editor(id, rows) {
  return `<div class="pairs" id="${id}"><div class="pairHead" aria-hidden="true"><span>Request</span><span>Right answer</span></div>${rows
    .map(
      (r, i) => `<div class="pair"><textarea rows="2" data-row="${i}" data-side="0" aria-label="Example ${i + 1}, request">${esc(r[0])}</textarea>
      <textarea rows="2" data-row="${i}" data-side="1" aria-label="Example ${i + 1}, right answer">${esc(r[1])}</textarea></div>`,
    )
    .join('')}</div><div class="row pairTools">${btn('moreRows', 'Add a row', 'Plus', 'stroke tiny')}
    <label class="stroke tiny fileButton">${icon('Paperclip', 15)}Load from a file<input type="file" id="pairFile" accept=".json,.csv,.tsv,.txt"></label></div>`;
}

function reply(item, open) {
  const v = item.view;
  if (item.error) return `<p role="alert" class="amber">${esc(item.error)}</p>`;
  if (!v || v.status === 'open')
    return `${v && open ? trail(v) : ''}<p class="line mint working">${icon('Loader')}<span>${esc(v?.doing?.length ? capital([...new Set(v.doing)].join(', and ')) + '…' : v?.change?.missing && v.change.missing !== 'Nothing: a tested method already exists.' ? 'Working it out. ' + v.change.missing : 'Reading your request…')}</span></p>${open && item.id ? `<div class="row">${btn('stop', 'Stop', 'X', 'stroke tiny')}</div>` : ''}`;
  if (v.status === 'stopped') return `<p>Stopped. EIC keeps what it learned here.</p>${open ? `<div class="row">${btn('goOn', 'Keep looking', '', 'stroke')}</div>` : ''}`;
  if (v.status === 'waiting') {
    const fits = skills.find((s) => s.name === v.wanted?.skill), broken = v.gap?.includes('fault');
    return `<p>${esc(v.question)}</p>` + (open ? editor('teach', talk.rows) + `<div class="row">${btn('teach', 'Teach EIC', 'Send', 'primary')}${v.guess ? btn('settle', 'Answer with the best guess', '', 'stroke') : ''}${broken || v.truth?.['examples known'] >= 4 ? btn('goOn', broken ? 'Try again' : 'Keep looking', '', 'stroke') : ''}${fits ? btn('choose', 'Open ' + fits.title, 'Plug', 'stroke', fits.name) : ''}${btn('stop', 'Stop', '', 'stroke')}</div>` : '');
  }
  const long = v.answer.length > 90 || v.answer.includes('\n');
  const thought = v.basis?.standing === 'thought out';
  let out = `<div class="said ${long ? 'long' : ''}${thought ? ' written' : ''}">${(thought ? written(v.answer) : esc(v.answer)) || '<i>(an empty answer)</i>'}</div><div class="row marks">${tag(item)}${thought ? `<span class="hint">${esc(v.basis.method)}</span>` : ''}</div>`;
  out += handed(item);
  if (v.note && v.status !== 'confirmed') out += `<p class="hint">${esc(v.note)}</p>`;
  if (open && ['delivered', 'recheck'].includes(v.status))
    out += talk.wrong === item.id
      ? `<div class="entry"><label for="truth">The right answer, if you know it</label><textarea id="truth" rows="2"></textarea></div>
         <div class="entry"><label for="remark">What is wrong with this one, in your own words</label><textarea id="remark" rows="2"></textarea></div>
         <div class="row">${btn('tellWrong', 'Send correction', 'Send', 'primary')}${btn('dontKnow', 'I only know it is wrong', '', 'stroke')}</div>`
      : `<div class="row">${btn('right', 'This is right', 'Check', 'stroke tiny')}${btn('wrong', 'This is wrong', 'X', 'stroke tiny')}</div>`;
  return out;
}

function conversation() {
  const log = talk.items
    .map(
      (item, i) => `<article class="turn ${i === talk.at ? 'now' : ''}"><button type="button" class="prompt" data-action="open" data-value="${i}" aria-label="Show what EIC understood">${esc(item.text)}</button>
      <div class="reply">${reply(item, i === talk.at)}</div></article>`,
    )
    .join('');
  return log || `<div class="welcome"><h1>What do you need?</h1><p>Write it in your own words. EIC works out what you need, goes several ways to an answer, checks it before you see it, and shows what it rests on. Tell it when it is wrong, and it finds out why.</p></div>`;
}

function converse() {
  el('thread').innerHTML = `<div id="talk" role="log" aria-live="polite">${conversation()}</div>
    <form class="draft talkBox" id="inputs"><label class="hidden" for="say">Your request</label>
    <textarea id="say" rows="2" maxlength="60000" placeholder="Write a request"></textarea>
    <p class="hint" id="attached" hidden></p>
    <div class="talkFoot"><label class="stroke tiny fileButton">${icon('Paperclip', 15)}Attach files<input type="file" id="attach" multiple></label><details id="ahead"><summary>Add examples</summary>${editor('first', [['', ''], ['', '']])}</details>
    <button class="primary" id="submit" type="submit" title="Stays on this computer">${icon('Send', 16)}Ask</button></div></form>`;
  el('inputs').onsubmit = ask;
  el('say').onkeydown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) {
      e.preventDefault();
      el('inputs').requestSubmit();
    }
  };
  if (!talk.loaded) recall();
}

function redraw(scroll) {
  if (!asking() || !el('talk')) return;
  const live = document.activeElement?.closest?.('#talk [data-row], #truth, #remark') && document.activeElement, said = ['truth', 'remark'].map((id) => [id, el(id)?.value]);
  const spot = live && [live.dataset.row, live.dataset.side, live.id, live.selectionStart];
  el('talk').innerHTML = conversation();
  for (const [id, text] of said) if (text && el(id)) el(id).value = text;
  if (spot) {
    const back = spot[2] ? el(spot[2]) : document.querySelector(`#teach [data-row="${spot[0]}"][data-side="${spot[1]}"]`);
    back?.focus();
    back?.setSelectionRange?.(spot[3], spot[3]);
  }
  if (scroll) document.querySelector('.turn.now')?.scrollIntoView({ block: here()?.view?.question ? 'start' : 'nearest' });
  chrome();
  output();
}

async function recall() {
  talk.loaded = true;
  try {
    talk.inside = await send('eic.state', {});
    if (!talk.items.length) {
      talk.items = talk.inside.recent.map((r) => ({ id: r.id, project: currentProject, text: r.text, view: null, stub: r })).reverse();
      talk.at = -1;
      if (talk.items.length) await openItem(talk.items.length - 1);
    }
  } catch (error) {
    notice(error.message);
  }
}

async function openItem(index) {
  talk.at = index;
  talk.wrong = null;
  const item = here();
  tab = 'Request';
  if (item && item.id && !item.view) {
    for (const other of talk.items) if (other.stub && !other.view) other.view = { status: other.stub.status, answer: other.stub.answer, question: other.stub.question, confidence: other.stub.confidence, verified: other.stub.verified, basis: { standing: other.stub.standing, skill: other.stub.skill } };
    item.view = await about(item, { wait_seconds: 0 });
  }
  redraw(true);
  if (item?.view?.status === 'open') follow(item);
}

// EIC goes on working after it has asked a question, so the page goes on looking.
async function follow(item) {
  const started = Date.now(), turn = (item.turn = (item.turn || 0) + 1);
  let last = JSON.stringify(item.view);
  while (['open', 'waiting'].includes(item.view?.status) && Date.now() - started < (item.long || item.view.need?.files ? HOUR + 300 : 900) * 1000) {
    const open = item.view.status === 'open';
    if (!open) await new Promise((next) => setTimeout(next, 3000));
    if (item.turn !== turn) return;
    const view = await about(item, { wait_seconds: open ? 1 : 0 });
    if (open && view.status === 'open') await new Promise((next) => setTimeout(next, 300));
    if (item.turn !== turn) return;
    item.view = view;
    if (JSON.stringify(view) === last) continue;
    last = JSON.stringify(view);
    if (item === here()) keepRows();
    redraw(item === here());
  }
}

async function act(item, work) {
  item.error = '';
  try {
    item.view = await work();
    item.id = item.view.id;
    redraw(true);
    await follow(item);
  } catch (error) {
    item.error = error.message;
    redraw(true);
  }
}

const base64 = (file) => new Promise((done, failed) => {
  const reader = new FileReader();
  reader.onload = () => done(reader.result.slice(reader.result.indexOf(',') + 1));
  reader.onerror = () => failed(new Error(`${file.name} could not be read.`));
  reader.readAsDataURL(file);
});
const size = (n) => (n < 1000 ? n + ' bytes' : n < 1e6 ? Math.round(n / 1000) + ' kB' : (n / 1e6).toFixed(1) + ' MB');
const HOUR = 3600;

function named() {
  const files = [...el('attach').files];
  el('attached').hidden = !files.length;
  el('attached').textContent = files.length ? `${files.map((f) => f.name).slice(0, 6).join(', ')}${files.length > 6 ? ` and ${files.length - 6} more` : ''}. EIC works on this for up to an hour. You can leave this page and come back.` : '';
}

// The files that EIC made. They can only be saved, since nothing that a program wrote is opened as a page of this address.
const handed = (item) => (item.view.files?.length ? `<ul class="made">${item.view.files.map((f) => `<li><a download href="/api/work/${encodeURIComponent(item.project)}/${item.id}/${f.name.split('/').map(encodeURIComponent).join('/')}">${icon('Download', 15)}${esc(f.name)}</a> <span class="hint">${size(f.bytes)}</span></li>`).join('')}</ul>` : '');

async function ask(event) {
  event.preventDefault();
  const text = el('say').value.trim(), chosen = [...el('attach').files];
  if (!text) return el('say').focus();
  if (chosen.reduce((sum, f) => sum + f.size, 0) > 28e6) return notice('Attach at most 28 MB at a time.');
  const examples = shown([...document.querySelectorAll('#first .pair')].map((p) => [...p.querySelectorAll('textarea')].map((t) => t.value)));
  const item = { text, project: currentProject, view: null, long: chosen.length > 0 };
  talk.items.push(item);
  talk.at = talk.items.length - 1;
  talk.rows = [['', ''], ['', ''], ['', '']];
  talk.wrong = null;
  tab = 'Request';
  el('say').value = '';
  el('ahead').open = false;
  el('attach').value = '';
  named();
  redraw(true);
  act(item, async () => {
    const files = await Promise.all(chosen.map(async (f) => ({ name: f.name, base64: await base64(f) })));
    return send('eic.request', { request: text, examples: examples.map(([request, answer]) => ({ request, answer })), files, wait_seconds: 1, within_seconds: files.length ? HOUR : 300 });
  });
}

function keepRows() {
  document.querySelectorAll('#teach textarea').forEach((t) => (talk.rows[t.dataset.row][t.dataset.side] = t.value));
}

// Accepts JSON (pairs or {request, answer}), or lines and CSV with two columns.
function readPairs(text, name) {
  if (/\.json$/i.test(name) || /^\s*[[{]/.test(text)) {
    const data = JSON.parse(text);
    return (Array.isArray(data) ? data : data.examples || data.rows || Object.entries(data)).map((r) =>
      Array.isArray(r) ? [String(r[0]), String(r[1])] : [String(r.request ?? r.question ?? r.input ?? ''), String(r.answer ?? r.output ?? '')]);
  }
  const rows = [[]];
  let cell = '', quoted = false;
  const split = text.includes('\t') ? '\t' : ',';
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (quoted) {
      if (c === '"' && text[i + 1] === '"') cell += text[++i];
      else if (c === '"') quoted = false;
      else cell += c;
    } else if (c === '"' && !cell) quoted = true;
    else if (c === split || c === '\n') {
      rows.at(-1).push(cell.replace(/\r$/, ''));
      cell = '';
      if (c === '\n') rows.push([]);
    } else cell += c;
  }
  rows.at(-1).push(cell);
  return rows.filter((r) => r.length > 1 && r[0]).map((r) => [r.slice(0, -1).join(split), r.at(-1)]);
}

document.addEventListener('change', async (event) => {
  if (event.target.id === 'attach') return named();
  if (event.target.id !== 'pairFile' || !event.target.files.length) return;
  const file = event.target.files[0], box = event.target.closest('form') ? 'first' : 'teach';
  try {
    const pairs = readPairs(await file.text(), file.name).slice(0, 400);
    if (!pairs.length) throw new Error('No pairs found. Use two columns, or JSON with request and answer.');
    if (box === 'teach') {
      keepRows();
      talk.rows = [...shown(talk.rows), ...pairs];
      redraw();
    } else el('first').outerHTML = editor('first', pairs).split('</div><div class="row pairTools">')[0] + '</div>';
    notice(pairs.length + ' examples loaded');
  } catch (error) {
    notice(error.message);
  }
});

function askAction(action, value, control) {
  if (action === 'ask' || action === 'inside') {
    const skill = skills.find((s) => s.name === 'eic.request');
    if (!asking()) choose(skill);
    if (action === 'inside') {
      tab = 'Inside';
      pane(true);
      lookInside();
    } else if (value === 'new') {
      talk.at = -1;
      redraw();
      el('say').focus();
    }
    document.body.classList.remove('showNav');
    render();
    return true;
  }
  if (!asking()) return false;
  const item = here();
  switch (action) {
    case 'open':
      openItem(Number(value)).catch((e) => notice(e.message));
      return true;
    case 'moreRows':
      if (control.closest('form')) {
        const box = el('first'), n = box.querySelectorAll('.pair').length;
        box.insertAdjacentHTML('beforeend', `<div class="pair"><textarea rows="2" aria-label="Example ${n + 1}, request"></textarea><textarea rows="2" aria-label="Example ${n + 1}, right answer"></textarea></div>`);
      } else {
        keepRows();
        talk.rows.push(['', '']);
        redraw();
      }
      return true;
    case 'teach': {
      keepRows();
      const examples = shown(talk.rows).map(([request, answer]) => ({ request, answer }));
      if (!examples.length) return notice('Fill in a request and its right answer.'), true;
      talk.rows = [['', ''], ['', ''], ['', '']];
      item.view = { ...item.view, status: 'open', change: { missing: 'Learning from your examples.' } };
      redraw();
      act(item, () => about(item, { examples, wait_seconds: 1, within_seconds: 90 }));
      return true;
    }
    case 'settle':
      act(item, () => about(item, { settle: true, wait_seconds: 5, within_seconds: 30 }));
      return true;
    case 'goOn':
      item.view = { ...item.view, status: 'open', change: { missing: 'Going on with the search.' } };
      redraw();
      act(item, () => about(item, { wait_seconds: 1, within_seconds: 90 }));
      return true;
    case 'stop':
      act(item, () => about(item, { stop: true }));
      return true;
    case 'wrong':
      talk.wrong = item.id;
      redraw();
      el('truth').focus();
      return true;
    case 'right':
    case 'tellWrong':
    case 'dontKnow': {
      const [truth, remark] = action === 'tellWrong' ? ['truth', 'remark'].map((id) => el(id).value.trim()) : ['', ''];
      if (action === 'tellWrong' && !truth && !remark) return el('truth').focus(), true;
      talk.wrong = null;
      act(item, () => about(item, { outcome: { correct: action === 'right', answer: truth || null, remark: remark || null }, wait_seconds: 1 }));
      return true;
    }
    case 'tab':
      if (value === 'Inside') lookInside();
  }
  return false;
}

async function lookInside() {
  clearTimeout(talk.poll);
  try {
    talk.inside = await send('eic.state', {});
  } catch (error) {
    return notice(error.message);
  }
  if (asking() && tab === 'Inside') {
    output();
    talk.poll = setTimeout(lookInside, 2500);
  }
}

const block = (title, body) => (body ? `<section class="known"><h3>${title}</h3>${body}</section>` : '');

function requestPanel() {
  const v = here()?.view;
  if (!v?.meaning) return '<p class="hint">What EIC understands about a request appears here: the facts it read, what it lacks, how it will judge success, and the method it used.</p>';
  const m = v.meaning, facts_ = m.facts || [], b = v.basis || {};
  if (m.asks) return understoodPanel(v, m, b);
  return (
    block('What you mean', `<p>${esc(m.kind)}</p><p class="hint">Recognised as: ${esc(m.recognised)}</p>`) +
    block('What is true', (facts_.length ? table(facts_.map((f) => ({ fact: f.what, type: f.type, value: f.value }))) : '<p class="hint">The facts are read once there are a few examples to compare.</p>') +
      (v.truth?.['examples known'] != null ? `<p class="hint">${v.truth['examples known']} worked examples known for this kind of request</p>` : '')) +
    block('What you need', v.need?.result ? `<p>${esc(capital(v.need.result))}</p>` : '') +
    block('What must change', v.change ? `<p>${esc(v.change.missing)}</p>` : '') +
    block('How success is judged', v.success ? '<ul>' + v.success['judged by'].map((s) => `<li>${esc(capital(s))}</li>`).join('') + '</ul>' : '') +
    block('Method', b.standing === 'told' || b.standing === 'guess' ? `<p>${esc(b.method)}</p>` : b.method ? `<p class="equation">${esc(b.method)}</p><dl class="pairsOf"><dt>Checks it had never seen</dt><dd>${b['examples passed']} of ${b['examples withheld']} passed</dd>
      <dt>Second interpreter</dt><dd>${b['second interpreter agrees'] ? 'Reached the same answer' : 'Did not confirm the answer'}</dd>
      <dt>Your reports so far</dt><dd>${b['right so far']} right, ${b['wrong so far']} wrong</dd></dl>` : b.skill ? `<p>Used the skill ${esc(b.skill)}.</p>` : '')
  );
}

const points = (things) => (things?.length ? '<ul>' + things.map((t) => `<li>${esc(capital(t))}</li>`).join('') + '</ul>' : '');
const link = (s) => { const at = String(s).search(/https?:\/\/\S+$/); return at < 0 ? esc(s) : `<a href="${esc(s.slice(at))}" target="_blank" rel="noopener noreferrer">${esc(s.slice(0, at).trim() || s.slice(at))}</a>`; };

function understoodPanel(v, m, b) {
  const truth = v.truth || {}, programs = (v.steps || []).filter((s) => s.program), quotes = (v.steps || []).flatMap((s) => s.quotes || []);
  return (
    block('What you mean', `<p>${esc(m.asks)}</p>`) +
    block('What you need', [m.purpose, v.need?.result && 'As: ' + v.need.result].filter(Boolean).map((t) => `<p>${esc(capital(t))}</p>`).join('')) +
    block('What is true', points(truth.facts) + ((truth.found || []).length ? '<ul>' + truth.found.map((f) => `<li>${esc(f.what)} <span class="hint">${f.from.split('; ').map(link).join('; ')}</span></li>`).join('') + '</ul>' : '') || '<p class="hint">Nothing beyond the request itself.</p>') +
    block('What must change', v.change ? `<p>${esc(v.change.missing)}</p>` : '') +
    block('What a right answer must fulfil', points(v.success?.criteria) + (v.success?.['judged by'] ? `<p class="hint">Judged by ${esc(v.success['judged by'].join('; '))}</p>` : '')) +
    block('What the answer rests on', b.method ? `<p>${esc(b.method)}</p>` + ((b.lines || []).length ? table(b.lines.map((l) => ({ way: capital(l.ground), result: l.result, agrees: l.for ? 'yes' : 'no' }))) : '') : '') +
    block('Sources', (b.sources || []).some((s) => /https?:/.test(s)) ? '<ul>' + b.sources.map((s) => `<li>${link(s)}</li>`).join('') + '</ul>' + quotes.map((q) => `<blockquote>${esc(q.words)}</blockquote>`).join('') : '') +
    block('Words it searched for', b.searched?.length ? `<p class="hint">${esc(b.searched.join(' · '))}</p>` : '') +
    block('Programs it wrote', programs.map((s) => `<details><summary>${esc(s.what || 'Program')}</summary><pre class="code">${esc(s.program)}</pre></details>`).join('')) +
    block('Every step', trail(v))
  );
}

// What outcomes have taught: how far each way is trusted now, lessons that proved themselves, tools and standing practice.
function learntBlocks(e) {
  if (!e) return '';
  const standing = { qualified: 'Proved on the same case', unproved: 'Not proved yet', 'to think over': 'Being thought over', 'set aside': 'Did not help, not used', explained: 'Covered by another lesson', withdrawn: 'Withdrawn' };
  return (
    block('How far it trusts each way', e.ways.length ? table(e.ways.map((w) => ({ way: capital(w.way), right: `${w.right} of ${w.of}`, 'trusted before': percent(w['trusted before']), now: percent(w['trusted now']) }))) : '<p class="hint">No outcome has been reported yet. Tell EIC whether its answers were right, and this changes with each of them.</p>') +
    block('Lessons from mistakes', e.lessons.length ? '<ul>' + e.lessons.map((l) => `<li>${esc(l.lesson)} <span class="hint">${esc(standing[l.standing] || l.standing)}</span></li>`).join('') + '</ul>' : '') +
    block('Tools it made', e.tools.length ? table(e.tools.map((t) => ({ tool: t.name, 'what it does': t.about, 'right since': `${t['right since']} of ${t['right since'] + t['wrong since']}`, standing: capital(t.standing) }))) : '') +
    block('Goes straight to what worked for', points(e['standing orders']))
  );
}

function insidePanel() {
  const s = talk.inside;
  if (!s) return '<p class="hint">Reading the state of the system…</p>';
  const figure = (value, label) => `<div><b>${esc(value)}</b><small>${esc(label)}</small></div>`;
  const rows = [...s.functions].sort((a, b) => b.load - a.load);
  return (
    `<div class="figures">${figure(s.capabilities.qualified, 'tested methods')}${figure(s.examples, 'examples and outcomes')}${figure(s['shared parts'].length, 'shared parts')}${figure('v' + s.judgement.version, 'search judgement')}</div>` +
    learntBlocks(s.experience) +
    block('Load on each function', `<div class="meters" role="list">${rows
      .map((f) => {
        const short = f.margin < 0;
        return `<div role="listitem" title="${esc(capital(f.name))}: demand ${f.demand}, able to carry ${f.able}, unpaid debt ${f.debt}"><span>${esc(capital(f.name))}</span>
        <span class="meter ${short ? 'short' : ''}"><i style="width:${Math.max(1.5, Math.min(100, 100 * f.load))}%"></i></span><span>${percent(f.load)}${short ? ` ${icon('CircleAlert', 13)}short` : ''}</span></div>`;
      })
      .join('')}</div><p class="hint">Demand on each function as a share of what it can carry now. Above 100% it is short, and functions that depend on it weaken.</p>`) +
    block('Working on now', s['working on'].length ? '<ul>' + s['working on'].map((w) => `<li>${esc(capital(w))}</li>`).join('') + '</ul>' : '<p class="hint">Nothing is waiting. EIC is at rest.</p>') +
    block('Parts it built and reuses', s['shared parts'].length ? table(s['shared parts'].map((p) => ({ part: p.name, 'what it does': p.what, 'found in': p.uses + ' places' }))) : '<p class="hint">None yet. A part is named when several tested methods share it.</p>') +
    block('Gates', s.gates ? `<dl class="pairsOf"><dt>Can waiting work be served in time?</dt><dd>${s.gates.service.open ? 'Yes' : 'No, lower-value work is held back'}</dd>
      <dt>Is work closed as fast as it is opened?</dt><dd>${s.gates.stability.open ? 'Yes' : 'No, exploration is paused'}</dd><dt>Average forecast error</dt><dd>${s['forecast error']} (0 is perfect, 0.25 is guessing)</dd></dl>` : '')
  );
}

function talkOutput() {
  const tabs = [['Request', 'This request'], ['Inside', 'Inside EIC'], ['Skills', 'Skills']];
  const kept = el('output').querySelector('.canvasBody')?.scrollTop || 0;
  el('output').innerHTML = `<div class="canvas"><div class="tabs" role="tablist">${tabs.map(([k, name]) => `<button type="button" role="tab" aria-selected="${tab === k}" class="${tab === k ? 'on' : ''}" data-action="tab" data-value="${k}">${name}</button>`).join('')}</div>
    <div class="canvasBody">${tab === 'Skills' ? directory() : tab === 'Inside' ? insidePanel() : requestPanel()}</div></div>`;
  el('output').querySelector('.canvasBody').scrollTop = kept;
}

function talkTrack() {
  const v = here()?.view;
  const phase = !v ? 0 : v.status === 'confirmed' || v.status === 'refuted' ? 4 : settled.includes(v.status) ? 3 : v.meaning ? 1 : 0;
  return ['Understood', 'Worked out', 'Answered', 'Checked'].map((name, i) =>
    (i ? `<span class="chevron">${icon('ChevronRight', 14)}</span>` : '') + `<span class="step ${i < phase ? 'done' : i === phase ? 'on' : ''}" ${i === phase ? 'aria-current="step"' : ''}><span>${i < phase ? icon('Check', 13) : i + 1}</span><b>${name}</b></span>`).join('');
}
