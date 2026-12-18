[Series index](../README.md) / The Emergence of Superior Intelligence / 26 of 30

# The Difference Between Learning and Discovering

Cody B. Burgamy MSN, M.Sc., RN, NREMT-P

## Finding

An exact solution can identify a law quickly when the correct terms are available. What happens when a necessary term is missing? I compared a direct linear solve with exhaustive subset selection on exact, noisy and cubic targets. On forty fresh cubic datasets I then expanded the representation. Every expanded fit recovered the generating response on unseen coordinates to within a root mean square error of 10⁻¹³. An automatic expansion rule solved all 100 mixed cubic cases and failed all 100 sine cases outside its available representation.

## Additional test

I gave the solver two possible descriptions, a quadratic basis and a complete cubic basis. For each dataset it fit on 36 points and tested the quadratic on another 36. An error above 10⁻⁸ triggered expansion. I reserved a further 72 points for the final measurement. The selector saw neither those outcomes nor a label identifying the generating family.

Across one hundred draws per family, the rule retained the smaller model on all quadratic datasets and expanded on every mixed cubic dataset. All 200 final prediction sets met the error threshold. The sine challenge triggered expansion every time and never met the threshold. Mean test error there was 0.3482. The machine could identify a deficiency and choose a supplied remedy. The last hundred cases identify a separate requirement for expanding the vocabulary itself.

[Methods, recorded observations and independent calculations](../Verification/README.md)

## Interpretation

On the cubic targets, searching 63 subsets still yielded zero exact recoveries in forty trials. Expanding the available terms changed what a solution could express. The experiment separates the work I did in supplying the additional term from the work the solver did in fitting it and predicting the withheld points. That division of labor is central to evaluating a claim of discovery.

The distinction I draw between fitting and discovery is operational. Fitting estimates the relationships a system already knows how to express. Discovery requires a reason to change that vocabulary and a measurement the new relationship predicts more accurately. The cubic experiment provides a repeatable test for that next capability.

## Comparison scope

The expanded basis was supplied. Exact recovery within it is not autonomous invention of arbitrary laws.

## Mechanism and representation

In Bioclinical Source Ontology (BCSO) a measurement belongs to a process, an input condition and an observed quantity. That structure lets a machine retain several candidate providers for the same estimate. Each candidate can agree with the record so far and assign a different value to an unmeasured condition. [7, 8]

Universal Bioclinical Systems Reasoning Language (UBSRL) can run each candidate forward before requesting another observation. The useful input is one that produces distinguishable predictions at an acceptable cost. In my experiment, setting n = 4 and r = 2 yielded a measured count of 64. Within the candidate family this selected the expression 2nr + 10n + 4r. [8]

## Table 1. Mean root mean square error on the underlying response at held-out coordinates. Each row summarizes forty fits. Below 1e-8 counts errors smaller than one hundred-millionth. [9]

| Truth | Fit | Solves per fit | Mean test RMSE | Below 1e-8 |
| --- | --- | --- | --- | --- |
| Exact | Direct | 1 | 0.0 | 40 |
| Exact | Subsets | 63 | 0.0 | 40 |
| Noise | Direct | 1 | 0.13633 | 0 |
| Noise | Subsets | 63 | 0.1053 | 0 |
| Cubic | Direct | 1 | 0.67679 | 0 |
| Cubic | Subsets | 63 | 0.6497 | 0 |

## Table 2. Three additional full-rank datasets with the six terms 1, x, y, x², xy and y². Each exhaustive search examined 63 nonempty subsets. [10, 11]

| Method | Examples matched | Exact solves | Maximum residual |
| --- | --- | --- | --- |
| Subset enumeration | 3 | 189 | 0 |
| Full-rank solution | 3 | 3 | 0 |

## Table 3. Reconstructed counts and illustrative 95% score intervals in percent. Positive calls describe observed precision in this case mix.

| Outcome | Correct | Total | Observed % | Lower % | Upper % |
| --- | --- | --- | --- | --- | --- |
| All decisions | 39 | 40 | 97.5 | 87.12 | 99.56 |
| Concealed | 19 | 20 | 95.0 | 76.39 | 99.11 |
| Controls | 20 | 20 | 100.0 | 83.89 | 100.0 |
| Positive calls | 19 | 19 | 100.0 | 83.18 | 100.0 |

## Sources

[1] Schmidt & Lipson (2009). Distilling free-form natural laws from experimental data. PMID 19342586. https://pubmed.ncbi.nlm.nih.gov/19342586/

[2] Pearl (1995). Causal diagrams for empirical research. https://academic.oup.com/biomet/article-abstract/82/4/669/251647

[3] C. B. Burgamy. The Recursive Intelligence Agent, experimental research manuscript.

[4] Hernán & Robins. Causal Inference: What If. https://miguelhernan.org/whatifbook

[5] Breiman (2001). Statistical Modeling. The Two Cultures. https://www.uio.no/studier/emner/matnat/math/STK9200/h21/breiman2001.pdf#page=1

[6] Rao & Ballard (1999). Predictive coding in the visual cortex: a functional interpretation of some extra-classical receptive-field effects. PMID 10195184. https://pubmed.ncbi.nlm.nih.gov/10195184/

[7] C. B. Burgamy (11 December 2026). BCSO / UBSRL. Constructive Scientific Revision. Research report.

[8] C. B. Burgamy (11 December 2026). Engineering the Capacity for Invention. BCSO and UBSRL research execution. Research report.

[9] The Future State of Computation (2026). Experimental Edition, study 26. Methods, paired observations and analysis in Experiments, records/26* and outputs/26.csv.

[10] C. B. Burgamy (11 December 2026). BCSO and UBSRL. Optimized Scientific Engineering Engine, research release 2. Research report.

[11] The Future State of Computation (2026). Architecture comparison 26. Data and calculations in Series_Data/Research, bench.py and Comparisons/26.csv.

[12] Shreffler & Huecker. Diagnostic Testing Accuracy. Sensitivity, Specificity, Predictive Values and Likelihood Ratios. PMID 32491423. https://pubmed.ncbi.nlm.nih.gov/32491423/

[13] The Future State of Computation (2026). Reproducibility supplement, Study 26. Analysis code in studies.py, Tables/26.csv.

[14] Brown, Cai & DasGupta (2001). Interval estimation for a binomial proportion. Statistical Science 16, 101–133. DOI 10.1214/ss/1009213286. https://doi.org/10.1214/ss/1009213286

[15] C. B. Burgamy (2026). Bioclinical Systems Research Core v2.2, External Scientific Review Edition. BCSO-UBSRL-RC-2.2, §§2–5. Author specification.

[16] Moons et al. (2015). Transparent Reporting of a Multivariable Prediction Model for Individual Prognosis or Diagnosis. Explanation and Elaboration. https://pubmed.ncbi.nlm.nih.gov/25560730/

Companion experiment on identifying and compiling a missing balance law
https://github.com/vitalnoteai/endogenous-intelligence-continuum/tree/main/06_Future_State_of_Computation/Discovery

Local paths in the citations refer to the author’s research archive. See the [data guide](../README.md) for the public record checks.
