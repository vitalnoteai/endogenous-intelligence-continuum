"""Finite-allocation model predictive irrigation, replaying only observed weather.

The planning model is the same pinned, unchanged FAO engine. Future weather is
frozen development climatology. Candidate designs never read future test data.
"""
from pathlib import Path
import json,subprocess,sys,os,shutil,concurrent.futures as cf,hashlib,time

class NativeMPC:
 def __init__(self,args,case):
  self.args=args;self.case=Path(case);self.forecast=json.loads(Path(args.mpc_forecast).read_text())
  self.current={'threshold':60.,'rate':1.};self.records=[]
  self.candidates=[{'threshold':x,'rate':y}for x in [20.,40.,60.,80.,100.]for y in [.65,1.]]
 def select(self,trace,current):
  a=self.args;day=current['dap'];root=self.case/'planning'/f'day_{day:03}';root.mkdir(parents=True,exist_ok=True)
  weather=[dict(x)for x in self.forecast['weather']]
  observations=trace+[current]
  if [r['dap']for r in observations]!=list(range(1,day+1)):raise ValueError('Planning observations must be consecutive from crop day 1')
  for row in observations:
   weather[row['dap']-1]={'tmin':row['native_tmin_c'],'tmax':row['native_tmax_c'],'eto':row['native_eto_mm'],'rain':row['native_rain_mm']}
  weatherfile=root/'forecast_weather.json';weatherfile.write_text(json.dumps({'weather':weather,'observed_through_day':day,'forecast_source':str(a.mpc_forecast),'forecast_sha256':hashlib.sha256(Path(a.mpc_forecast).read_bytes()).hexdigest()},indent=2)+'\n')
  schedule=root/'observed_irrigation.json';schedule.write_text(json.dumps([r['delivered_net_mm']for r in trace])+'\n')
  def run(pair):
   index,c=pair;p=root/f'candidate_{index:02}'
   cmd=[sys.executable,str(Path(__file__).parent/'run_fao_case_v3.py'),'--out',str(p),'--location',a.location,'--year',str(a.year),'--soil',a.soil,'--start-month',str(a.start_month),'--start-day',str(a.start_day),'--days',str(a.days),'--water-budget',str(a.water_budget),'--daily-cap',str(a.daily_cap),'--efficiency',str(a.efficiency),'--wetting-percent',str(a.wetting_percent),'--policy','paced_trigger','--horizon','.5','--weather-json',str(weatherfile),'--forced-schedule-json',str(schedule)]
   for key in ['early','critical','late']:cmd+=['--'+key+'-threshold',str(c['threshold']),'--'+key+'-rate',str(c['rate'])]
   env=os.environ.copy();env.update({'OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1'})
   t=time.perf_counter();r=subprocess.run(cmd,capture_output=True,text=True,env=env,timeout=45)
   if r.returncode:raise RuntimeError(r.stderr[-2000:])
   result=json.loads((p/'result.json').read_text())
   if not all(result['guardrails'].values()):raise RuntimeError('Counterfactual guard violation')
   receipt={'candidate':c,'predicted_yield_t_ha':result['yield_part_t_ha'],'predicted_gross_water_mm':result['gross_irrigation_mm'],'guardrails':result['guardrails'],'elapsed_seconds':time.perf_counter()-t,'command':cmd}
   (p/'execution.log').write_text(r.stdout+'\n'+r.stderr)
   # These deterministic replay products contain no unique observations. Keep
   # receipts and exact weather/schedule inputs; regenerate native daily logs.
   for folder in ['DATA','SIMUL','LIST','OUTP','PARAM']:
    shutil.rmtree(p/folder)
   (p/'controller_trace.json').unlink()
   return receipt
  start=time.perf_counter()
  with cf.ThreadPoolExecutor(max_workers=2)as pool:results=list(pool.map(run,enumerate(self.candidates)))
  best=max(results,key=lambda r:(r['predicted_yield_t_ha'],-r['predicted_gross_water_mm']))
  self.current=best['candidate']
  record={'day':day,'known_observations':day,'selection_objective':'Maximum forecast final dry yield under the common finite gross-water allocation','forecast_training_years':self.forecast['training_years'],'selected':self.current,'candidates':results,'elapsed_seconds':time.perf_counter()-start}
  (root/'selection.json').write_text(json.dumps(record,indent=2)+'\n');self.records.append(record)
  return self.current
