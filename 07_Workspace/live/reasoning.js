'use strict';

function expandStudy(title, body) {
  return '<details class="limits"><summary>' + esc(title) + '</summary>' + body + '</details>';
}

function studyPanel(item, active, meta) {
  const status = meta && !meta.valid ? 'Withdrawn' : active ? 'Available for trials'
    : item.state === 'held' ? 'Held for more evidence' : 'Superseded';
  const score = item.score;
  const methods = item.folds.map((fold) => {
    const groups = Object.entries(fold.tests).map(([key, tests]) => {
      const ordered = [...tests].sort((a, b) => a.order - b.order);
      const steps = fold.rounds[key].map(({examples, tested, misses}, index) => ({
        round: index + 1, taught: examples, checked: tested, errors: misses,
      }));
      return '<h3>' + esc(titleCase(key)) + '</h3>' + table(steps) + ordered.map((method) => {
        const solution = method[method.preferred];
        const checks = method.selected;
        const counter = solution.counterexamples.map((row) => ({
          case_index: row.example, missing: row.missing, extra: row.extra, total_difference: row.difference,
        }));
        return '<h3>' + esc(method.order + ' · ' + method.goal) + '</h3>' +
          '<p class="equation">' + esc(solution.expression) + '</p>' +
          facts({search: method.preferred === 'warm' ? 'With reuse' : 'From scratch',
                 attempts: solution.visits, discovery_errors: solution.difference,
                 initial_withheld: method.initial.matches + '/' + checks.n,
                 withheld: checks.matches + '/' + checks.n,
                 from_scratch: method.cold_test.matches + '/' + checks.n}) +
          (checks.first_miss ? facts({first_miss: checks.first_miss}) : '') +
          (counter.length ? expandStudy('Errors during search', table(counter)) : '');
      }).join('');
    }).join('');
    return expandStudy('Fold ' + fold.number + ' · procedures in learning order', groups);
  }).join('');
  const overview = '<h3>' + esc(status) + '</h3>' + table([
    {search: 'First attempt', matches: score.initial_matches, tested: score.n},
    {search: 'Final examples without reuse', matches: score.cold_matches, tested: score.n},
    {search: 'Final selection', matches: score.matches, tested: score.n},
  ]) + '<p class="hint">' + esc(score.procedures + ' procedures · ' + score.composed +
      ' selected with reuse · ' + score.visits.toLocaleString() + ' total attempts') + '</p>' +
    (!item.informative ? '<p>A goal lacked both positive and negative examples.</p>' : '') +
    expandStudy('Study details', facts({run: item.run, source_groups: Object.keys(item.split).length,
      prior_examples: item.history, prior_methods: item.reused, per_search_limit: item.budget,
      ...(item.incumbent ? {previous_method_failures: item.incumbent.failures} : {})}));
  if (!item.domains.length) return overview + '<h3>Learned procedures</h3>' + methods;
  const cases = item.domains.map((d) => {
    const name = d.domain + ' · ' + d.name;
    const detail = d.gains + ' gains · ' + d.losses + ' losses · ' + d.ties + ' ties' +
      (d.tradeoff ? ' · opposing outcomes' : '');
    const count = (d.pair_matches + d.meter_matches) + '/' + (4 + d.meter_tests);
    const copy = '<span class="copy"><b>' + esc(name) + '</b><small>' + esc(detail) + '</small></span>' +
      '<span class="mint">' + esc(count) + '</span>';
    return active ? '<button class="choiceCard" data-action="replayDomain" data-value="' + esc(d.domain) +
      '">' + copy + icon('ChevronRight', 15) + '</button>' : '<div class="choiceCard">' + copy + '</div>';
  }).join('');
  return overview + expandStudy('Inspect the learned procedures', methods) +
    '<h3>Recorded domains</h3><p class="hint">Counts show exact set matches for outcomes and dependencies. ' +
    (active ? 'Choose a domain to replay its evidence and save the result.' : '') +
    '</p><div class="catalog">' + cases + '</div>';
}

function inferencePanel(item, meta) {
  const label = meta && !meta.valid ? 'Withdrawn' : titleCase(item.state);
  let body = '<h3>' + esc(label + ' · ' + item.target) + '</h3>';
  if (item.disagreements) return body + facts({disagreements: item.disagreements});
  const explain = (sets) => Object.entries(sets).map(([goal, answer]) => {
    const details = '<p class="equation">' + esc(answer.expression) + '</p>' +
      (answer.trace ? table(answer.trace.map(({operation, slot, rounds, count, preview}) =>
        ({operation: rounds ? operation + ' × ' + rounds : slot === null ? operation : operation + ' ' + slot,
          count, preview}))) : '');
    return expandStudy(goal + ' · ' + answer.count + ' members', details);
  }).join('');
  if (!item.domain) {
    const rows = Object.entries(item.results).map(([goal, answer]) => ({goal, members: answer.members}));
    return body + table(rows) + '<h3>Procedure traces</h3>' + explain(item.results);
  }
  const rows = item.meters.map((m) => ({
    meter: m.meter, reference: m.reference, probe: m.probe, unit: m.unit,
    dependencies: m.results.dependencies.count, reads: m.results['first reads'].count,
    definitions: m.results['first definitions'].count,
  }));
  return body + '<p>' + (item.tradeoff ? 'Outcomes moved in opposing directions.' :
    'No opposing directions were detected.') + '</p>' + table(item.measures) +
    expandStudy('How outcomes were classified', explain(item.results)) +
    '<h3>Resource measurements</h3>' + table(rows) +
    '<p class="hint">The first meter shows the full trace. Enter a meter name to focus on it.</p>' +
    item.meters.map(m => expandStudy(m.meter + ' · source definitions', table(m.definitions) +
      explain(m.results))).join('') + expandStudy('Recorded sources', facts(item.source));
}
