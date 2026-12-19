# Source audit: the 122 Tier 1 records

Run on 2026-12-18 with `tools/verify_sources.py`, over every entry in field 23 of the Tier 1
records (122 records, 800 register entries).

## What the check actually asks

For an entry that names a journal volume and a first page, the tool asks PubMed for the
article at exactly those coordinates, then compares the title it finds with the title the
record claims. That is a sharper question than a title search: it asks whether there really
is an article where the record points, and whether it is the one named. Where PubMed has
nothing, it falls back to Crossref, by DOI when the entry carries one. A second pass searches
PubMed by title for the entries the first pass could not place.

The tool does not read the cited work. A verdict of MATCH means the reference exists and is
described correctly, not that it supports the claim it is attached to. That is a separate job.

## Result

| verdict | entries | meaning |
| --- | --- | --- |
| MATCH | 423 | resolved to the exact article, with year, volume and first page agreeing |
| MANUAL | 269 | a book, a drug label, a standard or a web resource: needs a licensed or official copy |
| INTERNAL | 65 | a release table in this repository, checked by the module checker |
| UNRESOLVED | 40 | neither registry indexes the work |
| REVIEW | 3 | a later paper carries the same title, so the coordinates need an eye |

No entry was found to point at the wrong article.

## The unresolved entries

These are mostly conference proceedings, book chapters and journals that number articles
rather than pages, which neither registry indexes by volume and page.


- BCSO_0632_Learning_rate_modulation.md S4: Adams RA, Stephan KE, Brown HR, Frith CD and Friston KJ, 2013, The computational anatomy of psychosis, Frontiers in Psychiatry 4:47.
- BCSO_0676_Precision_weighting.md S3: Adams RA, Stephan KE, Brown HR, Frith CD and Friston KJ, 2013, The computational anatomy of psychosis, Frontiers in Psychiatry 4:47.
- BCSO_0633_Modulatory_signal.md S1: Agnati LF, Fuxe K et al., 1995 and later reviews on volume transmission; see Fuxe K et al., 2007, From the Golgi-Cajal mapping to the transmitter-based characterization of the neuronal netwo
- BCSO_0813_Knowledge_update.md S7: Alchourrón CE, Gärdenfors P and Makinson D, 1985, On the logic of theory change: partial meet contraction and revision functions, Journal of Symbolic Logic 50(2):510 to 530.
- BCSO_0373_Alert.md S6: Ancker JS et al., 2017, Effects of workload, work complexity, and repeated alerts on alert fatigue in a clinical decision support system, BMC Medical Informatics and Decision Making 17:36.
- BCSO_0631_Gain_modulation.md S3: Annane D, Bellissant E and Cavaillon J-M, 2005, Septic shock, Lancet 365(9453):63 to 78.
- BCSO_0462_Baseline_state.md S3: Barnett AG, van der Pols JC and Dobson AJ, 2005, Regression to the mean: what it is and how to deal with it, International Journal of Epidemiology 34(1):215 to 220.
- BCSO_0675_Plasticity.md S1: Citri A and Malenka RC, 2008, Synaptic plasticity: multiple forms, functions, and mechanisms, Neuropsychopharmacology 33(1):18 to 41.
- BCSO_0401_Dose_adjustment.md S6: Cockcroft DW and Gault MH, 1976, Prediction of creatinine clearance from serum creatinine, Nephron 16(1):31 to 41.
- BCSO_0814_Model_validation.md S6: Collins GS et al., 2015, The TRIPOD statement, BMJ 350:g7594.
- BCSO_0814_Model_validation.md S7: Collins GS et al., 2024, TRIPOD+AI statement, BMJ 385:e078378.
- BCSO_0669_Credit_assignment.md S8: Fischhoff B, 1975, Hindsight is not equal to foresight: the effect of outcome knowledge on judgment under uncertainty, Journal of Experimental Psychology: Human Perception and Performance 1(
- BCSO_0674_Metacognitive_monitoring.md S7: Fleming SM and Lau HC, 2014, How to measure metacognition, Frontiers in Human Neuroscience 8:443.
- BCSO_0521_Efficacy.md S6: Furchgott RF, 1966, The use of beta-haloalkylamines in the differentiation of receptors and in the determination of dissociation constants of receptor-agonist complexes, Advances in Drug Res
- BCSO_0528_Partial_agonist.md S5: Furchgott RF, 1966, The use of beta-haloalkylamines in the differentiation of receptors and in the determination of dissociation constants of receptor-agonist complexes, Advances in Drug Res
- BCSO_0529_Pharmacological_target.md S8: Furchgott RF, 1966, The use of beta-haloalkylamines in the differentiation of receptors and in the determination of dissociation constants of receptor-agonist complexes, Advances in Drug Res
- BCSO_0474_Dataset.md S2: Gebru T, Morgenstern J, Vecchione B et al., 2021, Datasheets for datasets, Communications of the ACM 64(12):86 to 92.
- BCSO_0674_Metacognitive_monitoring.md S1: Gehring WJ, Goss B, Coles MGH, Meyer DE and Donchin E, 1993, A neural system for error detection and compensation, Psychological Science 4(6):385 to 390.
- BCSO_0812_Knowledge_claim.md S1: Groth P, Gibson A and Velterop J, 2010, The anatomy of a nanopublication, Information Services and Use 30(1-2):51 to 56.
- BCSO_0447_Principal.md S2: Jensen MC and Meckling WH, 1976, Theory of the firm: managerial behavior, agency costs and ownership structure, Journal of Financial Economics 3(4):305 to 360.
- BCSO_0671_Internal_model.md S8: Kalman RE, 1960, A new approach to linear filtering and prediction problems, Journal of Basic Engineering 82(1):35 to 45.
- BCSO_0676_Precision_weighting.md S7: Kalman RE, 1960, A new approach to linear filtering and prediction problems, Journal of Basic Engineering 82(1):35 to 45.
- BCSO_0438_Target_engagement.md S2: Kapur S, Zipursky R, Jones C, Remington G and Houle S, 2000, Relationship between dopamine D2 occupancy, clinical response, and side effects: a double-blind PET study of first-episode schizo
- BCSO_0462_Baseline_state.md S1: Kidney Disease: Improving Global Outcomes (KDIGO) Acute Kidney Injury Work Group, 2012, KDIGO Clinical Practice Guideline for Acute Kidney Injury, Kidney International Supplements 2(1):1 to 
- BCSO_0525_Modulation.md S4: La Rovere MT, Pinna GD and Raczak G, 2008, Baroreflex sensitivity: measurement and clinical implications, Annals of Noninvasive Electrocardiology 13(2):191 to 207; normal ranges are method-d
- BCSO_0443_Accountability.md S2: Matthias A, 2004, The responsibility gap: ascribing responsibility for the actions of learning automata, Ethics and Information Technology 6(3):175 to 183.
- BCSO_0501_Basin_of_attraction.md S2: Menck PJ, Heitzig J, Marwan N and Kurths J, 2013, How basin stability complements the linear-stability paradigm, Nature Physics 9:89 to 92, doi:10.1038/nphys2516.
- BCSO_0669_Credit_assignment.md S1: Minsky M, 1961, Steps toward artificial intelligence, Proceedings of the IRE 49(1):8 to 30.
- BCSO_0474_Dataset.md S3: Moreno-Torres JG, Raeder T, Alaiz-Rodríguez R, Chawla NV and Herrera F, 2012, A unifying view on dataset shift in classification, Pattern Recognition 45(1):521 to 530.
- BCSO_0811_Dataset_shift.md S1: Moreno-Torres JG, Raeder T, Alaiz-Rodríguez R, Chawla NV and Herrera F, 2012, A unifying view on dataset shift in classification, Pattern Recognition 45(1):521 to 530.
- BCSO_0513_Error.md S2: Norman DA, 1981, Categorization of action slips, Psychological Review 88(1):1 to 15.
- BCSO_0668_Attention.md S1: Posner MI and Petersen SE, 1990, The attention system of the human brain, Annual Review of Neuroscience 13:25 to 42.
- BCSO_0305_Parameter.md S5: Rybak MJ et al., 2020, Therapeutic monitoring of vancomycin for serious MRSA infections: a revised consensus guideline, American Journal of Health-System Pharmacy 77(11):835 to 864, doi:10.1
- BCSO_0307_Steady_state.md S5: Rybak MJ et al., 2020, Therapeutic monitoring of vancomycin for serious MRSA infections: a revised consensus guideline, American Journal of Health-System Pharmacy 77(11):835 to 864, doi:10.1
- BCSO_0811_Dataset_shift.md S8: Saerens M, Latinne P and Decaestecker C, 2002, Adjusting the outputs of a classifier to new a priori probabilities: a simple procedure, Neural Computation 14(1):21 to 41.
- BCSO_0443_Accountability.md S3: Santoni de Sio F and Mecacci G, 2021, Four responsibility gaps with artificial intelligence: why they matter and how to address them, Philosophy and Technology 34:1057 to 1084.
- BCSO_0677_Prediction_error.md S2: Schultz W, 1998, Predictive reward signal of dopamine neurons, Journal of Neurophysiology 80(1):1 to 27.
- BCSO_0854_Signal.md S4: Shannon CE, 1949, Communication in the presence of noise, Proceedings of the IRE 37(1):10 to 21.
- BCSO_0811_Dataset_shift.md S7: Shimodaira H, 2000, Improving predictive inference under covariate shift by weighting the log-likelihood function, Journal of Statistical Planning and Inference 90(2):227 to 244.
- BCSO_0630_Arousal_state.md S8: Yerkes RM and Dodson JD, 1908, The relation of strength of stimulus to rapidity of habit-formation, Journal of Comparative Neurology and Psychology 18:459 to 482.

## The three same-title cases

- BCSO_0329_Intervention_resistance.md S5: Blair JMA, Webber MA, Baylay AJ, Ogbolu DO and Piddock LJV, 2015, Molecular mechanisms of antibiotic resistance, Nature Reviews Microbiology 13(1):42 to 51, doi:10.1038/n
  a later paper carries the same title (Korean J Helicobacter Up Gastrointest Res 26:358 (2026)); the citation reads as the original publication, which these registries do not index
- BCSO_0447_Principal.md S1: Arrow KJ, 1963, Uncertainty and the welfare economics of medical care, American Economic Review 53(5):941 to 973.
  a later paper carries the same title (Bull World Health Organ 82:141 (2004)); the citation reads as the original publication, which these registries do not index
- BCSO_0854_Signal.md S3: Shannon CE, 1948, A mathematical theory of communication, Bell System Technical Journal 27:379 to 423 and 623 to 656.
  a later paper carries the same title (MD Comput 14:306 (1997)); the citation reads as the original publication, which these registries do not index

## What this does not cover

- The 269 MANUAL entries. Textbooks, drug labels, guidelines issued as PDFs and standards
  such as IEC 61508 need a licensed or official copy. Only licensed or open copies may be
  used; an unofficial scan of a copyrighted manual is not an acceptable source.
- Whether a source supports the sentence it is cited for. Every MATCH here says only that
  the reference is real and correctly described.
- The 1,298 numeric rows in field 16 across the 580 new classes. Their sources are in this
  audit, but the numbers themselves have not been read back out of those sources.
- Tiers 2 and 3. Run `python3 tools/verify_sources.py --tier 2 --out reports/source_audit_tier2.csv`
  to extend it.

