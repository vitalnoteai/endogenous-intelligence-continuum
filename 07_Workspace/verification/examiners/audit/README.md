# Reliability examination 01

A separate AI examiner in the shared workspace froze [11 tests](../../../tests/test_language_reliability.py) under the [registration](../REGISTRATION.md). It measured [4 passing on the reference](baseline.json) and [11 after repair](after.json). The second capture includes hashes of the modified files against its base checkout. The two original studies replayed with unchanged scores.

The examiner then [found three more invalid inputs](qualification_initial.json) accepted in lightweight verification. After tightening the version and kernel partition checks, [all 13 mutations were rejected](qualification_final.json) and the untouched study passed. This supplement was run by the builder. These development checks establish no independent institutional certification.

Run from 07_Workspace with the workspace Python.

~~~powershell
python -B -m unittest discover -s tests -p "test_language*.py"
python -B verification/examiners/audit/qualification_probes.py
python -B verification/language_study.py
python -B verification/frozen_study.py
~~~
