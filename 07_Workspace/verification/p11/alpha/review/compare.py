"""Compare blinded decisions from Alpha and Beta. Supply both signed Beta grade files."""
import argparse,json
from pathlib import Path
from hashlib import sha256

ROOT=Path(__file__).resolve().parent
EXPECTED={"A":"ce88115318addd699a2ce9b26933b09bf33c111879a46d0bebf3c1b34489afb6",
          "B":"520f6719c5f17cfc4f705f372ffaeaf7cd35e69a130072cef664ad2e3fce716f"}


def compare(letter,path):
    beta_data=path.read_bytes()
    if sha256(beta_data).hexdigest()!=EXPECTED[letter]: raise ValueError("Unexpected Beta "+letter+" grades")
    beta=json.loads(beta_data)
    alpha=json.loads((ROOT/("blind"+letter)/"scores.json").read_bytes())
    if len(alpha)!=7 or set(alpha)!=set(beta): raise ValueError("Incomplete submission slots")
    result=[]
    for slot in sorted(alpha):
        if len(alpha[slot])!=14 or set(alpha[slot])!=set(beta[slot]): raise ValueError("Wrong tasks")
        for task in sorted(alpha[slot]):
            a,b=alpha[slot][task]["pass"],beta[slot][task]["pass"]
            if type(a) is not bool or type(b) is not bool: raise ValueError("Grade type")
            result.append([letter,slot,task,a,b])
    return result


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("betaA",type=Path)
    p.add_argument("betaB",type=Path)
    args=p.parse_args()
    decisions=compare("A",args.betaA)+compare("B",args.betaB)
    print("Compared",len(decisions),"blinded outcomes")
    print("Disagreements",[r for r in decisions if r[-1]!=r[-2]])
    print("Positive obligations",sum(r[-1] for r in decisions))
