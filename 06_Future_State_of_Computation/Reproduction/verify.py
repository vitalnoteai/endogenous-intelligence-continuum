"""Python 3.12 and Node 22+, no pip packages. Compare outcomes, never require timing equality."""
from pathlib import Path
from collections import defaultdict
import gzip,base64,subprocess,json,hashlib,tempfile,sys
p=Path(__file__).resolve().parent
blob=(p/'measurements.b64').read_text().strip()
e=json.loads(gzip.decompress(base64.b64decode(blob)))
if '--extract' in sys.argv:
    q=p/'decoded';q.mkdir(exist_ok=True)
    for name,v in e.items():
        assert name.isascii() and name.replace('-','').isalnum()
        (q/(name+'.json')).write_text(json.dumps(v,indent=2,ensure_ascii=False))
def check(directory,key,partial=False):
    blob=subprocess.check_output(['node',str(directory/'studies.mjs')]+(['--partial']if partial else []),text=True)
    raw=defaultdict(str)
    for line in blob.splitlines():
        if line.startswith('STUDY '):
            _,day,data=line.split(' ',2);raw[day]+=data
    expected=e[key]['studies']
    assert set(raw)==set(expected)
    for day,b64 in raw.items():
        r=json.loads(gzip.decompress(base64.b64decode(b64)))
        assert all(expected[day][k]==r[k] for k in ['observations','hash','checks']), (key,day)
    print(key, len(raw),'outcome tables matched.',sum(x['checks']for x in expected.values()),'checks.')
def fixed():
    for k in ['x86','arm']:
        assert len(e[k]['studies'])==30
        for d,r in e[k]['studies'].items():
            assert all(r[f]==e['node']['studies'][d][f] for f in ['checks','observations','hash'])
        assert sum(r['checks']for r in e[k]['studies'].values())==21305602
    check(p,'node')
def recaptured(host):
    data=e[host+'-new-inputs']
    with tempfile.TemporaryDirectory() as t:
        target=Path(t)
        for c,ids in [(1,range(1,6)),(2,range(6,11)),(3,[13]),(4,[20])]:
            nm=f'chapter{c}.mjs'
            s=(p/nm).read_text()
            for i in ids:
                entry=data[str(max(i,1))if i>5 else '1']
                field=['records','raw','source','sample'][c-1]
                val=json.dumps(entry,ensure_ascii=False,separators=(',',':'))
                pos=s.index('const '+field+'=',s.index('function study%02d'%i))+len(field)+7
                assert s[pos] in '[{'
                s=s[:pos]+val+s[s.index(';',pos):]
                if i==13:s=s.replace('str.slice(4*i,4*i+4)','str.slice(8*i,8*i+8)')
            (target/nm).write_text(s)
        s=(p/'studies.mjs').read_text().replace('    try {','    if(+day>10&&day!=="13"&&day!=="20")continue;\n    try {')
        (target/'studies.mjs').write_text(s)
        check(target,host,True)
def auxiliary():
    x=json.loads(subprocess.check_output(['node',str(p/'defer.mjs')],text=True))
    y=[json.loads(l[6:])for l in subprocess.check_output(['node',str(p/'comparison.mjs')],text=True).splitlines() if l.startswith('EXTRA ')]
    assert len(y)==8
    for host in ['x86','arm','local']:
        assert e['d'+host]['observations']==x['observations']
        for i,v in enumerate(y):
            for fld in ['scope','name','messages','paths']:assert e['m'+host][i][fld]==v[fld]
    for host in ['x86','arm']:
        c=[v for v in e[host]['catalog']if 'fee'in v]
        b=[v for v in e['o'+host]if 'fee'in v]
        assert len(b)==len(c)==14
        assert [sum(x[k]for x in c)for k in ('patterns','one','all','two_loss_bank','supports')]==[42112,1107,1499,31,35]
        assert sum(x['arms']['plain_boolean']['states']for x in b)==116954
        assert sum(x['arms']['bound_boolean']['states']for x in b)==42681
        for v,r in zip(c,b):
            assert v['name']==r['name'] and v['fee']==r['fee'] and v['optimum']==r['minimum_bill'] and v['all']==r['attainable']
        t=e['c'+host]['clock'][1:]
        assert len(t)==6
        for x in t:
            assert len(set(x['peak'].values()))==1 and x['error']['nufft']<1e-7
            assert len(x['samples']['packed'])==20
        assert max(x['error']['packed'] for x in t[:5])<5e-13
        assert [x['series'] for x in t if x['error']['fast']>=1e-7]==['macrodata','nile']
    print('Additional Day 01 and 03 results rerun. Recorded Day 26 and 30 outputs cross-checked.')
if __name__=='__main__':
    fixed()
    for name in ['rx86','rarm']:recaptured(name)
    auxiliary()
    print('All fixed and fresh JS outcomes match the archived GitHub records.')
