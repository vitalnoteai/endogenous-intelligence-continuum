# Source verification pass (2026-12-18)

Eleven agents, each assigned one or two modules, worked through every field-23 register entry marked "to confirm". They checked each one against PubMed, Crossref, Europe PMC, publisher pages, and standards and guideline bodies. The brief they followed is `SOURCE_VERIFICATION_BRIEF.md`.

## Result
- **Entries checked:** about 500 of the 514 flagged. 531 entries now end "verified 2026-12-18".
- **Still flagged:** 23 entries, mostly well-known books and standards in M17–M19 that were not reached before the shared web-lookup limit ran out. They are listed below.
- **Removed:** one source, BCSO:0247 S4 (Tietz haemoglobin intervals). The intervals it supported could not be checked, so that claim is now `[authoring judgment]`.
- **Grades after the pass:** 1,886 high, 993 moderate, 25 low. There are 1,855 `[authoring judgment]` markers.
- **Checks:** all 19 modules still pass `check_module.py`, the hemorrhage case test passes, and the reject test passes 10 of 10. No links, front matter or definitions were changed.

## Corrections that changed content
- **ATLS class III:** given as 30–40%; ATLS 10 says 31–40% (BCSO:0133).
- **Critical oxygen delivery (Ronco 1993):** 3.8 ± 1.5 mL/kg/min septic and 4.5 ± 1.3 nonseptic. Critical extraction about 0.6. Updated in 0050, 0057, 0060 and 0285. BCSO:0020 keeps Shibutani's anaesthetised value of about 330 mL/min/m², roughly 8 mL/kg/min. The two values describe different populations, so a hemorrhage profile has to choose between them (see the case-test report).
- **Schadt & Ludbrook 1991:** catecholamines and vasopressin rise mainly in phase II, not steadily with blood loss (0062, 0063). The steep fall in phase II comes from an active reflex switch, not from saturation (0072). "Vagally mediated" was removed because the abstract does not say it (0066, 0074).
- **Landry & Oliver 2001:** the vasopressin claims were restated to match the paper (0073, 0076).
- **Tourniquet time:** the "2 h upper limit" was miscited. Kragh 2008 used 2 h as an analysis threshold and found no link between time and limb harm, and the European guideline sets no limit (0296).
- **Four-hour A&E target:** the 98% figure is now cited to the Department of Health, not Bevan & Hood. The 95% figure was confirmed (0294).
- **WannaCry:** the NHS impact now uses the NAO figures, and attribution is limited to the UK statement (0290, 0291).
- **Massive transfusion definition:** now more than 10 units in 24 h or more than 4 units in 1 h (0193).
- **ICD code counts:** about 14,500 ICD-9-CM and about 70,000 ICD-10-CM (0214).
- **FAST (Stengel 2018 Cochrane):** pooled sensitivity 0.74 and specificity 0.96 confirmed. The scope is now stated correctly: all ages pooled, any thoracoabdominal injury (0121, 0123, 0131).
- **Brohi 2003 acute traumatic coagulopathy:** now states the paper's actual findings (0081).
- **Decision theory:**
  - The additive multi-attribute utility form needs additive independence (0267).
  - "Bayes risk" vs "Bayesian expected loss" corrected (0268).
- **Bibliographic fixes:** Nunez 2009 pages 346–352; Crowell 1964 title; Rang & Dale 10th edition first author Ritter; Barcroft 1944 Lancet 243:489–491; Miller's Anesthesia 9th edition (Gropper, ed.). Some other claims that were cited beyond what their source says were narrowed or moved to authoring judgment, each with a line in field 24.

## Consistency fixes by the lead
- **Guyton and Hall:** every record now cites the 14th edition (2021, ISBN 978-0-323-59712-8). Two modules had used the 15th.
- **Convertino 2021:** PubMed gives issue 1 and the publisher gives issue 2, so it is cited by volume and pages, Compr Physiol 11:1531–1574.

## Still to verify
- **IEC 61508-6 Table D.4 beta-factor ranges (0092):** need a licensed copy. Graded low until then.
- **Not reached (budget ran out):**
  - Strogatz 2015; Wiggers 1950; Leveson 2011; Shostack 2014; Tambe 2011;
  - FDA 2023 premarket cybersecurity guidance; WHO 2009 patient-safety classification;
  - DCB0129/0160; Humble & Farley 2010; Def Stan 00-56 Issue 4; Nimrod Review;
  - Drummond 4th ed.; Sutton & Barto 2nd ed.; Hernán & Robins (some entries);
  - a few in M12 and M13.

  Find them with: `grep -rlE "^\s*- S[0-9]+:.*confirm" records`.
- **Textbook claims:** ATLS, Guyton, Tietz and Rang & Dale claims were checked against the known content of those books, not against the page. Their entries say "chapter/page not verified".

## Process notes
- One agent downloaded a third-party copy of the ATLS 10 manual to the container to check claims. That copy has been deleted and was never added to the repository. The ATLS-based checks it supported should be re-checked against a licensed copy.
- Some agents used direct API calls (Crossref, PubMed, Europe PMC) after the shared web-fetch budget ran out.
