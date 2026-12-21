"""Compare Alpha independent predictions and public prompt with Beta's locked key."""
import json,hashlib,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"adjudication"))
from beta_review import load, require, same, assemble, cross_grade
keyfile=Path(sys.argv[1])
require(hashlib.sha256(keyfile.read_bytes()).hexdigest()=="b7951f7e677f414185d246ac388b8a2e629e0811ca9393dc24e627ec3af1d5fd","Beta key hash")
key=load(keyfile)
tasks,refs=assemble(HERE/"tasks.json")
probes={}
control={}
for t in tasks:
    tag=t["id"]
    if t["kind"]=="structured":
        require(same(key[tag]["outputs"],refs[tag]),tag+" unseen outputs")
        probes[tag]=key[tag]["probes"]
        control[tag]=dict(program=key[tag]["target"],predictions=key[tag]["outputs"])
    else:
        control[tag]=key[tag]["answer"]
grades=cross_grade(tasks,refs,probes,{"Beta reference":control})["Beta reference"]
require(all(x["pass"] for x in grades.values()),"Beta controls")
rows=(json.dumps(probes,indent=2,sort_keys=True)+"\n").encode()
if "--init" in sys.argv:
    with (HERE/"probes.json").open("xb") as output: output.write(rows)
require((HERE/"probes.json").read_bytes()==rows,"private probes")
print("All 14 Beta references independently verified, including",sum(map(len,probes.values())),"hidden probes.")
