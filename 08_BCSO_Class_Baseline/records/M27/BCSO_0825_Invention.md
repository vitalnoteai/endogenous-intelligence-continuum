---
id: BCSO:0825
label: Invention
module: M27
parent: Information content entity
constraints: A13, A29, A40
predicates: none
links:
  - BCSOR:103 BCSO:0843 | is about: the problem or unmet need the invention is conceived to address
  - BCSOR:103 BCSO:0133 | is about: when the invention is a therapy, device, procedure or method of care, it specifies a new intervention
  - BCSOR:003 BCSO:0824 | the invention participates in the innovation pipeline that carries it to evaluation and adoption
  - BCSOR:112 BCSO:0817 | tested by: claims of usefulness and safety are tested in studies
  - BCSOR:031 BCSO:0109 | has provenance: inventors, date of conception, priority filings and the record of reduction to practice
---
# BCSO:0825 Invention

## 1. Identity
ID BCSO:0825, label Invention, module M27 Knowledge Generation & Learning Systems, release parent Information content entity (RC-3.0 draft, Tier 2).
Definition: "An information content entity specifying a novel, useful solution (product, process, method or composition) conceived to address a problem."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
An information content entity: the specification of a solution, distinct from any physical embodiment (a device on a shelf) and from the process of inventing. Parent fits. [authoring judgment]

## 3. Scope and distinctions
Instances: the specification of pulse oximetry (estimating arterial oxygen saturation from the ratio of pulsatile light absorbance at two wavelengths); a new tourniquet design; a new dosing method; an AI-generated molecular design or algorithm proposal.
- Hypothesis BCSO:0113: proposes an explanation; an invention proposes a solution. The test: is it judged by whether it is true or by whether it works?
- Intervention BCSO:0133: an act on a system; an invention may specify a new kind of intervention but is not the act.
- Knowledge claim BCSO:0812: "this device improves outcomes" is a claim about the invention, held after evidence; the invention is the thing claimed about.
- Algorithm (BCSO:0855, Tier 2): a step specification; an algorithm is an invention only if novel and conceived to solve a problem.
- Patent: a legal grant over an invention; not every invention is patented.

## 4. Necessary conditions
- A specified solution (product, process, method or composition), detailed enough to be built or carried out.
- Novelty relative to prior art in a declared field.
- Usefulness against a stated problem. Without novelty it is a known solution; without a problem it is a curiosity.

## 5. Required attributes
- `invention_id`, `title`, `specification_ref`, `kind` (product, process, method, composition), `problem_ref` (unmet need), `novelty_basis` (prior art searched), `claimed_utility`, `inventors[]` (agent, with human or machine role), `conceived_at` (A02), `priority_filings[]`, `embodiments[]`, `pipeline_ref`, `evidence_refs[]`.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- is about (BCSOR:103) BCSO:0843 Unmet need: the problem addressed.
- is about (BCSOR:103) BCSO:0133 Intervention: the intervention kind a clinical invention specifies.
- participates in (BCSOR:003) BCSO:0824 Innovation pipeline.
- tested by (BCSOR:112) BCSO:0817 Study.
- has provenance (BCSOR:031) BCSO:0109 Provenance record: inventorship and priority.

## 7. Domain profile bindings
In a US patent profile, patent-eligible subject matter is "any new and useful process, machine, manufacture, or composition of matter", with novelty and non-obviousness as further conditions [S1, high]; this matches the class's kinds closely but not exactly ("method" falls under process). Inventorship in that profile is limited to natural persons [S3, high]. [authoring judgment] on the match.

## 8. Physiological exemplar
Pulse oximetry: Takuo Aoyagi, an engineer, conceived in the early 1970s of using the ratio of pulsatile absorbance at two wavelengths of light to estimate arterial oxygen saturation non-invasively [S2, moderate]. The specification addressed the unmet need for continuous oxygenation monitoring; its embodiments are now standard in emergency and perioperative monitoring, including in the haemorrhage pathway, where a reliable pulse signal itself depends on peripheral perfusion. [authoring judgment] on the perfusion caveat.

## 9. Failure and pathophysiology
An invention fails by not being novel, by not working as specified, by working on the bench but not in the target population (pulse oximeters read less accurately in some conditions), by solving a problem no one has, or by harms not foreseen at conception. A29 requires target-domain validation before reliance. [authoring judgment]

## 10. Observables and measurement
Novelty is judged against a prior-art search; usefulness by bench testing and then studies. Embodiments are measured for performance against specification (for an oximeter, bias and precision against arterial blood gas measurement). [authoring judgment]

## 11. Temporal behaviour
Conception date, reduction to practice, filing, then years of development; Aoyagi's conception in the 1970s preceded widespread clinical adoption by about a decade [S2, moderate]. An invention's specification is fixed at conception; improvements are new inventions. [authoring judgment]

## 12. Clinical reasoning use
Question: what does this new device or method actually specify, what problem was it for, and how far has it been tested? The error from ignoring the class is conflating the invention with the claim that it works. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: an invention is a specification, and evidence of benefit attaches to the interventions and claims derived from it, recorded in those classes.

## 14. Non-biological realization
An AI-generated design or method proposal: a model proposing a new molecule, circuit or algorithm for a stated problem. Whether an AI system can be an inventor is a legal question; one US appellate court held that inventors must be natural persons [S3, high]. Mapping kind: functional; TM1. [authoring judgment]

## 15. Mathematical representation
Invention ι = ⟨spec, kind, problem p, prior art A, claimed utility u, provenance⟩ with novelty: spec ∉ A (and not obvious from A), and usefulness: u(spec, p) > u(best known solution, p) or addresses p where none existed. [authoring judgment]

## 16. Parameters and ranges
Not warranted: parameters belong to each particular invention's specification, not to the class, and no class-level quantity has a sourced value.

## 17. Computational realization
An `Invention` record in RT06 (event-sourced state store) with specification, problem reference, inventors and provenance. RT05 (semantic validator) refuses an invention with no problem reference or no prior-art basis; RT09 (assurance kernel) refuses its use in a consequence-bearing action until a pipeline gate has passed. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names BCSO:0825 in its source basis; inventions reach predicates only as interventions once derived and evaluated.

## 19. Executable check
`validate_invention(i)` requires specification, kind, problem reference, novelty basis and provenance with conception date. It refuses an invention with no stated problem, refuses one whose specification matches an existing record in prior art, and refuses deployment use before any evaluation gate.

## 20. Falsifier
If specifications recorded with problem, novelty basis and provenance were carried through evaluation and adoption no more reliably or traceably than unstructured idea records, the class's required conditions would add nothing.

## 21. Competency questions
- What problem does this invention address, and what does it specify?
- Who conceived it, when, and with what role for any AI system?
- At which pipeline stage is it, and what studies tested it?

## 22. Axiom bindings
- A13 Provenance requirement: inventorship and conception are traceable.
- A29 Target-domain validation: an invention is validated in the target setting before reliance.
- A40 Falsifiability: claims of usefulness are tested in ways that can show no benefit.

## 23. Source register
- S1: United States Code, Title 35, sections 101 (inventions patentable), 102 (novelty) and 103 (non-obvious subject matter).
- S2: Severinghaus JW, 2007, Takuo Aoyagi: discovery of pulse oximetry, Anesthesia and Analgesia 105(6 Suppl):S1 to S4.
- S3: Thaler v. Vidal, 43 F.4th 1207 (Fed. Cir. 2022).

## 24. Known gaps and limitations
Release finding: the definition's "novel, useful" is legal language; novelty is always relative to a field and a date, which the definition leaves implicit. The link to Innovation pipeline uses BCSOR:003 participates in, defined from an entity bearing a role in a process; an information artifact "participating" is a slight stretch (wanted relation: carried by / carries). Readiness level BCSO:0849 is Tier 3 (wanted link: grade of maturity, Tier 3). There is no relation from an invention to its physical embodiments.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
