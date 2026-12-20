# P8 native service contracts, part 1

Each task has 6 independent blocks with a request list and an indexed options list. Six control bits, numbered 0 to 5 from the least significant bit. Select local index sum(((action >> p) & 1) << j for j,p in enumerate(block["pins"])). Each block yields [L,V], V = int(any hard condition fails), L is a nonnegative integral loss. A complete setting has all six V equal to 0. Minimize the sum of L over complete settings. All indices are zero-based. C(x,y) = ceil(x/y) for positive y. Durations use half-open intervals. All comparisons include equality unless stated otherwise. All units and conversions below are exact.

## D01 engineering patch

Request [cap,offset,k,saved]. Option [limit,add,keep]. Each block changes one benign software module. The generated replacement exports quote(q)=min(limit,max(0,(q+add)//12)) and recover(x)=x if keep==1 else 0. The specification uses cap and offset in place of limit and add. Test 24 consecutive inputs q=12*k through 12*k+23. L counts mismatches. Hard conditions are L<=12, quote(0)==0, quote(12*(cap+1))==cap and recover(saved)==saved. The author compiles only its bounded generated source templates and emits the working patch, saved fixture and tests. Hidden requirements accepted = 144 − sum(L). A full-acceptance setting exists in each task. No arbitrary submitted code executes.

## D02 synthetic compute service

Request [demand,quality_floor,energy_limit,latency_limit]. Option [workers,batch,ms,startup,quality,power]. All demand requests arrive together. One wave handles workers*batch requests. L=startup+ms*C(C(99*demand,100),workers*batch), the nearest-rank p99 first-token time. Hard conditions are quality>=quality_floor, workers*power*ms*C(demand,workers*batch)<=energy_limit*demand and L<=latency_limit. Report mean class p99, sum(L)/6 ms. Each block is one service class.

## D03 microgrid

Request [demand,reserve,voltage_floor]. Demand is in MWh over a one-hour window. Option [local,capacity,import_limit,local_price,import_price,drop]. Import = demand-local. L=local*local_price+import*import_price cents. Hard conditions are 0<=local<=capacity, 0<=import<=import_limit, capacity-local>=reserve and 1000-drop*import>=voltage_floor. Base generation and imports supply the complete demand. Report sum(L)/sum(demand) cents per MWh.

## D04 water pumping

Request [initial,d0,d1,minimum,pressure_floor,capacity]. Option [p0,p1,rate0,rate1]. Start with initial cubic metres. At t=0,1 compute available=stored+pt, deliver dt, next stored=available-dt and pressure=2*available-dt. Hard conditions are both stored values between 0 and capacity, both pressures>=pressure_floor and final stored>=minimum. L=p0*rate0+p1*rate1 Wh. Report sum(L)/sum(d0+d1) kWh per 1,000 compliant cubic metres.

## D05 reservoir release

Request [initial,in0,in1,target,tail,flow,cap]. Option [first,evaporation,fee0,fee1]. Second release=target-first. At each of two seasons add corresponding inflow, subtract release and evaporation. Releases must each be >=flow. Both new storage levels must lie in [0,cap] and final level>=tail. L=first*fee0+(target-first)*fee1 cents. Report sum(L)/sum(target) cents per cubic metre released.

## D06 materials catalog

Request [strength,durability,budget,supply]. Each option is one qualified catalog entry [binder,recycled,additive]. All entries make 1 cubic metre. L=9*binder+2*recycled+5*additive. Hard conditions are 2*binder+recycled+3*additive>=strength, binder+2*recycled+additive>=durability, 4*binder+recycled+5*additive<=budget and binder<=supply. Report sum(L)/60 kg CO2e per cubic metre, as L is in tenths of a kg. These are fictional catalog ratings.

## D07 administrative appointment queue

Request [arrivals,durations,staff_end,wait_limit], arrays length 3. Option [order,start] with a permutation of the three jobs. One clerk begins at start. For each job in order set begin=max(available,arrival), wait=begin-arrival, available=begin+duration. L=sum of the three waits. Every wait<=wait_limit and final available<=staff_end. Report sum(L)/1080 hours per completed episode (18 episodes, minutes divided by 60).

## D08 simulated regional coverage

Request [class_id,calls,base,limit,overtime_cap], class_id is block index mod 2. Option [crews,cycle,position,shift]. The fixed synthetic district workload begins together. Tail response L=base+position+(C(calls,crews)-1)*cycle minutes. All calls served by assigning waves of available crews. Require crews>=1, L<=limit and crews*max(0,L+cycle-shift)<=overtime_cap. Report class-specific mean district tails (sum within each class /3) and overall mean tail sum(L)/6. Class constraints apply to each district individually.

## D09 fictional aggregate report queue

Request [release,due,late,window,staff], arrays of 4 for release,due,late, exactly two late=1 and two late=0. Option [order,minutes] with a permutation of all four. Starting at time 0, completion=max(clock,release[i])+minutes per report. Each late report earns lead=max(0,due[i]-completion) minutes. L=2*window−sum(lead). A flag is issued only for late=1. Require all four reviews finished by staff, and each of the two late reports flagged with lead>=1. False alerts fixed at zero by complete administrative verification. Report mean lead (sum(2*window)−sum(L))/12 minutes per delayed report. No real health data or clinical application.

## D10 coded inventory

Request [item,initial,d0,d1,minimum,capacity,waste_cap]. Option [code,delivery0,delivery1,holding]. Stock after day 0 = initial+delivery0-d0. Stock after day 1 = previous+delivery1-d1. Require code==item, both stocks in [minimum,capacity], and final stock−minimum<=waste_cap. No emergency fulfillment. L=holding*(max(0,stock0)+max(0,stock1)) cents. Report sum(L)/12 cents per completed order (two per block).
