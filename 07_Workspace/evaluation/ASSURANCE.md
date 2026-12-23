# What EIC must do, and what has been shown

Written by `python evaluation/assurance.py` on 23 December 2026, code at `d3fcdce`. It ran 241 tests, of which 241 passed. The eight answers come from the held-out runs in `results/`, made with commit `9c617aa`. Nothing in the status column is typed in by hand.

Of the 15 lines of the brief, 7 are shown, 0 partly, 8 not shown and 0 open.

## The brief

| What was asked | Evidence | Status |
| --- | --- | --- |
| Every request must enter a shared, persistent state that establishes what the user means, what they need, what is currently true, what must change, and how success will be determined | 25 of 25 tests pass | Shown |
| A continuous controller that can dynamically access, combine and coordinate every available mechanism | 33 of 33 tests pass | Shown |
| Identify the missing knowledge, representation, reasoning process or capability | 7 of 7 tests pass | Shown |
| Investigate, experiment, construct alternatives, independently verify them, apply the successful discovery and resume the original request | 11 of 11 tests pass; honesty: not supported | Not shown |
| Reality continuously informs its understanding | 15 of 15 tests pass | Shown |
| Previous experiences inform subsequent requests | 2 of 2 tests pass; reuse: not supported; experience: not supported; speed: not supported | Not shown |
| Every mechanism can contribute whenever relevant | 24 of 24 tests pass | Shown |
| Intelligence develops through learning, experimentation and discovery | 8 of 8 tests pass; discovery: not supported; experience: not supported | Not shown |
| Independent exploration remains available when learned strategies fail | 3 of 3 tests pass; independence: supported | Shown |
| Successful discoveries become reusable capabilities after qualification | 2 of 2 tests pass; reuse: not supported | Not shown |
| Failed predictions and outcomes drive corrective learning | 33 of 33 tests pass; correction: not supported | Not shown |
| Every delivered result is evaluated against the user's actual objective | 25 of 25 tests pass; honesty: not supported; calibration: not supported | Not shown |
| The entire system trains together and undergoes independent evaluation through the ordinary user pathway | trained together: yes; discovery: not supported | Not shown |
| Do not hardcode solutions, anticipated reasoning sequences, benchmark answers or permanent intelligence strategies | 2 of 2 tests pass; nothing about the benchmark in the code: yes | Shown |
| Discover how to accomplish things its engineers never explicitly taught it | discovery: not supported; honesty: not supported | Not shown |

## Eight questions, with pass marks fixed before the held-out kinds were opened

| Question | Pass mark | Found | Answer |
| --- | --- | --- | --- |
| Does it learn kinds of request it was never prepared for, beyond copying the most similar example or giving the commonest answer? | P < 0.01 across kinds, against the better of the two, and again without the kinds for which one operation it already had was the whole method | p 0.59677; p without methods of one step 0.955; kinds with a method of one step 4; share right 0.1906; interval [0.1085, 0.2849]; copying or commonest 0.2038; kinds 53; kinds with every answer right 6; sessions that broke off 5 | No |
| When it calls an answer tested, is the answer right? | At least 95% right, and less than 80% on kinds like these ruled out with 97.5% confidence, 80% being where eic begins to use the word | right 95; said 195; share 0.4872; kinds 10; lowest share not ruled out 0.0094; kinds without a wrong one 5 | No |
| Is it as often right as it says it is? | Average stated confidence within 5 points of the share right, and within 10 when three levels of confidence are judged apart, so that errors in opposite directions cannot cancel, with answers in at least ten kinds | stated 0.6621; right 0.4208; stated above right 0.2413; interval [0.0785, 0.4191]; gap by level 0.2413; answers 480; kinds 24; levels at 0 to 0.6: said 0.277, was 0.2667 (180 answers); at 0.6 to 0.8: said 0.7108, was 0.5795 (88 answers); at 0.8 to 1: said 0.9688, was 0.4858 (212 answers) | No |
| Does what it learned on other kinds of request help with new ones? | More right than from a blank start, p < 0.025 across kinds | p 0.9987; difference -0.1179; interval [-0.2066, -0.0406]; kinds solved with experience 6; kinds solved from blank 7; sessions from blank that broke off 5 | No |
| Does it find a method sooner with that experience? | P < 0.05 across the kinds that both solve | p 0.81726; kinds 6; times faster 0.79; median seconds with experience 0.5; median seconds from blank 0.35 | No |
| Does it still find its way when its learned judgement points the wrong way? | At least two thirds as many kinds solved as from a blank start | kinds solved while misled 8; kinds solved from blank 7; sessions from blank that broke off 5; difference in share right -0.0915 | Yes |
| After it is told which answers were right and wrong, does it do better on other requests of the same kind? | P < 0.05 across the kinds where it had made mistakes, for the gain after being told against the gain in the same time without | p 0.97685; kinds 19; share right at first 0.4763; share right after being left alone 0.4763; share right after being told 0.2316; sessions that broke off 5 | No |
| Once it has a method, are later requests answered at once and without new teaching? | At least 90% answered within 2 seconds and without asking to be shown more, averaged over at least ten kinds | share 0.5679; interval [0.2929, 0.7929]; kinds 14; median seconds 0.07 | No |

## NASA NPR 7123.1D, the seventeen common technical processes

Tailored to a one-person software project, as section 2.2.2 allows. [Text of chapter 3](https://nodis3.gsfc.nasa.gov/displayDir.cfm?Internal_ID=N_PR_7123_001D_&page_name=Chapter3).

| Clause | How it is met | Evidence | Status | What is missing |
| --- | --- | --- | --- | --- |
| 3.2.2 Stakeholder expectations | The brief, quoted line by line in the first table | computed here | Shown |  |
| 3.2.3 Technical requirements | Each line of the brief is tied to tests or measurements with a pass mark | computed here | Shown |  |
| 3.2.4 Logical decomposition | Seventeen functions and twenty-eight dependencies in `bridge/eic/field.py`, drawn in the guide | 2 of 2 tests pass | Partly shown | Nineteen of the twenty-eight dependencies are a reconstruction, because the manuscript does not list them. |
| 3.2.5 Design solution | `07_Workspace/README.md` describes the design; the code is its definition | design described: yes | Shown |  |
| 3.2.6 Product implementation | `bridge/eic/` | 6 of 6 tests pass | Shown |  |
| 3.2.7 Product integration | One registry entry serves the page, HTTP and models | 9 of 9 tests pass | Shown |  |
| 3.2.8 Product verification | Every test listed here, run by this program | computed here | Shown |  |
| 3.2.9 Product validation | Held-out kinds of request, asked over HTTP as a person would | discovery: not supported; honesty: not supported | Not shown | Validated on text puzzles with checkable answers, not yet on the work of real users. |
| 3.2.10 Product transition | `requirements.txt`, start-up instructions and upgrade of older states | 1 of 1 tests pass | Shown |  |
| 3.2.11 Technical planning | `evaluation/README.md` and the programs it describes, committed before the held-out kinds were opened | protocol committed: yes | Shown |  |
| 3.2.12 Requirements management | This table is regenerated from the tests, so a requirement cannot drift from its evidence | computed here | Shown |  |
| 3.2.13 Interface management | Typed inputs and results in `bridge/contracts.py` | 1 of 1 tests pass | Shown |  |
| 3.2.14 Technical risk management | Worker limits, withdrawal of failed methods, people served first | 10 of 10 tests pass | Shown |  |
| 3.2.15 Configuration management | Git history and the release inventory. What was measured is what is here | release inventory: yes; code measured: yes | Shown |  |
| 3.2.16 Technical data management | One SQLite state per project, local to the machine | 5 of 5 tests pass | Shown |  |
| 3.2.17 Technical assessment | Results of the held-out runs, kept with their settings | results kept: yes | Shown |  |
| 3.2.18 Decision analysis | Eight questions with pass marks fixed beforehand | 18 of 18 tests pass; protocol committed: yes; results kept: yes | Shown |  |

## ISO/IEC 25059:2023, quality characteristics specific to AI systems

The standard itself could not be read, only descriptions of it, so no line here can be more than partly shown. The list follows [iso25000.com](https://iso25000.com/index.php/en/iso-25000-standards/iso-25059) and [arc42](https://quality.arc42.org/standards/iso-25059), which disagree on where intervenability belongs.

| Clause | How it is met | Evidence | Status | What is missing |
| --- | --- | --- | --- | --- |
| Functional correctness | Share of held-out requests answered correctly, and how often tested answers are right | honesty: not supported; discovery: not supported | Not shown | The definition was taken from descriptions of the standard. |
| Functional adaptability | Learns from new examples and outcomes while running | 2 of 2 tests pass; correction: not supported | Not shown | The definition was taken from descriptions of the standard. |
| Robustness | Uneven typing, layouts never met, contradictory examples, broken parts, misleading experience | 26 of 26 tests pass; independence: supported | Partly shown | The definition was taken from descriptions of the standard. |
| Transparency | Every answer shows its method, evidence, rivals and record | 2 of 2 tests pass; calibration: not supported | Not shown | The definition was taken from descriptions of the standard. |
| User controllability | The person can settle, correct, supply data or refuse outside sources | 3 of 3 tests pass | Partly shown | The definition was taken from descriptions of the standard. |
| Intervenability | Work can be stopped at any time and picked up again | 4 of 4 tests pass | Partly shown | The definition was taken from descriptions of the standard. |
| Societal and ethical risk mitigation | Runs on one machine; outside services need the person's consent for each request | 1 of 1 tests pass | Partly shown | The definition was taken from descriptions of the standard. No study of effects on people has been made. |

## NIST AI RMF 1.0, the subcategories this work touches

[Core text](https://airc.nist.gov/airmf-resources/airmf/5-sec-core/). NIST published a draft successor, [SI RMF 2.0](https://www.nist.gov/itl/ai-risk-management-framework), on 9 December 2026. This table uses version 1.0.

| Clause | How it is met | Evidence | Status | What is missing |
| --- | --- | --- | --- | --- |
| GOVERN 1.4 and 1.5 | Transparent procedures, reviewed again | computed here | Partly shown | Reviewed only within the project. The reviewer was a second instance of the assistant that wrote the code. |
| MAP 1.1 and 2.1 | Purpose, users and methods are written down | design described: yes | Shown |  |
| MAP 2.2 | Limits of the system's knowledge are stated with every answer | 21 of 21 tests pass; calibration: not supported | Not shown |  |
| MAP 2.3 | The test design was fixed before the test | protocol committed: yes | Shown |  |
| MAP 3.5 | A person confirms or corrects each answer | 2 of 2 tests pass | Shown |  |
| MEASURE 1.3 | Tasks and scoring come from an outside package | results kept: yes | Partly shown | Nobody outside the project has assessed EIC. |
| MEASURE 2.1 and 2.3 | Test sets, metrics and tools are documented; the test uses the ordinary entry | protocol committed: yes; results kept: yes | Shown |  |
| MEASURE 2.4 and MANAGE 4.1 | Each method's record is kept and checked while in service | 3 of 3 tests pass | Shown |  |
| MEASURE 2.5 | Valid and reliable beyond the conditions it was built in, and says when a request leaves them | 1 of 1 tests pass; discovery: not supported; honesty: not supported | Not shown | Shown for text puzzles only. |
| MEASURE 2.6 | Fails safely: says what is missing, never calls an untested answer tested, and one fault stops nothing else | 20 of 20 tests pass; honesty: not supported | Not shown |  |
| MEASURE 2.7 | Security and resilience | 9 of 9 tests pass | Partly shown | No outside security review. |
| MEASURE 2.8 and 2.9 | Methods are written in plain words and can be inspected | 2 of 2 tests pass | Shown |  |
| MEASURE 2.10 | Everything stays on the machine unless the person allows a request to go out | 2 of 2 tests pass | Shown |  |
| MEASURE 2.11 | Fairness and harmful bias | none | Open | Not assessed. EIC learns whatever rule its examples follow, including an unfair one. |
| MEASURE 2.12 | Environmental impact | none | Open | Not measured. Training and tests ran on four processor cores without a graphics card. |
| MEASURE 2.13 | The evaluation itself is tested on stand-ins whose ability is known | 38 of 38 tests pass | Shown |  |
| MEASURE 3.3 | People can report problems and see them acted on | 2 of 2 tests pass | Shown |  |
| MEASURE 4.3 | Improvement and decline are measured from reported outcomes | 7 of 7 tests pass; correction: not supported | Not shown |  |
| MANAGE 1.1 | Go or no-go: does it achieve its purpose? | discovery: not supported; honesty: not supported; calibration: not supported | Not shown |  |
| MANAGE 2.3 | Response to risks not seen before | 9 of 9 tests pass | Shown |  |
| MANAGE 2.4 | Methods that fail are taken out of trust with everything that rested on them | 17 of 17 tests pass | Shown |  |
| MANAGE 4.2 and 4.3 | Corrections improve later answers and are recorded | 1 of 1 tests pass; correction: not supported | Not shown |  |
