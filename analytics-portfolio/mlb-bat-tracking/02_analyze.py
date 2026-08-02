# -*- coding: utf-8 -*-
"""
02_analyze.py — MLB 2026 bat-tracking analysis: does swinging harder help?
Merges Savant bat-tracking (bat speed, swing length, squared-up/blast rates, whiff) with
production (est_wOBA) and power (barrel%). Tests the speed→power→contact trade-off and shows
who converts raw speed into results (squared-up / blasts).

Outputs fig/*.png + data/results_bat.json.
"""
import os, json, warnings
warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
FIG = os.path.join(HERE, "fig")
os.makedirs(FIG, exist_ok=True)

for fp in [r"C:\Windows\Fonts\meiryo.ttc", r"C:\Windows\Fonts\YuGothM.ttc"]:
    if os.path.exists(fp):
        font_manager.fontManager.addfont(fp)
        matplotlib.rcParams["font.family"] = font_manager.FontProperties(fname=fp).get_name()
        break
matplotlib.rcParams["axes.unicode_minus"] = False

NAVY = "#1f3b57"; RED = "#c0453b"; TEAL = "#2a9d8f"; GOLD = "#e0a63f"; GREY = "#9aa5b1"


def last_name(n):
    # Savant "Last, First" -> "Last"
    return str(n).split(",")[0].strip()


bt = pd.read_csv(os.path.join(DATA, "bat_tracking_2026.csv"))
ex = pd.read_csv(os.path.join(DATA, "expected_stats_2026.csv"))
bb = pd.read_csv(os.path.join(DATA, "exitvelo_barrels_2026.csv"))

df = bt.merge(ex[["player_id", "pa", "woba", "est_woba", "est_slg"]],
              left_on="id", right_on="player_id", how="inner")
df = df.merge(bb[["player_id", "brl_percent", "avg_hit_speed", "ev95percent"]],
              on="player_id", how="left")
df["short"] = df["name"].map(last_name)
print("merged sample:", len(df))


def corr(a, b):
    m = df[[a, b]].dropna()
    r, p = stats.pearsonr(m[a], m[b])
    return round(float(r), 3), round(float(p), 4), len(m)


res = {"n": int(len(df)), "corr": {}}
pairs = {
    "batspeed_barrel": ("avg_bat_speed", "brl_percent"),
    "batspeed_whiff": ("avg_bat_speed", "whiff_per_swing"),
    "batspeed_woba": ("avg_bat_speed", "est_woba"),
    "squaredup_woba": ("squared_up_per_swing", "est_woba"),
    "blast_woba": ("blast_per_swing", "est_woba"),
    "swinglen_whiff": ("swing_length", "whiff_per_swing"),
    "swinglen_batspeed": ("swing_length", "avg_bat_speed"),
}
for k, (a, b) in pairs.items():
    r, p, n = corr(a, b)
    res["corr"][k] = {"r": r, "p": p, "n": n}

res["league_avg_bat_speed"] = round(float(df["avg_bat_speed"].mean()), 1)
res["top_bat_speed"] = df.nlargest(10, "avg_bat_speed")[["short", "avg_bat_speed", "brl_percent", "est_woba"]].round(3).to_dict("records")
res["top_blast"] = df.nlargest(10, "blast_per_swing")[["short", "blast_per_swing", "avg_bat_speed", "est_woba"]].round(3).to_dict("records")
# "elite combiners": high bat speed AND high squared-up
med_bs = df["avg_bat_speed"].median(); med_su = df["squared_up_per_swing"].median()
elite = df[(df["avg_bat_speed"] >= med_bs) & (df["squared_up_per_swing"] >= med_su)]
res["elite_combiners"] = elite.nlargest(8, "est_woba")[["short", "avg_bat_speed", "squared_up_per_swing", "est_woba"]].round(3).to_dict("records")

# ================================================================ CHARTS
def scatter(ax, xcol, ycol, xlab, ylab, title, key, color=NAVY, star_by="est_woba"):
    cols = list(dict.fromkeys([xcol, ycol, "short", star_by]))  # dedupe
    m = df[cols].dropna()
    ax.scatter(m[xcol], m[ycol], s=26, color=color, alpha=0.45, edgecolor="none")
    b, a = np.polyfit(m[xcol], m[ycol], 1)
    xs = np.linspace(m[xcol].min(), m[xcol].max(), 50)
    ax.plot(xs, a + b * xs, color=RED, lw=2)
    # label the standouts (top by star metric)
    for _, r in m.nlargest(6, star_by).iterrows():
        ax.annotate(r["short"], (r[xcol], r[ycol]), fontsize=7.5, xytext=(3, 3), textcoords="offset points")
    rr = res["corr"][key]
    ax.set_xlabel(xlab); ax.set_ylabel(ylab)
    ax.set_title(f"{title}\nr = {rr['r']:.2f}", fontsize=11.5)


# fig1: bat speed vs barrel% (power)
fig, ax = plt.subplots(figsize=(7.6, 5.4))
scatter(ax, "avg_bat_speed", "brl_percent", "平均バットスピード (mph)", "バレル% (brl%)",
        "① 速く振る → パワー？", "batspeed_barrel", NAVY, "brl_percent")
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig1_speed_power.png"), dpi=150, bbox_inches="tight"); plt.close()

# fig2: bat speed vs whiff (contact cost)
fig, ax = plt.subplots(figsize=(7.6, 5.4))
scatter(ax, "avg_bat_speed", "whiff_per_swing", "平均バットスピード (mph)", "空振り率 (whiff/swing)",
        "② 速く振る → 空振り？（コンタクトの代償）", "batspeed_whiff", RED, "avg_bat_speed")
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig2_speed_whiff.png"), dpi=150, bbox_inches="tight"); plt.close()

# fig3: quadrant — bat speed vs squared-up, color = est_woba
fig, ax = plt.subplots(figsize=(8.6, 6.4))
m = df.dropna(subset=["avg_bat_speed", "squared_up_per_swing", "est_woba"])
sc = ax.scatter(m["avg_bat_speed"], m["squared_up_per_swing"] * 100, c=m["est_woba"],
                cmap="viridis", s=48, alpha=0.85, edgecolor="w", linewidth=0.4)
ax.axvline(med_bs, color=GREY, ls="--", lw=0.8); ax.axhline(med_su * 100, color=GREY, ls="--", lw=0.8)
for _, r in m.nlargest(9, "est_woba").iterrows():
    ax.annotate(r["short"], (r["avg_bat_speed"], r["squared_up_per_swing"] * 100),
                fontsize=8, xytext=(3, 3), textcoords="offset points")
plt.colorbar(sc, label="xwOBA (est_wOBA)")
ax.set_xlabel("平均バットスピード (mph) →速い"); ax.set_ylabel("スクエアアップ率 (%) →芯で捉える")
ax.set_title("③ 速さ × 精度：右上＝速く振り、芯で捉えるエリート（色＝xwOBA）", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig3_quadrant.png"), dpi=150, bbox_inches="tight"); plt.close()

# fig4: leaders — top bat speed + top blast
fig, ax = plt.subplots(1, 2, figsize=(11, 5.0))
t1 = df.nlargest(12, "avg_bat_speed")[::-1]
ax[0].barh(t1["short"], t1["avg_bat_speed"], color=NAVY)
ax[0].set_xlim(df["avg_bat_speed"].min() - 2, t1["avg_bat_speed"].max() + 1)
for i, v in enumerate(t1["avg_bat_speed"]):
    ax[0].text(v + 0.1, i, f"{v:.1f}", va="center", fontsize=8)
ax[0].set_title(f"最速バットスピード (mph)\nリーグ平均 {res['league_avg_bat_speed']}", fontsize=11)
t2 = df.nlargest(12, "blast_per_swing")[::-1]
ax[1].barh(t2["short"], t2["blast_per_swing"] * 100, color=GOLD)
for i, v in enumerate(t2["blast_per_swing"] * 100):
    ax[1].text(v + 0.3, i, f"{v:.0f}%", va="center", fontsize=8)
ax[1].set_title("ブラスト率（速く＋芯で捉えた最良のスイング）", fontsize=11)
fig.suptitle("④ リーダー：生の速さ vs 最良のスイング", fontsize=12.5, y=1.02)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig4_leaders.png"), dpi=150, bbox_inches="tight"); plt.close()

# fig5: what predicts production? correlations with est_wOBA
fig, ax = plt.subplots(figsize=(8.2, 4.4))
keys = [("生バットスピード", "batspeed_woba"), ("スクエアアップ率", "squaredup_woba"),
        ("ブラスト率", "blast_woba")]
vals = [res["corr"][k]["r"] for _, k in keys]
cols = [NAVY, TEAL, GOLD]
bars = ax.bar([lbl for lbl, _ in keys], vals, color=cols, width=0.6)
for i, v in enumerate(vals):
    ax.text(i, v + 0.01, f"{v:.2f}", ha="center", va="bottom", fontsize=11, fontweight="bold")
ax.set_ylabel("xwOBA との相関 (r)")
ax.set_title("⑤ 何が生産性（xwOBA）を予測するか：生の速さ vs 芯で捉える力", fontsize=12)
ax.set_ylim(0, max(vals) * 1.25)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig5_predictors.png"), dpi=150, bbox_inches="tight"); plt.close()

with open(os.path.join(DATA, "results_bat.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2, default=str)

print("n:", res["n"], "| lg avg bat speed:", res["league_avg_bat_speed"])
print("corr:")
for k, v in res["corr"].items():
    print(f"  {k}: r={v['r']} (p={v['p']}, n={v['n']})")
print("top bat speed:", [(r["short"], r["avg_bat_speed"]) for r in res["top_bat_speed"][:5]])
print("top blast:", [(r["short"], r["blast_per_swing"]) for r in res["top_blast"][:5]])
print("elite combiners:", [(r["short"], r["est_woba"]) for r in res["elite_combiners"][:5]])
print("Charts + results_bat.json written.")
