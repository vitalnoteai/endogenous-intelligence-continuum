"""Additional controls. No author library needed."""
from verify import *
from sklearn.datasets import load_digits
from sklearn.model_selection import StratifiedKFold,train_test_split
from scipy.spatial.distance import cdist
L=json.loads(Path('loss.json').read_text())
# Compare an equally informed alternative with the same tolerance after projecting coefficients.
accept=Counter()
for (m,b),noise,obs,found,(u,v),pred in L['cases']:
 residual=max(abs(y-u*x+v*t)for y,(x,t)in zip(obs,L['probe']))
 accept['accepted'if residual<=1 else 'deferred']+=1
 assert (residual<=1)==bool(found)
print('Day 01 residual-checked alternative',accept)
X,Y=load_digits(return_X_y=True)
outcomes=[]
for f,(tr,te) in enumerate(StratifiedKFold(5,shuffle=True,random_state=7001).split(X,Y)):
 fit,cal=train_test_split(tr,test_size=0.2,stratify=Y[tr],random_state=490+f)
 assert not set(te)&(set(cal)|set(fit))
 centers=np.array([X[fit[Y[fit]==c]].mean(0) for c in range(10)])
 def score(ix):
  D=cdist(X[ix],X[fit],'sqeuclidean')
  pred=Y[fit[D.argmin(1)]]
  alt=cdist(X[ix],centers,'sqeuclidean').argmin(1)
  other=np.where(Y[fit][None,:]==pred[:,None],np.inf,D).min(1)
  return pred,pred==alt,D.min(1)/other
 _,m,r=score(cal)
 threshold=float(sorted(r)[int(m.sum())-1])
 pred,agreement,r=score(te)
 mask=r<=threshold;wrong=pred!=Y[te]
 outcomes.append([len(te),int(agreement.sum()),int(sum(agreement&wrong)),int(mask.sum()),int(sum(mask&wrong))])
print('Day 11 calibration folds',outcomes,'totals',np.sum(outcomes,0))
# Independent implementation using a ledger of expected and actual arrivals.
def replay(schedule,pending):
 capacity=2;ledger=[];short=excess=commands=0
 for t,(delay,missing) in enumerate(schedule):
  capacity=max(0,capacity+sum(change for due,change,arrive in ledger if arrive and due==t))
  signal=capacity+(sum(change for due,change,arrive in ledger if due>t) if pending else 0)
  goal=6 if t<12 else 2
  action=(signal<goal)-(signal>goal)
  short+=max(0,goal-capacity);excess+=max(0,capacity-goal);commands+=abs(action)
  ledger.append((t+delay,action,not missing))
 return short,excess,commands
g=random.Random(97013)
unif=[[(g.random(),g.random()) for _ in range(30)] for _ in range(1000)]
for mx,loss in product((6,12),(.08,.25)):
 env=[[(1+int(u*mx),v<loss)for u,v in seq]for seq in unif]
 a,b=(np.array([replay(e,p)for e in env]) for p in (False,True))
 print('Day 13',mx,loss, 'reaction',a.sum(0),'pending',b.sum(0),'paired shortage delta, sd',float((b-a)[:,0].mean()),float((b-a)[:,0].std(ddof=1)))
