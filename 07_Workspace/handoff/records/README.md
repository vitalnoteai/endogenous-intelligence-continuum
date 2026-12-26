# What EIC did with its 303 practice requests

Taken from EIC's memory on 26 December 2026. No word of a question, an answer or a lesson is in here, because they come from public tests. The column `question` holds the first ten digits of the SHA-256 of the question's text, without spaces at either end, so whoever draws new questions can leave out those that were asked already. It says nothing about which half of a test a question comes from.

| File | One line is | Columns that need a word |
| --- | --- | --- |
| `requests.csv` | one request | `first_told`: what EIC was first told about its answer, empty if nobody told it. `what_went_wrong` and `detail`: the builder's reading of every answer that was called wrong. `own_check`: how EIC's last check of its own ended before that. `sureness`: how sure EIC said it was |
| `steps.csv` | one step EIC took | `request`: empty for steps that belong to no single request. `came_to`: `nothing` means that the step was cut off or ended without a result |
| `findings.csv` | one thing found on the way | `way`: how it was looked for |
| `lessons.csv` | one lesson from a mistake | `right_after`, `wrong_after`: how requests went that had seen it. That does not say that the lesson was the reason |
| `tools.csv` | one tool EIC made of a program | `tested` and `uses` are 0 for all of them |

`python numbers.py` works out the figures of the audit from these files.
