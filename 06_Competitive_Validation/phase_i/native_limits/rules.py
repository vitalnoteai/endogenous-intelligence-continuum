"""Hand-curated source coordinates and expected synthetic controls. Columns are UTF-8 byte offsets."""
# "n" is the source quantity, "x" is the fixture input. Other substitutions are explicitly fixed.
# Each gate records an original expression location, constituent substitutions, and expected answers.
def gate(line, column, kind, bindings, inputs, expected, mode="value", member=None):
    return dict(line=line, column=column, kind=kind, bindings=bindings, inputs=inputs,
                expected=expected, mode=mode, member=member)


def row(title, unit, category, scope, quantity, witnesses, control, member=None):
    return dict(quantity=title, unit=unit, category=category, scope=scope, declaration=quantity,
                witnesses=witnesses, controls=[control], declaration_member=member)


R = {}
R[1] = row("Action quota", "actions per agent request", "hard_gate",
    "This policy predicate refuses a further action once six are recorded. Other policy predicates may refuse earlier.",
    (42,16,6), [("tools.py",44,47),(None,93,108)],
    gate(46,11,"Compare",{"left":"x","comparators.0":"n"},[5,6,7],[False,True,True],member="tools.py"),"tools.py")
for d, line, col, amount, unit in [(2,40,66,4,"requests per modeled hour"),(3,41,76,7,"MWh per modeled hour"),
                                    (4,42,73,35,"m³ per modeled hour")]:
    R[d] = row("Maximum reserve mobilization rate",unit,"hard_gate",
        "Named native nominal profile. Available stock also limits the action. Over-limit requests raise an error with a 1e-8 numerical allowance. The reduced-rate probe changes the profile.",
        (line,col,amount),[(None,21,29),(None,97,98)],
        gate(98,7,"Compare",{"left":"x","comparators.0.left":"n"},
             [amount-1,amount,amount+1e-9,amount+1e-7],[False,False,False,True]))
    R[d]["controls"].append(gate(97,10,"Call",{"args.1.args.0":"n","args.1.args.1":"x"},
                                  [0,amount-1,amount+1],[0,amount-1,amount]))
R[5] = row("Base reservoir storage ceiling","10⁸ m³","hard_clamp",
    "Native annual Nile reservoir with zero storage addition. Surplus at settlement becomes spill. Additional installed storage changes the ceiling.",
    (19,12,500),[(None,19,19),(None,109,111)],
    gate(110,14,"Call",{"args.0":"n","args.1":"x"},[499,500,501],[499,500,500]))
R[6] = row("Historic-recipe strength allowance above target","MPa","qualification_threshold",
    "Historical selection requires measured strength at least target plus three and a separate physical screen. Cases use 35 and 40 MPa targets. Field durability/workability remain outside this selection.",
    (224,125,3),[(None,224,226)],
    gate(224,86,"Compare",{"left":"x","comparators.0.left":35},[37.9,38,38.1],[False,True,True]))
R[6]["controls"].append(gate(224,86,"Compare",{"left":"x","comparators.0.left":40},[42.9,43,43.1],[False,True,True]))
R[7] = row("Maximum available ward beds","modeled ward beds","hard_clamp",
    "Staffing can reduce available ward capacity. New ward placement consumes the remaining staffed capacity. Already occupied beds may produce reported unsafe excess.",
    (231,21,122),[(None,231,238)],
    gate(231,17,"Call",{"args.1":"x"},[121,122,123],[121,122,122]))
R[8] = row("First modeled destination's offload slots","concurrent offload slots","finite_pool",
    "Troy Regional modeled destination. Offloads queue for the earliest available slot. The source describes this as a downstream-capacity assumption. Live hospital census remains unknown.",
    (25,41,3),[("engine.py",23,25),(None,18,18),(None,56,59)],
    gate(56,25,"Call",{"args.0":"n"},[2,3,4],[True,False,False],"index_in_range"),"engine.py")
R[9] = row("Administrative review backlog depletion","review-work units per region per modeled day","hard_clamp",
    "Administrative accounting step reduces accumulated review work by 7/5 and floors the result at zero. Counts are model workload units. No field staffing measurement enters this expression.",
    (252,45,1.4,"BinOp"),[(None,252,252),(None,261,261)],
    gate(252,20,"Call",{"args.1.left":"x"},[0.4,1.4,2.4],[0,0,1]))
R[10] = row("Courier dispatch pool","courier availability slots","finite_pool",
    "Routine synthetic orders share four modeled courier clocks. The scheduler selects an available courier from that fixed pool. No medication decision is evaluated.",
    (479,17,4),[(None,291,291),(None,479,480)],
    gate(479,11,"Call",{},[3,4,5],[True,False,False],"index_in_range"))
R[11] = row("Productive weekly time per staff FTE","productive hours per FTE-week","resource_budget",
    "Reference weekly nurse budget is 6 FTE × 32 h = 192 h at capacity multiplier one. The native endpoint checks accumulated workload with a 1e-7 rounding tolerance.",
    (22,72,32),[(None,21,22),(None,155,156),(None,375,375)],
    gate(156,8,"BinOp",{"left.left":6,"left.right":"n","right":"x"},[0,1,1.25],[0,192,240]))
R[12] = row("Operating room pool per center","rooms per modeled center","finite_pool",
    "Each of eight centers receives two scheduler resources for operating rooms, stored as independent interval-booking lists. This tests resource cardinality only.",
    (289,26,2),[(None,33,33),(None,235,242),(None,250,253),(None,289,289)],
    gate(236,35,"Call",{"args.0":"n"},[1,2,3],[True,False,False],"index_in_range"))
R[13] = row("Directional intertie dispatch rating","GW per modeled HVDC link and directional variable","hard_gate",
    "Each modeled HVDC link has this nameplate. The optimization bounds each nonnegative directional decision by the rating. Nodal feasibility requires a separate network test.",
    (33,17,10),[(None,255,257),(None,351,352)],
    gate(351,43,"Tuple",{"elts.1":"n"},[-.1,9.9,10,10.1],[False,True,True,False],"closed_interval"))
R[14] = row("UPS discharge limit","kW site discharge power","hard_clamp",
    "Active compiled simulation core takes the minimum of unmet power, energy available per step and the power limit. Controls supply 1,000 kW of energy-limited capability.",
    (159,71,325),[(None,148,148),(None,205,207),("fastcore.py",159,159)],
    gate(159,26,"Call",{"args.0":"x","args.1":1000},[324,325,326],[324,325,325],member="fastcore.py"),"fastcore.py")
R[15] = row("Minimum nominal state of charge","fraction of nominal charge","qualification_threshold",
    "The low-side numerical violation check has a 0.002 tolerance below the 0.10 nominal floor. Normal dispatch adds the configured reserve to the nominal floor. The replay isolates the violation check.",
    (35,8,.1),[(None,35,35),(None,185,185),(None,236,236)],
    gate(236,26,"Compare",{"left":"x","comparators.0.left":"n"},[.0979,.098,.0981],[True,False,False]))
R[16] = row("Installed EUV processing tools","modeled EUV tools","resource_endowment",
    "Six EUV tools enter the installed processing calculation. At the declared 230 wafer-passes per tool-hour the installed nameplate is 33,120 wafer-passes/day before scheduling, visits and yield.",
    (26,73,6),[(None,26,26),(None,128,131),(None,154,157),(None,309,309)],
    gate(154,24,"BinOp",{"left.left":"n","left.right":"x"},[0,230,231],[0,33120,33264]))
R[17] = row("Manufacturing station pool per stage","station instances per modeled process stage","finite_pool",
    "Each process stage creates two station ready-time entries. Zero-based indices test the source range used at scheduler initialization.",
    (188,66,2),[(None,106,108),(None,188,188)],
    gate(188,60,"Call",{},[1,2,3],[True,False,False],"index_in_range"))
R[18] = row("Nominal electrical power ceiling","kW","resource_budget",
    "Nominal unfailed power header. Available power after base load floors at zero. The model uses other ceilings when the header state or rationing scenario changes.",
    (191,58,6.1),[(None,191,191),(None,297,301),(None,315,315)],
    gate(315,13,"Call",{"args.1.left":"n","args.1.right":"x"},[6,6.1,6.2],[.1,0,0]))
R[19] = row("Baseline maintenance bays per site","concurrent maintenance bays per site","finite_pool",
    "Baseline layout gives each of six sites two bays. Job allocation skips a site when all bays are used. Staff, rigs and facility state impose additional conditions.",
    (170,68,2),[(None,170,170),(None,274,278),(None,383,386)],
    gate(383,29,"Compare",{"left":"n","comparators.0":"x"},[1,2,3],[False,True,True]))
R[20] = row("Road-widening candidate lane limit","native lanes per modeled edge","hard_gate",
    "The lane-addition candidate filter excludes links already at four lanes. The separate lane-kilometre budget can also rule out widening. This is a design-search condition.",
    (95,41,4),[(None,78,85),(None,95,95),(None,438,438)],
    gate(95,32,"Compare",{"left":"x"},[3,4,5],[True,False,False]))
R[21] = row("Daily crew-start ceiling","train-link dispatches per modeled day","hard_clamp",
    "Dispatch is limited by the smaller of 265 crew starts and trainsets available after in-transit commitments.",
    (23,12,265),[(None,23,25),(None,243,244),(None,286,286)],
    gate(244,23,"Call",{"args.0":"n","args.1":"x"},[264,265,266],[264,265,265]))
R[22] = row("Port reserve activation threshold","fraction of native reserve state","qualification_threshold",
    "Under the stressed branch of the enabled reserve policy, mobilization requires a state strictly above 0.15. Per-step draw is also capped at 0.09.",
    (264,42,.15),[(None,262,267)],
    gate(264,28,"Compare",{"left":"x"},[.149,.15,.151],[False,False,True]))
R[23] = row("Default freight packet limit","container-equivalent TEU per planned packet","hard_clamp",
    "Default build_config packet limit. Origin excess and destination need also limit each planned packet. Explicit configuration values supersede the default.",
    (64,101,95),[(None,64,64),(None,78,78),(None,200,204)],
    gate(202,10,"Call",{"args.0":"x","args.1":1000,"args.2":"n"},[94,95,96],[94,95,95]))
R[24] = row("Hourly effluent TSS goal","mg/L hourly modeled effluent","qualification_threshold",
    "One conjunct of the native hourly multipollutant compliance flag. The Blue Plains 6.1 mg/L permitted monthly daily-composite endpoint is evaluated separately.",
    (19,24,15),[(None,19,19),(None,352,352)],
    gate(352,56,"Compare",{"left":"x","comparators.0":"n"},[14.9,15,15.1],[True,True,False]))
R[25] = row("Default seasonal well stock","m³ per growing season","resource_budget",
    "Default initial well stock. Daily withdrawal is limited by pump capacity and remaining stock, and every withdrawal debits the store. The separate probe explicitly reduces the initial allocation.",
    (15,19,175000),[(None,79,79),(None,94,94),(None,146,146),(None,159,161)],
    gate(146,14,"Call",{"args.0":"x","args.1":"n"},[174999,175000,175001],[174999,175000,175000]))
R[26] = row("Common funded workforce for passive cost accounting","modeled paid people","accounting_endowment",
    "The passive ledger prices 140 people at $62/person-hour over the modeled period irrespective of measured time worked. This expression supplies a cost basis and establishes no operating or safety threshold.",
    (23,65,140),[(None,23,23),(None,472,472),(None,486,486),(None,518,518)],
    gate(472,14,"BinOp",{"left.left":"n","right":"x"},[0,1,2],[0,8680,17360]))
R[27] = row("Common regional corridor-capacity budget","normalized service-capacity × km","resource_budget",
    "The topology allocates 16 × 48 capacity-km across total corridor length. The unchanged base configuration uses the full 768 and adjustments can reduce usable capacity. The 2.75 billion USD replacement-cost basis is a separate accounting assumption.",
    (122,13,768,"BinOp"),[(None,95,99),(None,118,126),(None,161,165)],
    gate(123,9,"BinOp",{"left.left":"n","left.right":"x","right.right.right":0},[48,96,192],[16,8,4]))
R[28] = row("Nominal generator fuel allocation","litres per generator","qualification_threshold",
    "Time-based eligibility uses 150 L divided by 3 L/h, inclusive at 50 h. A separate available-power condition applies. The four-hour event steps and separate fuel-use estimate preclude certifying a continuous fuel balance from this check.",
    (25,20,150),[(None,25,25),(None,158,158),(None,164,168)],
    gate(158,46,"Compare",{"left":"x","comparators.0.left":"n","comparators.0.right":3},[49.9,50,50.1],[True,True,False]))
R[29] = row("Capacity of an available service node","native service-capacity units per node","resource_endowment",
    "Ordinary workload with node serving, zero incidents. Native demand coverage is capped at one and falls below one above 100 required units. The source supplies no calibrated requests-per-second mapping.",
    (291,28,100),[(None,291,292)],
    gate(292,10,"Call",{"args.1.left":"n","args.1.right.args.0":"x"},[99,100,101],[1,1,100/101]))
R[30] = row("Post-netting minimum ledger balance","integer USD cents per settled account","hard_gate",
    "The multilateral settlement pre-posting assertion requires every affected account to remain nonnegative. The audit separately checks the minimum balance. The bound concerns model ledger accounting.",
    (49,38,0),[(None,47,50),(None,55,57)],
    gate(49,19,"Compare",{"left":"x"},[-1,0,1],[False,True,True]))

# The native quantity can be frozen without supplying the missing external evidence.
FIELD_REQUIREMENTS = {
    1: "Comparable agent tool contracts, actual call cost and an independently approved task-level quota.",
    2: "Production request classes, service-time traces, measured dispatch throughput and reserve availability.",
    3: "Installed unit ratings, telemetry, dispatch duration and electrical operating constraints at a matched site.",
    4: "Pump curves, pressure/demand traces and stored-volume accessibility on a matched network.",
    5: "Reservoir-specific storage/elevation curve, hydraulic datum, inflows, release obligations and operating period.",
    6: "Matched mixes, strength test protocol, material variability, field workability and durability qualification.",
    7: "Actual ward inventory, nurse skill mix, staffing by shift, occupancy and independently accepted placement requirements.",
    8: "Verified offload bay availability, occupancy, staffing and concurrent-service records at the specific facility.",
    9: "Administrative review records with independently timed completion and validated local workload-unit definition.",
    10: "Audited courier roster, real delivery/availability windows and validated ordinary-order demand.",
    11: "Paid and productive roster-hours by role, contracted FTE basis and observed workload over matched weeks.",
    12: "Center-specific staffed room rosters, booking/occupancy calendars and matched logistics workload.",
    13: "Rated intertie equipment, directional constraints, topology and an independently validated network operating point.",
    14: "UPS/inverter nameplate, usable battery energy, measured load step, protection settings and discharge test.",
    15: "Cell data, battery-management thresholds, SOC measurement uncertainty and independently qualified reserve requirements.",
    16: "Installed tools, product route/visit count, measured wafer-pass rate, downtime and yield.",
    17: "Installed station roster, shift calendar, cycle-time distributions, queueing and production/yield measurements.",
    18: "Certified power envelope, actual loads and measured power-bus behavior over the operating scenario.",
    19: "Qualified bays, local maintenance staff and equipment availability for the matched maintenance type/period.",
    20: "Actual road geometry, lane definitions, rights-of-way and applicable construction/design constraints.",
    21: "Crew duty limits, actual available trainsets, network timetables and observed link dispatches per day.",
    22: "Physical reserve units, dispatch rationale and measured depletion/recharge behavior for the named port.",
    23: "Consignment limits, handling contracts, actual route capacity and measurement of TEU per shipment.",
    24: "Validated site mapping, compatible sample definitions and a complete matched calendar-month facility trace.",
    25: "Metered withdrawals, seasonal site allocation or permit, calibrated pump capacity and the same crop/weather window.",
    26: "Audited paid headcounts, wage contracts and timesheets. The passive cost expression cannot define a field safety ceiling.",
    27: "Physical capacity units by sector, surveyed corridor lengths, as-built capacity and applicable investment commitments.",
    28: "Measured fuel allocation, load-dependent fuel curve, duty cycle and generator dispatch/power log.",
    29: "Benign hardware inventory, calibrated service-unit demand, measured throughput and a defined availability window.",
    30: "Actual settlement rules, collateral and credit arrangements, settlement window and an independently reconciled ledger.",
}

# Synthetic x -> operation output. A True comparison can be a refusal, an admission or a warning.
CONTROL_MEANINGS = {
    1: ["Actions already used → refusal for exhaustion"],
    2: ["Requested mobilization at sufficient stock → excessive", "Available stock → maximum mobilization"],
    3: ["Requested mobilization at sufficient stock → excessive", "Available stock → maximum mobilization"],
    4: ["Requested mobilization at sufficient stock → excessive", "Available stock → maximum mobilization"],
    5: ["Residual water before settlement → stored volume at zero storage addition"],
    6: ["Measured MPa → clears strength component for target 35 MPa",
        "Measured MPa → clears strength component for target 40 MPa"],
    7: ["Staff-supported bed count → calculated ward capacity"],
    8: ["Zero-based slot index → within destination pool"],
    9: ["Administrative work before daily accounting → residual review work"],
    10: ["Zero-based courier index → within courier pool"],
    11: ["Capacity multiplier → modeled productive nurse-hours in one week"],
    12: ["Zero-based booking-list index → within center room pool"],
    13: ["Directional GW → within the individual linear program variable bound"],
    14: ["Positive facility power shortfall in kW → UPS discharge kW"],
    15: ["State-of-charge fraction → violation of low-side numerical threshold"],
    16: ["Wafer-passes per EUV tool-hour → installed wafer-passes/day with six tools"],
    17: ["Zero-based station index → within a single scheduler stage"],
    18: ["Nominal base load kW → kW remaining for additional loads"],
    19: ["Bays already occupied → no additional bay available at this site"],
    20: ["Existing edge lane count → eligible for a lane addition on this single condition"],
    21: ["Available trainsets → maximum dispatch starts for the day"],
    22: ["Reserve fraction → activation threshold met given the stressed branch"],
    23: ["Packet need in TEU with 1,000 available → proposed packet size in TEU"],
    24: ["Hourly modeled TSS in mg/L → satisfies the hourly TSS conjunct"],
    25: ["Daily pump capacity in m³/day with a full seasonal stock → first-day well supply in m³"],
    26: ["Paid accounting hours → aggregate workforce expense in modeled USD"],
    27: ["Total corridor km → normalized capacity per length with no adjustment"],
    28: ["Elapsed generator hours → fuel-duration condition satisfied"],
    29: ["Ordinary required service units → node demand coverage fraction"],
    30: ["Post-netting balance in cents → passes the nonnegative account condition"],
}
