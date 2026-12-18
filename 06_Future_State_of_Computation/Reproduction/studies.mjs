import {gzipSync} from "node:zlib";
import os from "node:os";
import {createHash} from "node:crypto";
import {existsSync} from "node:fs";
import assert from "node:assert/strict";
const digest=x=>createHash('sha256').update(JSON.stringify(x)).digest('hex');
console.log("MACHINE "+JSON.stringify({arch:process.arch,os:os.platform(),cpu:os.cpus()[0].model,node:process.version}));
for(let c=1;c<=6;c++){
  const url=new URL('./chapter'+c+'.mjs',import.meta.url);
  if(!existsSync(url)&&process.argv.includes('--partial')) continue;
  const {default:cases}=await import(url);
  assert.equal(cases.length,5);
  for(let i=0;i<5;i++){
    const day=String(5*(c-1)+1+i).padStart(2,'0');
    try {
      const {observations,timing,checks}=cases[i]();
      assert(Number.isSafeInteger(checks)&&checks>0);
      for(const a of [observations,timing]) {
        assert(a.length>=2);
        for(const r of a)assert(r.length===a[0].length&&r.every(x=>typeof x==='string'||Number.isFinite(x)));
      }
      const hash=digest(observations);
      console.log('RESULT '+JSON.stringify({day,checks,hash,first:observations[1].slice(0,7)}));
      const record=gzipSync(JSON.stringify({day,checks,observations,timing,hash})).toString('base64');
      for(let k=0;k<record.length;k+=3000)console.log('STUDY '+day+' '+record.slice(k,k+3000));
    }catch(e){console.error('FAILED '+day,e.stack);process.exitCode=1;}
  }
}
