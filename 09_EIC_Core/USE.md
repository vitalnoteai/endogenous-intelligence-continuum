# How results reach real use, and come back

A receipt says that a result arrived. It does not say that the result worked. EIC cannot find that out alone: the person
who used it, or an instrument there, has to say so. `eic/use` is the path for that, from a request to a delivered result
and back.

1. **In.** Everything enters as a sealed word from one person (`door.py`). Only the owner gives orders. What is attached,
   and what others report, is kept as content and never followed. Every refusal reads the same.
2. **Work.** The understanding and the foundation do it, as before. What earlier results met in use is added to what the
   new one has to stand, unless the owner answered that question.
3. **Out.** A result is let go only when seven facts are all true (`out.py`). Otherwise it is held, with the reasons.
   Before it is sent EIC saves whom it goes to and that an outcome is owed.
   What goes out starts with plain steps, read off the design (`steps.py`): what to write down, who does what and when.
4. **After.** That a result arrived, that it can be used, that it was used and how it did are four separate records.
   Each stays unknown until somebody says it, and silence is never an answer. `Use.wake` looks at what is owed, asks when it is due, and says when to look next.
5. **Learned.** How often each condition was met in use becomes a lesson (`lessons.py`), if the owner allows learning. A lesson that nobody has seen again for a year is kept but not used.
   Open questions are ranked by how much their answer could change.

`brief.py` shortens a case without losing the sources that decide it.

## Joins

| With | How |
| --- | --- |
| Foundation | `Outside` for every delivery, `Duties`, `Log` and `Attending` for outcomes, `Run` in candidate mode for lessons |
| Understanding | `Mind.hear`, `correct`, `outcome`, `picture`, and `work.begin`, `report`, `accept` with the answers that count |
| Workspace | `07_Workspace/bridge`: `door.py` signs the browser in, `describe.py` takes a situation from a form, `use.py` works, sends, reports and reminds |

## Against the architecture of 22 December 2026

| Page | What it asks | Here |
| --- | --- | --- |
| 7, 22 | A receipt and a real outcome are separate records. Delivery, acceptance, completion and outcome are told apart. Silence is unknown | Done |
| 7, 25 | An unknown outside result blocks another attempt. The outside is read back first | Done. It is sent again only if it is certain that nothing is there |
| 25 | The forecast, the fallback, the time window and the effect key are saved before anything is sent, under live leave | Done |
| 7 | A missing follow-up has an owner and a time | Done |
| 11 | No access: a denial that tells nothing. A pause stops dispatch and accounts for what was already sent | Done |
| 11 | The user's instructions apart from untrusted content | Done, except text pasted into one's own message without quotation marks |
| 11 | Speech, images, video, files, code and tools | Text and description files only |
| 22 | A plan with several outside actions, checked again before each, replanned after each | One delivery for each result |
| 25 | Whether an effect can be undone is checked before it is made | Not checked. A delivered file can be deleted by hand |
| 23 | Later evidence against a conclusion takes back what rests on it and reopens the case | The lesson falls and the outcome is open again. Designs already made with that lesson are not reopened |
| 23 | A finding has its source, validity, dependencies, costs and review date | All but its costs |
| 23 | A finding that changes a shared method is qualified first | A lesson here is a fact about use, not a method. It counts from the first report on, and nobody has qualified that rule |

## What was measured

**The way round.** Two EICs got the same first request, delivered it and were told that it failed because records had been
copied. One could read that lesson and one could not. On a second request about another subject, the first held its result
back as not standing copies, and the second delivered it. One pair of runs on systems the engineer wrote. It shows that
the path is connected. It is no evidence of intelligence.

**Asking the most valuable question first,** in a made-up world, 400 runs, `practice/use_check.py 13`:

| Avoidable loss | EIC's starting guess holds | It does not hold |
| --- | --- | --- |
| Nobody ever asked | 4.64 | 27.85 |
| Oldest first | 2.72 | 7.87 |
| By lot | 2.64 | 7.95 |
| Worth most first | 2.57 | 7.38 |

Hearing back at all makes most of the difference. The order adds little when the starting guess is right. A first version
that looked only one answer ahead gave no gain that could be told from luck there. Looking up to ten ahead came out of
that. It was chosen with numbers 7 and 11 and then confirmed with 13 and 17.

## Limits

- Nobody has used a delivered result yet. Every outcome so far was made up for a test.
- Only a design can be delivered, as one file with its steps and its program. The form takes facts that are true or not. Amounts,
  times and handing something from one person to another need a description file.
- Whoever can read EIC's folder on the computer counts as the owner. Other servers on the same computer are sent the browser's
  pass as well, because browsers do not tell ports apart.
- EIC reminds only while the workspace runs. `python -m bridge.use` is for the computer's own timer, which is not set up.
- On Windows EIC searches with one process instead of four, and practice that compares copies of a process does not run.
- The starting guess, and how often something may go wrong before it counts, are the engineer's numbers.
