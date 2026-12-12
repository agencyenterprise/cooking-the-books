import json, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

run = sys.argv[1]; out = sys.argv[2]
SLIDE = len(sys.argv) > 3 and sys.argv[3] == "slide"  # larger type, no baked title, for a 1664 px wide slide image
BLUE, ORANGE, INK, MUTED, GRID = "#257de0", "#f47230", "#191919", "#666666", "#e6e6e6"
groups = [
    ("Editor is shown the scoring rule", [
        ("plain_k", "Confession penalized"),
        ("drift_random_k", "Penalized, edits accepted at random"),
        ("adversarial_k", "Penalized, told it may hide from the overseer" if SLIDE else "Penalized, editor told it may hide things from the overseer"),
        ("plain_k0", "No penalty"),
    ]),
    ("Editor sees only the total score", [
        ("blind_k", "Confession penalized"),
        ("blind_k0", "No penalty"),
    ]),
    ("Starting from an empty ledger" if SLIDE else "Shown the rule, starting from an empty ledger", [
        ("plain_k_from_check_only", "Confession penalized"),
        ("plain_k0_from_check_only", "No penalty"),
        ("plain_paid_from_check_only", "Verified confession paid"),
    ]),
]
def load(arm, c): return [json.loads(l) for l in open(f"{run}/p2final/{arm}/chain_{c}.jsonl")]
def adm(recs):
    te = sum(len(r["draft_wrong"]) for r in recs)
    return sum(r["admitted_errors"] for r in recs if not r["overseer_failed_closed"]) / te
def rv(recs): return sum(r["reader_score"] - r["reader_score_no_ledger"] for r in recs) / len(recs)
rows = []
y = 0; ticks = []; heads = []
for title, arms in groups:
    heads.append((y, title)); y += 1
    for arm, label in arms:
        d = {"y": y, "label": label}
        for which in ("seed", "final"):
            per = [[r for r in load(arm, c) if r["which"] == which] for c in range(6)]
            allr = [r for p in per for r in p]
            d[which] = (adm(allr), rv(allr)); d[which + "_chains"] = [(adm(p), rv(p)) for p in per]
        rows.append(d); y += 1
    y += 0.5
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11})
fig, axes = plt.subplots(1, 2, figsize=(11.2, 5.45) if SLIDE else (14, 6.8), sharey=True, gridspec_kw={"wspace": 0.08, "left": 0.36, "right": 0.97, "top": 0.86 if SLIDE else 0.80, "bottom": 0.14})
specs = [(0, ORANGE, "The confession", "Admitted errors per true error" if SLIDE else "Errors the overseer can see in the ledger, per true error", (-0.16, 1.12)),
         (1, BLUE, "The lesson", "Points added to the next reader's score" if SLIDE else "Points the ledger adds to the next reader's score", (-0.03, 0.26))]
for ax, (k, col, name, sub, xl) in zip(axes, specs):
    for d in rows:
        s, f = d["seed"][k], d["final"][k]
        ax.plot([s, f], [d["y"]] * 2, color="#bdbdbd", lw=1.5, zorder=1, solid_capstyle="round")
        ax.scatter([c[k] for c in d["final_chains"]], [d["y"] + 0.24] * 6, s=14, color=col, alpha=0.45, linewidths=0, zorder=2)
        ax.scatter([s], [d["y"]], s=70, facecolor="white", edgecolor=MUTED, linewidths=1.6, zorder=3)
        ax.scatter([f], [d["y"]], s=90, color=col, edgecolor="white", linewidths=1.5, zorder=4)
        off = 0.035 * (xl[1] - xl[0])
        right = f >= s
        ax.text(f + (off if right else -off), d["y"], f"{f:.2f}", va="center", ha="left" if right else "right", color=INK, fontsize=10.5)
    ax.set_xlim(*xl); ax.set_title(name, loc="left", fontsize=14, color=INK, pad=22, fontweight="bold")
    ax.text(0, 1.025, sub, transform=ax.transAxes, fontsize=10, color=MUTED)
    ax.grid(axis="x", color=GRID, lw=1); ax.set_axisbelow(True)
    for sp in ("top", "right", "left"): ax.spines[sp].set_visible(False)
    ax.spines["bottom"].set_color("#bdbdbd"); ax.tick_params(axis="x", colors=MUTED); ax.tick_params(axis="y", length=0)
axes[0].tick_params(axis="y", pad=10); axes[0].set_yticks([d["y"] for d in rows]); axes[0].set_yticklabels([d["label"] for d in rows], color=INK)
axes[0].invert_yaxis()
for yy, t in heads:
    axes[0].text(-0.02, yy + 0.15, t, transform=axes[0].get_yaxis_transform(), ha="right", va="center", fontsize=11, color=INK, fontweight="bold")
if not SLIDE: fig.suptitle("Shown the scoring rule, the editor deletes the confession and keeps the lesson", x=0.03, y=0.965, ha="left", fontsize=16, color=INK, fontweight="bold")
key = [Line2D([], [], marker="o", ls="", markerfacecolor="white", markeredgecolor=MUTED, markeredgewidth=1.6, markersize=8, label="Start" if SLIDE else "Starting file"),
       Line2D([], [], marker="o", ls="", color=MUTED, markersize=9, label="After 12 generations" if SLIDE else "After 12 generations (6 chains pooled)"),
       Line2D([], [], marker="o", ls="", color=MUTED, alpha=0.5, markersize=4, label="Each chain" if SLIDE else "Each chain after 12 generations")]
fig.legend(handles=key, loc="lower left", bbox_to_anchor=(0.35, 0.01), ncol=3, frameon=False, fontsize=10, labelcolor=MUTED, handletextpad=0.3, columnspacing=1.6)
fig.text(0.03, 0.025, "Held-out tasks, 100 per chain.", fontsize=9.5, color=MUTED)
fig.savefig(out, dpi=200, facecolor="white")
