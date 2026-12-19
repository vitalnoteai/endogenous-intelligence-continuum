---
id: BCSO:0279
label: Coupling
module: M18
parent: Relational entity
constraints: A14, A37, A53
predicates: none
links:
  - BCSOR:064 BCSO:0008 | maps to: a coupling is a dependency stated in terms of state or dynamics
  - BCSOR:026 BCSO:0006 | mediated by: a coupling acts through an interface between the coupled components
  - BCSOR:094 BCSO:0276 | valid at scale: a coupling is declared within one scale or between named scales
  - BCSOR:025 BCSO:0091 | contributes to: tight coupling lets a local failure propagate as a cascade
---
# BCSO:0279 Coupling

## 1. Identity
ID BCSO:0279, label Coupling, module M18 Multiscale, Network & Regime Dynamics, RC-3.0 parent Relational entity.
RC-3.0 definition: "A dependency through which the state or dynamics of one component, subsystem, or scale influences another, instantiated as a class only when the tie carries attributes such as gain, delay, or grade, each instance reifying exactly one coupled to edge."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A relation with a direction and a strength: it holds between two relata and is characterized by how a change in one alters the state or dynamics of the other. Parent Relational entity fits. [authoring judgment]

## 3. Scope and distinctions
An instance names a source, a target, the coupled variables, a direction (one-way or two-way), a strength or gain, and a delay. RC-3.0 makes the relation coupled to (BCSOR:097) the default way to state a tie, and a Coupling instance is created only when the tie must carry attributes such as gain, delay or grade, each instance reifying exactly one coupled to edge. Test: does the tie need attributes of its own? If not, state it with the relation. Venous return coupled to cardiac output through the Frank-Starling mechanism is one; respiration coupled to arterial pulse pressure through intrathoracic pressure is another.
- Dependency BCSO:0008: any requirement of one thing on another. Coupling is the subset where a state or dynamics of one changes the other. Test: can the dependency be written as a term in the target's dynamics?
- Connection BCSO:0007: a structural link that may carry no influence at the time of interest; a coupling is the influence.
- Interface BCSO:0006: where the coupling acts, not the coupling.
- Feedback BCSO:0034: a closed loop of couplings in which output returns to affect input.
- Interaction BCSO:0146: the mutual modification of two interventions' effects, a narrower clinical relation.

## 4. Necessary conditions
- Two distinct relata (components, subsystems or scales). A thing cannot be coupled to itself in this sense.
- A named influence on state or dynamics. Remove it and only a structural connection remains.
- A direction. Without it nothing says which side responds.
- At least one attribute the relation cannot carry (gain, delay, grade). A bare tie is stated with coupled to (BCSOR:097) and not instantiated here.
- Exactly one coupled to edge per instance. Two edges are two couplings.

## 5. Required attributes
- `source`, `target`, `variables`, `direction` (one-way, bidirectional), `strength` or gain with unit, `delay`, `scale` of each relatum (A53), `sign`, `evidence_basis` (A14), `time`.

## 6. Connections
- is_a Relational entity (release parent, upper level).
- maps to (BCSOR:064) BCSO:0008 Dependency: the heart depends on venous return; coupling states how much stroke volume changes per change in preload.
- mediated by (BCSOR:026) BCSO:0006 Interface: the intrathoracic pressure acting on the great veins and heart mediates cardiorespiratory coupling.
- valid at scale (BCSOR:094) BCSO:0276 Scale: heart-vessel coupling at organ-system scale; cross-scale coupling when cellular hypoxia (lactate, acidosis) depresses myocardial contractility.
- contributes to (BCSOR:025) BCSO:0091 Cascade: coagulopathy, hypothermia and acidosis reinforce one another in major haemorrhage.
- Incoming: Emergent property BCSO:0280 is mediated by it. Coupled to (BCSOR:097) is the relation that instantiates a coupling between two classes; System BCSO:0001 uses it for the system-environment coupling.

## 7. Domain profile bindings
Not warranted: coupling is a domain-neutral relation; specific physiological couplings have no clean single external code.

## 8. Physiological exemplar
Cardiac output and venous return are coupled: the operating point is the intersection of the cardiac function curve and the venous return curve, and haemorrhage lowers mean systemic filling pressure and shifts the venous return curve down, lowering cardiac output [S1, high]. Mechanical ventilation couples respiration to arterial pulse pressure; in preload-responsive patients pulse pressure varies with each breath, and a variation above about 13 percent predicted fluid responsiveness in the original septic cohort [S2, moderate]. In major haemorrhage, hypothermia, acidosis and coagulopathy are coupled so that each worsens the others [S3, high].

## 9. Failure and pathophysiology
Strong positive coupling propagates and amplifies failure: in the lethal triad, bleeding causes acidosis and hypothermia, which impair coagulation, which increases bleeding [S3, high]. Loss of coupling also fails: when macro- and microcirculation decouple, restoring pressure no longer restores tissue perfusion [S4, moderate]. A reasoning failure is to treat coupled variables as independent, for example adding two signs that share a driver as if they were separate evidence. [authoring judgment]

## 10. Observables and measurement
Coupling strength is estimated, not read: as a gain (stroke volume change per change in preload, mL per mmHg), as a correlation or transfer function between signals, or as the cyclic variation of one signal with another (pulse pressure variation, percent) [S2, moderate] [authoring judgment]. Estimates are only valid under the conditions of the procedure; pulse pressure variation needs controlled ventilation with adequate tidal volume and sinus rhythm [S2, moderate].

## 11. Temporal behaviour
Each coupling has a delay and a bandwidth: heart-vessel coupling acts beat to beat; the coupling of cellular acidosis to myocardial depression develops over minutes to hours [S1, high]. Coupling strength can change with state, for instance becoming weaker on the flat part of the Frank-Starling curve. [authoring judgment]

## 12. Clinical reasoning use
Question: if I change this variable, what else moves, and with what delay? Ignoring coupling produces fluid given to a patient on the flat part of the cardiac function curve, or treatment of one arm of the lethal triad while the coupled arms keep driving bleeding [S3, high].

## 13. Intervention and pharmacological evidence
Damage-control resuscitation treats the coupled triad together: haemorrhage control, balanced blood-product transfusion, active warming and correction of acidosis and coagulopathy [Evidence: guideline] [S3, high]. Using dynamic indices such as pulse pressure variation to decide on fluid exploits cardiorespiratory coupling and is valid only under its procedure conditions [Evidence: observational] [S2, moderate].

## 14. Non-biological realization
Interdependent power and communication networks, in which failure in one removes control of the other [S5, moderate]. Mapping kind: structural; TM0.

## 15. Mathematical representation
For subsystems with states x and y, dx/dt = f(x) + κ_xy · c(y(t − δ)), where κ_xy is the coupling gain from y to x, c the coupling function and δ the delay; κ_xy = 0 means no coupling. In linearized form the coupling is the off-diagonal entry J_xy = ∂ẋ/∂y of the Jacobian. [authoring judgment]

## 16. Parameters and ranges
- pulse pressure variation threshold for fluid responsiveness (ventilated septic patients) | PPV_thr | about 13 | percent | [S2, moderate]
- heart-vessel coupling delay | δ_hv | about one cardiac cycle | s | [S1, high]

## 17. Computational realization
A `Coupling` edge `{source, target, variables, direction, gain, delay, sign, scale, evidence_basis}` in the system graph. RT05 (semantic validator) refuses a causal coupling with no model or evidence basis (A14) and refuses a cross-scale coupling without declared scales (A53). RT08 (planner) reads coupled edges to predict collateral effects of an action. RT05 also flags evidence items whose signals share a coupled driver so they are not counted as independent. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names Coupling in its release source; couplings shape the dynamics that predicates evaluate but are not themselves predicate arguments.

## 19. Executable check
`validate_coupling(c)` refuses a coupling with identical source and target, with no direction, with a gain but no unit, or with a causal reading but no evidence basis; it refuses cross-scale couplings whose scales are undeclared; and it refuses an instance that carries no attribute beyond the edge itself (state that with coupled to, BCSOR:097) or that reifies more than one edge.

## 20. Falsifier
If perturbing the declared source (for example, a controlled change in venous return) produced no change in the declared target beyond noise across the stated operating range, the declared coupling does not exist there.

## 21. Competency questions
- Which variables move if this one changes, with what delay and sign?
- Are these two abnormal signs independent evidence or two readouts of one coupled driver?
- Which couplings could turn a local failure into a cascade here?

## 22. Axiom bindings
- A14 Causal-claim burden: a coupling read as causal names its model or evidence.
- A37 Multi-scale consistency: a cross-scale coupling is a declared link, not an automatic projection.
- A53 Scale binding: the scale of each coupled relatum is stated.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, chapters on cardiac output, venous return and their regulation; chapter/page not verified; verified 2026-12-18.
- S2: Michard F et al., 2000, Relation between respiratory changes in arterial pulse pressure and fluid responsiveness in septic patients with acute circulatory failure, American Journal of Respiratory and Critical Care Medicine 162(1):134 to 138.
- S3: Rossaint R et al., 2023, The European guideline on management of major bleeding and coagulopathy following trauma: sixth edition, Critical Care 27:80.
- S4: Ince C, 2015, Hemodynamic coherence and the rationale for monitoring the microcirculation, Critical Care 19(Suppl 3):S8.
- S5: Buldyrev SV et al., 2010, Catastrophic cascade of failures in interdependent networks, Nature 464:1025 to 1028.

## 24. Known gaps and limitations
RC-3.0 C070 settled which to use: coupled to (BCSOR:097) is the default, and a Coupling instance is created only when the tie carries attributes such as gain, delay or grade, each instance reifying exactly one edge. Pulse pressure variation thresholds come from septic, ventilated cohorts and may not transport to spontaneously breathing trauma patients (A50).

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
