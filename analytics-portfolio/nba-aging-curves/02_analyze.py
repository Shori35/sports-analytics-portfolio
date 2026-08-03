# -*- coding: utf-8 -*-
"""
02_analyze.py — NBA aging curves via the delta method (2013-14 .. 2024-25).
For each player, measure year-over-year change in per-36 production at each age, average
across the league (minutes-weighted), and cumulate to trace how players rise, peak, and
decline. The delta method avoids the survivorship bias of raw cross-sectional age means.
Outputs fig/*.png + data/results_aging.json.
"""
import os, json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data")
FIG = os.path.join(HERE, "fig"); os.makedirs(FIG, exist_ok=True)
for fp in [r"C:\Windows\Fonts\meiryo.ttc", r"C:\Windows\Fonts\YuGothM.ttc"]:
    if os.path.exists(fp):
        font_manager.fontManager.addfont(fp)
        matplotlib.rcParams["font.family"] = font_manager.FontProperties(fname=fp).get_name(); break
matplotlib.rcParams["axes.unicode_minus"] = False
BLUE = "#1d4e89"; RED = "#c8102e"; GREEN = "#2a9d8f"; GOLD = "#c8a415"; GREY = "#9aa5b1"
MIN_MINUTES = 500     # rotation players only
MIN_PAIRS = 20        # min player-pairs to trust an age bin

df = pd.read_csv(os.path.join(DATA, "player_seasons.csv"))
df = df[df["MIN"] >= MIN_MINUTES].copy()
df["year"] = df["SEASON"].str[:4].astype(int)
df["age"] = df["AGE"].round().astype(int)
df["pts36"] = df["PTS"] / df["MIN"] * 36
df["comp36"] = (df["PTS"] + df["REB"] + df["AST"] + df["STL"] + df["BLK"] - df["TOV"]) / df["MIN"] * 36
df["ts"] = df["PTS"] / (2 * (df["FGA"] + 0.44 * df["FTA"])) * 100
METRICS = ["pts36", "comp36", "ts"]

# ---- build consecutive-season pairs per player ----
df = df.sort_values(["PLAYER_ID", "year"])
rows = []
for pid, g in df.groupby("PLAYER_ID"):
    g = g.sort_values("year")
    prev = None
    for _, r in g.iterrows():
        if prev is not None and r["year"] == prev["year"] + 1:
            w = min(prev["MIN"], r["MIN"])
            rec = {"age": int(prev["age"]), "w": w}
            for m in METRICS:
                rec[f"d_{m}"] = r[m] - prev[m]
            rows.append(rec)
        prev = r
pairs = pd.DataFrame(rows)


def curve(metric):
    """Minutes-weighted mean YoY delta per age; cumulative curve; peak age."""
    d = pairs.dropna(subset=[f"d_{metric}"])
    agg = d.groupby("age").apply(
        lambda x: pd.Series({
            "mean_delta": np.average(x[f"d_{metric}"], weights=x["w"]),
            "n": len(x)})).reset_index()
    agg = agg[agg["n"] >= MIN_PAIRS].sort_values("age").reset_index(drop=True)
    agg["cum"] = agg["mean_delta"].cumsum()
    peak_idx = agg["cum"].idxmax()
    agg["rel"] = agg["cum"] - agg["cum"].max()          # peak = 0, in metric units
    agg["norm"] = (agg["cum"] - agg["cum"].min()) / (agg["cum"].max() - agg["cum"].min())
    return agg, int(agg.loc[peak_idx, "age"])


curves = {m: curve(m) for m in METRICS}
peaks = {m: curves[m][1] for m in METRICS}

# decline: composite value at 34 relative to peak (fraction retained)
cc = curves["comp36"][0]
def rel_at(agg, age):
    row = agg[agg["age"] == age]
    return float(row["rel"].iloc[0]) if len(row) else None

res = {
    "seasons": "2013-14..2024-25", "min_minutes": MIN_MINUTES, "min_pairs": MIN_PAIRS,
    "n_pairs": int(len(pairs)), "n_players": int(df["PLAYER_ID"].nunique()),
    "peak_pts36": peaks["pts36"], "peak_comp36": peaks["comp36"], "peak_ts": peaks["ts"],
    "comp_rel_at_30": rel_at(cc, 30), "comp_rel_at_34": rel_at(cc, 34), "comp_rel_at_23": rel_at(cc, 23),
    "age_range": [int(cc["age"].min()), int(cc["age"].max())],
}
with open(os.path.join(DATA, "results_aging.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2, default=str)

# ---- fig1: composite impact/36 aging curve (relative to peak) ----
agg = curves["comp36"][0]; pk = peaks["comp36"]
fig, ax = plt.subplots(figsize=(9.8, 6.2))
ax.plot(agg["age"], agg["rel"], color=BLUE, lw=2.6, marker="o", ms=4)
ax.axvline(pk, color=GOLD, lw=1.6, ls="--")
ax.annotate(f"ピーク {pk}歳", (pk, 0), xytext=(pk + 0.4, agg["rel"].min() * 0.28),
            fontsize=11, color="#8a7200", fontweight="bold")
ax.axhline(0, color=GREY, lw=0.8)
ax.fill_between(agg["age"], agg["rel"], 0, color=BLUE, alpha=0.08)
ax.set_xlabel("年齢"); ax.set_ylabel("ピークとの差（impact/36：得点+リバウンド+アシスト+スティール+ブロック−ターンオーバー）")
ax.set_title(f"① NBA 総合生産性の加齢曲線（デルタ法, {res['seasons']}, {res['n_pairs']:,}ペア）\n"
             f"ピークは {pk}歳 ―― そこから緩やかに下降", fontsize=12)
ax.set_xticks(range(agg["age"].min(), agg["age"].max() + 1, 2))
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig1_aging_composite.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig2: scoring vs efficiency peak comparison (normalized shape) ----
fig, ax = plt.subplots(figsize=(9.8, 6.2))
for m, c, lab in [("pts36", RED, f"得点/36（ピーク {peaks['pts36']}歳）"),
                  ("ts", GREEN, f"TS%効率（ピーク {peaks['ts']}歳）")]:
    a = curves[m][0]
    ax.plot(a["age"], a["norm"], color=c, lw=2.4, marker="o", ms=3.5, label=lab)
    ax.axvline(peaks[m], color=c, lw=1.1, ls=":")
ax.set_xlabel("年齢"); ax.set_ylabel("形状比較（各指標をピーク=1.0で正規化）")
ax.legend(loc="lower center", fontsize=10)
ax.set_title("② 『量』と『効率』はピークがずれる\n"
             "得点量（身体能力寄り）は早く、シュート効率（技術寄り）は遅くピークを迎える", fontsize=12)
ax.set_xticks(range(19, 39, 2))
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig2_scoring_vs_efficiency.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig3: mean YoY delta by age (development vs decline) ----
agg = curves["comp36"][0]
fig, ax = plt.subplots(figsize=(9.8, 6.0))
cols = [GREEN if d > 0 else RED for d in agg["mean_delta"]]
ax.bar(agg["age"], agg["mean_delta"], color=cols, width=0.7)
ax.axhline(0, color="#333", lw=0.9)
# crossover: first age where mean delta turns negative and stays
neg_ages = agg[agg["mean_delta"] < 0]["age"]
ax.set_xlabel("年齢（その年→翌年の変化）"); ax.set_ylabel("平均 前年比変化（impact/36）")
ax.set_title("③ 成長 vs 衰え：年齢ごとの前年比変化\n"
             "緑＝平均して成長、赤＝平均して低下（ゼロ交差＝ピーク帯）", fontsize=12)
ax.set_xticks(range(agg["age"].min(), agg["age"].max() + 1, 2))
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig3_dev_vs_decline.png"), dpi=150, bbox_inches="tight"); plt.close()

print(f"pairs {len(pairs):,} | players {res['n_players']} | age range {res['age_range']}")
print(f"peaks: PTS/36={peaks['pts36']}  composite={peaks['comp36']}  TS%={peaks['ts']}")
print(f"composite rel: age23={res['comp_rel_at_23']:.2f}  age30={res['comp_rel_at_30']:.2f}  age34={res['comp_rel_at_34']:.2f}")
print("Charts + results_aging.json written.")
