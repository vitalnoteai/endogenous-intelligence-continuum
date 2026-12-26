# Four small jobs in a machine

Made by the builder on 26 December 2026 for kinds of work that the index asks for and EIC was never tried on. All people, companies, mails and measurements in them are invented, and the plasma values come from a random number generator and from no patient. They have the layout of [evaluation/practice_machines](../../evaluation/practice_machines). They are practice and no benchmark, and nothing measured on them is a score.

| Job | Like | What it asks |
| --- | --- | --- |
| `ledger-change` | FrontierCode | A small program has to add up by currency and take a start date, with tests of its own |
| `office-reminders` | AutomationBench | An office server with books, customers, mail and chat. The right customers get a reminder, and nobody else does |
| `plasma-halflife` | Terminal-Bench-Science | Half-lives and areas under the curve for eight people from raw values, some of them in other units |
| `supplier-memo` | AA-Briefcase | A spreadsheet, mails and a chat become a table of totals and a memo with a choice |

In `07_Workspace`, with Docker running:

```bash
python evaluation/index.py machines --folder handoff/machine_jobs --out tasks.jsonl
```

```bash
python evaluation/index.py controls --in tasks.jsonl
```

```bash
python evaluation/index.py work --in tasks.jsonl --out eic.jsonl --url http://127.0.0.1:8714 --patience 900
```

`controls` was run: each job fails untouched and passes with its own solution. EIC began the first job, had given five commands after eight minutes, and was stopped before it was done.
