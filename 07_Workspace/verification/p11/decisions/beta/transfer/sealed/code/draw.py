"""Draw Beta's projects. Invoke from this code folder with the revealed seed as an argument."""
from pathlib import Path
import json, random, hashlib, sys
root=Path(__file__).resolve().parents[1]
def encode(z):return json.dumps(z,separators=(',',':'),ensure_ascii=True).encode()
def draw(seed):
    assert hashlib.sha256(seed).hexdigest()=='0c130edba0a208ab34bea1227cbf92cf0f02aabf157868f35457c5f0a4198f32'
    initial,change,orders=[],[],[]
    def begin(i):
        nonlocal dom,first,later,randomizer,stages
        dom={}; first=[]; later=[]; stages=[]
        randomizer=random.Random(int.from_bytes(hashlib.sha256(seed+('D%02d'%i).encode()).digest(),'big'))
    dom=first=later=randomizer=stages=None
    def variable(name,values):
        dom[name]=list(values); stages.append(name)
    def finish(context,update):
        # Shuffle declaration order separately from chronological order.
        keys=list(dom); randomizer.shuffle(keys)
        initial.append(dict(context=context,domains={k:dom[k] for k in keys},goal='.\n'.join(first)+'.'))
        change.append(dict(context=update,goal='.\n'.join(later)+'.'))
        orders.append(stages[:])
    begin(1)
    variable('scale',[1,2,3])
    path=[-2,-1,1,2,2,0,-1,-1]
    bias=[-1,0,0,0,1,1,1,0]
    for i in range(8):
        variable('p'+str(i),range(-3,4));variable('b'+str(i),[-1,0,1])
        y=max(-4,min(4,2*path[i]+bias[i]+randomizer.choice([-1,0,1])))
        z=f'max(-4,min(4,scale*p{i}+b{i}))'
        first.extend([f'Require abs({z}-({y})) <= 2',f'Minimize 5*abs({z}-({y}))'])
        if i:
            first.extend([f'Require abs(p{i}-p{i-1}) <= 2',f'Require abs(b{i}-b{i-1}) <= 1',f'Minimize 2*abs(b{i}-b{i-1})'])
        if i>=2:first.append(f'Minimize abs(p{i}-2*p{i-1}+p{i-2})')
    later+=['Require b0 == -1','Require p4-p1 == 3','Require b6 == 1','Minimize 7*abs(scale*p5+b5-1)']
    finish('Infer a moving light track from eight clipped exposures numbered 0 to 7. Each reconstruction assigns grid positions p, drifting pixel biases b and one shared pixel scale per grid step. Loss combines pixel mismatch, bias variation and acceleration.',
           'Dark frames fix two biases. A second view measures displacement and adds one unclipped reading.')

    begin(2)
    variable('die',[4,5,6])
    for i,s in enumerate([10,13,10,14,12,11,13,10],1):
        variable('w'+str(i),range(4,9));variable('f'+str(i),range(1,5))
        s+=randomizer.randint(-1,1)
        first.extend([f'Require w{i}*f{i} >= {s}',f'Require w{i}-f{i} >= 1',f'Minimize w{i}*(f{i}+2)+3*(w{i} != die)'])
        if i%2==0:first.append(f'Require w{i-1}+w{i} == {[11,12,11,13][i//2-1]}')
        if i>1:
            first.extend([f'Require abs(w{i}*f{i}-w{i-1}*f{i-1}) <= die',f'Minimize 2*(f{i} != f{i-1})'])
    later+=['Require w4 >= 7','Forbid f6 == 3','Require w7 >= w8','Minimize 4*abs(w5-w4)']
    finish('Design an eight-cell acoustic art screen. Each cell has width w in slots and f fins. Consecutive pairs share fixed rails. The chosen die sets both standard width and maximum response step between neighbors. Count die and cell choices together. Minimize stock and tooling points.',
           'A revised bracket needs more space at cell four, and a replacement fixture changes the last two rails. Add an adapter cost at the central join.')

    begin(3)
    for i in range(1,7):
        for k in 'abc':variable(k+str(i),[0,1,2])
        first.extend([f'Require a{i} != b{i} and b{i} != c{i} and a{i} != c{i}'])
        weights=randomizer.sample([2,3,4,5],3)
        first.append('Maximize '+'+'.join(f'{w}*({k}{i} == {randomizer.choice([1,2])})' for k,w in zip('abc',weights)))
        if i>1:
            for k in 'abc':first.append(f'Forbid {k}{i-1} == 2 and {k}{i} == 1')
    for k in 'abc':
        first.extend(['Require '+'+'.join(f'({k}{i} == {d})' for i in range(1,7))+' == 2' for d in [1,2]])
    later+=['Require a3 == 0','Require c5 != 2','Maximize 6*(b4 == 2 and b5 == 2)']
    finish('Plan six days for museum staff a, b and c. Each daily code specifies rest 0, opening 1 or closing 2. Use each code daily and give each person two shifts of each working type. A closing shift bars opening the next day. Preference points depend on the duty and day.',
           'A training absence and an evening conflict become binding. Keeping the same specialist on both late events earns extra points.')

    begin(4)
    for i in range(1,7):
        for k,d in [('r',range(4)),('s',range(3)),('u',range(5)),('v',range(5))]:variable(k+str(i),d)
        for k,x in [('u','0'),('v','2')]:
            prev=x if i==1 else k+str(i-1)
            first.append(f'Require {k}{i} == ((r{i}+1)*{prev}+s{i})%5')
        first.append(f'Minimize {randomizer.randint(2,4)}*(r{i} != 0)+r{i}+2*(s{i} != 0)')
        if i>1:first.append(f'Forbid r{i} == 3 and r{i-1} == 3')
    first+=['Require u6 == 3','Require v6 == 4','Require u3 != v2']
    later+=['Require v2 == 0','Require u4 == 1','Forbid s5 == 2','Minimize 4*(s2 != s3)']
    finish('Construct a six-instruction program for a five-symbol renderer. Instruction i multiplies by r plus one and adds s modulo five. The u and v registers trace two test inputs starting at 0 and 2. Count programs with their complete traces. Minimize execution ticks under the output tests and scheduling restrictions.',
           'A debugger now requires two intermediate test results and a backend limitation. Changing the addend after the second instruction costs extra ticks.')

    begin(5)
    for i in range(8):
        for k in 'ab':variable(k+str(i),range(8))
        if i<7:variable('c'+str(i+1),[0,1])
        incoming='0' if i==0 else 'c'+str(i)
        outgoing='0' if i==7 else 'c'+str(i+1)
        digit=randomizer.randint(0,7) if i<7 else 5
        first.append(f'Require a{i}+b{i}+{incoming} == {digit}+8*{outgoing}')
        first.append(f'Maximize 3*min(a{i},b{i})')
        if i:
            for k in 'ab':first.append(f'Maximize -abs({k}{i}-{k}{i-1})')
    first.extend(['Require a7 > 0 and b7 > 0','Require a0 != b0'])
    later+=['Require c4 == 0','Require (a0+a4)%5 == (b0+b4)%5','Maximize 5*(a6 == b6)']
    finish('On a base-eight addition display recover two ordered rows a and b, each eight digits long. Column zero is the units column. The c values are incoming carries. The target sum appears one digit per equation. Favor large smaller digits in each column and penalize jumps within each row.',
           'A photograph reveals the middle carry and a comparison light for columns zero and four. A matching pair in the next to last column now earns five points.')

    begin(6)
    for k in 'fg':
        for i in range(4):variable(k+str(i),range(4))
    for i in range(4):
        for j in range(i):first.append(f'Require f{i} != f{j}')
    f=randomizer.sample(range(4),4);g=[randomizer.randrange(4) for _ in range(4)]
    for k,seq,start in [('x','fgfgffg',0),('y','gfggfgg',3)]:
        val=start
        for i,lever in enumerate(seq,1):
            variable(k+str(i),range(4))
            rule=f if lever=='f' else g
            if i==1:first.append(f'Require {k}{i} == {lever}{start}')
            else:first.append(f'Require {k}{i} == '+'+'.join(f'{lever}{j}*({k}{i-1} == {j})' for j in range(4)))
            val=rule[val]
            reading=(val+randomizer.choice([0,0,0,1]))%4
            if i in [2,5]:later.append(f'Require {k}{i} == {val}')
            else:first.append(f'Minimize {randomizer.randint(1,4)}*({k}{i} != {reading})')
    later.append(f'Require g2 == {g[2]}')
    finish('Learn the transition tables of an unfamiliar four-mark dial. A lever f or g maps mark j to the corresponding table entry. Only f must be a permutation. The x trial starts at 0 and y starts at 3. Each assignment includes both tables and the two resulting traces. Minimize weighted disagreements with noisy markings.',
           'A second recording resolves two previously unreadable frames on each trial. A direct test also identifies one lever entry.')

    begin(7)
    for i,d in enumerate([2,3,2,3,2,1,2,2],1):
        for k,n in [('e',5),('r',4),('q',6)]:variable(k+str(i),range(n))
        qprev='1' if i==1 else 'q'+str(i-1)
        eprev='2' if i==1 else 'e'+str(i-1)
        eolder='2' if i==1 else '2' if i==2 else 'e'+str(i-2)
        first.extend([f'Require q{i} == {qprev}+{d}-e{i}', f'Require e{i}+2*r{i} <= {randomizer.randint(5,7)}',
                      f'Require 2*r{i} <= {eprev}+{eolder}',f'Maximize {randomizer.randint(4,8)}*r{i}-q{i}'])
        if i>=4:first.append(f'Maximize 3*(r{i} > 0 and r{i-3} > 0)')
    first+=['Require q8 == 0','Require r4+r5 >= 2','Require r7+r8 >= 2']
    later+=['Require e3+2*r3 <= 4','Require 2*r5 <= e4','Require q6 <= 1','Maximize 6*min(r2,r8)']
    finish('Plan eight semesters of an astronomy archive study. Each term adds new plates to backlog q and digitizes e. Each report r needs two work units and backing from plates digitized in the two prior terms. Backing can be reused in a later term. One plate is waiting at entry and two were digitized in each pretrial term. Reward reports, low backlog and follow-up after three terms.',
           'A shutdown reduces third-term capacity. Its digitizations cannot back fifth-term reports. A review sets an interim backlog limit and rewards paired early and final releases.')
    begin(8)
    base=[randomizer.randrange(5) for i in range(12)]
    for i in range(12):
        variable(f'y{i+1}',range(5))
        target=(base[i]+randomizer.choice([0,0,-1,1]))%5
        first.append(f'Minimize {randomizer.randint(1,4)}*abs(y{i+1}-{target})')
    for j in range(1,12):
        links=range(j) if j<9 else range(j-9,9,3)
        for i in links:
            phase=(base[j]-base[i])%5
            first.append(f'Require (y{j+1}-y{i+1}-{phase})%5 <= 1')
    later.extend([f'Require y3 == {(base[2]+2)%5}',f'Require (y11-y10)%5 == {(base[10]-base[9])%5}',f'Minimize 3*abs(y12-{(base[-1]+2)%5})'])
    finish('Synchronize a touring light sculpture to a repeating five-tick phrase. Each y is the tick of a single flash. Nine main lamps are checked pairwise. Three echo lamps each follow a different set of three main lamps. A delay window permits the nominal phase or one tick later modulo five. Minimize weighted distance from the director’s cue sheet on the numbered clock.',
           'A fixed house-light cue sets the tick for lamp three. Two echoes must now keep an exact phase difference, and the final echo has an extra cue penalty.')
    return initial,change,orders
if __name__=='__main__':
    for n,x in zip(['initial','change','orders'],draw(bytes.fromhex(sys.argv[1]))):
        print(n,len(encode(x))); (root/(n+'.json')).write_bytes(encode(x))
