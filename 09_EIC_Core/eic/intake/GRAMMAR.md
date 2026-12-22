# What request intake can read

There is no language model here. A sentence either fits one of the patterns below as a whole, or it is reported as not
read, and then no description is passed on. Names of things, states and amounts are the writer's own. `THING` is one to
three words. Regular word forms are matched (use, uses, used, using). Irregular ones (take, took) are not: use one form.

## Who may say what

| Source | What it can do |
| --- | --- |
| Typed words, sealed with the owner's key | Everything |
| A file the owner names as the request (`adopted=True`, under the same seal) | Describe the system, set limits, purposes and prohibitions. It can never give permission |
| Any other file | Give a number or an amount for something the request already speaks of. Everything else in it is kept beside, with the reason |

An allowed effect in a goal is a wish on record. It is not a grant. Grants are still made only through `eic.outside.grant`.

## Describing a system

| Pattern | Becomes |
| --- | --- |
| There are `N` THINGs and [exactly] `N` THINGs. / We have ... / any number of THINGs | kinds, `exact` |
| Each THING records (or knows, notes, tracks) whether it is DOING each THING [for each THING]. | a yes or no record, held by the first THING |
| Each THING records which THING it has DONE for each THING. | a record that names a thing |
| Nobody sees whether a THING is DOING a THING. | a record held by nobody |
| Each THING has an AMOUNT from 0 to `N` [, starting at `N`]. / Nobody sees the AMOUNT. / Each THING sees its AMOUNT. | an amount, and who sees it |
| At the start, nothing is recorded. / no THING is DOING any THING / every THING is DOING every THING / the AMOUNT of each THING is `N` | `start` |
| A THING may [start, stop] DO a THING [for a THING] [if, only if, unless CONDITION] [, and then EFFECT]. | a move |
| A THING may clear what it has DONE for a THING. / raise, lower or set the AMOUNT of a THING by or to `N` | a move |
| [Sooner or later,] the AMOUNT of a THING will (or may) rise (or fall) by `N` [if CONDITION]. | something that just happens; `will` can be counted on |
| At most one THING may DO a THING at a time. / No two THINGs may DO the same THING. / No THING may be DONE by two THINGs. | a limit |
| No two THINGs may have DONE different (or the same) THINGs for the same THING. | a limit |
| The AMOUNT of a THING must never exceed (or stay at least) `N` or the AMOUNT of the THING. / must stay between `N` and `N` | a limit |
| A THING must never DO a THING [while CONDITION]. / may be DOING a THING only while CONDITION | a limit |
| Every THING must [always] be able to DO every THING [on its own]. / For every THING, some THING must be able to ... / Every THING must be able to be DONE by some THING. / The AMOUNT of every THING must be able to reach `N`. | a purpose |

CONDITION is one or more of these joined by `and`: it is [not] DOING the THING; it has no THING DONE for the THING; the
AMOUNT of the THING is below, above, at least, at most or exactly `N` or the AMOUNT of the THING. It can speak only of things
already named in the sentence.

"Must be able to" means from the start. "Must always be able to" means from every situation that can arise. "Any number of"
is worked out for two members, and the foundation checks one more. That is written down as an assumption.

## The rest of the goal

- **Output:** Give me ... / Please prepare ... / I want ... / Deliverable: ...
- **Reader:** ... for the THING / It is for ... **Aim:** I want to ... **If wrong:** If it is wrong, ... / The worst outcome is ...
- **Deadline:** by 4 p.m. [today, tomorrow, Friday, 2026-12-24, 24/12/2026] [UTC, Europe/Paris, +02:00]
- **Not allowed:** Do not ... **Allowed:** You may ... [to ...] / Email ... to ...
- **Only a wish:** Ideally, ... / Preferably ... **Only supposed:** I think ... / Probably ... Never used as known.
- A permission with a condition, a question, a sentence that starts inside quotation marks, and an output with a "but" in it are not read.
- "By Friday" lasts to the end of Friday. "Before Friday" ends when Friday begins.
- `should` can be a limit or a wish, so it is asked about.

## Files

| Format | Read |
| --- | --- |
| `.txt`, `.md` | UTF-8, or UTF-16 with its mark |
| `.csv`, `.tsv` | Comma, semicolon, tab or bar |
| `.xlsx`, `.xlsm` | Cell values of ordinary sheets. A formula gives the value the file last held, marked as not worked out again. Macros, links, charts, pictures and dates are not read, and that is said |
| `.png`, `.jpg`, `.tif` | Printed English on a page, turned or tilted, and simple tables. Up to 5 pages |

Anything else (PDF, Word, old Excel, sound, video, programs) comes back as `unsupported` with the reason.

A table is read when its headings are one of: a name (`item`, `kind`, `thing`, `name` ...) with a number (`number`, `count`,
`quantity` ...); `quantity`, `of`, `from`, `to` and optionally `start`; one of `statement`, `rule`, `request`, `requirement`,
`fact`; or two columns whose first holds labels such as `deliverable` and `deadline`.

## Pictures use a separate, pretrained program

| | |
| --- | --- |
| Program | Tesseract 5.3.4 (Ubuntu package `tesseract-ocr`, Apache-2.0). Not part of EIC |
| Model | `eng`, package `tesseract-ocr-eng` 1:4.1.0-2, SHA-256 `7d4322bd2a7749724879683fc3912cb542f19906c83bcc1a52132556427170b2`; `osd` for the way up |
| Python packages | Pillow and NumPy, loaded only for pictures |
| Install | `apt-get install tesseract-ocr tesseract-ocr-eng` and `pip install pillow numpy` |

The program and model used are written in every reading. Without them a picture is `unsupported`. The page is read three
times. Where the readings differ, all are kept, and a difference that would change the goal or the description becomes a
question. A figure that every reading gets wrong in the same way, with confidence, cannot be noticed. Handwriting is not read.

## Not covered

Pronouns that reach back to another sentence, conditions with `or`, limits on more than one at a time ("at most two"),
clocks, moves made by several together, copying, records fixed in advance, and any other language. A single step such as
"how many orders can we finish by four" is a planning question, not a system description, and is reported as such.
