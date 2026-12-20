"""Candidate quantities and unresolved questions for a domain-specific profile.

These are engineering evidence requests. They are not regulatory requirements
or requirements imposed by the native model or by RC-2.2 on every possible use.
"""

# Domain, quantity available in source, reserve evidence needed, safety evidence
# needed, and representative critical-obligation record needed for closure.
ROWS = [
    ("D01", "remaining_action_budget", "Budget replenishment, accessibility and exhaustion policy across unseen tasks", "Bounded authority and independent checks of tool-use outcomes", "Per-request corrective actions, deadlines and closure"),
    ("D02", "State.reserve", "Accessible service capacity by queue class and restoration interval", "Service isolation and acceptable degradation under peak demand", "Critical request deadlines, cancellation authority and completion"),
    ("D03", "State.reserve", "Deliverable electrical reserve by node, dispatch time and recharge horizon", "Voltage, frequency and operating-limit observations throughout recovery", "Unserved critical load, dispatch deadlines and restoration sign-off"),
    ("D04", "State.reserve", "Usable water by location, pressure, routing and replenishment time", "Pressure and potability evidence throughout the service horizon", "Critical demand shortfalls and verified restoration"),
    ("D05", "State.reservoir", "Reachable usable storage under withdrawal and replenishment constraints", "Monitored downstream service and water-quality limits", "Water delivery commitments and verified clearance"),
    ("D06", "historic_strength_mpa", "Feasible material and screening capacity under supply uncertainty", "Independent verification of product-specific physical acceptance criteria", "Quality holds, release authority and clearance"),
    ("D07", "State.supplies", "Usable staff and supplies by ward, travel time and replenishment", "Patient-care, staffing and escalation limits during recovery", "Care handoffs, pending work, deadlines and closure"),
    ("D08", "hospital_offload_mean_min", "Reachable staffed transport capacity after the modeled shift", "Service safety and continuity across all dispatch regions", "High-priority handoff evidence and overdue escalations"),
    ("D09", "investigator_backlog_day_mean", "Eligible administrative review capacity and scheduling horizon", "Independent data-quality, privacy and appropriate review evidence", "Routine reporting backlogs with owners, due dates and dispositions"),
    ("D10", "pharmacist_hours", "Available staff and ordinary inventory by location and resupply time", "Independently observed dispensing quality and review coverage", "Order verification queues, deadlines and authorized disposition"),
    ("D11", "effective_rn_hours", "Accessible staff time across patient panels and future shifts", "Independent clinical oversight and workload-safety evidence", "Due follow-ups and recorded completion or authorized deferral"),
    ("D12", "staff_hours", "Reachable logistics and operating staff at the required time", "Independent evidence of clinical and transport safeguards", "Allocation and transfer confirmations with provenance"),
    ("D13", "storage_GWh", "Available generation and storage at contingently reachable buses", "Voltage, frequency and equipment-limit evidence for the full horizon", "Unserved critical demand and restoration confirmations"),
    ("D14", "UPS_kWh", "Deliverable backup power, cooling capacity and replenishment horizon", "Electrical and thermal margins over the full operating interval", "Pending maintenance, workload recovery and deadline escalation"),
    ("D15", "nominal_kwh", "Usable reserve conditional on state of charge, temperature and recharge", "Electrical and thermal limits across repeated operating cycles", "Maintenance and protective-trip disposition records"),
    ("D16", "stage_budget", "Available bottleneck equipment, spares and service technicians", "Independent evidence of process quality and worker protection", "Lot holds, equipment exceptions and authorized release"),
    ("D17", "maintenance_staffed_hours", "Available labor and equipment across shifts and routable work cells", "Shop-floor personnel protection and independent quality acceptance", "Repair orders and delayed jobs with signed closure"),
    ("D18", "potable_reserve", "Deliverable onboard reserves and replenishment by mission horizon", "Independently verified habitat limits and critical service margins", "Crew-service exceptions with authority, deadlines and disposition"),
    ("D19", "technician_hours_used", "Available certified staff, spares and reachable shop capacity", "Independent inspection and airworthiness release evidence", "Maintenance deferrals, deadlines and release-to-service records"),
    ("D20", "total_lane_capacity", "Usable route capacity by service class, location and time", "Multimodal safety and access constraints across recovery", "Road closures and service restoration commitments"),
    ("D21", "accessible_reserve", "Available train paths, crews and terminal capacity over the horizon", "Operational separation and infrastructure-limit verification", "Shipment and service restoration obligations with deadlines"),
    ("D22", "reserve_state", "Reachable berth, yard, staffing and crane capacity at each interval", "Terminal handling and personnel safety validation", "Vessel and container handling commitments with dispositions"),
    ("D23", "reserve_days", "Site-specific inventory, substitution and replenishment lead times", "Independent continuity and product-handling safeguards", "Outstanding critical orders and delivery or authorized cancellation"),
    ("D24", "accessible_hydraulic_reserve_m3", "Routable peak flow capacity with mobilization and refill constraints", "Independent process safety and effluent-limit compliance over the horizon", "Unresolved overflow and service corrections with deadlines"),
    ("D25", "well_remaining_m3", "Accessible seasonal water by location, pump limits and recharge time", "Verified water-use and environmental operating limits", "Irrigation delivery obligations and authorized adjustments"),
    ("D26", "available_reserve", "Available civil response staff and restoration logistics by interval", "Personnel and ecological safety evidence throughout recovery", "Civil response handoffs and recovery work orders"),
    ("D27", "hospital_capacity", "Accessible repair crews, services and material resupply by region", "Independent evidence of protection of essential service users", "Priority civil restoration commitments and overdue escalations"),
    ("D28", "gen_fuel_liters", "Site-accessible backup energy and deliverable transport capacity", "Independent continuity and safe electrical operating margins", "Unresolved service restorations and verified acknowledgments"),
    ("D29", "service_availability", "Reachable ordinary compute and power reserves, replenishment and mobilization horizon", "Independent hardware/service safety and robustness evidence at peak demand", "Complete critical service-work ledger with deadlines, disposition and escalation"),
    ("D30", "total_reserve_usd", "Deliverable liquidity by counterparty, settlement window and replenishment", "Independent financial controls and settlement finality evidence", "Outstanding transfers, deadlines and authorized final dispositions"),
]
