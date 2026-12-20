"""Usage: python -B score.py development | python -B score.py final WORKSPACE module:predict_many"""
import hashlib, json, math, os, subprocess, sys, tempfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
COMMIT = 'd70e8e14ab050c483cdae46daaf9c58056285e39'

def read(name): return (ROOT/name).read_bytes()
def write(name, obj): (ROOT/name).write_bytes((json.dumps(obj,indent=2)+'\n').encode())
def digest(data): return hashlib.sha256(data).hexdigest()

def verify():
    for file,value in json.loads(read('commit.json')).items():
        assert digest(read(file)) == value, file+' changed'

def predict(payload,workspace,entry):
    command = [sys.executable,'-I','-B','-c',read('predict.py').decode(),str(workspace),entry]
    with tempfile.TemporaryDirectory(dir=ROOT) as here:
        proc = subprocess.run(command,input=payload,capture_output=True,cwd=here,env={**os.environ,'TMP':here,'TEMP':here})
    if proc.returncode:
        raise RuntimeError(proc.stderr.decode(errors='replace')[-2000:])
    return json.loads(proc.stdout)

def vote(case,local):
    seq = [s for s,x,_ in case['events'] if not local or x==case['query']]
    if not seq: return vote(case,False)
    counts = Counter(seq)
    return max(reversed(seq),key=counts.get)

def mcnemar(a,b):
    return min(1.0,2*sum(math.comb(a+b,j) for j in range(min(a,b)+1))/2**(a+b))

def score(keys,table):
    output = {}
    for group in ['all']+sorted(set(row['family'] for row in keys)):
        indices = [i for i,row in enumerate(keys) if group=='all' or row['family']==group]
        hits = {name:[keys[i]['target']==preds[i] for i in indices] for name,preds in table.items()}
        report = {'n':len(indices),'correct':{name:sum(flags) for name,flags in hits.items()},
                  'accuracy':{name:sum(flags)/len(indices) for name,flags in hits.items()}}
        if 'candidate' in hits:
            pairs = {}
            for name,prev in hits.items():
                if name=='candidate': continue
                wins=sum(a and not b for a,b in zip(hits['candidate'],prev))
                losses=sum(b and not a for a,b in zip(hits['candidate'],prev))
                pairs[name]=dict(wins=wins,losses=losses,delta=(wins-losses)/len(indices),p_two_sided=mcnemar(wins,losses))
            report['paired']=pairs
        output[group] = report
    return output

def main():
    verify()
    split = sys.argv[1]
    assert (split=='development' and len(sys.argv)==2) or (split=='final' and len(sys.argv)==4)
    inputs = read(split+'.inputs.json')
    cases = json.loads(inputs)
    table = {'d70e8e1':predict(inputs,ROOT/'frozen','d70e8e1'),
             'plurality':[vote(c,False) for c in cases],
             'exact':[vote(c,True) for c in cases],
             'last':[c['events'][-1][0] for c in cases]}
    if split=='final':
        table['candidate'] = predict(inputs,Path(sys.argv[2]).resolve(),sys.argv[3])
    write(split+'.outputs.json',table)
    verify()
    keys = json.loads(read(split+'.key.json'))
    assert len(cases)==len(keys)==400
    result = {'baseline':COMMIT,'split':split,'commit_sha256':digest(read('commit.json')),
              'predictions_sha256':digest(read(split+'.outputs.json')),
              'invalid_predictions':{name:sum(not isinstance(pred,str) or pred not in {s for s,_,_ in case['events']} for case,pred in zip(cases,preds)) for name,preds in table.items()},
              'scores':score(keys,table)}
    write(split+'.report.json',result)
    print(json.dumps(result,indent=2))
if __name__=='__main__':
    main()
