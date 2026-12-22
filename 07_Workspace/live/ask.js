'use strict';
// The request page and the settings page. Everything shown comes from EIC; this file only draws it and sends back what the user says.
const main = document.getElementById('main');
const esc = (v) => String(v ?? '').replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;').replaceAll('"', '&quot;');
const icon = (name, size = 18) =>
  `<svg width="${size}" height="${size}" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">${icons[name]}</svg>`;
const UNSURE = { unsure: true };
const ORIGIN = {
  direct: 'You said so', stated: 'From your words', found: 'EIC found this', implied: 'EIC assumes this',
  'project settings': 'Your project settings', 'permanent settings': 'Your settings',
};
let bank = {}, sections = [], request = null, open = new Set(), busy = false, toastTimer;

function notice(text) {
  const t = document.getElementById('toast');
  t.textContent = text;
  t.style.opacity = 1;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => (t.style.opacity = 0), 5000);
}
async function api(path, body) {
  const r = await fetch('/api/understanding/' + path, body === undefined ? {} : { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
  const data = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(typeof data.detail === 'string' ? data.detail : 'EIC could not do that. Try again.');
  return data;
}

// ---- one control for each kind of setting, used on both pages

const other = (v) => (v && typeof v === 'object' && 'other' in v ? v.other : '');
const has = (list, v) => Array.isArray(list) && list.includes(v);

function control(q, value, uid) {
  const label = `aria-labelledby="${uid}-label"${q.help || q.example ? ` aria-describedby="${uid}-help"` : ''}`;
  if (q.kind === 'choice' || q.kind === 'scale') {
    const now = value === undefined ? '' : other(value) ? '~other' : value?.unsure ? '~unsure' : String(value);
    const rows = [['', 'Choose'], ...q.options, ...(q.kind === 'choice' && q.other ? [['~other', 'Something else']] : []), ['~unsure', 'Not sure yet']];
    return `<select ${label} data-part="main">${rows.map(([v, t]) => `<option value="${esc(v)}"${v === now ? ' selected' : ''}>${esc(t)}</option>`).join('')}</select>
      <input type="text" data-part="other" maxlength="300" aria-label="${esc(q.name)}, in your own words" placeholder="In your own words" value="${esc(other(value))}"${now === '~other' ? '' : ' hidden'}>`;
  }
  if (q.kind === 'many' || q.kind === 'pick') {
    const box = ([v, t]) => `<label class="tick"><input type="checkbox" value="${esc(v)}"${has(value, v) ? ' checked' : ''}>${esc(t)}</label>`;
    const own = Array.isArray(value) ? value.map(other).find(Boolean) || '' : '';
    const body = q.kind === 'many' ? `<div class="ticks">${q.options.map(box).join('')}</div>`
      : q.options.map(([group, list]) => {
          const n = list.filter(([v]) => has(value, v)).length;
          return `<details class="group"${n ? ' open' : ''}><summary>${esc(group)}${n ? ` <span class="tagline">${n} chosen</span>` : ''}</summary><div class="ticks">${list.map(box).join('')}</div></details>`;
        }).join('');
    return `<div role="group" ${label}>${body}${q.other ? `<input type="text" data-part="other" maxlength="300" aria-label="${esc(q.name)}, something else" placeholder="Something else" value="${esc(own)}">` : ''}</div>`;
  }
  if (q.kind === 'items') {
    const rows = [...(Array.isArray(value) ? value : []), {}];
    return `<div role="group" ${label} data-items>${rows.map((r) => itemRow(q, r)).join('')}</div>`;
  }
  if (q.kind === 'number') return `<div class="row"><input type="number" ${label} data-part="main" min="${q.low}" max="${q.high}" value="${esc(value?.unsure ? '' : value)}"><span class="sub">${esc(q.unit)}</span></div>`;
  if (q.kind === 'date') {
    const words = other(value);
    return `<div class="row wrap"><input type="date" ${label} data-part="main" value="${esc(words || value?.unsure ? '' : value)}"><input type="text" data-part="other" maxlength="100" aria-label="${esc(q.name)}, in words" placeholder="Or in words, such as each spring" value="${esc(words)}"></div>`;
  }
  return `<textarea ${label} data-part="main" rows="2" maxlength="4000">${esc(value?.unsure ? '' : value)}</textarea>`;
}
function itemRow(q, r) {
  return `<div class="item"><input type="text" data-col="text" maxlength="500" aria-label="${esc(q.name)}, one line" placeholder="${r.text ? '' : 'Add a line'}" value="${esc(r.text)}">${q.columns
    .map((c) => c.options.length
      ? `<select data-col="${c.id}" aria-label="${esc(c.name)}">${c.needed ? '' : '<option value=""></option>'}${c.options.map(([v, t]) => `<option value="${v}"${r[c.id] === v ? ' selected' : ''}>${esc(t)}</option>`).join('')}</select>`
      : `<input type="text" data-col="${c.id}" maxlength="300" aria-label="${esc(c.name)}" placeholder="${esc(c.name)}" value="${esc(r[c.id])}">`).join('')}</div>`;
}
/** What a control holds: null when it is empty, undefined when it is half filled in. */
function reading(q, root) {
  const at = (part) => root.querySelector(`[data-part="${part}"]`);
  const words = at('other')?.value.trim();
  if (q.kind === 'choice' || q.kind === 'scale') {
    const v = at('main').value;
    if (v === '~other') return words ? { other: words } : undefined;
    return v === '' ? null : v === '~unsure' ? UNSURE : q.kind === 'scale' ? Number(v) : v;
  }
  if (q.kind === 'many' || q.kind === 'pick') {
    const all = [...root.querySelectorAll('input[type=checkbox]:checked')].map((x) => x.value);
    if (words) all.push({ other: words });
    return all.length ? all : null;
  }
  if (q.kind === 'items') {
    const all = [...root.querySelectorAll('.item')].map((row) => {
      const out = {};
      row.querySelectorAll('[data-col]').forEach((x) => x.value.trim() && (out[x.dataset.col] = x.value.trim()));
      return out;
    }).filter((r) => r.text);
    return all.length ? all : null;
  }
  const v = at('main').value.trim();
  if (q.kind === 'date' && words) return { other: words };
  return v === '' ? null : q.kind === 'number' ? Number(v) : v;
}
const field = (q, value, uid, extra = '') => `<div class="field" data-setting="${q.id}"><p class="label" id="${uid}-label">${esc(q.ask)}</p>
  ${q.help || q.example ? `<p class="sub small" id="${uid}-help">${esc(q.help)}${q.help && q.example ? ' ' : ''}${q.example ? 'For example: ' + esc(q.example) : ''}</p>` : ''}
  ${control(q, value, uid)}${extra}</div>`;

// ---- the request page

async function start() {
  request = null;
  const past = await api('requests'), used = past.filter((r) => r.waiting).slice(0, 3);
  main.innerHTML = `<section class="hero"><h1>What do you want to get done?</h1>
    <p class="sub">Say it your way. EIC works out what it is for, and shows you what it understood.</p>
    <form id="newRequest"><label class="hidden" for="words">Your request</label>
    <textarea id="words" name="words" rows="4" maxlength="20000" required placeholder="Write a leaflet for my patients, because many of them skip the last dose"></textarea>
    <div class="between"><small>Everything stays on this computer.</small><button class="primary" type="submit">${icon('Send', 16)}Send</button></div></form></section>
    ${used.length ? `<section class="card"><h2>What happened when you used it?</h2><p class="sub">You see what EIC cannot. What you tell it decides what it learns.</p><ul class="past">${used.map((r) => `<li><a href="#${esc(r.id)}" data-do="tell">${esc(r.title)}</a></li>`).join('')}</ul></section>` : ''}
    ${past.length ? `<section><h2>Earlier requests</h2><ul class="past">${past.map((r) => `<li><a href="#${esc(r.id)}">${esc(r.title)}</a></li>`).join('')}</ul></section>` : ''}`;
  document.getElementById('words').focus();
}

const sure = (e) => (e.how === 'implied' || e.how === 'found' ? `, about ${Math.round(e.confidence * 100)}% sure` : '');
const entry = (e) => `<li class="entryRow" data-setting="${esc(e.id)}"><b>${esc(e.name)}</b><div><span class="says">${esc(e.says)}</span>
  <span class="origin ${esc(e.how.split(' ')[0])}" title="${esc(e.basis)}">${esc(ORIGIN[e.how] || e.how)}${sure(e)}${e.until ? `, until ${esc(e.until)}` : ''}</span></div>
  ${bank[e.id] ? `<button type="button" class="tiny stroke" data-do="edit" data-id="${esc(e.id)}" aria-label="Change ${esc(e.name)}">Change</button>` : '<span></span>'}</li>`;

function sentence(v) {
  const at = (id) => v.understood.find((e) => e.id === id);
  const bits = ['outcome', 'receiver', 'why', 'deadline'].map(at).filter(Boolean);
  return bits.length ? bits.map((e) => `<span><b>${esc(e.name)}:</b> ${esc(e.says)}</span>`).join('') : '<span>EIC could not read a goal from this yet. You can add it below.</span>';
}
const fold = (id, title, body, note = '') => `<details class="fold" data-fold="${id}"${open.has(id) ? ' open' : ''}><summary>${title}${note ? ` <span class="tagline">${note}</span>` : ''}</summary><div class="foldBody">${body}</div></details>`;

function draw(v, focus) {
  request = v;
  const q = v.question, last = v.review, addable = Object.values(bank).filter((x) => !v.understood.some((e) => e.id === x.id) && !['purposes', 'counts', 'keep', 'kind', 'want'].includes(x.id) && x.section !== 'authority');
  main.innerHTML = `<article>
    ${v.messages.map((m) => `<p class="said">${esc(m.text)}</p>`).join('')}
    ${q ? `<section class="card askCard" aria-label="A question"><h2>${icon('CircleHelp')}One question</h2><p class="sub">${esc(q.why)}</p>
      <form data-form="answer" data-id="${esc(q.setting)}">${field(bank[q.setting], v.understood.find((e) => e.id === q.setting)?.value, 'q')}
      <div class="row"><button class="primary" type="submit">Answer</button>${bank[q.setting].section === 'authority' ? '' : '<button type="button" class="stroke" data-do="unsure">Not sure</button>'}</div></form></section>` : ''}
    ${v.clashes.filter((c) => !q || c.says !== q.why).map((c) => `<p class="warn">${icon('CircleAlert')}${esc(c.says)}</p>`).join('')}
    ${v.offers.map((o) => `<div class="card"><p><b>EIC suggests:</b> ${esc(bank[o.id]?.name || o.id)}: ${esc(o.says || (typeof o.value === 'string' ? o.value : JSON.stringify(o.value)))}</p><p class="sub">${esc(o.basis)}. This is another way to the same end. EIC does not know that it is better.</p>
      <div class="row"><button class="primary" data-do="offer" data-id="${esc(o.id)}" data-source="${esc(o.by)}" data-yes="1">Yes</button><button class="stroke" data-do="offer" data-id="${esc(o.id)}" data-source="${esc(o.by)}">No</button></div></div>`).join('')}
    <section class="card"><h2>${icon('Eye')}What EIC understood</h2>${v.state !== 'open' ? `<p class="warn">${icon('CircleAlert')}<span>You ${v.state === 'paused' ? 'paused' : 'stopped'} this request. What was made is kept.</span> <button type="button" class="tiny stroke" data-do="goOn">Go on</button></p>` : ''}<p class="gist">${sentence(v)}</p>
      ${v.tasks?.tasks.length ? `<h3>The tasks in it</h3><ol>${v.tasks.tasks.map((t) => `<li>${esc(t.do)}${t.needs.length ? ` <small>after ${t.needs.join(' and ')}</small>` : ''}</li>`).join('')}</ol>${v.tasks.shared.length ? `<p class="sub">For all of them: ${v.tasks.shared.map(esc).join('; ')}.</p>` : ''}` : ''}
      ${v.changed ? `<p class="sub" id="changed">Your last change ${v.changed.new.length || v.changed.gone.length ? [v.changed.new.length ? `added: ${esc(v.changed.new.join('; ').toLowerCase())}` : '', v.changed.gone.length ? `took out: ${esc(v.changed.gone.join('; ').toLowerCase())}` : ''].filter(Boolean).join('. It ') : 'does not change what the result needs'}.</p>` : ''}
      ${fold('all', 'Understanding', `<ul class="entries">${v.understood.map(entry).join('')}</ul>
        ${v.assumed?.length ? `<h3>Not said, so EIC works with a guess</h3><ul class="entries">${v.assumed.map((a) => `<li class="entryRow" data-setting="${esc(a.id)}"><b>${esc(a.name)}</b><div><span class="says">${esc(a.says)}</span><span class="origin implied">Usual, about ${Math.round(a.chance * 100)}% likely</span></div><button type="button" class="tiny stroke" data-do="edit" data-id="${esc(a.id)}" aria-label="Set ${esc(a.name)}">Set</button></li>`).join('')}</ul>` : ''}
        <div class="add"><label for="addSetting">Add something</label><select id="addSetting"><option value="">Choose</option>${sections.map((s) => { const l = addable.filter((x) => x.section === s.id); return l.length ? `<optgroup label="${esc(s.name)}">${l.map((x) => `<option value="${x.id}">${esc(x.name)}</option>`).join('')}</optgroup>` : ''; }).join('')}</select></div>
        ${v.chart ? `<h3>The 28 dimensions EIC checks</h3><ul class="chart">${v.chart.filter((d) => d.state !== 'not touched').map((d) => `<li><b>${d.no}. ${esc(d.name)}</b><span class="origin ${d.state === 'known' ? 'direct' : 'implied'}">${esc(d.state)}</span><small>${esc(d.says.join('; ') || d.holds)}</small></li>`).join('')}</ul>
        <p class="sub small">Not touched by this request: ${v.chart.filter((d) => d.state === 'not touched').map((d) => esc(d.name.toLowerCase())).join(', ')}.</p>` : ''}
        <h3>Sides of reality around it</h3><ul class="chips">${v.reality.looked.map((d) => `<li title="${esc(d.considers)}">${esc(d.name)}${d.words.length ? ` <small>from ${esc(d.words.slice(0, 2).join(', '))}</small>` : ''}<button type="button" class="icon" data-do="dropSide" data-id="${esc(d.name)}" aria-label="Remove ${esc(d.name)}">${icon('X', 14)}</button></li>`).join('') || '<li>None stands out</li>'}</ul>
        <form data-form="side" class="row"><label class="hidden" for="side">Another side</label><input id="side" name="side" list="sides" maxlength="60" placeholder="Add another side, or your own" required><datalist id="sides">${v.reality.rest.map((n) => `<option value="${esc(n)}">`).join('')}</datalist><button class="stroke" type="submit">Add</button></form>
        ${v.rules.some((r) => r.applies !== 'this request') ? `<h3>Always holds</h3><ul>${v.rules.filter((r) => r.applies !== 'this request').map((r) => `<li>${esc(r.text)}</li>`).join('')}</ul>` : ''}
        <button type="button" class="stroke" data-do="confirm">${icon('Check', 16)}This is all right</button>`, `${v.understood.length} parts, all changeable`)}</section>
    ${(v.challenges || []).map((c) => `<p class="warn">${icon('CircleAlert')}<span>${esc(c.name)} is &ldquo;${esc(c.held)}&rdquo;${c.open ? ', which is only a guess' : ''}. ${c.says ? `Something else points to &ldquo;${esc(c.says)}&rdquo;: ` : ''}${esc(c.why)}.</span></p>`).join('')}
    <section class="card"><h2>${icon('ListChecks')}What the result needs to be of use</h2><p class="sub">EIC rehearsed the result being received, used and failing. These are estimates. Where it knows too little, it plays it safe.</p>
      <ul class="parts">${v.parts.slice(0, open.has('~parts') ? 99 : 5).map((p) => `<li><div><b>${esc(p.part)}</b><small>Without it: ${esc(p.risk.toLowerCase())}.${p.known ? ` ${esc(p.because)}.` : ''}</small></div><button type="button" class="tiny stroke" data-do="spare" data-id="${esc(p.id)}" aria-label="Not needed: ${esc(p.part)}">Not needed</button></li>`).join('') || '<li>Nothing beyond what you asked for.</li>'}</ul>
      ${v.parts.length > 5 && !open.has('~parts') ? `<button type="button" class="tiny" data-do="moreParts">Show ${v.parts.length - 5} more</button>` : ''}
      ${v.considered?.length ? `<p class="sub">Weighed and left out, because the rest matters more: ${v.considered.map((p) => esc(p.part.toLowerCase())).join('; ')}.</p>` : ''}
      ${v.terms?.length ? `<h3>What your answers ask of it</h3><ul>${v.terms.map((t) => `<li>${esc(t.part)}</li>`).join('')}</ul>` : ''}</section>
    <section class="card"><h2>${icon('ArrowUpRight')}Next</h2>
      <p>EIC does not write texts itself yet. Take this understanding with you, or let EIC check a draft against it.</p>
      <div class="row wrap"><button type="button" class="stroke" data-do="copy">${icon('Copy', 16)}Copy the understanding</button></div>
      ${fold('draft', 'Check a draft', `<form data-form="draft"><label for="draft">Paste the draft</label><textarea id="draft" name="draft" rows="6" maxlength="200000" required></textarea><button class="primary" type="submit">Rehearse it</button></form>${last ? review(last) : ''}`)}
      ${fold('work', 'Let EIC design a system', `<p class="sub">For systems written down as records, moves, limits and purposes. EIC proves that the design holds or says that none can.</p><label for="system">Description file</label><input id="system" type="file" accept="application/json,.json"><div id="worked" role="status"></div>`)}
      ${fold('outcome', 'Tell EIC how it went', `<form data-form="outcome"><fieldset><legend>Did it do what it was for?</legend>${[['yes', 'Yes'], ['partly', 'Partly'], ['no', 'No']].map(([k, t]) => `<label class="tick"><input type="radio" name="worked" value="${k}" required${v.outcome?.worked === k ? ' checked' : ''}>${t}</label>`).join('')}</fieldset>
        <label for="note">What did you see happen?</label><textarea id="note" name="note" rows="2" maxlength="1000">${esc(v.outcome?.note)}</textarea>
        <label for="think">Why do you think it happened?</label><textarea id="think" name="think" rows="2" maxlength="1000">${esc(v.believed)}</textarea>
        <label for="need">Which part do you think was missing?</label><select id="need" name="need"><option value="">None of these, or nothing</option>${[...v.parts, ...(v.considered || [])].map((p) => `<option value="${esc(p.id)}">${esc(p.part)}</option>`).join('')}</select>
        <button class="primary" type="submit">Save</button></form>${v.outcome?.rival ? `<p class="sub">What you saw points more to another part: ${esc([...v.parts, ...(v.considered || [])].find((p) => p.id === v.outcome.rival)?.part || v.outcome.rival)}. EIC keeps both.</p>` : ''}`, v.outcome ? 'saved' : '')}</section>
    <form data-form="say" class="reply"><label class="hidden" for="say">Correct or add something</label><textarea id="say" name="say" rows="1" maxlength="20000" required placeholder="Correct it, or ask for something new"></textarea><button class="primary" type="submit" aria-label="Send">${icon('Send', 16)}</button></form>
  </article>`;
  if (focus) (main.querySelector(focus) || main).focus({ preventScroll: focus === '#main' });
}
const review = (r) => `<div class="review" tabindex="-1" id="review"><h3>${r.back.length ? 'Go back to these first' : 'Nothing stands out as missing'}</h3><ul>${r.back.slice(0, 8).map((b) => `<li><b>${esc(b.do)}</b><small>${esc(b.because)}</small></li>`).join('')}</ul>
  <p class="sub">${r.ease.words} words, ${r.ease.a_sentence} in a sentence.${r.ease.hard.length ? ' Words a newcomer may not know: ' + esc(r.ease.hard.join(', ')) + '.' : ''} EIC looks for signs of each part. It does not judge whether the content is true.</p></div>`;

function result(r) {
  const says = { finished: 'Finished. Both checks passed.', waiting: 'The design holds. It is finished when you say so.', impossible: 'No design can do this.', 'not found': 'EIC found no design in the time it had.', 'fails in use': 'The design holds, but not when what you expect in use happens.', 'fails the check': 'The separate checker does not agree.', unchecked: 'The design still has to be checked.' };
  return `<h3>${esc(says[r.state] || r.state)}</h3>${r.question?.says && r.state !== 'waiting' && r.state !== 'finished' ? `<p>${esc(r.question.says)}</p>` : ''}${r.cannot ? `<p>${esc(r.cannot.says)}</p>` : ''}${(r.fails || []).map((f) => `<p>${esc(f.says)}</p>`).join('')}${r.changes ? `<ul>${[].concat(r.changes).map((c) => `<li>${esc(typeof c === 'string' ? c : JSON.stringify(c))}</li>`).join('')}</ul>` : ''}`;
}

// ---- the settings page

async function settings(keep) {
  const s = await api('settings');
  drawSettings(s, keep);
}
const USE = { now: 'EIC uses this', ready: 'Used once a live system is connected', saved: 'Saved, not used yet' };
function drawSettings(s, keep) {
  request = null;
  const at = keep && document.activeElement?.closest?.('.field')?.dataset.setting;
  main.innerHTML = `<h1>Your settings</h1><p class="sub">They hold for every request, until you say otherwise in one. Nothing here has to be filled in. Changes are saved as you make them.</p>
    ${s.suggested.map((p) => `<div class="card"><p><b>${esc(bank[p.id].name)}:</b> ${esc(show(bank[p.id], p.value))}</p><p class="sub">${esc(p.why)}. Make it permanent?</p><div class="row"><button class="primary" data-do="suggest" data-id="${esc(p.id)}" data-source="${esc(p.source)}" data-yes="1">Yes</button><button class="stroke" data-do="suggest" data-id="${esc(p.id)}" data-source="${esc(p.source)}">No</button></div></div>`).join('')}
    ${s.clashes.map((c) => `<p class="warn">${icon('CircleAlert')}${esc(c.says)}</p>`).join('')}
    ${sections.filter((x) => x.permanent && x.id !== 'history').map((x) => {
      const list = Object.values(bank).filter((q) => q.section === x.id && s.asked.includes(q.id));
      const n = list.filter((q) => q.id in s.answers).length;
      return `<details class="fold setting" data-fold="s-${x.id}"${open.has('s-' + x.id) ? ' open' : ''}><summary><span><b>${esc(x.name)}</b><small>${esc(x.about)}</small></span><span class="tagline">${n} of ${list.length}</span></summary><div class="foldBody">${list.map((q) => field(q, s.answers[q.id], 's-' + q.id, `<p class="use ${q.effect}">${USE[q.effect]}${q.changes ? '. ' + esc(q.changes) : ''}</p>`)).join('')}</div></details>`;
    }).join('')}
    <details class="fold setting" data-fold="s-history"${open.has('s-history') ? ' open' : ''}><summary><span><b>Experience</b><small>What EIC has learned from working with you.</small></span></summary><div class="foldBody">
      <p>${s.learned.requests} earlier requests kept. Its readings were right ${s.learned.readings_right} times and wrong ${s.learned.readings_wrong} times.</p>
      ${s.learned.went_wrong.length ? `<h3>What went wrong before</h3><ul>${s.learned.went_wrong.map((n) => `<li>${esc(n)}</li>`).join('')}</ul>` : ''}
      ${s.learned.dimensions.length ? `<h3>Sides of reality added</h3><p>${esc(s.learned.dimensions.join(', '))}</p>` : ''}
      <button type="button" class="stroke" data-do="forget">Forget all of this</button></div></details>`;
  if (at) main.querySelector(`.field[data-setting="${at}"] :is(select, textarea, input)`)?.focus();
}
function show(q, v) {
  const one = (x) => other(x) || Object.fromEntries((q.kind === 'pick' ? q.options.flatMap((g) => g[1]) : q.options).map(([a, b]) => [a, b]))[String(x)] || x;
  return Array.isArray(v) ? v.map((x) => x.text || one(x)).join('; ') : one(v);
}

// ---- what the user does

async function act(run) {
  if (busy) return;
  busy = true;
  main.setAttribute('aria-busy', 'true');
  try {
    await run();
  } catch (e) {
    notice(e.message);
  } finally {
    busy = false;
    main.removeAttribute('aria-busy');
  }
}
const step = (path, body, focus) => act(async () => draw(await api(`requests/${encodeURIComponent(request.id)}/${path}`, body), focus));
const remember = () => main.querySelectorAll('details[data-fold]').forEach((d) => (d.open ? open.add(d.dataset.fold) : open.delete(d.dataset.fold)));

function editor(id, value, host) {
  const q = bank[id];
  const form = document.createElement('form');
  form.dataset.form = 'correct';
  form.dataset.id = id;
  form.className = 'editor';
  const own = request.understood.find((e) => e.id === id)?.how === 'direct';
  form.innerHTML = `${field(q, value, 'e')}<p class="use ${q.effect}">${USE[q.effect]}</p><div class="row"><button class="primary" type="submit">Save</button>${own ? '<button type="button" class="stroke" data-do="undo">Take my answer back</button>' : ''}<button type="button" class="stroke" data-do="cancel">Cancel</button></div>`;
  host.after(form);
  form.querySelector('select, input:not([hidden]), textarea').focus();
}

main.addEventListener('submit', (event) => {
  event.preventDefault();
  const f = event.target;
  remember();
  if (f.id === 'newRequest')
    return act(async () => {
      const v = await api('requests', { text: f.words.value.trim() || ' ' });
      history.pushState(null, '', '#' + v.id);
      draw(v, '#main');
      window.scrollTo(0, 0);
    });
  const id = f.dataset.id;
  if (f.dataset.form === 'answer' || f.dataset.form === 'correct') {
    const value = reading(bank[id], f);
    if (value === null || value === undefined) return notice('Fill in an answer first.');
    return step(f.dataset.form === 'answer' && request.question.setting === id && !['about', 'forbid'].includes(id) ? 'answer' : 'correct', { id, value }, f.dataset.form === 'correct' ? `[data-do="edit"][data-id="${id}"]` : '#main');
  }
  if (f.dataset.form === 'side') return step('dimension', { name: f.side.value, matters: true }, '#side');
  if (f.dataset.form === 'draft') return step('rehearse', { text: f.draft.value }, '#review');
  if (f.dataset.form === 'outcome')
    return act(async () => {
      const v = await api(`requests/${request.id}/outcome`, { worked: f.worked.value, need: f.need.value, note: f.note.value.trim(), think: f.think.value.trim() });
      draw(v, '#main');
      notice(v.new_dimension ? `Saved. EIC made a new side of reality from this: ${v.new_dimension}.` : 'Saved. EIC weighs this from now on.');
    });
  if (f.dataset.form === 'say')
    return act(async () => {
      const before = request.id, v = await api(`requests/${request.id}/say`, { text: f.say.value });
      const list = await api('requests');
      if (list[0] && list[0].id !== before && v.messages.length === request.messages.length) location.hash = list[0].id;
      else draw(v, '#main');
    });
});

main.addEventListener('click', (event) => {
  const b = event.target.closest('[data-do]');
  if (!b) return;
  remember();
  const { id, source, yes } = b.dataset;
  const run = {
    edit: () => { main.querySelector('.editor')?.remove(); editor(id, request.understood.find((e) => e.id === id)?.value, b.closest('.entryRow')); },
    cancel: () => b.closest('form').remove(),
    undo: () => step('correct', { id: b.closest('form').dataset.id, value: null }, '#main'),
    unsure: () => step('answer', { id: request.question.setting, value: UNSURE }, '#main'),
    confirm: () => step('confirm', {}, '#main').then(() => notice('Thank you. EIC keeps this for requests like it.')),
    goOn: () => step('say', { text: 'Go on.' }, '#main'),
    dropSide: () => step('dimension', { name: id, matters: false }, '#side'),
    spare: () => step('spare', { need: id }, '#main'),
    tell: () => open.add('outcome'),
    moreParts: () => { open.add('~parts'); draw(request); },
    offer: () => step('offer', { id, source, yes: Boolean(yes) }, '#main'),
    copy: () => act(async () => { await navigator.clipboard.writeText((await api(`requests/${request.id}/brief`)).text); notice('Copied. You can paste it anywhere.'); }),
    suggest: () => act(async () => drawSettings(await api('settings/suggestion', { id, source, yes: Boolean(yes) }))),
    forget: () => {
      if (b.dataset.sure) return act(async () => { drawSettings(await api('settings/forget', {})); notice('Forgotten. Your settings are still there.'); });
      b.dataset.sure = 1;
      b.textContent = 'Yes, forget all of it';
    },
  }[b.dataset.do];
  run?.();
});

main.addEventListener('change', (event) => {
  const t = event.target;
  if (t.id === 'addSetting' && t.value) {
    main.querySelector('.editor')?.remove();
    return editor(t.value, undefined, t.closest('.add'));
  }
  if (t.id === 'system' && t.files[0])
    return act(async () => {
      let description;
      try { description = JSON.parse(await t.files[0].text()); } catch { throw new Error('This file is not a JSON description.'); }
      document.getElementById('worked').textContent = 'EIC is working on it. This can take as long as you allowed.';
      const v = await api(`requests/${request.id}/work`, { description });
      document.getElementById('worked').innerHTML = result(v.result);
    });
  const f = t.closest('.field');
  if (!f) return;
  const q = bank[f.dataset.setting];
  if (t.dataset.part === 'main' && (q.kind === 'choice')) {
    const own = f.querySelector('[data-part="other"]');
    own.hidden = t.value !== '~other';
    if (!own.hidden) return own.focus();
  }
  if (t.dataset.col === 'text' && t.value.trim() && !t.closest('.item').nextElementSibling) t.closest('[data-items]').insertAdjacentHTML('beforeend', itemRow(q, {}));
  if (request || t.closest('form')) return;
  const value = reading(q, f);
  if (value === undefined) return;
  remember();
  act(async () => {
    const s = await api('settings', { id: q.id, value });
    if (q.kind === 'choice') drawSettings(s, true);                    // another question may hang on it
    else main.querySelector(`[data-fold="s-${q.section}"] > summary .tagline`).textContent = `${Object.values(bank).filter((x) => x.section === q.section && s.asked.includes(x.id) && x.id in s.answers).length} of ${Object.values(bank).filter((x) => x.section === q.section && s.asked.includes(x.id)).length}`;
    notice('Saved');
  });
});
main.addEventListener('keydown', (event) => {
  if (event.key === 'Enter' && (event.ctrlKey || event.metaKey) && event.target.matches('#words, #say')) event.target.form.requestSubmit();
});

async function route() {
  const at = decodeURIComponent(location.hash.slice(1));
  document.querySelectorAll('[data-page]').forEach((a) => (a.dataset.page === (at === 'settings' ? 'settings' : 'ask') ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current')));
  if (at === 'settings') return settings();
  if (/^request:\d+$/.test(at)) return draw(await api('requests/' + encodeURIComponent(at)), '#main');
  return start();
}
const go = () => act(route);
window.addEventListener('hashchange', go);
window.addEventListener('popstate', () => request && !location.hash && go());
act(async () => {
  const b = await api('questions');
  sections = b.sections;
  bank = Object.fromEntries(b.questions.map((q) => [q.id, q]));
  await route();
});
