import {performance} from "node:perf_hooks";
const clock=()=>performance.now();
export default [
(function study21(){
  // Unweighted topology of Zachary (1977), union of orientations, via NetworkX.
  const links=[[0,1],[0,2],[0,3],[0,4],[0,5],[0,6],[0,7],[0,8],[0,10],[0,11],[0,12],[0,13],[0,17],[0,19],[0,21],[0,31],[1,2],[1,3],[1,7],[1,13],[1,17],[1,19],[1,21],[1,30],[2,3],[2,7],[2,8],[2,9],[2,13],[2,27],[2,28],[2,32],[3,7],[3,12],[3,13],[4,6],[4,10],[5,6],[5,10],[5,16],[6,16],[8,30],[8,32],[8,33],[9,33],[13,33],[14,32],[14,33],[15,32],[15,33],[18,32],[18,33],[19,33],[20,32],[20,33],[22,32],[22,33],[23,25],[23,27],[23,29],[23,32],[23,33],[24,25],[24,27],[24,31],[25,31],[26,29],[26,33],[27,33],[28,31],[28,33],[29,32],[29,33],[30,32],[30,33],[31,32],[31,33],[32,33]];
  const n=34,m=links.length,s=0,t=33;
  const observations=[["loss pattern","floor","reports","pass","warm searches","one cut searches","four cut searches","one cut skips","four cut skips","new cut records","four cut link reads"]];
  const timing=[["loss pattern","floor","method","round","ms"]];
  let checks=0;
  function insist(a){if(!a)throw new Error("flow invariant");checks++}
  function run(mode,F,cap,Q){
    // Paired arcs store signed undirected net transfer with bounds [-w,w].
    const adj=Array.from({length:n},()=>[]),w=new Int32Array(m),f=new Int32Array(m);
    for(let e=0;e<m;e++){const [a,b]=links[e];adj[a].push(e);adj[b].push(e);w[e]=1+(e*13+7)%5}
    const base=w.slice(),vis=new Int32Array(n),parent=new Int32Array(n),q=new Int32Array(n),r=new Int32Array(n);
    let seed=817298;
    function pick(k){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return Math.floor(seed*k/4294967296)}
    let cuts=[],skips=0,solves=0,records=0,reads=0,answer=new Uint8Array(Q);
    for(let tick=0;tick<Q;tick++){
      w.set(base);
      if(mode===0){for(let e=0;e<m;e++)if(links[e].includes((tick&1)?s:t)&&pick(4))w[e]=0}
      const z=[2,1,17][mode];for(let j=0;j<z;j++)w[pick(m)]=0;
      if(cap<0){
        // Independent fresh matrix max flow by depth-first augmentations.
        const a=new Int32Array(n*n);
        for(let e=0;e<m;e++){let [i,j]=links[e];a[i*n+j]=a[j*n+i]=w[e]}
        function push(i,b){
          if(i===t)return b;vis[i]=1;
          for(let j=0;j<n;j++)if(!vis[j]&&a[i*n+j]>0){
            const h=push(j,Math.min(b,a[i*n+j]));
            if(h){a[i*n+j]-=h;a[j*n+i]+=h;return h}
          }
          return 0
        }
        let total=0;while(total<F){vis.fill(0);const h=push(s,F-total);if(!h)break;total+=h}
        answer[tick]=+(total===F);continue
      }
      let stop=false;
      for(const cut of cuts){let u=0;for(const e of cut){reads++;u+=w[e];if(u>=F)break}if(u<F){stop=true;break}}
      if(stop){skips++;continue}
      r.fill(0);r[s]=F;r[t]=-F;
      for(let e=0;e<m;e++){
        let x=f[e]=Math.max(-w[e],Math.min(w[e],f[e]));
        r[links[e][0]]-=x;r[links[e][1]]+=x
      }
      while(true){
        vis.fill(0);let h=0,p=0,end=-1;
        for(let j=0;j<n;j++)if(r[j]>0){vis[j]=1;q[p++]=j;parent[j]=-1}
        if(!p){answer[tick]=1;break}
        solves++;
        search:while(h<p){
          const i=q[h++];
          for(const e of adj[i]){
            let [a,b]=links[e],j=i===a?b:a;
            if(!vis[j]&&(i===a?f[e]:-f[e])<w[e]){
              parent[j]=e;vis[j]=1;q[p++]=j;
              if(r[j]<0){end=j;break search}
            }
          }
        }
        if(end<0){
          if(cap>0){
            let cut=[],u=0;
            for(let e=0;e<m;e++){let [a,b]=links[e];if(vis[a]!==vis[b]){cut.push(e);u+=w[e]}}
            if(!vis[s]||vis[t]||u>=F)throw new Error("invalid boundary");
            cuts.unshift(cut);if(cuts.length>cap)cuts.pop();records++
          }
          break
        }
        let j=end,d=-r[j];
        while(parent[j]>=0){
          let e=parent[j],[a,b]=links[e];
          d=Math.min(d,w[e]+(j===a?f[e]:-f[e]));j=j===a?b:a
        }
        d=Math.min(d,r[j]);r[j]-=d;r[end]+=d;j=end;
        while(parent[j]>=0){
          let e=parent[j],[a,b]=links[e];f[e]+=j===a?-d:d;j=j===a?b:a
        }
      }
    }
    return {answer,skips,solves,records,reads}
  }
  for(let mode=0;mode<3;mode++)for(let F of [12,25]){
    const name=["alternating hubs","light","diffuse"][mode],Q=216,truth=run(mode,F,-1,Q).answer;
    const slots=[0,1,4],raw=[];
    for(let k=-1;k<3;k++)for(let i=0;i<3;i++){
      const j=(i+k+3)%3,start=clock(),got=run(mode,F,slots[j],Q),ms=clock()-start;
      if(k>=0)timing.push([name,F,["warm","one","four"][j],k+1,ms]);
      for(let p=0;p<Q;p++)insist(got.answer[p]===truth[p]);raw[j]=got
    }
    const [a,b,c]=raw;observations.push([name,F,Q,truth.reduce((a,b)=>a+b),a.solves,b.solves,c.solves,b.skips,c.skips,c.records,c.reads])
  }
  return {observations,timing,checks}
}),
(function study22(){
  // 2x2 sums, parity ordered. UCI Optical Recognition of Handwritten Digits,
  // Alpaydin & Kaynak. CC BY 4.0, https://doi.org/10.24432/C50P49
  // https://creativecommons.org/licenses/by/4.0/  See digitdata.py.
  const stream="0AjdQJWmAuFHTTPCg1ArxAApcAXAHoiAAw2A4cAKVgOXAAy1AD23IhfAAjgJpACZBJAp4ATkKJtFAIAAR5HAt5Ae4BAriE0AAwEQA26AV4AAmhLhAAD4DA07AsQHCYqAdcEzqAAB8AjmGDprJxAApsCBt9CdtAAhVE3AEzgNAo0AwuRFUjAlGDRpLAk1A7oAD4FBFDB4fAA72AIYAAgnauACaIAAt3GwRDArjGtLAtCED14AewTK8LAXBHj2FAt5Qs5ABjzA4CQPRAFP6AepAAvYdUAAJ2TAq7D1SCB2VAlAFv0PAW8AxgAAQlAkCAgmABT9AOjAAQcevAApAOAo0AypEAZlBrCIfpOAo1A~wAA6IGGEI4VAA72BVOAARwRwAAhbAAo3ExCIAosAnQAqAAAq4AdqGG4AAGAAfpAAq5DhiACblA0AHAhAAd6Ag8AIltTmAFE-GB97A1TSI6VAONCqgIAl8AegECjqAuBAqtAAh9AZvAAbddyAA0ANAy0EiiMQfsA1BMVgFEp9AebAAVUhlAA3AOAj5Hp3AD1wA3MPZNACe5Ow5AA00AyHMeMAFV6AbqADnZMTAAH6KAz5Hr5AAtwA3CFUOABS0AovOBgyAyDDZnHAk9FI2AAjnb1AGkFHAt8AvmBLFuAoLAfxAFO9IqsAAasGrAGwAIDq8AplAAgrAuBAtvAFp4Ac2NJ7RAdAEh0CAo1AtpAGuFACAC1RAAz7AwREExUAUAEkfGAT7B4TOIhvAxND2yDAB3AzNAAjlMkAAlAOAu5De2DAmyAzCLVeAAY1AxtAAuHAIAKxGAAu0AquILHpFqAHNhPAp0AkfIFLlGnAPVaVAz2AwJBIJkDbGAhpAFm2AzPKEehKOFAjlAAv7A3TNK2fAkRFptJAT8AocEArrAlAAggAAf2A0HJKZPHLLAj0AAt0AzqKGdoAqBIoyNAw1A46AEuBAIDE5MAAw2A0MAHSWHOAAqxAEx6BV3AIpeThAGA_GAy3EjQBAnkBpAAuEAAz3AvEAAnoJjCAvAEBw7D1FFI7gAxBAw6MAX3A0HBAtrIvDA4AIA43E0QBAuxDyFAuDADx4Ak1GO5LAUAJP3TAu6ARwAGicXgAAB7KAo6AR0ABqgZjAAA3LAz6AAiAErwXoABAyJAq4AStBCwKAcANYhBAk9GvzAAOiArCHwfAAC1AuyABsCANAHpPAAt5FmpABrnA0FPWLADQ0HhvDGeqAuAQqmKAz9FX2AAdhN5AE4ALDv5Fm0AA1gB6ABIcDAz2A2FAHhZMCBArjAAv8MpqABUuAvAHt5AAl2A6NSKsXMDQA4yAD00DeeBNLpM2APjZQAj0DkZHNQyGwAQaaQCy1A75AAqKCCEJ_SAAy7A7WKEriArCA3tDAK6Ad2AAokbhAAB8GA93CqAEAtoAlCA3AADm2HLhAFH3X6AOZxAH41AwoAEmNAGAHydAAk7AzCOH7MAjJAZsHAd4BjyAFpWAiAehvAAa6AVyAAwgUdAAA6GAv3AwBHAwoIuDA5AAA61A0pACxHAFCB3UAAl3G6JAAwyAxHAxFAGq9EwfEAlqCwAA1ADBx1Aq0AFkTAVALokAAq7CyLCA0iApAFsuKAF6Ao1ACamAhAAK_AB98Hw2BNOxAxDBh3AAb4AcxCF4DAQADdtJAt3D7ABA36DxKA3ABEz1Ai0AIahAhAAd7AAj4AcwEE5AAKAAYqMAo0AW4EIXmHmAEmjOAy5DlwAAuoA5ACJbAAm3H5UAAYuAoJAcLAEN6AZuAFelAfABA8AAq9AZdGARcQzAAyAYAt6AcsAAYcOTAAH1AA21AthADxAAAAA_WAAv7AuEBHySAiBArqHAS5C00AAouA-FMEfADq4ASfCE3WAkATLjLAV4ANmEE3MAjAFSkFAh7D6VFFqjAsAG01GAF2AlMAGRvNnAAusAJ28BpkAAZeAtAAswAAr2AzMEDWmEbEAnnAEi2AyOBCNpFjAAolAEo5FxzAAc2A9DKGWADM7B5IGArqAyJAr6JAB9AelEASUXlAAzAaAs5EdxBAvkAzAATJAAZ4AX3LEpZAhAS2sEAZ8AvhAAWjAfAAnlAAf8AxkAAgtDrAAqrAA34AZyII5QAdAIasCAj9CWkCAmlAxAAvAAAn0Bl0EGbqDvAKjsOAy8AuoBBDwAbCAj1AAK9AxvIAgqGmFA6AII38AwtAAIqAsAAXtAAX0AakHEPnBoACXWSCq1AzsRAzABCRH4BFAv2HUjAAJ5I-AFaqAFu3DrEAAuoAoOApAADX4Al3LIsKAPAHwnDAe5QuuAAa2A5GNAjAHT6AEtAIkmVpADA1HBo7AtADAtfAnAAyrHAH8DsyBExsAvBFsyADq9AamBAbYJrAA6AOAt0AlqHIkuAzAHibJAq1AzqDK5AAANA~WAAx2BfRABJ2A7AAquAGg3I2BCAxqI3FA4AJD24Ab4AI1PAVAFauOAW5IwyAAl3A-FAKXAIg6AZ0ADhjSYAAP5PAu7AlJBA2eAvAAyyIAM8CnzDBpqIqAFr3BAz9Eo4GAjZJyAG~ANAv0BXsFBPtKqAPetVA01AslGEwAEALB8PAAm2FoGAAgxEtAC4bAAl3CsCFAycAhHAqFAFk4AuuAP4GANACt3OAe5JtfAII3A7GUAyAEL6ALyAA0oYmAAA7IAz7AmSGSlsA4AAy5HAC8AgmGHcjAnAAsrAAf9AXkCAdbEvAA4AIAv0AxtPPe1AzDKemMCq9AaaBAhYDjAA7AHAw5Jt5AAhwA_CFFgACb5PtoADQwA9PWAxAKJ6ABqAIzwMrAFA4MBq5JtvAAO1A8FEArAFJ0BmhKHdrBtAJblMBq9AsjIAbhIkAAyGLBr8AryFKqvAwAAzyAFo9AXnBAYiQuAA0AUAi8APgCAeiAlAAtoAAl4Ad2AM5VAZABg-NAe1A-rNB~CDFPF~NPA~7A3MMDxmAocAwrHAQ7C2JEAweAmSAriIAP3G3HAAxjEsEAsIEBo5MpwAApzA8DLDXAFZ1A3tPFwABBIB-PLAv0DthNNTzKzAOYqRB30AqoDFYhDfAEkrKA12InhAALxM2AIjmAAv2GeLAAL3H6AAkpAAm7AoGCAogAkAA1qEAF8AqrABmpGvAAtrBAw2HFuAAG5H3AFQvAAp0AmsLJmtEuAKlwUA31A56BB~AAKKF~VAAw2GUwAATwJ5AKimDA06AIzAFfyNrAAA6JAs3KwACAwiIvAA6AMCu3CbFAAynB1AA0AGEp7ANfJIosA1AAr1FCD3GxAGAthAsLAqAGAg3GrGAAsgCuAAqBFBl4AilALvAAIAAmvHAc6Ac2AHskPYABE-HAs6AHsADllRmAAA3HAr6AMuAJvrLqAFA6MCw4AjlAJzTAKAAY9NDi9BXzBAtXJzAC4LNAz1A0kAH3AADAA1pAA05LsvAAgsA7IMBkAEe0CkhHKbwCvAMcmRA09Ed0IAzjA2AN9AIBt5PtoAACyA4INA1AEM2AoHAAfmBrAAqQAAn8ALoDAayA0AAzqABj2AaYAAMvAyAAfdAAq0An2LNrvCoAJksOAu0BavENdpJnAHquTAz1A11IE~BADQF~TDA07AhoWAYoAtAA7oAAB6ADqAHmwVrAFA3HBr3DwCCA3pCwBA1DCDn2EZgAAJ6C6ACaqAAt1AxKAF2BEABA9yAAv7ASTBCvsA0AAu3JAE3AsFFA4yDtDA6FKAk1AtjIFyACANA~bGAq3B0KAAxpCpDAwFHCn9GerDAsnA2AJ5MJAn1A8zDF5MNNME7sBA97A7DPAoqAiQAxuDAJ6AatACnYaYAAE8JAw8AsqCCsjNiAA0vEAv4Ah5AS2RAWACi-NAc3ExCJA7qAwLAzDDDc1A7iBH7GACEA~mAA34Ar4AS6KANADg6LAc0DkfLQT2CtANZaQDv5HspAALzA6DAAlACM3A0AKAscAtXAnCAAl6AS2ALknLlAEK4MBv9AcpDAqUGyAA7AJA16AGoAFgmUuAEIpPAs1A3wLH~NBFSD~vHA97AyMKFmwA4AA48EAC5EruAAQ0A8DHAzACa4AhoAN1VBLAAl-LFm4AtsBN5JAIAAm_KAl7AXKCKloAmAAvxEAB2OD1AAE~N8AFI0AB68AklDBjmAlBAwvACr2HQzABC8G-AJSzAG02DqtAAOsFyALmlAAw5HnnAAUqA3HHAoAGD5JjsAAZpA0GLBiAFR4AtpBL9AAIAAu7OAy8AnoDAstAqAA5wABw8AnlAAsmApAAtsAAw4An6CLzPAVADk1RAW9BkoIAreFyADsXUAq0AkrHIXsDpAGgmTBv8AxdCBpjKhAA6vFAt9BbrKAyhCsAL0UBAv8AkuFAktAuAAoyADw0AvxQLauAsHJITJBn1AxlACYrAeAAq7AAl2GaNAAHrRuAPhiAAs3GeVAAkpGuAFeDJAv4AGmNC4TAhAEWpEAY5FtwAAdqBtAKdAGBp6AIgAHioLpAGA1OAn7A2MOAptAmtAxlHAH8BsnAAhcGiFKkjDAt9CpnJAnYArCMvFAAe0AenOMPuBuALZYOAn1AtXABpEADAAw1AAx2IcYAAM2UzASoqAAy3DzoAAylFwAEmKIA04AT4SL5bAjAGa0EAg5G3zAAT5A8WDHaABN6AOpABrkLkACC4SAs7AxMHHgkArAAswDAC8AorAAXfAhEHjpAAk9FzsPAgjAqIPxdAAJ0ArnMFTnAxDJMWHAr1A6pAHqbAOBAy_ACz2KpQACK1VyAFrwAGw3FlVAAeiHmAEiDJAl4ADnMJtgAlAHPuAAQ5BqpABiqAwBNUKAAg6ABgALrvNrAJAxNBr7A5BNA2lArvAg6IAJ8AnqEAWkAfKHZpAAk9AdlLAWkDsAA-DKAn0B0hQFYjAqJNIdFAi9AngKALcRkAAzAUAo5Bq1AAkmAqGIYAAAd5GfnAAheInAUFLIAn6AWnAAsjSeAAA1LDs5JbnAAWVNtAWNIOAp0BseQMTsA3IOFPHAj9CokHAmgAqBFuEAAm8AhnHEkjBjJAhkAHy9FsjLANgMoCStHUAq8CmqLAomAmIIhqAAv4APmJKwNAZAFQvDAi1Aa3AAguAvAAg6ABm7AwIGAbfAtAApuFAA7A0EEA4UAnVAfhKAN3E0VAAvsKxACuLLA45Ak2AAdfAuNFXAAAg1AijAAzgIXAArwAA00AmnLJFlGoBCHeQAo0ArfMNNrDyDJNbOAs2MZcADCzN4AJbsALt2DmUAADvEtAFajAAs7A8JRAybAjNAvXFAV8Cw1BArlJlGMncGAr2HoQAAO1MwANliAAw0AviPIMsCvCNJYOAp1A5eAH5ACCFA92AAz2LhZAAF6a0AUfuAFx6AFNAKoqQqADIuNAr3OlaAAxyO2ADeULBx3C2QAAulCwCAwDIAt7AqDPA0hAkyAfhIAM3MzXAAjtJsABuHUAu3IuZAAquFxABlMRAu4AMuUNzYAnAJO6GAf6ANfACijVnADAzRAm6ATjAAlnRlAAA0OBk6AGnAAofbiAAA4WAl4AHuETtoAvAJH2HAQ9AvpDAkXAgQJwGAAM1AjuAAaqAiAAp0AAe5Ln6AFlfAsAfIQAAq0AovJDQpBqAEPYMAq9DrmJAfeAoBLxPAAC5DkwAAeiAoEIYCAAc2IsRAAL9Q5AOqqAB28EttAAskRlALnpCAw2KnTABB4P1AHitAGw0AyoQKVqEoGDTcQDu0AroJGVqA0AFQWHBm1A1aAAcaAJAAp0AAl7B5OAA4eAsDFq0HAO6AZkAEodURAAA4KBm3EuXAAwqHyAEqLJAw2GxPAAE5IyADimAAz1AyUAAkSHAAAs5ADt7A5GAF4oAqBAt1IAD4AT4TH4fAoAFQ3EAV6AAeAFrqTlADA2NBs3E5OAAzmG0DAuIHAv1ApbABkhAZAAv3AAp3JgWAAtpHvABZSJEt9DvpNAmaAkBOyHBAN1AYtAAgkAlAAeqAAu7DqGCAnmAxAAqxIAA6AcqABqnXiAAE6QAr8Br2BDqxAmKNpuAEq4ATuUV2bAaAGS0FAr3IZWAAqtJuACUeGDu1AhYAAolAjAAxfAAe4ARtbGzlAqCMhzBAS0Ae1LNKlFvAJeTOAq5Aj1AAeXBsAIcAMAl3EuNAAfgIlAAlDJAp6AJlAGmlNjAAA1PBs9CyrDAhiAoJLuHAAF6AcfAHmjXhADCpPAm1Bp~AHY2A4AEW~AAZ7BmJAQ2mAuAAo6KAA5Kx3AAwoA3BPMIABp4AYyFWuhAbAEEtLCl4ASmLKwMAYAELyDAd7A7FAA4lAsAAzzKAF2FhGAAHuNoAOikABj8DtmCBnoDpCLrsAD22NiLADD3R1ABmxAHw2NaNAAS9U5APjpAGs5IhwAAsgJrCNSCLAs7A4EJB1WAjLAmwJAX9AqwQAlIAcWGsIBAa5PtxAAP3A3QGBfAIN4AKtSRyhAmAGO4DAX8FitAAkiMgAIgbFAm8BlzHAskCkPIjfAA04Ah2OI4RAXAHXxFAj9AopUBiAAYWJoOEAl0AgmKGLqHvAIUdRAu8CtqCAbkAhLGitAAj9BvqLAmTAgFLpNAAT3HrLAAlkDlAAoHCCs0DZaFNWwE2ASjWQAy1A9zIA5DMOLJ~AIA62FQVAAcub1ACeTAAu3A0OAAoyCqFAzLICq4AfpAO0SBLAAspFCp5Av7AApxA2XDkAABk6AasAHxlElAIJ9MA17AumSAojAndAbIAAO8AosHAwhAjKAnjBAi9BxsHAauCxAA6AIIw0CqkNNavDuAOiZQBt1Az6AA4QBcAE4TAA02AObAAosdzAAlGEAv3IciAAn1J4ADqNKCs4ALmAS5WAcACm0DAU5D0yAFo2AwRIQSAAb6AtvBI0oCpAEb-OA07AqjOAhZAhoAYEAAI8DolAEfgArEAomADa9AjqEAeqOuAA2LTBv0BjiHHVpDrAHjiQAx1A83FD~SCVFG~cFA62IOdAAaqTyAOgUBAy3AlIBHioIpAA4URAu4AkrAQ5GAQABs4FAj5By3ABruAuVERRAAc6Am8AKvnLgACT0QA07AqpPAeaAluBSIAAJ8BmdFBsdBqBOmyEAv9AplMAftSpBAzLTAw0AjiLKkuAvAMlgFCg9AnjOBsrOtAAyZRBq5FvwAAjyA2MLkCAAn5I4wACqtAwMINVAAq6Av3AJmiFjGIawNAw5A6nADkuA1SC2NAGj0CdkJNcqA3AJhVLEq9FlkCArzPzAHzaQD08BvsEAzxDwBJyrFAw9ItkBAZqJmAH8EQAu8AimAAphDqACxoBAg4AonAI7KASACouHAc1Az2AA~JAKBF-FDA87AsfSFoVAgnEaKAAV7C5pGBbuAxoKvbAAH3FqcABmsGwAFsMKIy5A01ACjmAkcEeLAAd1AwzAA3KDZAGtMAA50CihHOQqHqAOZeQBv0AfjIEUgBmANbbPAt2FTdAAw2p5AAnLDAv2GRGAAhtM2AHkKAAw7AxnMBgfAmgBaHAAM8DsoOA4eHmCEvXIAs2LPLAAoxXvAQqEAAu0CjaJNRsCpAKZUQCw1AAvAAjcaqAAOIAA62EXQAApuWvACoFAAr6AaJAHukLjABK5JAv3BxeAEwrDoAAsMHKu3CfnBAkoIqAGqROAw7AlfWAiUAf0BPEAAT3AlcAAmpDqADpRIAs3BZrAAjoEwAClGLAx4AXlAT5KAVACoyHAa6Ae8AKslQgAFT9SA26Ad3AN2qDtAGR_JB16Am7AIpkVjACQ7UAy4AUjAI6CAQAAmxJAn9HsmDAboEsAN6IQAs1A_5AA4EOKHH6PAA95Az5CHmkAsWI1NIAl0CoZQFflArBLcgKAl9FvgGAkvJzALyZRAv5A1wAByuAzSMMPAAm2AMXAAg2azAAhOAAw8AwlEBjZAgIAykACY2EOaAAT1I6AKgYABw0AnYOOTrCqBLZZPEn0EgmDJVoPxAOgbTA31Av8AAvOATAFpTAA07AuiaCkXAipBOMBAV6AiyAH0oSfADD9GA03GbfAGjrGvADmPOAu2DKfAAS1K2AGUaFB01Aw5AFwMCTADqpAA37AobIAcoAtfAiNAAA4AikDG2AAGAAnwIAi6Ac6AFijabAAfzOAx3GbnAArwHyACdDJAy1A0tAAwEFDADzOAA73IMTAAurSzAHnKJAu9EotBAioJrAI5OQAx1A~9AA1TEVLJ4VAA87E1iDAoPAqNLkEAAc6Aq-BKahSeAJe2RAx8CheDBieJfAEfjEAY4AZmAS2WAVADsrFAY3OTbAArvG1AFkQKEw1A4~AA7MHeAKwSAA-4AdoBI5JAXADovKAe0AYcCLcvBmAHoaQCx5Fq3AGqvA1LGYGAOa3GaeAEmwByAFsGPFl6AZ3AItmJXACO7JAz9CkkFAmxRwALzhUCy6A2yBKfkAgFHJ6AAk1A89AC~IGUGK~TBA_7AxpTAmgAnzBXIAAO5FxzAAu1AwQFIOAHo4AqpAL9AAMACypGAv4AXjAN6AAMAAnyIAq7ArsPAgZAjnBUDAAP2JIdAAK1N2ANYcADz8IonDAmiVoAJwyKAr2JKUAAU2SzAIaQABz2A8fADYpAUDAneAYr5EwrADcwA4MKDYACY7AsjGAZgAmeAfLAAE9ErsIBUsIqAO5VQCt5CyrADskAobELpAAo4AhlBI2AALACowAAm8AtwAAqqAoBHxnAAe8C2xIAttAvIDuvAAl4AYlAL3YBPAAryDDl9AwpRAlrBjQAxEGCp0AqgOJReDpAIXWQAp8AyuJFsrEtGBvtGGw9CyoDActFrAI5UNAv8DuhCAqkAqEDskAAh0BofIIemCuAGgWGBu1AIjAAvnwnAAVVAA-2AfjAAldcoAAnIAAw3AkXAAfgbjAEoALAn4AGkAVyhAlAIq5JAO5AlwEKcmAsGDqdCAc6Ai2AFslSoAEF2EA07AmmTAMxAuAA2kAAA8AuSBKedARIAvjAAp9DrULBXdImCQtfPAp0AlXOHRdDgCGQUMAt1ACoAAZnirAAJNAA62BoiADXoTwATobAA63EpZAAliMmCJlCBAr4ALoIPdmAsAL05FAD5BnmCFTqBvIJgYQEp6AghAEhcLlAFDyIAl7D6aMAZsAqJA4oBAE8ArrAGimNcAAkrAFv9AxiLAZtFlHKsYNAv0CrRMKdnArEQiVHAj1AEsAAhvhtAAPaAA~2EpZABkimtAbuMAA63CeTAAcaLkAQiLBAs4ANnAU1mAdAGlvMDU5FmuCAbqAtIKjEGDi6AdqAMskXtANG3KAs7A5KSAzdAkZApXFAY8AplAAgiRmAAmpAAr9FhTABXhXiASuXNAg0BpZGIchApBLdcGAp9A1qBBklAmJItPAIk5Et2BBqyA2RUnDEBg5DipECOlDoBMeHSAo6AgxAGlnIqAHB2AAx5AvqFDUdApEMjHKAi0BoVHJHiHkANeVUAr9C2tABemAiMJ7DAFx8ArjDLjaDZHAhpAA09BxTACgdPkBOzhFAr8AukADjhWbAAoqAAu4AQeEOuUAcAFkvGAS1AF4AAdgtsAAMhAA87A4KCJvqApHAv1IAO7A2LOAcjAjJAxfCAC3BtJAAihcjACkALAh5FjoCCdnAqFPgHHCk1APtAAonkmAAQuAA70AgcIHVdElADiXHAv0DsYPQPpOxATcZZBz2GhMAAUbZpAVfNAAm2DZTABRdfoAUcSAAt7AzbTCHqAnAC5uBAA8AgcAAqZVXAAglAAi2HjTAAUnasAFhLAAm0AtdPJZlAdGFWXDBm1AB1AAZqruAAGoAA82DVZAAUdcnASbNAAr6AmrAMmlAsAJElAA43ErVAAbdhiASoALAj3ClIDAimGmTAmCFDs7AyMOAngAlhAtiFAN3E3cDAtkZiETvMIAy3ApVAAhXVeANgCHAi4APoMOwZAgAGp3GAa6AbcAIibDjALAsAAv6AnvAKueQhAIC3EAx6AgdAFeeDdAFAsMAl4BKtFNtoAtAMw5JAM9BsmQAWgAfNLsEOAr1APyAIkdwnACQoAA75EexABejAoAKaIAAe0AhoAGhcArALrYBAp9HngAAXeAlAOqFBAn5CjcHHOeAqCPgbOAj2JieAArlt1AMrHAA28AsfBDkfbZCAqmECj2FcYAAGvYtAQYaAAm0AlRGFUjAfAJoOMAf0BnREEffAlAPicAAr1AJoAAammmAAKmAA_7A1MMAZtAmAA3uDAC6AhhAGjbAdAJAuAAs3ElOAAkZrkAVmCJAj2HIvAAG2k5AUQlAAp1AN0AApjmqAAbfAA97A4ZMAjlAiEA1kCAH4ALrDSwpApAGs5KBO6BpwAOloAsAMA2AA43ApVAAlhTdAAiLCAj1AHyAAQydlAALiAA33BoZAAjbMeARlICAq9EqTFCloHnDMueKBs1ANiAArfxmAAYXAA-7AyGECokAiAAs0HAE6Aj3AItgUkAJE0FA18AsiACmbSZAAmsAAt4ATjGZ1eAkBIuyJAY3EyYAAlfVkAJjAHAm1At8AAtxGpAAw1AA-4AXlEU0eAjFEn2KAN0DnNKLflAiDPeRAAg5AdwEBTlBlDEgENGl3BrUAAhoQkAJjGLAr6Ag1AHomXoAGA4FAw9BoUADigKhAPudGAo6Ar1AOumGkAMErCA41AdkAA0XtbAAkUBA57A4HIAhkAoAAyoFAI5ElqACelArCKZOAAh4AWmCY3tAgDDqjLJR4AUlTUtYAeDHkyBAf7EgTPAStAwAAwyCAA2JadAAbsrzAXnYAA18AkiHIaaCaJAiuAAw2JqJAAU6U1ANoXAB12BXYAAWZimALeHAAt5AiuODchAqODlTIAR7A0PRAelAmLA1hBAF9EsrCAbdPlAF4EHAo5HlnFFSoBrDKgSPDm4AKlCXvsAqAKn2MBB8AsTHHkWEPLAsiAAs8AreABkUZSAAilAAg4ANjKRunAoJKs2HAI9DjkQAYmBlKHtEJHj0ApcOJYmCrAJfYMAp8A0pACoYYOAAnqBBl9AwqKAboSpAC-OTAq8ApkCHfbJVMAkpAAt0ArrSOb1B1CFRZRDu1AvxAAglAfCAxzAAY2OlPAAT9G6ACisJAx3D7WAAygFuADvMQAz4AsoBO4CAKAGj2MAe5AvfAImhAoQGNmFAZ6AEeACohZiABAxOAm7D7QNAhgArJBwuIAF8CilDAikKoAEuqBAi9Aw4dAqDAWeGzPCAr0BtYJPhwAoAHSRACZ1An-ABkoA0ACi-AAq2EkYAATyJyALgjJAv3EtSBAliHyAO0BXAz4AkvDW3IANAFr7OBe5JnaACbfAzANAjAAm6ACjAEqgRgABAwSAm7AwMTAnbAdlArjCAP8FvxCIamAjFFWnADm9AhsSChAAMYBueCAf0Ap1QOhyBwCMShRAq1An8AFUoAsACX~AAt2IfDAALvMsAEdbEAo3FyXAA1gIyAJjSOAy4A1pAU7AAFEEw3MAh5JzdACcsA9CVAlAAq6AAkAAmkReAAA1NAl7AvKiAyHAWzAaUCAa8AkgEAjjMnAAnrAAk9Ad5NAgAATcGvIAAk0AlnKHXlAmBAPYFAl9AmpLFpAAJWEokAAl5AtpDQ3aApLFU4QAe5CssAFlrA6JSFmAAJ6AGtAR2uPsAGA6SCy5EpeAJopA6MRBwAAX0AoeMMctDwAMbXQAz9A4_HAzAASbH9OAAw8EqeAAfpBvAQq3AAq9AhzLChAANUFpWAAe8ErgFAhlDqEOmxAAi4A3rGJzGAVAHvxIAe1A_wEAsrAgVA86AAh7A3SiA2EAVnAPyGAa7AxKWA2CAXjAblDAg3AyQBAtQClFGgAHAr5E2rAAioA0LSBgAAd1A6yGEioAgSA88AAp0ApeJKamBnAGXePA20AuRLIXuAtAHNTEAi2IxJAActJzAGrWFAy2FpQAAasDyAIoeIAr7A4KTCuYAgMAurDAP8DxiAAadAnEMkvAAl2C7YBATiGvHNueDAz0A0xLHucBdACglJAw1AyhAAwkAeBAzhAAr2ByVAAXfJqDJnPEAw6ABfAEqpPkACAjOAq3F7QBAklGxCA4ATAw3M6SAAxiIxADtFQAx7AzJRAtSAgSAqeHAL3J0JBAgcJqAFzBUAw3EzRAAytF0BAwNNAt4AoqKJyNAZDKtmJAY6ACgALplOnAGA0NAi6AArAApiXeAAF3QAq6AAkAKonMkACA3KDj4AnrAN7AAMAFq1OAj9Af5OAfAAPcB3UAAd1A05AFPfAfBCo_AAe5AvnAI4bByKSCuFAu0ArhLKkpBgCDZdMAx9ArzACgAAMIC3bAAi5A5qAF3TApPMHrFAm2F4NAAfyC3BCweHAr8ErmFAvmPrAJikCAo2EtnAALpGyALipHAz0AyaQIizAuEMUkLAt0AktMGRrBnAERYRAw1A6eAAtXAZDA6bAAh7A6VMAyLAeNAtmFAW6ACnAClZOkABB0RAi3J-QAAsiFxFGwBTAv2JfaAGA6I5AAXmAGy1A3~ACLxAvEEq_AAH7A2QgG0IAczAgrDAb4AlvAS4KAQAFs3NAe6ALuAAgZfaAABuPAi3NyKAAaVKuAEqASAw1C3~APX1A4DCq~ABa3DcTAAtYAtAAVdKAj9AuxLBfAAIRD1TCAd1Az7ADdpArBEs9AAc7A5UVIvOAhPAvvBAT6AAiAHnlVkACB4OAp8FjqCAimAyBMxuAAn4AXkCQ4dAiEKt7KAF3DbbAArZCtADWSMAp1A07AFPgAZKEt9AAN4AopNDhYAmCJzuCAE0DquGCTfEsAMUcRAy5EtvAAyiK5AMHZOAx3L0TAA3kG3ABoXOAw6AVsAFgagVAAC0LAk9Al0SAtAAKgFtkDAQ6AUkAAjjcUAABwPAm1A0tDFWlAfJA49AAO7A7RZFyQAiSAsqDAS5F4uAAWfA7WGAfAAh4AfiAe4wAbAHmiJTS4APybCjcAgnErxAAI7A4IbM6PAcVAfzFAa2GwRAANyDyABpoBAs8AzwCHTmAhJAk2ACl2F2UAAM3E4AEprDAz2HnOAAO1D0ABjmFAp5GriADXpA2BYAoAAT7A0KKAlfAjAAwmCAE9Ai0VBlAAQiEnVAAe5RsaAGDxA4CcAsACV4AYnHc4gAXXGjqGFY8FyqHArmLrELquGAr8BZZBFHlAsCLn9ADg4AWtSHkYAgUJwuBAG9A08fAlAANWDzPFAj0AuZLIbhAsAGVcHAv8BtsABdhPsACguBAj9Av7MCpGAWgC2VAAg8CurFFWhAsBOr6ABm0AnYSLMjAwEKFQNBf1AeeAAfpAkAAohAAa2KcSAAF5LyADVlABr3CecAApkDrAAFXIAl4AQsAcpiAhAHCzEEk5Ks1AAgwA5SFJTACS6AM1ANdlHsAGZmLAr7A3ACA1fAsGAppFAD8EWxAAkkNwATTrJAo9AorDASdRtAF4ATAr0CxdVSRwDuDRRZSCs1ApSAApcAlAAuVAAu2RUQAAN_U5AIkoBHw3GoVAAvmIwAAeNIAp4AizAW8UAbAFP7FAh5JtxABI2A2LLChAGE6AA8FPgqA0AJlnMCm7BuLFAomAxAAuoFAJ8AqtABsGEIALhdBA29A4nEAbNDeBHlLGAr0AseRJLpAnIDAYIAg1AvdAArmAbAAwnAAi2IWTABD4I7AAZtANw3IkIAAuiHtAAlHJDo4ALlBg0eAjAHWuFDS5NrpAAKxA2FOAjAGH6Ai6AEniFeAEWyIAu7A2PCAqqAkAAtkJAB8A2jABZiAgAMr5AAr9A01KFTmWmAA5NXDt0AigNJNmDpCJQcPBq9AunBAZeBfAAuAGKs5EwnAAetA3YAROACR5BvtABTnAySLAqAAQ6AA0ALtuKuADQ1PA15KuxAAZrA5RIOYAAN0AshMLSpBpCISdLBs9DbaAAWSjeALqIMAc8AxsAAtgEoAHfbIAs9AvtKAZdAoHFwAJDu8CzqAA5bElAGjNEAu4AftBW2PATAFbzEBj1Bt~AIvwBpAIz~AD07FnQAAjrAwAAqqKAA7A4BDA1fAmEAqhHAJ3CtLBAqlFxBAqVDFr5Ez2AAfyA3VQGXAAV1Aq2AAhyAwAAw3AAl0AmyPPXqAwABrbMFo0A1xSLVnAmLCcaLCi2DfTAAO2D4ABkeAAs2KIvADA9I-ABHtAM77BRWAApnAyAAbuIAA8AqsFA3UDeGDdPCAy2FjWACE7G4AAdvAHv0BptPJdxAsFDWlMFr1AA6AAYzf0AOHYAA72IQkAAV6M5AIYiAC06AY2AGsnLhAAG~KA43DnPABwnBsAAiTAGs3AuMAB1xB3AAlkEHt7AyCAAylAnAAveIAG3AxOGAugBrcAzHMAt3A3LFA5lCmNAwQFA24AbuCa6RAaAGr4LAh6Af4AFugJhADG9LA26AA4AHnzHmAHN-NAt6AF4FJYhFjACoqOAt4AQrAW5UAgAIS4HAb9C1mHBcbSjEE4BTAw1AujAA0uAmDA9sAAn5As3AAcsAzKFKKAAL0AxqMJcsAsAEclFAt9BftLAnlBwAK9PNAs5Mz4AAerA6KOIVABP2HVgAEC7K6AAZzATw8AmtEA1vA4ABwbAA52KFjAAB~N9AAOuAG20Az1NIrwArDLipEAq0AeTLNSnAwAIUQOEk1CZ8AAZ-B3AAc-AAs7AqEAAxZAmAAnZHAJ6AOrAQyoEqAEA3KBy3E0GAAoaJpAAkFFAr2A7AFAe2CyIAxiACz1AunAEYzAiAAx-ADX7AwKKArmAcXAqrKAD4AiuPZ0NBPAEdsGA46AT9ADfoLnAEfySAw3EeSAAreExAAgHEEw1AvrAAgxAeAAewAAV3ArRAAtlCrAAsFFAv9A0vCAffAfBA2AAEr1AssAAckAqAAjxAAo7AlMBAskAqAApqIAA6AOzAHkhQiAAJsIAq8BjmAAkcHqALcnBAv4AUsAiygAaAGZrAMp3AjNADsoBpAAbPBCt1AkfAAhsAiAAsuAAd4AdnAVxjANABAgBGj0BkgPJUqCuCIPWNDm5E01ABh0A7VDJUAJf3AwaAApkBsBAjFBAv6AfwAFpaGVABI5HAx9AumMAagMpAA1CRCr6ANlAJxkJnAHA0LAm1AyfDAthAaLA_wAAX7AsAAD4qAyAAyzHAI5I1uAARxA_GSAqAES4ASqAY1bAaAEXxCAV4AexAX6EAVAFT6BAv7AvHAA1hAkAArkIAJ2KJgACD5H5AARvATw8B84EA6aGmHK1YDA82AyAUAblAgQAeOAAk2EiPAAGxDwACglAEj5H30AArwA7SCVGAAe7AwhGAfoAvAA1VFAD9AxlNIblAkKA0BKEy5IywAAP2A4IPBgAIM4AXuAd1dAbAFEuEFj8B5uFA9bIpLNxbGA58Cs1ABmmD0ACnrKAw4AjuAc2cARAEHpIKs9AmiMIbjDfJAxHLBs0AksNLTiAUBCVaLAp8DtrAA1ZEoASygBA79A4qKASlFqEA0APGs8AZ0ACifPfALlxDAd1AC4AAYqf0ABGYAA12FeXAAR6V4ACmoAEo3AkIABamOhAAsHMBl4AauTX7EAVADa6NA15AnzAAenByEAXQABi6BLaANlgNiAKAtJAl7AubGA7iAsUIoqHAJ8FuuBApoGrEHnoGAm9BajBARaeqAAwAVAg0AmdOFJnEmBJNWQAp1CA4AAetk1ACQYAA72MFkAAQ9W9AFMlJH13AfXAEfoDkAAmGJGp4AipZe3GAPABb6NAz5FQuAAVvDqAMgAMDn6AAfALonIfAFAvICo7A2bAAzoAvFCohFAO8GjoAAooJuAFjhEAl9HesDAUiToAM3EUAl0AkYJGKnCsAJTXOAp1AA-ADajY0AQKdAA22OcMAAa8Z1ALsbADx3JkgAAqxH0AAsFRDv4AnvdT7DANFCdoOAz5AUmAAQnQnAAfISAs6ABZAHpmImAHAvLAm7A0fCA5iAqXBpbHAF8EfmAAnrHsAHeoFDn9HopCAPgYqAG0FSAi0AZfGESiAoAIbaNAn9GouIARnHsDF1AQDm5IlvABToQsAPYDRAo5AoyAAgpDuHKcBDAr6AUcAKnmTmAIA5PAs5EWrAAPlKpAJbAOCo0AhZLLNiAoAMNQMBk9DmiKAglPpDEqJQBq8HomAAmqJoAGnnEAn9BemAARhPmAD0AQBm8C0mAAriDlABihBAp4AKleJ3JAWEBOnGAc1APdAAvexhAAqHEA97A1cAG1pAtOBozIAD7AqPEA3cAhcAkcFAM3EkoAItxGzAAhEINv5HX7AAY2Y4AKoCVGw1ACtAAnrorAAUGAA52PXMAAj5X3AMkRAD27A6eAB4oAtKAmuIAF8HflAAmiJoAJkhHAn2GZPAAttw5AAwIBAz0AhZNPNnCnAGSOPDr1AAwAAmlpiAAMHAA82BWZAAe0c2ACnOAAz",alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_~";
  let checks=0;function check(z){if(!z)throw new Error("allocation error");checks++}
  const observations=[["base pixels","budget %","available bytes","eligible","baseline errors","uncertainty errors","selected errors","gain","spent","fixed","core","full transitions","core transitions","class transitions","best possible corrections"]];
  const timing=[["base pixels","budget %","method","round","ms"]];
  function solve(k,p,method){
    const N=960,train=480,start=720,M=N-start;
    const ctr=new Int32Array(160),cnt=new Uint16Array(10);
    const label=i=>+stream[17*i],x=(i,j)=>alphabet.indexOf(stream[17*i+j+1]);
    for(let i=0;i<train;i++){const l=label(i);cnt[l]++;for(let j=0;j<16;j++)ctr[16*l+j]+=x(i,j)}
    for(let j=0;j<160;j++)ctr[j]=Math.round(10*ctr[j]/cnt[j>>4]);
    function pred(i,d){
      let a=Infinity,b=Infinity,l=-1;
      for(let c=0;c<10;c++){
        let r=0;for(let j=0;j<d;j++){let z=x(i,j)*10-ctr[16*c+j];r+=z*z}
        if(r<a){b=a;a=r;l=c}else if(r<b)b=r
      }
      return [l,Math.min(5,Math.floor(12*(b-a)/(b+a+1))),Math.floor(1e6*(b-a)/(b+a+1))]
    }
    let g=new Int32Array(6),n=new Int32Array(6);
    for(let i=train;i<start;i++){
      let [c,h]=pred(i,k);g[h]+=(c!==label(i))-(pred(i,16)[0]!==label(i));n[h]++
    }
    for(let j=0;j<6;j++)g[j]=Math.round(10000*g[j]/(n[j]+4));
    let bytes=0,items=[],all=[],base=0,spent=0,value=0,trans=0;
    // One unsigned byte for each nonzero value plus a two-byte presence mask.
    // The static packet directory supplies lengths before the decision.
    for(let i=start;i<N;i++){
      let [c,h,u]=pred(i,k),w=2;for(let j=k;j<16;j++)w+=+(x(i,j)!==0);
      bytes+=w;let z={i,c,w,v:g[h],u};if(g[h]>0)items.push(z);all.push(z)
    }
    const B=Math.floor(bytes*p/100),take=[];
    let a=items.slice(),R=B;
    function choose(z){R-=z.w;spent+=z.w;value+=z.v;take.push(z)}
    if(method>0){
      a.sort((t,z)=>z.v*t.w-t.v*z.w||t.i-z.i);
      let L=0,c=B,q=null;
      for(const z of a)if(z.w<=c){c-=z.w;L+=z.v}else if(!q)q=z;
      if(!q){for(let z of a)choose(z);a=[]}
      else {
        let gap=B*q.v-L*q.w;const surplus=z=>z.v*q.w-z.w*q.v;
        for(let z of a)gap+=Math.max(0,surplus(z));
        a=a.filter(z=>{let d=surplus(z);if(d>gap)choose(z);return Math.abs(d)<=gap})
      }
    }
    let groups=[];
    if(method===2){
      const map=new Map();
      for(let z of a){if(!map.has(z.v))map.set(z.v,[]);map.get(z.v).push(z)}
      groups=[...map.values()];
      for(let h of groups)h.sort((a,b)=>a.w-b.w||a.i-b.i)
    }else groups=a.map(z=>[z]);
    let dp=new Int32Array(R+1),path=new Uint16Array(groups.length*(R+1)),W=R+1;
    for(let j=0;j<groups.length;j++){
      let h=groups[j],offset=j*W;
      for(let c=R;c>=h[0].w;c--){
        let cost=0;
        for(let l=0;l<h.length;l++){
          cost+=h[l].w;if(cost>c)break;
          let v=dp[c-cost]+(l+1)*h[0].v;trans++;
          if(v>dp[c]){dp[c]=v;path[offset+c]=l+1}
        }
      }
    }
    let opt=value+dp[R];
    for(let j=groups.length-1;j>=0;j--){let m=path[j*W+R];for(let l=0;l<m;l++)choose(groups[j][l])}
    // Reveal outcomes only after the selected IDs are fixed.
    let e=0,chosen=new Set(take.map(z=>z.i));
    for(let z of all){const y=label(z.i);base+=+(z.c!==y);e+=+((chosen.has(z.i)?pred(z.i,16)[0]:z.c)!==y)}
    return {B,opt,value,spent,trans,eligible:items.length,core:a.length,base,e,all,full:i=>pred(i,16)[0],label}
  }
  for(let k of [4,8,12])for(let p of [10,35,75]){
    const raw=[];
    for(let round=-1;round<3;round++)for(let j=0;j<3;j++){
      let m=(round+j+3)%3,t=clock(),r=solve(k,p,m),ms=clock()-t;
      if(round>=0)timing.push([k,p,["full","core","core by gain"][m],round+1,ms]);
      raw[m]=r;check(r.value===r.opt&&r.spent<=r.B);
      if(j>0)check(r.opt===raw[(m+2)%3].opt)
    }
    let [a,b,c]=raw,avail=a.B,uerr=0,fix=[];
    for(let z of a.all.sort((r,s)=>r.u-s.u||r.i-s.i)){
      const ok=z.w<=avail,y=a.label(z.i),d=a.full(z.i);if(ok)avail-=z.w;
      uerr+=+((ok?d:z.c)!==y);if(z.c!==y&&d===y)fix.push(z.w)
    }
    // Two-layer exact-weight recurrence, independent of tie choices and all pruning.
    let prev=new Int32Array(a.B+1);prev.fill(-1);prev[0]=0;
    for(const z of a.all){
      let next=prev.slice();
      for(let c=0;c+z.w<=a.B;c++)if(prev[c]>=0)next[c+z.w]=Math.max(next[c+z.w],prev[c]+z.v);
      prev=next
    }
    check(Math.max(...prev)===a.opt);
    let num=0;avail=a.B;for(let w of fix.sort((a,b)=>a-b))if(avail>=w){num++;avail-=w}
    check(a.base-c.e<=num);
    observations.push([k,p,a.B,a.eligible,a.base,uerr,c.e,c.value,c.spent,c.eligible-c.core,c.core,a.trans,b.trans,c.trans,num])
  }
  return {observations,timing,checks}
}),
(function study23(){
  // NIST DZIUBA1 readings in record order. Codes round(10000*x)-280000.
  const trace=[-1320,-1071,-1227,-1470,-1124,-1275,-1257,-1121,-1272,-1254,-1137,-1284,-1182,-1128,-1115,-1055,-1203,-1373,-1130,-1105,-862,-1069,-1148,-1212,-1173,-1061,-1442,-1186,-1521,-1521,-1152,-1191,-1521,-1389,-1370,-1321,-1363,-1015,-1100,-1423,-1152,-1131,-1024,-1390,-1433,-1583,-1720,-1445,-1361,-1298,-1418,-1395,-1100,-1242,-1226,-992,-1012,-1103,-1010,-1042,-1170,-1033,-895,-972,-1023,-1047,-1030,-810,-820,-1003,-796,-766,-928,-848,-909,-1118,-965,-733,-862,-1045,-797,-761,-801,-354,-589,-655,-1288,-855,-741,-683,-761,-753,-850,-556,-543,-834,-934,-912,-745,-688,-561,-790,-898,-917,-879,-887,-909,-765,-709,-747,-908,-883,-806,-961,-485,-857,-876,-872,-740,-661,-500,-470,-570,-600,-1150,-650,-880,-740,-340,-720,-550,-610,-571,-793,-795,-796,-802,-754,-634,-766,-875,-968,-715,-439,-384,-470,-720,-940,-620,-690,-653,-661,-590,-603,-528,-765,-685,-632,-597,-471,-737,-653,-629,-871,-451,-578,-577,-250,-661,-371,-413,-497,-427,-482,-473,-411,-700,-371,-370,-340,-270,-340,-370,-430,-350,-480,-180,-440,-330,-480,-530,-280,-390,-563,-340,-420,-340,-300,-400,-340,-230,-890,-310,-302,-384,-629,-300,-735,-36,-158,-333,-390,-57,-384,-603,-201,86,-291,-259,-325,-174,-324,-297,-211,-214,-278,-169,43,-452,-125,-505,-451,-531,-256,-256,-551,-163,-415,96,-238,-359,-146,-123,-161,-183,-155,-123,-120,-178,-164,30,-322,146,-55,-195,-215,-209,-183,-195,-218,-247,-208,-296,-206,-186,-206,-205,-119,-228,-204,-264,-228,-40,-205,-221,-171,-171,-185,-189,-227,-222,-276,-244,-301,-276,-334,-334,-261,-316,-139,-99,-121,-135,-124,-186,-158,-132,-166,-108,-136,-157,-162,-153,-140,-128,-131,-398,-148,-140,-164,-187,-377,-157,-198,-137,-187,-119,-150,-150,-170,-134,-112,-159,-137,-97,-39,-95,-55,-122,-71,-86,-86,-3,6,-1,4,20,29,8,40,78,65,-41,73,17,42,36,55,7,66,11,-40,83,-22,108,88,88,139,92,92,49,111,120,93,116,102,139,113,158,156,137,236,171,224,184,199,190,204,170,183,201,182,183,175,127,211,57,180,183,149,185,182,192,213,216,169,162,167,167,169,169,161,152,179,215,194,115,174,178,202,240,198,194,171,134,121,121,141,101,114,122,124,171,165,166,159,181,200,116,144,141,116,107,169,105,136,138,114,122,122,116,25,97,66,72,66,68,67,130,91,88,91,91,115,87,128,139,95,115,101,121,114,121,122,121,168,212,219,221,204,169,141,142,147,159,165,144,182,155,155,192,204,185,248,185,226,271,290,240,302,243,288,287,301,273,313,293,300,344,308,291,287,358,309,286,308,291,380,411,420,359,368,327,361,334,300,347,359,344,370,355,371,318,390,390,390,376,376,377,345,333,429,379,401,401,423,393,382,424,386,386,373,397,412,565,419,456,426,423,391,403,388,408,457,455,460,456,464,442,416,451,432,434,448,448,373,429,392,469,443,356,474,446,348,368,418,445,533,439,474,435,419,538,538,463,491,441,411,507,459,519,554,512,507,582,471,539,530,502,422,431,395,177,425,484,693,490,453,494,522,393,443,465,450,539,566,585,486,427,548,616,298,726,695,629,503,493,537,613,643,678,564,703,647,579,630,716,586,607,601,611,606,611,66,412,558,590,750,483,599,490,499,565,612,634,627,519,551,696,581,568,572,529,421,432,211,363,436,619,573,499,340,474,534,589,466,448,576,558,522,480,444,429,624,610,461,564,734,565,503,581,519,625,583,645,642,535,510,542,677,416,676,596,635,558,623,718,585,552,684,646,590,465,594,303,533,561,585,497,582,507,562,715,468,411,587,456,705,534,558,536,552,461,598,598,650,423,442,449,660,506,655,512,407,475,411,512,1036,641,572,700,577,637,534,461,701,631,575,444,592,684,593,677,512,644,660,542,768,515,579,538,526,833,637,529,535,561,736,635,600,520,695,608,608,590,290,939,618,551,757,698,717,529,644,613,759,745,736,611,732,782,682,756,857,739,840,862,724,727,752,732,703,849,795,902,874,971,638,877,751,904,971,661,711,754,516,961,689,1110,1062,726,1141,913,982,703,654,760,727,850,877,967,1185,945,834,764,1129,797,707,1008,971,826,857,984,869,795,875,1184,746,816,879,888,924,979,702,847,917,834,823,917,779,852,863,942,801,817,922,914,868,832,881,910,886,961,857,859,1086,838,921,945,839,877,803,928,885,940,856,849,955,955,846,871,872,917,931,865,900,915,963,917,950,898,902,867,843,939,902,911,909,949,867,932,891,932,887,925,928,883,946,977,914,959,926,923,950,1006,924,963,893,956,980,928,951,958,912,990,915,957,976,888,928,910,902,950,995,965,972,963,946,942,998,911,1043,1002,991,959,996,926,1002,961,983,997,959,988,1029,989,1000,944,979,1005,1012,1013,999,991,1059,961,981,1045,1047,1042,1146,1113,1051,1065,1065,985,1000,1066,1041,954,1090];
  const observations=[["order","quote stream","updates","optimum sum","always augment","scan augment","cached augment","cached scans","cached direct","scan entries","cached entries","cached reassignments"]];
  const timing=[["order","quote stream","method","round","ms"]];
  let checks=0;
  function verify(ok){if(!ok)throw new Error("matching certificate");checks++}
  function run(n,pattern,Q,method,audit){
    const N=n+1,C=new Int32Array(N*N),u=new Int32Array(N),v=new Int32Array(N),owner=new Int32Array(N),job=new Int32Array(N),floor=new Int32Array(N);
    let seed=7059;function next(m){seed=(Math.imul(1103515245,seed)+12345)>>>0;return Math.floor(seed*m/4294967296)}
    for(let i=1;i<=n;i++)for(let j=1;j<=n;j++){
      let d=0;for(let k=0;k<3;k++){
        let b=trace[6*(i-1)+k]-trace[6*(j-1)+3+k];d+=b*b
      }
      C[i*N+j]=d
    }
    const dist=new Int32Array(N),mark=new Uint8Array(N),prev=new Int32Array(N);
    let calls=0,scans=0,cache=0,entries=0,swaps=0;
    function augment(row){
      calls++;owner[0]=row;
      let j=0;dist.fill(1e9);mark.fill(0);
      do{
        mark[j]=1;let i=owner[j],delta=1e9,h=0;
        for(let k=1;k<=n;k++)if(!mark[k]){
          let w=C[i*N+k]-u[i]-v[k];entries++;
          if(w<dist[k]){dist[k]=w;prev[k]=j}
          if(dist[k]<delta){h=k;delta=dist[k]}
        }
        for(let k=0;k<=n;k++){
          if(mark[k]){u[owner[k]]+=delta;if(k)v[k]-=delta}
          else dist[k]-=delta
        }
        j=h
      }while(owner[j]);
      while(j){
        const p=prev[j],i=owner[p];
        if(job[i]!==j){floor[i]=-1000000000;swaps++}
        owner[j]=i;job[i]=j;j=p
      }
    }
    for(let i=1;i<=n;i++)augment(i);
    calls=entries=swaps=0;
    const opt=new Float64Array(Q),initial=job.slice();
    for(let q=0;q<Q;q++){
      const i=next(n)+1,j=pattern===0?initial[i]:pattern===1?next(n)+1:1+(i+next(5)+n-3)%n;
      let change=(next(2)?1:-1)*next(pattern===2?150000:251),h=job[i],pos=i*N+j;
      C[pos]+=change;let target=C[i*N+h]-v[h],proof=false;
      if(method&&j!==h){
        const a=C[pos]-v[j];if(method===2)floor[i]=Math.min(floor[i],a);
        proof=a>=u[i]
      }else if(method){
        if(target<=u[i])proof=true;
        else if(method===2&&target<=floor[i]){proof=true;cache++}
        else {
          scans++;let min=1e9;
          for(let k=1;k<=n;k++)if(k!==h){
            min=Math.min(min,C[i*N+k]-v[k]);entries++;
            if(min<target)break
          }
          if(min>=target){proof=true;if(method===2)floor[i]=min}
        }
      }
      if(proof)u[i]=target;
      else {owner[h]=0;augment(i)}
      let total=0;
      for(let l=1;l<=n;l++)total+=C[l*N+job[l]];
      opt[q]=total;
      if(audit){
        for(let l=1;l<=n;l++){
          let col=job[l];verify(owner[col]===l&&C[l*N+col]===u[l]+v[col]);
          for(let k=1;k<=n;k++)if(col!==k)verify(C[l*N+k]-v[k]>=Math.max(u[l],floor[l]))
        }
        if(n===8){
          // Independent subset recurrence for tiny panels.
          const a=new Float64Array(1<<n);a.fill(Infinity);a[0]=0;
          for(let mask=0;mask<(1<<n)-1;mask++){
            let row=1;for(let h=mask;h;h&=h-1)row++;
            for(let k=0;k<n;k++)if(!(mask>>k&1))a[mask|1<<k]=Math.min(a[mask|1<<k],a[mask]+C[row*N+k+1])
          }
          verify(a[(1<<n)-1]===total)
        }
      }
    }
    return {opt,calls,scans,cache,entries,swaps}
  }
  for(let n of [8,48,88])for(let s=0;s<3;s++){
    const Q=n===8?80:480,name=["initially held","uniform","local shocks"][s],raw=[];
    let truth=run(n,s,Q,2,true);
    for(let r=-1;r<3;r++)for(let i=0;i<3;i++){
      const m=(r+i+3)%3,t=clock(),a=run(n,s,Q,m,false),ms=clock()-t;
      if(r>=0)timing.push([n,name,["repair","scalar and row","cached alternative"][m],r+1,ms]);
      for(let q=0;q<Q;q++)verify(a.opt[q]===truth.opt[q]);
      raw[m]=a
    }
    let [a,b,c]=raw;observations.push([n,name,Q,truth.opt.reduce((x,y)=>x+y),a.calls,b.calls,c.calls,c.scans,c.cache,b.entries,c.entries,c.swaps])
  }
  return {observations,timing,checks}
}),
(function study24(){
  // LEW and DZIUBA1 are NIST measurements, see extraction script.
  const sources=[[-213,-564,-35,-15,141,115,-420,-360,203,-338,-431,194,-220,-513,154,-125,-559,92,-21,-579,-52,99,-543,-175,162,-457,-346,204,-300,-474,164,-107,-572,-8,83,-541,-224,180,-420,-374,201,-236,-531,83,27,-564,-112,131,-507,-254,199,-311,-495,143,-46,-579,-90,136,-472,-338,202,-287,-477,169,-124,-568,17,48,-568,-135,162,-430,-422,172,-74,-577,-13,92,-534,-243,194,-355,-465,156,-81,-578,-64,139,-449,-384,193,-198,-538,110,-44,-577,-6,66,-552,-164,161,-460,-344,205,-281,-504,134,-28,-576,-118,156,-437,-381,200,-220,-540,83,11,-568,-160,172,-414,-408,188,-125,-572,-32,139,-492,-321,205,-262,-504,142,-83,-574,0,48,-571,-106,137,-501,-266,190,-391,-406,194,-186,-553,83,-13,-577,-49,103,-515,-280,201,300,-506,131,-45,-578,-80,138,-462,-361,201,-211,-554,32,74,-533,-235,187,-372,-442,182,-147,-566,25,68,-535,-244,194,-351,-463,174,-125,-570,15,72,-550,-190,172,-424,-385,198,-218,-536,96],[-1320,-1071,-1227,-1470,-1124,-1275,-1257,-1121,-1272,-1254,-1137,-1284,-1182,-1128,-1115,-1055,-1203,-1373,-1130,-1105,-862,-1069,-1148,-1212,-1173,-1061,-1442,-1186,-1521,-1521,-1152,-1191,-1521,-1389,-1370,-1321,-1363,-1015,-1100,-1423,-1152,-1131,-1024,-1390,-1433,-1583,-1720,-1445,-1361,-1298,-1418,-1395,-1100,-1242,-1226,-992,-1012,-1103,-1010,-1042,-1170,-1033,-895,-972,-1023,-1047,-1030,-810,-820,-1003,-796,-766,-928,-848,-909,-1118,-965,-733,-862,-1045,-797,-761,-801,-354,-589,-655,-1288,-855,-741,-683,-761,-753,-850,-556,-543,-834,-934,-912,-745,-688,-561,-790,-898,-917,-879,-887,-909,-765,-709,-747,-908,-883,-806,-961,-485,-857,-876,-872,-740,-661,-500,-470,-570,-600,-1150,-650,-880,-740,-340,-720,-550,-610,-571,-793,-795,-796,-802,-754,-634,-766,-875,-968,-715,-439,-384,-470,-720,-940,-620,-690,-653,-661,-590,-603,-528,-765,-685,-632,-597,-471,-737,-653,-629,-871,-451,-578,-577,-250,-661,-371,-413,-497,-427,-482,-473,-411,-700,-371,-370,-340,-270,-340,-370,-430,-350,-480,-180,-440,-330,-480,-530,-280,-390,-563,-340,-420,-340,-300,-400,-340,-230,-890,-310,-302,-384,-629,-300,-735,-36,-158,-333,-390,-57,-384,-603,-201,86,-291,-259,-325,-174,-324,-297,-211,-214,-278,-169,43,-452,-125,-505,-451,-531,-256,-256,-551,-163,-415,96,-238,-359,-146,-123,-161,-183,-155,-123,-120,-178,-164,30,-322,146,-55,-195,-215,-209,-183,-195,-218,-247,-208,-296,-206,-186,-206,-205,-119,-228,-204,-264,-228,-40,-205,-221,-171,-171,-185,-189,-227,-222,-276,-244,-301,-276,-334,-334,-261,-316,-139,-99,-121,-135,-124,-186,-158,-132,-166,-108,-136,-157,-162,-153,-140,-128,-131,-398,-148,-140,-164,-187,-377,-157,-198,-137,-187,-119,-150,-150,-170,-134,-112,-159,-137,-97,-39,-95,-55,-122,-71,-86,-86,-3,6,-1,4,20,29,8,40,78,65,-41,73,17,42,36,55,7,66,11,-40,83,-22,108,88,88,139,92,92,49,111,120,93,116,102,139,113,158,156,137,236,171,224,184,199,190,204,170,183,201,182,183,175,127,211,57,180,183,149,185,182,192,213,216,169,162,167,167,169,169,161,152,179,215,194,115,174,178,202,240,198,194,171,134,121,121,141,101,114,122,124,171,165,166,159,181,200,116,144,141,116,107,169,105,136,138,114,122,122,116,25,97,66,72,66,68,67,130,91,88,91,91,115,87,128,139,95,115,101,121,114,121,122,121,168,212,219,221,204,169,141,142,147,159,165,144,182,155,155,192,204,185,248,185,226,271,290,240,302,243,288,287,301,273,313,293,300,344,308,291,287,358,309,286,308,291,380,411,420,359,368]];
  const week=[5,6,6,6,8,8,11,11,13,13,13,18,18,19,21,22,22,22,22,23,23,23,23,24,24,24,25,25,25,26,26,26,26,27,27,28,28,30,30,31,32,33,33,33,33,33,35,36,37,37,37,38,39,39,39,40,40,40,41,42,44,44,44,45,45,45,46,46,46,47,47,48,48,49,50,51,52,52,53,53,53,54,54,54,55,55,55,56,56,56,57,57,57,58,58,59,59,60,61,61,62,63,64,64,66,67,68,68,68,69,69,69,70,70,70,71,71,72,72,73,79,79,80,80,80,80,81,81,82,82,82,83,83,83,84,84,84,84,85,85,85,86,86,86,87,87,88,88,89,89,89,90,90,90,91,91,92,93,94,95,95,96,96,96,97,97,98,98,98,99,99,100,100,101,101,101,102,102,105,105,105,106,106,106,107,107,107,107,108,108,108,109,109,109,111,111,111,111,111,112,113,113,113,114,115,115,114,115,115,116,116,116,116,116,116,118,119,119,119,119,119,120,120,121,121,122,122,123,123,123,123,124,125,125,125,126,126,126,126,127,128,128,128,128,128,129,129,129,129,129,129,130,130,131,131,131,131,131,132,132,132,132,132,132,132,132,133,134,134,135,135,135,135,135,135,136,136,136,136,136,137,137,137,137,137,137,137,138,138,138,138,139,139,139,139,139,140,140,140,140,140,140,141,141,141,141,141,141,141,141,142,142,142,143,143,143,143,144,144,144,144,145,145,145,145,145,146,146,147,147,147,147,148,148,148,149,149,149,150,150,150,150,151,151,151,152,152,152,152,153,153,153,153,154,154,154,154,155,155,155,156,156,156,157,157,157,157,157,158,158,158,158,158,158,158,158,159,159,159,159,159,160,160,161,161,162,162,162,163,164,164,164,164,164,165,165,166,166,166,166,165,165,165,166,167,167,167,167,168,168,169,169,169,169,170,170,170,171,171,171,171,172,172,172,173,173,173,173,173,173,174,174,174,174,174,175,175,175,175,175,176,177,177,177,178,178,178,178,178,178,179,179,180,179,180,180,181,181,181,183,183,183,183,184,185,185,185,186,186,186,186,186,187,187,187,188,188,188,189,189,189,189,189,189,189,190,190,190,190,190,191,191,191,191,192,192,192,192,192,192,192,193,193,193,194,194,194,194,194,194,195,195,195,195,195,195,195,195,195,195,196,196,196,196,196,196,196,197,197,197,197,197,197,198,198,198,198,198,198,198,199,199,199,199,199,199,199,199,199,200,200,200,200,200,201,201,201,201,201,202,202,202,202,202,202,202,202,202,202,202,203,203,203,203,203,203,203,204,204,204,204,204,205,205,205,205,206,206,209,209,209,209,210,210,210,210,210,210,211,211,211,212,212,212,212,212,212,212,212,213,213,214,214,215,215,217,217,217,217,218,218,218,218,218,219,219,219,220,220,220,221,221,221,221,221,221,222,222,222,222,222,223,223,223,223,223,223,223,225,225,225,225,225,225,225,223,226,226,226,226,226,227,227,227,228,228,228,228,228,229,229,229,231,231,231,231,232,232,232,232,232,232,233,233,233,233,234,234,234,234,234,235,235,235,235,235,235,236,236,236,236,236,236,236,237,237,237,238,238,238,239,239,239,239,240,240,240,240,240,240,240,240,240,240,241,241,241,242,242,242,242,243,243,243,243,244,244,244,244,244,244,244,244,245,245,245,245,245,245,246,246,246,246,246,246,246,247,247,247,247,247,248,248,249,249,249,250,250,250,250,250,251,251,251,252,252,252,252,253,253,253,254,255,255,255,255,255,256,257,257,257,257,258,258,258,258,258,258,258,258,259,259,259,259,259,260,260,260,261,261,261,262,262,262,262,262,263,264,264,264,267,267,268,268,268,268,268,268,269,269,269,270,270,270,270,271,271,271,271,271,272,272,272,272,272,272,272,273,273,273,273,274,274,275,275,275,276,276,276,276,276,276,276,277,277,278,278,278,278,278,278,278,279,279,279,279,279,279,279,279,280,280,280,280,280,281,281,282,282,282,282,283,283,283,284,284,284,284,285,285,285,285,285,286,286,286,286,286,287,287,287,287,288,288,288,288,288,290,290,290,290,291,291,291,291,292,292,292,292,292,292,293,293,293,293,293,293,293,293,294,294,292,294,295,295,295,295,295,295,295,296,296,296,296,296,296,297,296,297,297,297,298,298,298,298,298,299,299,299,299,299,299,299,299,300,300,300,300,301,301,302,302,302,302,302,303,303,303,303,303,304,304,304,304,304,304,304,304,304,304];
  const observations=[["source","run length","edits","tree merges","block16 work","block1 work","path work","path merges","path evaluations","path writes","tree total","peak reserve"]];
  const timing=[["source","run length","method","round","ms"]];
  let checks=0;
  function assert(ok){if(!ok)throw new Error("reserve mismatch");checks++}
  function solve(panel,len,mode){
    const src=sources[panel],n=512,H=9,Q=len===0?week.length:4800,size=2*n;
    let seed=861;function pick(k){seed=(Math.imul(1664525,seed)+1013904223)>>>0;return Math.floor(seed*k/4294967296)}
    const a=new Float64Array(size),b=new Float64Array(size),c=new Float64Array(size),out=new Float64Array(Q);
    for(let i=0;i<n;i++){a[n+i]=i%32===0?2:1;b[n+i]=src[i%src.length]%73}
    let merges=0,evals=0,writes=0;
    function join(i){
      const l=i*2,r=l+1;merges++;
      a[i]=a[l]*a[r];b[i]=b[l]+a[l]*b[r];c[i]=Math.max(c[l],b[l]+a[l]*c[r])
    }
    if(mode>=0)for(let i=n-1;i;i--)join(i);
    merges=0;
    const A=new Float64Array(H+1),B=new Float64Array(H+1),C=new Float64Array(H+1),right=new Float64Array(H+1);
    A[H]=1;
    let last=-1,start=0,expected=0;
    const k=mode===1?4:0;
    for(let q=0;q<Q;q++){
      if(q%len===0)start=pick(n);
      const x=len===0?week[q]:(start+pick(len===1?1:4))%n,leaf=n+x;
      if(mode>0&&((x>>k)!==(last>>k))){
        const h=last<0?H:32-Math.clz32(x^last);
        if(last>=0){
          const stop=mode!==2?H:h-1;
          for(let j=k+1;j<=stop;j++){join((last+n)>>j);writes++}
          expected+=stop-k
        }
        const top=mode!==2?H:h;expected+=top-k;
        for(let j=top-1;j>=k;j--){
          const p=leaf>>j,s=p^1;
          if(p&1){
            A[j]=A[j+1]*a[s];B[j]=A[j+1]*b[s]+B[j+1];C[j]=Math.max(C[j+1],A[j+1]*c[s]+B[j+1]);right[j]=right[j+1];merges++
          }else{
            A[j]=A[j+1];B[j]=B[j+1];C[j]=C[j+1];right[j]=Math.max(c[s],a[s]*right[j+1]+b[s]);evals++
          }
        }
      }
      last=x;b[leaf]=src[len===0?q%src.length:pick(src.length)]%73;a[leaf]=x%32===0&&pick(3)>0?2:1;
      if(mode===-1){
        let z=0;for(let j=size-1;j>=n;j--)z=Math.max(0,z*a[j]+b[j]);out[q]=z
      }else if(mode===0){
        for(let j=leaf>>1;j;j>>=1)join(j);out[q]=Math.max(c[1],b[1])
      }else{
        let p=leaf;for(let j=0;j<k;j++){p>>=1;join(p)}
        out[q]=Math.max(C[k],A[k]*Math.max(c[p],a[p]*right[k]+b[p])+B[k]);evals+=2
      }
    }
    if(mode>0&&expected+(k+2)*Q!==merges+evals)throw new Error("path count");
    return {out,merges,evals,writes,work:merges+evals}
  }
  for(let panel=0;panel<2;panel++)for(let len of [1,8,64,0]){
    let name=["Lew","Dziuba"][panel],cluster=len||"week order",ref=solve(panel,len,-1).out,raw=[];
    for(let r=-1;r<4;r++)for(let j=0;j<4;j++){
      let m=(r+j+4)%4,t=clock(),z=solve(panel,len,m),ms=clock()-t;
      if(r>=0)timing.push([name,cluster,["tree","block16","shared path","block1"][m],r+1,ms]);
      raw[m]=z;for(let q=0;q<ref.length;q++)assert(ref[q]===z.out[q])
    }
    let [a,b,c]=raw;
    observations.push([name,cluster,ref.length,a.merges,b.work,raw[3].work,c.work,c.merges,c.evals,c.writes,a.out.reduce((x,y)=>x+y),Math.max(...ref)])
  }
  return {observations,timing,checks}
}),
(function study25(){
  // NIST measurements supply variation only. All operational choices are simulated.
  const traces=[[-213,-564,-35,-15,141,115,-420,-360,203,-338,-431,194,-220,-513,154,-125,-559,92,-21,-579,-52,99,-543,-175,162,-457,-346,204,-300,-474,164,-107,-572,-8,83,-541,-224,180,-420,-374,201,-236,-531,83,27,-564,-112,131,-507,-254,199,-311,-495,143,-46,-579,-90,136,-472,-338,202,-287,-477,169,-124,-568,17,48,-568,-135,162,-430,-422,172,-74,-577,-13,92,-534,-243,194,-355,-465,156,-81,-578,-64,139,-449,-384,193,-198,-538,110,-44,-577,-6,66,-552,-164,161,-460,-344,205,-281,-504,134,-28,-576,-118,156,-437,-381,200,-220,-540,83,11,-568,-160,172,-414,-408,188,-125,-572,-32,139,-492,-321,205,-262,-504,142,-83,-574,0,48,-571,-106,137,-501,-266,190,-391,-406,194,-186,-553,83,-13,-577,-49,103,-515,-280,201,300,-506,131,-45,-578,-80,138,-462,-361,201,-211,-554,32,74,-533,-235,187,-372,-442,182,-147,-566,25,68,-535,-244,194,-351,-463,174,-125,-570,15,72,-550,-190,172,-424,-385,198,-218,-536,96],[-1320,-1071,-1227,-1470,-1124,-1275,-1257,-1121,-1272,-1254,-1137,-1284,-1182,-1128,-1115,-1055,-1203,-1373,-1130,-1105,-862,-1069,-1148,-1212,-1173,-1061,-1442,-1186,-1521,-1521,-1152,-1191,-1521,-1389,-1370,-1321,-1363,-1015,-1100,-1423,-1152,-1131,-1024,-1390,-1433,-1583,-1720,-1445,-1361,-1298,-1418,-1395,-1100,-1242,-1226,-992,-1012,-1103,-1010,-1042,-1170,-1033,-895,-972,-1023,-1047,-1030,-810,-820,-1003,-796,-766,-928,-848,-909,-1118,-965,-733,-862,-1045,-797,-761,-801,-354,-589,-655,-1288,-855,-741,-683,-761,-753,-850,-556,-543,-834,-934,-912,-745,-688,-561,-790,-898,-917,-879,-887,-909,-765,-709,-747,-908,-883,-806,-961,-485,-857,-876,-872,-740,-661,-500,-470,-570,-600,-1150,-650,-880,-740,-340,-720,-550,-610,-571,-793,-795,-796,-802,-754,-634,-766,-875,-968,-715,-439,-384,-470,-720,-940,-620,-690,-653,-661,-590,-603,-528,-765,-685,-632,-597,-471,-737,-653,-629,-871,-451,-578,-577,-250,-661,-371,-413,-497,-427,-482,-473,-411,-700,-371,-370,-340,-270,-340,-370,-430,-350,-480,-180,-440,-330,-480,-530,-280,-390,-563,-340,-420,-340,-300,-400,-340]];
  const observations=[["source","shocks","budget","candidates","valid","early steps","total steps","suffix steps","total rejects","extra rejects","local gain","global gain","changes","later breaches","later strict gains","stress breaches"]];
  const timing=[["source","shocks","method","round","ms"]];
  const T=40,J=16,B=24;
  let checks=0;
  function check(x){if(!x)throw new Error("screen or portfolio");checks++}
  function solve(panel,late,mode){
    const v=traces[panel],catalog=[],bases=[];
    for(let c=13;c<=21;c++)for(let k=1;k<=4;k++)for(let r=1;r<=5;r++)for(let e=0;e<=3;e++){
      catalog.push({c,k,r,e,K:6*k,price:c+k+r+e})
    }
    for(let j=0;j<J;j++)bases.push(catalog.find(d=>d.c===15+j%5&&d.k===1+(j*3)%3+((j>>2)%2)&&d.r===1+(j>>1)%4&&d.e===(j*3)%4));
    function scenes(offset,stress=0){
      let block=[];
      for(let p=0;p<3;p++){
        const dem=[],hit=[];
        for(let t=0;t<T;t++){
          const y=v[offset+t],last=v[Math.max(0,offset+t-1)];
          const load=panel?Math.min(9,Math.floor(Math.abs(y-last)/32)):Math.min(9,Math.max(0,Math.floor((y+600)/85)));
          dem.push(9+load+2*p+stress);
          hit.push(+(t>=7+p&&t<=9+p)*4+ +(t>=(late?37:23)-p&&t<=(late?39:25)-p)*(5+p))
        }
        let bounds=[];
        if(mode>0)for(let e=0;e<4;e++){
          let A=0,S=0;const cuts=[];
          for(let t=T-1;t>=0;t--){
            A+=dem[t];S+=Math.max(0,hit[t]-e);
            if(t===0||(mode===2&&hit[t]>0))cuts.push([A,S,T-t])
          }
          bounds.push(cuts.reverse())
        }
        block.push({dem,hit,bounds})
      }
      return block
    }
    let calls=0,rejects=0,extra=0,valid=[],candidates=0;
    function test(d,z,b){
      let D=5,Q=0,X=d.K/2,low=X,spent=0,loss=0;
      if(mode>0&&b){
        for(let [A,S,n] of z.bounds[d.e]){
          const initial=n===T,need=Math.max(0,(initial?5:0)+S-b.D);
          if(need>b.spent||need>d.r*n||A-b.Q+b.X-(initial?X:d.K)+need>d.c*n-S){
            if(initial)rejects++;else extra++;return null
          }
        }
      }
      for(let t=0;t<T;t++){
        calls++;
        const hit=Math.max(0,z.hit[t]-d.e);
        D+=hit;
        let rate=Math.max(0,d.c-hit-Math.floor(D/5)),repair=Math.min(rate,d.r,D);
        D-=repair;spent+=repair;
        let balance=rate-repair-z.dem[t]-Q;
        Q=Math.max(0,-balance-X);X=Math.max(0,Math.min(d.K,X+balance));
        low=Math.min(low,X);loss+=Q;
        if(mode>=0&&b&&(low<b.low||spent>b.spent||loss>b.loss))return null
      }
      if(b&&(D>b.D||Q>b.Q||X<b.X||low<b.low||spent>b.spent||loss>b.loss))return null;
      return {D,Q,X,low,spent,loss}
    }
    const scenes0=scenes(0),rows=[];
    for(const a of bases){
      const old=scenes0.map(z=>test(a,z,null)),row=[];
      for(let i=0;i<catalog.length;i++){
        const d=catalog[i];if(d.K<a.K||d.price>a.price)continue;
        candidates++;let gain=0,ok=true;
        for(let p=0;p<3;p++){
          let r=test(d,scenes0[p],old[p]);if(!r){ok=false;break}
          gain+=old[p].loss-r.loss
        }
        if(ok){
          let cost=Math.abs(a.c-d.c)+Math.abs(a.k-d.k)+Math.abs(a.r-d.r)+Math.abs(a.e-d.e);
          valid.push(i,rows.length,gain);
          if(!row[cost]||gain>row[cost].gain)row[cost]={gain,d,cost}
        }
      }
      rows.push(row.filter(Boolean))
    }
    function plan(limit){
      let value=new Int32Array(B+1),path=[];
      for(let row of rows){
        const v=value.slice(),chosen=[];
        for(let opt of row)if(opt.cost<=limit)for(let l=opt.cost;l<=B;l++){
          let g=value[l-opt.cost]+opt.gain;
          if(g>v[l]){v[l]=g;chosen[l]=opt}
        }
        path.push(chosen);value=v
      }
      return {value,path}
    }
    const local=plan(2),whole=plan(B),budgets=[4,12,B],future=scenes(80),stress=scenes(80,4);
    const steps=calls,rej=rejects,more=extra,results=[];
    for(let l of budgets){
      let rem=l,breaches=0,bad=0,changed=0,won=0,got=0;
      for(let j=J-1;j>=0;j--){
        let choice=whole.path[j][rem];if(!choice)continue;
        changed++;rem-=choice.cost;got+=choice.gain;
        let g=0,fail=false;
        for(let z of future){
          const b=test(bases[j],z,null),d=test(choice.d,z,b);
          if(!d){fail=true;break}g+=b.loss-d.loss
        }
        if(fail)bad++;else if(g>0)won++;
        for(let z of stress){
          const b=test(bases[j],z,null);
          if(!test(choice.d,z,b)){breaches++;break}
        }
      }
      if(got!==whole.value[l]||rem<0)throw new Error("reconstruction");
      results.push([l,local.value[l],whole.value[l],changed,bad,won,breaches])
    }
    if(mode===-1){
      // Independent exact-cost state map without discarding unused capacity.
      let costs=new Map([[0,0]]);
      for(const row of rows){
        let next=new Map();
        for(const [used,g] of costs)for(const d of row){
          let x=used+d.cost;if(x<=B)next.set(x,Math.max(next.get(x)||0,g+d.gain))
        }
        costs=next
      }
      for(let l=0;l<=B;l++)check(Math.max(...[...costs].filter(t=>t[0]<=l).map(t=>t[1]))===whole.value[l])
    }
    return {valid,candidates,steps,rej,more,results}
  }
  for(let panel=0;panel<2;panel++)for(let late=0;late<2;late++){
    const name=["Lew","Dziuba"][panel],when=late?"late":"middle",truth=solve(panel,late,-1),raw=[];
    for(let r=-1;r<6;r++)for(let j=0;j<3;j++){
      const m=(j+r+3)%3,t=clock(),z=solve(panel,late,m),ms=clock()-t;
      if(r>=0)timing.push([name,when,["early stop","total","suffix"][m],r+1,ms]);
      check(z.valid.length===truth.valid.length);
      for(let i=0;i<z.valid.length;i++)check(z.valid[i]===truth.valid[i]);
      for(let i=0;i<3;i++)for(let k=0;k<7;k++)check(z.results[i][k]===truth.results[i][k]);
      raw[m]=z
    }
    let [a,b,c]=raw;
    for(let row of c.results)observations.push([name,when,row[0],c.candidates,c.valid.length/3,a.steps,b.steps,c.steps,b.rej,c.more,...row.slice(1)])
  }
  return {observations,timing,checks}
})
];
