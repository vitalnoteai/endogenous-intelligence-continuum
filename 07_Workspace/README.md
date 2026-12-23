# EIC workspace

Ask EIC for something in your own words. If it already has a tested method for that kind of request, it answers. If it does not, it says what is missing, learns it from what you show it, tests what it learned on examples it kept aside, and then comes back to the request you made.

```bash
python -m pip install -r requirements.txt
```

```bash
python -B -m bridge.server
```

Then open [http://127.0.0.1:8714](http://127.0.0.1:8714/). [Other ways to connect](CONNECTIONS.md): Python, HTTP and MCP all reach the same entry, `eic.request`.

## What happens to a request

Every request enters one [shared state](bridge/eic/state.py) that survives restarts. It records what was asked, what kind of request it is, which facts it holds, what the answer has to look like, what is missing, and how success will be judged.

One [controller](bridge/eic/mind.py) runs continuously on that state. On every pass its functions propose work: read the request, look for a method, explore without learned habits, test a candidate, use another skill, answer, ask for evidence, recheck an old answer, practise, or retrain its own judgement. Each proposal is weighed by its learned chance of success, its cost and what the rest of the system needs, has to pass three gates (someone is not kept waiting, not too much is unproven at once, there is a way back), and is then compared with what really happened. No sequence of steps is written down anywhere.

```mermaid
flowchart TD
    person([You, a program or a model]) -- request, examples, data, outcome --> state[(Shared state)]
    state --> controller{<b>Anticipate and plan</b><br/>controller weighs all<br/>possible work}
    controller --> observe[<b>Observe and explain</b><br/>recognise the kind,<br/>read its structure,<br/>name what is missing]
    controller --> learn[<b>Learn and revise</b><br/>search, explore,<br/>adapt, practise,<br/>retune]
    controller --> verify[<b>Restore and verify</b><br/>test, audit,<br/>recheck, withdraw]
    controller --> deliver[<b>Deliver and assess</b><br/>answer, use a skill,<br/>ask]
    observe & learn & verify & deliver --> compare[what happened, set against what was expected]
    compare --> state
    deliver -- answer or question --> person
```

The governing diagram of the [manuscript](../01_Manuscript/Endogenous_Intelligence_Continuum_Corrected_2026.pdf) (Figure 2) names seventeen functions and twenty-eight dependencies between them. EIC measures how much each function is asked to do and how much it can, and lets a shortage in one weaken those that rely on it. That shifts what is worth doing next. The solid arrows are stated in the manuscript. The dotted ones are a reconstruction, because it gives their number and not the list. Every strength is a starting guess that experience revises.

```mermaid
flowchart TD
    perception[perception]
    memory[memory]
    knowledge[knowledge]
    reasoning[reasoning]
    causal_model[causal model]
    planning[planning]
    learning[learning]
    meta_learning[meta-learning]
    verification[verification]
    action_delivery[action delivery]
    resources[resources]
    coordination[coordination]
    environment[environment]
    recovery[recovery]
    governance[governance]
    care_infrastructure[care infrastructure]
    evidence[evidence]
    resources --> learning
    resources --> verification
    resources --> reasoning
    evidence --> causal_model
    evidence --> verification
    care_infrastructure --> action_delivery
    coordination --> action_delivery
    recovery --> learning
    recovery --> memory
    perception -.-> evidence
    perception -.-> reasoning
    memory -.-> knowledge
    memory -.-> perception
    knowledge -.-> reasoning
    knowledge -.-> planning
    reasoning -.-> planning
    reasoning -.-> knowledge
    causal_model -.-> planning
    planning -.-> coordination
    learning -.-> knowledge
    learning -.-> meta_learning
    meta_learning -.-> learning
    verification -.-> knowledge
    verification -.-> governance
    action_delivery -.-> environment
    environment -.-> evidence
    governance -.-> action_delivery
    care_infrastructure -.-> resources
```


| Part | What it does |
| --- | --- |
| [pathway](bridge/eic/pathway.py) | The one door. It takes the request, examples, data, corrections and how long the person will wait |
| [reading](bridge/eic/reading.py), [understand](bridge/eic/understand.py) | Finds the structure shared by requests of one kind and separates facts from wording, even when some are typed unevenly |
| [language](bridge/eic/language.py), [values](bridge/eic/values.py) | The small operations and kinds of value every method is made of. Some do a good deal by themselves, such as putting a list in order or working out a written calculation, so EIC says of every method how many operations it took. None of them belongs to a particular kind of request |
| [search](bridge/eic/search.py), [solve](bridge/eic/solve.py), [tactics](bridge/eic/tactics.py), [steps](bridge/eic/steps.py), [constrain](bridge/eic/constrain.py), [latent](bridge/eic/latent.py) | Builds methods from small operations, from the goal downward and from the facts upward |
| [scales](bridge/eic/scales.py), [tallies](bridge/eic/tallies.py) | Finds constants that no request mentions, such as limits, rates and offsets, writes them as simply as the examples allow, and keeps the ends of their range as rivals. Finds out which items of a list count, and whether the answer is those items, how many there are, or what they add up to |
| [reflect](bridge/eic/reflect.py) | Lets an answer contain a small investigation of its own, for requests that carry their own examples. It looks for the rule as long as the person can wait |
| [workers](bridge/eic/workers.py) | Does the heavy thinking in separate processes with a limit on memory and time, keeps unfinished investigations to go on with, and wraps up as soon as something newer matters more. One worker is kept free for answers, and if it is busy too, the longest search pauses for them |
| [precedent](bridge/eic/precedent.py), [learning](bridge/eic/learning.py) | Reuses earlier methods, repairs one part of a method that nearly works, and names pieces that several methods share |
| [inherited](bridge/eic/inherited.py), [mechanisms](bridge/eic/mechanisms.py) | Puts EIC's earlier learners and skills to work inside the same search |
| [second](bridge/eic/second.py), [cover](bridge/eic/cover.py), [margins](bridge/eic/margins.py), [trust](bridge/eic/trust.py) | Runs every method through a second, separately written interpreter, notes which parts of it the examples have put to use, measures how far each of its numbers could be moved before an example spoke against it, alone and together with the others, and learns from outcomes how much to believe it |
| [policy](bridge/eic/policy.py), [practice](bridge/eic/practice.py) | Learns where searching pays: what each operation is good for, from solved requests and problems EIC sets itself, and which approach to try first, from solved requests only. A request counts as solved once the rule has stood its test |
| [field](bridge/eic/field.py) | Seventeen functions and their dependencies. A shortage in one weakens those that rely on it, and shifts what is worth doing next |

When a request sounds like something one of the individual skills does, EIC uses that skill if you gave it the data, and otherwise tells you what the skill needs. A service outside this computer is only contacted if you allow it for that request.

A method is only called tested for requests like the ones it was tested on. If yours holds something none of the examples had, such as a longer list or a unit nobody mentioned, EIC says what is new, lowers its confidence and leaves the word tested out. The same holds when the examples leave room for more than one answer, when the answer itself would be unlike every known one, or when so few examples were kept aside that EIC is less than 80% sure. If readings of 130 were fine and readings of 144 were high, the limit may be 140 or 135, and a reading of 138 is exactly where nobody has shown EIC what to say. If two people worked the most hours and no example had two, it says that it does not know whom you mean. If it cannot read your request at all, it asks about the part it cannot place and spends no time searching for a rule it already has.

You can stop the work on any request, or tell EIC how much longer to look. What it learned on the way is kept.

When an answer turns out wrong, say so. If you know the right one, it becomes evidence. If you only know that it is wrong, that is kept too: EIC never gives that answer again, and asks for cases like it. The method loses its standing, and the answers that rested on it are shown as in doubt until they have been worked out again. The method may go on answering under the label fallible, with its real error rate, until something explains the known cases better. All known cases decide that together, so a few bad reports in a row do not undo a rule that is usually right. If always giving the commonest answer explains them just as well, EIC says that it has found no rule, and gives the commonest answer only if you ask for its best guess.

The next search starts from the method that failed, with the cases that speak against it in view, and beside it another search starts from nothing.

Rules compete by total length: the rule itself, plus what it costs to spell out every known case it gets wrong or leaves open. A longer rule that explains one odd case has to save more than it adds, so a single surprise does not turn a sound rule into a contrived one. Two or three do, if they share a cause. Until then EIC tells you when the two would answer differently.

## Measuring it

[evaluate.py](evaluation/evaluate.py) never imports EIC. It holds conversations over HTTP the way a person would, with tasks and scoring from [reasoning-gym](https://github.com/open-thought/reasoning-gym), which knows nothing about EIC. The [split](evaluation/split.json) keeps 53 kinds of task that were never used while building. The [protocol](evaluation/README.md) fixes the questions and pass marks beforehand, and [ASSURANCE.md](evaluation/ASSURANCE.md) lists every requirement with the tests and measurements behind it.

The test ran once, on 23 December 2026. EIC solved 6 of the 53 kinds completely and got 19% of all new questions right. Copying the most similar example or giving the commonest answer gets 11%, and the lead was too small and too uneven to pass the mark. So it has not been shown that EIC learns kinds of request it was never prepared for. All 95 answers it called tested were right, but they came from only five kinds. [REPORT.md](REPORT.md) says what this means and what caused it.

```bash
python -m unittest discover -s tests -p "test_*.py"
```

```bash
node tests/browser.js
```

## The individual skills

The search box in the workspace opens every skill on its own, with a form and a worked sample. Several learn from your data: [decisions](bridge/continuum/finite_skill.py) from written requirements, [programs](bridge/continuum/repair_skill.py) from examples, [formulas](bridge/continuum/discovery_skill.py) from measurements, [service plans](bridge/continuum/service_campaign.py) from few readings, [written projects](bridge/continuum/projects.py) from a brief and files, and [observation planning](translator/README.md) for a stated model. The experiments on the 30 original simulators also need their source archive ([how to supply it](NATIVE.md)).

The [design reference](reference/README.md) keeps the original interface handoff.
