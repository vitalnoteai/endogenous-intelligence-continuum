'use strict';

function languageExpression(tree) {
  if (typeof tree === 'string') return tree;
  return tree[0] + '(' + tree.slice(1).map(languageExpression).join(', ') + ')';
}

function languageScores(scores) {
  const names = {evolved:'Learned program', previous_eic:'Prior EIC', repeat_last:'Repeat anchor',
    pooled:'Pooled vote', matched:'Matched vote', no_library:'Base language', frozen:'First program',
    incumbent:'Saved program'};
  const percent = (v) => (100 * v).toFixed(2) + '%';
  return table(Object.keys(names).filter(k => scores[k]).map(k => ({
    method:names[k], correct:scores[k].correct + ' / ' + scores[k].n,
    ...(scores[k].macro == null ? {} : {profile_mean:percent(scores[k].macro)}),
    ...(scores[k].grouped == null ? {} : {kernel_mean:percent(scores[k].grouped)}),
  })));
}

function profileScores(counts) {
  return languageScores(Object.fromEntries(Object.keys(counts).filter(k => k !== 'n')
    .map(k => [k, {correct:counts[k], n:counts.n}])));
}

function challengePanel(item, data) {
  const intro = (data.metadata && !data.metadata.valid ? '<h3>Withdrawn</h3>' : '') +
    '<p>' + esc(item.executions.toLocaleString() + ' recorded executions') + '</p>';
  if (!item.complete) return intro + '<p class="amber">' + esc(item.error) + '</p>';
  const decision = item.decision;
  return intro + '<h3>' + decision.passed.filter(Boolean).length + ' of 3 equal-history blocks passed</h3>' +
    '<p class="hint">The final program must beat both the first and base-language programs on correct ' +
    'predictions and mean profile accuracy in every block. All programs stayed fixed.</p>' +
    languageScores(decision.totals) +
    decision.blocks.map((scores, i) => expandStudy('Block ' + (i + 1) +
      (decision.passed[i] ? ' · Passed' : ' · Missed'), languageScores(scores))).join('') +
    expandStudy('Frozen programs', facts({final: languageExpression(item.programs.evolved),
      first:languageExpression(item.programs.frozen), base:languageExpression(item.programs.no_library),
      forecast_seal:item.seal})) + '<h3>All profiles</h3>' +
    Object.keys(decision.profiles).sort().map(d => {
      const counts = decision.profiles[d];
      return expandStudy(d + ' · ' + counts.evolved + ' / ' + counts.n, profileScores(counts));
    }).join('');
}

function evolutionPanel(item, data, active) {
  const status = data.metadata && !data.metadata.valid ? 'Withdrawn' : active ? 'Available for trials' :
    item.state === 'trial' ? 'Superseded' : titleCase(item.state);
  const intro = '<h3>' + esc(status) + '</h3><p>' + esc(item.executions.toLocaleString() +
    ' recorded executions across 30 profiles in 28 kernel groups') + '</p>';
  if (!item.complete) return intro + '<p class="amber">' + esc(item.error) + '</p>';
  const decision = item.decision;
  const nodes = item.blocks.map((block, i) => {
    const growth = block.growth;
    const label = 'Block ' + block.number + ' · ' + (decision.passed[i] ? 'Passed' : 'Missed') +
      ' · ' + block.scores.evolved.correct + ' / ' + block.scores.evolved.n;
    return expandStudy(label, languageScores(block.scores) +
      '<h3>Selected program</h3><pre>' + esc(languageExpression(growth.selected)) + '</pre>' +
      facts({selection:growth.origin, base_expressions:growth.tried.base, expressions_using_library:growth.tried.reuse,
        new_operations:growth.additions, forecast_seal:block.seal}) +
      expandStudy('Development finalists', table(growth.candidates.map(p => ({
        program:languageExpression(p.tree), origin:p.origin, fit:p.fit.correct + ' / ' + p.fit.n,
        check:p.check.correct + ' / ' + p.check.n, check_brier:p.check.brier.toFixed(4),
      })))));
  });
  const entries = item.library.map(op => {
    const args = Array.from({length:op.arity}, (_, i) => '$' + i).join(', ');
    return expandStudy(op.name + '(' + args + ')',
      '<pre>' + esc(languageExpression(op.body)) + '</pre>' + facts({original_arguments:op.inputs}) +
      (active ? btn('useLanguage', 'Use operation', '', 'stroke tiny', op.name) : ''));
  });
  const profiles = Object.keys(item.catalog).sort().map(d => {
    const counts = decision.profiles[d];
    const label = d + ' · ' + item.catalog[d].name + ' · ' + counts.evolved + ' / ' + counts.n;
    const summary = profileScores(counts);
    const rows = item.blocks.flatMap(b => Object.keys(item.catalog[d].goals).map(key => {
      const confirmed = b.replications[d].map(r => r.events[key].response);
      const guesses = b.forecasts.evolved[d][key];
      return {block:b.number, endpoint:key, correct:guesses.filter((v, i) => v === confirmed[i]).length,
        tested:confirmed.length};
    }));
    return expandStudy(label, summary + expandStudy('Endpoint results', table(rows)));
  });
  return intro + '<h3>' + decision.passed.filter(Boolean).length + ' of 3 blocks passed</h3>' +
    '<p class="hint">Each block must beat prior EIC and repeating the anchor on both correct predictions ' +
    'and mean accuracy across profiles. The remaining controls help explain the result.</p>' +
    languageScores(decision.totals) + nodes.join('') + '<h3>Learned operations</h3>' +
    '<p class="hint">A scan starts at zero. It updates its own register at each step. ' +
    'The numbered arguments can take new data or the outputs of earlier operations.</p>' +
    '<pre>' + esc(languageExpression(item.selected)) + '</pre>' + entries.join('') +
    '<h3>All profiles</h3>' + profiles.join('');
}
