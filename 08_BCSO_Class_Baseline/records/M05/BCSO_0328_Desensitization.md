---
id: BCSO:0328
label: Desensitization
module: M05
parent: BCSO:0064
constraints: A07, A20, A45
predicates: none
links:
  - BCSOR:121 BCSO:0312 | modulates: desensitization lowers the gain of the receiver's response
  - BCSOR:064 BCSO:0076 | maps to: desensitization is one mechanism of tolerance
  - BCSOR:111 BCSO:0147 | inhibits: the expected response to a maintained agonist dose is not obtained
  - BCSOR:019 BCSO:0579 | perturbed by: it is driven by continued exposure to the agonist
  - BCSOR:027 BCSO:0635 | moderated by: the receptor's phosphorylation, uncoupling and internalization state sets the loss
  - BCSOR:024 BCSO:0150 | causes: desensitization is one mechanism of nonresponse to a continued intervention
  - BCSOR:028 BCSO:0329 | manifests as: at the bedside, fading response is confused with intervention resistance
---
# BCSO:0328 Desensitization

## 1. Identity
ID BCSO:0328, label Desensitization, module M05 Stress, Adaptation & Compensation, parent BCSO:0064 Adaptation.
Definition: "A loss of responsiveness of a target, receiver or system during or after continuous or repeated agonist or messenger exposure, usually rapid and reversible."
RC-3.0 draft class, Tier 1. Development record; the release definition controls.

## 2. Ontological category
A process (a change in responsiveness over time), consistent with the parent Adaptation BCSO:0064, which is a process class. The resulting reduced responsiveness is a disposition, and the two should not be conflated. [authoring judgment]

## 3. Scope and distinctions
An instance names the receiver or target, the agonist, the exposure (concentration and duration), and the measured loss of response at constant input. The canonical instance is beta-adrenergic receptor desensitization: agonist-occupied receptors are phosphorylated by G protein-coupled receptor kinases (GRK2), bind beta-arrestin, uncouple from Gs and are internalized, with loss of cyclic AMP response over minutes to hours, followed by downregulation of receptor number over hours to days [S1, high] [S2, high].
- Tolerance BCSO:0076: the system-level reduced response needing more intensity for the same effect; desensitization is one of its mechanisms, alongside pharmacokinetic and counter-regulatory ones.
- Intervention resistance BCSO:0329: a heritable or persistent change in a target population; desensitization is rapid and reversible in the same system, which is the separating test.
- Sensitization BCSO:0330: the opposite direction.
- Adaptation BCSO:0064: the parent; desensitization is adaptation of a receiver's gain.
- Gain modulation BCSO:0631 (Tier 1, M22): modulatory change of a transfer slope by a separate signal; desensitization is self-induced by the agonist itself, which is the distinction.
- Receptor BCSO:0635 (Tier 1, M22): the entity whose state changes.

## 4. Necessary conditions
- Continued or repeated exposure to the agonist or messenger (remove the exposure requirement and this is not desensitization).
- A fall in response measured at constant input, so the loss is in the response, not in the input (distinguishing it from falling concentration).
- Usually recovery of response after withdrawal: reversibility is part of the definition and separates this class from resistance.

## 5. Required attributes
- `receiver_ref`, `agonist_ref`, `exposure` (concentration or dose and duration), `response_before` and `response_after` at matched input, `onset_time`, `recovery_time`, `mechanism` (uncoupling, internalization, downregulation), `population_context` (A45), `time` (A02).

## 6. Connections
- is_a BCSO:0064 Adaptation (parent).
- modulates (BCSOR:121) BCSO:0312 Gain: the receiver's input-output slope falls.
- maps to (BCSOR:064) BCSO:0076 Tolerance: desensitization is one mechanism of tolerance.
- inhibits (BCSOR:111) BCSO:0147 Expected response: the predicted effect of a maintained dose is not obtained.
- perturbed by (BCSOR:019) BCSO:0579 Exposure: continued exposure is the driver.
- moderated by (BCSOR:027) BCSO:0635 Receptor: phosphorylation, arrestin binding, internalization and receptor number set the magnitude.
- causes (BCSOR:024) BCSO:0150 Nonresponse: asserted under the mechanistic model named in field 8 (A14).
- manifests as (BCSOR:028) BCSO:0329 Intervention resistance: clinically the two look alike and must be separated by the reversibility test.
- Incoming: Catecholamine tachyphylaxis in shock is read through this class; Sensitization BCSO:0330 is its mirror.

## 7. Domain profile bindings
Tachyphylaxis has clinical currency but no clean code that matches this class; the mechanism terms (receptor internalization, downregulation) are GO-level cell-biology concepts rather than clinical codes, and binding is left to each profile [authoring judgment].

## 8. Physiological exemplar
Beta-adrenergic signalling: agonist occupancy recruits GRK2, which phosphorylates the receptor; beta-arrestin binding uncouples it from Gs within seconds to minutes (homologous desensitization), followed by internalization over minutes to tens of minutes and by downregulation of receptor number over hours (reduced receptor mRNA and protein) [S1, high] [S2, high]. In heart failure, chronic sympathetic drive produces beta-1 receptor downregulation of roughly half and GRK2 upregulation, with reduced inotropic response to beta agonists [S3, high]. In septic shock, catecholamine responsiveness falls with prolonged infusion, a clinical tachyphylaxis for which receptor uncoupling and downregulation are part of the proposed mechanism, together with nitric oxide-mediated vascular hyporesponsiveness, acidaemia and relative vasopressin and cortisol deficiency [S4, moderate] [S5, moderate].

## 9. Failure and pathophysiology
The reasoning failure is escalation without re-diagnosis: a dose that is no longer working is raised, which increases exposure and can deepen the desensitization, while the alternative mechanisms (hypovolaemia, acidaemia, vasopressin deficiency, tamponade) go unexamined. A20 makes the nonresponse a reassessment obligation rather than a reason to climb the curve [S4, moderate] [authoring judgment]. The second failure is reading a fading response as disease progression when the target rather than the disease has changed.

## 10. Observables and measurement
Measured as a fall in effect at matched input: in the pressor case, the noradrenaline dose in micrograms per kg per minute needed to hold MAP at 65 mmHg, rising over hours at constant illness severity; experimentally, as a fall in agonist-stimulated cyclic AMP per unit agonist, or a right shift and fall in E_max of the concentration-response curve [S2, high] [S4, moderate]. The input must be verified, since a falling response with falling plasma concentration is a pharmacokinetic change, not desensitization.

## 11. Temporal behaviour
Three overlapping phases: uncoupling in seconds to minutes, internalization in minutes to about an hour, downregulation over hours to days; recovery follows the reverse order, with receptor resynthesis taking hours to days [S1, high] [S2, high]. Reversibility over this horizon is the practical test against resistance.

## 12. Clinical reasoning use
Question: has the target stopped responding, or has the disease worsened, or has exposure fallen? The error from ignoring the class is attributing a rising vasopressor requirement entirely to worsening shock, and the error from over-applying it is excusing a genuine deterioration as tachyphylaxis [S4, moderate].

## 13. Intervention and pharmacological evidence
In septic shock, vasopressin is added to noradrenaline rather than escalating noradrenaline alone, which acts at a different receptor and does not share its desensitization; the Surviving Sepsis Campaign suggests adding vasopressin when noradrenaline requirements remain high [Evidence: guideline] [S6, high]. VASST compared noradrenaline plus vasopressin with noradrenaline alone and found no overall mortality difference, so adding a second receptor system is a dose-sparing strategy rather than a proven survival benefit [Evidence: RCT] [S7, high]. Corticosteroids restore vascular catecholamine responsiveness and reduce the time to shock reversal [Evidence: RCT] [S8, high]. Intermittent rather than continuous dosing is the general pharmacological countermeasure to desensitization, as with beta-2 agonists in asthma [Evidence: mechanistic] [S2, high].

## 14. Non-biological realization
Automatic gain reduction to persistent inputs, as in sensory habituation or in an alert system that suppresses a repeated signal. Mapping kind: control; TM0. [authoring judgment]

## 15. Mathematical representation
Receptor-state model: R_active' = −k_d(A) R_active + k_r (R_total − R_active), where A is agonist concentration, k_d the agonist-driven desensitization rate and k_r the resensitization rate; at constant A the active fraction settles at k_r/(k_r + k_d(A)) [S2, high]. The observable consequence on the response function of BCSO:0314 is a fall in E_max proportional to the active fraction, plus a right shift of EC50 where receptor reserve is lost: E(C, t) = E_max * phi(t) * C^n / (EC50^n + C^n), with phi(t) = phi_inf + (1 − phi_inf) e^(−t/tau_d) for a maintained exposure [authoring judgment]. In the loop, the fall in phi is a fall in loop gain L (BCSO:0313), so the dose needed to hold a MAP target rises as 1/phi.

## 16. Parameters and ranges
- noradrenaline dose range, titrated (weight-based bedside range from common practice, not stated on the US label, which doses 8 to 12 then 2 to 4 microgram/min) | D_NA | 0.01 to 1 (higher doses used in refractory shock) | microgram per kg per min | [authoring judgment]
- MAP target in septic shock | MAP_target | 65 | mmHg | [S6, high]
- time constant of agonist-induced uncoupling | tau_uncouple | seconds to minutes | min | [S1, high]
- time constant of receptor internalization | tau_internal | about 10 to 60 | min | [S2, high]
- time scale of receptor downregulation | tau_down | hours to days | h | [S2, high]
- beta-1 receptor density reduction in chronic heart failure | dR_beta1 | about 50 | percent of control | [S3, high]
- residual response fraction at maintained exposure | phi_inf | k_r / (k_r + k_d(A)) | dimensionless | [S2, high]

## 17. Computational realization
A `Desensitization` assertion over an exposure interval: receiver, agonist, matched-input response series, fitted phi(t), mechanism, reversibility evidence. RT05 computes the dose required per unit effect over time and flags a monotone rise at constant illness severity; RT07 raises the A20 reassessment obligation when a maintained exposure produces a falling response, rather than recommending escalation; RT08 offers a different-target option (vasopressin, steroid) instead of climbing the same curve (P018 MechanismMatched). [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class. It is a principal trigger of P017 ReassessmentRequired (nonresponse after adequate exposure) and feeds P002 Compensated indirectly, since external pressor support is not compensation unless the profile says so. [authoring judgment]

## 19. Executable check
`desensitization(receiver, agonist, series)` returns TRUE, FALSE or UNKNOWN with the fitted response fraction. It refuses TRUE when the input (plasma concentration or infusion rate per kg) was not held constant or verified, refuses TRUE without at least two matched-input response measurements, and returns UNKNOWN rather than TRUE when illness severity also changed over the interval (confounded, A12).

## 20. Falsifier
If response at matched input did not recover after a declared washout of several multiples of the resensitization time constant, the change is not desensitization in this class's sense and should be classified as resistance or as structural loss. If agonist-stimulated response per receptor were unchanged while receptor number and coupling were unchanged, the mechanistic account in field 8 is wrong for that system.

## 21. Competency questions
- Is the falling response due to the target, the exposure, or the disease?
- How long after withdrawal does responsiveness return, and does it return fully?
- Should the next step raise the dose, change the target, or re-open the differential?

## 22. Axiom bindings
- A07 Compensation distinction: raising a dose to hold output while responsiveness falls preserves output without resolving the deficit, and does not entail recovery.
- A20 Nonresponse reassessment: adequate exposure followed by falling response creates a reassessment obligation for mechanism, diagnosis and implementation.
- A45 Reference contextuality: the matched-input comparison needs a declared baseline, population and method.

## 23. Source register
- S1: Lefkowitz RJ, 1998, G protein-coupled receptors III: new roles for receptor kinases and beta-arrestins in receptor signaling and desensitization, Journal of Biological Chemistry 273(30):18677 to 18680, doi:10.1074/jbc.273.30.18677.
- S2: Brunton LL, Knollmann BC and Hilal-Dandan R (editors), 2017, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 13th edition, McGraw-Hill; receptor desensitization, downregulation and tachyphylaxis; edition and page to confirm.
- S3: Bristow MR et al., 1982, Decreased catecholamine sensitivity and beta-adrenergic-receptor density in failing human hearts, New England Journal of Medicine 307(4):205 to 211, doi:10.1056/NEJM198207223070401.
- S4: Levy B, Fritz C, Tahon E, Jacquot A, Auchet T and Kimmoun A, 2018, Vasoplegia treatments: the past, the present, and the future, Critical Care 22(1):52, doi:10.1186/s13054-018-1967-3.
- S5: Lambden S, Creagh-Brown BC, Hunt J, Summers C and Forni LG, 2018, Definitions and pathophysiology of vasoplegic shock, Critical Care 22(1):174, doi:10.1186/s13054-018-2102-1.
- S6: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143, doi:10.1097/CCM.0000000000005337.
- S7: Russell JA et al., 2008, Vasopressin versus norepinephrine infusion in patients with septic shock (VASST), New England Journal of Medicine 358(9):877 to 887, doi:10.1056/NEJMoa067373.
- S8: Annane D et al., 2018, Hydrocortisone plus fludrocortisone for adults with septic shock (APROCCHSS), New England Journal of Medicine 378(9):809 to 818, doi:10.1056/NEJMoa1705716.

## 24. Known gaps and limitations
The definition covers receptor-level and system-level loss of responsiveness in one class, but the system-level clinical phenomenon in shock (catecholamine tachyphylaxis) is multifactorial: nitric oxide-mediated vasoplegia, acidaemia, vasopressin and cortisol deficiency contribute alongside receptor desensitization, and attributing a rising pressor requirement to this class alone is not supported [S4, moderate] [S5, moderate]. The class is parented under Adaptation, which carries a connotation of improved fit; desensitization protects against overstimulation but is maladaptive under therapeutic agonism, and the parent should not be read as a benefit claim. Relation wished for: "self-induced by / induces in itself", to distinguish agonist-driven desensitization from modulation by a separate signal, which BCSOR:121 does not capture.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
