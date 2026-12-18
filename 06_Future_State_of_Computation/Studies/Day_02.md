[Series index](../README.md) / The Scientific Inheritance / 02 of 30

# Humanity Has Already Decoded Much of the Science of Complexity

Cody B. Burgamy MSN, M.Sc., RN, NREMT-P

## Finding

Two routes can both pass a delivery test and fail together on the next request. I gave a resource planner two ways to identify their upstream sources. Across 80 design choices, treating two references to one source as independent incurred 309 units of avoidable expected cost. Resolving their common identity recovered a minimum-cost design in every case. The deciding quantity was the price worth paying to replace a shared failure with two independent ones. The four demand levels repeat twenty distinct price and failure combinations. Partial correlation reduced the number of strict economic advantages from eleven to eight at a correlation of one half.

## Additional test

The 48 selections of separate sources break down into 44 strict improvements and four equal-cost decisions. At q = 0.20 and a premium of 16, both options cost 20 in expectation. The economic decision should be indifferent even if numerical rounding makes an implementation choose one.

I replaced independence with a common marginal failure probability q and a Bernoulli correlation ρ. Joint failure then has probability q² + ρq(1 − q). Separation is worth at most 100q(1 − q)(1 − ρ). Across the twenty distinct price and risk pairs, separation was strictly cheaper in eleven at zero correlation, eight at 0.50 and none at 1. The planner needs the dependence between two sources as well as their identities.

[Methods, recorded observations and independent calculations](../Verification/README.md)

## Interpretation

Suppose two backup connections cost four units more than a shared pair. At a source failure probability of 0.02, separating them saves 1.96 units of expected loss. At 0.10, it saves nine. The same diagram supports opposite purchasing decisions. The information worth carrying from one installation to another is the identity of the shared source and the rule for pricing its failure. Each installation must supply its own probability.

The useful scientific object here is a shared cause. Once it has an identity in the model, the engine can calculate when separation earns its price and when the operator should spend the same money elsewhere.

## Comparison scope

An identity-aware conventional fault tree can obtain the same result. The architecture-specific advantage of automatic identity resolution remains unmeasured.

## Mechanism and representation

The Bioclinical Source Ontology (BCSO) representation I use for redundancy starts with the service people depend on. I follow each proposed substitute backward to the resources it draws upon. When two paths require the same resource, both relationships terminate at one object. A measurement of that resource now informs both paths. This is how a finding in physiology, several mechanisms sustaining one function, becomes a question about the topology of an engineered service. [6]

In Universal Bioclinical Systems Reasoning Language (UBSRL) the question becomes a requirement for simultaneous delivery. In the split-and-merge task two assignable units can be placed on the left or right. A merge needs one on each side and a ticket. A different operation can bypass the merge at higher cost. The requested end state also requires a unit on each side. The planner works back from all three requirements, including what has to remain after delivery. [7]

## Table 1. Design outcomes across 80 combinations. Regret is expected cost above the attainable minimum. Ties count as minima. [8]

| Source map | Cases | Split | Least loss | Mean regret |
| --- | --- | --- | --- | --- |
| alias | 80 | 0 | 36 | 3.862 |
| identified | 80 | 48 | 80 | 0.0 |

## Table 2. Split-and-merge buffering, six software cases at three scales. Attempts count candidate transitions. Each planner could try 50,000 per case. [7, 9]

| Planner | Optimal plans | Correct refusals | Open cases | Attempts |
| --- | --- | --- | --- | --- |
| A* | 2 | 2 | 2 | 135,096 |
| Optimized planner | 3 | 3 | 0 | 454 |

## Table 3. Availability in percent for four architectures. The first column gives q as a probability. The final column represents three pools behind one prerequisite.

| Shared failure q | One pool | Shared pair | Separate pair | Shared third |
| --- | --- | --- | --- | --- |
| 0 | 90.0 | 99.0 | 99.0 | 99.9 |
| 0.01 | 89.1 | 98.01 | 98.8119 | 98.901 |
| 0.05 | 85.5 | 94.05 | 97.8975 | 94.905 |
| 0.1 | 81.0 | 89.1 | 96.39 | 89.91 |
| 0.2 | 72.0 | 79.2 | 92.16 | 79.92 |

## Sources

[1] Kitano (2002). Systems biology: a brief overview. PMID 11872829. https://pubmed.ncbi.nlm.nih.gov/11872829/

[2] Machamer, Darden & Craver (2000). Thinking about Mechanisms. https://www.cambridge.org/core/journals/philosophy-of-science/article/thinking-about-mechanisms/CF5B6D178B59809DBED15FF80D22A1EF

[3] Chaudhry, Miao & Rehman. Physiology, Cardiovascular. StatPearls. PMID 29630249. https://pubmed.ncbi.nlm.nih.gov/29630249/

[4] Edelman & Gally (2001). Degeneracy and complexity in biological systems. PMID 11698650. https://pubmed.ncbi.nlm.nih.gov/11698650/

[5] Kitano (2004). Biological robustness. PMID 15520792. https://pubmed.ncbi.nlm.nih.gov/15520792/

[6] C. B. Burgamy (11 December 2026). BCSO / UBSRL. Constructive Scientific Revision. Research report.

[7] C. B. Burgamy (11 December 2026). BCSO and UBSRL. Optimized Scientific Engineering Engine, research release 2. Research report.

[8] The Future State of Computation (2026). Experimental Edition, study 02. Methods, paired observations and analysis in Experiments, records/02* and outputs/02.csv.

[9] The Future State of Computation (2026). Architecture comparison 02. Data and calculations in Series_Data/Research, bench.py and Comparisons/02.csv.

[10] NASA. Fault Tree Handbook with Aerospace Applications. https://s3vi.ndc.nasa.gov/ssri-kb/static/resources/Fault%20Tree%20Handbook_NASA.pdf#page=171

[11] The Future State of Computation (2026). Reproducibility supplement, Study 02. Analysis code in studies.py, Tables/02.csv.

[12] C. B. Burgamy (2026). Bioclinical Systems Research Core v2.2, External Scientific Review Edition. BCSO-UBSRL-RC-2.2, §§2–5. Author specification.

[13] Google, Site Reliability Engineering. Service Level Objectives. https://sre.google/sre-book/service-level-objectives/

Local paths in the citations refer to the author’s research archive. See the [data guide](../README.md) for the public record checks.
