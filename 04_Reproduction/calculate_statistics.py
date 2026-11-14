import json,math
from pathlib import Path
p=Path(__file__).resolve().parents[1]/'03_Data/EIC'
x=json.loads((p/'causal_discovery_validation.json').read_text())
def wilson(k,n):
 z=1.959963984540054;ph=k/n;d=1+z*z/n
 return ((ph+z*z/(2*n)-z*math.sqrt(ph*(1-ph)/n+z*z/(4*n*n)))/d,(ph+z*z/(2*n)+z*math.sqrt(ph*(1-ph)/n+z*z/(4*n*n)))/d)
for k in [19,1,0]:print(k,20,wilson(k,20))
y=[r for r in x['trials'] if r['hidden'] and r['correct']]
a=sum(r['prediction_loss_before'] for r in y)/len(y);b=sum(r['prediction_loss_after'] for r in y)/len(y)
print('Successful-case gate MSE:',len(y),a,b,'relative reduction:',1-b/a)
