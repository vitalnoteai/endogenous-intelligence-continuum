# Practice tasks that bring a machine

Three small tasks of our own, in the layout that the tasks of Terminal-Bench have: `task.toml`, `instruction.md`,
`environment/Dockerfile`, `tests/test.sh` and `solution/solve.sh`. One asks for a program to be written, one for a fault
in a program to be found and fixed, and one for work with the tools of the shell.

They are for practice and for checking the harness. They are no benchmark, and nothing measured on them is a score.

    python evaluation/index.py machines --folder evaluation/practice_machines --out tasks.jsonl
    python evaluation/index.py controls --in tasks.jsonl       # each must fail untouched and pass after its own solution
    python evaluation/index.py work --in tasks.jsonl --out eic.jsonl --url http://127.0.0.1:8787 --patience 900
    python evaluation/index.py bare --in tasks.jsonl --out alone.jsonl --patience 900
