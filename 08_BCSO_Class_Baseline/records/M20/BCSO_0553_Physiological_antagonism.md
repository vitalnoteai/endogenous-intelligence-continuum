---
id: BCSO:0553
label: Physiological antagonism
module: M20
parent: BCSO:0551
constraints: A01, A16, A21, A38, A43
predicates: none
links:
  - BCSOR:008 BCSO:0027 | the opposition is defined at the level of a shared regulated variable, not at a shared site
  - BCSOR:013 BCSO:0529 | the opposing agent acts through its own target, which is not the target of the agent it opposes
  - BCSOR:126 BCSO:0116 | counteracts: the opposing agent is chosen because of the mechanism maintaining the deviation, not because it shares a receptor with it
  - BCSOR:025 BCSO:0156 | contributes to: in rescue use its purpose is to bring a critical variable back inside bounds while the primary mechanism persists
  - BCSOR:021 BCSO:0065 | compensates for: it substitutes for a compensatory response the system can no longer mount through the blocked or failed pathway
---
# BCSO:0553 Physiological antagonism

## 1. Identity
ID BCSO:0553, label Physiological antagonism, module M20 Pharmacodynamics & Modulation, RC-3.0 parent BCSO:0551 Pharmacological antagonism.
RC-3.0 definition: "Antagonism in which two agents act through distinct targets and pathways to produce opposing effects on the same system output."
Development record against the canonical RC-3.0 release; RC-2.2 is archived in archive/RC-2.2/.

## 2. Ontological category
A process, a subkind of Pharmacological antagonism BCSO:0551 whose individuating feature is where the opposition happens: at a shared system output rather than at a shared molecular locus. It is the only antagonism subkind in the release that is defined at the level of a regulated variable, which is what makes it the bridge between this module and the control vocabulary of M03. [authoring judgment]

## 3. Scope and distinctions
An instance names both agents, their separate targets and the shared output: adrenaline opposing the vasodilatation and bronchoconstriction of histamine in anaphylaxis, through adrenoceptors rather than histamine receptors [S1, high] [S2, high]; glucagon opposing beta-blocker toxicity by raising cardiac cyclic AMP through the glucagon receptor, bypassing the blocked beta-1 receptor entirely [S3, moderate] [S4, moderate]; insulin and glucagon on blood glucose, the physiological pair that gives the class its name [S5, high].
- Competitive antagonism BCSO:0537 and Non-competitive antagonism BCSO:0546: opposition at the agonist's own target. Here there is no shared target, so there is no dose ratio, no pA2 and no Schild analysis; attempting one is a category error [S6, high].
- Functional antagonism (BCSO:0561, Tier 3): opposition through shared downstream signalling within the same cell or system. The distinction from this class is how far upstream the two paths converge: physiological antagonism converges only at the system output, functional antagonism inside a shared pathway. The boundary is a matter of the declared scale and is often arbitrary, which field 24 records.
- Chemical antagonism (BCSO:0559, Tier 3): the agents combine with each other, so neither reaches a target.
- Physiological antagonism is not the same as an antidote: many antidotes work by chemical neutralisation or by competitive block, and only some are physiological antagonists.
- Counter-regulatory signalling BCSO:0311: the endogenous version of the same arithmetic. Physiological antagonism is its pharmacological case, and a record should say whether the opposing arm is endogenous or administered.
- Sub-additivity BCSO:0426 and Additivity BCSO:0410: quantitative combination findings. Opposing effects on a shared output will show as sub-additivity, but the mechanistic claim here is the independent-target route, not the deviation from a reference model.

## 4. Necessary conditions
- Two agents with distinct targets, demonstrated rather than assumed: a shared target makes the process one of the same-target kinds.
- A declared shared output, with an observable and a unit, on which the two effects have opposite signs (A43).
- Both pathways functional. If the opposing agent's own pathway is also impaired, the antagonism fails, which is the class's chief clinical vulnerability.
- Declared directionality: which agent's effect is being opposed, since the relation is symmetric in mechanism but asymmetric in intent (A16).

## 5. Required attributes
- `agent_a_ref` with `target_a_ref`, `agent_b_ref` with `target_b_ref`, `shared_output` with observable and unit, `sign` of each contribution, `intent` (which effect is being opposed), `magnitude` of each effect at the exposures in use, `system_ref`, `time` courses of both, `pathway_integrity` flags for both routes.

## 6. Connections
- is_a BCSO:0551 Pharmacological antagonism (release parent).
- has target (BCSOR:008) BCSO:0027 Regulated variable: the opposition is defined on a regulated variable, mean arterial pressure, heart rate, airway calibre or blood glucose, and not on any molecular entity; this is the link that makes the class legible to the control vocabulary.
- acts through (BCSOR:013) BCSO:0529 Pharmacological target: each agent reaches the shared output through its own target, so the record must name two targets and must not merge them.
- counteracts (BCSOR:126) BCSO:0116 Mechanism: the agent is chosen because of the mechanism maintaining the deviation, for example histamine-mediated vasodilatation or beta-receptor blockade, which it opposes without engaging that mechanism's own target.
- contributes to (BCSOR:025) BCSO:0156 Stabilized state: in rescue use, the aim is a bounded state in which deterioration has stopped, while the primary mechanism, the ingested beta-blocker or the released histamine, continues until it is cleared.
- compensates for (BCSOR:021) BCSO:0065 Compensation: where the system's own compensatory arm is blocked, as in beta-blocker toxicity, the opposing agent substitutes for a compensation the patient can no longer mount, which is why this class sits on the path from a diagnosed mechanism to an action.
- Incoming: Pharmacological antagonism BCSO:0551 is the genus; Counter-regulatory signalling BCSO:0311 is its endogenous analogue; Physiological antagonism is one route by which Function substitution BCSO:0403 is achieved pharmacologically.

## 7. Domain profile bindings
Not warranted: no terminology codes a two-agent opposition defined on a shared physiological output, and coding the agents or the outcome separately loses exactly the relation this class asserts. [authoring judgment]

## 8. Physiological exemplar
Beta-blocker poisoning in a patient who is bradycardic and hypotensive. The beta-1 receptor, through which the baroreflex would raise rate and contractility, is competitively blocked, so catecholamines, endogenous or infused, are working against an occupied site. Glucagon acts at the glucagon receptor, a separate G protein-coupled receptor on cardiac myocytes, and raises cyclic AMP through it, producing inotropy and chronotropy without touching the beta-1 receptor at all: the opposition is at the level of cardiac output and blood pressure, and the blockade is bypassed rather than reversed [S3, moderate] [S4, moderate] [S1, high]. The companion case in the shared exemplar is the reverse question: in haemorrhagic shock a patient on chronic metoprolol has a blunted heart-rate response at a 15 to 30 percent blood volume loss, and the management options divide exactly along this class's boundary, either surmount the block with more catecholamine, which is competitive antagonism and works in principle, or bypass it through another pathway, which is physiological antagonism [S7, high] [S6, high]. Anaphylaxis is the third standard case: adrenaline is first-line because its alpha-1 vasoconstriction and beta-2 bronchodilatation oppose histamine's effects on the same outputs through different receptors, which antihistamines, acting at the histamine receptor, cannot do quickly enough [S2, high].

## 9. Failure and pathophysiology
Physiological antagonism fails when the bypass pathway is itself compromised: glucagon needs responsive myocardium and an intact cyclic AMP machinery, and adrenaline needs vascular smooth muscle that can constrict, which is not guaranteed in late shock or profound acidosis [S1, high] [S8, moderate]. It fails selectively when the two agents' effects on the shared output have different time courses, so a short-acting rescue agent leaves a gap before the primary agent is cleared, which is why infusions rather than boluses are often needed [S4, moderate]. And it has a cost the same-target kinds do not: because the bypass pathway has its own effects elsewhere, opposing one output imposes new effects on others, so the antagonism is never clean (A38, goal plurality) [S1, high].

## 10. Observables and measurement
The observable is the shared output itself, measured in its own units: mean arterial pressure in mmHg, heart rate per minute, FEV1 or peak flow in L/min, blood glucose in mmol/L [S2, high] [S5, high]. The measurement that establishes the class, rather than the effect, is the demonstration of two distinct targets, usually from independent pharmacology rather than from the case: in the case itself the inference is that a response occurred while the first agent's target was known to be blocked [S6, high]. Limits: there is no antagonism constant to measure; the magnitude is read as the net change in the shared output, so it depends on both agents' exposures and on the state of both pathways, and the counterfactual is unavailable in a patient [authoring judgment].

## 11. Temporal behaviour
Each arm has its own time course and the net output follows their sum. Adrenaline's vascular effect is within a minute of intravenous or intramuscular administration and decays over minutes [S2, high]; glucagon's inotropic effect in beta-blocker poisoning begins within minutes and is short-lived, so an infusion is used [S4, moderate]; the opposed agent, an ingested beta-blocker, may persist for hours, so the mismatch of time scales is the defining temporal feature of the class and the reason rescue must be maintained rather than given once [S3, moderate].

## 12. Clinical reasoning use
Question: must this pathway be unblocked, or can the output be defended through another pathway? That is the choice the class names, and it is the question that connects a diagnosed mechanism to an available action when the mechanism's own target is unavailable. Ignoring the class produces persistence with a surmountable-looking strategy against an occupied receptor, and it also produces the opposite error, bypassing a block that more agonist would have overcome, at the cost of the bypass agent's own effects [S6, high] [S1, high]. The class also disciplines the record: because the opposition is at an output, the output and its target range must be declared, or "opposing effects" is not checkable [S9, high].

## 13. Intervention and pharmacological evidence
Intramuscular adrenaline is first-line in anaphylaxis in every major guideline, and the mechanistic account is physiological antagonism of mediator effects on vascular tone and airway calibre [Evidence: guideline] [S2, high]. High-dose glucagon is recommended for beta-blocker poisoning with cardiogenic shock, on mechanistic reasoning and case series rather than randomised evidence, and the current focused update treats it as one of several options alongside high-dose insulin euglycaemic therapy and vasopressors [Evidence: expert consensus] [S4, moderate]. Vasopressors titrated to a mean arterial pressure target of 65 mmHg in septic shock are guideline practice and are physiological antagonists of the vasodilatory mediators of sepsis, acting through adrenoceptors rather than through those mediators' receptors [Evidence: guideline] [S9, high]. The general claim that bypassing a block through a distinct pathway imposes that pathway's own effects is mechanistic [Evidence: mechanistic] [S1, high].

## 14. Non-biological realization
Two controllers pushing the same variable in opposite directions through independent actuators: a thermostat and an open window, or a rate limiter and a retry loop acting on the same queue depth. The translation keeps the class's two lessons, that the net is the sum of two independent contributions and not a property of either, and that each actuator has effects on variables the other does not touch, so the opposition is never confined to the shared output. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Let y be the shared regulated variable and let the two agents contribute through independent paths: y = y0 + f_A(C_A) - f_B(C_B), with f_A and f_B each a concentration-response relationship at its own target with its own EC50 and E_max. Opposition means the two contributions have opposite sign on y; the net effect at any moment is their algebraic sum, and the condition for restoring y to a target range y* is f_B(C_B) >= f_A(C_A) - (y* - y0). Three consequences follow and distinguish this class from same-target antagonism: there is no dose ratio, since no occupancy is shared; the required opposing exposure depends on the opposed agent's current effect rather than on its concentration relative to a shared K_D; and because each f carries its own ceiling, the opposition has a maximum set by the weaker pathway's E_max, not by relative affinity [S6, high] [S1, high].

## 16. Parameters and ranges
- half-maximal effective concentration of each arm at its own target | EC50 | agent- and target-specific, one per pathway | mol/L | [S6, high]
- attainable maximum of each arm on the shared output | E_max | path-specific; the opposition is bounded by the weaker pathway's value | response units of the declared output | [S6, high]
- mean arterial pressure target against which a pressor opposes vasodilatory mediators in septic shock | MAP_target | 65 | mmHg | [S9, high]
- intramuscular adrenaline dose for an adult in anaphylaxis | D_adrenaline | 0.5 | mg | [S2, high]
- glucagon intravenous bolus used in beta-blocker poisoning with shock, before an infusion | D_glucagon | 3 to 10 | mg | [S4, moderate]
- blood loss at which the blocked chronotropic arm leaves an output that a bypass pathway must defend | L_classII | 15 to 30 | percent of blood volume | [S7, high]
- net change in the shared output produced by the two arms together | dy | f_B(C_B) - f_A(C_A) | units of the declared output | [S6, high]

## 17. Computational realization
A `PhysiologicalAntagonism` process record `{agent_a_ref, target_a_ref, agent_b_ref, target_b_ref, shared_output, unit, sign_a, sign_b, intent, magnitudes, pathway_integrity, system_ref, t}`, modelled as two independent response functions summed on one variable rather than as a single interaction term. RT04 (type and unit checker) enforces that both contributions are expressed in the shared output's unit before they are summed (A43); RT05 (semantic validator) refuses the classification when the two targets are the same or are undeclared, and refuses an opposition with no shared output; RT07 composes the two response functions and returns the opposing exposure needed for a declared target range, with the ceiling of the weaker pathway as a bound; RT11 (monitor) carries the bypass pathway's own effects as a separate harm channel, since the opposition is not confined to the shared output (A21, A38); RT09 (assurance kernel) records that the primary mechanism persists, so withdrawal of the opposing agent restores the deviation and is not a recovery. [authoring judgment]

## 18. Predicate roles
No release predicate names this class. Physiological antagonism is the pharmacological form of function substitution and therefore bears directly on P002 Compensated: an output held inside bounds by an administered opposing agent is supported rather than compensated by the system's own means, which the compensation predicate must not conflate with recovery [S10, high]. It supplies the action for P018 MechanismMatched when the diagnosed mechanism's own target is unavailable, through the BCSOR:126 link to the mechanism opposed; and it is an input to P016 SafeAbstentionRequired in the negative sense that a bypass remains available when the direct route is blocked.

## 19. Executable check
`physiological_antagonism(agent_a, agent_b, output)` composes the two pathways and returns the net effect and the exposure needed to restore a declared range. It refuses the classification when both agents act at the same target; refuses to compute a dose ratio or a pA2 for this route, because no site is shared; refuses to sum contributions expressed in different units or on different outputs; refuses to report an opposition as adequate when the required effect exceeds the opposing pathway's own maximum; and refuses to treat a restored output as resolution of the primary mechanism.

## 20. Falsifier
If the opposing agent's effect were abolished by blockade of the opposed agent's target, the two are not acting through distinct pathways and the classification is wrong. If glucagon's inotropic effect in beta-blocker poisoning were abolished by beta-adrenoceptor blockade, which is the condition under which it is given, the mechanism attributed here would be false. At class level: if every opposition on a shared output turned out, on investigation, to converge at a shared target or a shared immediate pathway, the class would collapse into functional antagonism.

## 21. Competency questions
- Is the pathway through which this patient's response would normally come available, and if not, is there another pathway that reaches the same output?
- How much of the deviation can the opposing pathway correct before it reaches its own ceiling?
- What does the opposing agent do to outputs other than the one we are defending, and are those being monitored?

## 22. Axiom bindings
- A01 Contextualized identity: the opposition holds for two named agents, two named targets and one named output in a declared system.
- A16 Intervention rationale: the record must say which effect is being opposed and why, since the mechanism of the opposed agent is untouched.
- A21 Adverse response monitoring: the bypass pathway's own effects fall outside the shared output and must be monitored separately.
- A38 Goal plurality: defending one output through a second pathway trades against other outputs, so more than one objective is in play by construction.
- A43 Unit compatibility: opposing contributions are summed only in the shared output's own unit.

## 23. Source register
- S1: Ritter JM, Flower RJ, Henderson G, Loke YK, MacEwan D, Robinson E and Fullerton J, 2023, Rang and Dale's Pharmacology, 10th edition, Elsevier; chapters on drug antagonism, adrenergic transmission and histamine (chapter and page to confirm).
- S2: Cardona V et al., 2020, World Allergy Organization anaphylaxis guidance 2020, World Allergy Organization Journal 13(10):100472; first-line intramuscular adrenaline and adult dosing.
- S3: Kerns W, 2007, Management of beta-adrenergic blocker and calcium channel antagonist toxicity, Emergency Medicine Clinics of North America 25(2):309 to 331; glucagon mechanism and dosing (page range not independently verified).
- S4: Lavonas EJ et al., 2023, 2023 American Heart Association focused update on the management of patients with cardiac arrest or life-threatening toxicity due to poisoning, Circulation 148(16):e149 to e184; glucagon and alternatives in beta-blocker poisoning (recommendation class and dose range to confirm).
- S5: Brunton LL and Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; endocrine pancreas and glucose regulation chapters (edition and page to confirm).
- S6: Neubig RR, Spedding M, Kenakin T and Christopoulos A, 2003, International Union of Pharmacology Committee on Receptor Nomenclature and Drug Classification. XXXVIII. Update on terms and symbols in quantitative pharmacology, Pharmacological Reviews 55(4):597 to 606.
- S7: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; shock chapter, haemorrhage classes and beta-blockade as a confounder (chapter and page not verified).
- S8: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2):H305 to H318, doi:10.1152/ajpheart.1991.260.2.H305.
- S9: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S10: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P002, P016 and P018.

## 24. Known gaps and limitations
Release finding: the boundary between this class and Functional antagonism BCSO:0561 (Tier 3) is set by how far upstream the two pathways converge, which is a matter of the declared scale rather than of biology; cyclic AMP is a shared downstream node for glucagon and beta-1 signalling, so the glucagon case can be argued into either class, and the release gives no criterion. A profile must declare the level at which "the same system output" is read. Second finding: the parent chain places this class under an antagonism genus whose other subkinds all involve binding at the opposed agent's target; the genus-level link BCSOR:026 mediated by Binding does not hold here, and is qualified in BCSO:0551 field 24. Third: nothing in the release distinguishes an opposition that restores an output from one that merely blunts a response, although the clinical difference is large; Stabilized state BCSO:0156 carries part of this and the BCSOR:025 link uses it. Fourth: the class is the pharmacological case of Counter-regulatory signalling BCSO:0311, but no relation expresses "is the exogenous analogue of", so the parallel is prose. Wanted links: BCSOR:064 BCSO:0311 Counter-regulatory signalling as the endogenous counterpart, for which the mapping relations are the wrong family; BCSOR:033 BCSO:0561 Functional antagonism, Tier 3, for the boundary this record has to draw by hand.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0: coherent specification only, not independently reviewed or tested.
