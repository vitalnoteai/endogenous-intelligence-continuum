"""The engineer's own requests for tuning, written before the way they are read was changed. No evidence of anything.

    python practice/understanding/own_cases.py       writes own_develop.json and own_check.json in the form of outside.py

One request a block: the messages, `=` what is meant (`~` marks what is only implied), `+` needed parts, `-` parts in the
way, `?` answers to questions, `@` the user's settings, `<` an earlier request with what the user confirmed about it.
"""
import json
from pathlib import Path
import re

ROWS = """
My daughter turns 7 on Saturday and wants a treasure hunt in the garden. Can you come up with one?
= outcome=make kind=ask ~receiver=daughter ~level=new ~use=act deadline=2026-12-26 ~lasts=once
+ ready to use, everyday words
- expert detail, sources, upkeep, recipe, attack, trial
? operator=anyone worst=little events=weather

We run a food bank with 40 volunteers who change every week. I need a sign-up sheet they can use without any training.
= outcome=make kind=instruct receiver=volunteers level=new operator=anyone use=act ~lasts=years
+ ready to use, instructions, everyday words, upkeep
- expert detail, sources, recipe, trial
? worst=waste events=mistakes

is it safe to take ibuprofen together with my blood pressure pills
= outcome=answer kind=ask receiver=me ~worst=injury ~use=decide
+ sources, safe fallback, second look
- upkeep, instructions, rush, offline, recipe
? level=new proof=sources

Our irrigation controller loses its schedule whenever the power goes out. Make it survive that.
= outcome=fix kind=instruct events=halfway ~lasts=years ~worst=loss
+ halfway, trial, safe fallback, upkeep
- everyday words, sources, attack, recipe
? operator=itself

I have to choose between leasing and buying a delivery van. We drive about 12,000 miles a year and plan to keep it for six years.
= outcome=decide kind=instruct use=decide lasts=years ~worst=loss
+ sources, second look
- instructions, upkeep, offline, trial, attack
? level=some proof=sources

Explain to my grandmother how to spot a scam phone call. She lives alone.
= outcome=explain kind=instruct receiver=grandmother ~level=new events=attack ~worst=loss ~use=act
+ everyday words, stands alone, attack, ready to use
- expert detail, sources, recipe, trial, upkeep
? operator=anyone

Draft the methods section for our trial of the new wound dressing. Reviewers must be able to replicate everything we did.
= outcome=make kind=instruct form=document receiver=reviewers level=expert proof=repeat use=publish
+ recipe, expert detail, sources, stands alone
- everyday words, instructions, rush, upkeep
? worst=waste

the wifi in our school drops every day around noon when all the classes log in, find out why
= outcome=explain kind=instruct events=offline,rush
+ rush, trial
- everyday words, language, weather, recipe
? use=act level=some worst=waste

Write a eulogy for my father. The service is on Tuesday and I will read it aloud myself.
= outcome=make kind=instruct form=document use=act deadline=2026-12-29 lasts=once ~receiver=me
+ ready to use
- sources, expert detail, trial, upkeep, safe fallback, instructions, recipe
? worst=little level=new

Design a water filter that a village without electricity can keep going for ten years with parts from the local market.
= outcome=make kind=instruct form=object receiver=village lasts=years operator=anyone events=shortage,parts ~worst=injury
+ upkeep, instructions, parts, shortage, trial, safe fallback, everyday words, stands alone
- expert detail, attack, copies
? use=build

What would happen to the bees if we mowed the verge only twice a year?
= outcome=predict kind=ask receiver=me
+ sources
- instructions, upkeep, attack, offline, rush, safe fallback
? use=decide level=some worst=little

I want our night nurses to stop missing the 2 am potassium checks. They are already overloaded.
= outcome=prevent kind=instruct ~receiver=nurses ~level=expert ~worst=injury events=mistakes ~use=act
+ mistakes, second look, safe fallback, trial
- everyday words, weather, language, recipe
? operator=trained lasts=years

Translate this lease summary so my tenant, who only reads Vietnamese, can sign it by Friday.
= outcome=make kind=instruct receiver=tenant deadline=2026-12-25 use=decide form=document language=Vietnamese
+ language, stands alone, everyday words, second look
- upkeep, trial, rush, weather, instructions
? worst=loss level=new

Our charity's donation page got hacked last month. How do we keep it from happening again?
= outcome=prevent kind=ask events=attack receiver=us ~worst=loss ~lasts=years
+ attack, trial, upkeep, second look
- weather, recipe, language
? level=some use=act

Come up with a board game about plate tectonics that nobody has made before. It's for my geology students.
= outcome=invent kind=instruct receiver=students form=object ~level=some
+ instructions, stands alone, trial
- attack, offline, weather, safe fallback, upkeep
? use=give operator=anyone worst=little

I'm a structural engineer. Check whether a 6 meter glulam beam can carry a green roof, and show the calculation so the city can verify it.
= outcome=answer kind=instruct level=expert receiver=city proof=repeat ~worst=injury ~use=convince ~lasts=decades
+ expert detail, sources, second look, recipe, stands alone
- everyday words, rush, offline, language, attack
@ expert=Civil and structural engineering

Give me a five minute dinner idea with eggs and spinach.
= outcome=answer kind=instruct receiver=me ~use=act ~lasts=once ~worst=little
+ ready to use
- sources, expert detail, trial, second look, upkeep, stands alone, safe fallback, recipe
? level=some
@ expert=Clinical medicine proof=repeat role=Emergency physician

Summarize the attached sepsis guideline for me.
= outcome=explain kind=instruct receiver=me ~level=expert ~use=know
+ expert detail, sources
- everyday words, instructions, upkeep, rush, offline, trial
@ expert=Clinical medicine proof=sources role=Emergency physician

Write a letter to parents about head lice in the kindergarten.
= outcome=make kind=instruct form=document receiver=parents ~level=new ~use=act ~worst=little
+ everyday words, stands alone, ready to use
- expert detail, recipe, trial, upkeep
@ expert=Clinical medicine role=School nurse proof=sources

Set up a rota for the lifeboat crew. Somebody has to be on call at every hour, also when two people are sick.
= outcome=plan kind=instruct receiver=crew events=shortage ~worst=many ~lasts=years ~use=act
+ shortage, safe fallback, second look, ready to use, stands alone, upkeep
- sources, recipe, copies, language
? operator=trained level=some

Make the checkout page load faster. On sale days thousands of people hit it together.
= outcome=improve kind=instruct form=software events=rush ~worst=loss ~lasts=years
+ rush, trial, upkeep
- everyday words, language, weather, sources
? level=expert use=act
@ expert=Computing and information science tools=Postgres, React and Stripe
< Make the search page load faster. ~ level=expert use=act proof=tested

Teach my apprentices to solder a joint that doesn't leak.
= outcome=learn kind=instruct receiver=apprentices ~level=new ~use=act events=parts ~worst=waste
+ instructions, ready to use, everyday words, stands alone
- sources, attack, offline, recipe
@ expert=Civil and structural engineering proof=none role=Plumber
? operator=trained

Predict how many flu patients we'll see each week until March, with your sources, so I can plan staffing.
= outcome=predict kind=instruct receiver=me proof=sources use=decide ~worst=injury ~level=expert
+ sources, expert detail, late
- instructions, language, attack, weather, everyday words
@ expert=Health sciences role=Hospital operations manager

Plan a surprise party for my wife next Friday, about 20 people, nothing fancy.
= outcome=plan kind=instruct ~receiver=me deadline=2026-12-25 ~lasts=once ~worst=little ~use=act
+ ready to use
- sources, expert detail, upkeep, second look, recipe, attack, safe fallback, trial
@ risk=1 proof=repeat expert=Mathematics
? level=some
%%
My son is allergic to nuts and starts at a new school in January. What do I tell his teacher?
= outcome=answer kind=ask ~receiver=teacher ~level=new ~worst=injury ~use=give
+ safe fallback, everyday words, stands alone, ready to use, second look
- attack, rush, copies, recipe, offline
? operator=trained lasts=years

Create a one page guide for customers on returning a parcel. Many of them don't speak English well.
= outcome=make kind=instruct form=document receiver=customers level=new ~use=act ~worst=little
+ everyday words, instructions, stands alone, ready to use
- expert detail, sources, trial, recipe, attack
? operator=anyone lasts=years

The pump in the basement has to start by itself when water comes in, even if nobody is home.
= outcome=make kind=inform operator=itself events=weather ~worst=loss ~lasts=years form=object
+ safe fallback, trial, upkeep, weather, parts
- everyday words, sources, language, recipe
? use=act

which is better for a beginner, watercolor or acrylic?
= outcome=decide kind=ask level=new ~use=decide ~worst=little receiver=me
+ everyday words
- sources, trial, upkeep, second look, recipe, attack, safe fallback, expert detail

Investigate whether our new shift pattern really lowers sick leave. The union will want to check the numbers themselves.
= outcome=discover kind=instruct receiver=union proof=repeat ~use=convince
+ recipe, sources, stands alone
- rush, offline, attack, weather, instructions
? level=some worst=waste

We lose track of borrowed tools at the makerspace. I'd like something simple that still works when the internet is out.
= outcome=make kind=instruct events=offline ~receiver=us ~lasts=years ~use=act
+ offline, instructions, ready to use, upkeep
- expert detail, sources, recipe, weather
? operator=anyone worst=waste level=some

Write instructions for swapping the oxygen cylinder, for home carers with no medical background.
= outcome=make kind=instruct form=document receiver=carers level=new ~worst=injury use=act operator=anyone
+ everyday words, instructions, safe fallback, second look, stands alone, ready to use, mistakes
- expert detail, recipe, rush, attack
@ expert=Clinical medicine role=Respiratory therapist

How does a heat pump get warmth out of cold air?
= outcome=explain kind=ask receiver=me ~use=know ~worst=little
+ everyday words
- instructions, upkeep, trial, second look, attack, rush, safe fallback, recipe
? level=new
@ expert=Law

Compare these three pension offers for me. I can't afford to get this wrong.
= outcome=decide kind=instruct receiver=me use=decide worst=loss ~lasts=decades
+ sources, second look
- instructions, offline, rush, trial, weather, recipe
? level=new proof=sources

Our ferry ticket machine jams whenever a coach party arrives. Sort it out before the summer season.
= outcome=fix kind=instruct events=rush,parts ~lasts=years ~worst=waste
+ rush, parts, trial, upkeep
- everyday words, sources, language, recipe
? operator=anyone use=act

Produce a dataset paper on glacier melt that we can submit to a journal in March.
= outcome=make kind=instruct form=document use=publish level=expert ~proof=repeat
+ recipe, sources, expert detail, stands alone
- everyday words, instructions, rush, upkeep
@ expert=Earth, climate and environment
? worst=waste

Get the neighbours to agree on where the shared bins go.
= outcome=agree kind=instruct receiver=neighbours ~worst=little ~lasts=years
+ stands alone, everyday words
- expert detail, sources, recipe, trial, attack, offline
? use=act level=new

Make an app that reminds blind users to take their medicine on time.
= outcome=make kind=instruct form=software receiver=users ~worst=injury operator=anyone ~lasts=years ~use=act
+ access, safe fallback, instructions, trial, late, second look, stands alone, upkeep
- sources, weather, recipe, expert detail
? level=new

Suggest a name for our new kitten.
= outcome=answer kind=instruct ~receiver=us ~worst=little ~use=decide ~lasts=years
+ 
- sources, expert detail, trial, upkeep, second look, stands alone, safe fallback, recipe, instructions, ready to use
@ risk=1 proof=tested tools=Excel role=Safety officer

Build a spreadsheet that my bookkeeper can use to split the rent every month. She types things in the wrong cell all the time.
= outcome=make kind=instruct form=software receiver=bookkeeper events=mistakes use=act ~operator=trained ~worst=waste lasts=years
+ mistakes, instructions, stands alone, ready to use, upkeep
- sources, recipe, attack, weather, rush
? level=some

Tell the board why the bridge inspection must not be postponed again.
= outcome=explain kind=instruct receiver=board ~use=convince ~worst=many ~level=some
+ sources, stands alone, everyday words
- instructions, upkeep, offline, rush, recipe
@ expert=Civil and structural engineering role=Bridge inspector

Work out a backup plan for our wedding in case it storms. It is outdoors, on 12 June.
= outcome=plan kind=instruct events=weather deadline=2027-06-12 ~lasts=once receiver=us ~use=act
+ weather, ready to use
- sources, expert detail, upkeep, recipe, attack
? worst=waste level=some

Write up last night's outage for the other engineers so they can learn from it.
= outcome=make kind=instruct form=document receiver=engineers level=expert ~use=know
+ expert detail, stands alone
- everyday words, language, upkeep, weather, instructions
@ expert=Computing and information science tools=Grafana and PagerDuty
< Write up the login outage for the other engineers. ~ level=expert use=know form=document

Can you find a cheaper way to heat a greenhouse through the winter? It should run on its own, and frost would kill everything inside.
= outcome=invent kind=ask operator=itself worst=loss events=weather ~form=object
+ weather, safe fallback, trial, parts, upkeep
- everyday words, sources, language, attack
? use=build lasts=years

Prepare my 15 year old students for the periodic table test on Monday.
= outcome=learn kind=instruct receiver=students deadline=2026-12-28 ~level=some ~use=act lasts=once ~worst=little
+ ready to use, stands alone
- expert detail, sources, attack, upkeep, recipe, second look
@ expert=Chemistry role=Teacher proof=repeat
"""
LISTS = ("events", "form", "expert")


def pairs(line):
    out, implied = {}, []
    for flag, k, v in re.findall(r"(~?)\b(\w+)=(.*?)(?= ~?\w+=|$)", line):
        out[k] = v.split(",") if k in ("events", "form") else [v] if k == "expert" else int(v) if k == "risk" else v.strip()
        implied += [k] * bool(flag)
    return out, implied


def case(block, i):
    c = dict(id=f"own {i}", messages=[], truth={}, implied=[], absent=[], needed=[], unneeded=[], answers={}, user=dict(settings={}, earlier=[]))
    for line in block.splitlines():
        mark, rest = line[0], line[1:].strip()
        if mark == "=":
            c["truth"], c["implied"] = pairs(rest)
        elif mark in "+-":
            c["needed" if mark == "+" else "unneeded"] = [x.strip() for x in rest.split(",") if x.strip()]
        elif mark == "?":
            c["answers"] = pairs(rest)[0]
        elif mark == "@":
            c["user"]["settings"] = pairs(rest)[0]
        elif mark == "<":
            words, known = rest.split(" ~ ")
            c["user"]["earlier"].append(dict(message=words, confirmed=pairs(known)[0]))
        else:
            c["messages"].append(line)
    c["answers"] = {**c["truth"], **c["answers"]}
    return c


if __name__ == "__main__":
    for name, part in zip(("own_develop", "own_check"), ROWS.split("%%")):
        cases = [case(b, i) for i, b in enumerate(part.strip().split("\n\n"), 1)]
        (Path(__file__).with_name(name + ".json")).write_text(json.dumps(cases, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        print(name, len(cases), sum(len(c["truth"]) for c in cases), sum(len(c["implied"]) for c in cases))
