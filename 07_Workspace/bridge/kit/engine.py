"""Project-scoped EIC experimental runtime. Only bounded data expressions, no generated Python."""
import csv, json, sys, operator, itertools, hashlib, math, functools
from collections import Counter
from pathlib import Path
from .runtime import Store,LocalTarget
from .connections import Gate,Grant,Actor
from .logic import OPS,edge
def js(x):return json.dumps(x,sort_keys=True,allow_nan=False,separators=(',',':'))
def digest(x):return hashlib.sha256(js(x).encode()).hexdigest()
def need(t,why):
    if not t:raise ValueError(why)
def op(n):
    def mark(f):
        @functools.wraps(f)
        def call(self,*a,**kw):
            name='OP%02d'%n
            try:
                if self.disabled==n:raise RuntimeError('operation unavailable '+name)
                value=f(self,*a,**kw)
                item=dict(op=name,method=f.__name__,output=digest(value))
                if len(js(value))<=380:item['value']=value
                self.trace.append(item)
                return value
            except Exception as e:
                self.trace.append(dict(op=name,method=f.__name__,error=str(e)))
                raise
        call.op=n
        return call
    return mark
FUN={'+':operator.add,'-':operator.sub,'*':operator.mul,'min':min,'max':max}
def execute(code,x):
    stack=[]
    for tok in code:
        if type(tok)==int:
            need(0<=tok<len(x) and type(x[tok])==int,'typed operand')
            stack.append(x[tok])
        else:
            need(tok in FUN and len(stack)>=2,'instruction')
            b=stack.pop();a=stack.pop()
            stack.append(FUN[tok](a,b))
    need(len(stack)==1,'stack')
    return stack[0]
def score(code,data):return sum(execute(code,x)==y for x,y in data)
def trees(width,depth,ordering):
    """Bottom up by program size. Only commutative mirrors are pruned."""
    level=[[ (i,) for i in range(width) ]]
    yield from level[0]
    for size in range(1,depth+1):
        out=[]
        for sym in ordering:
            for i in range(size):
                for a,b in itertools.product(level[i],level[size-i-1]):
                    if sym!='-' and repr(a)>repr(b):continue
                    t=a+b+(sym,);out.append(t);yield t
        level.append(out)
def allsets(keys):
    for n in range(len(keys)+1):
        yield from itertools.combinations(sorted(keys),n)
def combine(x,items,keys):
    return [v+sum(items[k]['dx'][i] for k in keys) for i,v in enumerate(x)]
def gates(s):
    return {'authority':s,'resources':s,'monitoring':s,'safe':s,'evidence':s}

class System:
    def __init__(self,root,ask,disabled=None):
        self.root=Path(root);self.ask=ask;self.disabled=disabled;self.trace=[]
        self.db=Store(self.root/'project.db');self.device=LocalTarget(self.root/'target.db')
        self.db.db.executescript("""
        CREATE TABLE IF NOT EXISTS work(k TEXT PRIMARY KEY, signature TEXT, status TEXT, body TEXT);
        CREATE TABLE IF NOT EXISTS links(parent TEXT,child TEXT,PRIMARY KEY(parent,child));
        CREATE TABLE IF NOT EXISTS deadlines(k TEXT PRIMARY KEY,payload TEXT);
        CREATE TABLE IF NOT EXISTS trials(k TEXT PRIMARY KEY, body TEXT);
        CREATE TABLE IF NOT EXISTS library(k TEXT PRIMARY KEY,v TEXT);
        """)
        self.gate=Gate();self.actor=Actor('local','lab','operator')
    def close(self):self.device.close();self.db.close()
    @op(41)
    def interpret(self,t):
        need(t['actor']==self.actor.user and t['project']==self.actor.project,'project')
        need(t['revision']>=1 and t['intent'] in ('forecast','optimize'),'intent')
        need(t['authority'] in ('read','sandbox'),'scope')
        return {k:t[k] for k in ('actor','project','intent','authority','revision','run','source','domain')}
    @op(44)
    def sync(self,intent):
        r=intent['run'];rev=intent['revision']
        if rev==1:self.db.start(r,intent)
        else:self.db.edit(r,rev-1,intent)
        return self.db.view(r)['revision']
    @op(17)
    def goal(self,t):
        need(t['objective']=='maximize' and t['horizon']>0 and t['reserve']>=0,'incompatible goal')
        need(t['budget'] is None or type(t['budget'])==int and t['budget']>=0,'budget')
        return {k:t[k] for k in ('objective','horizon','budget','reserve','max_harm')}
    @op(2)
    def abilities(self,t):
        allowed={'read','predict'}
        if t['authority']=='sandbox':allowed|={'probe','simulate_effect'}
        return dict(permitted=sorted(allowed.intersection(t['requested'])),unsupported=sorted(set(t['requested'])-allowed),
                    operators=sorted(FUN),errors=[r['error'] for r in self.trace if 'error' in r])
    @op(49)
    def acquire(self,source,raw,now,until):
        need(source and raw['origin']==source,'source')
        need(not self.db.db.execute('SELECT 1 FROM facts WHERE source=? AND active=0',(source,)).fetchone(),'revoked generation')
        g=Grant(source,self.actor,'drive',source,1,frozenset(['read']),frozenset(['read']),
                frozenset(['observations']),frozenset(['project']),until)
        self.gate.connect(g)
        self.ref=self.gate.put(self.actor,source,'observations',raw['version'],raw,now)
        return self.gate.fetch(self.actor,self.ref,now)
    @op(50)
    def inspect(self,packet,ref):
        need(packet['version']==ref.version and packet['origin']==ref.connection and
             packet==self.gate.fetch(self.actor,ref,self.now),'stale or modified input')
        ids=[r['id'] for r in packet['rows']]
        need(len(set(ids))==len(ids) and all(ids),'dependent duplicate observation')
        return packet['rows']
    @op(24)
    def ground(self,unit,rows,width):
        need(unit=='dimensionless' and 1<=width<=4,'ambiguous semantic type')
        for row in rows:
            need(len(row['x'])==width and all(type(v)==int and abs(v)<10000 for v in row['x']),'input shape')
            need(row['y'] is None or type(row['y'])==int,'measurement type')
        return [dict(r,unit=unit) for r in rows]
    @op(26)
    def temporal(self,rows,now):
        return sorted([r for r in rows if r['at']<=now],key=lambda r:(r['at'],r['id']))
    @op(34)
    def conflicts(self,rows):
        seen={}
        for r in rows:
            if r['y'] is not None:seen.setdefault(tuple(r['x']),set()).add(r['y'])
        return {'disputed':[list(x) for x,ys in seen.items() if len(ys)>1],'records':rows}
    @op(1)
    def represent(self,admitted,code):
        return {'observed':[(r['x'],r['y']) for r in admitted if r['y'] is not None],
                'unknown':[r['x'] for r in admitted if r['y'] is None],
                'estimates':[(r['id'],execute(code,r['x'])) for r in admitted]}
    @op(51)
    def decompose(self,intent,goal):
        parts={'fit':[],'check':['fit']}
        if intent['intent']=='optimize':parts['compare']=['check']
        parts['render']=[list(parts)[-1]]
        return {k:{'parents':v,'scope':digest([intent,goal])} for k,v in parts.items()}
    @op(46)
    def dependencies(self,edges,roots):
        done=set();stack=set();result=[]
        def visit(x):
            need(x not in stack,'cycle')
            if x in done:return
            stack.add(x)
            for z in edges.get(x,[]):visit(z)
            stack.remove(x);done.add(x);result.append(x)
        for x in roots:visit(x)
        return result
    @op(47)
    def schedule(self,key,spec,done):
        need(set(spec['parents'])<=set(done),'dependency pending')
        with self.db.tx() as q:
            old=q('SELECT * FROM work WHERE k=?',(key,)).fetchone()
            if old:
                need(old['signature']==digest(spec),'changed work')
                return {'start':False,'status':old['status'],'body':json.loads(old['body'])}
            q('INSERT INTO work VALUES(?,?,?,?)',(key,digest(spec),'running','null'))
            return {'start':True}
    def finish(self,k,out):
        with self.db.tx() as q:
            need(q("UPDATE work SET status='done',body=? WHERE k=? AND status='running'",(js(out),k)).rowcount==1,'lease')
    @op(48)
    def exchange(self,source,body,now):
        need(source and self.ref.connection==source,'missing reference')
        self.gate.fetch(self.actor,self.ref,now)
        need(type(body)==dict and body.get('type') in ('model','proposal','verification'),'handoff schema')
        return dict(source=self.ref.content_id,body=body)
    @op(20)
    def prioritize(self,rows,base):
        def key(r):
            return (not r.get('required',False),r['y'] is None or execute(base,r['x'])==r['y'],-r['at'])
        return sorted(rows,key=key)
    @op(42)
    def context(self,rows,window,reply,tools):
        left=window-reply-tools
        need(min(left,reply,tools)>=0,'context capacity')
        return {'available':left,'records':rows,'reserved':reply+tools}
    @op(43)
    def repack(self,ctx):
        # Exact byte accounting on each page, no lossy compression.
        pages=[];page=[]
        for r in ctx['records']:
            if len(js(page+[r]).encode())>ctx['available']:
                need(page and len(js([r]).encode())<=ctx['available'],'required record too large')
                pages.append(page);page=[]
            page.append(r)
        if page:pages.append(page)
        return pages
    @op(32)
    def recode(self,records):
        if not records:return []
        cols=list(records[0]);need(all(set(r)==set(cols) for r in records),'irregular schema')
        columns={c:[r[c] for r in records] for c in cols}
        restored=[dict(zip(cols,v)) for v in zip(*columns.values())]
        need(restored==records,'round trip')
        return columns
    @op(4)
    def recall(self,domain,source):
        self.gate.fetch(self.actor,self.ref,self.now)
        need(source==self.ref.connection,'wrong source')
        result=self.db.recall(domain,[source]).get(source)
        if result and result['provenance']!=self.ref.content_id:return None
        return result
    @op(5)
    def residual(self,code,rows):
        return [{'x':x,'error':y-execute(code,x)} for x,y in rows if y!=execute(code,x)]
    @op(18)
    def uncertainty(self,state,choices):
        return dict(missing=len(state['unknown']),observed=len(state['observed']),rivals=len(choices),
            spread=[len({execute(c,x) for c in choices}) for x in state['unknown']])
    @op(39)
    def question(self,err,goal,uncertainty):
        if not err and uncertainty['observed']:return None
        return dict(goal=goal,unexplained=len(err),largest=max([abs(r['error']) for r in err] or [0]),
                   open_inputs=uncertainty['missing'])
    @op(16)
    def motivate(self,questions,rights):
        return sorted([q for q in questions if q and q['needs'] in rights],
                      key=lambda q: q['largest']/(1+q['cost']),reverse=True)
    @op(45)
    def route(self,conflict,question,allowed,n):
        if conflict or not n:return 'hold'
        if not question:return 'reuse'
        return 'investigate' if allowed else 'hold'
    @op(3)
    def primitive(self,program,x):
        return execute(program,x)
    @op(8)
    def construct(self,width,depth,order):
        need(0<=depth<=3 and 1<=width<=4 and set(order)==set(FUN) and len(order)==len(FUN),'vocabulary')
        return list(trees(width,depth,order))
    @op(31)
    def expand(self,grammar,rows,budget):
        seen=0;fitted=[];first=None
        for code in grammar:
            if seen>=budget:break
            seen+=1
            if all(execute(code,x)==y for x,y in rows):
                if first is None:first=seen
                fitted.append(code)
        return dict(viable=fitted,visits=seen,complete=seen==len(grammar),first=first)
    @op(9)
    def rivals(self,search,prior):
        return {'null':prior,'candidates':search['viable'],'complete':search['complete']}
    @op(7)
    def abstract(self,hypotheses,data):
        return {'consistent':[c for c in hypotheses if score(c,data)==len(data)],
                'counterexamples':[(x,y) for x,y in data if any(execute(c,x)!=y for c in hypotheses)]}
    @op(23)
    def concept(self,choices,points):
        groups={}
        for c in choices:
            signature=tuple(execute(c,x) for x in points)
            groups.setdefault(signature,[]).append(c)
        return [dict(signature=list(k),program=min(v,key=len),aliases=len(v)) for k,v in groups.items()]
    @op(21)
    def explore(self,choices,pool,price):
        if not choices or not pool:return None
        need(price>=0,'probe cost')
        options=[]
        for x in pool:
            votes=Counter(execute(c,x) for c in choices)
            g=1-sum((v/len(choices))**2 for v in votes.values())-price
            options.append((g,x))
        v,x=max(options)
        return {'x':x,'gain':v} if v>0 else None
    @op(22)
    def preregister(self,key,x,programs,allowed):
        need(x in allowed,'outside intervention space')
        record=dict(x=x,predictions=[execute(c,x) for c in programs],programs=digest(programs))
        with self.db.tx() as q:q('INSERT INTO trials VALUES(?,?)',(key,js(record)))
        return record
    @op(19)
    def review_search(self,before,after,tried):
        return {'gain':before-after,'retry':after<before and len(set(map(tuple,tried)))==len(tried)}
    @op(37)
    def stop(self,probe,quota,progress):
        if not progress:return 'stalled'
        if not probe:return 'no informative probe'
        return 'continue' if quota>0 else 'exhausted'
    @op(53)
    def compile(self,code,width):
        need(1<=len(code)<=31,'program size')
        execute(code,[0]*width)
        return {'code':list(code),'width':width,'type':'dimensionless','hash':digest(code)}
    @op(12)
    def stage(self,artifact,previous):
        need(artifact['hash']==digest(artifact['code']),'corrupt graph')
        return dict(candidate=artifact,rollback=previous,state='shadow')
    @op(38)
    def integrity(self,stage,permutation):
        a=stage['candidate']
        need(sorted(permutation)==list(range(a['width'])),'mapping')
        mapped=self.remap(a['code'],permutation)
        result=self.ask('assess',{'artifact':a,'mapped_code':mapped,'permutation':permutation})
        need(result['commit']==a['hash'] and result['n']>0,'assessment mismatch')
        return result
    @op(11)
    def verify(self,record):
        return record['n']>0 and record['matches']==record['n']
    def remap(self,program,mapping):
        need(sorted(mapping)==list(range(len(mapping))),'mapping')
        return [mapping.index(s) if type(s)==int else s for s in program]
    @op(14)
    def transfer(self,record,profile):
        need(profile=='dimensionless','unsupported profile')
        return record['transfer_n']>0 and record['transfer_hits']==record['transfer_n']
    @op(36)
    def maturity(self,passed,transfer,observed,complete):
        return 'trial' if passed and transfer and observed>0 and complete else 'held'
    @op(57)
    def activate(self,stage,state):
        return stage['candidate'] if state=='trial' else stage['rollback']
    @op(13)
    def consolidate(self,scope,source,record):
        need(record['state']=='trial' and source==self.ref.connection,'ineligible')
        self.gate.fetch(self.actor,self.ref,self.now)
        prior=self.db.recall(scope,[source]).get(source)
        if prior:
            if prior==record:return 'same'
            self.db.event(self.run,'disputed-fact',prior=prior,challenger=record)
            return 'disputed'
        self.db.remember(scope,source,record,True)
        return 'stored'
    @op(15)
    def propose(self,prior,history):
        # Induce a new production priority from successful artifacts only.
        counts=Counter(s for c in history for s in c if s in FUN)
        return sorted(prior,key=lambda s:-counts[s])
    @op(40)
    def learning_trial(self,old,new,episodes):
        # Compare acquisition work to first fit, grade on unused observations.
        results=[]
        for order in (old,new):
            profile=[]
            for train,test in episodes:
                need(train and test and not ({tuple(x) for x,_ in train}&{tuple(x) for x,_ in test}),'overlap')
                count=0;hits=0
                for code in trees(len(train[0][0]),2,order):
                    count+=1
                    if all(execute(code,x)==y for x,y in train):
                        hits=score(code,test);break
                profile.append([count,hits,len(test)])
            results.append(profile)
        a,b=results
        accept=bool(a) and all(r[1]==r[2] and r[1]>=s[1] for s,r in zip(a,b)) and sum(r[0] for r in b)<sum(s[0] for s in a)
        return dict(before=a,after=b,accepted=accept,order=new if accept else old)
    def audit_order(self,source,observations):
        # Re-evaluate provisional search ordering without erasing verified procedures.
        with self.db.tx() as q:
            row=q('SELECT v FROM library WHERE k=?',(source,)).fetchone()
            need(row is not None,'missing provisional ordering')
            audit=self.learning_trial(list(FUN),json.loads(row[0]),observations)
            if not audit['accepted']:
                q('DELETE FROM library WHERE k=?',(source,))
                for item in q('SELECT scope,source,value FROM facts WHERE active=1').fetchall():
                    fact=json.loads(item['value'])
                    if item['source']==source or q('SELECT 1 FROM links WHERE parent=? AND child=?',(source,item['source'])).fetchone():
                        fact['order']=list(FUN)
                        q('UPDATE facts SET value=? WHERE scope=? AND source=?',(js(fact),item['scope'],item['source']))
            return audit
    @op(33)
    def regulate(self,capacity,reserve):
        need(reserve>=0 and (capacity is None or capacity>=0),'resource')
        return None if capacity is None else max(0,capacity-reserve)
    @op(10)
    def simulate(self,program,x,items):
        need(len(items)<=12 and all(len(v['dx'])==len(x) and v['cost']>=0 and v['harm']>=0 for v in items.values()),'simulator envelope')
        # 12 is the exact solver's input-size envelope, never truncate a chosen plan.
        return [dict(keys=list(s),value=execute(program,combine(x,items,s)),mode='simulation') for s in allsets(items)]
    @op(25)
    def counterfactual(self,worlds,baseline):
        base=next(w for w in worlds if set(w['keys'])==set(baseline))
        return [dict(w,change=w['value']-base['value'],displaced=sorted(set(baseline)-set(w['keys']))) for w in worlds]
    @op(27)
    def aggregate(self,subset,items):
        need(len(set(subset))==len(subset),'duplicate effect')
        return dict(cost=sum(items[k]['cost'] for k in subset),harm=sum(items[k]['harm'] for k in subset))
    @op(29)
    def value(self,worlds,items,limit,harm):
        values=[]
        for w in worlds:
            totals=self.aggregate(w['keys'],items)
            ok=(limit is None or totals['cost']<=limit) and totals['harm']<=harm
            values.append(dict(w,**totals,feasible=ok))
        return values
    @op(52)
    def synthesize(self,values):
        return max((w for w in values if w['feasible']),key=lambda w:(w['value'],-w['harm'],-w['cost'],-len(w['keys'])))
    @op(30)
    def reserve(self,k,chosen,limit,auth):
        need(chosen['feasible'] and (limit is None or chosen['cost']<=limit),'capacity')
        self.db.reserve(k,self.run,self.rev,self.run,1,chosen['value'],auth)
        return self.db.one('SELECT phase FROM effects WHERE id=?',k)
    @op(54)
    def dispatch(self,k,auth,rights,horizon,lose):
        self.gate.fetch(self.actor,self.ref,self.now)
        need('simulate_effect' in rights and auth==self.ref.content_id,'authority')
        authorized=self.db.admit(k,auth,conditions=gates('supported'),owner=self.actor.user,due=self.now+horizon)
        if not authorized:return 'already handled'
        try:
            self.device.apply(k,self.run,1,lose)
            return self.db.confirm(k,self.device.read(k))
        except TimeoutError:return 'unknown'
    @op(56)
    def recover(self,k):
        self.db.close();self.device.close()
        self.db=Store(self.root/'project.db');self.device=LocalTarget(self.root/'target.db')
        receipt=self.device.read(k)
        if not receipt:return 'unknown'
        return self.db.confirm(k,receipt)
    @op(55)
    def reconcile(self,k,event):
        need(event['key']==k and event['at']<=self.now,'time or identity')
        status=self.db.observe(k,event['version'],event['value'],event['sensor'])
        return dict(status=status,assessment=self.db.review(k),late=event['at']>self.db.one('SELECT due FROM watch WHERE effect=?',k)['due'])
    @op(6)
    def attribute(self,panel):
        # A causal claim is limited to a matched intervention in the simulator.
        if not panel or not panel.get('controlled') or panel['pair'][0]!=panel['pair'][1] or panel.get('confounded'):
            return {'status':'unidentified'}
        return {'status':'matched simulation','delta':panel['treated']-panel['untreated']}
    @op(28)
    def credit(self,attribution,forecast):
        if attribution['status']!='matched simulation':return {'credit':None}
        return dict(credit=attribution['delta'],error=attribution['delta']-forecast)
    @op(60)
    def wake(self,k,assessment):
        if assessment['status'] not in ('reassess','disputed'):return False
        with self.db.tx() as q:
            return bool(q('INSERT OR IGNORE INTO deadlines VALUES(?,?)',(k,js(assessment))).rowcount)
    @op(35)
    def withdraw(self,domain,source,key):
        self.db.retire(domain,source)
        self.gate.disconnect(source)
        with self.db.tx() as q:
            edges={}
            for a,b in q('SELECT * FROM links'):edges.setdefault(a,[]).append(b)
            targets=self.dependencies(edges,[source])
            for k in targets:
                if k.isalnum():(self.root/(k+'.json')).unlink(missing_ok=True)
                q('DELETE FROM library WHERE k=?',(k,))
                q('UPDATE facts SET active=0 WHERE source=?',(k,))
                q('DELETE FROM results WHERE run=?',(k,))
                q("UPDATE work SET status='retired',body='null' WHERE k LIKE ?",(k+':%',))
            q("UPDATE deadlines SET payload=? WHERE k=?",(js({'status':'handled'}),key))
        return targets
    @op(58)
    def resume(self,domain,source,now):
        self.db.close();self.db=Store(self.root/'project.db')
        view=self.db.view(self.run)
        try:self.gate.fetch(self.actor,self.ref,now)
        except PermissionError:return {'eligible':False,'obligations':view['obligations']}
        found=self.db.recall(domain,[source]).get(source)
        ok=bool(found and source==self.ref.connection and found['provenance']==self.ref.content_id)
        return {'eligible':ok,'method':found['program'] if ok else None,'obligations':view['obligations']}
    @op(59)
    def render(self,report):
        self.db.deliver(report)
        file=self.root/(self.run+'.json')
        file.write_text(js(report),encoding='utf8')
        reopened=json.loads(file.read_text(encoding='utf8'))
        need(reopened==self.db.view(self.run)['result'],'render mismatch')
        return reopened

    def cycle(self,t):
        intent=self.interpret(t); self.run=t['run'];self.now=t['now']
        need(self.run.isalnum() and t['source'].isalnum(),'local id')
        if t['revision']>1:self.db.current(self.run,t['revision']-1)
        if t.get('parent'):
            parent=t['parent']
            prior=self.db.one('SELECT * FROM effects WHERE id=?',parent)
            need(prior['run']==self.run and prior['rev']+1==t['revision'],'invalid follow-up')
            with self.db.tx() as q:
                need(q("UPDATE deadlines SET payload=? WHERE k=? AND payload=?",(js({'status':'resumed'}),parent,js({'status':'handled'}))).rowcount==1,'consumed wake')
        self.rev=self.sync(intent)
        goal=self.goal(t);rights=self.abilities(t)['permitted']
        need('read' in rights and 'predict' in rights,'capability')
        dag=self.decompose(intent,goal)
        order=self.dependencies({k:v['parents'] for k,v in dag.items()},['render'])
        done=[];source=t['source'];domain=t['domain'];width=len(t['x'])
        packet=self.acquire(source,t['packet'],self.now,t['until'])
        raw=self.inspect(packet,self.ref)
        rows=self.temporal(self.ground(packet['unit'],raw,width),self.now)
        conflict=self.conflicts(rows)
        previous=self.recall(domain,source)
        if previous and previous['provenance']!=self.ref.content_id:previous=None
        base=previous['program']['code'] if previous else [0]
        pages=self.repack(self.context(self.prioritize(rows,base),t['window'],128,64))
        admitted=[]
        for page in pages:
            cols=self.recode(page)
            admitted.extend(dict(zip(cols,v)) for v in zip(*cols.values()))
        state=self.represent(admitted,base);data=state['observed'];pool=state['unknown']
        before=self.residual(base,data)
        # Challenge an unqualified rule on distant allowed points before reuse.
        # No labels from the assessor. The same observation budget pays for this and synthesis.
        challenge=[]
        if (not previous and data and not conflict['disputed'] and 'probe' in rights
                and t['price']<1 and t['intent']=='optimize'):
            while not before and pool and len(challenge)<t['probes']:
                def distance(x):
                    return min(sum((u-v)**2 for u,v in zip(x,z)) for z,y in data)
                x=max(pool,key=distance)
                if distance(x)<=0:break
                spec=self.preregister(self.run+':check:'+str(len(challenge)),x,[base],pool)
                y=self.ask('probe',spec)
                need(type(y)==int,'challenge response')
                pool.remove(x);data.append((x,y));challenge.append(x)
                before=self.residual(base,data)
        uncertainty=self.uncertainty(state,[base])
        question=self.question(before,goal,uncertainty)
        ranked=self.motivate([dict(question,cost=t['price'],needs='probe')] if question else [],rights)
        route=self.route(conflict['disputed'],question,ranked,len(data))
        summary=dict(run=self.run,revision=self.rev,route=route,pages=len(pages),source=self.ref.content_id,
                     state='held',effects=0,probes=len(challenge),visits=0,unknown=uncertainty['missing'])
        if route=='hold':return self.render(summary)
        prior_order=previous['order'] if previous else list(FUN)
        if t.get('strategy_source'):
            # Recheck that the parent experiment belongs to the same local project.
            link=t['strategy_source']
            row=self.db.db.execute('SELECT v FROM library WHERE k=?',(link,)).fetchone()
            need(row is not None and link in t['authorized_strategy_sources'],'strategy unavailable')
            prior_order=json.loads(row[0])
            self.db.db.execute('INSERT OR IGNORE INTO links VALUES(?,?)',(link,source))
        summary['search_order']=prior_order
        for name in order:
            job=self.run+':'+str(self.rev)+':'+name
            lease=self.schedule(job,dag[name],done)
            need(lease['start'],'retry requires recovery')
            if name=='fit':
                candidate=base;complete=True
                if route=='investigate':
                    tests=list(pool)
                    grammar=self.construct(width,t['depth'],prior_order)
                    search=self.expand(grammar,data,t['search_budget'])
                    summary['visits']=search['visits'];summary['first_consistent_visit']=search['first'];complete=search['complete']
                    rivals=self.rivals(search,base)
                    options=rivals['candidates'];tried=[];progress=True
                    summary['alternatives']=[len(options)]
                    while options:
                        concepts=self.concept(options,pool)
                        probe=self.explore([r['program'] for r in concepts],pool,t['price'])
                        reason=self.stop(probe,t['probes']-len(tried)-len(challenge),progress)
                        if reason!='continue':break
                        x=probe['x'];key=job+'/'+str(len(tried))
                        spec=self.preregister(key,x,options,tests)
                        y=self.ask('probe',spec);need(type(y)==int,'response')
                        tried.append(x);pool.remove(x);data.append((x,y))
                        split=self.abstract(options,[(x,y)])
                        narrower=split['consistent']
                        progress=self.review_search(len(options),len(narrower),tried)['retry']
                        options=narrower;summary['alternatives'].append(len(options))
                    summary['probes']=len(tried)+len(challenge)
                    if not options or not complete:
                        self.finish(job,summary);return self.render(summary)
                    candidate=options[0]
                artifact=self.compile(candidate,width)
                stage=self.stage(artifact,self.compile(base,width))
                out=self.exchange(source,{'type':'model','stage':stage},self.now)
            elif name=='check':
                stage=out['body']['stage']
                record=self.integrity(stage,t['mapping'])
                passed=self.verify(record);transferred=self.transfer(record,packet['unit'])
                maturity=self.maturity(passed,transferred,len(data),complete)
                program=self.activate(stage,maturity)
                summary.update(assessment=record,state=maturity,program=program,prior=base)
                if maturity!='trial':
                    self.finish(job,summary)
                    if previous:self.withdraw(domain,source,job)
                    return self.render(summary)
                rule=program['code']
                summary['prediction']=self.primitive(rule,t['x'])
                # Training-only adaptation data are delivered after assessment.
                order2=prior_order
                if t.get('curriculum') and not previous:
                    examples=t['curriculum']
                    proposed=self.propose(prior_order,[rule])
                    comparison=self.learning_trial(prior_order,proposed,examples)
                    summary['update']=comparison;order2=comparison['order']
                if previous:order2=previous['order']
                fact=dict(state=maturity,program=program,provenance=self.ref.content_id,order=order2)
                stored=self.consolidate(domain,source,fact)
                if stored=='disputed':
                    summary['state']='disputed';self.finish(job,summary);return self.render(summary)
                with self.db.tx() as q:
                    if 'update' in summary and summary['update']['accepted']:
                        q('INSERT OR REPLACE INTO library VALUES(?,?)',(source,js(order2)))
                    for a,b in ((source,program['hash']+source),(program['hash']+source,self.run)):
                        q('INSERT OR IGNORE INTO links VALUES(?,?)',(a,b))
                resumed=self.resume(domain,source,self.now)
                need(resumed['eligible'],'lost on restart')
                out=self.exchange(source,{'type':'verification','code':resumed['method']['code']},self.now)
            elif name=='compare':
                rule=out['body']['code'];items=t['items']
                cap=self.regulate(goal['budget'],goal['reserve'])
                worlds=self.simulate(rule,t['x'],items)
                if t.get('historical_two_action_control',False):
                    worlds=[w for w in worlds if len(w['keys'])<=2]
                baseline=t['incumbent']
                compared=self.counterfactual(worlds,baseline)
                chosen=self.synthesize(self.value(compared,items,cap,goal['max_harm']))
                summary.update(plan=chosen,capacity=cap)
                previously_issued=self.db.db.execute("SELECT 1 FROM effects WHERE run=? AND phase IN ('unknown','confirmed')",(self.run,)).fetchone()
                if previously_issued:summary['restriction']='earlier operation retained, no new dispatch'
                if chosen['keys'] and 'simulate_effect' in rights and not previously_issued:
                    self.db.target(self.run)
                    key=digest([self.run,self.rev,chosen,self.ref.content_id])
                    auth=self.ref.content_id
                    self.db.event(self.run,'forecast-before-dispatch',intent=chosen,key=key,inputs=auth)
                    self.reserve(key,chosen,cap,auth)
                    phase=self.dispatch(key,auth,rights,goal['horizon'],t['lose'])
                    if phase=='unknown':phase=self.recover(key)
                    need(phase=='confirmed','ambiguous')
                    event=self.ask('outcome',{'key':key,'selected':chosen['keys'],'forecast':chosen['value']})
                    self.now=max(self.now,event['at'])
                    obs=self.reconcile(key,event)
                    need(self.reconcile(key,event)['status']=='duplicate','event duplication')
                    credit=self.credit(self.attribute(event['panel']),chosen['change'])
                    wake=self.wake(key,obs['assessment'])
                    summary.update(effects=1,receipt=key,outcome=obs,credit=credit,reopen=wake)
                out=self.exchange(source,{'type':'proposal','plan':chosen},self.now)
            else:
                out=self.render(summary)
            self.finish(job,out);done.append(name)
        if summary.get('reopen'):
            key=summary['receipt']
            removed=self.withdraw(domain,source,key)
            (self.root/(self.run+'.json')).unlink(missing_ok=True)
            summary['withdrawn']=removed
            summary['restored']=self.resume(domain,source,self.now)
        return summary
