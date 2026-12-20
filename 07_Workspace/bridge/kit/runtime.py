"""One-project teaching adapter. SIMULATED LOCAL EFFECTS ONLY. A new connection per worker."""
from contextlib import contextmanager
from pathlib import Path
import sqlite3,json,math
from .logic import use,combine,edge
def dump(v):return json.dumps(v,sort_keys=True,allow_nan=False)
class Store:
    def __init__(self,file):
        self.db=sqlite3.connect(file,timeout=8,isolation_level=None)
        self.db.row_factory=sqlite3.Row
        self.db.executescript(Path(__file__).with_name('state.sql').read_text())
    def close(self):self.db.close()
    def one(self,q,*args):
        row=self.db.execute(q,args).fetchone()
        if row is None:raise ValueError('missing object')
        return dict(row)
    @contextmanager
    def tx(self,write=True):
        self.db.execute('BEGIN IMMEDIATE' if write else 'BEGIN')
        try:
            yield self.db.execute
            self.db.commit()
        except BaseException:
            self.db.rollback()
            raise
    def event(self,run,kind,**body):
        self.db.execute('INSERT INTO events(run,kind,body) VALUES(?,?,?)',(run,kind,dump(body)))
    def start(self,run,intent):
        with self.tx() as q:
            q('INSERT INTO runs VALUES(?,1,1,?)',(run,dump(intent)))
            self.event(run,'start',revision=1,intent=intent)
    def current(self,run,rev):
        r=self.one('SELECT * FROM runs WHERE id=?',run)
        if not r['active'] or rev!=r['rev']:raise ValueError('stopped or stale')
        return r
    def cancel_pending(self,run):
        self.db.execute("UPDATE targets SET holder=NULL,version=version+1 WHERE holder IN (SELECT id FROM effects WHERE run=? AND phase='reserved')",(run,))
        self.db.execute("UPDATE effects SET phase='cancelled' WHERE run=? AND phase='reserved'",(run,))
    def edit(self,run,rev,intent):
        use(44)
        with self.tx() as q:
            # A stopped task may be edited as a draft, never implicitly resumed.
            if q('UPDATE runs SET rev=rev+1,intent=? WHERE id=? AND rev=?',(dump(intent),run,rev)).rowcount!=1:raise ValueError('stale')
            self.cancel_pending(run);self.event(run,'edit',revision=rev+1,intent=intent)
    def stop(self,run):
        with self.tx() as q:
            if q('UPDATE runs SET active=0 WHERE id=? AND active=1',(run,)).rowcount:
                self.cancel_pending(run);self.event(run,'stopped')
    def deliver(self,manifest):
        run,rev=manifest['run'],manifest['revision']
        with self.tx() as q:
            self.current(run,rev)
            q('INSERT INTO results VALUES(?,?,?)',(run,rev,dump(manifest)))
            self.event(run,'delivered',revision=rev)
    def target(self,name):
        with self.tx() as q:q('INSERT INTO targets VALUES(?,1,NULL)',(name,))
    def reserve(self,key,run,rev,target,version,forecast,grant):
        use(30);edge('0133','046','0147')
        if not math.isfinite(forecast) or not grant:raise ValueError('invalid request')
        with self.tx() as q:
            prior=q('SELECT run,rev,target,version,forecast,grant_id,phase FROM effects WHERE id=?',(key,)).fetchone()
            if prior:
                if tuple(prior)[:6]!=(run,rev,target,version,forecast,grant):raise ValueError('different intent')
                return prior['phase']
            self.current(run,rev)
            if q('UPDATE targets SET holder=? WHERE id=? AND version=? AND holder IS NULL',(key,target,version)).rowcount!=1:raise ValueError('capacity conflict')
            q("INSERT INTO effects VALUES(?,?,?,?,?,?,?,'reserved',NULL)",(key,run,rev,target,version,forecast,grant))
            self.event(run,'reserved',operation=key,forecast=forecast)
            return 'reserved'
    def admit(self,key,grant,*,conditions,owner,due):
        """Return True exactly for the first admission. A retry must never send on False.
        The caller supplies simulated grants. Production must resolve these server-side."""
        use(54)
        with self.tx() as q:
            a=self.one('SELECT * FROM effects WHERE id=?',key)
            if a['phase']!='reserved':return False
            self.current(a['run'],a['rev'])
            t=self.one('SELECT * FROM targets WHERE id=?',a['target'])
            if not owner or type(due)!=int or due<=0 or t['holder']!=key or t['version']!=a['version'] or grant!=a['grant_id'] or set(conditions)!={'authority','evidence','safe','resources','monitoring'} or combine(list(conditions.values()))!='supported':
                q("UPDATE effects SET phase='denied' WHERE id=?",(key,))
                q('UPDATE targets SET holder=NULL,version=version+1 WHERE holder=?',(key,))
                self.event(a['run'],'denied',operation=key);return False
            q("UPDATE effects SET phase='unknown' WHERE id=?",(key,))
            q("INSERT INTO watch VALUES(?,?,?,'pending')",(key,owner,due))
            self.event(a['run'],'admitted',operation=key,revision=a['rev'])
            return True
    def confirm(self,key,receipt):
        use(56)
        with self.tx() as q:
            a=self.one('SELECT * FROM effects WHERE id=?',key)
            if receipt!={'id':key,'target':a['target'],'version':a['version']} or a['phase'] not in ('unknown','confirmed'):
                self.event(a['run'],'incident',reported=receipt,operation=key)
                return 'incident'
            if a['phase']=='confirmed':return 'duplicate'
            q("UPDATE effects SET phase='confirmed',receipt=? WHERE id=?",(dump(receipt),key))
            self.event(a['run'],'confirmed',operation=key,receipt=receipt)
            self.refresh(key)
            return 'confirmed'
    def observe(self,key,version,value,sensor='meter'):
        use(55);edge('0133','047','0148')
        if type(version)!=int or version<1 or not math.isfinite(value) or not sensor:raise ValueError('invalid source')
        with self.tx() as q:
            a=q('SELECT run,phase FROM effects WHERE id=?',(key,)).fetchone()
            if not a or a['phase'] not in ('confirmed','unknown'):
                q('INSERT INTO quarantine VALUES(?,?,?,?)',(key,sensor,version,value))
                if a:self.event(a['run'],'incident',operation=key,kind_reported='reading')
                return 'quarantine'
            earlier=q('SELECT value FROM readings WHERE effect=? AND sensor=? AND ver=?',(key,sensor,version)).fetchone()
            if earlier:
                if earlier[0]==value:return 'duplicate'
                if q('INSERT OR IGNORE INTO disputes VALUES(?,?,?,?)',(key,sensor,version,value)).rowcount==0:return 'duplicate dispute'
                status='conflict'
            else:
                q('INSERT INTO readings VALUES(?,?,?,?)',(key,sensor,version,value));status='recorded'
            self.event(a['run'],'reading',operation=key,sensor=sensor,version=version,value=value,status=status)
            self.refresh(key);return status
    def review(self,key,eps=0.01):
        use(5)
        a=self.one('SELECT * FROM effects WHERE id=?',key)
        readings=list(self.db.execute('SELECT * FROM readings WHERE effect=? ORDER BY ver DESC',(key,)))
        if a['phase']!='confirmed':return dict(status=a['phase'])
        if not readings:return dict(status='pending')
        if len(set(r['sensor'] for r in readings))>1 or self.db.execute('SELECT 1 FROM disputes WHERE effect=?',(key,)).fetchone():return dict(status='disputed')
        v=readings[0];delta=v['value']-a['forecast']
        return dict(status='reassess' if abs(delta)>eps else 'within tolerance',version=v['ver'],observed=v['value'],residual=delta)
    def refresh(self,key):
        state=self.review(key)
        self.db.execute('UPDATE watch SET state=? WHERE effect=?',(state['status'],key))
    def view(self,run):
        use(58)
        with self.tx(False) as q:
            r=self.one('SELECT * FROM runs WHERE id=?',run)
            row=q('SELECT body FROM results WHERE run=? AND rev=?',(run,r['rev'])).fetchone()
            a={i['id']:{**dict(i),'review':self.review(i['id'])} for i in q('SELECT * FROM effects WHERE run=? ORDER BY id',(run,))}
            return dict(run=run,revision=r['rev'],active=bool(r['active']),intent=json.loads(r['intent']),result=json.loads(row[0]) if row else None,effects=a,
                        obligations=[dict(x) for x in q('SELECT w.* FROM watch w JOIN effects e ON e.id=w.effect WHERE run=? ORDER BY effect',(run,))],
                        cursor=q('SELECT MAX(seq) FROM events WHERE run=?',(run,)).fetchone()[0])
    def remember(self,scope,source,value,qualified):
        use(13)
        if qualified is not True:raise ValueError('unqualified')
        with self.tx() as q:q('INSERT INTO facts VALUES(?,?,?,1)',(scope,source,dump(value)))
    def retire(self,scope,source):
        use(35)
        with self.tx() as q:q('UPDATE facts SET active=0 WHERE source=? AND scope=?',(source,scope))
    def recall(self,scope,allowed):
        use(4)
        return {r['source']:json.loads(r['value']) for r in self.db.execute('SELECT * FROM facts WHERE scope=? AND active=1',(scope,)) if r['source'] in allowed}

class LocalTarget:
    """Separate durable simulator. No transport, real hardware, account or cloud API."""
    def __init__(self,file):
        self.db=sqlite3.connect(file,isolation_level=None,timeout=8)
        self.db.execute('CREATE TABLE IF NOT EXISTS accepted(id TEXT PRIMARY KEY,target TEXT UNIQUE,version INTEGER)')
    def apply(self,key,target,version,lose_response=False):
        self.db.execute('INSERT OR IGNORE INTO accepted VALUES(?,?,?)',(key,target,version))
        result=self.read(key)
        if result!={'id':key,'target':target,'version':version}:raise ValueError('provider conflict')
        if lose_response:raise TimeoutError('simulated loss after commit')
        return result
    def read(self,key):
        result=self.db.execute('SELECT * FROM accepted WHERE id=?',(key,)).fetchone()
        return dict(zip(['id','target','version'],result)) if result else None
    def close(self):self.db.close()
