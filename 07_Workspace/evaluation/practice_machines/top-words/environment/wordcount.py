import sys
from collections import Counter


def words(text):
    return text.split()


def top(text, n):
    counts = Counter(words(text))
    ranked = sorted(counts.items(), key=lambda item: item[1])
    return ranked[:n - 1]


if __name__ == "__main__":
    with open(sys.argv[1]) as f:
        for word, count in top(f.read(), int(sys.argv[2])):
            print(word, count)
