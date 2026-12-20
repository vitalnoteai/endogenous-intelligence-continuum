"""Validate observed recovery and persistence following a registered load probe."""


def validate_policy(policy, number, need):
    deadline = number(policy["restore_within_seconds"])
    persistence = number(policy["persistence_seconds"])
    horizon = number(policy["followup_seconds"])
    need(deadline >= 0 and persistence > 0 and horizon >= deadline + persistence,
         "insufficient prospective recovery horizon")
    need(number(policy["minimum_qualified_rate"]) > 0, "recovery service threshold missing")
    need(number(policy["ordinary_backlog_ceiling"]) >= 0 and bool(policy["backlog_ceiling_basis"]),
         "ordinary in-process work allowance missing")
    limits = policy["downstream_burden_limits"]
    need(isinstance(limits, dict) and limits, "downstream burden meters missing")
    for key, limit in limits.items():
        need(bool(key) and bool(limit["unit"]) and number(limit["upper"]) >= 0, "invalid burden limit")


def assess_followup(probe, policy, period, number, need):
    """Intervals report extrema from a complete ledger, in the registered units."""
    trace = probe["trace"]
    follow = probe["followup"]
    rows = follow["intervals"]
    need(rows and number(follow["origin_s"]) == number(trace["intervals"][-1]["end_s"]),
         "missing follow-up at the end of the registered load")
    baseline = {k: number(v) for k, v in trace["initial_reserves"].items()}
    limits = policy["downstream_burden_limits"]
    queue = number(trace["intervals"][-1]["backlog"])
    previous = number(0)
    good_since = None
    for row in rows:
        start, end = number(row["start_s"]), number(row["end_s"])
        need(start == previous and end > start, "non-contiguous follow-up")
        offered, served, qualified = (number(row[k]) for k in ("offered", "served", "qualified"))
        need(offered >= 0 and 0 <= qualified <= served <= queue + offered,
             "impossible follow-up service ledger")
        new_queue = queue + offered - served
        max_queue = number(row["maximum_backlog"])
        min_rate = number(row["minimum_qualified_rate"])
        obligations = number(row["maximum_open_restoration_obligations"])
        need(number(row["ending_backlog"]) == new_queue and max_queue >= max(queue, new_queue)
             and obligations >= 0 and obligations == int(obligations)
             and 0 <= min_rate <= qualified * period / (end - start), "invalid follow-up extrema")
        stocks = row["minimum_reserves"]
        burdens = row["maximum_downstream_burdens"]
        need(set(stocks) == set(baseline) and set(burdens) == set(limits),
             "omitted or added follow-up meter")
        stock_ok = all(number(stocks[k]) >= value for k, value in baseline.items())
        burden_ok = all(0 <= number(burdens[k]) <= number(limit["upper"]) for k, limit in limits.items())
        good = (qualified == served and min_rate >= number(policy["minimum_qualified_rate"])
                and max_queue <= number(policy["ordinary_backlog_ceiling"])
                and obligations == 0 and stock_ok and burden_ok)
        if not good:
            good_since = None
        elif good_since is None:
            good_since = start
        previous, queue = end, new_queue
    need(previous == number(policy["followup_seconds"]), "truncated follow-up window")
    return (queue == 0 and good_since is not None and good_since <= number(policy["restore_within_seconds"])
            and previous - good_since >= number(policy["persistence_seconds"]))
