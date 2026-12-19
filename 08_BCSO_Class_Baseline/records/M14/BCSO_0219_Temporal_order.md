---
id: BCSO:0219
label: Temporal order
module: M14
parent: Information content entity
constraints: A12, A15, A19, A13
predicates: none
links:
  - BCSOR:031 BCSO:0109 | has provenance: an asserted order names the clocks and records it was derived from
  - BCSOR:032 BCSO:0104 | has uncertainty: timestamp error can leave the order indeterminate
  - BCSOR:001 BCSO:0143 | part of: an intervention sequence contains declared orders among its steps
  - BCSOR:029 BCSO:0113 | evidence for: precedence is necessary but not sufficient support for a causal hypothesis
---
# BCSO:0219 Temporal order

## 1. Identity
ID BCSO:0219, label Temporal order, module M14 Temporal Semantics, RC-3.0 parent Information content entity.
RC-3.0 definition: "Declared before/after/simultaneous relation among events, states, or processes."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact: a declared relation about occurrents, not the occurrents themselves and not the flow of time. Parent Information content entity fits, because the class is defined as "declared". [authoring judgment]

## 3. Scope and distinctions
An instance names two or more events, states or processes and asserts one of before, after or simultaneous between them, with the basis of the assertion. "Tranexamic acid given after the first unit of red cells" is one; "lactate rose before the blood pressure fell" is another.
- Precedes / follows (BCSOR:044): the relation itself in the graph. This class is the stored, sourced assertion of such a relation, which can carry uncertainty and provenance; the relation cannot.
- Intervention sequence BCSO:0143: a plan of ordered steps with dependencies (A19). A temporal order records what did or should happen first; it does not by itself say that step 2 requires step 1.
- Onset BCSO:0220 and Offset BCSO:0221: points or intervals on one timeline. Order compares two of them.
- Latency BCSO:0227 and Duration BCSO:0222: metric (how long). Order is ordinal (which first). Test: does the assertion need a unit? If yes, it is not only an order.
- Trajectory BCSO:0022: a full path of states; order is one pairwise relation within or between paths.

## 4. Necessary conditions
- At least two relata (events, states or processes), each identifiable.
- One declared relation from a stated relation set (minimally before, after, simultaneous; interval algebras refine "simultaneous" into overlaps, during, starts, finishes and equals).
- A basis: timestamps with a stated clock, or a recorded observation of sequence. Remove the basis and the assertion is an unsupported claim, not a declared order.

## 5. Required attributes
- `relata[2..n]`, `relation` (from a declared vocabulary such as Allen's 13), `basis` (timestamps, clock source), `resolution` (the smallest time difference the basis can separate), `uncertainty`, `asserted_by`, `asserted_at`.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- has provenance (BCSOR:031) BCSO:0109 Provenance record: the monitor clock, the transfusion system clock and the nurse's charted time differ; the order must name which it used.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty: two events charted at the same minute have an indeterminate order, not a "simultaneous" one.
- part of (BCSOR:001) BCSO:0143 Intervention sequence: "secure airway before induction of anaesthesia in a hypovolaemic patient" holds an order inside a sequence.
- evidence for (BCSOR:029) BCSO:0113 Hypothesis: that exposure preceded the outcome supports, but never establishes, a causal hypothesis (A15).

## 7. Domain profile bindings
Not warranted: temporal order is a domain-neutral relation assertion, and its vocabularies (Allen interval relations, OWL-Time) are formal models rather than clinical codes that a domain profile would bind.

## 8. Physiological exemplar
In acute haemorrhage the order of signs carries the information: heart rate and narrowing pulse pressure change before systolic pressure falls, and systolic pressure typically falls only after a loss of about 30 percent of blood volume (ATLS class III) [S1, high]. The asserted order "tachycardia before hypotension" is what lets the emergency team call the patient compensated rather than stable. [authoring judgment]

## 9. Failure and pathophysiology
Reasoning fails when charted order is taken as true order: retrospective charting at the end of a resuscitation compresses many events into the same minute, and different device clocks drift [authoring judgment]. It also fails when precedence is read as causation (post hoc ergo propter hoc), which A15 forbids. In distributed computer systems the same problem is formal: without a shared clock only a partial "happened before" order is defined [S2, high].

## 10. Observables and measurement
Order is derived from time-stamped records: monitor event logs, infusion pump logs, transfusion system scans, charted times. The measurement limit is the resolution and alignment of the clocks; two events closer than the combined clock error cannot be ordered. [authoring judgment]

## 11. Temporal behaviour
Not a process; an order assertion is fixed once the events are past, but it can be revised when better timestamps arrive (for example, when the pump log replaces the charted time). [authoring judgment]

## 12. Clinical reasoning use
Question: what came first, and does the answer support or weaken a hypothesis? Examples: did hypotension follow induction drugs (drug effect) or precede them (ongoing bleeding)? Did the rash precede the transfusion? The error from ignoring order is treating a co-occurrence as a cause, or missing that a "response" began before the intervention [authoring judgment] [S1, high].

## 13. Intervention and pharmacological evidence
Not warranted: an order assertion is a relation between records and is not itself a target of any drug or procedure.

## 14. Non-biological realization
Lamport happened-before ordering and vector clocks in a distributed database, where concurrent events are explicitly left unordered [S2, high]. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
A relation R ⊆ E × E over intervals e = [s, f], with R drawn from Allen's 13 interval relations {before, meets, overlaps, starts, during, finishes, equals and their inverses} [S3, high]. With timestamp error δ, "a before b" is asserted only when f_a + δ < s_b; otherwise the relation is a disjunction of the possible relations. [authoring judgment]

## 16. Parameters and ranges
Not warranted: an order is ordinal; its only numeric inputs are clock resolution and error, which belong to each record's provenance.

## 17. Computational realization
A `TemporalOrder` assertion {relata, relation, basis, resolution, uncertainty, provenance}. RT03 stores it with its provenance; RT05 uses it to evaluate sequence preconditions and to reject causal readings that rest on order alone; RT12 replays the order from pinned timestamps. When timestamps cannot separate two events, the assertion holds the disjunction rather than defaulting to "simultaneous" (A12). [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names this class in its release source basis, and none takes an order assertion as a direct argument; P017 uses an expected temporal window, which is metric rather than ordinal.

## 19. Executable check
`validate_order(o)` confirms both relata exist, the relation is in the declared vocabulary, and the basis names a clock. It refuses "before" or "after" when the time difference is smaller than the declared combined clock error, and refuses any causal link whose only evidence is this order (A15).

## 20. Falsifier
If a time-aligned replay of the device logs showed b starting before a ended, the asserted "a before b" would be wrong; if such reversals were common for charted orders at a given resolution, the record's rule that order needs a declared clock error would be shown necessary but its default δ too small.

## 21. Competency questions
- Which came first, and on what clock?
- Is this order resolvable at the stated timestamp resolution, or indeterminate?
- Is order the only evidence offered for a causal claim?

## 22. Axiom bindings
- A12 Uncertainty explicitness: an indeterminate order must stay indeterminate, not collapse to simultaneous.
- A13 Provenance requirement: high-consequence orders (drug before collapse) need reconstructable clock sources.
- A15 Association non-equivalence: precedence alone does not entail causation.
- A19 Sequence semantics: a required sequence is a dependency, not only an order; this class does not stand in for one.

## 23. Source register
- S1: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; shock chapter, classes of haemorrhage (chapter/page not verified); verified 2026-12-18.
- S2: Lamport L, 1978, Time, clocks, and the ordering of events in a distributed system, Communications of the ACM 21(7), 558 to 565.
- S3: Allen JF, 1983, Maintaining knowledge about temporal intervals, Communications of the ACM 26(11), 832 to 843.

## 24. Known gaps and limitations
Release finding (inherited from RC-2.2): the definition offers only before, after and simultaneous; interval relations such as overlaps and during are needed for processes and are not representable without extending the vocabulary. The record allows a declared vocabulary such as Allen's, which the text inherited from RC-2.2 neither requires nor forbids. Clock-error defaults are left to domain profiles.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
