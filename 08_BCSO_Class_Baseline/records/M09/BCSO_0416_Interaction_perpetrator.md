---
id: BCSO:0416
label: Interaction perpetrator
module: M09
parent: BCSO:0173
constraints: A14, A34
predicates: none
links:
  - BCSOR:110 BCSO:0574 | role of: the perpetrator role is borne by an administered agent (an inhibitor, inducer or receptor antagonist)
  - BCSOR:110 BCSO:0188 | role of: the perpetrator role can be borne by a clinical condition, such as shock lowering hepatic blood flow
  - BCSOR:003 BCSO:0408 | the perpetrator participates in a pharmacokinetic interaction as the cause of the victim's changed exposure
  - BCSOR:003 BCSO:0407 | the perpetrator participates in a pharmacodynamic interaction as the cause of the victim's changed effect
  - BCSOR:121 BCSO:0577 | modulates: the commonest perpetrator action is to change the victim's clearance, a parameter, without supplying any effect of its own
---
# BCSO:0416 Interaction perpetrator

## 1. Identity
ID BCSO:0416, label Interaction perpetrator, module M09 Intervention & Treatment Logic, release parent BCSO:0173 Role.
Release definition (RC-3.0 draft, Tier 2): "Role of the agent or state that causes an alteration in another agent's exposure or effect."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A role: realized only within a declared interaction, borne by an agent or a state. Parent Role fits; the same drug can be perpetrator in one pair and victim in another [S2, high]. [authoring judgment]

## 3. Scope and distinctions
An instance names the bearer, the interaction, the victim, the pathway, and the perpetrator's strength. Paroxetine is a strong CYP2D6 inhibitor and so a perpetrator for metoprolol, a sensitive CYP2D6 substrate [S2, high]; rifampicin is a strong CYP3A inducer [S2, high]; shock, by lowering hepatic blood flow, is a state perpetrator for high-extraction drugs [S4, moderate].
- Interaction victim BCSO:0417: the complementary role. Test: whose exposure or effect is changed?
- Inhibitor BCSO:0540 and Antagonist BCSO:0518: mechanism roles at a target. A perpetrator is defined by its effect on another agent; an inhibitor of an enzyme becomes a perpetrator only when a victim depends on that enzyme.
- Etiologic factor BCSO:0083: causes a disease; a perpetrator causes a change in another agent's disposition or effect.
- Agent-condition interaction BCSO:0411: the interaction in which a condition bears this role.

## 4. Necessary conditions
- A declared interaction with a victim.
- A mechanism through which the bearer changes the victim's exposure or effect (enzyme, transporter, binding, blood flow, receptor).
- Presence of the bearer at an effective level over an interval overlapping the victim's.

## 5. Required attributes
- `bearer_ref` (agent or state), `interaction_ref`, `victim_ref`, `pathway` (enzyme or transporter name, receptor, organ flow), `mechanism` (inhibition, induction, displacement, flow change, receptor antagonism), `strength` class with its basis (AUC ratio of an index substrate), `onset` and `offset` (induction takes days, inhibition is fast), `dose_dependence`.

## 6. Connections
- is_a Role BCSO:0173 (release parent, M11).
- role of (BCSOR:110) BCSO:0574 Administered agent: paroxetine, rifampicin, a beta-blocker.
- role of (BCSOR:110) BCSO:0188 Clinical condition: shock, renal or hepatic failure.
- participates in (BCSOR:003) BCSO:0408 Pharmacokinetic interaction.
- participates in (BCSOR:003) BCSO:0407 Pharmacodynamic interaction: chronic metoprolol as perpetrator blunting noradrenaline's beta-1 effect.
- modulates (BCSOR:121) BCSO:0577 Clearance: the parameter most perpetrators act on.

## 7. Domain profile bindings
Not warranted: perpetrator status is a role in a pair, which drug-interaction knowledge bases encode as pair entries rather than as a coded concept.

## 8. Physiological exemplar
In the shock case two perpetrators coexist. Chronic metoprolol is a pharmacodynamic perpetrator: it blunts the heart-rate and inotropic response to noradrenaline and to hypovolaemia [S3, high]. Shock itself is a pharmacokinetic perpetrator: reduced hepatic and renal perfusion lowers the clearance of high-extraction and renally cleared drugs [S4, moderate]. Metoprolol is also a victim in another pair: its exposure rises with a strong CYP2D6 inhibitor [S2, high].

## 9. Failure and pathophysiology
Failures: missing the perpetrator because it was started elsewhere (an inhibitor added by another prescriber); ignoring offset times (an inducer's effect wanes over about two weeks after stopping, so a victim dose raised during induction becomes toxic later) [S3, high]; and missing state perpetrators because interaction checkers look only at drug pairs [authoring judgment].

## 10. Observables and measurement
Perpetrator strength is measured by the AUC ratio of a sensitive index substrate with and without the perpetrator: strong inhibitor at least 5-fold, moderate 2 to under 5-fold, weak 1.25 to under 2-fold; strong inducer reduces AUC by 80 percent or more [S2, high] [S5, high].

## 11. Temporal behaviour
Reversible inhibition starts and stops with the perpetrator's exposure; mechanism-based inhibition persists until new enzyme is made; induction develops and wanes over days to about two weeks [S3, high]. State perpetrators follow the state: clearance recovers as perfusion recovers [S4, moderate].

## 12. Clinical reasoning use
Question: which agent or state is changing this drug's exposure or effect, by how much, and when will that change start and stop? Ignoring the role loses the direction of an interaction, so management is applied to the wrong drug; the why_needed draft (directionality for prediction and management) holds [S1, high].

## 13. Intervention and pharmacological evidence
Perpetrator strength classes by index-substrate AUC ratio are regulatory definitions used in labels [Evidence: guideline] [S5, high] [S2, high]. Management: stop or replace the perpetrator, or adjust the victim's dose for the duration of the perpetrator's effect, including its offset [Evidence: mechanistic] [S3, high].

## 14. Non-biological realization
A noisy neighbour process on a shared host that consumes cache or I/O and so slows another service's processing (its "clearance" of requests). The release note names a process causing interference [S1, high]. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
For a reversible inhibitor of a pathway carrying fraction f_m of the victim's clearance, the victim's AUC ratio is AUC_i/AUC = 1 / ( f_m/(1 + [I]/K_i) + (1 − f_m) ) [S6, high]. Perpetrator strength is the term 1 + [I]/K_i (inhibition) or the fold induction of the pathway; the victim's sensitivity is f_m (BCSO:0417).

## 16. Parameters and ranges
- AUC increase of a sensitive index substrate defining a strong inhibitor | R_strong | at least 5 | fold | [S5, high]
- AUC increase defining a moderate inhibitor | R_mod | 2 to under 5 | fold | [S5, high]
- AUC increase defining a weak inhibitor | R_weak | 1.25 to under 2 | fold | [S5, high]
- AUC reduction of a sensitive index substrate defining a strong inducer | R_ind_strong | at least 80 | percent | [S5, high]
- inhibitor strength term | I_term | 1 + [I]/K_i | dimensionless | [S6, high]

## 17. Computational realization
A role assignment inside an `Interaction` record (`perpetrator: {bearer, pathway, mechanism, strength, onset, offset}`). RT08 (planner) checks a proposed agent against active victims and an active perpetrator against proposed victims; RT11 (monitor) schedules victim dose review at perpetrator start and at its offset time; RT05 (semantic validator) refuses an interaction record without a direction. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names the perpetrator role; it reaches P007 ActionAdmissible through the contraindication and safety terms of the interaction it bears.

## 19. Executable check
`assign_roles(interaction)` refuses an interaction without exactly identified perpetrator and victim roles (mutual interactions get both roles on both agents); refuses a perpetrator without a pathway or mechanism; refuses a strength class not grounded in an index-substrate ratio or labelled as judgment; and refuses to drop the perpetrator role at stop time when the mechanism has a declared offset (induction, mechanism-based inhibition).

## 20. Falsifier
If a drug classed as a strong CYP2D6 perpetrator did not raise the AUC of sensitive CYP2D6 substrates at least 5-fold at clinical doses, its role assignment here would be wrong.

## 21. Competency questions
- Which active agent or state is the perpetrator of this change, through which pathway?
- How strong is it, and when do its onset and offset occur?
- Which other active drugs are potential victims of it?

## 22. Axiom bindings
- A14 Causal-claim burden: the perpetrator is a causal role and must name its mechanism.
- A34 Semantic determinacy: roles, pathway and strength class are typed so checkers can compute direction.

## 23. Source register
- S1: BCSO-UBSRL RC-3.0 draft release, release_rc3/BCSO_classes_rc3_additions.csv, row BCSO:0416.
- S2: US Food and Drug Administration, Drug Development and Drug Interactions: Table of Substrates, Inhibitors and Inducers (fda.gov); access date to confirm.
- S3: Brunton LL and Knollmann BC (eds), 2023, Goodman & Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill, chapters on drug metabolism and adrenergic antagonists; edition and page to confirm.
- S4: Smith BS, Yogaratnam D, Levasseur-Franklin KE, Forni A and Fong J, 2012, Introduction to drug pharmacokinetics in the critically ill patient, Chest 141(5):1327 to 1336.
- S5: US Food and Drug Administration, 2020, Clinical Drug Interaction Studies: Cytochrome P450 Enzyme- and Transporter-Mediated Drug Interactions, Guidance for Industry (January 2020).
- S6: Rowland M and Matin SB, 1973, Kinetics of drug-drug interactions, Journal of Pharmacokinetics and Biopharmaceutics 1(6):553 to 567.

## 24. Known gaps and limitations
Release finding: the role exists but no relation joins a perpetrator to its victim; "perpetrator of / victim of" (agent-to-agent, scoped by interaction) is the relation wished for, and the Tier 1 record BCSO:0407 asked for it too. BCSOR:110 bears role / role of is used for bearer-to-role, and BCSOR:003 participates in for role-to-interaction. Parent Role (BCSO:0173) sits in M11 governance, where roles are mostly human or organizational; the pharmacological role is a different use of the same class. The inducer-offset time course is given qualitatively; no single number holds across inducers.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0.
