"""Recompute the public results. The versioned observations are left in place."""
from pathlib import Path
import hashlib,os,sys,subprocess,json
os.chdir(Path(__file__).parent)
if not __debug__:raise RuntimeError('Run without -O')
for filename,signature in [('Protocol.md','protocol.sha256'),('Followup.md','follow.sha256'),('Extensions.md','extensions.sha256')]:
 assert hashlib.sha256(Path(filename).read_bytes()).hexdigest()==Path(signature).read_text().split()[0]
results=json.loads(Path('results.json').read_text())
for program in ('verify','precision','followup','follow30','loss','sensitivity'):
 subprocess.run([sys.executable,program+'.py'],check=True)
assert json.loads(Path('results.json').read_text())==results and len(results)==30
print('All 30 numerical summaries matched. Supplemental checks passed.')
