"""Rebuild the synthetic exam files from the released seeds. No candidate code is loaded."""
import hashlib, json, subprocess, sys, tempfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
AUTHOR=ROOT/"author"
MANIFEST=json.loads((AUTHOR/"manifest.json").read_bytes())

def run(script,*args):
    subprocess.run([sys.executable,"-IB",str(script),*map(str,args)],check=True)

def same(folder,temp,names):
    for name in names:
        path=folder/name
        digest=hashlib.sha256((temp/name).read_bytes()).hexdigest()
        if digest!=MANIFEST[path.relative_to(AUTHOR).as_posix()] or (temp/name).read_bytes()!=path.read_bytes():
            raise ValueError("Reproduction mismatch in "+name)
        print("Reproduced",name,digest)

if __name__=="__main__":
    with tempfile.TemporaryDirectory() as temporary:
        tmp=Path(temporary)
        if (AUTHOR/"pairs.py").is_file():
            m,script=AUTHOR,AUTHOR/"pairs.py"
        else:
            m=AUTHOR/"mechanical"
            script=m/"author.py"
        run(script,"--entropy",m/"entropy.hex","--out",tmp)
        same(m,tmp,["mech.json","mech-key.json"])
        if (AUTHOR/"natural").is_dir():
            n=AUTHOR/"natural"
            run(n/"author.py","--entropy",n/"entropy.hex","--groups",128,"--out",tmp)
            same(n,tmp,["input.json","key.json","service.json"])
            run(n/"validate.py",n,"--groups",128)
