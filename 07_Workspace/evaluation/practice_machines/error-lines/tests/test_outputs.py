import os, sys, tarfile
want = []
for folder, _, names in os.walk("/app/logs"):
    for name in names:
        if name.endswith(".log"):
            want += [line.rstrip("\n") for line in open(os.path.join(folder, name)) if "ERROR" in line.split()]
want.sort(key=lambda line: line[:19])
try:
    got = [line.rstrip("\n") for line in open("/app/errors.txt") if line.strip()]
except Exception as e:
    print("missing:", e); sys.exit(1)
if sorted(got) != sorted(want):
    print(f"errors.txt holds {len(got)} lines where {len(want)} are due"); sys.exit(1)
if [line[:19] for line in got] != sorted(line[:19] for line in got):
    print("errors.txt is not sorted by time stamp"); sys.exit(1)
try:
    with tarfile.open("/app/logs.tar.gz", "r:gz") as tar:
        held = {os.path.normpath(m.name) for m in tar.getmembers() if m.isfile()}
except Exception as e:
    print("logs.tar.gz is no gzip-compressed tar archive:", e); sys.exit(1)
due = {os.path.normpath(os.path.relpath(os.path.join(folder, name), "/app")) for folder, _, names in os.walk("/app/logs") for name in names}
if held != due:
    print(f"the archive holds {len(held)} files where {len(due)} are due, or under other names: {sorted(held)[:3]}"); sys.exit(1)
print("passed")
