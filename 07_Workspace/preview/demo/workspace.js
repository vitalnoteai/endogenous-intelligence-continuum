// Interactive demonstration only. These handlers simulate one run and store it locally.

// Chromium can share local storage between file URLs. Keep the handoff's sessions intact.
const runKey = 'eicVectorPreviewRun';
const historyKey = 'eicVectorPreviewHistory';

// Inline button handlers resolve "id" to the button's own id property.
const $ = (s) => document.querySelector(s),
  byId = (s) => document.getElementById(s);
const ico = (n, size = 18, css = '') =>
  '<svg aria-hidden="true" width="' +
  size +
  '" height="' +
  size +
  '" class="' +
  css +
  '" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">' +
  icons[n] +
  '</svg>';
const mark =
  '<img class="eic-signature" src="../brand/eic-vector-cut.svg" width="300" height="100" alt="EIC">';

const esc = (v) =>
  String(v)
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;')
    .replaceAll("'", '&#39;');
const btn = (name, label, call, css = '', size = 17) =>
  '<button class="' +
  css +
  '" onclick="' +
  call +
  '">' +
  (name ? ico(name, size) : '') +
  label +
  '</button>';
const ib = (name, title, call, css = '', size = 18) =>
  '<button class="icon ' +
  css +
  '" title="' +
  title +
  '" aria-label="' +
  title +
  '" onclick="' +
  call +
  '">' +
  ico(name, size) +
  '</button>';
const opt = (n, l, f) => btn(n, l, 'closeModal();' + f, 'opt');
const caps = [
  'Chat',
  'Research',
  'Discover',
  'Invent',
  'Validate',
  'Write',
  'Images',
  'Video',
  'Audio',
  'Slides',
  'Code',
  'Analyze',
  'Build',
  'Automate',
];
const symbols = [
  'MessageCircle',
  'BookOpen',
  'Compass',
  'Lightbulb',
  'ShieldCheck',
  'PenLine',
  'Image',
  'Video',
  'Headphones',
  'Presentation',
  'CodeXml',
  'ChartNoAxesColumn',
  'Box',
  'Workflow',
];
const modes = [
  'Open the conversation',
  'Review input files and assumptions',
  'Compare battery options',
  'Explore an exploded assembly',
  'Audit the hourly test',
  'Download the design brief',
  'Inspect the site image',
  'Play the model turntable',
  'Read the test summary aloud',
  'Present the design',
  'Inspect the calculation',
  'Explore hourly demand',
  'Edit the station model',
  'Change the test parameters',
];
const promptText =
  'Design a solar field station from these files. Build a 3D model and test whether it can run for 24 hours without sunlight.';
const sample = [
  0.36, 0.38, 0.35, 0.36, 0.4, 0.48, 0.57, 0.6, 0.54, 0.49, 0.45, 0.43, 0.39, 0.38, 0.4, 0.44, 0.53, 0.67,
  0.76, 0.82, 0.71, 0.59, 0.5, 0.4,
];
sample[23] += 12 - sample.reduce((a, b) => a + b, 0);
const init = () => ({
  phase: 0,
  elapsed: 0,
  paused: false,
  prompt: promptText,
  loads: sample.slice(),
  file: 'Loads.csv',
  battery: 18,
  hours: 24,
  eff: 90,
  reserve: 20,
  override: false,
  notes: [],
  mode: 'Auto',
  edited: false,
});
let state = init(),
  tab = 'site',
  mobileView = false,
  recent = [],
  timer,
  loop,
  playing = false,
  focusMode = '',
  toastTimer,
  lastStep = -1,
  selected = 'Chat',
  modeMenu = false;
const tasks = [
  'Read both source files',
  'Calculate hourly demand',
  'Build the 3D concept',
  'Test the starting battery',
  'Verify the selected capacity',
];
const duration = 30000;
const idx = () => Math.min(4, Math.floor(state.elapsed / 6000));
const end = () => state.phase === 2,
  working = () => state.phase === 1,
  run = () => working() && !state.paused;
const fmt = (n) => Number(n).toFixed(2);
const need = (hrs = state.hours) =>
  Array.from({ length: hrs }, (_, i) => state.loads[i % 24]).reduce((a, b) => a + b, 0);
function calc(battery = state.battery) {
  const required = need(),
    ratio = ((1 - state.reserve / 100) * state.eff) / 100,
    usable = ratio * battery,
    remaining = usable - required;
  const min = Math.ceil((required / ratio - 1e-8) * 100) / 100,
    choice = Math.max(3, Math.ceil((required / ratio - 1e-9) / 3) * 3);
  return { required, usable, remaining, min, choice, pass: remaining >= -1e-7 };
}
function persist() {
  try {
    localStorage.setItem(runKey, JSON.stringify(state));
  } catch {}
}
function toast(t) {
  byId('toast').textContent = t;
  byId('toast').style.opacity = 1;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => (byId('toast').style.opacity = 0), 3300);
}
function nav(o) {
  if (innerWidth > 1100) document.body.classList.toggle('hideSide');
  else document.body.classList.toggle('showNav', o ?? !document.body.classList.contains('showNav'));
}
function view(flag) {
  mobileView = flag;
  document.body.classList.toggle('viewOutput', flag);
  drawStation();
  updateMobile();
}
function updateMobile() {
  byId('mobileTabs').innerHTML =
    btn('MessageCircle', 'Conversation', 'view(false)', !mobileView ? 'on' : '') +
    btn(
      'PanelRight',
      tab === 'model' ? '3D model' : tab === 'test' ? 'Test results' : 'Workspace',
      'view(true)',
      mobileView ? 'on' : '',
    );
}
function modal(title, html) {
  if (innerWidth <= 1100) nav(false);
  byId('contents').innerHTML =
    '<div class="line modalTitle"><h2>' +
    title +
    '</h2>' +
    ib('X', 'Close', 'closeModal()') +
    '</div>' +
    html;
  if (!byId('modal').open) byId('modal').showModal();
}
function closeModal() {
  byId('modal').close();
}
byId('modal').onclick = (e) => {
  if (
    e.target === byId('modal') &&
    (e.clientX < e.target.getBoundingClientRect().left ||
      e.clientX > e.target.getBoundingClientRect().right ||
      e.clientY < e.target.getBoundingClientRect().top ||
      e.clientY > e.target.getBoundingClientRect().bottom)
  )
    closeModal();
};
function header() {
  const s = working() ? (state.paused ? 'Paused' : '1 running') : end() ? 'Complete' : 'Demo';
  byId('header').innerHTML =
    '<div class="line">' +
    ib('PanelLeft', 'Toggle navigation', 'nav()') +
    '<div class="brand">' +
    mark +
    '</div></div><button class="search" onclick="search()">' +
    ico('Search') +
    'Search conversations, projects, files and memory<span class="key">⌘ K</span></button><div class="line">' +
    btn(
      run() ? 'AudioLines' : end() ? 'CheckCircle' : 'Activity',
      s,
      "panel('Activity')",
      'status mint',
    ) +
    ib('Bell', 'Activity', "panel('Activity')", '') +
    ib('Settings', 'Settings', 'settings()', 'settings') +
    '<button class="icon" onclick="about()" aria-label="About this demo"><span class="avatar">CB</span></button></div>';
}
function sidebar() {
  const items = [
    ['House', 'Home'],
    ['MessageCircle', 'Conversations'],
    ['FolderOpen', 'Projects'],
    ['Library', 'Library'],
    ['Bot', 'Agents'],
    ['Workflow', 'Automations'],
    ['Layers', 'Memory'],
    ['Plug', 'Connected apps'],
  ];
  byId('side').innerHTML =
    btn('Plus', 'New chat', 'newChat()', 'primary', 21) +
    items
      .map(([n, t]) => btn(n, t, "panel('" + t + "')", t === 'Conversations' ? 'sel' : '', 19))
      .join('') +
    '<div class="sideTitle">Pinned projects</div>' +
    [
      ['Orbit', 'AxonSpira'],
      ['Rocket', 'Dreamproof'],
      ['FlaskConical', 'EIC Research'],
    ]
      .map(([n, t]) => btn(n, t, "panel('" + t + "')"))
      .join('') +
    '<div class="sideTitle">Recent chats</div>' +
    btn('MessageCircle', 'Solar field station', 'goChat()', 'sel') +
    btn('MessageCircle', 'Design the interface', 'about()') +
    btn('History', 'Run history', 'historyPanel()') +
    '<div class="account">' +
    btn(
      '',
      '<span class="avatar">CB</span><div>Cody Burgamy<small>Vitalnote AI</small></div>',
      'about()',
    ) +
    '</div>';
}
function ribbon() {
  byId('ribbon').innerHTML = caps
    .map(
      (n, i) =>
        (i === 5 || i === 10 ? '<i class="div"></i>' : '') +
        '<button class="' +
        (n === selected ? 'on' : '') +
        '" title="' +
        modes[i] +
        '" onclick="cap(' +
        i +
        ')">' +
        ico(symbols[i], 21) +
        n +
        '</button>',
    )
    .join('');
}
function track() {
  byId('track').innerHTML =
    '<div class="steps">' +
    ['Prompt', 'Working', 'Result']
      .map(
        (s, i) =>
          (i ? ico('ChevronRight', 14) : '') +
          '<button onclick="jump(' +
          i +
          ')" class="' +
          (state.phase === i ? 'on' : state.phase > i ? 'done' : '') +
          '" ' +
          (state.phase === i ? 'aria-current="step"' : '') +
          '><span>' +
          (state.phase > i ? ico('Check', 13) : i + 1) +
          '</span>' +
          s +
          '</button>',
      )
      .join('') +
    '</div><div class="grow"></div><span class="tag">' +
    ico('FlaskConical', 14) +
    'Interactive demo</span><div class="row">' +
    (working()
      ? ib(state.paused ? 'Play' : 'Pause', state.paused ? 'Resume' : 'Pause', 'pauseRun()', 'stroke') +
        ib('Square', 'Stop run', 'stopRun()')
      : end()
        ? ib('RotateCcw', 'Replay run', 'jump(1)')
        : '') +
    ib('Info', 'How this works', 'about()') +
    '</div>';
  updateMobile();
}
function attachments() {
  return (
    '<div class="files">' +
    btn('Image', 'Site.jpg', "showTab('site')", 'chip') +
    btn('FileSpreadsheet', '<span>' + esc(state.file) + '</span>', "showTab('data')", 'chip') +
    '</div>'
  );
}
const assistant = '<h2 class="assistant-brand">' + mark + '</h2>';
function reply() {
  let c = calc(),
    first = calc(state.override ? state.battery : 15),
    k = idx();
  if (working()) {
    return (
      '<p>' +
      (k <= 1
        ? 'I’ll use the photo as a visual reference and the hourly loads to size the battery. I’ll test with solar input set to zero.'
        : k === 2
          ? 'The daily load is ' +
            fmt(need(24)) +
            ' kWh. I’m building the station and placing the battery modules beside the cabin.'
          : k === 3
            ? 'The ' +
              (state.override ? state.battery : 15) +
              ' kWh starting pack delivers ' +
              fmt(first.usable) +
              ' kWh after reserve and losses. ' +
              (first.pass
                ? 'That covers the target.'
                : 'That leaves a ' + fmt(-first.remaining) + ' kWh gap.')
            : 'I’m checking the ' +
              state.battery +
              ' kWh design against all ' +
              state.hours +
              ' hours, including the highest hourly load.') +
      '</p><div class="block"><div class="between"><div class="row mint">' +
      ico(state.paused ? 'CirclePause' : 'Loader', 17, state.paused ? '' : 'spin') +
      '<strong id="progressTitle">' +
      (state.paused ? 'Paused' : 'Working') +
      '</strong></div><span id="percent" class="small"></span></div><div class="progress"><i id="bar"></i></div><div class="items">' +
      tasks
        .map(
          (s, i) =>
            '<div class="line ' +
            (k === i ? 'doing' : i < k ? 'complete' : 'later') +
            '">' +
            ico(
              k === i ? (state.paused ? 'CirclePause' : 'Loader') : i < k ? 'CircleCheck' : 'Circle',
              17,
              k === i && !state.paused ? 'spin' : '',
            ) +
            '<span>' +
            s +
            '</span></div>',
        )
        .join('') +
      '</div><div class="between split">' +
      btn(state.paused ? 'Play' : 'Pause', state.paused ? 'Resume' : 'Pause', 'pauseRun()', 'stroke') +
      btn('CheckCheck', 'Show result', 'jump(2)', 'mint') +
      '</div></div><div class="between small muted" style="margin-top:10px">' +
      btn('Layers', 'Working context', 'contextPanel()', 'tiny') +
      '<span id="clock"></span></div>'
    );
  }
  return (
    '<p>' +
    summary() +
    '</p><div class="block"><div class="line">' +
    ico(c.pass ? 'ShieldCheck' : 'CircleAlert', 20, c.pass ? 'mint' : 'amber') +
    '<strong>' +
    (c.pass ? 'Energy target met' : 'Energy shortfall') +
    '</strong></div><div class="split items"><div class="between">Demand over ' +
    state.hours +
    ' h <b>' +
    fmt(c.required) +
    ' kWh</b></div><div class="between">Available energy <b>' +
    fmt(c.usable) +
    ' kWh</b></div><div class="between ' +
    (c.pass ? 'mint' : 'amber') +
    '">' +
    (c.pass ? 'Headroom' : 'Deficit') +
    ' <b>' +
    fmt(Math.abs(c.remaining)) +
    ' kWh</b></div></div></div><p class="hint">This is an energy estimate for a full battery. It doesn’t establish peak power, weather performance, or site suitability.</p><div class="choice">' +
    btn('Box', 'Open model', "showTab('model')", 'stroke') +
    btn('Table2', 'Inspect test', "showTab('test')", 'stroke') +
    btn('Download', 'Export', 'exportsPanel()', 'stroke') +
    '</div><div class="split line small muted">' +
    ico('History', 16) +
    '<span>' +
    (state.edited ? 'Updated locally' : 'Simulation complete') +
    ' · ' +
    state.hours +
    ' hourly checks</span></div>'
  );
}
function summary() {
  let c = calc();
  return (
    'The ' +
    state.battery +
    ' kWh battery ' +
    (c.pass ? 'covers' : 'falls short of') +
    ' the ' +
    state.hours +
    '-hour target with no solar input. ' +
    (c.pass
      ? 'It leaves ' + fmt(c.remaining) + ' kWh available above the reserve.'
      : 'The model requires at least ' + fmt(c.min) + ' kWh of nominal capacity.')
  );
}
function chat(scroll = false) {
  const t = byId('thread'),
    old = t.scrollTop;
  let html =
    '<div class="between"><h1>Solar field station</h1>' +
    ib('Ellipsis', 'Conversation options', 'options()') +
    '</div>';
  if (!state.phase) {
    html +=
      '<div class="line muted small">' +
      ico('FlaskConical', 17) +
      'Interactive example · Simulated EIC</div><div class="draft"><textarea id="draft" maxlength="660" aria-label="Example prompt" oninput="state.prompt=this.value" onkeydown="if(event.key===\'Enter\'&&!event.shiftKey){event.preventDefault();jump(1)}">' +
      esc(state.prompt) +
      '</textarea>' +
      attachments() +
      '<div class="between split"><div class="row">' +
      ib('Paperclip', 'Import hourly CSV', "byId('file').click()") +
      btn('Layers', 'Context', 'contextPanel()', 'tiny') +
      '</div>' +
      btn('Send', 'Send prompt', 'jump(1)', 'primary') +
      '</div></div><div class="reply">' +
      assistant +
      '<p>This example builds a rotatable station and checks how long its battery can support the recorded load.</p><div class="block items"><div class="between"><b>Test settings</b>' +
      btn('SlidersHorizontal', 'Edit', 'settings()', 'tiny mint') +
      '</div><div class="between muted">Time without sunlight<b>' +
      state.hours +
      ' h</b></div><div class="between muted">Battery size<b>' +
      (state.override ? state.battery + ' kWh' : 'Auto') +
      '</b></div><div class="between muted">Minimum reserve<b>' +
      state.reserve +
      '%</b></div></div><p class="hint">Change the hours or add a battery size in kWh. This demo reads those values and runs the same field station scenario.</p></div>';
  } else {
    html +=
      '<div class="prompt">' +
      esc(state.prompt) +
      attachments() +
      '</div>' +
      state.notes
        .slice(-2)
        .map((s) => '<div class="context small">' + esc(s) + '</div>')
        .join('') +
      '<div class="reply">' +
      assistant +
      '<div id="response">' +
      reply() +
      '</div></div>';
  }
  t.innerHTML = html;
  t.scrollTop = scroll ? t.scrollHeight : old;
}
function composer() {
  byId('composer').hidden = !state.phase;
  if (!state.phase) {
    byId('composer').innerHTML = '';
    return;
  }
  byId('composer').innerHTML =
    '<div class="composer"><textarea id="steer" aria-label="Change hours or capacity" maxlength="200" placeholder="Try 15 kWh or test 36 hours…" onkeydown="if(event.key===\'Enter\'&&!event.shiftKey){event.preventDefault();steer()}"></textarea><div class="row">' +
    ib('Paperclip', 'Import hourly CSV', "byId('file').click()") +
    btn('Layers', 'Context', 'contextPanel()', 'tiny') +
    btn('Sparkles', state.mode, 'modePanel()', 'tiny') +
    '<span class="grow"></span>' +
    ib('SlidersHorizontal', 'Test settings', 'settings()') +
    ib('Send', 'Apply instruction', 'steer()', 'primary') +
    '</div></div>';
}
function chart(values, unit = 'kW') {
  const max = Math.max(...values, 0.1) * 1.14,
    w = 516 / values.length;
  return (
    '<svg class="chart" viewBox="0 0 580 146" role="img" aria-label="Hourly readings in ' +
    unit +
    '">' +
    [0, 0.5, 1]
      .map(
        (f) =>
          '<line x1="49" x2="570" y1="' +
          (117 - f * 103) +
          '" y2="' +
          (117 - f * 103) +
          '" stroke="var(--edge)"/><text x="2" y="' +
          (121 - f * 103) +
          '">' +
          (max * f).toFixed(max < 2 ? 2 : 1) +
          '</text>',
      )
      .join('') +
    values
      .map(
        (v, i) =>
          '<rect x="' +
          (50 + w * i) +
          '" y="' +
          (117 - (v / max) * 103) +
          '" width="' +
          w * 0.72 +
          '" rx="1.4" height="' +
          (v / max) * 103 +
          '" fill="' +
          (i === values.indexOf(Math.max(...values)) ? 'var(--em)' : 'var(--mint)') +
          '"><title>Hour ' +
          i +
          ' · ' +
          fmt(v) +
          ' ' +
          unit +
          '</title></rect>',
      )
      .join('') +
    [0, 6, 12, 18]
      .map((i) => '<text x="' + (48 + w * i) + '" y="141">' + String(i).padStart(2, '0') + ':00</text>')
      .join('') +
    '</svg>'
  );
}
function stat(rows) {
  return (
    '<div class="stat">' +
    rows
      .map(([t, v, cls]) => '<div>' + t + '<b class="' + (cls || '') + '">' + v + '</b></div>')
      .join('') +
    '</div>'
  );
}
function sources() {
  const site = tab === 'site';
  return (
    (site
      ? '<div class="photo"><img src="demo/site.png" alt="Illustrative mountain clearing with a pine forest at sunrise"><span class="caption">Site.jpg · Visual reference</span></div>'
      : '') +
    '<div class="plot" style="' +
    (site ? '' : 'margin:0') +
    '"><div class="between"><div class="row">' +
    ico('FileSpreadsheet', 17, 'mint') +
    '<h3>' +
    esc(state.file) +
    '</h3></div><small>24 readings · kW</small></div>' +
    chart(state.loads) +
    '</div>' +
    stat([
      ['Daily load', fmt(need(24)) + ' kWh'],
      ['Average', fmt(need(24) / 24) + ' kW'],
      ['Peak', fmt(Math.max(...state.loads)) + ' kW'],
    ]) +
    (site
      ? '<div class="between split">' +
        btn('Layers', 'Working context', 'contextPanel()', 'tiny') +
        btn('Upload', 'Use my CSV', "byId('file').click()", 'tiny mint') +
        '</div>'
      : '<div class="between">' +
        btn('Upload', 'Import CSV', "byId('file').click()", 'stroke') +
        btn('Download', 'Download CSV', "download('loads')", 'stroke') +
        '</div>' +
        table(
          ['Hour', 'Demand (kW)', 'Energy (kWh)'],
          state.loads.map((x, i) => [i + ':00', fmt(x), fmt(x)]),
        ))
  );
}
function table(h, rows) {
  return (
    '<div class="tableWrap"><table><thead><tr>' +
    h.map((v) => '<th>' + v + '</th>').join('') +
    '</tr></thead><tbody>' +
    rows.map((r) => '<tr>' + r.map((v) => '<td>' + v + '</td>').join('') + '</tr>').join('') +
    '</tbody></table></div>'
  );
}
function model() {
  return (
    '<div class="stage"><canvas id="model" tabindex="0" aria-label="Solar station 3D model. Drag or use arrow keys to rotate."></canvas><span class="float" id="pack"></span><div class="tools">' +
    ib('Plus', 'Zoom in', 'camera(.15)') +
    ib('Minus', 'Zoom out', 'camera(-.15)') +
    ib('Layers', 'Explode assembly', "camera('parts')", exploded ? 'mint' : '').replace(
      '<button',
      '<button id="explode"',
    ) +
    ib('RotateCcw', 'Reset view', "camera('reset')") +
    '</div><span class="overlay row">' +
    ico('Move3d', 15) +
    'Drag to orbit</span></div><div class="controls"><label><span class="between">Battery <b id="batteryLabel"></b></span><input type="range" min="3" max="48" step="1" id="battery" value="' +
    state.battery +
    '" oninput="slider(this)" onchange="persist()"></label><label><span class="between">No sunlight <b id="hoursLabel"></b></span><input type="range" min="1" max="48" id="hours" value="' +
    state.hours +
    '" oninput="slider(this)" onchange="persist()"></label></div><div id="metrics"></div><div class="between split">' +
    btn('SlidersHorizontal', 'Assumptions', 'settings()', 'tiny') +
    btn('ChartNoAxesColumn', 'Compare packs', 'compare()', 'tiny mint') +
    '</div>'
  );
}
function metrics() {
  let c = calc();
  byId('pack').textContent = state.battery + ' kWh · 3D concept';
  byId('batteryLabel').textContent = state.battery + ' kWh';
  byId('hoursLabel').textContent = state.hours + ' h';
  byId('metrics').innerHTML =
    stat([
      ['Demand', fmt(c.required) + ' kWh'],
      ['Available', fmt(c.usable) + ' kWh'],
      [c.pass ? 'Headroom' : 'Deficit', fmt(Math.abs(c.remaining)) + ' kWh', c.pass ? 'mint' : 'amber'],
    ]) +
    '<div class="between testline ' +
    (c.pass ? '' : 'warn') +
    '"><span class="row ' +
    (c.pass ? 'mint' : 'amber') +
    '">' +
    ico(c.pass ? 'CircleCheck' : 'CircleAlert', 18) +
    '<b>' +
    state.hours +
    ' h ' +
    (c.pass ? 'covered' : 'not covered') +
    '</b></span>' +
    btn('FileChartColumn', 'View test', "showTab('test')", 'tiny') +
    '</div>';
}
function results() {
  let c = calc();
  return (
    '<div class="between"><h2>Zero-sunlight test</h2>' +
    btn('SlidersHorizontal', 'Edit', 'settings()', 'tiny mint') +
    '</div>' +
    stat([
      ['Battery', state.battery + ' kWh'],
      ['Duration', state.hours + ' h'],
      [c.pass ? 'Headroom' : 'Deficit', fmt(Math.abs(c.remaining)) + ' kWh', c.pass ? 'mint' : 'amber'],
    ]) +
    '<div class="testline ' +
    (c.pass ? '' : 'warn') +
    '">' +
    summary() +
    '</div><details open><summary>How this was calculated</summary><p>Available energy = ' +
    state.battery +
    ' kWh × ' +
    (100 - state.reserve) +
    '% usable × ' +
    state.eff +
    '% conversion efficiency = <b>' +
    fmt(c.usable) +
    ' kWh</b>.</p><p>The battery starts full. Each hourly average power reading runs for one hour. Demand totals ' +
    fmt(c.required) +
    ' kWh. The profile repeats after hour 24. No charging, degradation, temperature effects or power limits are modeled.</p></details><div class="between">' +
    btn('Download', 'Test CSV', "download('test')", 'stroke') +
    btn('ChartColumn', 'Compare', 'compare()', 'stroke') +
    '</div>' +
    table(['Hour', 'Load (kW)', 'Remaining (kWh)', 'Check'], audit())
  );
}
function audit() {
  let u = calc().usable;
  return Array.from({ length: state.hours }, (_, i) => {
    let v = state.loads[i % 24];
    u -= v;
    return [i + 1, fmt(v), fmt(Math.max(0, u)), u >= -1e-7 ? 'Pass' : 'Shortfall'];
  });
}
function output() {
  const views = [
    ['site', 'Image', 'Site.jpg'],
    ['data', 'FileSpreadsheet', 'Loads.csv'],
    ['model', 'Box', '3D model'],
    ['test', 'ShieldCheck', 'Test'],
  ];
  const title =
    tab === 'site' || tab === 'data'
      ? 'Source preview'
      : tab === 'model'
        ? 'Solar field station'
        : 'Validation';
  byId('output').innerHTML =
    '<div class="canvas"><div class="canvasHead between"><h2>' +
    title +
    '</h2><div class="row">' +
    (state.phase ? btn('Download', 'Export', 'exportsPanel()', 'stroke tiny') : '') +
    ib(
      document.body.classList.contains('expanded') ? 'Minimize2' : 'Maximize2',
      'Toggle expanded view',
      'expand()',
    ) +
    '</div></div><div class="tabs">' +
    views
      .map(([key, n, label]) => btn(n, label, "showTab('" + key + "')", tab === key ? 'on' : '', 16))
      .join('') +
    '</div><div class="canvasBody">' +
    (tab === 'model' ? model() : tab === 'test' ? results() : sources()) +
    '</div></div>';
  if (tab === 'model') metrics();
  station(byId('model'));
  updateMobile();
}
function showTab(key, auto = false) {
  tab = key;
  if (!auto) {
    focusMode = 'manual';
    view(true);
    if (working()) {
      state.mode = 'Manual';
      if (byId('composer').querySelectorAll('.tiny').length > 1)
        byId('composer').querySelectorAll('.tiny')[1].lastChild.nodeValue = 'Manual';
    }
  }
  if (key !== 'model') turn(false);
  output();
}
function expand() {
  let e = document.body.classList.toggle('expanded');
  if (e) view(true);
  output();
}
function render() {
  header();
  ribbon();
  track();
  chat();
  composer();
  output();
  progress();
  persist();
}
function progress() {
  if (!working() || !byId('bar')) return;
  let pct = Math.floor((state.elapsed / duration) * 100);
  byId('percent').textContent = pct + '%';
  byId('bar').style.width = pct + '%';
  byId('clock').textContent = Math.floor(state.elapsed / 1000) + 's / 30s · demo';
}
function autoSize() {
  if (!state.override) state.battery = Math.min(48, calc().choice);
}
function parse(t) {
  const h = t.match(/(\d+(?:\.\d+)?)\s*(?:h\b|hr|hour)/i),
    b = t.match(/(\d+(?:\.\d+)?)\s*kwh/i),
    r = t.match(/(\d+)\s*%\s*reserve/i),
    auto = /auto.?size|automatic battery/i.test(t);
  if (
    (h && (!Number.isInteger(+h[1]) || +h[1] < 1 || +h[1] > 48)) ||
    (b && (!Number.isInteger(+b[1]) || +b[1] < 3 || +b[1] > 48)) ||
    (r && +r[1] > 50)
  ) {
    toast('Use whole hours (1–48), capacity (3–48 kWh) or reserve (0–50%).');
    return -1;
  }
  if (h) state.hours = +h[1];
  if (b) {
    state.battery = +b[1];
    state.override = true;
  }
  if (r) state.reserve = +r[1];
  if (auto) state.override = false;
  return h || b || r || auto ? 1 : 0;
}
function jump(p) {
  if (p === 0 && state.phase) {
    state.prompt = state.prompt
      .replace(/\d+\s*(hours?|hrs?\b|h\b)/i, state.hours + ' hours')
      .replace(/\d+\s*kwh/i, state.battery + ' kWh')
      .replace(/\d+\s*%\s*reserve/i, state.reserve + '% reserve');
  }
  clearInterval(timer);
  turn(false);
  focusMode = state.mode === 'Manual' ? 'manual' : '';
  document.body.classList.remove('expanded');
  if (!state.phase && p) {
    const s = byId('draft').value.trim();
    if (!s || !/(solar|field station|battery|sunlight|kwh)/i.test(s)) {
      toast('This demo accepts a solar field station prompt. Use the sample or adjust its values.');
      return;
    }
    if (parse(s) < 0) return;
    state.prompt = s;
  }
  state.phase = p;
  state.paused = false;
  state.elapsed = p === 2 ? duration : 0;
  state.edited = false;
  if (p === 2) autoSize();
  else if (p === 1 && !state.override) state.battery = 15;
  tab = end() ? 'model' : 'site';
  selected = end() ? 'Build' : 'Chat';
  view(end());
  render();
  if (working()) startClock();
  if (end()) record();
}
function startClock() {
  clearInterval(timer);
  let last = performance.now();
  timer = setInterval(() => {
    if (!run()) return;
    const t = performance.now(),
      before = idx();
    state.elapsed += t - last;
    last = t;
    if (state.elapsed >= duration) {
      finish();
      return;
    }
    if (idx() !== before) {
      if (idx() === 4) autoSize();
      selected = ['Chat', 'Analyze', 'Build', 'Validate', 'Validate'][idx()];
      ribbon();
      if (!focusMode) showTab(['site', 'data', 'model', 'test', 'model'][idx()], true);
      else if (idx() === 4) output();
      chat(true);
      persist();
    }
    progress();
  }, 160);
}
function finish() {
  clearInterval(timer);
  state.phase = 2;
  state.elapsed = duration;
  state.paused = false;
  selected = 'Build';
  tab = 'model';
  view(true);
  render();
  record();
  toast('Simulation complete. Drag the model or change a test setting.');
}
function pauseRun() {
  if (!working()) return;
  state.paused = !state.paused;
  if (state.paused) clearInterval(timer);
  else startClock();
  header();
  track();
  chat();
  progress();
  persist();
}
function stopRun() {
  if (working() && !state.paused) pauseRun();
  modal(
    'Run paused',
    '<p>Keep this checkpoint or return to the prompt. Your files and test settings stay in the workspace.</p>' +
      opt('Play', 'Resume from this step', 'pauseRun()') +
      opt('Square', 'Stop and edit prompt', 'jump(0)'),
  );
}
function slider(input) {
  state[input.id] = +input.value;
  state.override = true;
  state.edited = true;
  metrics();
  drawStation();
  if (end()) byId('response').innerHTML = reply();
  else if (working()) {
    chat();
    progress();
  }
  persist();
}
function steer() {
  const s = byId('steer').value.trim();
  if (!s) {
    settings();
    return;
  }
  if (/pause|resume/i.test(s) && working()) {
    if (state.paused === /resume/i.test(s)) pauseRun();
    byId('steer').value = '';
    return;
  }
  if (/export|download/i.test(s)) {
    exportsPanel();
    return;
  }
  const ok = parse(s);
  if (ok === -1) return;
  if (!ok) {
    modal(
      'Guide this simulation',
      '<p>This is a local demo, with no language model attached. Change the hours, battery size or reserve using instructions like these.</p>' +
        ['Try 15 kWh', 'Test 36 hours', 'Use 30% reserve', 'Auto-size the battery']
          .map((t) => opt('SlidersHorizontal', t, "byId('steer').value='" + t + "';steer()"))
          .join(''),
    );
    return;
  }
  state.notes.push(s);
  state.edited = true;
  autoSize();
  byId('steer').value = '';
  tab = 'model';
  focusMode = 'manual';
  chat(true);
  output();
  progress();
  persist();
  if (end()) record();
  toast('Test updated · ' + state.hours + ' h · ' + state.battery + ' kWh');
}
function settings() {
  modal(
    'Simulation settings',
    '<div class="fields">' +
      [
        ['hours', 'Hours without sun', 1, 48],
        ['battery', 'Battery (kWh)', 3, 48],
        ['reserve', 'Reserve (%)', 0, 50],
        ['eff', 'Efficiency (%)', 50, 100],
      ]
        .map(
          ([k, t, min, max]) =>
            '<label>' +
            t +
            '<input type="number" min="' +
            min +
            '" max="' +
            max +
            '" value="' +
            state[k] +
            '" id="set' +
            k +
            '"></label>',
        )
        .join('') +
      '</div><p><label class="line"><input type="checkbox" id="automatic" ' +
      (!state.override ? 'checked' : '') +
      '>Auto-size battery in 3 kWh increments</label></p><p class="small">The test starts full and holds the reserve back. Auto-sizing is capped at 48 kWh. Dragging a slider in the model switches to manual sizing.</p><div class="between">' +
      btn('RotateCcw', 'Defaults', 'defaults()', 'stroke') +
      btn('Check', 'Apply changes', 'applySettings()', 'primary') +
      '</div>',
  );
  byId('setbattery').oninput = () => (byId('automatic').checked = false);
}
function defaults() {
  for (let k of ['hours', 'battery', 'reserve', 'eff']) byId('set' + k).value = init()[k];
  byId('automatic').checked = true;
}
function applySettings() {
  const list = ['hours', 'battery', 'reserve', 'eff'];
  for (let k of list) {
    let input = byId('set' + k);
    input.required = true;
    if (!input.reportValidity()) return;
  }
  for (let k of list) state[k] = +byId('set' + k).value;
  state.override = !byId('automatic').checked;
  autoSize();
  state.edited = true;
  if (!state.phase) {
    state.prompt = (state.prompt || promptText)
      .replace(/\d+\s*(hours?|hrs?\b|h\b)/i, state.hours + ' hours')
      .replace(/\d+\s*kwh/i, state.override ? state.battery + ' kWh' : 'auto-sized capacity')
      .replace(/\d+\s*%\s*reserve/i, state.reserve + '% reserve');
  } else
    state.notes.push(
      'Updated settings · ' +
        state.hours +
        ' h · ' +
        state.battery +
        ' kWh · ' +
        state.reserve +
        '% reserve',
    );
  closeModal();
  render();
  if (end()) record();
}
function compare() {
  let arr = [...new Set([12, 15, 18, 24, 36, 48, state.battery, Math.min(48, calc().choice)])].sort(
    (a, b) => a - b,
  );
  modal(
    'Compare battery sizes',
    '<p>' +
      state.hours +
      ' hours without charging · ' +
      state.reserve +
      '% reserve · ' +
      state.eff +
      '% efficiency. Select any capacity to test it.</p>' +
      table(
        ['Capacity', 'Available', 'Margin', ''],
        arr.map((n) => {
          let c = calc(n);
          return [
            n + ' kWh',
            fmt(c.usable),
            '<span class="' +
              (c.pass ? 'mint' : 'amber') +
              '">' +
              (c.pass ? '+' : '') +
              fmt(c.remaining) +
              '</span>',
            btn('', n === state.battery ? 'Selected' : 'Use', 'choose(' + n + ')', 'stroke tiny'),
          ];
        }),
      ) +
      '<p>Energy values in kWh. A negative margin means the pack falls short.</p>',
  );
}
function choose(n) {
  state.battery = n;
  state.override = true;
  state.edited = true;
  closeModal();
  if (!state.phase) {
    state.prompt = state.prompt.replace(/\d+\s*kwh/i, n + ' kWh');
  }
  chat();
  showTab('model');
  progress();
  persist();
  if (end()) record();
}
function about() {
  modal(
    'Endogenous Intelligence Continuum',
    '<p>This interactive interface concept uses one solar field station scenario. The 30-second EIC activity is scripted. No LLM, cloud services or external devices are connected.</p><p>Submit the sample, use Working to replay, or jump to Result. Rotate the model, change energy assumptions, import hourly loads or download the report. Calculations run in your browser.</p><p>Site.jpg is an illustrative scene. The building is a parametric concept, not a surveyed installation. Your data stays in this browser.</p>' +
      opt('SlidersHorizontal', 'Edit simulation settings', 'settings()') +
      opt('RotateCcw', 'Reset example', 'reset()'),
  );
}
function options() {
  modal(
    'Conversation options',
    opt('History', 'Previous results', 'historyPanel()') +
      opt('Layers', 'Working context', 'contextPanel()') +
      opt('Settings', 'Test settings', 'settings()') +
      opt('RefreshCw', 'Reset example', 'reset()'),
  );
}
function modePanel() {
  modal(
    'Working mode',
    '<p>Choose which view follows the simulated run.</p>' +
      opt('Sparkles', 'Auto · Follow each stage', "state.mode='Auto';focusMode='';composer()") +
      opt('PanelRight', 'Manual · Keep my view', "state.mode='Manual';focusMode='manual';composer()"),
  );
}
function contextPanel() {
  modal(
    'Working context',
    '<p>Sources are local to this example. The photo sets the scene. Only the hourly CSV and energy assumptions enter the calculations.</p>' +
      opt('Image', 'Site.jpg · Illustrative reference', "showTab('site')") +
      opt('FileSpreadsheet', esc(state.file) + ' · 24 readings', "showTab('data')") +
      opt('SlidersHorizontal', 'Hours, efficiency and reserve', 'settings()') +
      opt('Upload', 'Import hourly CSV', "byId('file').click()") +
      '<p>Checkpoint · ' +
      (state.phase === 0 ? 'Prompt' : end() ? 'Finished result' : tasks[idx()]) +
      '. The latest state is stored locally. An interrupted run reopens paused.</p>',
  );
}
function turn(on) {
  clearInterval(loop);
  playing = on;
  if (on) {
    loop = setInterval(() => {
      az += 0.009;
      drawStation();
    }, 33);
    toast('Turntable playing · select Video again to pause');
  }
}
function cap(i) {
  selected = caps[i];
  ribbon();
  [
    goChat,
    contextPanel,
    compare,
    () => {
      showTab('model');
      if (!exploded) camera('parts');
    },
    () => showTab('test'),
    () => exportsPanel(),
    () => showTab('site'),
    () => {
      showTab('model');
      turn(!playing);
    },
    () => {
      if (!('speechSynthesis' in window))
        return modal(
          'Audio summary',
          '<p>' + summary() + '</p><p>Speech output is unavailable here.</p>',
        );
      const ss = window.speechSynthesis;
      if (ss.speaking) ss.cancel();
      else {
        ss.speak(new SpeechSynthesisUtterance(summary()));
        toast('Reading the current estimate · select Audio to stop');
      }
    },
    () => {
      showTab('model');
      expand();
    },
    () =>
      modal(
        'Energy calculation',
        '<p>The hourly test subtracts each hour of demand from the energy available above reserve.</p><pre style="white-space:pre-wrap;background:var(--bg);padding:14px;border-radius:8px;color:var(--mint);font-size:14px">let left = capacity * (1 - reserve / 100)\n         * efficiency / 100\nfor (let i = 0; i &lt; hours; i++) {\n  left -= loads[i % 24]\n}\nconst pass = left &gt;= -1e-7</pre>' +
          opt('ShieldCheck', 'Inspect hourly results', "showTab('test')"),
      ),
    () => showTab('data'),
    () => showTab('model'),
    () =>
      modal(
        'Automatic tests',
        '<p>Compare sizes against the same hourly inputs, or run the full scenario with automatic battery sizing.</p>' +
          opt('ChartColumn', 'Compare battery options', 'compare()') +
          opt('Play', 'Replay with automatic sizing', 'state.override=false;jump(1)'),
      ),
  ][i]();
}
function goChat() {
  navSmall();
  document.body.classList.remove('expanded');
  view(false);
  if (innerWidth > 800) showTab(working() ? 'site' : end() ? 'model' : 'site', true);
}
function navSmall() {
  if (innerWidth <= 1100) nav(false);
}
function newChat() {
  navSmall();
  modal(
    'New conversation',
    '<p>This interactive demo supports one field station scenario. Start again with sample data or keep your current inputs.</p>' +
      opt('RefreshCw', 'Start fresh with the sample', 'reset()') +
      opt('PenLine', 'Edit the existing prompt', 'jump(0)'),
  );
}
function reset() {
  clearInterval(timer);
  turn(false);
  state = init();
  tab = 'site';
  selected = 'Chat';
  document.body.classList.remove('expanded');
  view(false);
  camera('reset');
  render();
}
function panel(t) {
  navSmall();
  if (t === 'Home') {
    jump(0);
    return;
  }
  if (t === 'Conversations' || t === 'Projects')
    return modal(
      t,
      opt('MessageCircle', 'Solar field station', 'goChat()') +
        opt('History', 'Run history', 'historyPanel()') +
        opt('SquarePen', 'New conversation', 'newChat()'),
    );
  if (t === 'Library')
    return modal(
      t,
      opt('Image', 'Site.jpg', "showTab('site')") +
        opt('FileSpreadsheet', esc(state.file), "showTab('data')") +
        opt('Box', 'Station model', "showTab('model')") +
        opt('Download', 'Export files', 'exportsPanel()'),
    );
  if (t === 'Memory') return contextPanel();
  if (t === 'Automations') return cap(13);
  if (t === 'Activity' || t === 'Agents')
    return modal(
      t,
      '<p>Solar field station · ' +
        (working() ? tasks[idx()] : end() ? 'Complete' : 'Ready to run') +
        '</p>' +
        tasks
          .map(
            (s, i) =>
              '<div class="opt row">' +
              ico(end() || (working() && idx() > i) ? 'CircleCheck' : 'Circle', 16, 'mint') +
              s +
              '</div>',
          )
          .join('') +
        (working()
          ? opt(state.paused ? 'Play' : 'Pause', state.paused ? 'Resume' : 'Pause', 'pauseRun()')
          : opt('Play', 'Run simulation', 'jump(1)')),
    );
  if (t === 'Connected apps')
    return modal(
      t,
      '<p>This offline calculation uses browser files only. You can connect a local CSV with one kW reading per hour.</p>' +
        opt('FileSpreadsheet', 'Import CSV', "byId('file').click()"),
    );
  modal(
    t,
    '<p>This pinned workspace is shown for context. Solar field station is the interactive example in this preview.</p>' +
      opt('MessageCircle', 'Open solar field station', 'goChat()'),
  );
}
function search() {
  modal(
    'Search this demo',
    '<input type="search" placeholder="Find a file, tool or action" aria-label="Search" id="query"><div id="matches"></div>',
  );
  const matches = [
    ['Solar field station', 'goChat()'],
    ['Site.jpg', "showTab('site')"],
    [state.file, "showTab('data')"],
    ['3D model', "showTab('model')"],
    ['Hourly test', "showTab('test')"],
    ['Settings', 'settings()'],
    ['Export', 'exportsPanel()'],
    ...caps.map((n, i) => [n + ' · ' + modes[i], 'cap(' + i + ')']),
  ];
  const list = () =>
    (byId('matches').innerHTML =
      matches
        .filter(([n]) => n.toLowerCase().includes(byId('query').value.toLowerCase()))
        .map(([n, f]) => opt('Search', esc(n), f))
        .join('') || '<p>No matches in the demo.</p>');
  byId('query').oninput = list;
  list();
  byId('query').focus();
}
function record() {
  const current = JSON.stringify(state);
  if (recent[0] === current) return;
  recent = [current, ...recent].slice(0, 8);
  try {
    localStorage.setItem(historyKey, JSON.stringify(recent));
  } catch {}
}
function historyPanel() {
  modal(
    'Run history',
    recent.length
      ? recent
          .map((s, i) => {
            let q = JSON.parse(s);
            return opt(
              'History',
              q.battery +
                ' kWh · ' +
                q.hours +
                ' h · ' +
                q.reserve +
                '% reserve · ' +
                q.eff +
                '% efficiency',
              'restore(' + i + ')',
            );
          })
          .join('')
      : '<p>No completed tests yet.</p>' + opt('Play', 'Run example', 'jump(1)'),
  );
}
function restore(i) {
  clearInterval(timer);
  state = JSON.parse(recent[i]);
  tab = 'model';
  view(true);
  render();
}
function exportsPanel() {
  modal(
    'Export current design',
    '<p>' +
      summary() +
      '</p>' +
      opt('FileText', 'Design brief · Markdown', "download('brief')") +
      opt('FileSpreadsheet', 'Hourly test · CSV', "download('test')") +
      opt('Download', 'Load profile · CSV', "download('loads')") +
      opt('Image', 'Current model view · PNG', "download('png')") +
      opt(
        'Save',
        'Save this configuration in history',
        "if(!end())jump(2);record();toast('Saved in run history')",
      ),
  );
}
function download(kind) {
  function save(url, name) {
    let a = document.createElement('a');
    a.href = url;
    a.download = name;
    document.body.append(a);
    a.click();
    a.remove();
  }
  if (kind === 'png') {
    showTab('model');
    requestAnimationFrame(() => {
      drawStation();
      save(byId('model').toDataURL(), 'Field-station.png');
    });
    return;
  }
  const c = calc(),
    brief = kind === 'brief',
    text = brief
      ? [
          '# Solar field station',
          'EIC interactive demonstration. Concept simulation only.',
          summary(),
          '## Inputs',
          'Load profile: ' + state.file + ' (24 one-hour averages, repeating).',
          'Capacity: ' +
            state.battery +
            ' kWh. Minimum reserve: ' +
            state.reserve +
            '%. Efficiency: ' +
            state.eff +
            '%.',
          '## Energy test',
          'Demand: ' +
            fmt(c.required) +
            ' kWh. Available: ' +
            fmt(c.usable) +
            ' kWh. Margin: ' +
            fmt(c.remaining) +
            ' kWh.',
          'Starts full with no solar charging. Energy calculation only. Excludes power limits, weather, temperature and degradation. The photo is illustrative.',
        ].join('\n\n')
      : kind === 'test'
        ? ['hour,load_kw,available_after_kwh,check', ...audit().map((a) => a.join(','))].join('\n')
        : ['hour,load_kw', ...state.loads.map((v, i) => i + ',' + Number(v.toFixed(8)))].join('\n');
  let url = URL.createObjectURL(new Blob([text], { type: brief ? 'text/markdown' : 'text/csv' }));
  save(url, brief ? 'Field-station.md' : kind === 'test' ? 'Hourly-test.csv' : 'Loads.csv');
  setTimeout(() => URL.revokeObjectURL(url), 5000);
}
byId('file').onchange = async (e) => {
  const f = e.target.files[0];
  if (!f) return;
  e.target.value = '';
  try {
    if (f.size > 100000) throw Error();
    let rows = (await f.text())
      .trim()
      .split(/\r?\n/)
      .map((r) => r.split(',').map((v) => v.trim()));
    if (rows.length === 25 && /kw|load|power|demand/i.test(rows[0].at(-1))) rows.shift();
    if (
      rows.length !== 24 ||
      rows.some(
        (r, i) =>
          r.length > 2 ||
          r.length !== rows[0].length ||
          (r.length === 2 && parseInt(r[0]) !== i) ||
          !r.at(-1) ||
          !isFinite(+r.at(-1)) ||
          +r.at(-1) < 0 ||
          +r.at(-1) > 100,
      )
    )
      throw Error();
    state.loads = rows.map((r) => +r.at(-1));
    state.file = f.name.slice(0, 45);
    state.edited = true;
    autoSize();
    tab = 'data';
    focusMode = 'manual';
    view(true);
    render();
    toast('Imported 24 readings · ' + fmt(need(24)) + ' kWh');
  } catch {
    modal(
      'Check the CSV format',
      '<p>Use 24 rows of nonnegative kW readings up to 100 kW. Supply one column of readings, or two columns with hours 0–23 followed by load_kw. The first row can be a header.</p>' +
        opt('Download', 'Download example CSV', "download('loads')"),
    );
  }
};
document.addEventListener('keydown', (e) => {
  if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
    e.preventDefault();
    search();
  }
  if (e.key === 'Escape' && !byId('modal').open) {
    if (document.body.classList.contains('expanded')) expand();
    else navSmall();
  }
});
window.addEventListener('pagehide', persist);
try {
  let v = JSON.parse(localStorage.getItem(runKey));
  recent = JSON.parse(localStorage.getItem(historyKey)) || [];
  if (v) {
    state = v;
    if (working()) state.paused = true;
    if (end()) {
      tab = 'model';
      view(true);
      selected = 'Build';
    }
  }
} catch {}
sidebar();
render();
