"""Reconstruct historical settlement states, route charges and reserve movements."""

import ast
import csv
import io
import itertools
import json
from collections import Counter
from decimal import Decimal
from pathlib import Path
from zipfile import ZipFile

from telecom import sha


ROOT = Path(__file__).resolve().parents[2] / "phase1" / "settlement"


def cents(value):
    # Native totals add three cent-denominated components in binary floating point.
    amount = Decimal(str(value))*100
    nearest = round(amount)
    if abs(amount-nearest) > Decimal("0.00001"):
        raise ValueError("Amount is not cent-denominated")
    return nearest


def charged_traversals(settled, fees):
    count, residual = divmod(fees - 32*settled, 9)
    if residual or count < settled:
        raise ValueError("Encoded native route fee is inconsistent")
    return count


def journal(z, opening, banks):
    names = ["TRANSACTION_LEDGER_JOURNAL_AUDIT", "FINALIZED_TRANSACTION_AUDIT", "RECOVERY_AND_BURDEN_TRAJECTORY"]
    payloads = {n:z.read("output/"+n+".csv") for n in names}
    entries, events, trajectory = [list(csv.DictReader(io.StringIO(b.decode()))) for b in payloads.values()]
    final = {r["id"]:r for r in events}
    booked = set()
    postings = set()
    balance = {f"{a}:{b}":opening[a] for b in range(banks) for a in opening}
    start = sum(balance.values())
    for r in entries:
        tx, a, b = r["transaction_id"], r["debit_account"], r["credit_account"]
        debit, credit = int(r["debit_cents"]), int(r["credit_cents"])
        if tx in postings or not (a != b and -debit == credit > 0):
            raise ValueError("Inconsistent double-entry journal")
        postings.add(tx)
        balance[a] += debit
        balance[b] += credit
        if r["entry_type"].startswith("settlement"):
            f = final[tx]
            if (a,b,credit) != ("S:"+f["src"],"S:"+f["dst"],int(f["cents"])):
                raise ValueError("Finalized event differs from its posting")
            booked.add(tx)
    by_tick = Counter(int(r["tick"]) for r in events)
    if (len(final) != len(events) or booked != set(final) or len(trajectory) != 64
            or any(int(r["total_cents"]) != start or int(r["settled"]) != by_tick[t]
                   or int(r["tick"]) != t or int(r["min_cents"]) < 0 for t,r in enumerate(trajectory))
            or sum(balance.values()) != start or min(balance.values()) != int(trajectory[-1]["min_cents"])):
        raise ValueError("Journal, finalized events and trajectory disagree")
    return dict(seed=31, scope="Separate original saved synthetic journal; archival provenance only.",
                journal_entries=len(entries), finalized_events=len(events), ticks=len(trajectory),
                nonsettlement_postings=len(entries)-len(events), total_cents=start,
                final_balances_cents={a:sum(balance[f"{a}:{b}"] for b in range(banks)) for a in opening},
                charged_link_traversals=sum(int(r["route"]) for r in events),
                settled_principal_cents=sum(int(r["cents"]) for r in events),
                member_sha256={n:sha(b) for n,b in payloads.items()})


def archive_facts(archive, protocol):
    if sha(archive.read_bytes()) != protocol["archive_sha256"]:
        raise ValueError("D30 archive differs")
    with ZipFile(archive) as z:
        source = z.read(protocol["member"])
        if sha(source) != protocol["kernel_sha256"]:
            raise ValueError("D30 kernel differs")
        # Read only opening constants and design settings from the authenticated AST.
        # The generator, screening code and simulator are never imported or called.
        tree = ast.parse(source)
        env = {}
        for node in tree.body:
            if isinstance(node,ast.Assign) and (12 <= node.lineno <= 15 or node.lineno == 18):
                exec(compile(ast.Module([node], []), "<native-configuration>", "exec"),env)
        banks = env["N"]
        opening = {"S":env["SETTLEMENT_START"],"R":env["TREASURY_START"],"L":0}
        designs = {k:{p:env["DESIGNS"][k][p] for p in ["family","reserve_delay","reserve_band","release_limit","central_cost"]}
                   for k in protocol["architectures"]}
        return opening["R"]*banks, designs, journal(z,opening,banks)


def case(row, start_reserve, cfg):
    s, q, held, n = (row[k] for k in ["settled","terminal_backlog","held","created"])
    blocked = n-s-q-held
    principal = cents(row["gross_usd"])-cents(row["settled_usd"])-cents(row["unsettled_value_usd"])
    fees, fixed, loss, total = (cents(row[k]) for k in ["settlement_cost_usd","model_fixed_cost_usd",
                                                         "fraud_loss_usd","estimated_total_cost_usd"])
    reserve = cents(row["terminal_reserve_usd"])
    if (min(q,blocked,principal,reserve,start_reserve-reserve) < 0 or q != row["unsettled"]
            or s != row["legitimate_finalized"]+row["fraud_settled"]
            or not row["total_money_conserved"] or row["negative_balances"] or row["duplicate_finality"]
            or round(cfg["central_cost"]*100) != fixed or total != fees+fixed+loss
            or row["recovered_in_window"] != (row["recovery_minutes"] is not None)):
        raise ValueError("Historical D30 state or cost identity failed")
    return dict(seed=row["seed"],scenario=row["scenario"],design=row["architecture"],signal=row["signal"],
                workload_sha256=row["workload_sha256"], created=n,finalized=s,legitimate_finalized=row["legitimate_finalized"],
                held=held,blocked_other=blocked,queued=q,created_principal_cents=cents(row["gross_usd"]),
                finalized_principal_cents=cents(row["settled_usd"]),queue_principal_cents=cents(row["unsettled_value_usd"]),
                nonqueued_nonfinalized_principal_cents=principal,processing_fee_cents=fees,
                charged_link_traversals=charged_traversals(s,fees),fixed_cents=fixed,
                modeled_loss_cents=loss,modeled_total_cents=total,terminal_reserve_cents=reserve,
                drawn_reserve_cents=start_reserve-reserve,terminal_minimum_settlement_account_cents=cents(row["minimum_liquidity_usd"]),
                nonpayment_postings=row["ledger_postings"]-s,recovery_minutes=row["recovery_minutes"])


def run(archive):
    protocol = json.loads((ROOT / "protocol.json").read_bytes())
    start, designs, audit = archive_facts(archive,protocol)
    records, data_hashes = [], {}
    for seed in protocol["seeds"]:
        path = ROOT/"results"/f"seed_{seed}.json"
        data = path.read_bytes()
        data_hashes[path.name] = sha(data)
        records.extend(case(r,start,designs[r["architecture"]]) for r in json.loads(data))
    index = {(r["seed"],r["scenario"],r["design"],r["signal"]):r for r in records}
    expected = set(itertools.product(protocol["seeds"],protocol["scenarios"],designs,protocol["signals"]))
    if set(index) != expected or len(records) != len(index):
        raise ValueError("Missing or duplicate case")
    for seed,scenario in itertools.product(protocol["seeds"],protocol["scenarios"]):
        signatures={(r["workload_sha256"],r["created"],r["created_principal_cents"])
                    for r in records if r["seed"]==seed and r["scenario"]==scenario}
        if len(signatures)!=1:
            raise ValueError("Paired input differs")
    by_design = {}
    for d in designs:
        rows = [r for r in records if r["design"]==d]
        traversals = sum(r["charged_link_traversals"] for r in rows)
        count = sum(r["finalized"] for r in rows)
        by_design[d]=dict(cases=len(rows),traversals_per_finalized_pooled=traversals/count,
                          reserve_draw_cents_range=[min(r["drawn_reserve_cents"] for r in rows),max(r["drawn_reserve_cents"] for r in rows)],
                          queue_range=[min(r["queued"] for r in rows),max(r["queued"] for r in rows)],
                          recovery_timeouts=sum(r["recovery_minutes"] is None for r in rows))
    topology = json.loads((ROOT/"outage.json").read_bytes())
    evidence = [{k:r[k] for k in ["design","common_hub_id","common_hub_adjacent_to_all_banks","excluded_node_ids",
                                    "excluded_ids_present_in_topology","outage_window_end_backlog"]}
                for r in topology["rows"] if r["scenario"]=="hub_outage"]
    return records, dict(archive_sha256=protocol["archive_sha256"],source_sha256=protocol["kernel_sha256"],
                         historical_inputs_sha256={**data_hashes,"outage.json":sha((ROOT/"outage.json").read_bytes())},
                         cases=len(records),matched_blocks=len(records)//4,opening_reserve_cents=start,
                         nominal_link_units_per_interval=480,normal_processor_payment_ceiling_per_interval=175,
                         native_config=designs,by_design=by_design,outage_observations=evidence,archival_journal=audit)
