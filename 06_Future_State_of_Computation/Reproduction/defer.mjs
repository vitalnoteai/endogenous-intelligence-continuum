// Additional Day 03 output-cadence control. Run with node defer.mjs.
// The first three eager loops match study03 in chapter1.mjs. They also
// count initialization here. Inputs come from the original study module.
import { performance } from "node:perf_hooks";
import { existsSync } from "node:fs";
const url=new URL("./chapter1.mjs",import.meta.url);
const {default: studies}=await import(existsSync(url)?url:new URL("../host/chapter1.mjs",import.meta.url));
const records=JSON.parse(studies[2].toString().split("const records=")[1].split(";")[0]);
const source=studies[2]().observations.slice(1);
const check=x=>{if(!x)throw Error("Day 03 cadence control failed")};
const names=["sparse","partition","nonzero","deferred","rebuild"];
function run(raw,w,h,mode,cadence,verify=false){
 let n=0;for(let i=1;i<raw.length;i+=2)n=Math.max(n,raw.charCodeAt(i)-255);
 const a=[];
 for(let k=0;k+2*w<=raw.length;k+=2*w){
   let r=new Int32Array(n),idx=[];
   for(let i=k+1;i<k+2*w;i+=2){const v=raw.charCodeAt(i)-256;if(!r[v]++)idx.push(v)}
   a.push({r,idx})
 }
 const M=new Int32Array(n*n),path=new Float64Array(a.length-h+1),diag=new Float64Array(n);
 const packed=new Int32Array(n*(n+1)/2);
 let writes=0,formula=0,queries=0,verified=0,checksum=0;
 const T=k=>k*(k+1)/2;
 function add(x,sign){
   let {idx,r}=x;
   if(mode===3){
     for(let u of idx){M[u*n+u]+=sign*r[u]*r[u];writes++}
     return
   }
   for(let j=0;j<idx.length;j++)for(let t=0;t<=j;t++){
     let u=idx[j],v=idx[t];M[Math.min(u,v)*n+Math.max(u,v)]+=sign*r[u]*r[v];writes++
   }
 }
 for(let i=0;i<h;i++)add(a[i],1);
 const setup=writes;
 function output(t){
   let s=0;
   for(let i=0;i<n;i++){let z=M[i*n+i];diag[i]+=z;s+=z}
   path[t]=s;
   // Query zero is the initialized window. Report it only for cadence 1.
   if(t!==path.length-1 && cadence!==1 && (!cadence||!t||t%cadence))return;
   if(mode===3){
     // Preserve the diagonal. Each requested off-diagonal starts at zero.
     if(queries)for(let i=0;i<n;i++)M.fill(0,i*n+i+1,(i+1)*n);
     for(let k=t;k<t+h;k++){
       const {idx,r}=a[k];
       for(let l=0;l<idx.length;l++)for(let j=0;j<l;j++){
          const x=idx[l],y=idx[j];M[Math.min(x,y)*n+Math.max(x,y)]+=r[x]*r[y];writes++
       }
     }
   }
   queries++;
   // Synchronous reader with a reused output buffer. All methods copy the
   // entire upper triangle at every query. Verification is outside timing.
   let count=0;
   for(let i=0;i<n;i++)for(let j=i;j<n;j++)packed[count++]=M[i*n+j];
   checksum+=packed[(t*79+1)%packed.length]+s;
   if(verify){
     let offset=0;
     for(let i=0;i<n;i++)for(let j=i;j<n;j++){
       let v=0;
       for(let k=t;k<t+h;k++)v+=a[k].r[i]*a[k].r[j];
       check(packed[offset++]===v);verified++
     }
   }
 }
 output(0);
 for(let i=h;i<a.length;i++){
   const p=a[i-h],q=a[i];
   if(mode===0||mode===3){add(p,-1);add(q,1)}
   else if(mode===4){M.fill(0);for(let k=i-h+1;k<=i;k++)add(a[k],1)}
   else{
     const unchanged=[],change=[],old=[],fresh=[],x=p.r,y=q.r;
     for(const u of p.idx)(!y[u]?old:x[u]===y[u]?unchanged:change).push(u);
     for(const u of q.idx)if(!x[u])fresh.push(u);
     const common=change.concat(unchanged);
     formula+=T(p.idx.length)+T(q.idx.length)-T(common.length)-T(unchanged.length);
     for(let z=0;z<2;z++){
       const side=z?fresh:old,r=z?y:x,sign=z?1:-1;
       for(let t=0;t<side.length;t++){
         const u=side[t],m=sign*r[u];
         for(let j=0;j<=t;j++){let v=side[j];M[Math.min(u,v)*n+Math.max(u,v)]+=m*r[v];writes++}
         for(let j=0;j<common.length;j++){let v=common[j];M[Math.min(u,v)*n+Math.max(u,v)]+=m*r[v];writes++}
       }
     }
     for(let j=0;j<change.length;j++){
        let u=change[j];
        for(let k=j;k<common.length;k++){
           let v=common[k],delta=y[u]*y[v]-x[u]*x[v];
           if(mode===2&&delta===0)continue;
           M[Math.min(u,v)*n+Math.max(u,v)]+=delta;writes++
        }
     }
   }
   output(i-h+1)
 }
 return {M,path,diag,writes,setup,queries,verified,checksum}
}
const cases=Object.entries(records).flatMap(([record,raw])=>[[16,1],[32,9],[80,5],[128,1]].map(([width,h])=>({record,raw,width,h})));
const observations=[["request","record","width","window","queries","matrix_cells","method","initial_updates","total_updates"]];
const timing=[["request","round","method","ms","checksum"]];
const summary=[];
for(const [cadence,label] of [[0,"final"],[8,"eighth"],[1,"every"]]){
  const totals=names.map(()=>0),samples=names.map(()=>[]);
  let cells=0,queries=0;
  for(const {record,raw,width,h} of cases){
    const ref=source.find(row=>row[0]===record&&row[1]===width&&row[2]===h);
    let baseline;
    for(let m=0;m<names.length;m++){
      const v=run(raw,width,h,m,cadence,true);
      if(!m){baseline=v;cells+=v.verified;queries+=v.queries}
      if(m<3)check(v.writes-v.setup===ref[4+m]);
      for(const key of ["path","M","diag"])check(v[key].every((x,i)=>x===baseline[key][i]));
      check(v.queries===baseline.queries&&v.checksum===baseline.checksum);
      observations.push([label,record,width,h,v.queries,v.verified,names[m],v.setup,v.writes]);
      totals[m]+=v.writes;
    }
  }
  for(let r=-2;r<10;r++){
    let sum;
    for(let j=0;j<names.length;j++){
      const m=(r+j+names.length)%names.length, t=performance.now();
      let checksum=0;
      for(const {raw,width,h} of cases)checksum+=run(raw,width,h,m,cadence).checksum;
      const ms=performance.now()-t;
      if(sum===undefined)sum=checksum;else check(sum===checksum);
      if(r>=0){timing.push([label,r,names[m],ms,checksum]);samples[m].push(ms)}
    }
  }
  const median_ms=samples.map(a=>{a.sort((x,y)=>x-y);return (a[4]+a[5])/2});
  summary.push({label,queries,cells,methods:names,totals,median_ms})
}
console.log(JSON.stringify({summary,observations,timing}))
