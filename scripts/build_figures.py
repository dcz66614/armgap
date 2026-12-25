import json,os
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
s=json.load(open(ROOT+"/results/summary.json"))
labels=["1-100\n(census)","101-1000","1001-5000","5001-15000"]
fig,ax=plt.subplots(figsize=(7,4.2))
series=[("truly_unresolved","#c0392b"),("has_arm64_latest","#2471a3"),("no_latest_tag","#7d3c98"),("separate_tag_resolved","#e67e22")]
for cat,color in series:
    ys=[p["pct"] for p in s["weighted"][cat]["per_stratum"]]
    ax.plot(labels,ys,marker="o",label=cat.replace("_"," "),color=color)
    # R1: label offsets hand-placed per stratum to avoid axis/line collisions
    offs={"truly_unresolved":[(16,2),(0,-16),(-20,4),(0,9)],"has_arm64_latest":[(0,8),(0,8),(6,8),(0,9)],
          "no_latest_tag":[(0,8),(0,9),(0,-16),(0,-16)],"separate_tag_resolved":[(0,7),(0,-15),(0,-15),(0,7)]}
    for i,y in enumerate(ys):
        ax.annotate(f"{y:.1f}%",(i,y),textcoords="offset points",xytext=offs[cat][i],ha="center",fontsize=8,color=color)
ax.set_ylabel("% of stratum"); ax.set_ylim(-8,108)
ax.legend(fontsize=8,loc='upper center',bbox_to_anchor=(0.5,-0.14),ncol=4,frameon=False); ax.grid(alpha=.3)
ax.set_title("linux/arm64 variant status by download-rank stratum (n=550)")
fig.tight_layout(); fig.savefig(ROOT+"/paper/figures/fig1_strata.pdf",bbox_inches="tight",pad_inches=0.25); fig.savefig(ROOT+"/figures/fig1_strata.png",dpi=150,bbox_inches="tight",pad_inches=0.25)
comp=s["weighted_composition_truly_unresolved"]["by_pull_band"]
order=[k for k in ["<=1M","1-10M","10-100M","100M-1B",">1B","unknown"] if k in comp]
vals=[comp[k]["weighted_share_pct"] for k in order]
fig,ax=plt.subplots(figsize=(7,4.2))
bars=ax.bar(order,vals,color="#c0392b")
for b,k in zip(bars,order):
    v=comp[k]["weighted_share_pct"]
    ax.annotate(f"{v:.1f}%\n(n={comp[k]['sample_k']})",(b.get_x()+b.get_width()/2,v),xytext=(0,4),textcoords="offset points",ha="center",fontsize=8)
ax.set_ylim(0,max(vals)*1.25 if vals else 1)
ax.set_ylabel("frame-weighted share of truly-unresolved (%)")
ax.set_xlabel("Hub pull_count band (sample n in labels; shares are frame-weighted)")
ax.set_title("Truly-unresolved composition by pull band (frame-weighted)")
fig.tight_layout(); fig.savefig(ROOT+"/paper/figures/fig2_composition.pdf",bbox_inches="tight",pad_inches=0.25); fig.savefig(ROOT+"/figures/fig2_composition.png",dpi=150,bbox_inches="tight",pad_inches=0.25)
print("figures done")
