# P8 service contracts, part 2

Use the same six-block decision contract. V is the integer indicator of any failed hard condition. Each task now includes site in 0..2. The same three installations recur across campaigns. Workload parameters and artifacts are new each time.

## D11 appointment administration

Request [preferred,tolerance,burden_limit,daily], with four preferred appointment slots and four corresponding tolerances. Option [slots,reminders] with four entries each. For each eligible booking i define burden_i=abs(slots[i]−preferred[i]); missed_i=int(burden_i>tolerance[i]+reminders[i]). L=sum(missed). Require distinct offered slots 0..11, sum(reminders)<=daily, every burden<=burden_limit and in each fixed pair of bookings (0,1) and (2,3) at most one predicted miss. Reminders are bits. All four bookings retain offered appointments. Report sum(L)/24 missed per eligible booking.

## D12 shipment handoff

Request [ready,leg0,leg1,deadline,reserve]. Option [pickup,connection,transfer,spares]. Each fixed assignment follows two legs and a timed handoff. Arrival=connection+leg1. Require pickup>=ready, pickup+leg0+transfer<=connection, arrival<=deadline and spares>=reserve. L=arrival−ready. Report sum(L)/6 minutes per completed route. No reassignment.

## D13 dispatch

Request [east,west,line,capacity0,capacity1,reserve]. Option [export,price0,price1,ramp]. The east station covers its local load and exports to the west with a fixed one-unit loss if exporting. g0=east+export+int(export>0); g1=west−export. L=g0*price0+g1*price1+ramp*export*export. Require 0<=export<=line, 0<=g0<=capacity0, 0<=g1<=capacity1 and capacity0+capacity1−g0−g1>=reserve. Report sum(L)/sum(east+west) cents per served MWh.

## D14 computing facility

Request [work,deadline,temp_limit,quality_floor], work array length 3. Option [placement,speed,power,cooling,quality], placement has three rack indices 0 or 1, speed and power are length two. Each rack time t[j]=C(sum(assigned work),speed[j]). L=sum(t[j]*power[j])+cooling*max(t) Wh. Each rack's simulated temperature is 20+2*t[j]−cooling. Require both temperatures<=temp_limit, max(t)<=deadline and quality>=quality_floor. All three jobs complete. Report sum(L)/18000 facility kWh per job.

## D15 isolated battery accounting

Request [initial,required,capacity,wear_limit]. Option [charge,charge_pct,loss,wear]. One charge window stores floor(charge*charge_pct/100), then discharge removes required+loss. Require peak<=capacity, final>=initial and wear*(charge+required)<=wear_limit. L=charge kWh. Report realized aggregate round-trip efficiency 100*sum(required)/sum(L) percent. Fixed delivery means minimizing charge maximizes efficiency. This profile is omitted from transfer claims.

## D16 wafer fabrication

Request [accepted,max_wip,energy_cap,open_until]. Option [rejects,batch,setup,cycle,energy]. Run accepted+rejects wafers in batches of capacity batch. L=setup+C(accepted+rejects,batch)*cycle minutes. Require accepted*10>=9*(accepted+rejects), batch<=max_wip, L<=open_until and energy*(accepted+rejects)<=energy_cap. Report sum(L)/(60*sum(accepted)) hours per good wafer.

## D17 job shop

Request [duration,due,class_id,close,energy_limit], three length-4 arrays then two limits. Option [order,machine,setup,scrap], a permutation of jobs, array of four machine indices, setup duration and rejected-part allowance used. Both machines start idle at time 0. Dispatch in order. For job i assigned j=machine[i], add setup to that machine's clock if its previous job had a different class (no setup for the first job). Then add duration[i]+j. L=sum(max(0,finish[i]−due[i])). Require max(machine clocks)<=close, clock[0]+2*clock[1]<=energy_limit, scrap<=1. Four accepted jobs served. Report sum(L)/24 late minutes per accepted part.

## D18 closed supplies

Request [crew,per_person,initial,reserve,purity,energy_limit]. Option [supply,recovered,quality,energy]. One simulated day. Require initial+supply+recovered−crew*per_person>=reserve, quality>=purity, recovered*energy<=energy_limit. L=supply decagrams. Report sum(L)/(100*sum(crew)) kg per crew member per day.

## D19 maintenance staffing

Request [arrivals,required,departures,shift], three length-3 arrays then a limit. Option [order,crews,inspection]. Assign each fixed job in order to the first available crew (lower index breaks ties). Start at max(crew clock,arrival), add required[i]+inspection. L=sum(max(0,finish[i]−departures[i])). Require 1<=crews<=2, inspection>=1 and every crew clock<=shift. No missing jobs. Report sum(L)/18 minutes per flight.

## D20 passenger transport

Request [riders,available,priority_limit,spill_limit,emissions], two cohorts riders, available is their arrival time array. Option [first,gap,seats,grams]. Serve cohort 0 (priority) first, then cohort 1 on departures at first and first+gap. Both cohorts wait from their arrival until boarding. First boards up to seats people from cohort 0. Second serves its overflow and all of cohort 1. Let extra=max(0,riders[0]−seats). L=riders[0]*(first−available[0])+extra*gap+riders[1]*(first+gap−available[1]). Require first>=available[0], first+gap>=available[1], extra<=spill_limit, extra+riders[1]<=seats, first+int(extra>0)*gap−available[0]<=priority_limit and 2*grams<=emissions. Report sum(L)/sum(all riders) passenger-weighted minutes per trip.
