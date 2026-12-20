'use strict';

function seriesPanel(item, data) {
  const cards = item.cycles.map((row, i) => {
    const score = row.scores.candidate;
    const decision = row.state === 'trial' ? 'Retained' : titleCase(row.state);
    const detail = score ? score.matches + ' of ' + score.n + ' correct · ' +
      row.states + (row.states === 1 ? ' state' : ' states') : row.executions + ' native executions';
    const baseline = score ? 'Repeat last ' + row.scores.last_observation.matches +
      (row.scores.incumbent ? ' · Prior method ' + row.scores.incumbent.matches : '') : '';
    return '<button class="choiceCard" data-action="inspect" data-value="' + esc(row.run) +
      '"><span class="copy"><b>Open cycle ' + (i + 1) + '</b><small>' + esc(detail) + '</small>' +
      (baseline ? '<small>' + esc(baseline) + '</small>' : '') + '</span><span class="mint">' +
      esc(decision) + '</span>' + icon('ChevronRight', 15) + '</button>';
  });
  const status = data.metadata && !data.metadata.valid ? 'Withdrawn' : titleCase(item.state);
  return '<h3>' + esc(status) + '</h3><p>' + esc(item.completed + ' of ' + item.requested +
    ' cycles · ' + item.executions + ' native executions') + '</p>' +
    (item.error ? '<p class="amber">' + esc(item.error) + '</p>' : '') +
    '<div class="catalog">' + cards.join('') + '</div>' +
    '<p class="hint">Each decision describes what happened at the end of that cycle. ' +
    'Later cycles can learn from earlier measurements.</p>';
}

function streamMachine(machine) {
  const rows = machine.edges.map(([from, token, response, to, support]) =>
    ({from, event:machine.inputs[token], emit:machine.outputs[response], to, support}));
  return '<p>' + esc(machine.prefixes + ' observed histories → ' + machine.states +
    ' states · ' + machine.conflicts + ' conflicting observations') + '</p>' +
    table(rows) + expandStudy('How states were merged', table(machine.attempts));
}

function operatorPanel(item, data) {
  const status = data.metadata && !data.metadata.valid ? 'Withdrawn' :
    data.active === false && item.state === 'trial' ? 'Superseded' : titleCase(item.state);
  return '<h3>' + esc(item.target) + '</h3>' + facts({
    status, development_sequences:item.training,
    exact_sequences:item.score.matches + ' / ' + item.score.n, reused_method:item.source || 'None',
  }) + item.chain.map((machine, i) =>
    expandStudy('Procedure ' + (i + 1) + ' · ' + machine.states + ' states', streamMachine(machine))).join('') +
    expandStudy('Candidates', table(item.candidates));
}

function nativePanel(item, data) {
  const summaries = {first:'Initial method', last_observation:'Repeat last observation',
    candidate:'New method', incumbent:'Prior method'};
  const status = data.metadata && !data.metadata.valid ? 'Withdrawn' :
    data.active === false && item.state === 'trial' ? 'Superseded' :
    item.state === 'trial' ? 'Retained for trials' : titleCase(item.state);
  const intro = '<h3>' + esc(status) + '</h3><p>' +
    esc(item.executions + ' native executions · ' + item.covered + ' of 30 profiles completed') + '</p>';
  const changes = [];
  if (item.complete) {
    for (const [domain, forecasts] of Object.entries(item.forecasts.candidate)) {
      for (const [endpoint, forecast] of Object.entries(forecasts)) {
        const prior = item.forecasts.last_observation[domain][endpoint];
        if (forecast !== prior) changes.push({domain, endpoint, last:prior, forecast:forecast || 'Abstained',
          observed:item.observations[domain].at(-1).events[endpoint].response});
      }
    }
  }
  const scores = item.complete ? table(Object.entries(item.scores).map(([key, val]) =>
    ({procedure: summaries[key], correct:val.matches, tested:val.n, skipped:val.abstained}))) +
    '<p class="hint">Each score predicts the direction of a measured endpoint on the same final replication. ' +
    'Skipped predictions count as misses. Some measurements are deterministic. A shared seed alone cannot ' +
    'establish equal workloads.</p>' +
    (changes.length ? expandStudy('Changed forecasts · ' + changes.length, table(changes)) :
      '<p>The new method repeated every last observation.</p>') +
    expandStudy('Inspect the learned procedure', facts({inputs:item.candidate.fields,
      history:item.candidate.window || 'Entire sequence', seal:item.seal}) +
      streamMachine(item.candidate.machine)) +
    expandStudy('Development checks', table(item.progress) + table(item.board))
    : '<p class="amber">' + esc(item.error) + '</p>';
  const details = Object.keys(item.catalog).sort().map((domain) => {
    const meta = item.catalog[domain];
    const trials = item.observations[domain];
    const score = item.domain_scores?.[domain];
    const label = domain + ' · ' + meta.name + (score ? ' · ' + score.matches + '/' + score.n : '');
    if (!trials.length) return expandStudy(label, '<p>No completed pairs.</p>');
    const series = trials.map((r, i) => ({
      round:i+1, purpose:r.reason, seed:r.seed, reference:r.reference.setting, probe:r.probe.setting,
      shared_input_digest:r.reference.workload_hash ? 'Matched' : 'Unavailable',
    }));
    const outcomes = Object.keys(meta.goals).map(key => {
      const last = trials.at(-1);
      return {measurement:key, prefer:meta.goals[key], reference:last.reference.values[key],
        probe:last.probe.values[key], forecast:score ? item.forecasts.candidate[domain][key] || 'Abstained' : null,
        observed:last.events[key].response};
    });
    return expandStudy(label, '<h3>' + esc(meta.factor) + '</h3>' + table(series) +
      '<h3>Latest pair</h3>' + table(outcomes) + facts({kernel:meta.kernel}));
  });
  return intro + scores + '<h3>Native evidence</h3>' + details.join('');
}
