"""Prediction subprocess. Accept only the cases via stdin and the selected entry point."""
import contextlib, gzip, importlib, json, sys
from pathlib import Path

root = Path(sys.argv[1]).resolve()
entry = sys.argv[2]
sys.path.insert(0, str(root))
cases = json.load(sys.stdin)
with contextlib.redirect_stdout(sys.stderr):
    if entry == 'd70e8e1':
        from bridge.continuum.language.application import apply_case
        model = json.loads(gzip.decompress((root / 'verification/continuum/language-study.json.gz').read_bytes()))['result']
        output = [apply_case(model,case)['output'] for case in cases]
    else:
        module, _, name = entry.partition(':')
        output = getattr(importlib.import_module(module), name or 'predict_many')(cases)
if not isinstance(output,list) or len(output)!=len(cases):
    raise ValueError('Expected one output per case in a list')
json.dump(output,sys.stdout,allow_nan=False,separators=(',',':'))
