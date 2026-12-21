"""Audit original trial deadlines, raw deliveries, labels and missing answers."""
from datetime import datetime
from pathlib import Path
import hashlib
import json
import math

REV='0d3e50df74904a4a9baaf1e9c13414ba6ee86901'
POL='fc69cde7211f440758140e9d70bc217a595f3088c1fef2771207b72d0643a5ec'
LOCAL=['listed','minfill','learned','reuse']
MODELS={'first':'gpt-6.3-astra','second':'gpt-6.2-astra','panel':'gpt-6.3-astra'}
ARMS=LOCAL+list(MODELS)
PHASES=['initial','change']

def unique(pairs):
    d=dict(pairs)
    assert len(d)==len(pairs)
    return d

def load(path):
    return json.loads(path.read_bytes(),object_pairs_hook=unique)

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def norm(item):
    return json.dumps(item,sort_keys=True,allow_nan=False)

def measure(home,runs):
    stats={arm:{'projects':0,'initial':0,'change':0,'not_complete':[],'elapsed_to_end_s':{},
                'computed_cells':0,'reuse_cells':0,'reuse_tables':0} for arm in ARMS}
    seals={}
    for prefix in 'AB':
        folder=runs/prefix
        source=home/('commitment' if prefix=='A' else 'crosscheck')
        blind=home/'submissions'/prefix
        assert sha(folder/'seal.json')==sha(blind/'seal.json')
        assert sha(folder/'answers.json')==sha(blind/'answers.json')
        expected={'initial.json','initial_outputs.json','settings.json'}
        for manifest in ['initial_seal.json','change_seal.json','seal.json']:
            if manifest=='change_seal.json':
                expected|={'initial_seal.json','change.json','change_outputs.json'}
            if manifest=='seal.json':
                expected|={'change_seal.json','labels.json','answers.json'}
            entry=load(folder/manifest)
            assert {f:sha(folder/f) for f in expected}==entry['sha256']
        seals[prefix]=sha(folder/'seal.json')
        settings=load(folder/'settings.json')
        assert (settings['revision'],settings['policy'],settings['cap'],settings['tag'])==(REV,POL,360,prefix)
        assert settings['models']==[MODELS['first'],MODELS['second']]
        labels=load(folder/'labels.json')
        answers=load(blind/'answers.json')
        grades=load(home/'blind'/(prefix+'.json'))
        assert sorted(labels.values())==sorted(ARMS) and set(labels)==set(answers)==set(grades)
        ordering=[datetime.fromisoformat(settings['started'])]
        for stage in PHASES:
            assert sha(folder/(stage+'.json'))==sha(source/(stage+'.json'))
            if prefix=='B':
                assert (source/'released'/(stage+'.json')).read_bytes()+b'\n'==(source/(stage+'.json')).read_bytes()
            record=load(folder/(stage+'_outputs.json'))
            stamp=datetime.fromisoformat(record['utc'])
            sealed=datetime.fromisoformat(load(folder/(stage+'_seal.json'))['utc'])
            ordering.extend([stamp,sealed])
            assert abs((sealed-stamp).total_seconds()-record['seconds'])<1.0
            outputs=record['outputs']
            assert set(outputs)==set(ARMS)
            assert outputs['panel']['start']>=max(outputs[k]['end'] for k in ['first','second'])
            assert all(outputs[a]['end']<=outputs[b]['start'] for a,b in zip(LOCAL,LOCAL[1:]))
            for slot,arm in labels.items():
                info=outputs[arm]
                assert 0<=info['start']<=info['end']<=record['seconds']<=settings['cap']
                assert norm(answers[slot][stage])==norm(info['delivery'])
                assert set(grades[slot])==set(info['delivery'])=={f'{prefix}{j:02d}' for j in range(1,8)}
                stat=stats[arm]
                stat[stage]+=sum(z[stage] for z in grades[slot].values())
                stat['elapsed_to_end_s'][prefix+'_'+stage]=info['end']
                if arm in MODELS:
                    session=info['session']
                    assert session['model']==MODELS[arm] and session['status']=='returned' and session['calls']==1
                    assert session['role']==('panel' if arm=='panel' else 'direct')
                    assert session['usage']['input_tokens']>0 and session['usage']['output_tokens']>0
                    raw=json.loads(session['raw'],object_pairs_hook=unique)
                    assert norm(raw)==norm(session['response'])==norm(info['delivery'])
                else:
                    for key,entry in info['details'].items():
                        if info['delivery'][key] is None:
                            assert entry['status']=='capacity'
                            continue
                        assert entry['plan']['possible']
                        assert entry['computed']+entry['reused']==entry['plan']['cells']
                        if stage=='initial' or arm!='reuse':
                            assert entry['reused']==0
                        stat['computed_cells']+=entry['computed']
                        stat['reuse_cells']+=entry['reused']
                        stat['reuse_tables']+=entry['reused_tables']
                for key,z in grades[slot].items():
                    assert z[stage] is (info['delivery'][key] is not None)
        ordering.append(datetime.fromisoformat(load(folder/'seal.json')['utc']))
        assert ordering==sorted(ordering)
        if prefix=='A':
            received=load(home/'initial-seal.json')
            assert received['initial_record_sha256']==sha(folder/'initial_outputs.json')
            assert received['initial_seal_sha256']==sha(folder/'initial_seal.json')
            assert ordering[2]<=datetime.fromisoformat(received['received_utc'])<=ordering[3]
            assert datetime.fromisoformat(load(source/'record.json')['locked_utc'])<=ordering[0]
        for slot,arm in labels.items():
            for ident,score in grades[slot].items():
                assert score['pass']==(score['initial'] and score['change'])
                stats[arm]['projects']+=score['pass']
                if not score['pass']:
                    stats[arm]['not_complete'].append(ident)
    bounds={}
    for suite in 'AB':
        for area in range(1,8):
            ident=f'{suite}{area:02d}'
            for method in ['first','second','panel','human']:
                for regime in ['elapsed','cost']:
                    tag=f'{ident}_{method}_{regime}'
                    if method=='human' or regime=='cost':
                        bounds[tag]={'status':'absent'}
                    else:
                        difference=int(ident not in stats['reuse']['not_complete'])-int(ident not in stats[method]['not_complete'])
                        radius=math.sqrt(2*math.log(2*112/0.05))
                        bounds[tag]={'difference':difference,'interval':[max(-1,difference-radius),min(1,difference+radius)],'status':'diagnostic'}
    assert len(bounds)==112
    return {'sealed_run_sha256':seals,'by_arm':stats,'comparisons':bounds}

