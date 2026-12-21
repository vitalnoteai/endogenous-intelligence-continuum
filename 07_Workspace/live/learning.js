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
        state.stage + (state.completed ? ' · ' + state.completed +
          (selected.name === 'eic.evolve' ? ' blocks scored' :
            selected.name === 'eic.native' ? ' cycles recorded' : ' trials recorded') : '');
    } catch {
      if (pending === controller) el('progressText').textContent = 'Status unavailable. Retrying…';
    }
  }
}
function fields(skill) {
  const options = ['budget', 'depth', 'probes', 'tolerance'];
  let main = '', limits = '', instrument = '';
  for (const [name, info] of Object.entries(skill.inputSchema.properties)) {
    if (skill.name === 'eic.develop' && ['domain', 'objectives', 'settings'].includes(name))
      instrument += field(name, info);
    else if (skill.persistent && options.includes(name)) limits += field(name, info);
    else main += field(name, info);
  }
  if (instrument) main += expandStudy('Simulator and objectives', instrument);
  return main + (limits ? '<details class="limits"><summary>Search limits and tolerance</summary>' + limits + '</details>' : '');
}

function learningPanel(data, summary) {
  const header = '<div class="testline">' + esc(summary) + '</div>';
  const item = data.metadata ? data.result : data;
  const next = (label, action, value = '') => btn(action, label, '', 'stroke tiny', value);
  const memory = next('Project memory', 'inspect');
  if (data.rows) {
    const study = data.study?.run ? '<h3>Reasoning across ' + data.study.domains + ' domains</h3>' +
      table([{stage: 'First attempt', matched: data.study.score.initial_matches, tested: data.study.score.n},
             {stage: 'After feedback', matched: data.study.score.matches, tested: data.study.score.n}]) +
      '<div class="nextSteps">' + next('Inspect domain study', 'inspect', data.study.run) + memory + '</div>' +
      '<h3>Simulator trials</h3>' + (data.remaining.length ?
        '<p class="hint">Awaiting a fresh pass · ' + esc(data.remaining.join(', ')) + '</p>' : '') : '';
    const pilot = data.pilot ? expandStudy((data.reused_pilot ? 'Reused' : 'Selected') +
      ' ranges from ' + data.pilot.probes.toLocaleString() + ' simulator probes',
      table(Object.entries(data.pilot.choices).map(([measurement, test]) =>
        ({measurement, settings: test.settings, distinct_values: test.rank[3]})))) : '';
    const flat = data.constant?.length ? '<p>Constant within tolerance. Try different ranges for ' +
      esc(data.constant.join(', ')) + '.</p>' : '';
    const cards = data.rows.map((row) => {
      const desc = row.kind ? new Date(row.stamp).toLocaleString() : row.matches + '/' + row.tested + ' within tolerance · ' + row.visits + ' visits';
      return '<button class="choiceCard" data-action="inspect" data-value="' + esc(row.run) +
        '"><span class="copy"><b>' + esc(row.target || row.outcome || titleCase(row.kind)) + ' · ' +
        esc(row.route || row.kind) + '</b><small>' + esc(desc) + '</small></span><span class="mint">' +
        esc(row.state || 'recorded') + '</span>' + icon('ChevronRight', 15) + '</button>';
    });
    return header + study + pilot + flat + '<div class="catalog">' + cards.join('') + '</div>' +
      (data.remaining && !study ? memory : '');
  }
  let controls = memory;
  if (!data.metadata && data.run) controls += next('Evidence log', 'inspect', data.run);
  let result = '';
  if (item.type === 'translation') {
    if (item.spec) {
      controls += next('Edit profile', 'editTranslation');
      if (item.state === 'realized' && (!data.metadata || data.metadata.valid))
        controls += next('Try readings', 'applyTranslation');
    }
    if (item.saved) controls += next('Original translation', 'inspect', item.saved);
    if (!item.study) controls += next('Check all 30 domains', 'inspectSource', 'P8');
    result = translationPanel(item, next);
  } else if (item.type === 'p11_decision') {
    controls += next('Load example', 'decisionExample');
    result = '<h3>Decision on P11</h3><p>' + esc(item.summary) + '</p>' +
      item.sections.map(s => '<h4>' + esc(s.title) + '</h4><p>' + esc(s.description) +
        '</p>' + table(s.rows)).join('') + item.limits.map(s=>'<p>' + esc(s) + '</p>').join('');
  } else if (item.type === 'finite_decision') {
    controls += item.initial ? next('Original decision','inspect',item.initial) : next('Add evidence','amendDecision');
    result = finitePanel(item);
  } else if (item.type === 'repair_study') {
    result = repairStudyPanel(item);
  } else if (item.type === 'discovery') {
    result = discoveryPanel(item);
  } else if (item.type === 'written') {
    if (item.answer.artifact) controls += next('Download CSV', 'saveProject');
    controls += item.initial ? next('Original project', 'inspect', item.initial) : next('Change requirements', 'amendProject');
    result = writtenPanel(item);
  } else if (item.type === 'campaign') {
    controls += next('New workload', 'newWorkload') + next('New installation', 'newSite');
    result = campaignPanel(item);
  } else if (item.type === 'generations') {
    result = generationPanel(item);
  } else if (item.type === 'diagnosis') {
    const p = item.proposal, outcomes = item.trials;
    result = '<h3>Failure analysis</h3><p>' + esc(p.reason || item.state) + '</p>' +
      (item.changed_scope ? facts({new_tests:p.tests, usable:p.trusted, plans:outcomes.actions.map(k=>k+1).join(', ')}) :
        (p.findings.length ? table(p.findings.map(f=>({step:f.stage, location:f.path.join('.') || 'output',
          expected:f.expected, recorded:f.observed}))) : '') +
        table(outcomes.baseline.map((v,i)=>({case:['Incident','Sibling 1','Sibling 2','Unaffected'][i],
          original:v ?? 'Tie', proposed:outcomes.repaired[i] ?? 'Held', reversed:outcomes.reversed[i] ?? 'Tie'})))) +
      expandStudy('Proposed change and verification','<pre>'+esc(JSON.stringify(p,null,2))+'</pre>');
  } else if (item.type === 'composition') {
    const m = item.match;
    const a = item.decisions;
    if (m && item.mapping && data.active !== false)
      controls += next('Review withdrawal', 'removeMapping', item.mapping);
    result = '<h3>Transfer checks</h3>' + facts({
      result:data.active === false ? 'Withdrawn' : item.state, mapping:item.mapping || 'No eligible pair'
    });
    if (m) result += table(m.stages.map((s,i) => ({role:m.roles[i], matches:s.exact,
      tests:s.tests, polarity:m.flip[i] == null ? 'Unknown' : m.flip[i] ? 'Reversed' : 'Aligned'}))) +
      '<h3>Recorded choices</h3>' + table(a.actions.map((action,i) => ({case:i+1,
        bank:a.banks[i] ?? 'Unknown', world:a.worlds[i] ?? 'Unknown', plan:action+1}))) +
      expandStudy('Mapping and rejected alternatives','<pre>' + esc(JSON.stringify(m,null,2)) + '</pre>');
  } else if (item.type === 'construction') {
    const c = item.candidate;
    const method = c.method;
    const graph = (program,task) => ({task, hops:program.hop, first:program.a+1,
      second:program.b+1, comparison:program.op, aggregate:program.reduce});
    result = '<h3>What the old method missed</h3><p>' +
      esc(c.contrast.question || c.contrast.reason) + '</p><h3>Building a new program</h3>' +
      table(item.parents.map((p,i) => graph(p,'Earlier ' + (i+1))).concat(
        method ? [graph(method.program,'New')] : [])) +
      facts({proposals:c.fit?.proposals || 0, exact:c.fit?.exact || 0,
        calibration:item.calibration?.orientation == null ? 'Unresolved' :
          item.calibration.orientation ? 'Reversed' : 'Aligned'}) +
      (item.decisions.length ? '<h3>Service predictions</h3><p>Costs assume the predicted state. ' +
        'The instrument reading sets the direction of the comparison.</p>' +
        table(item.decisions.map((d,i) => ({case:i+1, scores:d.trace.scores.join(' / '),
          plan:d.plan+1, cost:d.forecast?.cost ?? 'Unknown', basis:d.identified ? 'Calibrated' : 'Prior'}))) +
        table(item.plans.map((p,i) => ({plan:i+1, actions:p.join(' → ')}))) : '') +
      expandStudy('Learned rule and evidence','<pre>' + esc(JSON.stringify({
        production:item.production, method, calibration:item.calibration, witness:c.contrast.witness
      },null,2)) + '</pre>');
  } else if (item.type === 'investigation') {
    const e = item.evidence;
    result = '<h3>Measurement decisions</h3>' + facts({plan:e.plan+1, cost:item.cost,
      measurements:e.calls, stopped:e.reason, actions:item.selected.join(' → ')}) +
      (e.history.length ? table(e.history.map(row => ({
        question:row.question.question, gain:row.question.net_gain.toFixed(2),
        answer:row.observed ?? 'Unavailable', remaining:row.remaining.length
      }))) : '<p>No measurement was needed.</p>') +
      expandStudy('Policy and evidence', '<pre>' + esc(JSON.stringify(e, null, 2)) + '</pre>');
  } else if (item.type === 'problem') {
    result = '<h3>Service decisions</h3>' + table(item.rows_checked.map((r,i) => ({
      revision:i+1, service:r.scope, result:r.result.status, cost:r.result.cost ?? '—',
      checks:r.result.visits, retracted:r.result.invalidated.length,
      current:item.retired.includes(r.result.id) ? 'No' : 'Yes'
    }))) + item.rows_checked.map((row,i) => expandStudy('Revision ' + (i+1) + ' · ' + row.scope,
      '<p>' + esc(row.do_nothing.reason) + '</p>' +
      (row.chosen.trace ? table(row.chosen.trace) : '<p>' + esc(row.result.field || 'Infeasible') + '</p>') +
      expandStudy('Supporting observations', table(Object.values(row.result.dependencies).map(id =>
        item.graph[id].value))))).join('');
  } else if (item.type === 'reassessment') {
    controls += next('Source rounds', 'inspect', item.method);
    if (!data.metadata || data.metadata.valid) controls += next('Withdraw test', 'revise', item.run);
    result = item.complete ? '<h3>Cost inversions</h3>' +
      table(item.checks.map(r => ({round:r.round, excluded:r.excluded, tried:r.checked.length,
        previous:JSON.stringify(r.submitted), screened:JSON.stringify(r.selected)}))) +
      item.checks.filter(r => r.counterexample).map(r => expandStudy('Counterexample · round ' + r.round,
        '<pre>' + esc(JSON.stringify(r.counterexample,null,2)) + '</pre>')).join('') +
      '<h3>Fresh comparisons</h3>' + (item.retests.length ? table(item.retests.flatMap(r =>
        Object.entries(r.scores).map(([domain,v]) => ({round:r.round, trial:r.repetition, domain,
          vs_submitted_wins:v.parent.wins, losses:v.parent.losses, vs_predecessor_wins:v.original.wins,
          predecessor_losses:v.original.losses, unresolved:v.child.missed})))) : '<p>Selections were unchanged.</p>') :
      '<p>' + esc(item.error) + '</p>';
  } else if (item.type === 'successors') {
    if (item.complete && (!data.metadata || data.metadata.valid))
      controls += next('Check learning rules', 'reassess', item.run);
    controls += next('Initial rehearsal', 'inspect', item.method);
    if (!data.metadata || data.metadata.valid) controls += next('Withdraw test', 'revise', item.run);
    result = item.complete ? successorPanel(item) : '<p>' + esc(item.error) + '</p>';
  } else if (item.type === 'pilots') {
    if (item.complete && (!data.metadata || data.metadata.valid))
      controls += next('Evolve learning rules', 'successors', item.run);
    if (!data.metadata || data.metadata.valid) controls += next('Withdraw test', 'revise', item.run);
    result = item.complete ? servicePanel(item) : '<p>' + esc(item.error) + '</p>';
  } else if (item.type === 'invention') {
    if (!data.metadata || data.metadata.valid) {
      controls += next('Try a history', 'tryMethod', item.run) + next('Withdraw study', 'revise', item.run);
    }
    const rule = (r) => Array.isArray(r) ? r[0] + '(' + r.slice(1).join(', ') + ')' : r;
    const p = item.proposal, scores = item.results;
    const labels = {parent:'Parent rule', child:'Proposed rule', primitive:'Single expression',
      memory:'Earlier committee', active:'With chosen probes', fixed:'With fixed probes'};
    result = '<h3>Question from the evidence</h3><p>' + esc(item.question.question) + '</p>' +
      '<h3>Proposed ranking rule</h3><p class="equation">' + esc(rule(p.rule)) + '</p>' +
      '<p class="hint">' + esc(p.attempts.length) + ' rules compared · ' + esc(p.width) +
      ' procedure slots · ' + esc(item.verdict.authority) + '</p>' +
      '<h3>After resetting task memory</h3>' +
      table(['parent','child','primitive'].map(k => ({method:labels[k], correct:scores[k], tested:scores.n}))) +
      '<h3>Observation experiment</h3>' +
      table(['memory','active','fixed'].filter(k => k in scores).map(k => ({method:labels[k], correct:scores[k], tested:scores.n}))) +
      expandStudy('Chosen observations', table(item.probes.map(p => ({index:p.index, expected_gain:p.value.toFixed(4),
        observation:p.outcome, hypotheses_left:p.remaining})))) +
      expandStudy('Rules on development examples', table(p.attempts.map(t =>
        ({rule:rule(t.rule), correct:t.correct, tested:p.n})))) +
      expandStudy('Learned expressions', table(item.controls.child.map(([scope, tail, axis, count, reduction]) =>
        ({scope, history:tail === 1 ? 'Full' : 'Last third', axis, neighbors:count || 'Nearest set', reduction})))) +
      expandStudy('Review and ontology', facts(item.verdict) + facts(item.ontology.terms));
  } else if (item.type === 'procedure') {
    if (item.method) controls += next('Source study', 'inspect', item.method);
    result = item.state === 'abstained' ? '<p>' + esc(item.reason) + '</p>' :
      '<h3>Votes</h3>' + facts(item.votes) + item.paths.map((p, i) =>
        expandStudy('Procedure ' + (i+1) + ' · ' + p.forecast,
          '<p class="equation">' + esc(p.procedure.join(' · ')) + '</p>' + table(p.path))).join('');
  } else if (item.type === 'transfer') {
    controls += next('Language study', 'inspect', item.method);
    if (item.previous) controls += next('Original test', 'inspect', item.previous);
    else if (item.complete && (!data.metadata || data.metadata.valid))
      controls += next('Learn from errors and retest', 'repair', item.run);
    if (!data.metadata || data.metadata.valid) controls += next('Withdraw test', 'revise', item.run);
    result = item.complete
      ? '<h3>Fresh transfer test</h3>' + table([item.decision.totals]) +
        '<p class="hint">Both candidates deferred to the incumbent on ' + esc(item.fallback) +
        ' single-symbol histories. No method was replaced.</p>' +
        (item.repair ? '<h3>Choosing a procedure</h3>' + facts(item.choices) +
          '<p>Other kernels excludes the target simulator family when learning the repair. Rotated shifts the same choices to other cases.</p>' +
          expandStudy('Learned rule', '<pre>' + esc(JSON.stringify(item.repair.tree, null, 2)) + '</pre>') : '') +
        '<h3>Correct forecasts by profile</h3>' +
        table(Object.entries(item.decision.profiles).map(([profile, row]) => ({profile, ...row})))
      : '<p>' + esc(item.error) + '</p>';
  } else if (item.type === 'challenge') {
    controls += next('Language study', 'inspect', item.method);
    result = challengePanel(item, data);
  } else if (item.type === 'evolution') {
    const active = item.state === 'trial' && data.active !== false;
    if (active) controls += next('Predict a symbol', 'useLanguage') + next('Test frozen program', 'challenge', item.run);
    if (active) controls += next('Test procedure transfer', 'transfer', item.run);
    if (item.incumbent) controls += next('Prior library', 'inspect', item.incumbent);
    if (!data.metadata || data.metadata.valid) controls += next('Withdraw study', 'revise', item.run);
    result = evolutionPanel(item, data, active);
  } else if (item.type === 'series') {
    result = seriesPanel(item, data);
  } else if (item.type === 'native') {
    controls += next('Comparison study', 'inspect', item.study);
    if (item.previous) controls += next('Previous cycle', 'inspect', item.previous);
    if (!data.metadata || data.metadata.valid) controls += next('Withdraw run', 'revise', item.run);
    result = nativePanel(item, data);
  } else if (item.type === 'stream') {
    if (item.state === 'trial' && data.active !== false) controls += next('Apply procedure', 'useStream', item.run);
    if (!data.metadata || data.metadata.valid) controls += next('Withdraw procedure', 'revise', item.run);
    if (item.source) controls += next('Reused procedure', 'inspect', item.source);
    result = operatorPanel(item, data);
  } else if (item.type === 'reasoning') {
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
    if (item.review) {
      const review = item.review;
      controls += next('Review procedure', 'inspect', review.method);
      const findings = [{comparison: 'Candidate vs prior', ...review.prediction}];
      if (review.strategy) findings.push({comparison: 'Learned vs default search', ...review.strategy});
      result += '<h3>Reasoning at the time of the trial</h3>' + table(findings);
      if (review.veto) result += '<p>The review blocked search priority for the next trial.</p>';
    }
  } else {
    if (item.selected && (!data.metadata || data.metadata.valid)) controls += next('Record outcome', 'measure', item.run);
    result = facts(item);
  }
  if (data.events) result += '<h3>Evidence log</h3>' + data.events.map((e) =>
    '<details class="limits"><summary>' + esc(e.kind) + '</summary><pre>' +
    esc(JSON.stringify(e, null, 2)) + '</pre></details>').join('');
  return header + '<div class="nextSteps">' + controls + '</div>' + result;
}

function translationPanel(item, next) {
  const json = x => '<pre>' + esc(JSON.stringify(x, null, 2)) + '</pre>';
  const source = id => next(id, 'inspectSource', id);
  const limits = '<p class="hint">Finite software model. Each class question tests one property. ' +
    'An offline choice grants no real-world authority.</p>';
  if (item.study) {
    const study = item.study;
    const credits = x => x.required_ticks / 128;
    return '<h3>Shared budget across 30 services</h3>' +
      '<p>Minimum measurement credits per group if all 30 services draw from one shared pool. ' +
      'Each campaign contains 128 groups and includes its preparation costs.</p>' +
      table(study.campaigns.map(c=>({campaign:c.campaign,original:credits(c.methods.original),
        parent:credits(c.methods.parent),child:credits(c.methods.child)}))) +
      '<p>These are new calculations on archived P8 jobs. No new learning occurred.</p>' +
      expandStudy('Budget and shortfall checks',json(study)) + limits;
  }
  if (item.detail) {
    const d = item.detail, r = d.row;
    return '<h3>' + esc(item.target) + '</h3><p>' +
      esc(r.definition || r.semantics || r.statement) + '</p>' +
      '<h4>Executable question</h4><p class="equation">' + esc(d.question.condition) + '</p>' +
      (d.examples ? facts({module:r.module + ' · ' + r.module_name, passes:d.examples.positive,
        fails:d.examples.negative, formal_valuations:d.examples.valuations}) +
        expandStudy('Source mathematics', '<p>' + esc(r.sections['15']) + '</p>') +
        expandStudy('Evidence still required', table(Object.entries(r.clauses).map(([id,text])=>({id,text})))) +
        expandStudy('Directed connections', table(r.edges.map(e=>({link:e.relation,to:e.target,meaning:e.note})))) +
        expandStudy('All 25 sections', json(r.sections)) :
        expandStudy('Source and bindings', json(r))) + limits;
  }
  if (item.saved) return '<h3>Checked readings</h3>' +
    facts({readings:item.readings,choice:item.choice ?? 'Withheld'}) + limits;
  const a = item.assessment;
  const rows = a.trials.flatMap((trials,i)=>trials.map(t=>({case:i+1,action:t.action,
    delivered:t.reserve.delivered + ' / ' + t.reserve.required,
    result:t.feasible ? 'Feasible' : Object.keys(t.blockers).join(', '),
    review:t.events.map(x=>x.replaceAll('_',' ')).join(', ') || '—'})));
  const show = (node, path=[]) => node.read ?
    node.cases.flatMap(([v,n])=>show(n,[...path,node.read+' = '+JSON.stringify(v)])) :
    [{observations:path.join(' · ') || 'None needed', choice:node.choose}];
  return '<h3>' + esc(a.context) + '</h3>' +
    facts({outcome:titleCase(a.state),modules_used:a.modules.length, equations:item.spec.laws.length,
      cases:a.trials.length, observation_sets_tested:a.examined}) +
    (a.policy ? '<h4>Decision from observations</h4>' + table(show(a.policy)) :
      (a.witness ? facts({blocking_cases:a.witness.map(i=>i+1)}) : facts({cost_lower_bound:a.lower_bound}))) +
    '<h4>Shared capacity and checks</h4>' + table(rows) +
    expandStudy('Equations and source records', item.spec.laws.map(([k,id,e])=>
      '<p>' + source(id) + ' ' + esc(k) + ' = ' + esc(typeof e==='string' ? e : JSON.stringify(e)) + '</p>').join('')) +
    expandStudy('Decision evidence', json(a.trials)) +
    expandStudy('Ontology coverage and version', facts(item.counts) + json({ontology:a.ontology,translator:a.translator})) +
    limits;
}

function finitePanel(item) {
  const answer=item.answer;
  const row=(name,r)=>({stage:name,feasible:r.feasible,best:r.best ?? 'None',optimal:r.optimal});
  const stats=item.previous ? [row('Original',item.previous),row('Revised',answer)] : [row('Original',answer)];
  const choices=Object.keys(item.domains).map(k=>({
    variable:k,options:item.domains[k].join(', '),
    ...(item.previous ? {earlier:item.previous.choice?.[k] ?? 'None'} : {}),
    chosen:answer.choice?.[k] ?? 'None'
  }));
  const trace=item.trace;
  const method = trace.strategy==='sparse'
    ? '<h4>Recovery after reaching a table limit</h4><p>EIC combined compatible partial choices in batches.</p>' +
      table([{probed:trace.probed,materialized:trace.materialized,inputEntries:trace.source_entries}]) +
      expandStudy('Join sequence',table(trace.steps))
    : '<h4>Calculation order</h4><p>' + esc(trace.sequence.join(' → ')) + '</p>' +
      table([{computed:trace.computed,reused:trace.reused,total:trace.plan.cells}]) +
      '<p>Counts measure table entries. Reuse applies when both the inputs and the earlier calculations match.</p>';
  return '<h3>' + (item.initial ? 'Revised decision' : 'Decision and alternatives') + '</h3><p>' +
    esc(item.context) + '</p>' + table(stats) +
    (answer.choice ? '' : '<p>No assignment satisfies every requirement.</p>') +
    '<h4>Choices</h4>' + table(choices) + '<h4>Written goal</h4><pre>' + esc(item.goal) + '</pre>' +
    (item.change ? '<h4>New evidence</h4><p>' + esc(item.change.context) + '</p><pre>' +
      esc(item.change.goal) + '</pre>' : '') + method;
}

function repairStudyPanel(item) {
  if (item.mode === 'local') {
    let html = '<h3>Local repair</h3><p>' + esc(titleCase(item.strategy)) + ' search</p>' +
      table(item.search.map((s,i) => ({pass:i+1, rule:s.rule, operations:s.visits, fit:s.fit?'yes':'no'})));
    if (item.answer) {
      html += '<h4>Executable expression</h4><pre>' + esc(JSON.stringify(item.answer.program)) + '</pre>' +
        '<h4>Predictions</h4>' + table(item.observations.test.map((row,i) =>
          ({input:row,predicted:item.answer.predictions[i]})));
    } else html += '<p>' + esc(item.witness.reason) + '</p>';
    return html + '<h4>Checks and edits</h4><pre>' + esc(JSON.stringify(item.witness,null,2)) + '</pre>';
  }
  const p=item.practice;
  let html='<h3>Seven-area comparison</h3><p>' + esc(item.summary) + '</p>';
  for (const s of item.sections) {
    html += '<h4>' + esc(s.title) + '</h4><p>' + esc(s.description) + '</p>' + table(s.rows);
    for (const e of s.examples || []) {
      html += '<details class="limits"><summary>' + esc(e.title) + '</summary><p>' + esc(e.goal) +
        '</p><h4>Submitted answer</h4><pre>' + esc(JSON.stringify(e.answer,null,2)) +
        '</pre><p>' + esc(e.assessment) + '</p></details>';
    }
  }
  html += '<h3>How the search changed</h3>' +
    '<p>EIC recovered ' + esc(p.repairs) + ' previous misses and lost ' + esc(p.losses) +
    ' successes on the first practice test. It then evaluated ' + esc(p.schedules) +
    ' search schedules. The selected schedule recovered ' + esc(p.recovery) +
    ' additional cases on a new batch and lost ' + esc(p.regressed) + '.</p>' + table(p.rows) +
    '<p>Compare methods only within the same batch. Visits count primitive operations on vectors of examples.</p>';
  return html + item.limits.map(t=>'<p>' + esc(t) + '</p>').join('');
}

function discoveryPanel(item) {
  const precision = value => Number(value).toExponential(4);
  const history = item.state === 'reviewed';
  const title = history ? 'Independent tests' : 'New hypothesis';
  let html = '<h3>' + title + '</h3>';
  if (history) {
    html += '<p>Two AI reviewers checked competing methods and independently repeated the numerical tests. ' +
      'Each formula applies only within its measured range and computation budget.</p>' +
      table(item.studies.map(s => ({trial:s.id, application:s.title, review:s.status}))) +
      '<p>Hydrology stopped before submission. The existing method left too little room to pass the fixed error margin.</p>';
  }
  for (const s of item.studies) {
    const h = s.hypothesis, b = h.development.budget;
    html += '<h3>' + esc((s.id ? s.id + ' · ' : '') + s.title) + '</h3>' +
      '<p><b>' + esc(titleCase(s.status)) + '</b> · ' + esc(s.reason) + '</p>';
    if (s.probe) html += '<h4>Your test input</h4>' + table([s.probe]);
    if (s.metrics?.length) {
      html += table(s.metrics.map(m => ({measure:m.measure, 'EIC error':precision(m.peak),
        'best rival':precision(m.best), 'error ratio':m.factor.toFixed(2) + '×'}))) +
        '<p>The ratio includes a conservative rounding margin. Larger is better.</p>';
    }
    if (s.witness) {
      html += '<h4>Largest withheld error</h4>' + table([{input:s.witness.input,
        estimate:s.witness.answer, measured:s.witness.target, 'weighted error':precision(s.witness.error)}]);
    }
    html += '<p>' + esc(b.ops) + ' operations · ' + esc(b.constants) + ' constants · ' +
      'predicted error ceiling ' + esc(precision(h.predicted_upper)) + '</p>' +
      '<details class="limits"><summary>Formula and failure conditions</summary><p>' +
      esc(h.test) + ' ' + esc(h.reject) + '</p>' + table(s.equations) + '</details>';
  }
  return html;
}

function writtenPanel(item) {
  const a = item.answer, trace = a.trace;
  const detail = x => '<pre>' + esc(JSON.stringify(x,null,2)) + '</pre>';
  let html = '<h3>' + (item.initial ? 'Revised brief' : 'Written goal') + '</h3><p>' + esc(item.brief) + '</p>';
  if (a.artifact) {
    html += '<h3>' + esc(a.artifact.name) + '</h3>' + table(item.rows_preview);
    if (trace.revision) html += '<p class="hint">Updated ' + trace.revision.changed.length +
      ' requirements and retained ' + trace.revision.retained.length + '. ' +
      (trace.revision.prior_artifact === trace.revision.new_artifact ? 'The result is unchanged.' : 'The result changed.') + '</p>';
  } else html += '<h3>Delivery held</h3><p>' + esc(a.reason) + '</p>';
  html += '<h3>How EIC checked the result</h3>' +
    facts({states:trace.visited, feasible:trace.feasible, checks:Object.keys(a.checks).length, sources:Object.keys(a.sources).length}) +
    '<p class="hint">' + esc(a.limits.join(' ')) + '</p>';
  if (trace.expression) html += expandStudy('Rule learned from examples', detail({expression:trace.expression,...trace.experiment}));
  return html + expandStudy('Active requirements', table(a.requirements)) +
    (trace.context?.length ? expandStudy('Background statements',table(trace.context)) : '') +
    (trace.discarded.length ? expandStudy('Superseded requirements',table(trace.discarded)) : '') +
    expandStudy('Source files',detail(item.documents)) + expandStudy('Decision record',detail(a));
}

function campaignPanel(item) {
  const result = item.decision, outcome = result.native;
  const rules = item.probe_plan.features;
  const pct = 100 * result.queries / item.original_queries;
  const answer = (outcome.numerator / outcome.denominator).toLocaleString(undefined,{maximumFractionDigits:5});
  const dataset = item.campaign === null ? (item.training ? 'New installation' : 'Reused local calibration') :
    item.mode + ' · Campaign ' + item.campaign;
  const price = item.training ?
    'This local run used ' + item.training.training + ' preparation credits plus ' +
    item.training.baseline_setup + ' for the original plan. The comparison below counts only probes on this job.' :
    'These counts cover only this job. Campaign comparisons include the cost of learning the rules.';
  let body = '<h3>Service plan</h3><p>' + esc(item.target) + ' · ' + esc(dataset) + '</p>' +
    facts({installation:item.site, outcome:answer + ' ' + outcome.unit, violations:outcome.violations,
      setting:result.setting, evidence:item.state}) +
    '<h3>Measurements used</h3><p class="hint">' + esc(price) + '</p>' +
    '<div class="probeBars">' + [['Original',100,item.original_queries],['Selected',pct,result.queries]]
      .map(([title,width,n]) => '<div><span>' + title + '</span><span class="probeTrack"><span style="width:' +
        Number(width) + '%"></span></span><b>' + esc(n) + '</b></div>').join('') + '</div>' +
    '<h3>Six selected components</h3>' + table(item.options);
  if (rules) {
    body += expandStudy('Which controls affected each component', table(rules.map((mask,i) => ({
      component:i+1, controls:[0,1,2,3,4,5].filter(bit=>mask & (1 << bit)).map(bit=>bit+1).join(', ')}))));
  } else {
    body += '<p>The installation had no approved calibration yet. This plan used general measurements.</p>';
  }
  const detail = item.artifact.plans[0].source ? 'Software changes' :
    item.artifact.plans[0].point ? 'Spatial forecasts and intervals' : 'Full service artifact';
  body += expandStudy(detail,'<pre>'+esc(JSON.stringify(item.artifact,null,2))+'</pre>') +
    expandStudy('Measured settings and responses', '<pre>'+esc(JSON.stringify({
      settings:item.probe_plan.probes, observations:item.observations, receipt:result},null,2))+'</pre>');
  if (item.training) body += expandStudy('How the new rule was learned',
    '<pre>'+esc(JSON.stringify(item.training,null,2))+'</pre>');
  if (item.matrix) {
    const percent = v => (v * 100).toFixed(2) + '%';
    body += '<h3>Three reviewed campaigns</h3>' +
      '<p>Credits per workload across three installations, including preparation spread over 128 workloads. Lower costs are better.</p>' +
      table(item.comparison.map(row => ({campaign:row.campaign, site:row.calibrated_site, optimal:row.complete_optimal_services + '/384',
        parent:row.parent_credits.toFixed(2), child:row.child_credits.toFixed(2),
        saved:percent(row.parent_saving), vs_original:percent(row.original_saving)}))) +
      '<p class="hint">A different installation received calibration each time. The jobs changed while each ' +
      'installation kept its controls. With just 16 workloads, preparation cost more than the savings in every model.</p>' +
      expandStudy('Explore all 30 domains','<p>Each cell shows the savings over the previous version. ' +
      'Select a cell to open the corresponding service and campaign.</p>' +
      '<div class="tableWrap"><table class="serviceMatrix"><thead><tr><th>Service</th>' +
      '<th>1</th><th>2</th><th>3</th></tr></thead><tbody>' + item.matrix.map((r,i) =>
        '<tr><td>'+esc(r.service)+'</td>'+r.savings.map((v,j) => '<td>' +
          btn('campaignCase',percent(v),'','stroke tiny',i+'-'+j)+'</td>').join('')+'</tr>').join('') +
        '</tbody></table></div>');
  }
  return body;
}

function generationPanel(item) {
  const p = item.proposal, e = p.edit, archive = item.recorded;
  const order = r => r.priority === 'mass' ? 'Largest groups first' : 'First seen';
  const verdict = v => v === undefined ? 'No proposal' : v ? 'Passed' : 'Held';
  const columns = xs => xs.map(i => i + 1).join(', ');
  let body = '<h3>Learning rule</h3>' +
    '<p>' + (e ? (e.remove.length ? 'Try sharing an observation across different values in column ' +
        columns(e.remove) : 'Try splitting observations by column ' + columns(e.insert)) + '.' :
        'No eligible change was found.') + '</p>' +
    table([item.parent, item.child].map((r,i) => ({
      rule:i ? 'Candidate' : 'Parent', columns:columns(r.features), probe_order:order(r)}))) +
    facts({alternatives:p.alternatives.length, validation:verdict(item.checks.validation),
      audit:verdict(item.checks.audit), development:item.state});
  if (item.practice) {
    const a = item.practice;
    body += '<h3>New observations</h3>' +
      facts({rule:a.rule, answered:a.observed, covered:a.covered+' / '+a.answers.length,
        next_row:a.next === null ? 'Complete' : a.next}) +
      '<p class="hint">Row indices begin at zero. A blank answer means no matching observation yet.</p>' +
      expandStudy('Predictions by row','<pre>'+esc(JSON.stringify(a.answers))+'</pre>');
  }
  if (archive) {
    body += '<h3>Recorded attempt ' + esc(item.attempt) + '</h3>' +
      facts({review:archive.approved ? 'Approved' : 'Held', consecutive:archive.streak,
             training_credits:archive.fee});
    if (archive.curves.length) {
      body += '<p>Lower costs are better. Each line shows average excess cost per decision over 128 groups. ' +
        'Credits include training and measurements.</p>';
      for (const {service,unit,lines} of archive.curves) {
        const series = Object.entries(lines), max = Math.max(1,...series.flatMap(([,d])=>d.loss));
        const colors = {ancestor:'#98a1b7',parent:'#c99355',child:'#289e87'};
        const strokes = series.slice().reverse().map(([name,d]) =>
          '<polyline fill="none" stroke="' + colors[name] + '" stroke-width="2.5" ' +
          (name === 'ancestor' ? 'stroke-dasharray="5 4" ' : '') +
          'points="' + d.loss.map((v,i)=>(8+3*i)+','+(113-105*v/max)).join(' ') + '"/>').join('');
        body += '<h4>'+esc(service)+' · '+esc(unit)+'</h4>' +
          '<svg role="img" aria-label="Average loss by observation budget" viewBox="0 0 400 136" width="100%">' +
          '<path d="M8 6V114H392" stroke="currentColor" opacity=".3" fill="none"/>' + strokes +
          '<g fill="currentColor" font-size="11"><text x="8" y="130">0</text>' +
          '<text x="196" y="130" text-anchor="middle">256 credits</text>' +
          '<text x="392" y="130" text-anchor="end">512</text></g></svg>' +
          table(['ancestor','parent','child'].map(name => ({rule:titleCase(name), initial:lines[name].loss[0],
            final:lines[name].loss.at(-1), to_target:lines[name].credits ?? 'Missed',
            reached:lines[name].hit + '/128'})));
      }
      body += '<p class="hint">Gray dashed line · ancestor. Amber · parent. Green · child. ' +
        'Target cost uses the median credits among groups that cut loss by 10% at two consecutive checks.</p>';
    }
  } else {
    body += '<p>Local development check only. This proposal has no external review or installation authority.</p>';
  }
  return body + expandStudy('Reversal and evidence','<pre>'+esc(JSON.stringify(p,null,2))+'</pre>');
}

function successorPanel(item) {
  const expr = e => Array.isArray(e) ? e[0] + '(' + expr(e[1]) + ', ' + expr(e[2]) + ')' : e;
  const rows = item.rounds.flatMap((r,i) => Object.entries(r.scores).map(([domain,s]) => ({
    round:i+1, service:domain, plans:s.child.plans, missed:s.child.missed,
    better_than_parent:s.parent.wins, worse:s.parent.losses,
    better_than_original:s.original.wins, worse_than_original:s.original.losses
  })));
  return '<h3>After resetting task memory</h3><p>Each round uses new examples and 72 fresh public simulations. A tie does not count as progress.</p>' +
    table(rows) + item.rounds.map((r,i) => {
      const p = r.proposal;
      return '<h3>Round ' + (i+1) + '</h3>' + facts({parent:expr(p.parent), proposed:expr(p.child),
        development_loss:p.previous + ' → ' + p.selected, training_checks:r.training_visits, test_checks:r.evaluation_visits}) +
        expandStudy('Tested edits',table(p.attempts.map(a => ({rule:expr(a.expression), loss:a.loss})))) +
        expandStudy('Rebuilt procedures','<pre>' + esc(JSON.stringify(r.policies,null,2)) + '</pre>') +
        expandStudy('Plan costs',table(r.records.map(t => {
          const [a,b,c] = t.score.assessments;
          return {service:t.domain, group:t.group+1, variant:t.variant, original:a.value ?? '—',
            parent:b.value ?? '—', proposed:c.value ?? '—', unit:c.unit ?? '—'};
        })));
    }).join('');
}

function servicePanel(item) {
  const names = {D21:'Rail freight', D04:'Water', D17:'Manufacturing'};
  const arms = ['default', 'global', 'learned'];
  const labels = ['Original order', 'Single rule', 'Conditional rule'];
  const stats = Object.entries(item.summary).flatMap(([id, s]) => arms.map((arm, i) => ({
    service:names[id], search:labels[i], mean:s[arm].mean ?? '—', unit:s.unit,
    plans:s[arm].plans, optimal:s[arm].optimal, unresolved:s[arm].unresolved,
    proved:s[arm].proved, requests:s[arm].requests
  })));
  const rule = expression => expression.map(k => (k < 0 ? '− ' : '+ ') +
    item.training.features[Math.abs(k)-1]).join(' ').replace(/^\+ /,'') || 'original order';
  const c = item.training.conditional;
  const learned = Array.isArray(c) ? rule(c) :
    'If ' + c.field.replaceAll('_',' ') + ' ≤ ' + c.cut + ', use ' + rule(c.left) + '. Otherwise use ' + rule(c.right);
  const panels = Object.entries(names).map(([d, name]) => {
    const rows = item.records.filter(r => r.domain === d);
    return expandStudy(name + ' · inspect plans', rows.map(r => {
      const selected = r.score.assessments[2];
      const details = r.score.assessments.map((a,i) => ({search:labels[i], outcome:a.verdict, cost:a.value ?? '—',
        optimum:a.best_value ?? '—', checks:r.pair[i].visits}));
      return expandStudy('Group ' + (r.cohort+1) + ' · ' + r.variant + ' · ' + selected.verdict,
        table(details) + (selected.trace ? table(selected.trace) : '') +
        expandStudy('Observations and submissions', '<pre>' + esc(JSON.stringify({task:r.task, attempts:r.pair},null,2)) + '</pre>'));
    }).join(''));
  }).join('');
  return '<h3>Service plans</h3><p>Lower cost is better. Means cover valid plans. Each plan gets ' +
    esc(item.limit) + ' transition checks. These are public simulations.</p>' + table(stats) +
    '<h3>What EIC learned</h3>' + facts({single:rule(item.training.rule), conditional:learned,
      rules_tested:item.training.trials.length}) + panels + expandStudy('Process measurements',table(item.meter));
}

function followLearning(action, value) {
  const data = record.result.data;
  const method = data.metadata ? data.result : data;
  const project = record.args.project || method.project;
  const target = {apply: 'forecast', inspect: 'memory', measure: 'outcome', revise: 'revise', repair: 'transfer',
    successors: 'successors', reassess: 'reassess', removeMapping: 'compose',
    newSite: 'campaigns', newWorkload: 'campaigns', campaignCase:'campaigns', amendProject:'projects',
    amendDecision:'decide', decisionExample:'decide',
    editTranslation:'translate', applyTranslation:'translate', inspectSource:'translate',
    challenge: 'challenge', transfer: 'transfer', tryMethod: 'try_method', useLanguage: 'operator', useStream: 'transduce', reasonCase: 'infer', replayDomain: 'infer'}[action];
  choose(skills.find((s) => s.name === 'eic.' + target));
  el('field-project').value = project;
  if (action === 'editTranslation') {
    el('field-request').value = JSON.stringify(method.spec,null,2);
    el('field-request').focus();
  } else if (action === 'applyTranslation') {
    el('field-saved').value = method.run;
    el('field-request').value = JSON.stringify(Object.fromEntries(method.assessment.measurements.map(
      k=>[k,method.spec.worlds[0].values[k]])),null,2);
    el('field-request').focus();
  } else if (action === 'inspectSource') {
    el('field-source').value = value;
    el('field-source').focus();
  } else if (action === 'decisionExample') {
    el('field-request').value=JSON.stringify(method.example,null,2);
    el('field-request').focus();
  } else if (action === 'amendDecision') {
    el('field-initial').value=method.run;
    el('field-method').value=method.method || 'dense';
    el('field-request').placeholder='Supply an object with context and goal. All earlier sentences remain active.';
    el('field-request').required=true;
    el('field-request').focus();
  } else if (action === 'amendProject') {
    el('field-initial').value = method.run;
    el('field-brief').value = '';
    el('field-brief').required = true;
    el('field-brief').placeholder = 'Describe what changed. Earlier requirements still apply.';
    el('field-documents').value = '{}';
    el('field-brief').focus();
  } else if (action === 'campaignCase') {
    const [index,pass] = value.split('-').map(Number);
    el('field-domain').value = method.matrix[index].service;
    el('field-campaign').value = pass + 1;
    el('field-group').value = method.group;
    el('field-site').value = method.site;
    el('inputs').requestSubmit();
  } else if (action === 'newSite' || action === 'newWorkload') {
    el('field-domain').value = method.target;
    el('field-site').value = method.site;
    el('field-group').value = method.group;
    el('field-campaign').value = method.campaign ?? 3;
    el('field-mode').value = action === 'newSite' ? 'New installation' : 'New workload';
    el('field-installation_run').value = action === 'newSite' ? '' :
      (method.training ? method.run : method.installation_run || '');
    el('inputs').requestSubmit();
  } else if (action === 'removeMapping') {
    el('field-withdraw').value = value;
    notice('Run to withdraw this mapping and its dependent choices. Earlier source methods stay available.');
  } else if (action === 'repair') {
    el('field-method').value = method.method;
    el('field-previous').value = value;
    notice('Learn from this test and freeze the repair before 720 new simulator executions.');
  } else if (action === 'tryMethod') {
    el('field-method').value = value;
    el('field-case').value = JSON.stringify({query:2, events:[['a',1,3],['b',2,2],['a',1,5],['b',2,4]]}, null, 2);
    notice('Enter a query and 4 to 128 chronological observations.');
  } else if (action === 'useLanguage') {
    el('field-method').value = method.run;
    const count = value ? method.library.find((e) => e.name === value).arity : 0;
    const sample = count ? {call:value, inputs:Array.from({length:count}, () => [])} :
      {query:1, events:[['', 1, 0]]};
    el('field-case').value = JSON.stringify(sample, null, 2);
    notice(count ? 'Supply equal-length arrays of numbers.' : 'Supply observed symbols, settings and sizes.');
  } else if (action === 'replayDomain') {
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
