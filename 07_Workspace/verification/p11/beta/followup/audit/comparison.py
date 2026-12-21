"""Check all signed delivery records and tally the separate local study against frozen receipts."""
from pathlib import Path
import hashlib
import json
import sys

ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/'sealed'))
from common import load,need,encoded,score_structure


def sha(data):
    return hashlib.sha256(data).hexdigest()


def changes(rows):
    x=rows['portfolio']
    return {k:dict(gains=[i for i,a in x.items() if a and not rows[k][i]],
                   losses=[i for i,a in x.items() if not a and rows[k][i]]) for k in ('breadth','incumbent')}


def compare(p11,alpha):
    expected={'A':'f7545f22f3b132f7c81751699ad307b0ace24b646aa338b763b48341b96bb62c',
              'B':'33a34dbe06289a99c1f4b359fe8f8825137288aabaefab40e71497457a8e3b96'}
    reg=load(ROOT/'registration'/'freeze.json')
    policy=load(p11/'subgoals.json')
    need(len(policy['active'])==7 and policy['active']==policy['proposed'],'portfolio')
    report={'revision':reg['git'],'registration_frozen':reg['followup_sha256'],
            'development':{'kept':policy['kept'],'baseline':policy['previous'],'total':policy['count'],
                           'gained':len(policy['gained']),'lost':len(policy['lost']),
                           'candidates':len(policy['alternatives']),'generations':policy['generations']}}
    for suite in ('A','B'):
        folder=p11/'runs'/('extra'+suite)
        answers=load(folder/'answers.json')
        blind=ROOT/'blind'/suite
        for name in ('answers.json','seal.json'):
            need((blind/name).read_bytes()==(folder/name).read_bytes(),'wrong original submission')
        receipt=load(blind/'seal.json')
        for name,digest in receipt['sha256'].items():
            need(sha((folder/name).read_bytes())==digest,'receipt contents')
        need(sha(json.dumps(policy,sort_keys=True,separators=(',',':')).encode())==receipt['policy'],'policy')
        peer_file=alpha/('blind'+suite)/'scores.json'
        need(sha(peer_file.read_bytes())==expected[suite],'Alpha score hash')
        peer=load(peer_file)
        ours=load(blind/'grades.json')
        labels=load(folder/'labels.json')
        detail=load(folder/'results.json')
        questions=load(folder/'questions.json')
        release=load(((alpha/'cases') if suite=='A' else (ROOT/'sealed'))/'tasks.json')
        need(encoded(questions)==encoded(release),'published questions')
        need(sorted(labels.values())==['breadth','incumbent','portfolio'],'method roster')
        need(set(peer)==set(ours)==set(answers)==set(labels),'slots')
        rows={}
        counts={}
        for slot,method in labels.items():
            need(set(peer[slot])==set(ours[slot])==set(answers[slot])==set(detail[method]),'keys')
            row={}
            misses=[]
            missing=[]
            visits=pairs=0
            for key,r in ours[slot].items():
                need(r['pass'] is peer[slot][key]['pass'],'cross-grader disagreement')
                obj,note=detail[method][key]
                need(encoded(obj)==encoded(answers[slot][key]),'delivery identity')
                need(type(note['visits'])==type(note['branches'])==int and min(note['visits'],note['branches'])>=0,
                     'bad counts')
                if method!='incumbent':
                    need(note['branches']<=80 and len(note['hits'])<=5,'local search bound')
                    rule=policy['active'] if method=='portfolio' else [policy['incumbent']]
                    need(encoded(note['rule'])==encoded(rule),'ranking mismatch')
                visits+=note['visits']
                pairs+=note['branches']
                row[key]=r['pass']
                if obj is None:
                    missing.append(key)
                elif not r['pass']:
                    misses.append(key)
            rows[method]=row
            counts[method]=dict(solved=[k for k,r in row.items() if r],missing=missing,failed_fit=misses,
                                visits=visits,branch_pairs=pairs)
        report[suite]=dict(arms=counts,change=changes(rows),seconds_all=receipt['seconds'],
                           checked=sum(map(len,rows.values())),disagreements=0,peer_sha256=expected[suite])
    obj=load(p11/'validation.json')
    rows={}
    counts={}
    for name,v in obj['arms'].items():
        cases=v['cases']
        need(len(cases)==96 and set(cases)<={0,1} and sum(cases)==v['passed'],'validation denominator')
        rows[name]={i:bool(p) for i,p in enumerate(cases)}
        counts[name]={k:v[k] for k in ('passed','visits','branches')}
    report['synthetic']=dict(arms=counts,change=changes(rows),series=obj['data'],
                             record_sha256=sha((p11/'validation.json').read_bytes()))
    report['recommend_switch']=all(bool(report[k]['change']['breadth']['gains']) and
                                   not report[k]['change']['breadth']['losses']
                                   for k in ('A','B','synthetic'))
    expression=load(p11/'runs'/'extraA'/'results.json')['portfolio']['A02'][0]['program']
    task=load(ROOT/'sealed'/'tasks.json')[1]
    key=load(ROOT/'sealed'/'key.json')['B02']
    diagnostic=score_structure(task,key,{'program':expression,'predictions':key['outputs']})
    need(diagnostic['pass'],'unexpected cross-instance discrepancy')
    report['posthoc_shared_mechanism']={'origin':'A02','destination':'B02',
                                         'matches':diagnostic['detail'],'credit':False}
    return report


if __name__=='__main__':
    result=compare(Path(sys.argv[1]),Path(sys.argv[2]))
    out=Path(__file__).with_suffix('.json')
    if '--initialize' in sys.argv:
        with out.open('xb') as f:f.write(encoded(result))
    need(out.read_bytes()==encoded(result),'report changed')
    print(json.dumps(result,indent=2))
