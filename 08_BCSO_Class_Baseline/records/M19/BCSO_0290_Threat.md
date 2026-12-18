---
id: BCSO:0290
label: Threat
module: M19
parent: Information content entity
constraints: A12, A13, A39, A58
predicates: P016
links:
  - BCSOR:026 BCSO:0292 | mediated by: a threat reaches the system through some part of its attack surface
  - BCSOR:025 BCSO:0129 | contributes to: threat, vulnerability and impact together determine risk
  - BCSOR:032 BCSO:0104 | has uncertainty: a threat is a modeled possibility and carries explicit uncertainty
  - BCSOR:031 BCSO:0109 | has provenance: threat intelligence must say where it came from and how old it is
  - BCSOR:099 BCSO:0295 | mitigated by: defense mechanisms are chosen against named threats
---
# BCSO:0290 Threat

## 1. Identity
ID BCSO:0290, label Threat, module M19 Safety, Security & Adversarial Systems, RC-3.0 parent Information content entity.
RC-3.0 definition: "A modeled possibility that an actor, process, environmental condition, or failure mechanism can exploit vulnerability or produce harm."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact: a model of a possibility, not the actor or the event. Parent Information content entity fits; the same actor can be the subject of several threat models. [authoring judgment]

## 3. Scope and distinctions
An instance names a threat source (actor, process, environmental condition or failure mechanism), the vulnerability or pathway it could use, the asset or function at stake, and the harm. "Ransomware delivered by phishing encrypts the electronic health record and imaging systems, stopping emergency department ordering" is one.
- Threat actor BCSO:0291: the agent; a threat is a model that may name one. Non-agentive threats (flood, power loss) have no actor.
- Hazard BCSO:0288: a source of potential harm, usually without intent. In security practice a threat implies a pathway of exploitation; in safety practice a hazard does not. A flood is a hazard to a data centre and also a threat in a security model of the same centre; the class differs by the model, not the flood.
- Risk BCSO:0129: the probability and consequence of harm; a threat is one input to it, with vulnerability and impact.
- Adversarial perturbation BCSO:0293: the realized process; a threat is the modeled possibility.
- Attack surface BCSO:0292: the set of pathways; a threat names which pathways a source could use.

## 4. Necessary conditions
- A named threat source.
- A named pathway (vulnerability, interface, dependency or failure mechanism).
- A named harm or asset at stake. Without a pathway the item is a concern, not a threat model.

## 5. Required attributes
- `source_ref` (actor, process, condition or mechanism), `adversarial` flag (A58), `pathway_refs[]`, `asset_or_function_ref`, `harm`, `likelihood` with uncertainty (A12), `provenance` (A13), `valid_from` and `review_by`, `model_version`.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- mediated by (BCSOR:026) BCSO:0292 Attack surface: the phishing threat works through email, user privileges and unpatched hosts.
- contributes to (BCSOR:025) BCSO:0129 Risk: NIST risk assessment combines threat likelihood, vulnerability and impact.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty: likelihood and capability estimates are uncertain and must say so.
- has provenance (BCSOR:031) BCSO:0109 Provenance record: source, date and reliability of threat intelligence.
- mitigated by (BCSOR:099) BCSO:0295 Defense mechanism: patching, segmentation, backups and detection, each mapped to the threats it addresses.
- Incoming: Threat actor BCSO:0291 is the subject of agentive threats; Adversarial perturbation BCSO:0293 realizes one.

## 7. Domain profile bindings
Information security profile: NIST SP 800-30 "threat", any circumstance or event with the potential to adversely impact operations, assets or individuals through a system via unauthorized access, destruction, disclosure, modification of information or denial of service, is a close match for the security reading [S1, high]. The release definition is wider: it includes failure mechanisms with no actor and harms outside information systems.

## 8. Physiological exemplar
No physiological instance fits the modeled, exploitation-oriented sense of this class. The honest clinical instance: in 2017 the WannaCry ransomware disrupted many NHS trusts in England; the National Audit Office reported that affected trusts had unpatched or unsupported Windows systems and that at least 81 of 236 trusts were affected, with 6,912 cancelled appointments identified and over 19,000 estimated in total [S2, high]. A trust's threat model before the attack would have named ransomware, its propagation pathway (an SMB vulnerability) and the harm (loss of clinical systems).

## 9. Failure and pathophysiology
Threat models fail by omission (the pathway that was used was not modeled), by staleness (the actor's capability changed), and by treating an adaptive adversary as random disturbance, which underestimates likelihood once defenses are known (A58) [S3, high] [authoring judgment].

## 10. Observables and measurement
A threat is not observed; it is estimated from intelligence, vulnerability scans, incident histories and red-team results [S1, high]. Likelihood is usually given on an ordinal scale (very low to very high) in NIST-style assessments rather than as a probability [S1, high].

## 11. Temporal behaviour
Threats change as actors, tools and vulnerabilities change; a threat model needs a review date and loses validity without one. The interval from disclosure of a vulnerability to its exploitation can be short. [authoring judgment]

## 12. Clinical reasoning use
Question for a clinical service: what could disable the systems this emergency department depends on, by what route, and what would we do without them? The error from ignoring the class is to plan only for random failures and so leave paper downtime procedures, offline blood-bank records and segmentation untested. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: a threat is a model of possible exploitation, and no clinical or pharmacological intervention acts on a model; defenses against threats are recorded under Defense mechanism BCSO:0295.

## 14. Non-biological realization
A STRIDE threat model of a web service (spoofing, tampering, repudiation, information disclosure, denial of service, elevation of privilege) [S3, high]. Mapping kind: identity/reuse within the security profile; TM0 for any cross-domain use. [authoring judgment]

## 15. Mathematical representation
θ = (source σ, pathways Π ⊆ attack surface, asset a, harm h, likelihood L ∈ ordinal or [0,1], uncertainty u, adversarial flag α). Risk contribution R(θ) = f(L, V(Π), I(a,h)), with V the vulnerability and I the impact, f declared by the profile [S1, high]. When α is true, L is conditional on the defender's policy π: L(π), not a fixed rate (A58). [authoring judgment]

## 16. Parameters and ranges
Not warranted: threat likelihoods are ordinal judgements specific to each assessment and have no transferable numeric range.

## 17. Computational realization
A `Threat` record in a versioned threat register, with provenance and a review date. RT05 (semantic validator) refuses a threat without source, pathway or harm, and flags a threat past its review date as stale. RT09 (assurance kernel) treats an integrity-relevant threat with UNKNOWN status as a reason to abstain or escalate for consequence-bearing actions (P016). Adversarial threats are modeled separately from random disturbance models in RT07 adapters (A58). [authoring judgment]

## 18. Predicate roles
- P016 SafeAbstentionRequired: an active, unmitigated threat to the integrity of required evidence or monitoring makes the integrity input UNKNOWN or insufficient, which triggers abstention or escalation [S4, high]. No release predicate names Threat in its source basis. [authoring judgment]

## 19. Executable check
`threat_valid(t)` refuses a threat with no pathway, no harm, no provenance, or an adversarial source modeled with a fixed stationary likelihood when the profile declares that the actor can adapt (A58). A stale threat returns UNKNOWN status, not mitigated.

## 20. Falsifier
If incidents repeatedly occur by pathways that the threat model rated as negligible, while modeled high-likelihood threats never materialize despite weak defenses, the threat model is not tracking the real possibilities.

## 21. Competency questions
- Which threats could disable the systems this service depends on, and by which pathways?
- Which threats are adversarial and can adapt to our defenses?
- Which threat entries are stale?

## 22. Axiom bindings
- A12 Uncertainty explicitness: likelihood is stated with its uncertainty, and stale is not mitigated.
- A13 Provenance requirement: threat intelligence used for high-consequence decisions carries its origin and date.
- A39 Model-error allowance: threat models include representation of unmodeled pathways.
- A58 Adversarial distinction: adaptive threats are modeled separately from random disturbance.

## 23. Source register
- S1: National Institute of Standards and Technology (Joint Task Force Transformation Initiative), 2012, SP 800-30 Revision 1, Guide for Conducting Risk Assessments, glossary and appendices on threat and likelihood scales; page not verified; verified 2026-12-18.
- S2: National Audit Office, 27 October 2017, Investigation: WannaCry cyber attack and the NHS, HC 414, Session 2017 to 2019; at least 81 of 236 trusts affected, 6,912 cancelled appointments identified and over 19,000 estimated; page not verified; verified 2026-12-18.
- S3: Shostack A, 2014, Threat Modeling: Designing for Security, Wiley (page to confirm).
- S4: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P016.

## 24. Known gaps and limitations
Finding for the RC-2.2 core, carried into RC-3.0: the definition says "exploit vulnerability", but BCSO has no Vulnerability class; the record carries vulnerability as an attribute of the pathway and of Attack surface BCSO:0292. Finding: no relation links a threat model to the actor it is about ("is about" or "has threat source"), so the tie to Threat actor BCSO:0291 is prose only.
Source check 2026-12-18: S2 (NAO HC 414) confirmed; the vague "thousands" of cancellations replaced with the NAO figures (6,912 identified, over 19,000 estimated; at least 81 of 236 trusts).

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
