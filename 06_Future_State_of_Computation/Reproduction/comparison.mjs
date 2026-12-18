// Day 01. Quote each supplemental instrument separately on a fixed hidden tree.
// Only the literal measured records are shared with the pre-existing implementation.
import {performance} from "node:perf_hooks";
import {existsSync} from "node:fs";
const file=new URL("./chapter1.mjs",import.meta.url);
const {default:studies}=await import(existsSync(file)?file:new URL("../host/chapter1.mjs",import.meta.url));
const captures=JSON.parse(studies[0].toString().match(/^const records=(.+);$/m)[1]);
const INF=1e7;
function check(ok){if(!ok)throw Error("Sensitivity verification failed")}
function tree(raw){
  // Maximum spanning tree by Prim, using event frequency and then the same edge order.
  let n=0;
  for(let i=0;i<raw.length;i++)n=Math.max(n,raw.charCodeAt(i)-255);
  const freq=new Int32Array(n*n),key=new Int32Array(n),via=new Int32Array(n),used=new Uint8Array(n);
  const g=Array.from({length:n},()=>[]);
  for(let i=0;i<raw.length;i+=2){
    const x=raw.charCodeAt(i)-256,y=raw.charCodeAt(i+1)-256;
    if(x!==y){freq[x*n+y]++;freq[y*n+x]++}
  }
  key[0]=1;
  for(let i=0;i<n;i++){
    let x=-1;
    for(let j=0;j<n;j++)if(!used[j]&&(x<0||key[j]>key[x]))x=j;
    check(key[x]>0);used[x]=1;
    if(i){g[via[x]].push(x);g[x].push(via[x])}
    for(let j=0;j<n;j++)if(!used[j]){
      const w=freq[x*n+j]*(n*n+1)-Math.min(x,j)*n-Math.max(x,j);
      if(w>key[j]){key[j]=w;via[j]=x}
    }
  }
  return g
}
function setup(g,s){
  const n=g.length,root=(17*s+3)%n,order=[root],nodes=g.map((_,i)=>{
    const z=(i+17)*(s+7);
    return {i,r:1+z%5,fee:1+(z*37+s)%19,noise:(z>>1)%3,parent:-1,child:[]}
  });
  for(let i of order)for(let j of g[i])if(j!==nodes[i].parent){
    order.push(j);nodes[i].child.push(j);nodes[j].parent=i
  }
  return {root,order,nodes}
}
// Profiles alternate radius and price. Both coordinates are minimized.
// Context radii represent already consumed allowance, so one merge serves both directions.
function calculate({root,order,nodes},K,scope,kind){
  let merges=0,products=0;
  const tmp=new Int32Array(K+1);
  function combine(a,b){
    merges++;
    if(!a.length||!b.length)return [];
    tmp.fill(INF);let hi=0;
    for(let x=0;x<a.length;x+=2)for(let y=0;y<b.length;y+=2){
      let z=a[x]+b[y];if(z>K)break;
      products++;hi=Math.max(z,hi);tmp[z]=Math.min(tmp[z],a[x+1]+b[y+1])
    }
    let best=INF,p=[];
    for(let z=0;z<=hi;z++)if(tmp[z]<best){best=tmp[z];p.push(z,best)}
    return p
  }
  function offer(a,r,c){
    if(c>=INF)return a;
    let j=0;
    while(j<a.length&&a[j]<r)j+=2;
    if((j&&a[j-1]<=c)||(j<a.length&&a[j]===r&&a[j+1]<=c))return a;
    const b=a.slice(0,j);b.push(r,c);
    while(j<a.length&&a[j+1]>=c)j+=2;
    for(;j<a.length;j++)b.push(a[j]);
    return b
  }
  function price(p){return p.length?p[p.length-1]:INF}
  const id=[0,0],n=nodes.length;
  for(let j=n-1;j>0;j--){
    const v=nodes[order[j]];
    let a=v.r>K?[]:[v.r,0],p=v.fee;
    for(let h of v.child){
      const b=nodes[h];b.before=a;
      a=combine(a,b.front);p+=price(b.front)
    }
    v.no=a;v.yes=[v.noise,p];v.front=offer(a,v.noise,p)
  }
  let base=0;
  for(let i of nodes[root].child)base+=price(nodes[i].front);
  // Cache unaffected sibling products on demand by one prefix and one suffix per parent.
  function siblings(i){
    const v=nodes[i],u=nodes[v.parent];
    if(!v.others){
      let suffix=id;
      for(let j=u.child.length-1;j>=0;j--){
        const b=nodes[u.child[j]];
        b.others=suffix===id?b.before:combine(b.before,suffix);
        if(j)suffix=suffix===id?b.front:combine(b.front,suffix)
      }
    }
    return v.others
  }
  // Strong path control: no unaffected subtree or sibling group is re-solved.
  function path(i,a){
    if(!a.length)return INF;
    while(nodes[i].parent!==root){
      const v=nodes[i],u=nodes[v.parent];
      // A uniform shift cannot change an ancestor's optimizing choices.
      if(a.length===v.front.length){
        const delta=a[1]-v.front[1];let stable=true;
        for(let j=0;j<a.length;j+=2)if(a[j]!==v.front[j]||a[j+1]-v.front[j+1]!==delta){stable=false;break}
        if(stable)return base+delta
      }
      let z=combine(siblings(i),a);
      a=offer(z,u.noise,u.yes[1]-price(v.front)+price(a));
      i=v.parent
    }
    return price(a)+base-price(nodes[i].front)
  }
  function meet(ctx,a){
    let best=INF,j=a.length-2;
    for(let i=0;i<ctx.length;i+=2){
      while(j>=0&&ctx[i]+a[j]>K)j-=2;
      if(j<0)break;
      best=Math.min(best,ctx[i+1]+a[j+1])
    }
    return best
  }
  // Outside recursion: an observed parent resets the outgoing uncertainty.
  function outside(i){
    const v=nodes[i];
    if(v.ctx)return v.ctx;
    if(v.parent===root)return v.ctx=[0,base-price(v.front)];
    const u=nodes[v.parent],ctx=outside(v.parent);
    const reset=meet(ctx,u.yes)-price(v.front);
    return v.ctx=offer(combine(ctx,siblings(i)),0,reset>=INF/2?INF:reset)
  }
  const out=[base];
  for(let j=scope==="one"?n-1:1;j<n;j++){
    const i=order[j],v=nodes[i];
    let skip,buy;
    if(kind==="paths"){skip=path(i,v.no);buy=path(i,v.yes)}
    else{
      const ctx=outside(i);skip=meet(ctx,v.no);buy=meet(ctx,v.yes)
    }
    // Outside validation the algorithms emit the same full vector of counterfactual bills.
    out.push(skip,buy);
    for(let p of [0,1,20,100])out.push(Math.min(skip,buy-v.fee+p))
  }
  return {out,merges,products}
}
// Independent oracle stores minimum cost at every attainable integer radius.
// A single changed price is incorporated before each complete bottom-up solve.
function direct(model,K,changed,p){
  const {nodes,order,root}=model,A=new Int32Array(K+1),B=new Int32Array(K+1);
  let total=0;
  for(let j=order.length-1;j>0;j--){
    const i=order[j],v=nodes[i];
    let f=A,g=B,cut=changed===i?p:v.fee;
    f.fill(INF);if(v.r<=K)f[v.r]=0;
    for(let x of v.child){
      const child=nodes[x];cut+=child.best;
      g.fill(INF);
      for(let a=0;a<=K;a++)if(f[a]<INF)
        for(let b=0;b+a<=K;b++)g[a+b]=Math.min(g[a+b],f[a]+child.table[b]);
      const swap=f;f=g;g=swap
    }
    if(i===changed&&p===-1){f.fill(INF);cut+=1+v.fee}
    if(i===changed&&p===-2)cut=INF;
    f[v.noise]=Math.min(f[v.noise],cut);
    if(!v.table)v.table=new Int32Array(K+1);v.table.set(f);
    v.best=INF;for(let a of f)v.best=Math.min(v.best,a);
    if(v.parent===root)total=Math.min(INF,total+v.best)
  }
  return total
}
function run(raw,scope,kind,verify=false){
  const g=tree(raw),all=[],summary={};
  for(const K of [4,16,64]){
    let merges=0,products=0,base=0,quotes=0,forced=0,tied=0,excluded=0,mandatory=0,changes=0;
    for(let s=0;s<8;s++){
      const d=setup(g,s),a=calculate(d,K,scope,kind),b=a.out[0];
      merges+=a.merges;products+=a.products;base+=b;all.push(...a.out);
      let z=1;
      for(let j=scope==="one"?g.length-1:1;j<g.length;j++){
        const i=d.order[j],skip=a.out[z++],buy=a.out[z++];
        if(skip===INF)mandatory++;
        if(buy<skip)forced++;else if(buy===skip)tied++;else excluded++;
        if(verify){
          check(Math.min(skip,buy)===b);
          check(direct(d,K,i,-1)===buy);check(direct(d,K,i,-2)===skip)
        }
        for(const p of [0,1,20,100]){
          const bill=a.out[z++];quotes++;if(bill!==b)changes++;
          if(verify&&j%17===1)check(direct(d,K,i,p)===bill)
        }
      }
    }
    summary[K]={merges,products,base,quotes,forced,tied,excluded,mandatory,changes}
  }
  return {all,summary}
}
for(let [name,raw] of Object.entries(captures))for(let scope of ["one","all"]){
  const a=run(raw,scope,"paths"),b=run(raw,scope,"messages",scope==="all");
  const equal=x=>x.length===a.all.length&&x.every((p,i)=>p===a.all[i]);
  check(equal(b.all));
  const samples=[];
  for(let rep=0;rep<12;rep++)for(let method of rep%2?["messages","paths"]:["paths","messages"]){
    const t=performance.now(),v=run(raw,scope,method),ms=performance.now()-t;
    check(equal(v.all));samples.push([rep,method,ms])
  }
  console.log("EXTRA "+JSON.stringify({day:"01",name,scope,paths:a.summary,messages:b.summary,samples}))
}
