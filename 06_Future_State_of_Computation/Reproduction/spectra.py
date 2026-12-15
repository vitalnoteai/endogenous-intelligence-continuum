"""Same objective for 1,023 frequencies. Raw numbers are seconds times 1e6 (microseconds).
Independent real FFT implementation, dense analytic window control, direct reference, NUFFT.
"""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
from importlib.util import find_spec
from importlib.metadata import version
import csv,time,json,hashlib
from pathlib import Path
import numpy as np
from scipy.signal import lombscargle
import nifty_ls
def report(t,x):print(t,json.dumps(x,separators=(',',':')),flush=True)
report('VERSIONS',{p:version(p) for p in ['statsmodels','numpy','scipy','nifty-ls','finufft']})
L=2048
def acquire(name):
    p=Path(find_spec('statsmodels').origin).parent/f'datasets/{name}/{name}.csv'
    rows=list(csv.reader(p.open()))[1:]
    if name=='elnino':values=[float(x)for r in rows for x in r[1:]]
    else:values=[float(r[2 if name=='macrodata' else 1] or 'nan')for r in rows]
    a=np.array(values);t=np.arange(len(a),dtype=float)
    valid=np.isfinite(a)
    return hashlib.sha256(p.read_bytes()).hexdigest(),t[valid],a[valid]
def test(name,digest,t,y):
    def run(op):
        # Each algorithm includes conversion, centering, grid set-up and checks on its return path.
        h=np.asarray(t,dtype=float);h=h-h.min()
        a=np.asarray(y,dtype=float);a=a-a.mean()
        n=a.size
        if op=='direct':
            return lombscargle(h,a,np.arange(1,1024)*(2*np.pi/L),normalize=True,floating_mean=True)
        def general(low=False):
            return nifty_ls.lombscargle(h,a,fmin=1/L,fmax=1023/L,Nf=1023,assume_sorted_t=False,
                backend='finufft',nthreads=1,finufft_kwargs={'eps':1e-9 if low else 1e-13,'upsampfac':1.25 if low else 2.0}).power
        if op=='nufft':return general()
        if op=='fast':return general(True)
        if not (np.floor(h)==h).all():return general()
        if op=='analytic' and n<=L and (np.diff(h)==1).all():
            u=(-2j*np.pi/L)*np.arange(1,L-1)
            window=np.expm1(n*u)/np.expm1(u)
            b=window[0:1023];c=window[1::2]
            d=np.fft.rfft(a,L)[1:-1]
        else:
            r=h.astype(np.int64)%L
            b0=np.fft.rfft(np.bincount(r,minlength=L))
            b=b0[1:-1]
            c=np.concatenate((b0[2::2],b0[-3:0:-2].conj()))
            d=np.fft.rfft(np.bincount(r,weights=a,minlength=L))[1:-1]
        # Opposite frequency coefficients are conjugates. Center the two-dimensional Gram matrix.
        g=c-b*b/n
        s=n-(b.real**2+b.imag**2)/n
        det=s*s-(g.real**2+g.imag**2)
        if np.any(det<=0) or a@a==0:raise ValueError("degenerate sampling")
        return 2*(s*abs(d)**2-(g.conj()*d*d).real)/(det*(a@a))
    names=['direct','nufft','packed','analytic','fast']
    allruns={k:run(k)for k in names}
    ref=allruns['direct']
    errors={k:float(np.max(np.abs(x-ref))) for k,x in allruns.items()}
    peaks={k:int(x.argmax()+1)for k,x in allruns.items()}
    assert max(errors[k]for k in names[:-1])<1e-7 and len(set(peaks.values()))==1
    assert all(np.isfinite(x).all()for x in allruns.values())
    raw={k:[]for k in names}
    for r in range(20):
        for i in range(5):
            k=names[(r+i)%5]
            a=time.process_time_ns()
            b=time.perf_counter_ns()
            z=run(k)
            wall=time.perf_counter_ns()-b
            cpu=time.process_time_ns()-a
            raw[k].append([round(cpu/1000,3),round(wall/1000,3)])
            assert np.allclose(z,allruns[k],rtol=1e-11,atol=1e-12)
    report('CLOCK',dict(series=name,source=digest,n=len(y),error=errors,peak=peaks,median_us={k:np.median(v,axis=0).tolist()for k,v in raw.items()},samples=raw))
for name in ['sunspots','elnino','macrodata','nile','co2']:
    digest,t,y=acquire(name)
    test(name,digest,t,y)
    if name=='co2':
        t[1::11]+=0.125
        test('co2_jitter',digest,t,y)
