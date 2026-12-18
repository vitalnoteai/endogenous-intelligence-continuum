---
id: BCSO:0659
label: Volume transmission
module: M22
parent: BCSO:0638
constraints: A01, A02, A37, A53
predicates: none
links:
  - BCSOR:026 BCSO:0633 | mediated by: volume transmission is how most modulatory signals reach their receivers
  - BCSOR:121 BCSO:0634 | modulates: diffuse messenger spread sets the modulatory state of whole regions
  - BCSOR:071 BCSO:0227 | volume transmission has a longer latency than synaptic transmission because the messenger must diffuse
  - BCSOR:111 BCSO:0654 | inhibited by: reuptake and degradation in the extracellular space limit the spread
---
# BCSO:0659 Volume transmission

## 1. Identity
ID BCSO:0659, label Volume transmission, module M22 Signalling & Neuromodulation, parent BCSO:0638 Signalling process (RC-3.0 draft addition, Tier 2).
Definition: "Signalling process in which a messenger diffuses through extracellular space to act on extrasynaptic receptors over distances beyond the synapse, reaching populations of receivers."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A process; the diffuse, non-addressed signalling mode within nervous tissue. Parent Signalling process BCSO:0638 fits, with the qualification that its "specific receiver" must be read as receptor-specific rather than addressed. [authoring judgment]

## 3. Scope and distinctions
An instance names the source, the messenger, the diffusion distance and the receptor population: dopamine escaping striatal release sites to act on extrasynaptic D2 receptors; noradrenaline released from locus coeruleus varicosities acting across cortical regions.
- Synaptic transmission BCSO:0656: confined to an apposed cleft, addressed.
- Paracrine signalling BCSO:0647: the general tissue case of local diffusion; volume transmission is the nervous-tissue case reaching receiver populations.
- Endocrine signalling BCSO:0642: transport by the circulation, not by diffusion through extracellular space.

## 4. Necessary conditions
- Diffusion through extracellular space beyond the synapse.
- Action at extrasynaptic receptors.
- A population of receivers rather than one addressed partner.

## 5. Required attributes
- `source_ref`, `messenger_ref`, `receptor population`, `effective radius` with unit, `uptake mechanism`, `scale` (A53, A37), `time` (A02).

## 6. Connections
- is_a BCSO:0638 Signalling process (parent).
- mediated by (BCSOR:026) BCSO:0633 Modulatory signal: the diffusing messenger is modulatory in most cases.
- modulates (BCSOR:121) BCSO:0634 Modulatory state: regional diffusion is how a state is set across many units.
- has latency (BCSOR:071) BCSO:0227 Latency: diffusion adds delay, so onset is slower than synaptic transmission.
- inhibited by (BCSOR:111) BCSO:0654 Signal termination: transporter uptake and enzymatic degradation limit the radius reached.

## 7. Domain profile bindings
Not warranted: volume transmission is a neuroanatomical signalling mode with no clinical terminology code in any current domain profile.

## 8. Physiological exemplar
Agnati and Fuxe described transmission through the extracellular fluid as a mode complementary to synaptic wiring; monoaminergic systems release transmitter from varicosities that often lack postsynaptic specialisations, so the messenger reaches extrasynaptic receptors on many cells [S1, high] [S2, high]. Estimates of dopamine's effective diffusion radius in striatum are of the order of a few micrometres from the release site, set by uptake through the dopamine transporter [S3, moderate].

## 9. Failure and pathophysiology
Loss of uptake widens the sphere of influence and raises ambient levels; loss of the diffuse projection removes the regional state-setting function, as in degeneration of monoaminergic nuclei [S2, moderate] [S3, moderate]. Reasoning fails when a drug acting on a diffuse system is expected to produce a focal effect [authoring judgment].

## 10. Observables and measurement
Extracellular concentration by microdialysis (slow, large volume) or voltammetry and fluorescent sensors (fast, local); the diffusion radius is estimated from concentration profiles and uptake kinetics rather than measured directly [S3, moderate].

## 11. Temporal behaviour
Slower than synaptic transmission: hundreds of milliseconds to seconds locally, longer for regional changes; the mode suits state setting rather than event-by-event content [S2, high].

## 12. Clinical reasoning use
Question: does this signal act on one target or on a whole region? Drugs acting on diffusely projecting systems change state broadly, which explains why sedatives and stimulants have system-wide effects rather than a single targeted one [S2, moderate]. [authoring judgment]

## 13. Intervention and pharmacological evidence
Transporter blockers (for example methylphenidate at the dopamine transporter) raise ambient extracellular transmitter and widen its sphere of action, a mechanistic account of their global cognitive effects [Evidence: mechanistic] [S4, moderate].

## 14. Non-biological realization
Diffuse regional or global broadcast of a scalar that changes many units' parameters at once, with influence falling off with distance in the representation's topology [authoring judgment]. Mapping kind: functional; TM0.

## 15. Mathematical representation
Reaction-diffusion with uptake: dc/dt = D*·laplacian(c) − V_max·c/(K_m + c) + s(x, t), where D* is the effective diffusion coefficient in tortuous extracellular space; the effective radius is where c falls below the receptor's threshold concentration. [authoring judgment]

## 16. Parameters and ranges
- extracellular volume fraction of brain tissue | alpha_ECS | about 0.2 | dimensionless | [S5, high]
- tortuosity of brain extracellular space | lambda_ECS | about 1.6 | dimensionless | [S5, high]
- estimated effective dopamine diffusion radius in striatum | r_DA | a few micrometres, order 1 to 10 | micrometre | [S3, low]

## 17. Computational realization
A `SignallingProcess` with `mode = volume`, a radius and a receiver population rather than a single receiver. RT03 resolves the receptor-bearing population; RT05 refuses a volume transmission claim naming a single addressed receiver, and refuses a declared radius without a unit; RT07 propagates the effect to the whole population. [authoring judgment]

## 18. Predicate roles
Not warranted: no predicate names Volume transmission in its source basis, and the predicates read system states rather than diffusion modes.

## 19. Executable check
`validate_volume(p)` refuses an instance with a single addressed receiver, refuses one with no declared radius or uptake mechanism, and refuses a focal-effect prediction from a declared diffuse channel.

## 20. Falsifier
If the response were confined to directly apposed receivers, with no effect on extrasynaptic receptors beyond the synapse when uptake was blocked, the volume transmission claimed does not occur there.

## 21. Competency questions
- How far does this messenger spread, and which population does it reach?
- Will an agent acting here produce a focal or a regional effect?

## 22. Axiom bindings
- A01 Contextualized identity: source, messenger and receiver population are declared.
- A02 State-time binding: diffusion and uptake make the concentration time- and place-dependent.
- A37 Multi-scale consistency: a molecular diffusion claim supports a regional state claim only through the declared chain.
- A53 Scale binding: the claim holds at regional tissue scale, not for a single synapse.

## 23. Source register
- S1: Agnati LF, Bjelke B, Fuxe K, 1995, Volume versus wiring transmission in the brain: a new theoretical frame for neuropsychopharmacology, Medicinal Research Reviews 15(1):33 to 45.
- S2: Fuxe K et al., 2010, Volume transmission and its different forms in the central nervous system, Progress in Neurobiology 90(2):82 to 100.
- S3: Rice ME, Cragg SJ, 2008, Dopamine spillover after quantal release: rethinking dopamine transmission in the nigrostriatal pathway, Brain Research Reviews 58(2):303 to 313.
- S4: Volkow ND et al., 2001, Therapeutic doses of oral methylphenidate significantly increase extracellular dopamine in the human brain, Journal of Neuroscience 21(2):RC121.
- S5: Sykova E, Nicholson C, 2008, Diffusion in brain extracellular space, Physiological Reviews 88(4):1277 to 1340.

## 24. Known gaps and limitations
The parent's definition requires "a specific receiver", which volume transmission satisfies only if specificity is read as receptor type rather than as addressing; this is noted in BCSO:0638's own record as well. Diffusion radii are model-derived rather than measured and are graded low. The class overlaps Paracrine signalling BCSO:0647, differing mainly by tissue and by reaching receiver populations.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
