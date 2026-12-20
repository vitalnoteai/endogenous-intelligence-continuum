"""Single-project connector proof. Adapters describe reads. This module performs no HTTP or OAuth."""
from dataclasses import dataclass, replace, field
from urllib.parse import quote
from pathlib import Path
from collections import defaultdict
import json, hashlib
from .logic import use
SPEC=json.loads(Path(__file__).with_name('connectors.json').read_text(encoding='utf-8'))

@dataclass(frozen=True)
class Actor:
    tenant:str
    project:str
    user:str

@dataclass(frozen=True)
class Grant:
    key:str
    actor:Actor
    provider:str
    subject:str
    epoch:int
    vendor:frozenset
    subset:frozenset
    objects:frozenset
    destinations:frozenset
    until:int
    purpose:str='investigate'
    active:bool=True
    def __post_init__(self):
        if not all((self.key,self.subject,self.actor.tenant,self.actor.project,self.actor.user)):raise ValueError('identity')
        if self.provider not in SPEC or SPEC[self.provider]['support'] not in {'request shapes only','fixture only'}:raise ValueError('unavailable provider')
        if not self.subset<=self.vendor or not self.subset<=set(SPEC[self.provider]['capabilities']):raise ValueError('grant too broad')

@dataclass(frozen=True)
class Ref:
    connection:str
    epoch:int
    object:str
    version:str
    content_id:str
    def key(self):return self.connection,self.epoch,self.object

class Gate:
    """In-memory demonstration. Production owns these checks in a transactional service."""
    def __init__(self):
        self.grants={};self.data={};self.current={};self.views={};self.retired=set()
        self.audit=[];self.charge=set();self.keys={};self.ledger=[];self.seen={};self.automation={}
    def connect(self,g):
        before=self.grants.get(g.key)
        if before:
            if (before.actor,before.provider,before.subject)!=(g.actor,g.provider,g.subject) or g.epoch<=before.epoch:
                raise ValueError('account switch or stale epoch')
            self.invalidate(lambda r:r.connection==g.key)
        if not g.objects:raise ValueError('choose resource')
        self.grants[g.key]=g
        self.audit.append(['grant',g.key,g.epoch,g.active])
    def disconnect(self,key):
        g=self.grants[key]
        self.connect(replace(g,active=False,epoch=g.epoch+1))
        for ident in list(self.current):
            if ident[0]==key:del self.current[ident]
        for r in list(self.data):
            if r.connection==key:del self.data[r]
    def check(self,actor,key,resource,operation,now,purpose='investigate',destination=None):
        g=self.grants.get(key)
        if not g or g.actor!=actor or not g.active or now>=g.until or g.purpose!=purpose:raise PermissionError('identity, expiry or purpose')
        if resource not in g.objects or operation not in (g.subset & g.vendor):raise PermissionError('operation or object')
        if destination is not None and destination not in g.destinations:raise PermissionError('egress')
        return g
    def put(self,actor,key,obj,version,value,now):
        g=self.check(actor,key,obj,'read',now)
        encoded=json.dumps(value,sort_keys=True,allow_nan=False)
        if not version:raise ValueError('version')
        r=Ref(key,g.epoch,obj,version,hashlib.sha256(encoded.encode()).hexdigest())
        old=self.current.get(r.key())
        if old and old.version==r.version and old!=r:raise ValueError('conflicting version')
        if old and old!=r:self.invalidate(lambda x:x==old)
        self.current[r.key()]=r;self.data[r]=encoded
        return r
    def fetch(self,actor,ref,now,destination='project',purpose='investigate'):
        use(49)
        g=self.check(actor,ref.connection,ref.object,'read',now,purpose,destination)
        if ref.epoch!=g.epoch or self.current.get(ref.key())!=ref:raise PermissionError('stale or deleted')
        return json.loads(self.data[ref])
    def invalidate(self,match):
        use(46)
        self.retired.update(k for k,refs in self.views.items() if any(match(x) for x in refs))
        for name,k in self.automation.items():
            if k in self.retired:self.audit.append(['automation paused',name])
    def delete(self,actor,r,now):
        self.fetch(actor,r,now);self.invalidate(lambda x:x.key()==r.key())
        self.current.pop(r.key())
        for old in list(self.data):
            if old.key()==r.key():del self.data[old]
    def bind(self,actor,name,refs,now,parents=()):
        use(48)
        allrefs=set(refs)
        for k in parents:
            self.authorize_view(actor,k,now);allrefs.update(self.views[k])
        if not allrefs or name in self.views:raise ValueError('missing references or reused ID')
        for r in allrefs:self.fetch(actor,r,now)
        self.views[name]=frozenset(allrefs)
    def authorize_view(self,actor,name,now,destination='project'):
        if name in self.retired or name not in self.views:raise PermissionError('stale output')
        for r in self.views[name]:self.fetch(actor,r,now,destination)
    def submit(self,actor,name,target,op,object_id,payload,opkey,now,approved):
        """Validate local intent only. Never sends a message or writes a remote object."""
        target_grant=self.check(actor,target,object_id,op,now)
        self.authorize_view(actor,name,now,target)
        if op=='read' or not opkey or not payload:raise ValueError('invalid effect')
        intent=(actor,name,target,target_grant.epoch,op,object_id,payload)
        if intent!=approved:raise PermissionError('proposal changed')
        if opkey in self.keys:
            if self.keys[opkey]!=intent:raise ValueError('different payload under key')
            return 'previous'
        self.keys[opkey]=intent
        self.audit.append(['accepted locally',target,op,opkey])
        return 'accepted'
    def meter(self,account,attempt,charge_id,units):
        if units<0 or not charge_id:raise ValueError('billing record')
        key=(account,charge_id)
        if key in self.charge:
            if [account,attempt,charge_id,units] not in self.ledger:raise ValueError('charge dispute')
            return False
        self.charge.add(key);self.ledger.append([account,attempt,charge_id,units])
        return True

class Feed:
    """Opaque forward cursor. Notifications trigger retrieval. They cannot provide authority."""
    def __init__(self,start):
        self.cursor=start;self.committed={};self.health='current'
    def page(self,previous,after,records):
        if self.health=='rebuild':raise ValueError('full reconciliation required')
        if previous!=self.cursor:raise ValueError('stale cursor')
        if not after:raise ValueError('missing checkpoint')
        next_state=self.committed.copy()
        for event,content in records:
            if event in next_state and next_state[event]!=content:raise ValueError('duplicate id conflict')
            next_state[event]=content
        n=len(next_state)-len(self.committed)
        self.committed=next_state;self.cursor=after;self.health='current'
        return n
    def expire(self):self.health='rebuild'

def read_request(provider,obj,revision=''):
    """Render read request metadata from vetted identifiers. No credentials and no network."""
    if not obj or any(part in ('','.','..') for part in obj.split('/')):raise ValueError('object')
    esc=lambda s:quote(s,safe='')
    if provider=='gmail':
        path='/gmail/v1/users/me/messages/'+esc(obj);params={'format':'metadata'}
    elif provider=='drive':
        path='/drive/v3/files/'+esc(obj);params={'fields':'id,name,version,modifiedTime,mimeType'}
    elif provider=='github':
        parts=obj.split('/')
        if not revision or len(parts)<3:raise ValueError('pin revision and path')
        path='/repos/'+esc(parts[0])+'/'+esc(parts[1])+'/contents/'+'/'.join(map(esc,parts[2:]))
        params={'ref':revision}
    else:raise ValueError('unsupported adapter')
    return dict(provider=provider,method='GET',path=path,params=params)

class Consent:
    """Offline state machine. The app server and provider verify credentials in production."""
    def __init__(self):self.pending={}
    def begin(self,request,actor,provider,expires):
        if request in self.pending or provider not in SPEC:raise ValueError('request')
        self.pending[request]=(actor,provider,expires)
    def finish(self,request,actor,provider,now,approved):
        rec=self.pending.pop(request,None)
        if not rec or rec[:2]!=(actor,provider) or now>=rec[2] or approved is not True:
            raise PermissionError('authorization refused or expired')
        return 'select resources'

class AdapterClient:
    """Read through the injected transport. Local checks run before and after the transport."""
    def __init__(self,gate,actor,transport):
        self.gate=gate;self.actor=actor;self.transport=transport
    def retrieve(self,key,resource,version,now):
        g=self.gate.check(self.actor,key,resource,'read',now)
        desc=read_request(g.provider,resource,version)
        response=self.transport(desc)
        if (response.get('resource'),response.get('version'),response.get('subject'))!=(resource,version,g.subject):
            raise ValueError('provider reference mismatch')
        if self.gate.grants[key]!=g:raise PermissionError('connection changed in flight')
        return self.gate.put(self.actor,key,resource,version,response['body'],now)
