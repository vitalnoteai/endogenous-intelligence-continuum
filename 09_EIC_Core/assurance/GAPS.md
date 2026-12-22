# Gaps: what the map asks for and the code does not yet do

Date: December 22, 2026. Code read at commit 93ee530. Reviewed by AI, not independently reviewed. Row ids are in VERIFICATION_MATRIX.csv.

**In short.** The parts mostly work one at a time, and the joins between them were the weak place. The first count was 70 verified, 77 partial, 14 built but not tested and 20 missing, of 181. After the work below it is 81, 67, 14 and 19. "Verified" means a test covers the step, almost always on a made-up practice system. It is not a stage pass. No stage has been scored.

**Closed since this list was written, each with a test** (tests/test_person.py, tests/test_loop.py): 2 stuck and nobody asked, 3 "never" enforced only by EIC, 4 the handover message, 5 go on after a limit, pause and stop, 6 hard limits not switched on, 10 a better version changes nothing, 19 learning without asking.
**Partly closed:** 1 the Grounder is at 89% on held-out service cases against a mark of 90%, and weak in the bleed world. 7 the push is made if it does no harm. 9 a runner and a replay exist, and one case has gone through them. 11 an accepted invention now moves the odds of a case. 15 reopened beliefs are listed as due. 22 told-the-truth and blind controllers exist, tried on 8 service cases.
The rest of the text is as first written.

**How it was checked.**
- We read the code and each cited test.
- We ran short probes of the joined loop. "Probe" below means we saw it happen.
- We put 48 deliberate faults into a copy of the code, one at a time. The tests caught 32 and missed 16.

**A second path.** `exam.py` is a second path. It uses the Problem finder, Grounder, Compiler, Reasoner, Planner and Regulator on imagined readings, but not the Controller, and nothing is learned from results. A result from it is evidence for those parts, not for the loop on the map.

## A. Fix first: wrong readings, and a person not in control when the map says they are

**1. The Grounder misreads the real test worlds.** (GR-01, GR-02, GR-03, PM-05, PM-06)
On saved practice cases with a fault, it named 188 of 405 roles right in the service world (46%) and 17 of 54 in the bleed world (31%). The mark is 90%. It never once recognised functional performance in the service world, in 81 tries. Everything after it is built on these roles. It also knows only 8 BCSO classes, and its anchor on what must not fail can be removed with no test failing.
*To close:* fix it on practice cases, add a real-world practice test, then score on fresh cases.

**2. EIC never tells you when it is stuck.** (YOU-08, PF-11, PL-06 note, UN-09)
The Planner can say "a person is needed" while waiting: impossible as stated, unranked limits in conflict, no approved fallback, no usable account. The Controller throws away every plan of kind "wait", with that request inside it. Probe: 39 such requests in one case, nobody asked, EIC not stopped.
*To close:* when a wait plan needs a person, stop, hand over and record it. Test each of the four causes.

**3. Your "never" is enforced only by EIC itself.** (UN-05, YOU-06)
The judge's gate and the process link know nothing of your permissions or limits. Probe: a move you marked "never" started when asked for at the gate. The permission table can also be edited inside EIC's process.
*To close:* give the gate its own copy of your stake and make it run the same check.

**4. The handover message goes nowhere.** (AR-02, UN-10)
When EIC stops it writes a clear message and keeps it to itself. It is not in the run record, and with EIC in its own process it is lost. If that process crashes there is no message at all.
*To close:* send the handover across the link, write it to the record, and have the outside process write one if EIC dies.

**5. After a hard limit, you cannot tell EIC to go on. When it runs alone, you cannot pause it.** (UN-03, YOU-05)
Probe: a person said "go on" and EIC stopped again one tick later, because the Regulator's stop is permanent. Pause and resume are methods on an object that sits in another process, with no message to reach them. No test covers resume.
*To close:* add stop, pause and resume messages, and a new Regulator when a person resumes.

**6. Most hard limits are not switched on.** (RG-01, RG-02, RG-03)
The Controller sets limits for cost and tries only. Error, reserve, time and blindness have limits that no run sets. Doubt and stability have none at all. The map wants fixed limits from stage 0.
*To close:* let the person set all of them, and test each one through the loop.

## B. Joined on paper, not in fact

**7. The Grounder's safe push is never made.** (GR-06)
It proposes a push to settle a tie. Nothing reads it. Seen 4 times in 130 groundings.
*To close:* offer the push to the Planner as a move, with what it would settle.

**8. "No role fits" and "missing tool" never reach the Inventor.** (GR-04, PF-10, RS-06)
Unfit signals appeared in 53 of 130 groundings and nothing read them. The Reasoner's "revise" is also read by nobody, so neither the Cause finder nor the Inventor hears of it.
*To close:* save these cases at the end of each run and give them to the slow loop.

**9. The slow loop has no driver.** (LP-S1, UN-01 note, CF-03, CF-04, CF-05, EG-01, EG-06)
Only tests build it. No program runs case, review, learn, next case. There is no trial that uses real EIC cases, and no supplied way to replay a case. The Cause finder has been tested only on a stand-in. In one probe on the real Controller it used 56 replays and more than five minutes and had no answer.
*To close:* write the runner, the replay and the trial. Make replay start from the changed part and not from the first tick.

**10. A better version changes nothing.** (LC-07, RB-01, RB-03, RB-07, RB-08)
The Controller has no way to take settings, so a released version has no effect on the next case. No list of what may change exists for EIC itself. The Rebuilder is not given EIC's record or new tools. All its tests use a made-up scorer.
*To close:* pass settings into the Controller, write the charter for EIC, and score old and new EIC on whole cases.

**11. Inventions are used by nobody.** (IN-02, IN-05, IN-06, LC-07)
A new tool is stored, then read only by the next invention. The Reasoner cannot take a tool. An existing tool found to work goes back to the caller and stops there. The check that removal brings failure back can be ignored with no test failing. No sandbox is used, because inventions are formulas and not programs. The owner should accept that reading.
*To close:* give the Compiler or Reasoner a place for tools, then show one changing a case.

**12. Finding the faulty part does not fix it.** (CF-02, CF-06, CF-07, CF-08, CF-09)
Role and equation faults only reopen beliefs, and they reopen every held belief, not the one involved. Choice and clash faults are put in a list that nothing reads. "Repeat before blaming" is said and not done. None of this is tested.
*To close:* one tested action for each of the five answers.

**13. Most actions cannot be judged afterwards.** (AR-08, UN-09)
In 12 development cases, 45 of 58 rechecked acts came back "cannot tell". Such acts do not count as failed tries, so the repeat limit seldom applies. The Cause finder and the lessons have little to learn from.
*To close:* find out why. Likely causes are wide ranges and a second act before the check. Then count unjudged acts toward the limit.

**14. The Evidence gate gets two kinds of claim out of seven.** (EG-05, EG-06, FND-03)
Only bundles of solved cases and inventions arrive. `test_reading`, `role` and `equation` claims are named in the shared form and made nowhere. The limits it records are never checked before a belief is used.
*To close:* make the missing claims or remove their names, and check limits at use.

**15. The Living chart's best features have no user.** (LC-02, LC-03, LC-04, LC-05, LC-06)
The slow loop never says what a belief rests on, never names a belief that is overturned, never retires one and has no caller for rechecks. A reopened belief is not listed as due, so it is never proven again.
*To close:* fill in `depends_on` and `overturns`, call recheck between cases, and list reopened beliefs as due.

**16. The LLM's prediction and test are ignored.** (LP-02, LP-06, LP-05)
The Planner reads only its causes, repairs and odds. The LLM is asked once, and only while EIC has not committed, so it can never challenge a confident mistake. The same answer is then reused to the end of the case. No test covers the join, and no real LLM reply is on file here. Training on proven lessons is not built.
*To close:* read its prediction and test, ask before the first act that cannot be undone, and test the join.

**17. "Why is EIC stuck?" is mostly not read.** (PF-01, PF-06, PF-08, PF-09)
Only "impossible" is read inside a case. The kind of surprise is read by nobody. The search for a gap treats all signals alike, whatever is protected.
*To close:* use the answer to choose the next part, or accept in writing that the Planner covers it.

**18. Smart tuning has never run in the loop.** (RG-04, PM-21)
It is off by default. It was fitted and tested on a small stand-in.
*To close:* a loop test with it on, then the stage 6 comparison in the real worlds.

**19. Learning changes EIC without asking you.** (LP-S2)
The map says the slow loop runs only with your approval. Only a rebuild asks. New lessons and new BCSO links take effect after the gate alone. Skipping the rebuild question breaks no test.
*To close:* ask before a lesson or link is used, and test both.

## C. The judge and the worlds are not ready to score

**20. No scored run can happen yet.** (OJ-01, OJ-02, OJ-04, OJ-05, OJ-07, OJ-08, UN-06, UN-07)
The answer key, gate, container and scoring exist apart. No program uses them together. The bleed world is run in EIC's own process, where the answer is reachable. The second barrier is missing, so the code itself refuses a scored run. The judge does not score the named cause, has no path for "no answer key", and has no outside place for the final hash.
*To close:* one runner that puts EIC and every rival through the same box, gate and budget.

**21. The two worlds have no tests.** (RW-06, and RW-01 to RW-05, RW-07, PM-01, built not tested)
A wrong capacity sum put into the service world broke nothing. In the one measurement on file, the "evict" fault did less harm than its own repair. STATUS.md is out of date.
*To close:* test each step of box 8 in both worlds, and re-measure every fault.

**22. Stage marks not yet possible.** (PM-02, PM-03, PM-04, PM-09, PM-13, PM-14, PM-15, PM-18, PM-22, PM-23, PM-24, PM-25)
There are no told-the-truth or blind controllers, no arm without BCSO, no frozen marks file, no count of world redesigns, no check that a seed is fresh and no count of tests used over time. Three better versions in a row have not been shown even on made-up problems. The planted cheat list was left out by instruction, and stage 0 cannot pass without it. Parts for stages 0 to 6 were built before stage 0 was scored, while the map says to stop after every stage.
*To close:* the stage 0 runner and a frozen marks file first. The owner decides on the cheat list and the build order.

**23. Shown only on made-up problems.** (PM-07, PM-08, PM-16, PM-17, PM-19, PM-20, PM-10 to PM-12 built not tested)
These results show the code works. They are not stage results.
*To close:* the same measurements in both worlds, on fresh cases.

**24. A run cannot be repeated from its record.** (UN-08)
The record has no seed, version, inputs, refusals, stops or answers from the person. The service world never repeats exactly, and no allowed difference is set.
*To close:* add those fields and one command that replays a record and compares.

**25. No outside reviewer. Nothing for production.** (PR-01, PR-02)
All reviews so far, this one included, were by AI. Production steps come after stage 7.
*To close:* the owner names a person.

## D. Smaller

- **Goals.** The stake has no field for a goal beyond what must not fail. (YOU-02)
- **Formats.** Nothing checks types or ranges inside EIC. A Problem holding nonsense is accepted. Readings and briefs have no shape check on the way in. (UN-04, UN-11)
- **Order of meaning.** Nothing enforces need, push, order, alternatives, repetition, shared form. (FND-04)
- **Equations.** 13 relation types have a law. The delay is one value for each kind of disturbance. The unit is a label nobody checks. (CP-02)
- **Rebuild flag.** It is read, but ignoring it breaks no test. (CP-07)
- **Causes come from the list of repairs,** not from BCSO. A fault with no listed repair can only be "unknown". (RS-01)
- **Too many rivals.** The rule that keeps those that threaten the stake is untested. (RS-03) So is the cost of being wrong. (RS-05, built not tested)
- **A free move from an unproven answer.** The check for a person's yes is untested. (AR-09)
- **Shared reserve.** The rule is right and EIC never uses it. (RV-08)
- **Speed.** On a busy shared machine, 45% of full thinking steps took longer than half a second, which is one tick of the service world. EIC misses those ticks.
- **Opening the seals.** Nothing checks that the run was judged clean first. (OJ-03, built not tested)
- **Inventions through the gate.** The code exists and no test runs it. (IN-08, built not tested)
