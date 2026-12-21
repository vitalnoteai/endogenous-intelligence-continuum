"""Reviewer Alpha. Replay final authored projects using the revealed seed."""
import hashlib
import json
from pathlib import Path
import random
import sys
FREEZE = '0d3e50df74904a4a9baaf1e9c13414ba6ee86901'
SEED_SHA = '13cd8beb874b326b3cd766797ad82bd59dbc943e4e6a5a1bd3c294a6d7f7adb1'

def draw(seed, ident):
    assert hashlib.sha256(seed).hexdigest() == SEED_SHA
    h = hashlib.sha256(seed + b'|' + FREEZE.encode('ascii') + b'|' + ident.encode('ascii')).digest()
    return random.Random(int.from_bytes(h,'big'))

def parts(s, d, g, s2, g2):
    def goal(lines):
        return '\n'.join(x+'.' for x in lines)
    return (dict(context=s,domains={k:list(v) for k,v in d.items()},goal=goal(g)),
            dict(context=s2,goal=goal(g2)))

def relief(r):
    names = 'abcdefghijklmnopqrst'
    d = dict.fromkeys(names,range(-3,4))
    g = []
    for i, x in enumerate(names):
        for j in [i+1,i+4]:
            if j>19 or (j==i+1 and j%4==0):
                continue
            y = names[j]
            reading = r.choice([-2,-1,-1,0,0,1,1,2])
            weight = r.choice([1,2,3])
            expr = y+'-'+x+('-%d'%reading if reading>0 else '+%d'%(-reading) if reading<0 else '')
            g += [f'Require abs({expr}) <= 2',f'Minimize {weight}*({expr})*({expr})']
    changes = ['Require f == -2', 'Require k-f >= 2', 'Minimize 6*abs(j-k+1)']
    return parts("Infer integer elevations in cm for a plaster relief in five rows of four, a through t in row order. Each adjacent scan reports a signed difference with tolerance and a precision weight for squared residuals. Count absolute height maps, including any uniform translations that still fit.",d,g,
                 "A reference pin locates f. A second scan bounds the climb to k and remeasures j against k.",changes)

def jets(r):
    d = dict.fromkeys('pqrstu',range(1,5))
    d.update(dict.fromkeys(['high','low'],range(5,11)))
    d.update(dict.fromkeys(['pq','qr','st','tu'],range(8)))
    d.update(dict.fromkeys(['ps','qt','ru'],range(-2,3)))
    g = ['Require high == p+pq+ps','Require pq == q+qr+qt','Require qr == r+ru',
         'Require low+ps == s+st','Require st+qt == t+tu','Require tu+ru == u',
         'Require high+low <= 16','Require abs(p-u) <= 1','Forbid q == 4 and t == 4']
    for x in 'pqrstu':
        g += [f'Maximize {r.randint(9,17)}*{x}-{x}*{x}']
    for a,b in [('p','s'),('q','t'),('r','u')]:
        g += [f'Maximize {r.randint(2,5)}*min({a},{b})-abs({a+b})']
    g += ['Maximize -3*max(high,low)','Maximize -max(pq,st)']
    changes = ['Require qt <= -1','Require t+r >= 5','Maximize -5*abs(ru)','Maximize 3*u']
    return parts("Size two inlet flows high and low, six fountain jets p q r and s t u in two rows, and their connecting pipes. A pipe named xy carries flow from x to y, with negative for reverse. All flows are integer litres per minute. The display score rewards paired jets and charges for pumping. Count full flow designs.",d,g,
                 "A strainer now needs reverse flushing through qt, the central sightline has a new threshold and two new score terms apply.",changes)

def workshops(r):
    rooms = [('clay','ink','paper','dye','foil'),('cut','weave','stitch','knit','bind'),('cast','print','fold','draw','frame')]
    d = {x:range(6) for row in rooms for x in row}
    g = []
    for row in rooms:
        for i,x in enumerate(row):
            for y in row[i+1:]:
                g.append(f'Require {x} != {y}')
            g.append(f'Minimize {r.randint(1,4)}*abs({x}-{r.randrange(6)})')
    g += ['Require clay < weave','Require cast < bind','Require ink < print',
          'Require foil//2 != fold//2','Require stitch//2 == draw//2',
          'Forbid dye == cut','Forbid paper == frame','Forbid knit == print',
          'Minimize 3*abs(cast//2-clay//2)','Minimize 4*(cut%2 != foil%2)',
          'Minimize 2*abs(weave-fold)']
    changes = ['Require print >= 4','Require draw < stitch','Require foil != knit',
               'Minimize 7*(cut//2 != frame//2)']
    return parts("Schedule fifteen craft workshops across three days. Each value is a half-day slot from 0 to 5 in chronological order. The room groups are (clay, ink, paper, dye, foil), (cut, weave, stitch, knit, bind) and (cast, print, fold, draw, frame). The clauses specify all room, instructor and visitor conflicts and deviation penalties. Count labeled timetables.",d,g,
                 "The press is delayed, a mentor now visits draw first, a tool must be shared and two clubs request a same-day pairing.",changes)

def buffers(r):
    sizes = dict(zip('abcdefghijklm',[2,3,2,1,3,2,1,2,3,2,1,2,1]))
    d = {x:range(11-s) for x,s in sizes.items()}
    live = ['abcd','bcde','cdef','dfgh','efgh','fghi','ghij','hijk','ijkl','jklm']
    seen = set()
    g = []
    for block in live:
        for i,x in enumerate(block):
            for y in block[i+1:]:
                if (x,y) not in seen:
                    g.append(f'Forbid {x} < {y}+{sizes[y]} and {y} < {x}+{sizes[x]}')
                    seen.add((x,y))
    for x,y in ['ad','be','cg','di','ej','fk','gl','hm','im']:
        g.append(f'Minimize {r.randint(1,6)}*({x}%3 == {y}%3)')
    for x,y in ['ac','bd','ef','gi','hk','jl','km']:
        g.append(f'Minimize {r.randint(1,3)}*abs({x}-{y})')
    changes = ['Forbid c < g+1 and g < c+2','Require g%2 == 0','Require k%2 == 1','Minimize 3*abs(i-l)']
    return parts("Compile thirteen scratch buffers into ten words numbered 0 to 9. Each letter is a starting address. Widths in alphabetical order are 2,3,2,1,3,2,1,2,3,2,1,2,1 words. The listed live-range exclusions prevent conflicting storage. Transfer cost combines bank clashes and address movement. Count layouts, allowing reuse outside those exclusions.",d,g,
                 "A backend change extends the life of c through g, sets two alignment rules and adds one transfer.",changes)

def mosaic(r):
    names = 'abcdefghijklmnop'
    d = dict.fromkeys(names,range(4))
    source = [r.randint(1,2) for _ in names]
    g = []
    for i in range(4):
        for start,step in [(i*4,1),(i,4)]:
            ix = [start+k*step for k in range(4)]
            g.append('Require '+'+'.join(names[j] for j in ix)+' == '+str(sum(source[j] for j in ix)))
    for x in names:
        g.append(f'Minimize {x}*({x}-1)//2')
    g += ['Require a+f+k+p >= 6','Require h+l >= c+g-1']
    changes = ['Require a+b+e+f == 7','Require o <= 2','Minimize 2*d','Minimize 3*j']
    return parts("Recover a table of tile counts by glaze (rows) and shape (columns), a through p in row order. The margins and two checks survived. The penalty counts unordered identical pairs within cells. Tiles in a cell are indistinguishable. Count tables without quotienting by symmetry.",d,g,
                 "A partial inventory fixes a corner subtotal and caps one cell. Two fragile finishes add handling penalties.",changes)

def tiles(r):
    labels='abcdefgh'
    d={}
    hidden={}
    for z in labels:
        d[z+'k'] = range(1,5)
        d[z+'b'] = range(5)
        hidden[z]=(r.randint(1,4),r.randrange(5))
    def example(x,y,weight=0):
        a,b=hidden[x]
        u,v=hidden[y]
        color=r.randrange(5)
        val=((a*color+b)*u+v)%5
        if weight and r.random()<.45:
            val=(val+r.randint(1,4))%5
        expr=f'(({x}k*{color}+{x}b)*{y}k+{y}b)%5 == {val}'
        return f'Maximize {weight}*({expr})' if weight else 'Require '+expr
    g=[example(x,y) for x,y in zip(labels,labels[1:]+labels[0])]
    g += [example(x,y,r.randint(1,5)) for x,y in ['ca','db','ec','fd','ge','hf','ah','bg','cd','ef','ga','hb']]
    changes=[example('b','a'),example('e','g'),example('f','d'),example('h','g',4),example('c','a',6)]
    return parts("Learn an unfamiliar color machine with eight tiles a through h. Each tile x maps color t to (xk*t+xb) modulo five. Every observation feeds a test color through two tiles in succession. Required results are calibrated. Other results earn reliability points for exact agreement. Count hidden rule sets, including distinct rules that fit the same observations.",d,g,
                 "Three new two-tile probes are calibrated. Two more contribute reliability points.",changes)

def survey(r):
    fields = 'abcdefgh'
    d = {z+x:range(5) if x=='e' else range(7,12) for z in fields for x in ('e','l')}
    g=[]
    for z in fields:
        base=r.randint(7,10)
        g += [f'Require {z}l-{z}e >= 6',f'Maximize {r.randint(2,6)}*({z}l-{z}e)',
              f'Maximize -{r.randint(2,5)}*abs({z}l-{z}e-{base})']
    for x,y in ['ab','bc','cd','da','ef','fg','gh','he']:
        g.extend((f'Require {x}e != {y}e',f'Require {x}l != {y}l'))
    for x,y in ['ae','bf','cg','dh']:
        g += [f'Require abs({x}e-{y}e) <= 1', f'Require abs({x}l-{y}l) <= 1',
              f'Maximize {r.randint(2,7)}*min({x}l-{x}e,{y}l-{y}e)']
    g += ['Require be+de >= 2','Require fl+hl <= 20','Forbid al == 10 and cl == 10']
    changes = ['Require he >= 2','Require bl <= 9','Require ce == ge','Maximize -6*abs(al-dl)']
    return parts("Choose two epochs for each of eight astrometric fields a through h over twelve survey years numbered from 0. An e suffix is the early plate and l the late exposure. Shared instruments, cross-registration and archive limits impose the listed constraints. Score balances baseline length, preferred cadence and common coverage. Count full research designs.",d,g,
                 "Reinspection removes two observing windows, requires same-year registration for one pair and adds a drift penalty.",changes)

def suite(seed):
    projects = [relief,jets,workshops,buffers,mosaic,tiles,survey]
    return list(zip(*(p(draw(seed,f'A{i:02d}')) for i,p in enumerate(projects,1))))

def render(data):
    return (json.dumps(data,ensure_ascii=True,separators=(',',':'))+'\n').encode('ascii')

if __name__=='__main__':
    here=Path(__file__).resolve().parent
    a,b=suite(bytes.fromhex((here/'seed.hex').read_text(encoding='ascii')))
    for group,raw in zip(['initial','change'],[a,b]):
        assert (here/(group+'.json')).read_bytes() == render(raw)
        print(group,len(render(raw)),hashlib.sha256(render(raw)).hexdigest())






