"""Collect the new machine's own workloads. No access to the original studies is required."""
import json,sys,hashlib,subprocess,re,tempfile,gzip,base64
from pathlib import Path as P
host=P(__file__).resolve().parent

if len(sys.argv)>1 and sys.argv[1]=="events":
    """Regenerate the anonymous call records embedded in 01.js through 05.js.
    Run under CPython 3.12.16, i.e. PYTHONHASHSEED=0 python -S capture.py.
    The records are measurements on newly generated in-memory data.
    A different interpreter or library version can produce a different trace.
    """
    import io, tarfile, html.parser, sys, json, string, random, re, email.message, email.policy, email.parser, email.generator, email.utils, statistics, calendar, datetime, pathlib, difflib
    def archive():
        b=io.BytesIO()
        with tarfile.open(fileobj=b,mode='w') as f:
            for k in range(181):
                h=tarfile.TarInfo('row%03d.txt'%k)
                d=(str(k*k)+'\n').encode()*(k%23+1)
                h.size=len(d)
                f.addfile(h,io.BytesIO(d))
        b.seek(0)
        with tarfile.open(fileobj=b,mode='r:') as f:
            return sum(len(f.extractfile(x).read()) for x in f)
    def diff():
        g=random.Random(124)
        for i in range(90):
            x=[str(g.randrange(19)) for _ in range(i%17+25)]
            y=x[:]
            for _ in range(1+i%6):
                y[g.randrange(len(y))]=str(g.randrange(19))
            list(difflib.unified_diff(x,y))
    def message():
        for k in range(27):
            em=email.message.EmailMessage()
            em["Subject"]='Record %d'%k
            em['To']='desk@example.org'
            em.set_content('Records\n'+str(k)*40)
            if k%3:
                em.add_attachment(bytes(range(30+k)),maintype='application',subtype='octet-stream')
                em.set_boundary('----series%03d'%k)
            p=email.parser.BytesParser(policy=email.policy.default)
            p.parsebytes(em.as_bytes()).get_body()
    def calendar_grid():
        for j in range(8):
            x=calendar.HTMLCalendar().formatyear(2011+j)
            html.parser.HTMLParser().feed(x)
    def trace(task):
        task()
        pairs=[]; rank={}
        def item(f):
            return rank.setdefault(f.f_code,len(rank))
        def keep(f,event,arg):
            if event=='call' and len(pairs)<5120:
                pairs.append((item(f.f_back),item(f)))
        sys.setprofile(keep)
        try: task()
        finally: sys.setprofile(None)
        print(task.__name__,len(pairs),len(rank),len(set(pairs)))
        # Encode 0-based integer IDs as characters starting at code point 256.
        return ''.join(chr(i+256) for e in pairs for i in e)
    if __name__=='__main__':
        records={t.__name__:trace(t) for t in [archive,diff,message,calendar_grid]}
        js='const records='+json.dumps(records,ensure_ascii=False,separators=(',',':'))+';'
        for i in range(1,6):
            fn=pathlib.Path('%02d.js'%i)
            code=fn.read_text(encoding='utf-8') if fn.exists() else f'(function study{i:02d}(){{\nconst records=null;\n}})\n'
            fn.write_text(re.sub('^const records=.*?;$',js,code,flags=re.M),encoding='utf-8')

    sys.exit(0)

if len(sys.argv)>1 and sys.argv[1]=="jobs":
    """Harvest anonymous numerical observations from a local Python standard library.
    Run with CPython 3.12.16. No source text is included in these measurements.
    By default creates rawNN.json. Pass --refresh to replace the corresponding
    numeric array in each solver. Fresh CPU timing captures will vary.
    """
    import ast, csv, io, json, pathlib, random, statistics, sys, sysconfig, time, zlib
    from fractions import Fraction
    import re, zipfile
    root=pathlib.Path(sysconfig.get_path('stdlib'))
    files=sorted([f for f in root.rglob('*.py') if not any(x in f.relative_to(root).parts for x in ('site-packages','dist-packages','test','tests','__pycache__')) and 512<=f.stat().st_size<=75000])
    random.Random(104729).shuffle(files)
    print(sys.version, zlib.ZLIB_RUNTIME_VERSION, len(files))
    if len(files)<600:files.extend(files[:600-len(files)])
    assert len(files)>=600
    def save(d,arr):
        encoded=json.dumps(arr,separators=(',',':'))
        if '--refresh' in sys.argv:
            file=pathlib.Path(d+'.js')
            src=file.read_text()
            updated,n=re.subn('const raw=.*?;', 'const raw='+encoded+';',src)
            assert n==1
            file.write_text(updated)
        else:pathlib.Path('raw'+d+'.json').write_text(encoded)
        print(d,len(arr),len(encoded))
    def bench(file):
        payload=file.read_bytes()
        c=zlib.compress(payload,6)
        assert zlib.decompress(c)==payload
        out=[]
        for i in range(7):
            t=time.process_time_ns()
            zlib.compress(payload,6)
            u=time.process_time_ns()
            zlib.decompress(c)
            v=time.process_time_ns()
            out.append([u-t,v-u])
        return [len(payload), *map(statistics.median,zip(*out))]
    save('06',[bench(f) for f in files[:192]])
    save('07',[bench(f)[1] for f in files[216:408]])
    save('08',[[f.stat().st_size,len(zlib.compress(f.read_bytes(),6))] for f in files[408:600]])
    def profile(fn):
        codes={}
        events=[]
        def capture(frame,event,arg):
            if event in ('call','return'):
                i=codes.setdefault(frame.f_code,len(codes)+1)
                events.append(i if event=='call' else -i)
        sys.setprofile(capture)
        try:fn()
        finally:sys.setprofile(None)
        print('events',len(codes),len(events))
        return events
    def arithmetic():
        a=Fraction(1,3)
        for i in range(2,70):
            a=a*Fraction(i+2,i+1)+Fraction(1,i)
    def paths():
        for f in files[:26]: str(f.relative_to(root).with_suffix('.txt'))
    def archive():
        buf=io.BytesIO()
        with zipfile.ZipFile(buf,'w',compression=zipfile.ZIP_DEFLATED) as target:
            for i in range(15):target.writestr('entry'+str(i),bytes(1024))
        with zipfile.ZipFile(buf) as source:
            for i in source.namelist():source.read(i)
    def table():
        stream=io.StringIO()
        writer=csv.DictWriter(stream,['i','j'])
        writer.writeheader()
        for i in range(150):writer.writerow(dict(i=i,j=i*i))
        stream.seek(0)
        list(csv.DictReader(stream))
    for f in (arithmetic,paths,archive,table): f()
    save('09',list(map(profile,(arithmetic,paths,archive,table))))
    def imports(fs):
        identities={}
        def labels(f):
            for expr in ast.walk(ast.parse(f.read_bytes())):
                if isinstance(expr,ast.Import):yield from [s.name for s in expr.names]
                if isinstance(expr,ast.ImportFrom):yield '.'*expr.level+(expr.module or '')
        return [sorted(set(identities.setdefault(label,len(identities)) for label in labels(f))) for f in fs]
    save('10',imports(files))

    sys.exit(0)

if len(sys.argv)>1 and sys.argv[1]=="completions":
    """Produce fresh job completion traces in microseconds. Python 3.12+.
    The JS input stores the exact binned observations for the published run.
    Reacquiring times on another machine will give different raw samples.
    """
    import concurrent.futures as cf, time, json, random, zlib
    from pathlib import Path

    def finish(block, op):
        if op==0:
            zlib.compress(block, 2)
        else:
            sorted(block)
        return time.perf_counter_ns()

    def collect(op):
        rng=random.Random(77391+op)
        base=8192 if op==0 else 1024
        blobs=[rng.randbytes(base*i) for i in range(1,9)]
        trace=[]
        with cf.ThreadPoolExecutor(6) as workers:
            for i in range(1560):
                burst=rng.randrange(4)
                args=[blobs[rng.randrange(5)+burst] for _ in range(6)]
                begin=time.perf_counter_ns()
                tasks=[workers.submit(finish,a,op) for a in args]
                offsets=[(t.result()-begin+500)//1000 for t in tasks]
                if i>=24: trace.append(offsets)
        return trace
    if __name__=='__main__':
        Path('raw13.json').write_text(json.dumps([collect(i) for i in (0,1)],separators=(',',':')))

    sys.exit(0)

if len(sys.argv)>1 and sys.argv[1]=="queues":
    import sys,json
    def save(i,a): P("raw20.json").write_text(json.dumps(a,separators=(",",":")))
    import sympy,openpyxl,io
    def algebra():
     x=sympy.symbols('x')
     for k in range(3,8):sympy.factor(x**(k*2)-1)
    def sheet():
     book=openpyxl.Workbook()
     for i in range(12):book.active.append([i,i*i,str(i)])
     book.save(io.BytesIO())
    def trace(fn):
     indexed={}; edges=set(); series=[]; stack=[]
     def listen(frame,event,arg):
      if event=='call':
       x=indexed.setdefault(frame.f_code,len(indexed))
       if stack:
        y=stack[-1][0]; stack[-1][1]=1
        if x!=y:edges.add((min(x,y),max(x,y)))
       stack.append([x,0])
      if event=='return':
       x,nested=stack.pop()
       if not nested:series.append(x)
     fn()
     sys.setprofile(listen)
     fn()
     sys.setprofile(None)
     print(len(indexed),len(edges),len(series))
     return [len(indexed),sorted(edges),series[:5500]]
    save(20,[trace(algebra),trace(sheet)])

    sys.exit(0)

with tempfile.TemporaryDirectory() as tmp:
    target=P(tmp)
    for group in ['events','jobs','completions','queues']:
        subprocess.run([sys.executable,*(['-S'] if group!='queues' else []),__file__,group],cwd=tmp,check=True)
    def field(i):
        if i<=5:return (target/'01.js').read_text().splitlines()[1].split('=',1)[1][:-1]
        z=(target/f'raw{i:02}.json').read_text()
        if i==13:
            t=json.loads(z)
            assert max(a for r in t for v in r for a in v)<4294967296
            z=json.dumps([''.join(f'{a:08x}' for v in r for a in v) for r in t],separators=(',',':'))
        return z
    inputs={}
    for i in [*range(1,11),13,20]:
        raw=field(i)
        inputs[str(i) if i>5 else '1']=json.loads(raw)
        print('REFRESH',i,len(raw),hashlib.sha256(raw.encode()).hexdigest(),flush=True)
        original=host/f'chapter{(i-1)//5+1}.mjs'
        path=target/original.name
        old=(path if path.exists() else original).read_text()
        name='records' if i<=5 else 'raw' if i<=10 else 'source' if i==13 else 'sample'
        start=old.index('function study%02d'%i)
        pos=old.index('const '+name+'=',start)+len('const '+name+'=')
        stop=old.index(';',pos)
        assert old[pos] in '[{'
        path.write_text((old[:pos]+raw+old[stop:]).replace('str.slice(4*i,4*i+4)','str.slice(8*i,8*i+8)') if i==13 else old[:pos]+raw+old[stop:])
    blob=base64.b64encode(gzip.compress(json.dumps(inputs,separators=(',',':')).encode())).decode()
    for k in range(0,len(blob),3000):print('DATA',blob[k:k+3000],flush=True)
    script=(host/'studies.mjs').read_text().replace('    try {','    if(+day>10&&day!=="13"&&day!=="20")continue;\n    try {')
    assert 'if(+day>10' in script
    (target/'fresh.mjs').write_text(script)
    subprocess.run(['node','fresh.mjs','--partial'],cwd=tmp,check=True)
