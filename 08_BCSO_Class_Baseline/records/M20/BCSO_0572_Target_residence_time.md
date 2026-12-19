---
id: BCSO:0572
label: Target residence time
module: M20
parent: Quality
constraints: A01, A34, A42, A56
predicates: none
links:
  - BCSOR:117 BCSO:0519 | quality of: residence time is a quality of the binding whose complex lifetime it states
  - BCSOR:097 BCSO:0516 | coupled to: affinity is the ratio of the rate constants, so residence time is the kinetic half of the same measurement
  - BCSOR:025 BCSO:0142 | contributes to: complex lifetime can set how long an intervention acts, independently of how long the agent is present
  - BCSOR:025 BCSO:0531 | contributes to: differences in dissociation rate between targets produce kinetic selectivity that equilibrium constants do not show
  - BCSOR:027 BCSO:0578 | moderated by: duration of action is set by the slower of complex dissociation and agent elimination, so the kinetic context moderates it
---
# BCSO:0572 Target residence time

## 1. Identity
ID BCSO:0572, label Target residence time, module M20 Pharmacodynamics & Modulation, release parent Quality.
Release definition (RC-3.0 draft, Tier 3): "The mean lifetime of a ligand-target complex, the reciprocal of the dissociation rate constant (1/koff), which can set duration of action independently of affinity."
Development record against the canonical RC-3.0 release; RC-2.2 is archived in archive/RC-2.2/.

## 2. Ontological category
A quality of a ligand-target complex, with the dimension of time. It belongs to the pair and the conditions, not to the molecule. The parent Quality fits, and the class is the kinetic counterpart of Affinity BCSO:0516, which is thermodynamic. [authoring judgment]

## 3. Scope and distinctions
An instance is one ligand at one target under stated conditions, with a mean complex lifetime: a tight, slowly dissociating inhibitor with a residence time of hours, or a small molecule dissociating in seconds [S1, high] [S2, high].
- Affinity BCSO:0516: K_D = koff/kon. Two ligands with equal affinity can have residence times differing by orders of magnitude, because both rate constants change together; that is the content of the definition's "independently of affinity".
- Irreversible antagonism BCSO:0542: the limiting case where dissociation is negligible over any relevant period. Long residence is often called pseudo-irreversible precisely because the two become operationally indistinguishable.
- Competitive antagonism BCSO:0537: its Schild treatment assumes equilibrium within the observation period, which a long residence time breaks; the class is therefore a validity limit on the quantitative treatment of competition.
- Elimination half-life BCSO:0578 and Exposure BCSO:0579: how long the agent is present. Duration of action is set by the slower of complex lifetime and exposure decay, so the two classes must be read together and neither alone predicts duration.
- Occupancy BCSO:0548: residence time governs how occupancy relaxes when concentration falls, which is where the class does its work.
- Efficacy BCSO:0521: unaffected by residence time at equilibrium; the class changes when and for how long efficacy is expressed, not how much stimulus a bound complex generates.

## 4. Necessary conditions
- A measurable dissociation rate constant under stated conditions, since the quantity is its reciprocal (A42).
- A declared temperature and buffer or physiological condition, because dissociation rates are strongly condition-dependent and a value without them is not comparable.
- A target that remains intact over the measurement; where the target turns over faster than the complex dissociates, target turnover and not dissociation sets the duration.
- A declared observation window long enough to resolve the dissociation, or the value is a lower bound (A56 for the non-equilibrium regime this creates).

## 5. Required attributes
- `ligand_ref`, `target_ref`, `koff` with units and uncertainty, `kon` where measured, `residence_time`, `temperature`, `conditions`, `method`, `target_turnover_rate` where relevant, `window`, `source_ref`.

## 6. Connections
- is_a Quality (upper level, not one of the 300).
- quality of (BCSOR:117) BCSO:0519 Binding: the bearer is the binding event, whose complex this quality times.
- coupled to (BCSOR:097) BCSO:0516 Affinity: K_D = koff/kon, so affinity and residence time are two readings of one pair of rate constants, and neither determines the other.
- contributes to (BCSOR:025) BCSO:0142 Intervention duration: where the complex outlives the agent, the duration of the intervention is set here rather than by dosing interval.
- contributes to (BCSOR:025) BCSO:0531 Selectivity: differences in dissociation rate across targets give kinetic selectivity, which an equilibrium-constant ratio does not reveal.
- moderated by (BCSOR:027) BCSO:0578 Elimination half-life: whether residence time shows up as duration of action depends on how fast exposure falls, so the pharmacokinetic context moderates its effect.
- Incoming: Occupancy BCSO:0548 names this class as a wanted link in its field 24, as the quantity that decides whether an equilibrium treatment may be used at all.

## 7. Domain profile bindings
Not warranted: no clinical or standards terminology codes a kinetic rate constant or complex lifetime for a ligand-target pair. [authoring judgment]

## 8. Physiological exemplar
Two beta-adrenoceptor-directed agents in the same patient make the point without needing a laboratory value: an agent whose complex dissociates fast has an effect that falls with its plasma concentration, while an agent whose complex is long-lived keeps the target occupied after the concentration has fallen, so the beta-1 block in a bleeding patient outlasts the drug in plasma [S1, high] [S2, high]. The clinically used comparison in this baseline's case is between a short-acting intravenous blocker, whose antagonism resolves within minutes of stopping the infusion because both its exposure and its complex are short-lived [S3, moderate], and chronic oral blockade, which persists across the whole presentation. The general rule is the one the class states: duration of action follows the slower of the two clocks, and which clock dominates has to be checked and not assumed [S4, high].

## 9. Failure and pathophysiology
Equilibrium assumption failure is the main one: Schild analysis, IC50 determination and occupancy calculations all assume the complex equilibrates within the measurement, and a long residence time makes each of them time-dependent, so potency appears to improve with pre-incubation [S4, high] [S5, high]. Rebinding artefact: in a confined compartment a dissociated ligand rebinds before diffusing away, so the functional residence time exceeds the one measured in dilute solution, and values obtained in vitro understate duration in tissue [S5, high]. Target turnover: where the target is replaced faster than the complex dissociates, duration is set by resynthesis, so an apparently long residence time has no additional consequence [S5, high]. Safety consequence: a long residence time means a target-mediated adverse effect cannot be stopped by stopping the agent, which is the mirror image of the benefit the class is usually cited for [S1, high].

## 10. Observables and measurement
Observable: the dissociation rate constant, in reciprocal seconds, with residence time its reciprocal, in seconds or minutes. Procedure: wash-out or competition-dissociation binding experiments, surface plasmon resonance, or kinetic fitting of functional recovery after agent removal, at stated temperature and conditions [S4, high] [S5, high]. Limits: values are strongly temperature- and condition-dependent; dilute-solution measurements omit rebinding; and the attainable upper bound is set by the experiment's duration, so very long residence times are reported as lower bounds [S5, high].

## 11. Temporal behaviour
This class is a time scale rather than a quantity with a time course: it says how fast occupancy relaxes when the free concentration falls. Its interaction with exposure is the whole of its practical content, and the two cases are distinct. When the agent's exposure falls faster than the complex dissociates, the effect outlasts the agent and duration is pharmacodynamic; when exposure falls more slowly, the complex re-equilibrates continuously and duration is pharmacokinetic. A system can move between the two cases within one patient when clearance changes, for example in shock with hepatic and renal hypoperfusion [S2, high] [S6, moderate].

## 12. Clinical reasoning use
Question: when this agent is stopped, how fast does its effect go away? Exposure alone does not answer it. The class is also the reason that a potency measured after long pre-incubation may overstate what a short exposure achieves. The error from ignoring it runs in both directions: expecting an effect to stop when the infusion stops, and expecting a short-exposure agent to achieve the potency reported from a long-incubation assay [S1, high] [S4, high].

## 13. Intervention and pharmacological evidence
The proposition that optimising dissociation rate rather than affinity can extend duration of action and improve selectivity is the mechanistic argument of the residence-time literature, and it is stated there as mechanism supported by case series of compounds rather than by clinical trials [Evidence: mechanistic] [S4, high] [S5, high]. The clinical corollary used at the bedside, that an agent whose target complex is long-lived cannot be titrated by stopping the infusion, follows mechanically and is reflected in the preference for short-acting agents where rapid reversibility matters [Evidence: expert consensus] [S1, high] [S3, moderate].

## 14. Non-biological realization
Lease or lock duration: how long an injected context, a cached binding or an acquired lock persists after the request that created it has gone, so that the system's behaviour continues to reflect an input that is no longer being supplied. The transferable properties are that the lifetime is independent of how tightly the binding was acquired and that releasing the input does not release the effect. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
For reversible binding L + R <-> LR with association rate constant kon and dissociation rate constant koff: K_D = koff/kon and the residence time is t_res = 1/koff, the mean lifetime of the complex. After an abrupt fall in free ligand concentration to zero, occupancy decays as f_occ(t) = f_occ(0)·exp(-koff·t), so the time to half-recovery of free target is ln2/koff and is independent of K_D. With exposure decaying at rate k_el, occupancy follows the slower process, and the effective duration is governed by min(koff, k_el); the equilibrium treatments used elsewhere in the module require koff·t_obs >> 1, which is the formal statement of the validity limit this class imposes on Schild analysis and on IC50 determination [S4, high] [S5, high] [S7, high].

## 16. Parameters and ranges
- dissociation rate constant of the ligand-target complex | koff | pair- and condition-specific; the quantity residence time inverts | per second | [S4, high]
- mean lifetime of the complex | t_res | 1/koff; seconds for many small molecules, hours or longer for slow dissociators | s | [S4, high]
- association rate constant, the other half of the pair | kon | pair-specific, in concentration-time units | per mol/L per second | [S4, high]
- equilibrium dissociation constant, which residence time does not determine | K_D | koff/kon; two ligands with equal values can differ in residence time by orders of magnitude | mol/L | [S4, high]
- condition for an equilibrium treatment such as Schild analysis or a standard IC50 to be valid | koff·t_obs | much greater than 1 | dimensionless | [S5, high]
- antagonist dissociation constant whose Schild estimate this class can invalidate | K_B | per antagonist-target pair, in concentration units | mol/L | [S7, high]
- blood half-life of a short-acting intravenous beta-1 blocker, the pharmacokinetic clock it competes with in the shock case | t_half_esmolol | about 9 | min | [S3, moderate]

## 17. Computational realization
A `ResidenceTime` record `{ligand_ref, target_ref, koff, kon, t_res, temperature, conditions, method, window, is_lower_bound}` attached to the pair, with duration-of-action computed as a function of both this and the exposure decay rate. RT04 (type and unit checker) enforces reciprocal-time units on koff and time units on the residence time (A34, A42); RT05 (semantic validator) refuses an equilibrium treatment, including Schild analysis and an uncorrected IC50, when koff times the observation window is not large, and refuses a value without temperature and conditions; RT07 (plan composer) computes offset of effect from the slower of complex dissociation and exposure decay, not from half-life alone; RT09 (assurance kernel) treats a long residence time as reduced reversibility when weighing a high-consequence action; RT11 (monitor) expects effect to persist after exposure falls and does not read that persistence as a dosing error. [authoring judgment]

## 18. Predicate roles
No predicate in this release names this class in its source basis. The class is needed by P007 ActionAdmissible and the reversibility judgment behind it, since an agent whose effect cannot be withdrawn quickly changes what is admissible; by P017 ReassessmentRequired, because an effect persisting after withdrawal is expected rather than anomalous; and by P013 ReplayValid, since a potency value replayed without its incubation time is not the same measurement [S8, high].

## 19. Executable check
`residence_time_valid(record)` requires the pair, the dissociation rate constant with units and uncertainty, the temperature and conditions, the method and the observation window. It refuses a residence time quoted without conditions; refuses to report a value exceeding the observation window as anything other than a lower bound; refuses to apply an equilibrium model to a pair whose complex does not equilibrate within the modelled interval; and refuses to predict offset of effect from the agent's elimination half-life alone when the complex lifetime is longer.

## 20. Falsifier
If, after complete removal of free ligand, target occupancy fell with a time course unrelated to the independently measured dissociation rate constant, and not explained by rebinding or target turnover, the reciprocal-rate account of complex lifetime would be wrong for that pair. At class level: if duration of action always tracked exposure decay regardless of measured dissociation rates, the definition's claim that residence time can set duration independently of affinity would be unsupported.

## 21. Competency questions
- When this agent is stopped, how quickly does the effect at its target disappear?
- Is a reported potency value valid for the exposure duration this patient will actually receive?
- Does this pair equilibrate fast enough for an equilibrium analysis of competition to be used at all?

## 22. Axiom bindings
- A01 Contextualized identity: the value inherits the temperature, conditions and method it was measured under.
- A34 Semantic determinacy: rate constants and lifetimes need declared units and value domains, including the lower-bound case.
- A42 Measurement determinacy: a rate constant is a measurement record and carries quantity kind, value, unit and uncertainty.
- A56 Regime awareness: a long residence time puts the system outside the reversible equilibrium regime the module's other models assume.

## 23. Source register
- S1: Ritter JM, Flower RJ, Henderson G, Loke YK, MacEwan D, Robinson E and Fullerton J, 2023, Rang and Dale's Pharmacology, 10th edition, Elsevier; chapters on how drugs act and on drug antagonism (chapter and page to confirm); not opened in this session.
- S2: Brunton LL and Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; pharmacodynamics and adrenergic antagonist chapters (edition and page to confirm); not opened in this session.
- S3: United States prescribing information for esmolol hydrochloride, available via DailyMed; cited for a blood half-life of about 9 minutes; label not opened in this session, so graded moderate.
- S4: Copeland RA, Pompliano DL and Meek TD, 2006, Drug-target residence time and its implications for lead optimization, Nature Reviews Drug Discovery 5(9):730 to 739.
- S5: Copeland RA, 2016, The drug-target residence time model: a 10-year retrospective, Nature Reviews Drug Discovery 15(2):87 to 95; cited for rebinding, target turnover and measurement limits.
- S6: Rowland M and Tozer TN, 2011, Clinical Pharmacokinetics and Pharmacodynamics: Concepts and Applications, 4th edition, Lippincott Williams and Wilkins; clearance and critical illness chapters (edition and page to confirm); not opened in this session, graded moderate.
- S7: Arunlakshana O and Schild HO, 1959, Some quantitative uses of drug antagonists, British Journal of Pharmacology and Chemotherapy 14(1):48 to 58; cited for the equilibrium assumption this class limits.
- S8: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P007, P013 and P017.

## 24. Known gaps and limitations
Release finding: the definition gives residence time as 1/koff, the mean complex lifetime measured in dilute conditions, but the quantity that governs duration in tissue includes rebinding, and the two can differ substantially; the record keeps the definition and records the gap in field 9, since no "functional residence time" class exists in this release. Second finding: the definition says residence time "can set duration of action independently of affinity", which is true and incomplete: duration follows the slower of complex dissociation and exposure decay, so the class cannot be used without a pharmacokinetic partner; the BCSOR:027 link to Elimination half-life BCSO:0578 carries this, and it is the only link in this record that crosses into M21. Third: the class invalidates the equilibrium treatments that Competitive antagonism BCSO:0537 and Half-maximal inhibitory concentration BCSO:0562 rest on, but no relation in this release expresses "limits the validity of", so that dependency is stated in field 3 and enforced only in the executable check. Fourth: target turnover can dominate complex lifetime, which makes the practical duration a property of the target's biology rather than of the complex; no relation connects this class to a turnover class, and none exists in M20.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0: coherent specification only, not independently reviewed or tested.
