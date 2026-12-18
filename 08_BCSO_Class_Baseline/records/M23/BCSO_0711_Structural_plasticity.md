---
id: BCSO:0711
label: Structural plasticity
module: M23
parent: BCSO:0675
constraints: A02, A36, A53
predicates: none
links:
  - BCSOR:005 BCSO:0727 | structural plasticity is realized in development through synapse overproduction and activity-dependent pruning
  - BCSOR:005 BCSO:0764 | structural plasticity is realized in remodeling after injury, when connections sprout and rewire around a lesion
  - BCSOR:024 BCSO:0009 | structural change alters network topology: which units connect to which, not only how strongly
  - BCSOR:027 BCSO:0463 | moderated by: rates of synapse formation and elimination are highest during critical periods
---
# BCSO:0711 Structural plasticity

## 1. Identity
ID BCSO:0711, label Structural plasticity, module M23 Cognition & Learning, parent BCSO:0675 Plasticity. Tier 2, RC-3.0 draft addition.
Definition: "Plasticity in which connections or units are formed, eliminated or rewired, changing network topology rather than only connection strength."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A disposition (a kind of plasticity), realized in processes of formation, elimination and rewiring. Parent Plasticity fits. [authoring judgment]

## 3. Scope and distinctions
An instance needs a bearer network, a kind of structural change (synapse, spine, axon branch, neuron, unit), the triggering activity or experience, and a change in which elements connect. Experience-dependent formation and loss of dendritic spines in adult mouse barrel cortex after whisker trimming [S1, high]; synapse overproduction and pruning in developing human cortex [S2, high]; magnitude-based pruning of weights in a trained network [S3, high] are instances.
- Plasticity BCSO:0675 in its synaptic-weight form (LTP, LTD): changes strength of existing connections. Test: does the connectivity graph change (edges added or removed)? Then structural.
- Remodeling BCSO:0764: structural reorganization of any architecture under load or injury (cardiac, vascular, bone); structural plasticity is the network-topology case driven by activity or experience.
- Regulated component elimination BCSO:0735: programmed removal of a component (apoptosis); pruning is elimination of connections, often activity-dependent and not of whole cells.
- Growth BCSO:0732: increase in size or mass; structural plasticity can add connections without growth.

## 4. Necessary conditions
- A change in the set of connections or units, not only their weights.
- An activity- or experience-dependent trigger (inherited from Plasticity). Injury-only loss without activity dependence is damage.
- Persistence beyond the inducing activity.

## 5. Required attributes
- `bearer_ref`, `scale` (spine, neuron, circuit, region, model layer) (A53).
- `change_kind` (formation, elimination, rewiring, neurogenesis, unit addition), `rate` (turnover per unit time), `time` (A02).
- `trigger`, `window` (developmental or post-injury), `reversibility` (A36).

## 6. Connections
- is_a BCSO:0675 Plasticity.
- realized in (BCSOR:005) BCSO:0727 Developmental process and BCSO:0764 Remodeling.
- causes (BCSOR:024) changes in BCSO:0009 Topology.
- moderated by (BCSOR:027) BCSO:0463 Critical period.
- Incoming: Plasticity BCSO:0675 names this class as a wanted subclass.

## 7. Domain profile bindings
Not warranted: structural plasticity is a research construct measured by imaging and histology, with no clinical or laboratory terminology code.

## 8. Physiological exemplar
Two-photon imaging in adult mouse barrel cortex showed spines appearing and disappearing daily, with new persistent spines and synapses forming after whisker trimming [S1, high]. In human cortex, synaptic density rises to a peak in infancy or early childhood and is then pruned, with elimination continuing into adolescence in prefrontal cortex [S2, high]. After stroke, spines in peri-infarct cortex turn over at increased rates during recovery [S4, moderate]. Learning to juggle increased grey matter in motion-sensitive cortex on MRI, which partly reversed after practice stopped [S5, moderate]. New neurons are generated in the adult human hippocampus according to one study [S6, moderate], but another found neurogenesis falling to undetectable levels in adults [S7, moderate].

## 9. Failure and pathophysiology
Excess or reduced synaptic pruning is proposed in neurodevelopmental and psychiatric disorders; a complement C4 variant associated with schizophrenia risk increases complement-mediated synapse elimination in mice [S8, moderate]. Maladaptive sprouting after injury (for example in the dentate gyrus after seizures) [authoring judgment]. Reasoning failure: reading a volume change on MRI as new neurons or synapses when it may reflect glia, vasculature or water [S5, moderate].

## 10. Observables and measurement
Spine formation and elimination rates on in vivo two-photon imaging [S1, high] [S9, high]; synapse counts on electron microscopy [S2, high]; regional grey matter volume on MRI as an indirect, non-specific measure [S5, moderate]; in models, the count and pattern of non-zero weights or units. [authoring judgment]

## 11. Temporal behaviour
Spines form and disappear over hours to days; a small fraction become persistent over weeks [S9, moderate]. Developmental pruning spans years [S2, high]. Post-stroke turnover is elevated in the first weeks [S4, moderate]. MRI-detectable training effects appear within weeks and partly reverse after training stops [S5, moderate] (A36).

## 12. Clinical reasoning use
Question: can the network add or reconnect pathways, and when? It frames why rehabilitation intensity and timing matter after stroke, why developmental windows matter, and why some losses are not reversible by restoring activity. Ignoring it treats recovery as reweighting of fixed connections, or treats a structural loss as reversible. [authoring judgment]

## 13. Intervention and pharmacological evidence
- In older adults, one year of aerobic exercise increased anterior hippocampal volume by about 2% compared with a decline in stretching controls, with a modest memory benefit [Evidence: RCT] [S10, high].
- Motor training induced reversible grey matter increases in young adults [Evidence: observational] [S5, moderate].

## 14. Non-biological realization
Weight and neuron pruning [S3, high] [S11, moderate]; growing networks and mixture-of-experts expansion; neural architecture search. The lottery-ticket hypothesis proposes that dense networks contain sparse subnetworks trainable to similar accuracy [S11, moderate]. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
Graph G_t = (V_t, E_t) with weights w; structural change is a change in E_t or V_t. Spine turnover: TO = (N_gained + N_lost) / (2·N_total) per interval [S9, moderate]. Magnitude pruning: remove edge (i, j) if |w_ij| < τ, then retrain [S3, high]. Saliency-based pruning: remove parameters with small s_k = ½·h_kk·w_k² [S12, moderate].

## 16. Parameters and ranges
- anterior hippocampal volume change after one year of aerobic exercise in older adults | ΔV_hipp_ex | about 2 | % | [S10, high]
- spine turnover ratio | TO_spine | form: (gained + lost) / (2 × total) per imaging interval | fraction per interval | [S9, moderate]
- magnitude pruning threshold | τ_prune | form: chosen per layer to reach a target sparsity | weight units | [S3, high]

## 17. Computational realization
A `StructuralPlasticitySpec` on a network component: allowed change kinds, rates, windows and reversibility. RT06 (event-sourced state store) logs topology changes as versioned events; RT09 (assurance kernel) treats a topology change in a governed model (pruning, added experts) as a model change requiring validation; RT05 (semantic validator) refuses to treat a pruned model as the same version as the dense one. [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class in its source basis. Indirect: P014 VersionClosed requires that a structurally changed model be resolvable to its own version.

## 19. Executable check
Given an instance, verify a bearer, a change kind that alters connections or units, a trigger and a time. It refuses a structural-plasticity claim supported only by a change in weights of fixed connections, refuses to infer new synapses or neurons from MRI volume alone, and refuses a claim of reversibility with no follow-up measurement.

## 20. Falsifier
If connectivity in a network remained fixed across experience and injury at all ages, so that all change was in weights, the class would have no instances there [S1, high]; if trained-behaviour gains persisted fully after the new spines were selectively removed, the link from spine formation to learning would be wrong [S9, moderate].

## 21. Competency questions
- Did the network change its connections or only their strengths?
- Is the system in a window of high structural turnover (development, after injury)?
- Is a structural change reversible, and was reversibility measured?

## 22. Axiom bindings
- A02 State-time binding: structural changes are events with times; turnover is a rate over an interval.
- A36 Reversibility awareness: some structural changes partly reverse (training effects), others do not (pruning after a critical period).
- A53 Scale binding: spine, neuron, region and model-level structural change are different claims.

## 23. Source register
- S1: Trachtenberg JT et al., 2002, Long-term in vivo imaging of experience-dependent synaptic plasticity in adult cortex, Nature 420(6917):788 to 794.
- S2: Huttenlocher PR and Dabholkar AS, 1997, Regional differences in synaptogenesis in human cerebral cortex, Journal of Comparative Neurology 387(2):167 to 178.
- S3: Han S, Pool J, Tran J and Dally WJ, 2015, Learning both weights and connections for efficient neural networks, Advances in Neural Information Processing Systems 28.
- S4: Brown CE, Li P, Boyd JD, Delaney KR and Murphy TH, 2007, Extensive turnover of dendritic spines and vascular remodeling in cortical tissues recovering from stroke, Journal of Neuroscience 27(15):4101 to 4109.
- S5: Draganski B et al., 2004, Neuroplasticity: changes in grey matter induced by training, Nature 427(6972):311 to 312.
- S6: Eriksson PS et al., 1998, Neurogenesis in the adult human hippocampus, Nature Medicine 4(11):1313 to 1317.
- S7: Sorrells SF et al., 2018, Human hippocampal neurogenesis drops sharply in children to undetectable levels in adults, Nature 555(7696):377 to 381.
- S8: Sekar A et al., 2016, Schizophrenia risk from complex variation of complement component 4, Nature 530(7589):177 to 183.
- S9: Holtmaat A and Svoboda K, 2009, Experience-dependent structural synaptic plasticity in the mammalian brain, Nature Reviews Neuroscience 10(9):647 to 658.
- S10: Erickson KI et al., 2011, Exercise training increases size of hippocampus and improves memory, Proceedings of the National Academy of Sciences 108(7):3017 to 3022.
- S11: Frankle J and Carbin M, 2019, The lottery ticket hypothesis: finding sparse, trainable neural networks, International Conference on Learning Representations (arXiv:1803.03635).
- S12: LeCun Y, Denker JS and Solla SA, 1990, Optimal brain damage, Advances in Neural Information Processing Systems 2, pages 598 to 605.

## 24. Known gaps and limitations
- Adult human neurogenesis is contested (S6 versus S7); the record does not take a side.
- Release finding: Remodeling BCSO:0764 (M25) and this class overlap for post-injury rewiring; a cross-module rule is needed (activity-dependent network rewiring here, load- or injury-driven tissue architecture change there).
- Wanted relation: "changes / changed by" for a process or disposition that alters a structural property; BCSOR:024 causes was used for Topology.
- Wanted link: Plasticity BCSO:0675 to this class as subclass (Tier 1 record; lead to add).

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
