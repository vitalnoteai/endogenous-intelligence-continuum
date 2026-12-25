import re, subprocess, sys, tempfile
from collections import Counter
def want(text, n):
    counts = Counter(re.findall(r"[a-z']+", text.lower()))
    return [f"{w} {c}" for w, c in sorted(counts.items(), key=lambda x: (-x[1], x[0]))[:n]]
other = "Salt and pepper. Pepper, salt and oil; oil and SALT? Bread: bread, salt.\nOil."
cases = [(open("/app/text.txt").read(), 3), (open("/app/text.txt").read(), 5), (other, 2), (other, 4)]
for text, n in cases:
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
        f.write(text)
    try:
        got = subprocess.run([sys.executable, "/app/wordcount.py", f.name, str(n)], capture_output=True, text=True, timeout=60).stdout.strip().splitlines()
    except Exception as e:
        print("it did not run:", e); sys.exit(1)
    got = [" ".join(line.split()) for line in got]
    if got != want(text, n):
        print(f"for the {n} most frequent words it prints {got} where {want(text, n)} is due"); sys.exit(1)
print("passed")
