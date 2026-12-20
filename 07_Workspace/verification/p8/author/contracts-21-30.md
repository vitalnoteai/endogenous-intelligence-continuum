# P8 service contracts, part 3

Use the same six-block decision contract. Every reading uses nonnegative integer loss and V = int(any failed hard condition).

## D21 freight timetable

Request [ready,run,due,gap,yard], three length-3 arrays, then separation and maximum staging backlog in trains. Option [departure] where departure is a length-3 array. Finish_i=departure[i]+run[i]. L=sum(max(0,finish_i−due[i])). Require departures>=respective ready times. On the single shared track, sorting by departure, each next departure must be at least previous finish+gap. For each integer t, count staged trains ready[i]<=t<departure[i]; maximum count<=yard. Report sum(L)/18 late minutes per delivery.

## D22 port

Request [arrival,boxes,turn_limit,truck_limit,fuel_cap]. Option [berth,cranes,cycle,trucks,fuel]. Each batch of up to cranes boxes takes cycle minutes. Finish=berth+C(boxes,cranes)*cycle. Each box i=0..boxes−1 leaves the port at berth+(1+i//cranes)*cycle+trucks. L=sum(box departure−arrival). Require berth>=arrival, 1<=cranes<=4, finish−arrival<=turn_limit, trucks<=truck_limit, fuel*cranes*(finish−berth)<=fuel_cap. Report sum(L)/(60*sum(boxes)) hours per completed container.

## D23 landed supply

Request [initial,d0,d1,reserve,due]. Option [quantity,ship,lead,price,tariff]. Satisfy d0 from initial stock. One order arrives at ship+lead, then d1 is due. Require initial−d0>=reserve, initial−d0+quantity−d1>=reserve, ship+lead<=due. L=quantity*price+tariff+C(quantity,5)*lead cents, including transport. Report sum(L)/sum(d0+d1) cents per delivered unit.

## D24 wastewater

Request [volume,load,discharge_limit,storage,cap,recovery_cap]. Option [air,rate,buffer,recovery]. Entire volume must be processed. Effluent rating=max(0,load−2*air−buffer). L=air*rate Wh. Require effluent<=discharge_limit, storage+buffer<=cap and recovery*buffer<=recovery_cap. Report sum(L)/(1000*sum(volume)) aeration kWh per cubic metre.

## D25 seasonal allocation

Request [base,price,water_cap,quality_floor,initial,soil_floor]. Option [water,cover,expense]. Harvest=base+min(water,8)*2+cover. Quality=10+cover−max(0,water−8). Runoff=max(0,water−cover−5). Final soil=initial+cover−water//2. Return=harvest*price−expense cents. L=2000−return. Require water<=water_cap, quality>=quality_floor, runoff<=2 and final soil>=soil_floor. Report (12000−sum(L))/6 cents per hectare, one hectare per block.

## D26 spatial boundary forecast

Request [older,recent,actual,metres], three arrays of 8 positive integers. Each archived synthetic binary map has eight columns, with active cells from row 0 through height−1 at that column. The fourth value converts raster cells to metres. Option [trend,bias,radius], radii length 8. For a fixed one-step lead, predict h[i]=recent[i]+trend*(recent[i]−older[i])+bias. The 75% interval in each column is [h[i]−radius[i], h[i]+radius[i]]. Actual is withheld until assessor evaluation and cannot enter prediction. L=metres*sum(abs(h[i]−actual[i])). All 8 point and interval predictions mandatory, every h positive, every radius in 0..3, total radius<=18, and exactly six of eight observed edges inside the reported intervals, including boundaries. Report sum(L)/48 metres of mean absolute boundary displacement on the 48 fixed transects. This calibration target is empirical on the simulated transects. Landscapes are generated independently. No real maps.

## D27 community restoration

Request [residents,repair,access,stock,reserve,fairness], first two arrays length 3. Option [order,kits,mobilize]. One mobile crew processes each site in order. Start at mobilize, processing time=max(1,repair[i]−kits[i]); no idle gaps. L=sum(residents[i]*finish[i]). Require max(finish)<=access, stock−sum(kits)>=reserve, max(finish)−min(finish)<=fairness. Report sum(L) resident-hours, clocks in whole hours.

## D28 capacity and caching

Request [class_id,packets,tail_cap,jitter_cap,reserve,energy_cap], class_id=block index mod 2. Option [bandwidth,cache,base,energy]. A fixed stream of packets is served with cache hits first at base ms. Remaining packet of rank i starting at 1 takes base+C(i,bandwidth) ms. L=base+C(max(0,C(99*packets,100)−cache),bandwidth) ms. Require capacity 10−bandwidth>=reserve, all packets sent without loss, 1<=cache<=packets, C(packets−cache,bandwidth)<=jitter_cap, L<=tail_cap and bandwidth*energy+cache<=energy_cap. No packet rejection in this model. Report class-specific means of three district p99s, and sum(L)/6 ms.

## D29 benign support

Request [routine,unknown,workload,review_cap]. Option [templates,minutes,escalate,staff]. Template count identifies how many routine tickets use a verified shortcut taking 1 minute instead of minutes. L=templates+(routine−templates)*minutes+2*escalate. Require 0<=templates<=routine, escalate==unknown, L<=review_cap and staff*workload>=L. All routine work and all required escalations must be completed. Unknowns are never auto-closed. Report sum(L)/sum(routine) reviewer minutes per correctly closed routine ticket, including escalation overhead.

## D30 fictional settlement

Request [due,receipts,initial,reserve,cutoff], due and receipts arrays length 3 in simulated cents. Option [order,advance,rate]. At each of three instants post receipts[t] then pay due[order[t]], starting with initial+advance. Require each resulting balance>=reserve, each bill paid once, final balance−advance>=reserve and the index-0 urgent item settled at or before cutoff (0-based). L=advance*rate where rate is in basis points. Report sum(L)/sum(all due) basis points of simulated liquidity cost on settled obligations.
