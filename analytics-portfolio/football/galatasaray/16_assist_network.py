# -*- coding: utf-8 -*-
"""
16_assist_network.py — Galatasaray 2025-26 goal-creation / assist network.
From the goal logs (Scorer + Assist per goal), build the passing-to-goal network:
who feeds whom, the top creator→finisher duos, each player's create-vs-finish profile,
and the share of assisted vs solo goals. Süper Lig + Champions League combined.

Outputs fig/net_*.png + data/results_network.json.
"""
import os, re, json
from collections import Counter, defaultdict
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
import networkx as nx

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
FIG = os.path.join(HERE, "fig")

for fp in [r"C:\Windows\Fonts\meiryo.ttc", r"C:\Windows\Fonts\YuGothM.ttc"]:
    if os.path.exists(fp):
        font_manager.fontManager.addfont(fp)
        matplotlib.rcParams["font.family"] = font_manager.FontProperties(fname=fp).get_name()
        break
matplotlib.rcParams["axes.unicode_minus"] = False

GOLD = "#E1A100"; DRED = "#7A1128"; NAVY = "#1f3b57"; TEAL = "#2a9d8f"; GREY = "#9aa5b1"


def short(name):
    """Short display name (last token, keep known GS names readable)."""
    fix = {"Barış Alper Yılmaz": "B. A. Yılmaz", "Victor Osimhen": "Osimhen",
           "Mauro Icardi": "Icardi", "Leroy Sané": "Sané", "Yunus Akgün": "Y. Akgün",
           "Gabriel Sara": "Sara", "Lucas Torreira": "Torreira", "Eren Elmalı": "Elmalı",
           "İlkay Gündoğan": "Gündoğan", "Davinson Sánchez": "D. Sánchez",
           "Wilfried Singo": "Singo", "Mario Lemina": "Lemina", "Roland Sallai": "Sallai",
           "Noa Lang": "Lang", "Sacha Boey": "Boey", "Kaan Ayhan": "K. Ayhan",
           "Abdülkerim Bardakcı": "Bardakcı", "Ismail Jakobs": "Jakobs",
           "Renato Nhaga": "Nhaga", "Berkan Kutlu": "B. Kutlu", "Ahmed Kutucu": "Kutucu",
           "Nicolò Zaniolo": "Zaniolo", "Kazımcan Karataş": "Karataş"}
    return fix.get(str(name).strip(), str(name).strip().split()[-1] if str(name).strip() else name)


def parse_goallogs_for(path):
    """Return list of (scorer, assist_or_None) for GS goals (both comps, OG excluded)."""
    with open(path, encoding="utf-8-sig") as f:
        lines = [l.rstrip("\n") for l in f]
    rows, side, header, buf = [], None, None, []
    def flush():
        if side == "For" and header and buf:
            df = pd.read_csv(pd.io.common.StringIO("\n".join([header] + buf)))
            for _, r in df.iterrows():
                sc = str(r.get("Scorer", "")).strip()
                if not sc or "(OG)" in sc:      # skip own goals
                    continue
                asg = r.get("Assist")
                asg = None if (pd.isna(asg) or str(asg).strip() == "") else str(asg).strip()
                rows.append((sc, asg))
    for l in lines:
        low = l.lower()
        if low.startswith("goal scored") or low.startswith("goals scored"):
            flush(); side, header, buf = "For", None, []
        elif low.startswith("goal against") or low.startswith("goals against"):
            flush(); side, header, buf = "Against", None, []
        elif l.startswith("Rk,"):
            header = l; buf = []
        elif header and l[:1].isdigit():
            buf.append(l)
    flush()
    return rows


goals = parse_goallogs_for(os.path.join(DATA, "raw_goallogs.csv"))
n_goals = len(goals)
assisted = [(s, a) for s, a in goals if a]
solo = [s for s, a in goals if not a]

# tallies
G = Counter(s for s, a in goals)                    # goals per player
A = Counter(a for s, a in assisted)                 # assists per player
duos = Counter((a, s) for s, a in assisted)         # (assister -> scorer)

res = {
    "n_goals": n_goals, "assisted": len(assisted), "solo": len(solo),
    "assisted_pct": round(len(assisted) / n_goals, 3),
    "top_scorers": G.most_common(10),
    "top_assisters": A.most_common(10),
    "top_duos": [((short(a), short(s)), c) for (a, s), c in duos.most_common(12)],
    "unique_scorers": len(G), "unique_assisters": len(A),
}

# ================================================================ CHARTS
# fig1: assist network (directed graph) — keep players with involvement >= 2 for clarity
involve_full = {short(p): G.get(p, 0) + A.get(p, 0) for p in set(list(G) + list(A))}
keep = {n for n, v in involve_full.items() if v >= 2}
Gr = nx.DiGraph()
for (a, s), c in duos.items():
    if short(a) in keep and short(s) in keep:
        Gr.add_edge(short(a), short(s), weight=c)
for n in keep:
    Gr.add_node(n)

def gsum(name):
    return sum(v for p, v in G.items() if short(p) == name)
def asum(name):
    return sum(v for p, v in A.items() if short(p) == name)

node_sizes = [max(involve_full.get(n, 1), 1) * 190 + 200 for n in Gr.nodes()]
node_colors = [GOLD if gsum(n) >= asum(n) else TEAL for n in Gr.nodes()]
ew = [Gr[u][v]["weight"] for u, v in Gr.edges()]

fig, ax = plt.subplots(figsize=(12.5, 9.2))
pos = nx.spring_layout(Gr, k=3.2, seed=3, iterations=400)
nx.draw_networkx_edges(Gr, pos, ax=ax, width=[w * 1.7 for w in ew], edge_color="#aeb4bd",
                       alpha=0.8, arrows=True, arrowsize=15,
                       connectionstyle="arc3,rad=0.09", node_size=node_sizes, min_target_margin=14)
nx.draw_networkx_nodes(Gr, pos, ax=ax, node_size=node_sizes, node_color=node_colors,
                       edgecolors="white", linewidths=1.8, alpha=0.96)
lbl = nx.draw_networkx_labels(Gr, pos, ax=ax, font_size=9.5,
                              font_family=matplotlib.rcParams["font.family"])
for t in lbl.values():
    t.set_fontweight("bold")
ax.set_title("① ガラタサライ 得点創出ネットワーク（アシスト → 得点者、リーグ＋CL）\n"
             "金＝フィニッシャー / 緑＝クリエイター、丸の大きさ＝関与(G+A)、矢印の太さ＝連携得点数"
             "　※関与2以上の選手", fontsize=12.5)
ax.margins(0.12); ax.axis("off")
plt.tight_layout(); plt.savefig(os.path.join(FIG, "net_fig1_network.png"), dpi=150, bbox_inches="tight"); plt.close()

# fig2: create vs finish scatter
players = sorted(set(list(G) + list(A)), key=lambda p: -(G.get(p, 0) + A.get(p, 0)))
gx = [A.get(p, 0) for p in players]  # assists (create)
gy = [G.get(p, 0) for p in players]  # goals (finish)
fig, ax = plt.subplots(figsize=(8.4, 6.2))
ax.scatter(gx, gy, s=[(G.get(p, 0) + A.get(p, 0)) * 45 + 40 for p in players],
           color=NAVY, alpha=0.6, edgecolor="w")
for p, x, y in zip(players, gx, gy):
    if G.get(p, 0) + A.get(p, 0) >= 3:
        ax.annotate(short(p), (x, y), fontsize=8, xytext=(4, 3), textcoords="offset points")
lim = max(max(gx), max(gy)) + 1
ax.plot([0, lim], [0, lim], ls="--", color=GREY, lw=1, label="得点=アシスト")
ax.set_xlabel("アシスト（創出）"); ax.set_ylabel("得点（フィニッシュ）")
ax.set_title("② 創出 vs フィニッシュ（点の大きさ＝関与）", fontsize=12)
ax.legend(fontsize=9)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "net_fig2_create_finish.png"), dpi=150, bbox_inches="tight"); plt.close()

# fig3: top duos
duo_list = duos.most_common(10)[::-1]
labels = [f"{short(a)} → {short(s)}" for (a, s), c in duo_list]
vals = [c for _, c in duo_list]
fig, ax = plt.subplots(figsize=(8.6, 5.2))
ax.barh(range(len(vals)), vals, color=DRED)
ax.set_yticks(range(len(vals))); ax.set_yticklabels(labels, fontsize=9)
for i, v in enumerate(vals):
    ax.text(v + 0.05, i, str(v), va="center", fontsize=9, fontweight="bold")
ax.set_xlabel("連携得点数")
ax.set_title("③ 最も得点を生んだコンビ（アシスト → 得点者）", fontsize=12)
ax.set_xlim(0, max(vals) + 0.8)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "net_fig3_duos.png"), dpi=150, bbox_inches="tight"); plt.close()

# fig4: assisted vs solo + top assisters/scorers mini
fig, ax = plt.subplots(1, 2, figsize=(10, 4.2))
ax[0].pie([len(assisted), len(solo)], labels=[f"アシスト有\n{len(assisted)}", f"単独\n{len(solo)}"],
          colors=[TEAL, GREY], autopct="%1.0f%%", startangle=90, textprops={"fontsize": 10})
ax[0].set_title(f"アシスト有無（全{n_goals}得点）", fontsize=11)
top_a = A.most_common(7)[::-1]
ax[1].barh([short(p) for p, _ in top_a], [c for _, c in top_a], color=TEAL)
for i, (_, c) in enumerate(top_a):
    ax[1].text(c + 0.05, i, str(c), va="center", fontsize=9)
ax[1].set_title("アシスト提供 トップ7", fontsize=11); ax[1].set_xlabel("アシスト数")
fig.suptitle("④ 創出の広がり", fontsize=12.5, y=1.02)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "net_fig4_spread.png"), dpi=150, bbox_inches="tight"); plt.close()

with open(os.path.join(DATA, "results_network.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2, default=str)

print("goals:", n_goals, "| assisted:", len(assisted), f"({res['assisted_pct']*100:.0f}%)", "| solo:", len(solo))
print("top scorers:", [(short(p), c) for p, c in res["top_scorers"][:5]])
print("top assisters:", [(short(p), c) for p, c in res["top_assisters"][:5]])
print("top duos:", res["top_duos"][:6])
print("Charts + results_network.json written.")
