"""Reconstruct every P5 envelope from saved receipts. No worker or candidate inference calls."""
from pathlib import Path
from collections import Counter
from itertools import product
from functools import lru_cache
import argparse,gzip,hashlib,json,subprocess,sys,tempfile,zipfile

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from audit_inputs import audit,encode,need,run_body,SOURCE

MANIFEST={
    'A':'93b4e97d422aa50528a7e58869396833081ce3a8e0c0d676a04e4bc08e58bd0a',
    'B':'1113f6343f4a6e38c434541fb0e1a035f0846b9c8cee43b0eb20578e96682077',
    'C':'1cb1e984f4da46f54a13bb7552e05556bee8bfa15fb00fcdc74bc545ec3efbd7',
}
LEDGER={
    'A':'eaa605ae36bc27c3117466e2ed1c31c89fa6c0da136aff7959a0f21fe0cbc0af',
    'B':'d2df665363da54a41362fc92b85a08264106dea2bdf51267bfd9abb346a918fc',
    'C':'f00609070bd2a5d067f5e961b758f32329a78d759d24dba65ceaabd4d2f03063',
}
KERNEL='6e46d306d67186868330f55e5f9d7c7e029d0f9d2205497146b0e14a659fd827'
LIBRARY='1ace81fe56df9735c50cd4a431d7f8faa5ab438cde9cebcfdbd3b0a3ef7a7757'
IMAGE='python@sha256:5e59aae31ff0e87511226be8e2b94d78c58f05216efda3b07dbbed938ec8583b'
ARMS=('full','restored','reset','no_retrieval','no_promotion','fresh','substitute',
      'no_selector','no_reader','direct','prior')
PROFILE=dict(edge=['route','reader'],scope='offline',version=1,roles=[
    dict(kind='selector',name='route',order=0,unit='bank-index'),
    dict(kind='reader',name='reader',order=1,unit='world-index')])


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def digest(v):
    return sha(encode(v))


def read(file,h=None):
    b=file.read_bytes()
    if file.suffix=='.gz':
        b=gzip.decompress(b)
    if h is not None:
        need(sha(b)==h,'Changed '+file.name)
    return json.loads(b)


def configuration(name,locked):
    pool=list(locked)
    if name in ('reset','no_retrieval','no_promotion','fresh'):
        grammar=product(('sum','min','max'),('abs','mul','sub','lt','eq'),range(1,5),range(3),range(3))
        pool=sorted([dict(reduce=r,op=op,hop=k,a=i,b=j) for r,op,k,i,j in grammar],key=digest)[:12]
    if name=='substitute':
        pool=[dict(x,hop=1+x['hop']%4) for x in pool]
    stages=[pool,pool]
    for i,off in enumerate(('no_selector','no_reader')):
        if name in ('prior',off):
            stages[i]=[]
    return dict(pools=stages,adapt=name!='direct',tentative=name=='fresh')


def wire(code,stage,jobs,returned,rec):
    payload=encode(dict(code=code,entry=stage,jobs=jobs))
    need(rec['stage']==stage and rec['image']==IMAGE and rec['kernel']==KERNEL,'Process identity')
    need(rec['wire']==sha(payload) and rec['sent']==len(payload)<=32_000_000,'Worker inputs')
    need(rec['response']==digest(returned) and 0<rec['received']<=64_000_000,'Worker response')
    need(rec['network']==['lo'] and rec['uid']==65534 and rec['cores']=='100000 100000','Isolation')
    need(0<rec['cpu_us']<=120_000_000 and 0<rec['host_us']<=150_000_000,'Process clock')
    need(rec['memory']==384*1024**2 and 0<rec['rss_kib']<=384*1024,'Memory')


def check_stages(spec,row,fit,cost_index,response):
    need(fit['profile']==PROFILE and len(fit['stages'])==2,'Mapping profile')
    for j,st in enumerate(fit['stages']):
        rows=row['calibration'][j]
        need(st['evidence']==digest(rows),'Calibration binding')
        pool=spec['pools'][j]
        need(st['tests']==16*len(pool)<=192,'Program budget')
        proposals=st['attempts']
        expected=[(p,f) for p in pool for f in range(2 if spec['adapt'] else 1)]
        need(len(proposals)==len(expected),'Number of polarity checks')
        for trial,(p,bit) in zip(proposals,expected,strict=True):
            need((trial['body'],trial['flip'])==(p,bit),'Unregistered attempt')
            predictions=response(cost_index,j,encode(p))
            errors=[k for k,(x,y) in enumerate(zip(predictions,rows,strict=True)) if x is None or (x^bit)!=y['label']]
            need(trial['checks']==errors and trial['fit_errors']==sum(k<12 for k in errors),'Incorrect counterexample')
        exact=[p for p in proposals if not p['checks']]
        need(len(exact)==st['exact'],'Incorrect count of exact fits')


def check_set(letter,root,work,code):
    folder=HERE/letter
    saved=root/letter
    need((folder/'manifest.json').read_bytes()==(work/('manifest-'+letter+'.json')).read_bytes(),'Manifest mismatch')
    batch=read(folder/'input.json')
    ledger=read(saved/'ledger.json',LEDGER[letter])
    need(sha((folder/'input.json').read_bytes())==ledger['input']==read(work/'commitments.json')[letter],'Raw input hash')
    library=read(saved/'library.json')
    bodies=read(folder/'bodies.json',SOURCE)
    need([r['body'] for r in library]==bodies and digest(library)==ledger['source']==LIBRARY,'Source library')
    need(len(library)==len({tuple(x['lineage']) for x in library})==12,'Source lineages')
    submissions=read(saved/'decisions.json',ledger['decisions'])
    for row,reply in zip(batch,submissions,strict=True):
        need((reply['domain'],reply['group'])==(row['domain'],row['group']) and set(reply['arms'])==set(ARMS),'Group identity')
    need(set(ledger['arms'])==set(ARMS),'Arm roster')
    @lru_cache(None)
    def response(i,j,program):
        rule=json.loads(program)
        return tuple(run_body(rule,x['graph']) for x in batch[i]['calibration'][j])
    checks={}
    workers=[]
    locked_fits=[]
    trusted=duplicate=0
    for arm in ARMS:
        log=ledger['arms'][arm]
        prep,apply=log['workers']
        workers.extend(log['workers'])
        spec=configuration(arm,bodies)
        for pool in spec['pools']:
            need(len(pool)==len({digest(body) for body in pool})<=12,'Duplicate or excess registered body')
        need(digest(spec)==log['configuration'],'Policy configuration')
        fits=read(saved/(arm+'.json.gz'),log['fit'])
        jobs=[dict(spec=spec,profile=PROFILE,calibration=g['calibration']) for g in batch]
        wire(code,'transfer_fit',jobs,fits,prep)
        for i,(data,f) in enumerate(zip(batch,fits,strict=True)):
            check_stages(spec,data,f,i,response)
            a,b=f['programs']
            if f['trusted']:
                trusted+=1
                need(a is not None and b is not None and a!=b,'Duplicate trusted body')
                left,right=[stage['selected']['body'] for stage in f['stages']]
                need(left==a and right==b and left!=right,'Trusted stage mismatch')
            if a is not None and b is not None and a==b:
                duplicate+=1
                need(arm=='fresh' and f['trusted'] is False and f['P012']=='unknown','Duplicate outside tentative arm')
        checks[arm]=sum(stage['tests'] for f in fits for stage in f['stages'])
        need(checks[arm]==log['tests']<=len(batch)*384,'Group budget')
        jobs=[dict(tests=g['tests'],mapping={k:f[k] for k in ('trusted','programs','flip')},
                   losses=g['losses'],tentative=spec['tentative']) for g,f in zip(batch,fits,strict=True)]
        answers=[row['arms'][arm] for row in submissions]
        wire(code,'transfer_apply',jobs,answers,apply)
        for g,f,answer in zip(batch,fits,answers,strict=True):
            need((f['programs'],f['flip'])==(answer['programs'],answer['flip']),'Application mapping')
            need(len(answer['actions'])==len(answer['banks'])==len(answer['worlds'])==8,'Choice count')
            for item,bank,world,a in zip(g['tests'],answer['banks'],answer['worlds'],answer['actions'],strict=True):
                selected=realized=None
                if f['trusted'] or spec['tentative']:
                    first,second=f['programs']
                    v=run_body(first,item['selector'])
                    if v is not None:
                        selected=v^f['flip'][0]
                        z=run_body(second,item['banks'][selected])
                        if z is not None:
                            realized=z^f['flip'][1]
                need((selected,realized)==(bank,world),'Composition path')
                losses=g['losses']
                costs=[sum(x) for x in zip(*losses)] if world is None else losses[world]
                need(type(a) is int and a==costs.index(min(costs)),'Invalid service decision')
            if arm in ('full','restored'):
                need(f['trusted'] and f['P012']=='supported' and f['scope']=='offline','Unsupported transfer')
                locked_fits.append((f['programs'],f['flip']))
    response.cache_clear()
    need((trusted,duplicate)=={'A':(865,72),'B':(861,76),'C':(859,80)}[letter],'Changed trust accounting')
    print(letter,'trusted mappings',trusted,'same-body tentative fresh guesses',duplicate,flush=True)
    # Only after worker envelope checks, compare the frozen decisions to the examiner key.
    keys=read(folder/'key.json')
    approved=[([bodies[i] for i in key['source']],key['flip']) for key in keys]
    need(locked_fits==approved+approved,'Full or restored body mismatch')
    mistakes=Counter()
    for row,key,answer in zip(batch,keys,submissions,strict=True):
        for arm in ARMS:
            decisions=answer['arms'][arm]['actions']
            mistakes[arm]+=sum(row['losses'][w][a]!=min(row['losses'][w]) for w,a in zip(key['worlds'],decisions,strict=True))
    return dict(workers=len(workers),decisions=ledger['decisions'],input=ledger['input'],errors=dict(mistakes),
                acquisition_elapsed_us=ledger['source_us'],calibration_evaluations=checks,
                worker_maxima={k:max(t[k] for t in workers) for k in ('cpu_us','host_us','rss_kib','sent','received')})


def main():
    p=argparse.ArgumentParser(description=__doc__)
    location=p.add_mutually_exclusive_group()
    location.add_argument('--workspace',type=Path,default=HERE.parents[2],help='Frozen 07_Workspace directory')
    location.add_argument('--git',type=Path,metavar='ROOT',help='Read the original revision from this local Git repository')
    p.add_argument('--results',type=Path,default=HERE.parent/'results')
    p.add_argument('--regenerate',action='store_true')
    p.add_argument('--report',type=Path)
    args=p.parse_args()
    if args.git is None:
        verify(args)
        return
    with tempfile.TemporaryDirectory(prefix='p5-custody-') as folder:
        source=Path(folder)
        output=source/'source.zip'
        subprocess.run(['git','-C',str(args.git.resolve()),'archive','--format=zip','-o',str(output),
                        '530d74d576a3181dbbeaaa6957083b2b0dfd8307','--',
                        '07_Workspace/bridge','07_Workspace/pilot_contract.py',
                        '07_Workspace/verification/controlled.py','07_Workspace/verification/p1/sandbox.py',
                        '07_Workspace/verification/p4/isolated.py','07_Workspace/verification/p5'],check=True)
        with zipfile.ZipFile(output) as archive:
            archive.extractall(source)
        args.workspace=source/'07_Workspace'
        verify(args)


def verify(args):
    work=args.workspace.resolve()/'verification/p5'
    need(sha((work/'bodies.json').read_bytes())==SOURCE,'Source register mismatch')
    need(sha((work/'trial.py').read_bytes())=='8f0eb75f9da9c841aa97718a7fe8dea084f9526d64e2d79cd027fbbda70a29d5','Trial changed')
    need(sha((work.parent/'controlled.py').read_bytes())=='1727129be54e1beba93437722c5e60a3eb6655d7249350a06a1211fa9d3fe737','Runner changed')
    sys.path.insert(0,str(args.workspace.resolve()))
    from verification.controlled import kernel
    code=kernel(['mapping'])
    need(sha(code.encode())==KERNEL,'Wrong worker kernel')
    results={}
    seen=set()
    objects=set()
    for letter in 'ABC':
        folder=HERE/letter
        lineage=audit(folder,MANIFEST[letter],96)
        need(not lineage&seen,'Repeated lineage')
        seen.update(lineage)
        graph_ids={}
        for i,row in enumerate(read(folder/'input.json')):
            sections=[[(j,x['graph']) for j,x in enumerate(lines)] for lines in row['calibration']]
            sections.extend([[(j,item['selector']) for j,item in enumerate(row['tests'])],
                             [(j,item['banks'][0]) for j,item in enumerate(row['tests'])],
                             [(j,item['banks'][1]) for j,item in enumerate(row['tests'])]])
            for role,records in enumerate(sections):
                for j,obj in records:
                    identity=digest([obj['values'],sorted(obj['links'])])
                    graph_ids.setdefault(identity,[]).append((i,role,j))
        need(Counter(map(len,graph_ids.values()))=={1:12288,2:4608},'Graph lineage overlap')
        for refs in graph_ids.values():
            need(len({r[:2] for r in refs})==1 and len(refs)==(1 if refs[0][1]<2 else 2),'Unexpected graph reuse')
        need(not objects.intersection(graph_ids),'Cross-set graph overlap')
        objects.update(graph_ids)
        subprocess.run([sys.executable,'-IB',str(folder/'validate.py'),str(folder),'--groups','96'],check=True)
        if args.regenerate:
            with tempfile.TemporaryDirectory() as tmp:
                subprocess.run([sys.executable,'-IB',str(folder/'author.py'),'--entropy',str(folder/'entropy.hex'),
                                '--groups','96','--out',tmp],check=True,stdout=subprocess.DEVNULL)
                for name in ('input.json','key.json','service.json'):
                    need((folder/name).read_bytes()==(Path(tmp)/name).read_bytes(),'Regeneration mismatch')
        results[letter]=check_set(letter,args.results,work,code)
        print(letter,'verified',results[letter]['workers'],'workers',flush=True)
    registered=HERE/'custody-summary.json'
    if registered.exists():
        need(read(registered)==results,'Changed custody summary')
    if args.report:
        with args.report.open('xb') as f:
            f.write((json.dumps(results,sort_keys=True,indent=2)+'\n').encode())
    print('Verified all',len(seen),'lineages and all',sum(r['workers'] for r in results.values()),'worker records')


if __name__=='__main__':
    main()
