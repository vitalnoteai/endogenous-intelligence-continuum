# P2 intervention custody review

**Pass for the synthetic P2 custody and response test.** I served as the designated AI reviewer separate from the builder. On 2026-12-20 at 20:59 UTC I ran the frozen entry point once from a clean local Git archive of commit e2ab397bf6dff38f54c30a8df8d5854cf6942e95. I verified the archive's commitment against my prior manifest, supplied the exact input bytes, retained the output and retired the sample. No response was used to select, replace or retune cases.

The 36 groups comprise 12 per service. Each contains two matched workloads, a separate impossible case and a separate missing-observation case. One entropy record generated the ordered draws. Four potential pairs failed the strict increase rule. No duplicate family needed replacement. The included P1 author, original service judge and custody script preserve their original versions. The P2 selection rule and audit are in draw.py and draw.json.

The runner wrote the digest of all 36 forecast records before checking the responses with its separate grading implementation. I matched the stored seal against the forecasts and regenerated the 144 inputs. Using the original service judge independently of the trial grader, I checked the exact optimal costs of all 108 selected plans, 36 lower-bound impossibility certificates, 36 correct field requests and each original plan under tightened constraints.

| Service | Exact | Unchanged control | Still valid at higher cost | Infeasible |
| --- | ---: | ---: | ---: | ---: |
| Rail | 12/12 | 0/12 | 12 | 0 |
| Water | 12/12 | 0/12 | 0 | 12 |
| Manufacturing | 12/12 | 0/12 | 7 | 5 |
| Total | 36/36 | 0/36 | 19 | 17 |

Each pair was deliberately selected for a strictly higher exact optimum under tightening. A correct prior forecast must therefore fail as an unchanged response. This result assesses validity and cost predictions conditional on a material change. It cannot establish the natural frequency of such changes, sensitivity to unchanged cases, efficiency, or field performance.

The builder and AI reviewers share a host. Forecast production and checking ran sequentially in one trusted local Python process. The digest records an internal sequence without an external timestamping or isolation authority. My decision applies to this draw and the records I checked. Separate robustness tests belong to the grading reviewer. I make no claim of human or institutional endorsement.

## SHA-256 references

| Record | Digest |
| --- | --- |
| Precommitted manifest | f28bf4a5b694636e6e96d904d0acaaf5e00e58a64546578f0a6c5a35b8018ffd |
| Exact raw input | 6bb2ee0582e259eb8b14fd1194414add93409c964f77044d8ab11f567811b2ed |
| Frozen trial.py | c22678524e49f7b138e478e25093ca25dde5e58286eb93ea9ddefff3804f56a0 |
| Forecast digest inside evidence.seal | 6156fa28b5ac6ca945fd89c71836d98d1a5d9b2ca6e402436742e8aca23c9b50 |
| File evidence.seal | 0b3c22a220eed759d8712d047b6bd25ae11da952747e001596ce9c25dbfa3946 |
| File evidence.json | 447cc46d513935fb895ea9d6b119c75aaaa125c67005350622d178f7cc901cdf |

## Check the saved evidence

From this folder with Python 3.14, pass the directory containing evidence.json and evidence.seal. The command below assumes they are one directory above. It regenerates the input from the original seeds, binds the saved forecasts to the seal and re-evaluates the submitted actions without running the candidate.

~~~sh
python -B -I verify_receipt.py ..
~~~
