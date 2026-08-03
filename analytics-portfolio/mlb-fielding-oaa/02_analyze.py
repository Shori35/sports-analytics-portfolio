# -*- coding: utf-8 -*-
"""
02_analyze.py — MLB 2026 defense with Outs Above Average.
Best/worst gloves, how defensive value is distributed by position (where range matters
most), and actual vs expected out-conversion (the model behind OAA).
Outputs fig/*.png + data/results_oaa.json.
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
NAVY = "#0a2342"; RED = "#c8102e"; GREEN = "#2a9d8f"; GOLD = "#c8a415"; GREY = "#9aa5b1"

# position groups & colors (up-the-middle = premium)
POS_ORDER = ["SS", "CF", "2B", "3B", "RF", "LF", "1B"]
PREMIUM = {"SS", "CF", "2B"}
POSC = {"SS": "#c8102e", "CF": "#e07a00", "2B": "#c8a415", "3B": "#2a9d8f",
        "RF": "#1d4e89", "LF": "#5b6c8f", "1B": "#9aa5b1"}


def pct(s):
    return pd.to_numeric(s.astype(str).str.replace("%", "", regex=False), errors="coerce")


df = pd.read_csv(os.path.join(DATA, "oaa_2026.csv"))
df["name"] = df["last_name, first_name"].apply(
    lambda s: f"{s.split(',')[1].strip()} {s.split(',')[0].strip()}" if "," in str(s) else str(s))
df["last"] = df["last_name, first_name"].apply(lambda s: str(s).split(",")[0].strip())
df["pos"] = df["primary_pos_formatted"]
df["oaa"] = pd.to_numeric(df["outs_above_average"], errors="coerce")
df["frp"] = pd.to_numeric(df["fielding_runs_prevented"], errors="coerce")
df["act"] = pct(df["actual_success_rate_formatted"])
df["exp"] = pct(df["adj_estimated_success_rate_formatted"])
df["team"] = df["display_team_name"]

# position spread (std of OAA) = how much defense separates players at that position
posstat = df.groupby("pos").agg(n=("oaa", "size"), std=("oaa", "std"),
                                best=("oaa", "max"), worst=("oaa", "min")).reindex(POS_ORDER)

top = df.sort_values("oaa", ascending=False).head(15)
bot = df.sort_values("oaa").head(8)

res = {
    "year": 2026, "n_fielders": int(len(df)),
    "positions": df["pos"].value_counts().to_dict(),
    "oaa_range": [int(df["oaa"].min()), int(df["oaa"].max())],
    "top": top[["name", "pos", "team", "oaa", "frp", "act", "exp"]].round(1).to_dict("records"),
    "bottom": bot[["name", "pos", "team", "oaa", "frp"]].round(1).to_dict("records"),
    "pos_spread": {p: round(float(posstat.loc[p, "std"]), 2) for p in POS_ORDER if p in posstat.index},
    "premium_positions": sorted(PREMIUM),
}
with open(os.path.join(DATA, "results_oaa.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2, default=str)

# ---- fig1: best & worst gloves by OAA ----
sel = pd.concat([top, bot]).drop_duplicates("player_id").sort_values("oaa")
fig, ax = plt.subplots(figsize=(9.8, 8.2))
cols = [POSC.get(p, GREY) for p in sel["pos"]]
ax.barh(range(len(sel)), sel["oaa"], color=cols)
for i, (o, f) in enumerate(zip(sel["oaa"], sel["frp"])):
    off = 0.3 if o >= 0 else -0.3
    ax.text(o + off, i, f"{int(o):+d} ({int(f):+d}点)", va="center",
            ha="left" if o >= 0 else "right", fontsize=8)
ax.axvline(0, color="#333", lw=0.9)
ax.set_yticks(range(len(sel))); ax.set_yticklabels([f"{n} · {p}" for n, p in zip(sel["last"], sel["pos"])], fontsize=8.6)
ax.set_xlabel("OAA（アウト上乗せ数）  ／  括弧内＝失点防止 (fielding runs prevented)")
mx = max(abs(sel["oaa"].min()), abs(sel["oaa"].max()))
ax.set_xlim(-mx * 1.35, mx * 1.35)
ax.set_title(f"① MLB 2026 守備の名手とワースト（OAA上位15 & 下位8, 規定{res['n_fielders']}名）\n"
             "色＝ポジション。OAAは打球の難易度を考慮した『平均比のアウト数』", fontsize=11.5)
# position legend
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color=POSC[p], label=p) for p in POS_ORDER], loc="lower right", fontsize=8, ncol=2, title="Pos")
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig1_best_worst.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig2: OAA distribution by position (where range matters) ----
fig, ax = plt.subplots(figsize=(9.8, 6.2))
order = sorted(POS_ORDER, key=lambda p: -posstat.loc[p, "std"] if p in posstat.index else 0)
for i, p in enumerate(order):
    vals = df[df["pos"] == p]["oaa"].values
    xj = np.random.RandomState(i).normal(i, 0.07, len(vals))
    ax.scatter(xj, vals, color=POSC[p], alpha=0.55, s=26, edgecolor="white", lw=0.3)
    ax.plot([i - 0.28, i + 0.28], [np.median(vals)] * 2, color="#222", lw=2)
    ax.text(i, df["oaa"].max() + 1.4, f"σ={posstat.loc[p,'std']:.1f}", ha="center", fontsize=8.5, color="#555")
ax.axhline(0, color=GREY, lw=0.9, ls="--")
ax.set_xticks(range(len(order)))
ax.set_xticklabels([f"{p}\n{'★プレミアム' if p in PREMIUM else '角'}" for p in order], fontsize=9.5)
ax.set_ylabel("OAA")
ax.set_title("② 守備価値はポジションで違う：OAAの散らばり（σ）\n"
             "セカンド・ショート・センターなど『中央』ほど守備が差になりやすい", fontsize=12)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig2_by_position.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig3: actual vs expected out-conversion (the OAA model) ----
fig, ax = plt.subplots(figsize=(8.8, 7.2))
lo = min(df["exp"].min(), df["act"].min()) - 1; hi = max(df["exp"].max(), df["act"].max()) + 1
ax.plot([lo, hi], [lo, hi], color=GREY, lw=1.4, ls="--", label="期待どおり（対角線）")
for p in POS_ORDER:
    s = df[df["pos"] == p]
    ax.scatter(s["exp"], s["act"], color=POSC[p], alpha=0.7, s=34, edgecolor="white", lw=0.4, label=p)
# label standouts (biggest over/under performers)
df["over"] = df["act"] - df["exp"]
for _, r in pd.concat([df.nlargest(4, "over"), df.nsmallest(3, "over")]).iterrows():
    ax.annotate(r["last"], (r["exp"], r["act"]), fontsize=8, xytext=(4, 3), textcoords="offset points")
ax.set_xlabel("推定成功率（打球の難易度から期待されるアウト率, %）")
ax.set_ylabel("実際の成功率（%）")
ax.legend(loc="lower right", fontsize=7.5, ncol=2)
ax.set_title("③ OAAの仕組み：期待アウト率 vs 実際\n対角線より上＝難しい打球を平均以上に処理（＝プラスOAA）", fontsize=12)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig3_expected_vs_actual.png"), dpi=150, bbox_inches="tight"); plt.close()

print(f"Fielders {len(df)} | OAA {res['oaa_range']}")
print("Top5:", [f"{r['last'] if 'last' in r else r['name']} {r['pos']} {int(r['oaa']):+d}" for r in [top.iloc[i] for i in range(5)]])
print("Pos spread (σ):", res["pos_spread"])
print("Charts + results_oaa.json written.")
