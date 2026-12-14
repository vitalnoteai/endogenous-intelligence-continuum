import os,csv,time,random
for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']:os.environ[k]='1'
import numpy as np
if hasattr(os,'sched_getaffinity'):os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
g=np.random.default_rng(290644)
with open('matrix.csv','w')as f:
 w=csv.writer(f);w.writerow(['width','block','size','us'])
 for width in [128,256,384,512]:
  a=g.normal(size=(128,width));b=g.normal(size=(width,width));y=np.empty_like(a)
  for k in range(-3,32):
   for n in g.permutation([4,6,8,12,16,24,32,48,64,96,128]):
    start=time.perf_counter_ns()
    for j in range(30):np.matmul(a[:n],b,out=y[:n])
    elapsed=(time.perf_counter_ns()-start)/30000
    if k>=0:w.writerow([width,k,n,elapsed])
