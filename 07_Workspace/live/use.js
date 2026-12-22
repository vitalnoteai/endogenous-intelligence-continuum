'use strict';
// The part of the request page where a situation is worked out, a result goes out, and the person says how it did.
// Everything shown comes from EIC. ask.js calls start() and draw(); esc, icon, fold, act, notice and main are its own.
const use = (() => {
  const drafts = {}, told = new Set();
  let place = null, view = null, state = null, held = false, pending = null;

  async function call(path, body) {
    const r = await fetch('/api/use/' + path, body === undefined ? {} : { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
    const data = await r.json().catch(() => ({}));
    if (!r.ok) throw new Error(typeof data.detail === 'string' ? data.detail : 'EIC could not do that. Try again.');
    return data;
  }
  const on = (path, body) => call(`requests/${encodeURIComponent(view.id)}/${path}`, body);

  // ---- describing a situation

  const blank = () => ({ name: '', things: [{ name: '', count: 1 }], facts: [{ a: '', name: '', b: '' }], actions: [{ name: '', by: '', if1: '', is1: '1', if2: '', is2: '1', then1: '', to1: '1', then2: '', to2: '1' }], never: [{ fact: '', other: '' }], able: [] });
  const example = () => ({
    name: 'One key for the whole team',
    things: [{ name: 'person', count: 5 }, { name: 'key', count: 1 }],
    facts: [{ a: 'person', name: 'has', b: 'key' }],
    actions: [{ ...blank().actions[0], name: 'take', by: 'person', if1: 'has', is1: '', then1: 'has', to1: '1' }, { ...blank().actions[0], name: 'give back', by: 'person', if1: 'has', is1: '1', then1: 'has', to1: '' }],
    never: [{ fact: 'has', other: '' }], able: ['has'],
  });
  const draft = () => (drafts[view.id] ||= blank());
  const list = (d, key) => d[key].map((x) => x.name.trim()).filter(Boolean);
  const says = (d, name) => { const f = d.facts.find((x) => x.name.trim() === name); return f ? [f.a, f.name.trim(), f.b].filter(Boolean).join(' ') : name; };
  const pick = (path, now, options, first, label) => `<select data-at="${path}" aria-label="${esc(label)}"><option value="">${esc(first)}</option>${options.map(([v, t]) => `<option value="${esc(v)}"${v === now ? ' selected' : ''}>${esc(t)}</option>`).join('')}</select>`;
  const line = (path, now, label, hint) => `<input type="text" maxlength="60" data-at="${path}" aria-label="${esc(label)}" placeholder="${esc(hint)}" value="${esc(now)}">`;
  const yesNo = (path, now, label, yes, no) => `<select data-at="${path}" aria-label="${esc(label)}"><option value="1"${now ? ' selected' : ''}>${yes}</option><option value=""${now ? '' : ' selected'}>${no}</option></select>`;
  const group = (title, help, key, rows, more) => `<fieldset class="part"><legend>${title}</legend><p class="sub small">${help}</p>${rows.map((r, i) => `<div class="line">${r}${rows.length > 1 ? `<button type="button" class="icon" data-use="less" data-key="${key}" data-i="${i}" aria-label="Remove line ${i + 1}">${icon('X', 14)}</button>` : ''}</div>`).join('')}${more ? `<button type="button" class="tiny stroke" data-use="more" data-key="${key}">${more}</button>` : ''}</fieldset>`;

  function form() {
    const d = draft(), things = list(d, 'things').map((x) => [x, x]), facts = list(d, 'facts').map((x) => [x, says(d, x)]);
    return `<form data-use-form="work" class="situation"><p class="sub">Describe who and what is involved and which rules must hold. EIC works out how, and proves it or says that it cannot be done.</p>
      <div class="row wrap"><button type="button" class="stroke tiny" data-use="example">Fill in an example</button><button type="button" class="stroke tiny" data-use="empty">Clear</button></div>
      <label for="useName">What should it be called?</label><input id="useName" type="text" maxlength="60" data-at="name" value="${esc(d.name)}">
      ${group('Who and what is there?', 'One of a kind in the singular, and how many there really are.', 'things', d.things.map((t, i) => line(`things.${i}.name`, t.name, `Name ${i + 1}`, 'person') + `<input type="number" min="1" max="1000000000" data-at="things.${i}.count" aria-label="How many ${esc(t.name) || 'of these'}" value="${esc(t.count)}">`), 'Add another')}
      ${group('What can be true or not?', 'A short sentence, such as: person has key. The one named first knows it.', 'facts', d.facts.map((f, i) => pick(`facts.${i}.a`, f.a, things, 'Who', `Who, sentence ${i + 1}`) + line(`facts.${i}.name`, f.name, `Verb, sentence ${i + 1}`, 'has') + pick(`facts.${i}.b`, f.b, things, 'nothing else', `What, sentence ${i + 1}`)), 'Add a sentence')}
      ${group('What can be done?', 'Who does it, when it is possible now, and what changes.', 'actions', d.actions.map((a, i) => `<div class="deed"><div class="line">${pick(`actions.${i}.by`, a.by, things, 'Who', `Who does action ${i + 1}`)}${line(`actions.${i}.name`, a.name, `Name of action ${i + 1}`, 'take')}</div>
        ${[1, 2].map((n) => (n === 1 || a.if1 ? `<div class="line"><span>${n === 1 ? 'only if' : 'and if'}</span>${pick(`actions.${i}.if${n}`, a['if' + n], facts, 'nothing is required', `Condition ${n} of action ${i + 1}`)}${yesNo(`actions.${i}.is${n}`, a['is' + n], `Condition ${n} is`, 'is true', 'is not true')}</div>` : '')).join('')}
        ${[1, 2].map((n) => (n === 1 || a.then1 ? `<div class="line"><span>${n === 1 ? 'then' : 'and'}</span>${pick(`actions.${i}.then${n}`, a['then' + n], facts, n === 1 ? 'Choose what changes' : 'nothing else', `Change ${n} of action ${i + 1}`)}${yesNo(`actions.${i}.to${n}`, a['to' + n], `Change ${n} becomes`, 'becomes true', 'is no longer true')}</div>` : '')).join('')}</div>`), 'Add an action')}
      ${group('What may never happen?', 'EIC holds this in every situation it checks.', 'never', d.never.map((n, i) => pick(`never.${i}.fact`, n.fact, facts, 'Choose', `Rule ${i + 1}`) + pick(`never.${i}.other`, n.other, facts.filter(([v]) => v !== n.fact).map(([v, t]) => [v, 'together with: ' + t]), 'for two of them at once', `Rule ${i + 1}, how`)), 'Add a rule')}
      <fieldset class="part"><legend>What must always stay possible?</legend><div class="ticks">${facts.map(([v, t]) => `<label class="tick"><input type="checkbox" data-able="${esc(v)}"${d.able.includes(v) ? ' checked' : ''}>${esc(t)}</label>`).join('') || '<p class="sub">First fill in what can be true.</p>'}</div></fieldset>
      <button class="primary" type="submit">Work it out</button>
      <details><summary>Use a description file instead</summary><label for="useFile">A JSON file in EIC's own format</label><input id="useFile" type="file" accept="application/json,.json"></details></form>`;
  }
  /** The form as EIC's server takes it. Lines left empty are left out. */
  function situation() {
    const d = draft();
    const pairs = (a, f, v) => [1, 2].filter((n) => a[f + n] && (n === 1 || a[f + '1'])).map((n) => ({ fact: a[f + n], yes: Boolean(a[v + n]) }));
    const out = {
      name: d.name.trim(), things: d.things.filter((t) => t.name.trim()).map((t) => ({ name: t.name.trim(), count: Number(t.count) })),
      facts: d.facts.filter((f) => f.name.trim()).map((f) => ({ name: f.name.trim(), of: [f.a, f.b].filter(Boolean) })),
      actions: d.actions.filter((a) => a.name.trim()).map((a) => ({ name: a.name.trim(), by: a.by, needs: pairs(a, 'if', 'is'), sets: pairs(a, 'then', 'to') })),
      never: d.never.filter((n) => n.fact), able: d.able.filter((x) => list(d, 'facts').includes(x)),
    };
    const lacks = !out.name ? 'Give it a name.' : !out.things.length ? 'Say who or what is there.' : !out.facts.length || out.facts.some((f) => !f.of.length) || d.facts.some((f) => f.name.trim() && !f.a) ? 'Say what can be true, and of whom.'
      : !out.actions.length || out.actions.some((a) => !a.by || !a.sets.length) ? 'Say for every action who does it and what it changes.' : !out.never.length ? 'Say what may never happen.' : !out.able.length ? 'Say what must always stay possible.' : '';
    if (lacks) throw new Error(lacks);
    return out;
  }

  // ---- what EIC made of it

  const SAYS = {
    'not started': '', changed: 'Your answers changed after this was made. Let EIC work on it again.', stopped: 'EIC stopped before the end.', finished: 'Finished. You can take it out.', waiting: 'The design holds. It is finished when you say so.',
    impossible: 'EIC proved that no design can do this.', 'not found': 'EIC found no design in the time it had. That does not mean there is none.', 'fails in use': 'The design holds, but not when what is expected in real use happens.',
    'fails the check': 'The separate checker does not agree.', unchecked: 'The design still has to be checked.', 'turned down': 'You turned this down.',
  };
  const stepsOf = (s) => `${s.notes.length ? `<h4>Write this down first</h4><ul>${s.notes.map((n) => `<li>${esc(n[0].toUpperCase() + n.slice(1))}</li>`).join('')}</ul>` : ''}
    <h4>Then follow these steps</h4><ol class="steps">${s.moves.map((m) => `<li><b>${esc(m.name[0].toUpperCase() + m.name.slice(1))}</b>${m.new ? ' <span class="tagline">added by EIC</span>' : ''}<small>${m.who.length ? esc(m.who.join(' and ')) + (m.who.length > 1 ? ' together' : '') : 'Happens by itself'}${m.about.length ? ', about ' + esc(m.about.join(' and ')) : ''}${m.may_be_one.length ? '. The numbered ones may be one and the same' : ''}</small>
      <ul>${m.only_if.map((x) => `<li>Only if ${esc(x)}</li>`).join('')}${m.then.map((x) => `<li>Then ${esc(x)}</li>`).join('')}</ul></li>`).join('')}</ol>`;

  function made(s) {
    const r = s.report;
    if (r.state === 'not started') return '';
    const kept = s.held.files;
    return `<h3>${esc(SAYS[r.state] || r.state)}</h3>
      ${r.question?.says && !['waiting', 'finished'].includes(r.state) ? `<p>${esc(r.question.says)}</p>` : ''}${r.cannot ? `<p>${esc(r.cannot.says)}</p>` : ''}${(r.fails || []).map((f) => `<p>${esc(f.says)}</p>`).join('')}
      ${Object.keys(s.from_use).length ? `<p class="sub">EIC counts on this because of earlier results you reported: ${esc(Object.keys(s.from_use).map((k) => Object.fromEntries(s.risks)[k] || k).join('; ').toLowerCase())}.</p>` : ''}
      ${s.steps ? fold('use-steps', 'How it is done', stepsOf(s.steps), `${s.steps.moves.length} steps`) : ''}
      ${s.steps?.only_if.length ? `<p class="sub">It relies on this:</p><ul class="sub">${s.steps.only_if.map((x) => `<li>${esc(x[0].toUpperCase() + x.slice(1))}</li>`).join('')}</ul>` : ''}
      ${Object.keys(r.beyond || {}).length ? `<p class="sub">Checked with a few of each, not with ${esc(Object.entries(r.beyond).map(([k, n]) => `${n} ${k}`).join(', '))}. Larger numbers are not proven.</p>` : ''}
      ${kept ? `<p class="warn">${icon('CircleAlert')}<span>Not sent: ${esc(kept.why.join('; '))}.</span></p>` : ''}
      <div class="row wrap">${r.state === 'waiting' ? '<button type="button" class="primary" data-use="accept" data-yes="1">I say yes to this</button><button type="button" class="stroke" data-use="accept">No</button>' : ''}
      ${r.state === 'finished' && !s.results.some((x) => x.current) ? `<form data-use-form="send" class="row wrap"><button class="primary" type="submit">${icon('Send', 16)}Get the result</button><label class="ask">Ask me how it went in <input type="number" name="after" min="1" max="364" value="1" aria-label="Days until EIC asks"> days</label></form>` : ''}
      ${r.state === 'changed' ? '<button type="button" class="primary" data-use="again">Work on it again</button>' : ''}</div>`;
  }

  // ---- what is out, and how it did

  const three = (v, yes, no) => (v === null ? 'not known' : v ? yes : no);
  const when = (t) => new Date(t).toLocaleString([], { dateStyle: 'medium', timeStyle: 'short' });
  function out(x, s) {
    const late = !x.outcome && new Date(x.due) <= new Date(), path = `${s.folder}/${x.where}`;
    return `<section class="card" aria-label="Result ${esc(x.result)}"><h2>${icon('ArrowUpRight')}Result ${esc(x.result)}</h2>
      <dl class="reached"><dt>Delivered</dt><dd>${x.arrived ? 'yes, read back' : 'not known. EIC sends nothing more there until it is'}</dd><dt>Can be used</dt><dd>${three(x.usable, 'yes', 'no')}</dd><dt>Used</dt><dd>${three(x.used, 'yes', 'not yet')}</dd><dt>Worked</dt><dd>${esc(x.outcome || 'not known')}${!x.outcome && x.why_open && x.why_open !== 'no reading' ? `, ${esc(x.why_open)}` : ''}</dd></dl>
      ${x.arrived ? `<p class="row wrap"><a class="button" href="/api/use/requests/${encodeURIComponent(view.id)}/results/${encodeURIComponent(x.result)}" download>Download the file</a></p><p class="sub path">It is also here: ${esc(path)}</p>` : ''}
      ${x.outcome ? '' : `<p class="sub">EIC asks how it went from ${esc(when(x.due))}.</p>`}
      ${fold('use-told-' + x.result, x.outcome ? 'Correct what you said' : 'How did it go?', `<form data-use-form="report" data-result="${esc(x.result)}"><fieldset><legend>Did it do what it was for?</legend>${[['yes', 'Yes'], ['partly', 'Partly'], ['no', 'No'], ...(x.outcome ? [] : [['later', 'I have not used it yet'], ['broken', 'I cannot open or use it']])].map(([k, t]) => `<label class="tick"><input type="radio" name="worked" value="${k}" required>${t}</label>`).join('')}</fieldset>
        <label class="ask" data-only="later" hidden>Ask me again in <input type="number" name="ask_in" min="1" max="364" value="3" aria-label="Days until EIC asks again"> days</label>
        <div data-only="used" hidden><fieldset><legend>Did any of this happen while you used it?</legend><div class="ticks">${s.risks.map(([k, t]) => `<label class="tick"><input type="checkbox" name="saw" value="${esc(k)}">${esc(t)}</label>`).join('')}</div><label class="tick"><input type="checkbox" name="rest">I am sure the ones I left open did not happen</label></fieldset>
        <label for="note-${esc(x.result)}">What did you see happen?</label><textarea id="note-${esc(x.result)}" name="note" rows="2" maxlength="1000"></textarea>
        <label for="think-${esc(x.result)}">Why do you think it happened?</label><textarea id="think-${esc(x.result)}" name="think" rows="2" maxlength="1000"></textarea></div>
        <button class="primary" type="submit">Tell EIC</button></form>`, late ? 'EIC would like to know' : '')}</section>`;
  }
  /** For a text the person took along: nothing was delivered, so there is only the person's word. */
  const plain = (v) => fold('outcome', 'Tell EIC how it went', `<form data-form="outcome"><fieldset><legend>Did it do what it was for?</legend>${[['yes', 'Yes'], ['partly', 'Partly'], ['no', 'No']].map(([k, t]) => `<label class="tick"><input type="radio" name="worked" value="${k}" required${v.outcome?.worked === k ? ' checked' : ''}>${t}</label>`).join('')}</fieldset>
      <label for="note">What did you see happen?</label><textarea id="note" name="note" rows="2" maxlength="1000">${esc(v.outcome?.note)}</textarea>
      <label for="think">Why do you think it happened?</label><textarea id="think" name="think" rows="2" maxlength="1000">${esc(v.believed)}</textarea>
      <label for="need">Which part do you think was missing?</label><select id="need" name="need"><option value="">None of these, or nothing</option>${[...v.parts, ...(v.considered || [])].map((p) => `<option value="${esc(p.id)}">${esc(p.part)}</option>`).join('')}</select>
      <button class="primary" type="submit">Save</button></form>${v.outcome?.rival ? `<p class="sub">What you saw points more to another part: ${esc([...v.parts, ...(v.considered || [])].find((p) => p.id === v.outcome.rival)?.part || v.outcome.rival)}. EIC keeps both.</p>` : ''}`, v.outcome ? 'saved' : '');

  function paint() {
    if (!place?.isConnected) return;
    const s = state, started = s.report.state !== 'not started';
    place.innerHTML = `<section class="card"><h2>${icon('ListChecks')}Let EIC work out how to do it</h2><div id="useBusy" role="status"></div>${made(s)}
      ${fold('use-form', started ? 'Change the situation' : 'Describe the situation', form())}${s.results.length ? '' : plain(view)}</section>${s.results.map((x) => out(x, s)).join('')}`;
  }
  async function draw(el, v) {
    place = el;
    view = v;
    try {
      const got = await call(`requests/${encodeURIComponent(v.id)}`);
      if (view !== v || !el.isConnected) return;
      state = got;
      paint();
    } catch (e) {
      el.innerHTML = `<p class="warn">${icon('CircleAlert')}${esc(e.message)}</p>`;
    }
  }

  // ---- what the person does

  const valueAt = (path) => path.split('.').reduce((o, k) => o[k], draft());
  function put(path, value) {
    const keys = path.split('.'), last = keys.pop();
    keys.reduce((o, k) => o[k], draft())[last] = value;
  }
  function reform(focus) {
    const f = place.querySelector('[data-use-form="work"]');
    if (!focus) return void (f.outerHTML = form());
    const next = document.createElement('div'), names = (x) => [...x.querySelectorAll('[data-at]')].map((e) => e.dataset.at).join();
    next.innerHTML = form();
    if (names(next) !== names(f)) f.replaceWith(next.firstElementChild);
    else {                                                             // only what can be chosen changes; what is being typed stays as it is
      const fresh = next.querySelectorAll('select[data-at]');
      f.querySelectorAll('select[data-at]').forEach((e, i) => e.innerHTML !== fresh[i].innerHTML && e.replaceChildren(...fresh[i].childNodes));
      f.querySelector('.part > .ticks').replaceWith(next.querySelector('.part > .ticks'));
      return;
    }
    if (focus) place.querySelector(`[data-at="${focus}"]`)?.focus();
  }
  /** What can be chosen depends on what was named, so the form is drawn again. Not while a button is being pressed, or the press is lost. */
  function settle() {
    const run = pending;
    pending = null;
    run?.();
  }
  document.addEventListener('pointerdown', () => (held = true), true);
  for (const end of ['pointerup', 'pointercancel']) document.addEventListener(end, () => { held = false; setTimeout(settle); }, true);
  /** A thing or a sentence that is renamed keeps its place wherever it was chosen. */
  function rename(path, before, after) {
    const d = draft(), [key, , part] = path.split('.');
    if (part !== 'name' || !before || !after || before === after) return;
    if (key === 'things') { d.facts.forEach((f) => ['a', 'b'].forEach((k) => f[k] === before && (f[k] = after))); d.actions.forEach((a) => a.by === before && (a.by = after)); }
    if (key === 'facts') {
      d.actions.forEach((a) => ['if1', 'if2', 'then1', 'then2'].forEach((k) => a[k] === before && (a[k] = after)));
      d.never.forEach((n) => ['fact', 'other'].forEach((k) => n[k] === before && (n[k] = after)));
      d.able = d.able.map((x) => (x === before ? after : x));
    }
  }
  const working = (body) => act(async () => {
    place.querySelector('#useBusy').textContent = 'EIC is working on it. This can take a few minutes.';
    try { refreshWith(await on('work', body)); } catch (e) { const b = place.querySelector('#useBusy'); if (b) b.textContent = ''; throw e; }
  });
  function refreshWith(next) {
    remember();
    open.add('use-steps');
    open.delete('use-form');
    state = next;
    paint();
    place.querySelector('h3')?.scrollIntoView({ block: 'center' });
  }
  async function again() {
    remember();
    state = await call(`requests/${encodeURIComponent(view.id)}`);
    paint();
  }

  main.addEventListener('input', (event) => {                          // what is being typed is kept, whatever else redraws the form
    const t = event.target;
    if (!t.dataset.at) return;
    t.dataset.was ??= valueAt(t.dataset.at);
    put(t.dataset.at, t.value);
  });
  main.addEventListener('change', (event) => {
    const t = event.target;
    if (t.dataset.at) {
      const before = (t.dataset.was ?? valueAt(t.dataset.at)).toString().trim();
      delete t.dataset.was;
      put(t.dataset.at, t.value);
      rename(t.dataset.at, before, t.value.trim());
      pending = () => t.isConnected && reform(document.activeElement?.dataset?.at || t.dataset.at);
      if (!held) setTimeout(settle);
    } else if (t.dataset.able) {
      const d = draft();
      d.able = d.able.filter((x) => x !== t.dataset.able).concat(t.checked ? t.dataset.able : []);
    } else if (t.id === 'useFile' && t.files[0]) {
      act(async () => {
        let description;
        try { description = JSON.parse(await t.files[0].text()); } catch { throw new Error('This file is not a JSON description.'); }
        busy = false;
        await working({ description });
      });
    } else if (t.name === 'worked' && t.closest('[data-use-form]')) {
      const f = t.closest('form');
      f.querySelector('[data-only="later"]').hidden = t.value !== 'later';
      f.querySelector('[data-only="used"]').hidden = !['yes', 'partly', 'no'].includes(t.value);
    }
  });
  main.addEventListener('click', (event) => {
    const b = event.target.closest('[data-use]');
    if (!b) return;
    const d = view && draft(), { key, i } = b.dataset;
    ({
      example: () => { drafts[view.id] = example(); reform('name'); },
      empty: () => { drafts[view.id] = blank(); reform('name'); },
      more: () => { d[key].push(blank()[key][0]); reform(`${key}.${d[key].length - 1}.${{ things: 'name', facts: 'a', actions: 'by', never: 'fact' }[key]}`); },
      less: () => { d[key].splice(Number(i), 1); reform(`${key}.0.${{ things: 'name', facts: 'a', actions: 'by', never: 'fact' }[key]}`); },
      accept: () => act(async () => { remember(); state = await on('accept', { yes: Boolean(b.dataset.yes) }); paint(); }),
      again: () => working({}),
      notify: () => Notification.requestPermission().then((p) => { notice(p === 'granted' ? 'EIC will tell you while this page is open.' : 'Your browser does not allow it.'); b.remove(); }),
    })[b.dataset.use]?.();
  });
  main.addEventListener('submit', (event) => {
    const f = event.target;
    if (!f.dataset.useForm) return;
    event.preventDefault();
    if (f.dataset.useForm === 'work') {
      try { return working({ situation: situation() }); } catch (e) { return notice(e.message); }
    }
    if (f.dataset.useForm === 'send')
      return act(async () => {
        const sent = await on('send', { after: Number(f.after.value) });
        await again();
        notice(sent.state === 'done' ? 'Delivered, and read back from the folder.' : 'Not sent: ' + sent.why.join('; ') + '.');
      });
    const result = f.dataset.result, worked = f.worked.value;
    act(async () => {
      if (worked === 'later') {
        await on('reached', { result, used: false, ask_in: Number(f.ask_in.value) });
        notice('Noted. How it did stays open until you say.');
      } else if (worked === 'broken') {
        const r = await on('reached', { result, usable: false });
        notice(r.gone ? 'The file is gone. You can get it again.' : 'Noted. The file is there as it was sent, so EIC does not send it twice.');
      } else {
        const saw = {}, sureOfRest = f.rest.checked;
        f.querySelectorAll('[name="saw"]').forEach((x) => { if (x.checked || sureOfRest) saw[x.value] = x.checked; });
        const r = await on('report', { result, worked, saw, note: f.note.value.trim(), think: f.think.value.trim() });
        notice(r.settled ? (r.lasting ? 'Thank you. Later results are made with this.' : 'Thank you. This counts for this request only. To use it for later ones, allow learning under Settings.') : 'Noted. It stays open, because it does not settle how the result did.');
      }
      open.delete('use-told-' + result);
      main.querySelectorAll('[data-fold^="use-told-"]').forEach((x) => (x.open = false));
      await again();
    });
  });

  // ---- what EIC wants to know

  async function start(el, past) {
    view = place = null;
    const found = await call('wake', {}).catch(() => ({ ask: [] })), asked = new Set(found.ask.map((q) => q.case));
    const more = past.filter((r) => r.waiting && !asked.has(r.id)).slice(0, 3);
    if (!el.isConnected || !(found.ask.length || more.length)) return;
    const row = (id, title, fold) => `<li><a href="#${esc(id)}" data-tell="${esc(fold)}">${esc(title)}</a></li>`;
    el.innerHTML = `<section class="card"><h2>What happened when you used it?</h2><p class="sub">You see what EIC cannot. What you tell it decides what it learns.</p>
      <ul class="past">${found.ask.map((q) => row(q.case, `${q.title} (result ${q.result})`, 'use-told-' + q.result)).join('')}${more.map((r) => row(r.id, r.title, 'outcome')).join('')}</ul>
      ${'Notification' in window && Notification.permission === 'default' ? '<button type="button" class="stroke tiny" data-use="notify">Tell me with a notification</button>' : ''}</section>`;
    el.querySelectorAll('[data-tell]').forEach((a) => a.addEventListener('click', () => open.add(a.dataset.tell)));
  }
  async function due() {
    const found = await call('due').catch(() => null);
    if (!found) return;
    document.title = (found.ask.length ? `(${found.ask.length}) ` : '') + 'EIC · Ask';
    for (const q of found.ask) {
      if (told.has(q.result)) continue;
      told.add(q.result);
      if ('Notification' in window && Notification.permission === 'granted') new Notification('How did it go?', { body: q.title, tag: q.result });
    }
  }
  due();
  setInterval(due, 60000);

  return { start, draw };
})();
