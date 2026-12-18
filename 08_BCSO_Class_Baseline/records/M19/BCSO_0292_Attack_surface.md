---
id: BCSO:0292
label: Attack surface
module: M19
parent: Information content entity
constraints: A01, A12, A25, A58
predicates: none
links:
  - BCSOR:001 BCSO:0006 | has part: the attack surface enumerates the system's interfaces as its members
  - BCSOR:025 BCSO:0129 | contributes to: a larger or more privileged surface raises security risk
  - BCSOR:018 BCSO:0183 | constrained by: permission gates limit the privileges an attacker can reach through each entry point
---
# BCSO:0292 Attack surface

## 1. Identity
ID BCSO:0292, label Attack surface, module M19 Safety, Security & Adversarial Systems, RC-3.0 parent Information content entity.
RC-3.0 definition: "The set of interfaces, capabilities, dependencies, inputs, or privileges through which adversarial influence may be exerted."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact: a declared set, relative to a system boundary and an adversary model, of the routes by which influence can enter. Parent Information content entity fits; the interfaces are material, the set is a model of them. [authoring judgment]

## 3. Scope and distinctions
An instance names a focal system and context (A01), the adversary model it assumes, and its members: interfaces (network ports, APIs, user accounts, removable media), capabilities, dependencies (third-party software, suppliers), inputs (images fed to a classifier, sensor feeds) and privileges. For an emergency department: the EHR and its integrations, networked infusion pumps, PACS, staff email, remote-access accounts, the laboratory interface and the supplier update channels.
- Interface BCSO:0006: one boundary-crossing relation; the attack surface is the subset of interfaces (and other routes) open to adversarial use.
- Threat BCSO:0290: a modeled possibility; the attack surface is the set of pathways a threat may use.
- Hazard BCSO:0288: a source of harm; the attack surface is not a source.
- Dependency BCSO:0008: one dependency; a dependency is on the attack surface only if an adversary can act through it (supply-chain compromise).
- Fragility BCSO:0284: sensitivity to small perturbations; a small attack surface can still be fragile.

## 4. Necessary conditions
- A declared system boundary and context.
- A declared adversary model (what influence counts as adversarial, from where).
- At least one member route through which that influence can be exerted. A system with no reachable route under the model has an empty surface, which is a claim to be tested, not assumed.

## 5. Required attributes
- `system_ref`, `boundary_ref`, `adversary_model_ref`, `members[]` each with kind (interface, capability, dependency, input, privilege), `reachability`, `privilege_level`, `known_vulnerabilities[]`, `exposure_status` with uncertainty (A12), `inventory_time`, `version`.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- has part (BCSOR:001) BCSO:0006 Interface: the networked infusion pump's wireless interface and the EHR's integration engine are members of the surface.
- contributes to (BCSOR:025) BCSO:0129 Risk: more reachable, more privileged and more vulnerable entry points raise risk.
- constrained by (BCSOR:018) BCSO:0183 Permission gate: least-privilege access, multifactor authentication and network segmentation limit what each entry point exposes.
- Incoming: Threat BCSO:0290 and Adversarial perturbation BCSO:0293 are mediated by it; Threat actor BCSO:0291 is constrained by it.

## 7. Domain profile bindings
Information security profile: the NIST glossary entry for attack surface (the set of points on the boundary of a system, a system element or an environment where an attacker can try to enter, cause an effect on, or extract data from) is a close match [S1, moderate]. The release definition adds capabilities and privileges and the inputs of learned models, which the NIST wording covers only implicitly.

## 8. Physiological exemplar
No physiological instance fits: the class assumes an adversary acting through declared routes. The clinical-practice instance: in 2015 the US FDA advised hospitals to stop using a networked infusion pump system after an independent researcher showed it could be accessed remotely through the hospital network, so that dosage could be changed without authorization; the pump's network interface was on the attack surface of every ward that used it [S2, moderate].

## 9. Failure and pathophysiology
Attack surfaces grow silently with each integration, account and supplier, and inventories go stale. Unsupported operating systems on medical devices keep known vulnerabilities on the surface for years because devices cannot be patched without revalidation. The reasoning failure is to count only network ports and miss privileges, supply chains and the inputs of machine-learning models [S3, moderate] [authoring judgment].

## 10. Observables and measurement
Inventories (asset discovery, software bills of materials), external scans, privilege audits and penetration tests [S3, moderate]. Manadhata and Wing proposed a metric that sums, over entry and exit points, channels and untrusted data items, a ratio of damage potential to attacker effort; no single metric is standard [S4, moderate].

## 11. Temporal behaviour
Changes with each deployment, configuration change, new account or new supplier; reduced by decommissioning and segmentation. An inventory has a time stamp and degrades in validity from then. [authoring judgment]

## 12. Clinical reasoning use
Question for clinical engineering and IT: through which devices, accounts and suppliers could someone reach the systems the resuscitation room depends on? The error from ignoring the class is to procure a connected device for its clinical features and inherit its unpatchable interface. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: no clinical or pharmacological intervention acts on an attack surface; reductions in surface are engineering measures recorded under Defense mechanism BCSO:0295 and Containment BCSO:0296.

## 14. Non-biological realization
The set of exported functions, open sockets and writable files of a server process, as in the Manadhata and Wing metric [S4, moderate]. Mapping kind: identity/reuse within the security profile; TM0 for cross-domain use.

## 15. Mathematical representation
AS(S, M, t) = {(r, k, p, v) : r a route of system S reachable under adversary model M at time t; k its kind; p the privilege reachable through it; v its known vulnerabilities}. A scalar summary, when wanted, follows Manadhata and Wing: Σ_r der(r) = Σ_r damage_potential(r) / attacker_effort(r) [S4, moderate].

## 16. Parameters and ranges
Not warranted: attack-surface metrics depend on the system and adversary model and have no transferable reference values.

## 17. Computational realization
A versioned `AttackSurface` inventory linked to the system boundary in RT03 (ontology and profile resolver). RT05 (semantic validator) refuses an inventory without an adversary model or time stamp and flags stale inventories. RT09 (assurance kernel) checks that each privileged member sits behind a permission gate (A25), and treats an unknown member status as exposed, not closed (A12). [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate takes an attack surface as input or output; it informs predicates only through threats and evidence integrity.

## 19. Executable check
`attack_surface_valid(as)` refuses an inventory with no boundary, no adversary model or no time stamp; refuses a privileged member with no permission gate; and refuses to mark a member closed when its reachability is UNKNOWN.

## 20. Falsifier
If a penetration test or incident shows adversarial influence entering through a route absent from an inventory claimed complete for that boundary and adversary model, the inventory is wrong.

## 21. Competency questions
- Through which interfaces, privileges, dependencies and inputs can this clinical system be influenced by an adversary?
- Which privileged entry points lack a permission gate?
- When was the inventory last verified?

## 22. Axiom bindings
- A01 Contextualized identity: the surface is relative to a declared boundary and adversary model.
- A12 Uncertainty explicitness: unknown reachability is not treated as closed.
- A25 Authority before mutation: privileged entry points are gated by role and authority.
- A58 Adversarial distinction: the surface is defined against an adaptive adversary, not random faults.

## 23. Source register
- S1: National Institute of Standards and Technology (Joint Task Force), 2020, SP 800-53 Revision 5, Security and Privacy Controls for Information Systems and Organizations, Appendix A glossary entry "attack surface" (also in the NIST CSRC online glossary); page not verified; verified 2026-12-18.
- S2: US Food and Drug Administration, 31 July 2015, safety communication on cybersecurity vulnerabilities of the Hospira Symbiq Infusion System; exact title not verified; verified 2026-12-18.
- S3: US Food and Drug Administration, 2023, Cybersecurity in Medical Devices: Quality System Considerations and Content of Premarket Submissions, final guidance (section to confirm).
- S4: Manadhata PK and Wing JM, 2011, An attack surface metric, IEEE Transactions on Software Engineering 37(3):371 to 386.

## 24. Known gaps and limitations
Finding: there is no relation for set membership or "enumerates" from an information artifact to the entities it lists; the record uses BCSOR:001 has part, which is mereological and strictly fits wholes and parts of the same kind. Finding: the release definition depends on vulnerabilities, but BCSO has no Vulnerability class (see Threat BCSO:0290).

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
