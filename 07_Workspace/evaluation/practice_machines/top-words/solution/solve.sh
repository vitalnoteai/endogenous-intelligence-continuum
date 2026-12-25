cat > /app/wordcount.py <<'PY'
import re
import sys
from collections import Counter


def words(text):
    return re.findall(r"[a-z']+", text.lower())


def top(text, n):
    counts = Counter(words(text))
    return sorted(counts.items(), key=lambda item: (-item[1], item[0]))[:n]


if __name__ == "__main__":
    with open(sys.argv[1]) as f:
        for word, count in top(f.read(), int(sys.argv[2])):
            print(word, count)
PY
