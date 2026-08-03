# -*- coding: utf-8 -*-
"""
02_analyze.py — Spain EURO 2024 passing network & territory.
Nodes = players at their average pass position (size = pass involvement); edges = passing
connections (width = count). Plus most-involved players and top passing combinations.
Outputs fig/*.png + data/results_network.json.
"""
import os, json, warnings
warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Rectangle, Arc, Circle

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data"); FIG = os.path.join(HERE, "fig"); os.makedirs(FIG, exist_ok=True)
for fp in [r"C:\Windows\Fonts\meiryo.ttc", r"C:\Windows\Fonts\YuGothM.ttc"]:
    if os.path.exists(fp):
        font_manager.fontManager.addfont(fp)
        matplotlib.rcParams["font.family"] = font_manager.FontProperties(fname=fp).get_name(); break
matplotlib.rcParams["axes.unicode_minus"] = False
RED = "#c8102e"; GOLD = "#f1bf00"; NAVY = "#1f3b57"; GREY = "#9aa5b1"

FIX = [("Lamine Yamal", "Yamal"), ("Williams Arthuer", "Williams"),
       ("Daniel Olmo", "Olmo"), ("Fabián Ruiz", "F.Ruiz"),
       ("Rodrigo Hernández", "Rodri"), ("Pedro González", "Pedri"),
       ("Cucurella", "Cucurella"), ("Carvajal", "Carvajal"), ("Le Normand", "Normand"),
       ("Laporte", "Laporte"), ("Álvaro Borja Morata", "Morata"), ("Unai Simón", "Simón"),
       ("Dani Vivian", "Vivian"), ("Jesús Navas", "Navas"), ("Merino", "Merino"),
       ("Zubimendi", "Zubimendi"), ("Iglesias", "Nacho"), ("García", "García")]


def disp(n):
    n = str(n)
    for sub, sh in FIX:
        if sub in n:
            return sh
    return n.split()[-1]


def draw_pitch(ax):
    ax.add_patch(Rectangle((0, 0), 120, 80, fill=False, ec="#888", lw=1.2))
    ax.add_patch(Rectangle((0, 18), 18, 44, fill=False, ec="#888", lw=1))
    ax.add_patch(Rectangle((102, 18), 18, 44, fill=False, ec="#888", lw=1))
    ax.add_patch(Rectangle((0, 30), 6, 20, fill=False, ec="#888", lw=1))
    ax.add_patch(Rectangle((114, 30), 6, 20, fill=False, ec="#888", lw=1))
    ax.plot([60, 60], [0, 80], color="#888", lw=1)
    ax.add_patch(Circle((60, 40), 10, fill=False, ec="#888", lw=1))
    ax.set_xlim(-3, 123); ax.set_ylim(-3, 83); ax.axis("off"); ax.set_aspect("equal")


df = pd.read_csv(os.path.join(DATA, "spain_passes.csv"))
df["p"] = df["player"].map(disp); df["r"] = df["recipient"].map(disp)

made = df.groupby("p").agg(passes=("x", "size"), x=("x", "mean"), y=("y", "mean")).reset_index()
recv = df.groupby("r").size().rename("received").reset_index().rename(columns={"r": "p"})
node = made.merge(recv, on="p", how="left").fillna({"received": 0})
node["involve"] = node["passes"] + node["received"]
node = node.sort_values("involve", ascending=False).head(14)   # core players
keep = set(node["p"])

edges = df[df["p"].isin(keep) & df["r"].isin(keep)].groupby(["p", "r"]).size().reset_index(name="n")
# combine directions for "combinations"
combo = {}
for _, e in edges.iterrows():
    k = tuple(sorted([e["p"], e["r"]]))
    combo[k] = combo.get(k, 0) + e["n"]
combo_df = pd.DataFrame([(a, b, n) for (a, b), n in combo.items()], columns=["a", "b", "n"]).sort_values("n", ascending=False)

res = {
    "total_passes": int(len(df)), "matches": int(df["match_id"].nunique()),
    "most_involved": node.head(8)[["p", "passes", "received"]].astype({"passes": int, "received": int}).to_dict("records"),
    "top_combos": [{"pair": f"{a} ↔ {b}", "n": int(n)} for a, b, n in combo_df.head(10).values],
}
with open(os.path.join(DATA, "results_network.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2, default=str)

# fig1: passing network on pitch
fig, ax = plt.subplots(figsize=(11, 7.4)); draw_pitch(ax)
pos = {r["p"]: (r["x"], r["y"]) for _, r in node.iterrows()}
emax = edges["n"].max()
for _, e in edges.iterrows():
    if e["p"] == e["r"] or e["n"] < 7:
        continue
    x1, y1 = pos[e["p"]]; x2, y2 = pos[e["r"]]
    ax.plot([x1, x2], [y1, y2], color=NAVY, alpha=0.15 + 0.6 * e["n"] / emax, lw=0.5 + 4 * e["n"] / emax, zorder=1)
smax = node["involve"].max()
for _, r in node.iterrows():
    ax.scatter(r["x"], r["y"], s=250 + 900 * r["involve"] / smax, color=RED, edgecolor="w", linewidth=1.6, zorder=3)
    ax.annotate(r["p"], (r["x"], r["y"]), fontsize=8.5, fontweight="bold", ha="center", va="center", color="w", zorder=4)
ax.annotate("攻撃方向 →", (60, -1.5), fontsize=9, ha="center", color="#666")
ax.set_title(f"① スペイン パスネットワーク（EURO2024, {res['matches']}試合・完了パス）\n"
             "丸＝平均パス位置/関与量、線＝パス連係の強さ", fontsize=12.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "net_fig1_network.png"), dpi=150, bbox_inches="tight"); plt.close()

# fig2: most involved (passes made)
mi = node.sort_values("passes").tail(12)
fig, ax = plt.subplots(figsize=(8.6, 5.6))
ax.barh(mi["p"], mi["passes"], color=RED)
for i, v in enumerate(mi["passes"]):
    ax.text(v + 3, i, f"{int(v)}", va="center", fontsize=8)
ax.set_xlabel("出したパス数（完了）"); ax.set_title("② 最もパスを捌いた選手", fontsize=12)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "net_fig2_involved.png"), dpi=150, bbox_inches="tight"); plt.close()

# fig3: top combinations
cc = combo_df.head(10)[::-1]
fig, ax = plt.subplots(figsize=(8.8, 5.6))
ax.barh(range(len(cc)), cc["n"], color=GOLD, edgecolor="#b8860b")
ax.set_yticks(range(len(cc))); ax.set_yticklabels([f"{a} ↔ {b}" for a, b, _ in cc.values], fontsize=9)
for i, (_, _, n) in enumerate(cc.values):
    ax.text(n + 1, i, f"{int(n)}", va="center", fontsize=8)
ax.set_xlabel("双方向のパス数合計"); ax.set_title("③ 最も強い連係（パスコンビネーション）", fontsize=12)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "net_fig3_combos.png"), dpi=150, bbox_inches="tight"); plt.close()

print("total passes:", res["total_passes"], "matches:", res["matches"])
print("most involved:", [(r["p"], r["passes"]) for r in res["most_involved"][:5]])
print("top combos:", [(c["pair"], c["n"]) for c in res["top_combos"][:5]])
print("Charts + results_network.json written.")
