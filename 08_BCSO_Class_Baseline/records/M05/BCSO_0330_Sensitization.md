---
id: BCSO:0330
label: Sensitization
module: M05
parent: BCSO:0064
constraints: A07, A21, A45
predicates: none
links:
  - BCSOR:121 BCSO:0312 | modulates: sensitization raises the gain of the receiver's response
  - BCSOR:019 BCSO:0579 | perturbed by: repeated, intermittent or withdrawn exposure drives it
  - BCSOR:027 BCSO:0635 | moderated by: receptor upregulation after deprivation sets supersensitivity
  - BCSOR:024 BCSO:0149 | causes: a sensitized response can appear as an adverse effect at an unchanged dose
  - BCSOR:030 BCSO:0328 | evidence against: a rising response at matched input counts against concurrent desensitization
  - BCSOR:025 BCSO:0036 | contributes to: progressive sensitization is a positive-feedback pattern across episodes
  - BCSOR:041 BCSO:0142 | requires precondition: withdrawal supersensitivity depends on the duration of prior exposure
---
# BCSO:0330 Sensitization

## 1. Identity
ID BCSO:0330, label Sensitization, module M05 Stress, Adaptation & Compensation, parent BCSO:0064 Adaptation.
Definition: "An increase in response to an agent or messenger after repeated or intermittent exposure, or after removal or deprivation of its stimulus (supersensitivity)."
RC-3.0 draft class, Tier 1. Development record; the release definition controls.

## 2. Ontological category
A process whose product is a raised responsiveness (a disposition). Parent Adaptation BCSO:0064 fits as a process class, but as with desensitization the parent should not be read as implying benefit. [authoring judgment]

## 3. Scope and distinctions
An instance names the receiver, the agent or messenger, the exposure pattern (repeated, intermittent or withdrawn), and the measured rise of response at matched input. Two mechanistically distinct families fall under the one definition: use-dependent sensitization from repeated intermittent exposure (kindling, behavioural sensitization to psychostimulants) and deprivation supersensitivity from removal of a stimulus (receptor upregulation after chronic antagonism or denervation) [S1, high] [S2, high].
- Desensitization BCSO:0328: the mirror class; a system can show both for different pathways at once.
- Sensitization BCSO:0330 versus Maladaptation BCSO:0075: a sensitized response that harms (withdrawal hypertension, kindled seizures) is both; this class names the gain change, BCSO:0075 the harm.
- Allostatic adaptation BCSO:0040: slow resetting of operating points; sensitization is a gain change at a target.
- Nociceptive sensitization (peripheral and central) is in scope as a receiver-level instance.

## 4. Necessary conditions
- A declared exposure history: repeated, intermittent, or withdrawn (continuous exposure usually produces the opposite).
- A rise in response measured at matched input, not a rise in input.
- Persistence beyond the immediate exposure, so a single acute potentiation is not sensitization.

## 5. Required attributes
- `receiver_ref`, `agent_ref`, `exposure_pattern` with interval and number of episodes, `response_before` and `response_after` at matched input, `mechanism` (receptor upregulation, synaptic potentiation, transcriptional change), `onset` and `decay` times, `population_context` (A45), `time` (A02).

## 6. Connections
- is_a BCSO:0064 Adaptation (parent).
- modulates (BCSOR:121) BCSO:0312 Gain: the response slope rises.
- perturbed by (BCSOR:019) BCSO:0579 Exposure: the pattern of exposure, not only its amount, is the driver.
- moderated by (BCSOR:027) BCSO:0635 Receptor: upregulated receptor number or increased coupling after deprivation.
- causes (BCSOR:024) BCSO:0149 Adverse effect: an unchanged dose can now overshoot, asserted with a declared mechanism (A14).
- evidence against (BCSOR:030) BCSO:0328 Desensitization: the two make opposite predictions at matched input.
- contributes to (BCSOR:025) BCSO:0036 Positive feedback: each episode lowers the threshold for the next, as in kindling.
- requires precondition (BCSOR:041) BCSO:0142 Intervention duration: withdrawal supersensitivity depends on how long the blocking agent was given.
- Incoming: Beta-blocker withdrawal rebound is read through this class.

## 7. Domain profile bindings
Not warranted: sensitization spans nociception, addiction and receptor upregulation, with no code that captures the common gain change.

## 8. Physiological exemplar
Beta-blocker withdrawal supersensitivity: chronic beta-blockade upregulates beta-adrenergic receptor number, so abrupt withdrawal leaves an increased response to endogenous catecholamines, with rebound tachycardia, hypertension and, in coronary disease, ischaemia or infarction; the effect appears within about 24 to 48 hours of stopping and subsides over days to about two weeks, which is why guidelines advise tapering [S2, high] [S3, high]. Central sensitization in pain: repeated C-fibre input raises dorsal horn excitability, so the same stimulus produces more response, and normally innocuous input becomes painful [S4, high]. Kindling: repeated subthreshold stimulation progressively lowers seizure threshold [S1, high].

## 9. Failure and pathophysiology
Two clinical failures. Stopping a chronic blocker abruptly, which converts a stable state into a hyperresponsive one; the risk is highest in coronary disease [S3, high]. And reading a greater-than-expected response as a dose error or as disease progression when the target's gain has risen, for example a patient whose beta-blocker was withheld on admission and who then responds excessively to an inotrope or to endogenous sympathetic drive [authoring judgment]. In the haemorrhage exemplar, a patient on chronic beta-blockade is doubly hazardous: blunted compensation while taking it, and a hyperadrenergic state if it is stopped during the admission [S3, high] [authoring judgment].

## 10. Observables and measurement
Measured as a rise in effect at matched input: heart rate and blood pressure response to a standard stimulus or agonist dose, mechanical and thermal pain thresholds in grams or degrees Celsius for nociceptive sensitization, stimulus intensity needed to evoke a response for kindling [S4, high] [authoring judgment].

## 11. Temporal behaviour
Deprivation supersensitivity develops over days of blockade and manifests within 24 to 48 hours of withdrawal, resolving over days to about two weeks [S2, high] [S3, high]. Use-dependent sensitization develops over repeated episodes separated by intervals and can persist for months, far outlasting the exposure [S1, high].

## 12. Clinical reasoning use
Question: has this patient's responsiveness risen since the dose was set, and why? The error from ignoring it is the abrupt withdrawal, and the error from the opposite direction is dismissing an exaggerated response as measurement error [S3, high].

## 13. Intervention and pharmacological evidence
Beta-blockers should be tapered rather than stopped abruptly in patients with coronary disease, because of withdrawal rebound [Evidence: guideline] [S5, high]. Perioperative continuation rather than interruption of chronic beta-blockade is recommended for the same reason [Evidence: guideline] [S5, high]. In pain, agents acting on central sensitization (gabapentinoids, ketamine as an NMDA antagonist) target the mechanism rather than the stimulus [Evidence: mechanistic] [S4, high].

## 14. Non-biological realization
Threshold lowering through repeated triggering: an alerting system whose detector threshold is lowered after each event, or a learned salience weight that grows with repeated co-occurrence. Mapping kind: control; TM0. [authoring judgment]

## 15. Mathematical representation
Mirror of the desensitization model: with sensitivity factor psi(t) multiplying the response function of BCSO:0314, E(C, t) = E_max * psi(t) * C^n / (EC50^n + C^n), psi > 1 after a sensitizing history and psi(t) = psi_0 + (psi_max − psi_0)(1 − e^(−t/tau_s)) during its development, decaying with time constant tau_decay after the history stops [authoring judgment]. Receptor-number account: psi scales with available receptor density R, so chronic antagonism that raises R by a factor rho raises the response to an agonist at fixed concentration by about rho while receptor reserve is not saturating [S2, high]. Episode-wise (kindling) form: threshold theta_{k+1} = theta_k − delta, a decreasing sequence across episodes, which is the discrete positive-feedback pattern linked to BCSO:0036 [S1, high].

## 16. Parameters and ranges
- interval after stopping chronic beta-blockade at which rebound appears | T_rebound | about 24 to 48 | h | [S3, high]
- duration over which withdrawal supersensitivity subsides | T_decay | days to about 14 | days | [S3, moderate]
- sensitivity multiplier on the response function | psi | above 1 (receptor-density dependent) | dimensionless | [S2, high]
- threshold decrement per kindling episode | delta | model and preparation specific | stimulus units per episode | [S1, moderate]
- recommended minimum taper period for chronic beta-blockade | T_taper | 1 to 2 weeks (practice varies) | weeks | [S5, moderate]

## 17. Computational realization
A `Sensitization` assertion over an exposure history: receiver, agent, pattern, matched-input response series, fitted psi, mechanism. RT05 tracks psi and adjusts expected response; RT07 compares observed with expected and attributes an overshoot to a gain change rather than to a dosing error when the history supports it; RT09 blocks an abrupt-stop order for an agent flagged as producing withdrawal supersensitivity unless a taper or an authorized exception is recorded (A17, A18); RT11 raises a monitoring obligation for the rebound window after any such stop (A21). [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class. It triggers P017 ReassessmentRequired through adverse or paradoxical response, and bears on P007 ActionAdmissible, since abrupt withdrawal of a sensitizing agent is a consequence-bearing action with a known hazard. [authoring judgment]

## 19. Executable check
`sensitization(receiver, agent, series)` returns TRUE, FALSE or UNKNOWN with the fitted sensitivity factor. It refuses TRUE when input was not matched between the compared responses, refuses TRUE from a single acute potentiation with no persistence evidence, and returns UNKNOWN when the exposure history is unknown, which is common on admission (A12).

## 20. Falsifier
If response at matched input did not rise after a declared sensitizing history, in a receiver where the proposed mechanism (receptor upregulation, synaptic potentiation) was demonstrated, the account is wrong for that system. For the withdrawal case, if abrupt and tapered discontinuation produced the same response to a standard sympathetic stimulus at 24 to 48 hours, the supersensitivity claim for that agent is falsified.

## 21. Competency questions
- Has responsiveness to this agent risen, and does the exposure history explain it?
- Is this patient inside a withdrawal rebound window, and is monitoring in place?
- Should the next dose be reduced because the gain, not the disease, has changed?

## 22. Axiom bindings
- A07 Compensation distinction: a raised response can hold output while the underlying deficit persists, and does not entail recovery.
- A21 Adverse response monitoring: sensitization makes harm and benefit move together with the same dose, so both must be monitored concurrently.
- A45 Reference contextuality: the matched-input comparison needs a declared baseline, population and method.

## 23. Source register
- S1: Goddard GV, McIntyre DC and Leech CK, 1969, A permanent change in brain function resulting from daily electrical stimulation, Experimental Neurology 25(3):295 to 330, doi:10.1016/0014-4886(69)90128-9.
- S2: Brunton LL, Knollmann BC and Hilal-Dandan R (editors), 2017, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 13th edition, McGraw-Hill; receptor upregulation, supersensitivity and withdrawal phenomena; edition and page to confirm.
- S3: Psaty BM et al., 1990, The relative risk of incident coronary heart disease associated with recently stopping the use of beta-blockers, JAMA 263(12):1653 to 1657, doi:10.1001/jama.1990.03440120075040.
- S4: Latremoliere A and Woolf CJ, 2009, Central sensitization: a generator of pain hypersensitivity by central neural plasticity, Journal of Pain 10(9):895 to 926, doi:10.1016/j.jpain.2009.06.012.
- S5: Fleisher LA et al., 2014, 2014 ACC/AHA guideline on perioperative cardiovascular evaluation and management of patients undergoing noncardiac surgery, Journal of the American College of Cardiology 64(22):e77 to e137, doi:10.1016/j.jacc.2014.07.944.

## 24. Known gaps and limitations
Release finding: the definition unites two mechanistically different phenomena, use-dependent sensitization from repeated intermittent exposure and deprivation supersensitivity from withdrawal, which have opposite relations to exposure; a profile must declare which pattern is meant, and the release might split them. The parent Adaptation again carries an unwanted connotation of improved fit. The taper interval in field 16 reflects common practice rather than a trial-derived figure and is graded accordingly. Wanted link: BCSOR:121 modulates to a Threshold class, if one is added at a later tier, since much sensitization is reported as a threshold shift rather than a slope change.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
