"""Render the actual frozen microgrid load panel, without extrapolating data."""
import argparse
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

def main():
    p=argparse.ArgumentParser()
    p.add_argument("summary",type=Path)
    p.add_argument("output_stem",type=Path)
    args=p.parse_args()
    data=json.loads(args.summary.read_text())
    panel=data["peak_results"]
    methods=[("native_beam","Source beam","#697585","o"),
             ("direct_original","Original exact HiGHS","#cf8d25","s"),
             ("exact_revision","Revised exact controller","#117d8b","D")]
    plt.rcParams.update({"font.family":"DejaVu Sans","font.size":10,
                         "axes.spines.top":False,"axes.spines.right":False})
    fig,axes=plt.subplots(1,2,figsize=(11.8,4.9))
    for key,label,color,marker in methods:
        offered=[v["methods"][key]["total_offered_mwh"]/72 for v in panel]
        served=[v["methods"][key]["total_served_mwh"]/72 for v in panel]
        cpu=[v["methods"][key]["cpu_seconds"] for v in panel]
        axes[0].plot(offered,served,color=color,marker=marker,label=label,alpha=.85,
                     linewidth=1.3,markersize=5)
        axes[1].plot(offered,cpu,color=color,marker=marker,label=label,
                     linewidth=1.5,markersize=5)
    axes[0].axhline(24,color="#333333",ls=":",lw=1)
    axes[0].text(20.3,24.12,"24 MW source limit",fontsize=9)
    axes[0].set(xlabel="Offered constant demand (MW)",ylabel="Mean power delivered (MW)",
                title="Capacity is unchanged",ylim=(19.7,25.0))
    axes[1].set(xlabel="Offered constant demand (MW)",ylabel="Decision CPU for 72 steps (seconds)",
                title="Computational improvement depends on load",yscale="log")
    for ax in axes:
        ax.set_xticks([20.4,24,27.2,37.4]); ax.grid(alpha=.2)
    axes[1].legend(loc="lower right",fontsize=8)
    fig.suptitle("Full-capacity microgrid evaluation",fontsize=15,fontweight="bold",x=.08,ha="left")
    fig.text(.08,.025,"Frozen computational model: 72 hours per load; same 24 MW source and 28 MWh reserve.\n"
             "Full service passes at 20.4 and 24 MW; overload points retain shortfalls and runtime regressions.",fontsize=9)
    fig.tight_layout(rect=(.02,.10,1,.92))
    args.output_stem.parent.mkdir(parents=True,exist_ok=True)
    fig.savefig(args.output_stem.with_suffix('.png'),dpi=180,bbox_inches='tight')
    fig.savefig(args.output_stem.with_suffix('.svg'),bbox_inches='tight')

if __name__=='__main__':main()
