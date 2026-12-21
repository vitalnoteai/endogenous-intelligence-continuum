# Separate transfer lock

The candidate revision in the signed sibling registration preceded all of these designs and draws. I read its follow-up brief only. There was no test execution against any entrant during authoring. The original P11 trials are closed.

Each of seven independent designs has 36 training examples, 10 query rows and 160 hidden probes. Within a task all 206 inputs are distinct. The source lists all explicit contrasts, accepted domains and stream labels. The cohort was fixed in its entirety. No problem or pilot result was removed. The first pilot passed. Before release I removed a redundant upper bound from one independent parity calculation and checked that tasks, targets and controls remained byte-identical.

The signed grader uses the original bounded interpreter. It checks expression size, depth, integer types, arithmetic validity, every public row, claimed predictions and all private probes. Each problem is all or nothing. Three alternative wrong rules per problem differ from the training and hidden outcomes. These checks establish some discriminating evidence. Finite examples cannot rule out other explanations. Each task is a small numerical subproblem, irrespective of its area label.

Python 3.14.3 commands from this directory are `python -B generate.py` and `python -B grade.py answers.json --out grades.json`. The scorer consumes three opaque slots of seven JSON answers each. Its output is independent of the review order.
