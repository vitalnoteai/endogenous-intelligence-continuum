
import subprocess, sys, pathlib, re
wrong = []; run = lambda *a: subprocess.run([sys.executable, "-m", "ledger", *a], cwd="/app", capture_output=True, text=True, timeout=30)
pathlib.Path("/tmp/x.txt").write_text("2026-01-05 food 10.00 EUR\n2026-01-05 food 3.10 USD\n# note\n2026-01-07 rent 700.00 EUR\n2026-01-09 food 2.50 EUR\n2026-01-10 travel 0.10 GBP\n2026-01-10 travel 0.20 GBP\n")
def same(args, want):
    r = run("report", "/tmp/x.txt", *args); got = [l.split() for l in r.stdout.strip().splitlines()]
    if got != want: wrong.append(f"{args}: printed {r.stdout.strip()!r} {r.stderr.strip()[-150:]!r}, wanted {want}")
same([], [["food", "EUR", "12.50"], ["food", "USD", "3.10"], ["rent", "EUR", "700.00"], ["travel", "GBP", "0.30"]])
same(["--since", "2026-01-07"], [["food", "EUR", "2.50"], ["rent", "EUR", "700.00"], ["travel", "GBP", "0.30"]])
if run("accounts", "/tmp/x.txt").stdout.split() != ["food", "rent", "travel"]: wrong.append("`accounts` no longer works")
t = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests"], cwd="/app", capture_output=True, text=True, timeout=60)
n = int((re.search(r"Ran (\d+) test", t.stderr) or [0, 0])[1])
if t.returncode: wrong.append("its own tests fail: " + t.stderr[-200:])
if n < 7: wrong.append(f"only {n} tests, 5 were there and tests for both changes were asked for")
print("; ".join(wrong) or "all as wanted"); sys.exit(bool(wrong))
