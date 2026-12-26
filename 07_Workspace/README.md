# EIC

**Going on with this work?** Start with [handoff/START_HERE.md](handoff/START_HERE.md). It says what works, what is broken and what is missing. Several parts described below have never worked on a real request.

EIC is one system that keeps running. Ask it for anything in your own words, or hand it files and a goal. It writes down what you mean, goes several ways to an answer, checks the result before you see it, says how sure it is, and learns from what became of it.

All of it runs on your own computer, including the language model with which it understands you. EIC is not superintelligent. [ENGINEERING.md](ENGINEERING.md) says what it has to reach, by whose measure, and which part serves what. [REPORT.md](REPORT.md) says what has been measured so far, the failures included.

## Start

You need Python 3.13, about 18 GB of free memory (the language model takes 11, and each search up to 3 more), 10 GB of disk space, and [llama.cpp](https://github.com/ggml-org/llama.cpp), which runs the language model:

| System | How to install llama.cpp |
| --- | --- |
| Mac, or Linux with Homebrew | `brew install llama.cpp` |
| Windows | `winget install llama.cpp` |
| Conda | `conda install -c conda-forge llama.cpp` |

Then, in this folder:

```bash
python -m pip install -r requirements.txt
```

```bash
python -B -m bridge.start
```

The first start fetches the language model once, 9.1 GB ([MiniCPM5-15B-A2.5B](https://huggingface.co/openbmb/MiniCPM5-15B-A2.5B-GGUF), Apache-2.0). When it says that EIC is ready, open [http://127.0.0.1:8714](http://127.0.0.1:8714/). If you already run a language model in Ollama, LM Studio or anything else with the usual chat interface, EIC finds it by itself and fetches nothing. In the last practice round on four processor cores, half of the ordinary questions were answered within 49 seconds, the quickest after 15, and the slowest used up the five minutes it was given. A whole piece of research work took 78 minutes the first time, and four and a half when the same kind of work came again. A stronger computer makes all of it faster.

[Other ways to connect](CONNECTIONS.md): Python, HTTP and MCP all reach the same entry, `eic.request`.

| Setting | What it changes |
| --- | --- |
| `EIC_MODEL_URL` | The address of another language model. Requests then go there. `none` works without one, and EIC can then only do what its older skills can |
| `EIC_MODEL_NAME`, `EIC_MODEL_KEY` | Which model to use there, and its key |
| `EIC_LIBRARY` | A folder with encyclopedias as [ZIM files](https://library.kiwix.org). EIC looks there first and asks Wikipedia only for what these books do not hold. The trials used `wikipedia_en_top1m_nopic` (the best-known million articles, 23 GB), `wikipedia_en_all_mini` (the beginning of every article, 14 GB), `wikipedia_en_medicine_nopic` (1 GB) and a book with the whole text of all other articles, which `python evaluation/make_library.py <folder>` makes from an [open data set](https://huggingface.co/datasets/HuggingFaceFW/finewiki) (6 GB, about an hour) |
| `EIC_LOOKUP` | `library` leaves only that library, `none` ends all look-ups |
| `EIC_HOME`, `EIC_STATE_DIR` | Where the language model and what EIC remembers are kept. Otherwise in `.eic` in your home folder |
| `EIC_STUDY_SECONDS` | How long EIC may go on learning after the last request. 600 unless you change it |
| `EIC_WORKERS` | How many searches may run at once |

## What happens to a request

There is one [shared state](bridge/eic/state.py), like one chart for a patient. Everything that EIC does reads it and writes to it, and it survives a restart: EIC picks up its unfinished work as soon as it is running again. The first thing that goes into it is what you mean, what you need it for, what is known, what is still missing, and how one could tell a right answer from a wrong one.

One [controller](bridge/eic/mind.py) runs all the time. On every pass it looks at all steps that could be taken, for every open request, and starts those that promise most for the time they take: answer from memory, look something up, write a program and run it, use one of the older skills or a tool that EIC made itself, think it through at length, check a result, take the work apart. Only the beginning is fixed: the request is taken in, and the language model answers it. What comes after that follows from the request and from what has worked before.

The language model inside EIC answers first, in its own way and without a word on how to go about it, because everything it was told about that made it worse. EIC then has to do better than that answer, or it leaves it alone. It also reads how firmly the model held the words that matter in it. Where that is loose, the answer is a guess, however certain it sounds, and EIC opens its library at once.

You can also show what you want in place of saying it, with a few examples and one case left open. EIC [sees them](bridge/eic/instances.py), looks for the rule behind them itself, and tries it on every one. What the language model makes of your examples only counts if it also gets one right whose result it was not told, as a laboratory runs a sample of known content along with the patients'.

A question with one right answer is settled [like a diagnosis](bridge/eic/thinking.py). Each way to an answer is a test that is wrong now and then, and EIC keeps count of how often. When two ways agree that do not share the same source of error, the answer becomes likelier. When they contradict each other, it becomes less so, and another test is ordered. EIC stops when it is certain enough, or when nothing it could still do is worth the wait, and tells you how sure it is and what that rests on. Where a mistake could hurt someone, it wants more certainty and puts the safe first step first. A text, a plan or a piece of code is tried or checked against each point of success by a step that did not write it, and written again where it falls short.

When nothing leads on, EIC names what is missing, a piece of knowledge, a way of looking at the problem, a step of reasoning or an ability, looks for it, and then goes on with what you asked.

```mermaid
flowchart TD
    person([You]) -- request, files, corrections --> state[(One shared state<br/>meaning, need, truth,<br/>change, success)]
    state --> controller{The controller weighs<br/>every possible step}
    controller --> ways[Remember, look up, compute,<br/>reason, use a skill or a tool,<br/>experiment]
    controller --> check[Check by other means<br/>than those that made it]
    controller --> learn[Work out what went wrong,<br/>make tools, test them]
    ways & check & learn --> state
    state -- answer, how sure, and why --> person
```

## Whole pieces of work

Give EIC a goal and files, with nothing about how it is done, and it [carries out the whole piece of work](bridge/eic/projects.py). The files are measured by a program first. EIC settles which method to use, and works out what every name in your formulas stands for. What you took for granted, such as a constant of nature or a well-known equation, it looks up, because an equation from memory is wrong too often.

The first program is written the way the language model goes about it by itself, without a word on how to work, because directions that seemed sensible made it worse. Where your request gives the formulas and that program leaves something open, EIC takes the work apart into small functions, each with the exact sentences of your request that it has to follow. A program [holds this plan against your request](bridge/eic/plans.py) before anyone follows it, because a drug that was never charted is never given: it names every formula that nobody was told to work out, and everything that has to be solved together and that nobody solves. EIC then adds what is missing. A function that is nothing but one of your formulas is taken over by a program as it stands.

Each of these functions is written and tried on real values before the next one begins, the way a drug is titrated. Those that follow an exact rule are written twice, by two dialogues that do not see each other, like a double check on a dose. Where the two do not give the same, it is decided with more thought. When the whole has run, a reader who did not write it goes through the program and the results. A change is only kept if the work is no worse for it. You get every file, and an account of what is certain and what is not. The best version so far is always kept ready, so when the time is up you get what there is, and are told what is missing.

Where the data hold something to measure against, EIC settles how the work will be judged before anyone begins, as vitals are taken before treatment. It writes [a program that reads one number](bridge/eic/target.py) from the data and the finished files, and takes that reading on the plainest guess first. 1 then means no better than guessing, and 0 means nothing is left to improve. That guess is also the first version, and nothing that reads worse is handed over. As soon as there are results, they are spoiled on purpose, and a measure that does not notice is laid aside. From there on EIC works towards the target, and what does not lower the reading is taken back.

Work that consists of many cases is read case by case, because nobody treats the average of a ward. [Each case keeps the best result it has had](bridge/eic/cases.py), a program looks for what those have in common that have not responded, and whoever goes on is told. A good average does not end the work as long as single cases stand out of it. A change that has no effect at all has not reached the results, as a drug does nothing when the line is not in the vein. So [it is counted which ways a program takes](bridge/eic/paths.py), and what was never reached is named. What comes next is [the kind of step that has brought most for the time it takes](bridge/eic/courses.py), counted over all earlier work. When no step promises much any more, the work is handed over. What two different methods found is compared column by column, and you are told where they disagree.

When the same kind of work comes again, EIC begins with the program that did it best before and reads the result with the same measure. Only if that does not read well does it look anything up or write anything new. What you have called wrong is not used again.

## What it learns

Tell EIC what became of an answer, with the buttons below it or as `outcome`. [What is kept](bridge/eic/experience.py):

- **How often each way has been right**, overall and for each kind of work. That moves what EIC tries first and how sure it says it is.
- **Lessons.** When an answer was wrong, EIC goes back over the steps, says what it takes for the cause and what it should have done, and tries the same request again with that lesson. A lesson that does not lead to the right answer is thrown away. If you tell it the right number, [a program calculates backwards](bridge/eic/backwards.py): it looks for the short calculation that leads from the numbers in your request to the right answer. One right answer usually leaves several open, and EIC then tries out what it knows and what its library says. Two or three of the same kind mostly leave one, and that becomes a tool, although nobody has told EIC the formula. If it does not fit one of the cases, the program first looks whether a single value was misread there, and otherwise the lesson says where it does not fit. From research work it learns without being told how it went: which way got further by its own measure, and which change helped most, is told to whoever does the next piece of work of that sort. Once nobody waits, it lays the better program beside the worse one and writes down which step decided it, because what the writers say of their programs mostly fits both.
- **Tools.** A program that solved a request is made more general and first works under supervision. It stands on its own after it has solved requests it was not made from. One failure takes it out of service again.
- **What rested on something faulty.** When a tool or a lesson turns out to be wrong, EIC finds every answer that was built on it, as after the recall of a drug. What stands on other ground is left alone. The rest is shown as in doubt, worked out again when nobody waits, and you read what has changed and why.
- **Early warnings.** When a way of answering gets worse, EIC does not wait until its average shows it. It adds up the evidence outcome by outcome, and from then on what that way did well before no longer speaks for it.
- **Rules from examples.** Give EIC worked examples of something it cannot do, and it looks for the rule behind them, tests it on examples that it kept aside, and says so if it finds none.

## Worlds that nobody explained

Placed in front of something that only shows a picture and takes actions, EIC [works out the rules by acting](bridge/eic/worlds.py). It tries each control once, tells apart what it moves, what is in the way and what merely ticks along, predicts what comes next, and mends its picture of the world where a prediction fails.

This part does not do what it is there for yet. In the one round on 17 public games of ARC-AGI-3 that it had never met, EIC scored 0.127 of 100, where people score 100: it finished six stages in five games and none in the other twelve. On the eight games it had been developed with, it scored 2.65.

## Your part in it

Your request never leaves this computer unless you connect a language model elsewhere. A look-up sends a few search words and shows you which. Programs that EIC writes run in a sealed process that can compute and nothing else. Stop, correct or redirect EIC at any time. The [seventeen functions](bridge/eic/field.py) of the [manuscript's](../01_Manuscript/Endogenous_Intelligence_Continuum_Corrected_2026.pdf) governing diagram are measured from real work, and a shortage in one shifts what is worth doing next. The solid arrows are stated in the manuscript. The dotted ones are a reconstruction, because it gives their number and not the list.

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

EIC is not for decisions about patients.

## The parts

| Part | What it does |
| --- | --- |
| [pathway](bridge/eic/pathway.py) | The one door, for people and for programs |
| [state](bridge/eic/state.py), [mind](bridge/eic/mind.py), [field](bridge/eic/field.py) | The shared state, the controller, and the seventeen functions that steer it |
| [thinking](bridge/eic/thinking.py), [thoughts](bridge/eic/thoughts.py), [instances](bridge/eic/instances.py) | How a request is thought through, the single steps of it, and the examples that a person shows in it |
| [projects](bridge/eic/projects.py), [target](bridge/eic/target.py), [cases](bridge/eic/cases.py), [courses](bridge/eic/courses.py), [paths](bridge/eic/paths.py) | Whole pieces of work with files: how they are done, measured, read case by case, and what comes next |
| [worlds](bridge/eic/worlds.py) | Worlds that explain nothing |
| [model](bridge/eic/model.py), [program](bridge/eic/program.py), [sources](bridge/eic/sources.py) | The language model, the sealed room for programs, and the reference works |
| [experience](bridge/eic/experience.py), [trust](bridge/eic/trust.py) | Lessons, tools and records, and how much each deserves to be believed |
| [mechanisms](bridge/eic/mechanisms.py), [inherited](bridge/eic/inherited.py) | The older skills and learners, put to work through the same entry |

A second way of learning rules from examples works without a language model and builds them from small operations. It does well where a rule is short and exact:

| Part | What it does |
| --- | --- |
| [reading](bridge/eic/reading.py), [understand](bridge/eic/understand.py) | Finds the structure that requests of one kind share, and separates facts from wording |
| [language](bridge/eic/language.py), [values](bridge/eic/values.py) | The small operations and kinds of value that every rule is made of |
| [search](bridge/eic/search.py), [solve](bridge/eic/solve.py), [tactics](bridge/eic/tactics.py), [steps](bridge/eic/steps.py), [constrain](bridge/eic/constrain.py), [latent](bridge/eic/latent.py), [scales](bridge/eic/scales.py), [tallies](bridge/eic/tallies.py), [reflect](bridge/eic/reflect.py) | Builds rules from the goal downward and from the facts upward |
| [precedent](bridge/eic/precedent.py), [learning](bridge/eic/learning.py), [policy](bridge/eic/policy.py), [practice](bridge/eic/practice.py) | Reuses and repairs earlier rules, and learns where searching pays |
| [second](bridge/eic/second.py), [cover](bridge/eic/cover.py), [margins](bridge/eic/margins.py) | Checks a rule with a second interpreter, and says where the examples leave it open |
| [workers](bridge/eic/workers.py) | Processes for heavy searches, with a limit on memory and time |

## Measuring it

Questions, answers and scoring come from others, and every trial goes through the ordinary entry. [ordinary.py](evaluation/ordinary.py) asks everyday questions of EIC and of its language model alone, [research.py](evaluation/research.py) hands over research tasks, [worlds.py](evaluation/worlds.py) plays unknown games, and [trials.py](evaluation/trials.py) examines understanding, correction and harm. The [guide to the trials](evaluation/README.md) says how to repeat them.

```bash
python -m unittest discover -s tests -p "test_*.py"
```

```bash
node tests/browser.js
```

## The individual skills

The search box in the workspace opens every older skill by itself, with a form and a worked sample: [decisions](bridge/continuum/finite_skill.py) from written requirements, [programs](bridge/continuum/repair_skill.py) from examples, [formulas](bridge/continuum/discovery_skill.py) from measurements, [service plans](bridge/continuum/service_campaign.py) from few readings, [written projects](bridge/continuum/projects.py) from a brief and files, and [observation planning](translator/README.md) for a stated model. The experiments on the 30 original simulators also need their source archive ([how to supply it](NATIVE.md)). The [design reference](reference/README.md) keeps the original interface handoff.

[ENGINEERING.md](ENGINEERING.md) and [REPORT.md](REPORT.md) govern. The other documents in this folder describe single parts or earlier plans, and where they say something else, these two are right.
