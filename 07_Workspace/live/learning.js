'use strict';
async function monitorPractice(controller) {
  while (pending === controller) {
    await new Promise((resolve) => setTimeout(resolve, 300));
    if (pending !== controller) return;
    try {
      const response = await (controller.stopping
        ? fetch(controller.practice + '/stop', {method: 'POST', headers: {'Content-Type':'application/json'}, body:'{}'})
        : fetch(controller.practice));
      const state = await response.json();
      if (pending !== controller || !state.active) continue;
      el('progressText').textContent = state.stop ? 'Stopping at the next checkpoint…' :
        state.stage + ' · ' + state.completed + ' trials recorded';
    } catch {
      if (pending === controller) el('progressText').textContent = 'Status unavailable. Retrying…';
    }
  }
}
function fields(skill) {
  const options = ['budget', 'depth', 'probes', 'tolerance'];
  let main = '', limits = '';
  for (const [name, info] of Object.entries(skill.inputSchema.properties)) {
    if (skill.persistent && options.includes(name)) limits += field(name, info);
    else main += field(name, info);
  }
  return main + (limits ? '<details class="limits"><summary>Search limits and tolerance</summary>' + limits + '</details>' : '');
}

function learningPanel(data, summary) {
  const header = '<div class="testline">' + esc(summary) + '</div>';
  const item = data.metadata ? data.result : data;
  const next = (label, action, value = '') => btn(action, label, '', 'stroke tiny', value);
  const memory = next('Project memory', 'inspect');
  if (data.rows) {
    const cards = data.rows.map((row) => {
      const desc = row.kind ? new Date(row.stamp).toLocaleString() : row.matches + '/' + row.tested + ' within tolerance · ' + row.visits + ' visits';
      return '<button class="choiceCard" data-action="inspect" data-value="' + esc(row.run) +
        '"><span class="copy"><b>' + esc(row.target || row.outcome || titleCase(row.kind)) + ' · ' +
        esc(row.route || row.kind) + '</b><small>' + esc(desc) + '</small></span><span class="mint">' +
        esc(row.state || 'recorded') + '</span>' + icon('ChevronRight', 15) + '</button>';
    });
    return header + '<div class="catalog">' + cards.join('') + '</div>' + (data.remaining ? memory : '');
  }
  let controls = memory;
  if (!data.metadata && data.run) controls += next('Evidence log', 'inspect', data.run);
  let result = '';
  if (item.type === 'reasoning') {
    const active = item.state === 'trial' && data.active !== false;
    if (active) controls += next('Try a new case', 'reasonCase', item.run);
    if (!data.metadata || data.metadata.valid) controls += next('Withdraw study', 'revise', item.run);
    result = studyPanel(item, active, data.metadata);
  } else if (item.type === 'inference') {
    controls += next('Study', 'inspect', item.method);
    result = inferencePanel(item, data.metadata);
  } else if (item.program) {
    if (item.state === 'trial' && data.active !== false) controls += next('Apply method', 'apply', item.run);
    if (!data.metadata || data.metadata.valid) controls += next('Revise evidence', 'revise', item.run);
    const scores = [item.baseline, item.score].map((score, i) => ({
      method: i ? item.route : 'Prior', matches: score.matches + '/' + score.n,
      max_error: score.max_error.toPrecision(4),
    }));
    result = '<h3>' + esc(item.schema.target) + '</h3><p class="equation">' + esc(data.formula) +
      '</p>' + table(scores) + facts({
        method: item.run,
        status: data.metadata && !data.metadata.valid ? 'withdrawn' : data.active === false && item.state === 'trial' ? 'superseded' : item.state,
        training_examples: item.observations, probes: item.probes.length,
        feature_visits: item.attempts.reduce((n,a) => n + a.visits, 0),
        strategy: item.comparison?.decision || 'No strategy change',
      }) + '<h3>Observed ranges</h3>' + table(item.schema.features.map((name, i) => ({
        input: name, low: item.envelope[i][0], high: item.envelope[i][1],
      })));
  } else {
    if (item.selected && (!data.metadata || data.metadata.valid)) controls += next('Record outcome', 'measure', item.run);
    result = facts(item);
  }
  if (data.events) result += '<h3>Evidence log</h3>' + data.events.map((e) =>
    '<details class="limits"><summary>' + esc(e.kind) + '</summary><pre>' +
    esc(JSON.stringify(e, null, 2)) + '</pre></details>').join('');
  return header + '<div class="nextSteps">' + controls + '</div>' + result;
}

function followLearning(action, value) {
  const data = record.result.data;
  const method = data.metadata ? data.result : data;
  const project = record.args.project || method.project;
  const target = {apply: 'forecast', inspect: 'memory', measure: 'outcome', revise: 'revise',
    reasonCase: 'infer', replayDomain: 'infer'}[action];
  choose(skills.find((s) => s.name === 'eic.' + target));
  el('field-project').value = project;
  if (action === 'replayDomain') {
    el('field-method').value = method.run;
    el('field-domain').value = value;
    el('inputs').requestSubmit();
  } else if (action === 'reasonCase') {
    el('field-method').value = method.run;
    const form = method.schemas.custom;
    const empty = (names) => Object.fromEntries(names.map(name => [name, []]));
    const sample = form ? {nodes: [], facts: empty(form.fields), links: empty(form.relations), start: []}
      : {measures: [{endpoint: '', reference: null, probe: null, direction: 'higher'}]};
    el('field-case').value = JSON.stringify(sample, null, 2);
    notice('Fill in your observations before running.');
  } else if (action === 'inspect') {
    el('field-run').value = value;
    el('inputs').requestSubmit();
  } else if (action === 'measure') el('field-forecast').value = value;
  else {
    el('field-method').value = value;
    if (action === 'apply') {
      const entries = method.schema.features.map((k, i) => [k, (method.envelope[i][0] + method.envelope[i][1]) / 2]);
      el('field-point').value = JSON.stringify(Object.fromEntries(entries), null, 2);
      notice('Inputs start at the midpoint of each observed range. Edit before running.');
    }
  }
}
