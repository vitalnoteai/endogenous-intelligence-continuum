"""python docs.py URLS FOLDER/ : the documents of the scoreboard page (page.html), one file each. URLS: {"standing": "/_blob/..", ..} for the five files of board.py."""
import json,sys,datetime
urls=json.loads(sys.argv[1]);b=sys.argv[2];now=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
T=dict(standing=("Overall scores","EIC's latest index score beside the two strongest published models, worked out from their results on the same tests."),
tests=("Test by test","Results on each test in the index. EIC's come from our runs, the models' from published results."),
puzzles=("Grid puzzles","EIC's results on public ARC puzzles, with the best published result."),
runs=("Every version scored","One row for each EIC version that was scored."),
abilities=("Other abilities","Totals from sealed tests run in other parts of the project, entered by hand."))
json.dump(dict(title="EIC frontier scoreboard"),open(b+'d_meta.json','w'))
for k,(t,d) in T.items():
    json.dump(dict(title=t,description=d,source=dict(kind="file",url=urls[k],name=k+".json",format="json"),updated=dict(at=now,by="Claude"),fixed=True),open(b+f'd_{k}.json','w'))
json.dump(dict(text=open(__file__.replace('docs.py','page.html')).read()),open(b+'d_page.json','w'))
