In /app is a small command line program, `ledger`, with its tests. Two things are asked for:
1. Amounts in different currencies are added up as if they were one currency. `python -m ledger report FILE` has to print one line per account and currency instead: account, currency and total, sorted by account and then by currency code, as in `food EUR 12.50`.
2. A new option `--since YYYY-MM-DD` for `report` leaves out every entry before that day. An entry on that very day counts.
The tests that are there have to go on passing unless they state the old, wrong behaviour. Add tests for both changes under /app/tests. `python -m unittest discover -s tests` runs them.
