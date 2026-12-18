---
id: BCSO:0020
label: Viability envelope
module: M02
parent: Information content entity
constraints: A06, A08, A56
predicates: P001
links:
  - BCSOR:007 BCSO:0060 | has state variable: distance to the envelope edge is characterized as the safety margin
  - BCSOR:024 BCSO:0074 | causes: leaving the envelope is decompensation
  - BCSOR:027 BCSO:0050 | moderated by: reserve capacity changes how close the edge is
---
# BCSO:0020 Viability envelope

## 1. Identity
ID BCSO:0020, label Viability envelope, module M02 Function & State, RC-3.0 parent Information content entity.
RC-3.0 definition: "The region of state space within which the system can continue required function without violating declared viability constraints."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact: a declared region of state space with viability constraints at its edges. Parent fits. [authoring judgment]

## 3. Scope and distinctions
- Target state BCSO:0018: a chosen region, usually inside the envelope.
- Safety margin BCSO:0060: distance from the current state to the envelope edge.
- Stability BCSO:0043: whether trajectories return; a state can be inside the envelope and unstable.
- Tipping point BCSO:0285: a point on or near the edge where dynamics change qualitatively.

## 4. Necessary conditions
- A set of declared viability constraints.
- The required function is maintained everywhere inside.

## 5. Required attributes
- `constraints[]` (for example MAP above a floor, oxygen delivery above a critical threshold), `required_function`, `context_ref`, `uncertainty` on edge location.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- has state variable (BCSOR:007) BCSO:0060 Safety margin: distance from the current state to the edge. System state BCSO:0016 links to the envelope with constrained by, from the state's side.
- causes (BCSOR:024) BCSO:0074 Decompensation: crossing the edge is decompensation.
- moderated by (BCSOR:027) BCSO:0050 Reserve capacity: less reserve brings the edge closer.

## 7. Domain profile bindings
Not warranted: an envelope is a model-specific region with no external code.

## 8. Physiological exemplar
For tissue oxygenation, a critical oxygen delivery exists below which oxygen consumption becomes supply-dependent and lactate rises; in anaesthetised adults undergoing cardiac surgery it was estimated at about 330 mL/min/m², roughly 8 mL/kg/min in a 70 kg adult [S1, moderate]; other studies in critically ill or dying patients report lower values near 4 to 5 mL/kg/min, so the threshold is population-dependent [authoring judgment]. For haemorrhage, acute loss of roughly 30 to 40 percent of blood volume is where compensation commonly fails and pressure falls [S2, high].

## 9. Failure and pathophysiology
Leaving the envelope is decompensation. Near the edge, small further losses produce large falls in pressure and output because compensation is saturated [S3, moderate].

## 10. Observables and measurement
The edge is not directly observable. Proxies include lactate rising (supply dependence), base deficit, and the shock index (heart rate divided by systolic pressure), which rises before pressure falls [S4, moderate].

## 11. Temporal behaviour
The envelope edge moves: it contracts as reserve is consumed and as hypothermia, acidosis and coagulopathy develop [S2, high].

## 12. Clinical reasoning use
The question is not "is pressure normal?" but "how far is this patient from the edge, and is the edge moving toward them?" That reframing is A08 in practice. [authoring judgment]

## 13. Intervention and pharmacological evidence
Early haemorrhage control and blood-product resuscitation keep the patient inside the envelope; in PROPPR, a 1:1:1 plasma:platelet:red cell ratio did not reduce 24-hour or 30-day mortality versus 1:1:2 but achieved haemostasis more often and reduced deaths from exsanguination at 24 hours [Evidence: RCT] [S5, high].

## 14. Non-biological realization
The secure operating region of a power system defined by thermal, voltage and stability limits [authoring judgment]. Mapping kind: control; TM0 for transfer of physiological edge behaviour.

## 15. Mathematical representation
A viability kernel: the set K ⊆ X of states from which at least one admissible control keeps the trajectory inside the constraint set for the horizon [S6, high].

## 16. Parameters and ranges
- critical oxygen delivery, anaesthetised adults | DO2_crit | about 330 (roughly 8 per kg) | mL/min/m² | [S1, moderate]
- acute blood loss commonly associated with failure of compensation | L_crit | about 30 to 40 | percent of blood volume | [S2, high]
- shock index flag value | SI | above about 0.9 to 1.0 | dimensionless | [S4, moderate]

## 17. Computational realization
An `Envelope` constraint set evaluated against X_t. It is the WithinViabilityEnvelope term of predicate P001 Viable [S7, high]. RT05 computes membership and margin; RT11 raises an obligation when the margin shrinks past a profile threshold; RT09 refuses actions whose expected response leaves the envelope. [authoring judgment]

## 18. Predicate roles
- P001 Viable(Z_t, Profile): input. P001 is defined as WithinViabilityEnvelope(X_t, Profile) AND other terms, and names BCSO:0020 in its release source [S7, high].
- P004 Decompensated and P009 Recovered depend on P001, so the envelope is an indirect input to both [S7, high].

## 19. Executable check
`in_envelope(x, envelope)` returns membership and distance to the nearest edge. It refuses an envelope with no declared constraints or no required function, and refuses to report "inside" when a constraint variable is missing (UNKNOWN instead).

## 20. Falsifier
If patients whose state is inside the declared envelope lose the required function at rates no different from those outside it, the envelope is drawn in the wrong place.

## 21. Competency questions
- Is the patient inside the envelope, and how close to the edge?
- Is the edge moving toward the current state?

## 22. Axiom bindings
- A06 Reserve contextuality: the envelope's edge depends on reserve, demand and horizon.
- A08 Health beyond output: being inside the envelope is judged on more than current output.
- A56 Regime awareness: dynamics across the edge are not assumed reversible.

## 23. Source register
- S1: Shibutani K et al., 1983, Critical level of oxygen delivery in anesthetized man, Critical Care Medicine 11(8).
- S2: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, American College of Surgeons (Chicago), chapter 3 Shock, classification of haemorrhage (Table 3-1); page not verified; verified 2026-12-18.
- S3: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2).
- S4: Mutschler M et al., 2013, The Shock Index revisited: a fast guide to transfusion requirement? A retrospective analysis on 21,853 patients derived from the TraumaRegister DGU, Critical Care 17(4):R172.
- S5: Holcomb JB et al., 2015, Transfusion of plasma, platelets, and red blood cells in a 1:1:1 vs a 1:1:2 ratio and mortality in patients with severe trauma: the PROPPR randomized clinical trial, JAMA 313(5).
- S6: Aubin JP, 1991, Viability Theory, Birkhauser.
- S7: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P001.

## 24. Known gaps and limitations
The envelope edge is rarely known for an individual patient; population thresholds (field 16) are averages with wide spread.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
