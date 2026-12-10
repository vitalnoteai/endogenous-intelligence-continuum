"""Strict daily climate coverage: reject the native engine's wraparound fallback."""
from pathlib import Path
import datetime as dt,hashlib,math

def load_daily(path):
    path=Path(path); lines=path.read_text().splitlines()
    if int(lines[1].split()[0])!=1:raise ValueError(f'{path}: daily observations required')
    start=dt.date(int(lines[4].split()[0]),int(lines[3].split()[0]),int(lines[2].split()[0]))
    rows=[[float(x)for x in line.split()]for line in lines[8:]if line.strip()]
    if not rows or any(not all(math.isfinite(x)for x in row)for row in rows):raise ValueError(f'{path}: missing/nonfinite climate observations')
    return start,rows,{'source':str(path),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'first':str(start),'last':str(start+dt.timedelta(days=len(rows)-1)),'records':len(rows),'mode':'daily'}

def validate_climate(data,location,year,start,days):
    beginning=dt.date(year,*start);ending=beginning+dt.timedelta(days=days-1);records=[]
    for suffix in ['Tnx','ETo','PLU']:
        path=next(p for p in Path(data).iterdir()if p.name.lower()==f'{location}.{suffix}'.lower())
        first,rows,record=load_daily(path)
        if beginning<first or ending>=first+dt.timedelta(days=len(rows)):raise ValueError(f'Incomplete {suffix} coverage: requested {beginning}..{ending}, observed {record["first"]}..{record["last"]}')
        record['requested_first']=str(beginning);record['requested_last']=str(ending);record['full_daily_coverage']=True;records.append(record)
    return records
