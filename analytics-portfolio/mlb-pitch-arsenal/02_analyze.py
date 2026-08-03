# -*- coding: utf-8 -*-
"""
02_analyze.py — MLB 2026 pitch arsenal / "stuff": which pitch TYPES miss bats and prevent
runs, what pitchers throw (usage), and the single most dominant pitches. From Savant
pitch-arsenal-stats (pitcher x pitch type). Outputs fig/*.png + data/results_arsenal.json.
"""
import os, json, warnings
warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data"); FIG = os.path.join(HERE, "fig"); os.makedirs(FIG, exist_ok=True)
for fp in [r"C:\Windows\Fonts\meiryo.ttc", r"C:\Windows\Fonts\YuGothM.ttc"]:
    if os.path.exists(fp):
        font_manager.fontManager.addfont(fp)
        matplotlib.rcParams["font.family"] = font_manager.FontProperties(fname=fp).get_name(); break
matplotlib.rcParams["axes.unicode_minus"] = False
NAVY = "#1f3b57"; RED = "#c0453b"; TEAL = "#2a9d8f"; GREY = "#9aa5b1"; ORANGE = "#e07a3f"

JP = {"4-Seam Fastball": "4シーム", "Sinker": "シンカー", "Cutter": "カッター",
      "Slider": "スライダー", "Sweeper": "スイーパー", "Curveball": "カーブ",
      "Slurve": "スラーブ", "Changeup": "チェンジアップ", "Split-Finger": "スプリット"}


def last(n):
    return str(n).split(",")[0].strip()


df = pd.read_csv(os.path.join(DATA, "pitch_arsenal_2026.csv"))
df["jp"] = df["pitch_name"].map(JP).fillna(df["pitch_name"])
for c in ["pitches", "whiff_percent", "run_value_per_100", "woba", "pa"]:
    df[c] = pd.to_numeric(df[c], errors="coerce")

# league aggregate by pitch type (pitches-weighted)
def wavg(g, col):
    return np.average(g[col], weights=g["pitches"])


rows = []
for name, g in df.groupby("jp"):
    rows.append({"pitch": name, "pitches": int(g["pitches"].sum()),
                 "whiff": round(wavg(g, "whiff_percent"), 1),
                 "rv100": round(wavg(g, "run_value_per_100"), 2),
                 "woba": round(wavg(g, "woba"), 3)})
agg = pd.DataFrame(rows)
agg["usage"] = (100 * agg["pitches"] / agg["pitches"].sum()).round(1)
agg = agg.sort_values("whiff", ascending=False)

# best individual pitches (min pitches for stability)
MINP = 250
strong = df[df["pitches"] >= MINP].copy()
nastiest = strong.nlargest(10, "whiff_percent")   # highest whiff%
# run value sign: check via corr with whiff (nasty pitch -> more whiffs -> which rv sign?)
rv_whiff_corr = float(np.corrcoef(strong["run_value_per_100"], strong["whiff_percent"])[0, 1])
best_rv = strong.nlargest(10, "run_value_per_100") if rv_whiff_corr > 0 else strong.nsmallest(10, "run_value_per_100")

res = {
    "by_type": agg.to_dict("records"),
    "rv_whiff_corr": round(rv_whiff_corr, 2),
    "min_pitches_indiv": MINP,
    "nastiest": nastiest.assign(name=nastiest["last_name, first_name"].map(last))[
        ["name", "jp", "whiff_percent", "woba", "pitches"]].round(3).to_dict("records"),
    "best_rv": best_rv.assign(name=best_rv["last_name, first_name"].map(last))[
        ["name", "jp", "run_value_per_100", "whiff_percent", "pitches"]].round(2).to_dict("records"),
}
with open(os.path.join(DATA, "results_arsenal.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2, default=str)

# fig1: whiff% by pitch type
fig, ax = plt.subplots(figsize=(8.8, 5.0))
a = agg.sort_values("whiff")
colors = [TEAL if w >= agg["whiff"].median() else NAVY for w in a["whiff"]]
ax.barh(a["pitch"], a["whiff"], color=colors)
for i, (_, r) in enumerate(a.iterrows()):
    ax.text(r["whiff"] + 0.2, i, f"{r['whiff']:.0f}%", va="center", fontsize=9)
ax.set_xlabel("空振り率 whiff%（スイングに対する空振り）")
ax.set_title("① 球種別 空振り率：どの球がバットを外すか（2026・使用数加重）", fontsize=12)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig1_whiff_by_type.png"), dpi=150, bbox_inches="tight"); plt.close()

# fig2: usage share by type
fig, ax = plt.subplots(figsize=(8.8, 5.0))
a = agg.sort_values("usage")
ax.barh(a["pitch"], a["usage"], color=ORANGE)
for i, (_, r) in enumerate(a.iterrows()):
    ax.text(r["usage"] + 0.3, i, f"{r['usage']:.0f}%", va="center", fontsize=9)
ax.set_xlabel("全投球に占める割合 (%)")
ax.set_title("② 球種別 使用割合：投手は何を投げているか", fontsize=12)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig2_usage.png"), dpi=150, bbox_inches="tight"); plt.close()

# fig3: nastiest individual pitches (whiff%)
n = nastiest.assign(name=nastiest["last_name, first_name"].map(last)).sort_values("whiff_percent")
labels = [f"{r['name']}（{r['jp']}）" for _, r in n.iterrows()]
fig, ax = plt.subplots(figsize=(9.0, 5.6))
ax.barh(range(len(n)), n["whiff_percent"], color=RED)
ax.set_yticks(range(len(n))); ax.set_yticklabels(labels, fontsize=8.6)
for i, (_, r) in enumerate(n.iterrows()):
    ax.text(r["whiff_percent"] + 0.4, i, f"{r['whiff_percent']:.0f}%", va="center", fontsize=8)
ax.set_xlabel("空振り率 whiff%"); ax.set_title(f"③ 最も『バットを外す』個別球種（{MINP}球以上）", fontsize=12)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig3_nastiest.png"), dpi=150, bbox_inches="tight"); plt.close()

# fig4: whiff% vs woba-against by pitch type (bubble = usage)
fig, ax = plt.subplots(figsize=(8.4, 5.8))
ax.scatter(agg["whiff"], agg["woba"], s=agg["usage"] * 22 + 40, color=NAVY, alpha=0.7, edgecolor="w")
for _, r in agg.iterrows():
    ax.annotate(r["pitch"], (r["whiff"], r["woba"]), fontsize=8.5, xytext=(4, 3), textcoords="offset points")
ax.set_xlabel("空振り率 whiff% →バットを外す"); ax.set_ylabel("被wOBA →打たれにくい(低いほど良い)")
ax.invert_yaxis()
ax.set_title("④ 球種の質：空振り率 × 被wOBA（円=使用割合）", fontsize=12)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig4_quality.png"), dpi=150, bbox_inches="tight"); plt.close()

print("by type (whiff desc):")
for r in res["by_type"]: print(f"  {r['pitch']}: whiff {r['whiff']}% usage {r['usage']}% woba {r['woba']} rv100 {r['rv100']}")
print("rv~whiff corr:", res["rv_whiff_corr"])
print("nastiest:", [(r["name"], r["jp"], r["whiff_percent"]) for r in res["nastiest"][:5]])
print("Charts + results_arsenal.json written.")
