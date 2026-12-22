'use strict';
const el = (id) => document.getElementById(id);
const esc = (v) =>
  String(v ?? '')
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;');
const icon = (name, size = 18) =>
  `<svg width="${size}" height="${size}" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">${icons[name]}</svg>`;
const mark =
  '<img class="eic-signature" src="/brand/eic-vector-cut.svg" width="300" height="100" alt="EIC">';
const tools = {
  Chat: 'MessageCircle',
  Research: 'BookOpen',
  Discover: 'Compass',
  Invent: 'Lightbulb',
  Validate: 'ShieldCheck',
  Write: 'PenLine',
  Images: 'Image',
  Video: 'Video',
  Audio: 'Headphones',
  Slides: 'Presentation',
  Code: 'CodeXml',
  Analyze: 'ChartNoAxesColumn',
  Build: 'Box',
  Automate: 'Workflow',
};
const btn = (action, label, symbol, css = '', value = '') =>
  `<button type="button" data-action="${action}" data-value="${esc(value)}" class="${css}">${symbol ? icon(symbol) : ''}${esc(label)}</button>`;
const ib = (action, label, symbol) =>
  `<button type="button" data-action="${action}" class="icon" title="${label}" aria-label="${label}">${icon(symbol)}</button>`;
const historyRuns = [];
let skills = [],
  selected,
  category = 'Discover',
  currentProject = 'local',
  record = null,
  tab = 'Skills',
  pending,
  toastTimer;
const localName = (s) => s.destination || (s.writes ? 'Saves to local project memory' : s.persistent ? 'Local project memory' : s.name.startsWith('eic.') ? 'EIC research' : 'Local');
const section = (s) => s.capabilities.includes(category);
const matching = () => skills.filter(section).sort(
  (a, b) => a.capabilities.indexOf(category) - b.capabilities.indexOf(category),
);
const titleCase = (text) => text.replaceAll('_', ' ').replace(/^./, (s) => s.toUpperCase());
function notice(message) {
  el('toast').textContent = message;
  el('toast').style.opacity = 1;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => (el('toast').style.opacity = 0), 3200);
}
function modal(title, content) {
  document.body.classList.remove('showNav');
  el('modal').innerHTML =
    `<div class="between modalTitle"><h2 id="modalTitle">${esc(title)}</h2>${ib('close', 'Close', 'X')}</div>${content}`;
  el('modal').showModal();
}
function pane(show) {
  document.body.classList.toggle('viewOutput', show);
  el('mobileTabs').innerHTML =
    btn('task', 'Request', 'MessageCircle', show ? '' : 'on') +
    btn('output', tab, 'PanelRight', show ? 'on' : '');
}
function chrome() {
  el('header').innerHTML = `<div class="line">${ib('nav', 'Toggle navigation', 'PanelLeft')}${mark}</div>
    <button class="search" data-action="search" aria-label="Search skills and runs">${icon('Search')}Search skills, sources and runs<span class="key">Ctrl K</span></button>
    <div class="line">${btn('connections', pending ? 'Working' : skills.length + ' skills', pending ? 'Activity' : 'Plug', 'status mint')}${ib('history', 'Run history', 'History')}${ib('info', 'Workspace information', 'Info')}</div>`;
  const past = historyRuns.map((item, i) => btn('restore', item.title, 'Clock', '', i));
  el('side').innerHTML =
    btn('new', 'New task', 'Plus', 'primary') +
    btn('ask', 'Ask EIC', 'MessageCircle') +
    btn('skills', 'All skills', 'Grid2X2', tab === 'Skills' ? 'sel' : '') +
    btn('choose', 'Native research', 'Compass', '', 'eic.native') +
    btn('choose', 'Translate the continuum', 'Layers', '', 'eic.translate') +
    btn('choose', 'Expand language', 'Lightbulb', '', 'eic.evolve') +
    btn('choose', 'Learn how to search', 'Compass', '', 'eic.invent') +
    btn('choose', 'Test service plans', 'Layers', '', 'eic.pilots') +
    btn('choose', 'Check service evidence', 'Layers', '', 'eic.problem') +
    btn('choose', 'Choose measurements', 'Compass', '', 'eic.investigate') +
    btn('choose', 'Build a reasoning method', 'Lightbulb', '', 'eic.construct') +
    btn('choose', 'Combine learned methods', 'Layers', '', 'eic.compose') +
    btn('choose', 'Diagnose a failure', 'Layers', '', 'eic.diagnose') +
    btn('choose', 'Test a learning rule', 'Compass', '', 'eic.generations') +
    btn('choose', 'Test a service plan', 'Layers', '', 'eic.campaigns') +
    btn('choose', 'Solve a written project', 'Compass', '', 'eic.projects') +
    btn('choose', 'Investigate a formula', 'Lightbulb', '', 'eic.discover') +
    btn('choose', 'Test an autonomous repair', 'Layers', '', 'eic.repair') +
    btn('choose', 'Solve a decision', 'Compass', '', 'eic.decide') +
    btn('choose', 'Recorded study', 'Layers', '', 'eic.reason') +
    btn('choose', 'Autonomous practice', 'Lightbulb', '', 'eic.develop') +
    btn('choose', 'Project memory', 'Layers', '', 'eic.memory') +
    btn('connections', 'Connected apps', 'Plug') +
    btn('history', 'Run history', 'History') +
    btn('info', 'Developer access', 'CodeXml') +
    '<div class="sideTitle">Recent runs</div>' +
    (past.slice(0, 8).join('') || '<p class="empty">Results appear here during this session.</p>') +
    `<div class="account">${btn('info', 'Local workspace', 'Laptop')}</div>`;
  const scroll = el('ribbon').scrollLeft;
  el('ribbon').innerHTML = Object.entries(tools)
    .map(
      ([name, symbol], i) =>
        (i === 5 || i === 10 ? '<i class="div"></i>' : '') +
        btn('category', name, symbol, name === category ? 'on' : '', name),
    )
    .join('');
  el('ribbon').scrollLeft = scroll;
  const phase = pending ? 1 : record ? 2 : 0;
  el('track').innerHTML =
    '<div class="steps">' +
    ['Prompt', 'Working', 'Result']
      .map(
        (name, i) =>
          (i ? icon('ChevronRight', 14) : '') +
          `<button type="button" data-action="${i === 2 ? 'result' : 'task'}" ${i === phase ? 'aria-current="step" class="on"' : ''} ${i === phase || i === 0 || (i === 2 && record) ? '' : 'disabled'}><span>${i < phase ? icon('Check', 13) : i + 1}</span>${name}</button>`,
      )
      .join('') +
    '</div><div class="grow"></div><span class="tag">' +
    icon('Laptop', 14) +
    'Local workspace</span>' +
    ib('info', 'About this workspace', 'CircleHelp');
  pane(document.body.classList.contains('viewOutput'));
}
function field(name, f) {
  const key = esc(name),
    val = esc(f.default),
    usesFile = Boolean(f.accept);
  const attrs = `id="field-${key}" name="${key}" ${selected.inputSchema.required?.includes(name) ? 'required' : ''}`;
  let control;
  if (f.encoding === 'base64') control = `<input ${attrs} type="file" accept="${esc(f.accept)}">`;
  else if (f.enum)
    control = `<select ${attrs}>${f.enum.map((v) => `<option ${v === f.default ? 'selected' : ''}>${esc(v)}</option>`).join('')}</select>`;
  else if (usesFile || name === 'query' || name === 'steps')
    control = `<textarea ${attrs} rows="4" maxlength="${f.maxLength || 100000}">${val}</textarea>`;
  else if (f.type === 'integer' || f.type === 'number')
    control = `<input ${attrs} type="number" step="${f.type === 'integer' ? 1 : 'any'}" value="${val}" min="${f.minimum ?? ''}" max="${f.maximum ?? ''}">`;
  else
    control = `<input ${attrs} type="${f.format === 'date' ? 'date' : 'text'}" maxlength="${f.maxLength || 100000}" value="${val}">`;
  const attach =
    usesFile && !f.encoding
      ? `<label class="upload">${icon('Paperclip', 15)}Attach<input type="file" data-target="${key}" accept="${esc(f.accept)}" ${f.bundle ? 'multiple' : ''}></label>`
      : '';
  return `<div class="entry"><div class="between"><label for="field-${key}">${esc(f.title || titleCase(name))}</label>${attach}</div><small>${esc(f.description)}</small>${control}</div>`;
}
function choose(skill, previous) {
  if (pending) return notice('Wait for this run or stop waiting first.');
  if (!skill) return;
  selected = skill;
  record = previous || null;
  tab = record ? 'Result' : 'Skills';
  if (!section(selected)) category = selected.capabilities[0];
  document.body.classList.remove('showNav', 'expanded');
  el('modal').close();
  el('thread').innerHTML =
    `<div class="between"><h1>${esc(skill.title)}</h1>${ib('search', 'Find a skill', 'Search')}</div>
    <div class="line small muted origin">${icon(skill.destination ? 'Globe' : 'Laptop', 16)}${esc(localName(skill))}</div>
    <form class="draft" id="inputs">
    ${fields(skill)}
    <div class="between split">${btn('context', 'Context', 'Layers', 'tiny')}<button class="primary" id="submit" type="submit">${icon('Send', 16)}Run skill</button></div></form>
    <div class="reply" aria-live="polite"><h2 class="assistant-brand">${mark}</h2><div id="response"></div></div>`;
  if (skill.persistent && el('field-project')) el('field-project').value = currentProject;
  if (record)
    for (const [key, val] of Object.entries(record.args)) {
      const input = el('field-' + key);
      if (input.type !== 'file') input.value = val;
    }
  el('inputs').onsubmit = prepare;
  el('inputs').oninput = () => {
    if (record) {
      record = null;
      tab = 'Skills';
      render();
    }
  };
  el('thread').scrollTop = 0;
  pane(!!previous);
  render();
}
function list(items) {
  return items
    .map(
      (
        s,
      ) => `<button type="button" class="choiceCard ${selected === s ? 'picked' : ''}" data-action="choose" data-value="${esc(s.name)}">
    <span class="symbol">${icon(tools[s.capabilities[0]] || 'Wrench', 21)}</span>
    <span class="copy"><b>${esc(s.title)}</b><small>${esc(s.description)}</small></span>${icon('ChevronRight', 15)}</button>`,
    )
    .join('');
}
function directory() {
  const groups = [matching(), skills.filter((s) => !section(s))];
  return groups
    .map((group, i) =>
      group.length
        ? `<div class="between"><h3>${i ? 'More skills' : esc(category)}</h3><small>${group.length} available</small></div><div class="catalog">${list(group)}</div>`
        : '',
    )
    .join('');
}
function search() {
  modal(
    'Find a skill or run',
    '<input aria-label="Search" type="search" id="query" placeholder="Search by name, task or source"><div id="matches"></div>',
  );
  const update = () => {
    const q = el('query').value.trim().toLowerCase();
    const found = skills.filter((s) =>
      [s.title, s.name, s.description, localName(s), ...s.capabilities]
        .join(' ')
        .toLowerCase()
        .includes(q),
    );
    el('matches').innerHTML = list(found) + past(q) || '<p>No matches.</p>';
  };
  el('query').oninput = update;
  update();
  el('query').focus();
}
function past(q = '') {
  return historyRuns
    .map((r, i) =>
      r.title.toLowerCase().includes(q)
        ? btn(
            'restore',
            r.title + ' · ' + new Date(r.completed_at).toLocaleTimeString(),
            'History',
            'opt',
            i,
          )
        : '',
    )
    .join('');
}
function table(rows) {
  if (!rows.length) return '<p class="hint">No rows returned.</p>';
  const cols = [...new Set(rows.flatMap((row) => Object.keys(row)))];
  return `<div class="tableWrap"><table><thead><tr>${cols.map((k) => '<th>' + esc(titleCase(k)) + '</th>').join('')}</tr></thead><tbody>${rows
    .map(
      (row) =>
        '<tr>' +
        cols
          .map((k) => {
            const val = row[k];
            return (
              '<td>' +
              esc(val == null ? '—' : typeof val === 'object' ? JSON.stringify(val) : val) +
              '</td>'
            );
          })
          .join('') +
        '</tr>',
    )
    .join('')}</tbody></table></div>`;
}
function facts(obj) {
  return (
    '<dl>' +
    Object.entries(obj)
      .map(
        ([key, val]) =>
          `<dt>${esc(titleCase(key))}</dt><dd>${esc(typeof val === 'object' ? JSON.stringify(val) : (val ?? '—'))}</dd>`,
      )
      .join('') +
    '</dl>'
  );
}
function receipt() {
  const { args, title, ...details } = record;
  return JSON.stringify(details, null, 2);
}
function resultPanel() {
  const { data, sources, limitations, summary } = record.result;
  if (tab === 'JSON') return '<pre>' + esc(receipt()) + '</pre>';
  if (tab === 'Sources')
    return (
      '<h3>Sources</h3>' +
      sources
        .map((s) =>
          /^https:\/\//i.test(s)
            ? `<a class="source" href="${esc(s)}" target="_blank" rel="noopener noreferrer">${icon('ArrowUpRight', 17)}${esc(s)}</a>`
            : `<p>${esc(s)}</p>`,
        )
        .join('') +
      '<h3 class="split">Scope and limitations</h3>' +
      limitations.map((s) => '<p>' + esc(s) + '</p>').join('') +
      facts({
        skill: record.skill,
        completed: record.completed_at,
        run: record.id,
        input_sha256: record.input_sha256,
        result_sha256: record.result_sha256,
      })
    );
  if (selected.persistent) return learningPanel(data, summary);
  const { rows, text, filename, media_type, ...meta } = data;
  let out = '<div class="testline">' + esc(summary) + '</div>';
  if (filename && typeof text === 'string') {
    out +=
      '<div class="between fileLine"><b>' +
      esc(filename) +
      '</b>' +
      btn('download', 'Download', 'Download', 'stroke') +
      '</div>';
    if (media_type === 'image/svg+xml')
      out +=
        '<img class="artifact" alt="Generated chart" src="data:image/svg+xml;charset=utf-8,' +
        encodeURIComponent(text) +
        '">';
    else if (media_type === 'text/html')
      out += '<iframe title="Slide preview" sandbox srcdoc="' + esc(text) + '"></iframe>';
    else out += '<pre>' + esc(text) + '</pre>';
  }
  if (Array.isArray(rows)) out += table(rows);
  else if (rows != null) meta.rows = rows;
  return out + facts(meta);
}
function output() {
  const tabs = record ? ['Result', 'Sources', 'JSON', 'Skills'] : ['Skills'];
  el('output').innerHTML =
    `<div class="canvas"><div class="canvasHead between"><h2>${tab === 'Skills' ? 'Available skills' : esc(selected.title)}</h2><div class="row">
    ${record ? btn('export', 'Export', 'Download', 'stroke tiny') : ib('search', 'Search skills', 'Search')}${ib('expand', 'Toggle expanded view', document.body.classList.contains('expanded') ? 'Minimize2' : 'Maximize2')}</div></div>
    ${record ? '<div class="tabs">' + tabs.map((t) => btn('tab', t, null, t === tab ? 'on' : '', t)).join('') + '</div>' : ''}
    <div class="canvasBody">${tab === 'Skills' ? directory() : resultPanel()}</div></div>`;
}
function render(error = '') {
  chrome();
  output();
  el('submit').disabled = !!pending;
  el('response').innerHTML = pending
    ? `<p class="line mint">${icon('Loader')}<span id="progressText">Running ${esc(selected.title)}…</span></p>${btn('stop', pending.practice ? 'Stop learning' : 'Stop waiting', 'Square', 'stroke')}`
    : error
      ? '<p role="alert" class="amber">' + esc(error) + '</p>'
      : record
        ? '<p>' +
          esc(record.result.summary) +
          '</p>' +
          btn('sources', 'Inspect sources', 'BookOpen', 'stroke') +
          ' ' +
          btn('export', 'Export', 'Download', 'stroke')
        : '<p>' +
          esc(selected.description) +
          '</p><p class="hint">' +
          (selected.destination
            ? 'Review the request before sharing it with ' + esc(selected.destination) + '.'
            : selected.writes ? 'Running this skill stores observations and results on this computer. Use non-sensitive data.' : 'This skill processes inputs on this computer.') +
          '</p>';
}
async function prepare(event) {
  event.preventDefault();
  if (pending) return;
  const args = {},
    current = selected;
  try {
    for (const [key, f] of Object.entries(current.inputSchema.properties)) {
      const input = el('field-' + key);
      if (f.encoding === 'base64') {
        const file = input.files[0];
        if (file.size > 2097152) throw new Error('Choose a file up to 2 MiB.');
        const bytes = new Uint8Array(await file.arrayBuffer());
        let raw = '';
        for (let i = 0; i < bytes.length; i += 16384)
          raw += String.fromCharCode(...bytes.subarray(i, i + 16384));
        args[key] = btoa(raw);
      } else if (input.value !== '')
        args[key] = input.type === 'number' ? input.valueAsNumber : input.value;
    }
    if (current !== selected) return;
    if (!current.destination) return run(args);
    modal(
      'Review public request',
      `<p>Send these fields to <b>${esc(current.destination)}</b>. Leave out private information.</p>${facts(args)}<div class="between">${btn('close', 'Cancel', 'X', 'stroke')}${btn('confirm', 'Send request', 'Send', 'primary')}</div>`,
    );
    el('modal').querySelector('[data-action=confirm]').onclick = () => {
      el('modal').close();
      run(args);
    };
  } catch (error) {
    render(error.message);
  }
}
async function run(args) {
  if (selected.persistent && /^[A-Za-z0-9_-]{1,48}$/.test(args.project || ''))
    currentProject = args.project;
  const controller = new AbortController();
  pending = controller;
  record = null;
  tab = 'Skills';
  const headers = { 'Content-Type': 'application/json' };
  if (['eic.develop', 'eic.experiment', 'eic.learn', 'eic.reason', 'eic.native', 'eic.induce',
       'eic.evolve', 'eic.challenge', 'eic.transfer', 'eic.invent', 'eic.pilots', 'eic.successors',
       'eic.reassess'].includes(selected.name)) {
    const key = crypto.randomUUID().replaceAll('-', '');
    headers['X-EIC-Practice'] = key;
    controller.practice = '/api/practice/' + key;
    monitorPractice(controller);
  }
  if (selected.destination) headers['X-EIC-Destination'] = selected.destination;
  el('inputs').inert = true;
  render();
  el('response').scrollIntoView({ block: 'nearest' });
  let failure = '';
  try {
    const resp = await fetch('/api/skills/' + selected.name, {
      method: 'POST',
      body: JSON.stringify(args),
      headers,
      signal: controller.signal,
    });
    const data = await resp.json();
    if (!resp.ok) throw new Error(data.detail || 'The skill could not finish.');
    record = { ...data, args, title: selected.title };
    historyRuns.unshift(record);
    if (historyRuns.length > 20) historyRuns.pop();
    tab = 'Result';
    pane(true);
  } catch (error) {
    failure = controller.signal.aborted
      ? 'Stopped waiting. A request already sent may still finish.'
      : error.message;
  } finally {
    pending = null;
    el('inputs').inert = false;
    render(failure);
    if (!document.body.classList.contains('viewOutput') || innerWidth > 800)
      el('response').scrollIntoView({ block: 'nearest' });
  }
}
function save(text, filename, type = 'text/plain') {
  const a = document.createElement('a');
  a.download = filename;
  a.href = URL.createObjectURL(new Blob([text], { type }));
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 10000);
}
document.addEventListener('change', async (event) => {
  const input = event.target;
  if (!input.dataset.target || !input.files?.length) return;
  const target = el('field-' + input.dataset.target),
    file = input.files[0];
  if (input.multiple && !(input.files.length === 1 && file.name.endsWith('.json'))) {
    const files = Array.from(input.files);
    if (files.length > 24 || files.reduce((sum, f) => sum + f.size, 0) > 98304)
      return notice('Choose up to 24 files totaling 96 KiB.');
    if (new Set(files.map(f => f.name)).size !== files.length) return notice('File names must be unique.');
    const texts = await Promise.all(files.map(async f => [f.name, await f.text()]));
    target.value = JSON.stringify(Object.fromEntries(texts), null, 2);
    target.dispatchEvent(new Event('input', { bubbles:true }));
    return notice('Loaded ' + files.length + ' source files.');
  }
  if (file.size > 400000) return notice('File too large for this input.');
  const text = await file.text();
  if (text.length > target.maxLength)
    return notice('This input allows ' + target.maxLength + ' characters.');
  target.value = text;
  target.dispatchEvent(new Event('input', { bubbles: true }));
  notice('Loaded ' + file.name);
});
document.addEventListener('click', (event) => {
  const control = event.target.closest('[data-action]');
  if (!control) return;
  const { action, value } = control.dataset;
  switch (action) {
    case 'nav':
      document.body.classList.toggle(innerWidth <= 1100 ? 'showNav' : 'hideSide');
      break;
    case 'close':
      el('modal').close();
      break;
    case 'ask':
      location.href = '/ask';
      break;
    case 'search':
      search();
      break;
    case 'new':
      if (pending) return;
      category = 'Discover';
      choose(skills.find((s) => s.name === 'eic.native'));
      break;
    case 'category':
      if (pending) return;
      if (!skills.some((s) => s.capabilities.includes(value)))
        return modal(
          'Chat',
          '<p>Free-form chat requires a language model. Use Invent to run local learning experiments.</p>' +
            btn('search', 'Find a skill', 'Search', 'primary'),
        );
      category = value;
      choose(matching()[0]);
      el('ribbon').querySelector('.on').scrollIntoView({ block: 'nearest', inline: 'nearest' });
      break;
    case 'choose':
      choose(skills.find((s) => s.name === value));
      break;
    case 'apply':
    case 'useStream':
    case 'useLanguage':
    case 'tryMethod':
    case 'transfer':
    case 'repair':
    case 'successors':
    case 'reassess':
    case 'challenge':
    case 'reasonCase':
    case 'replayDomain':
    case 'removeMapping':
    case 'newSite':
    case 'newWorkload':
    case 'campaignCase':
    case 'amendProject':
    case 'amendDecision':
    case 'decisionExample':
    case 'editTranslation':
    case 'applyTranslation':
    case 'inspectSource':
    case 'inspect':
    case 'measure':
    case 'revise':
      if (record && !pending) followLearning(action, value);
      break;
    case 'context':
      modal(
        'Working context',
        facts({ skill: selected.name, processing: localName(selected), scope: selected.description }) +
          (selected.persistent ? '<p>Local project memory persists across sessions. Choose a separate project for unrelated evidence.</p>' : '<p>History stays in this tab until reload.</p>'),
      );
      break;
    case 'history':
      modal('Run history', past() || '<p>Completed runs will appear here until you refresh.</p>');
      break;
    case 'restore': {
      const saved = historyRuns[Number(value)];
      choose(
        skills.find((s) => s.name === saved.skill),
        saved,
      );
      break;
    }
    case 'connections':
      modal(
        'Connected apps',
        '<p>Public sources are queried only after you confirm. Select a connection to open its skill.</p>' +
          list(skills.filter((s) => s.destination)) +
          '<p>' +
          skills.filter((s) => !s.destination).length +
          ' local skills available.</p>' +
          btn('skills', 'Browse skills', 'Grid2X2', 'stroke'),
      );
      break;
    case 'info':
      modal(
        'Local workspace',
        '<p>Run skills through this interface, the local API or an MCP client. Invent constructs numeric methods and tests them against fresh evidence.</p><p>Project memory is stored locally. Other run history lasts until refresh.</p><a href="/openapi.json" target="_blank" rel="noopener">API schema</a> · <a href="/preview/" target="_blank" rel="noopener">Interface demo</a>',
      );
      break;
    case 'task':
      document.body.classList.remove('expanded');
      pane(false);
      break;
    case 'output':
      pane(true);
      break;
    case 'expand':
      document.body.classList.toggle('expanded');
      pane(true);
      output();
      break;
    case 'tab':
    case 'skills':
    case 'result':
    case 'sources':
      el('modal').close();
      document.body.classList.remove('showNav');
      tab = value || titleCase(action);
      pane(true);
      output();
      break;
    case 'stop':
      if (pending?.practice) {
        pending.stopping = true;
        el('progressText').textContent = 'Requesting stop…';
      } else pending?.abort();
      break;
    case 'download': {
      const d = record.result.data;
      save(d.text, d.filename, d.media_type);
      break;
    }
    case 'saveProject': {
      const d = record.result.data;
      const file = (d.metadata ? d.result : d).answer.artifact;
      if (file) save(file.content, file.name, 'text/csv;charset=utf-8');
      break;
    }
    case 'export':
      save(receipt(), record.skill + '-' + record.id.slice(0, 8) + '.json', 'application/json');
      break;
  }
});
document.addEventListener('keydown', (event) => {
  if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === 'k') {
    event.preventDefault();
    search();
  }
  if (event.key === 'Escape' && !el('modal').open) {
    document.body.classList.remove('expanded', 'showNav');
    output();
  }
});
function openMemory() {
  const path = /^#memory\/([A-Za-z0-9_-]{1,48})(?:\/([a-f0-9]{32}))?$/.exec(location.hash);
  if (!path || pending || !skills.length) return false;
  currentProject = path[1];
  choose(skills.find((s) => s.name === 'eic.memory'));
  el('field-run').value = path[2] || '';
  el('inputs').requestSubmit();
  return true;
}
window.addEventListener('hashchange', openMemory);
fetch('/api/skills')
  .then((r) => r.json())
  .then((catalog) => {
    skills = catalog;
    if (!openMemory()) choose(skills.find((s) => s.name === 'eic.native'));
  })
  .catch(() => {
    el('thread').textContent =
      'Could not load the skill catalog. Restart the local workspace and reload.';
  });
