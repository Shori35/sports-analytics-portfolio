# -*- coding: utf-8 -*-
"""
02_analyze.py — NBA player similarity engine (kNN + PCA), 2024-25.
Build a standardized style fingerprint per rotation player (per-100 production + advanced rates),
find each player's nearest comps by cosine similarity, and project everyone into 2-D with PCA.
A scouting-style "find players like X" tool. Outputs fig/*.png + data/results_sim.json.
"""
import os, json, unicodedata
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.neighbors import NearestNeighbors
from sklearn.decomposition import PCA
from sklearn.cluster import KMeans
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
PALETTE = ["#c8102e", "#1d4e89", "#2a9d8f", "#e0a100", "#7b4fa0", "#e07a5f"]
GREY = "#9aa5b1"

FEATS = ["PTS", "AST", "OREB", "DREB", "STL", "BLK", "TOV", "FG3A", "FTA", "TS_PCT", "USG_PCT", "AST_PCT"]
FEAT_JP = {"PTS": "得点", "AST": "アシスト", "OREB": "OREB", "DREB": "DREB", "STL": "スティール",
           "BLK": "ブロック", "TOV": "ターンオーバー", "FG3A": "3P試投", "FTA": "FT試投",
           "TS_PCT": "TS%", "USG_PCT": "USG%", "AST_PCT": "AST%"}
QUERIES = ["Jokić", "Gilgeous-Alexander", "Curry", "Şengün", "Giannis", "Edwards"]

d = pd.read_csv(os.path.join(DATA, "player_profiles.csv"))
d = d[(d["MIN"] >= 20) & (d["GP"] >= 40)].dropna(subset=FEATS).reset_index(drop=True)
X = StandardScaler().fit_transform(d[FEATS].values)

# euclidean on standardized features → comps that match style AND level (not just shape)
nn = NearestNeighbors(n_neighbors=11, metric="euclidean").fit(X)
dist, idx = nn.kneighbors(X)          # [0] is self
km = KMeans(n_clusters=6, n_init=10, random_state=42).fit(X)
d["cluster"] = km.labels_
pca = PCA(n_components=2).fit(X)
XY = pca.transform(X)
d["px"], d["py"] = XY[:, 0], XY[:, 1]


def _norm(s):
    return "".join(c for c in unicodedata.normalize("NFKD", str(s)) if not unicodedata.combining(c)).lower()


d["_key"] = d["PLAYER_NAME"].map(_norm)


def find(name):
    hit = d[d["_key"].str.contains(_norm(name), na=False)]
    return hit.index[0] if len(hit) else None


def comps(name, k=10):
    i = find(name)
    if i is None:
        return None
    out = []
    for j, dd in zip(idx[i][1:k + 1], dist[i][1:k + 1]):
        out.append({"player": d.loc[j, "PLAYER_NAME"], "team": d.loc[j, "TEAM_ABBREVIATION"],
                    "sim": round(1 / (1 + dd), 3)})    # euclidean distance -> 0..1 similarity
    return {"player": d.loc[i, "PLAYER_NAME"], "comps": out}


sim_results = {q: comps(q) for q in QUERIES if comps(q)}
res = {"season": "2024-25", "n_players": int(len(d)), "features": [FEAT_JP[f] for f in FEATS],
       "pca_var": [round(float(v), 3) for v in pca.explained_variance_ratio_],
       "similarity": sim_results}
with open(os.path.join(DATA, "results_sim.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2, default=str)


def last(n):
    return str(n).split(" ")[-1]


# ---- fig1: PCA map colored by style cluster ----
fig, ax = plt.subplots(figsize=(10.4, 7.8))
for c in range(6):
    s = d[d["cluster"] == c]
    ax.scatter(s["px"], s["py"], s=26, color=PALETTE[c], alpha=0.55, edgecolor="white", lw=0.3)
notable = ["Jokić", "Gilgeous-Alexander", "Curry", "Şengün", "Giannis", "Edwards", "Doncic",
           "Tatum", "Sabonis", "Gobert", "Haliburton", "Embiid", "Brunson", "Wembanyama"]
for nm in notable:
    i = find(nm)
    if i is not None:
        ax.scatter(d.loc[i, "px"], d.loc[i, "py"], s=90, facecolor="none", edgecolor="black", lw=1.3, zorder=4)
        ax.annotate(last(d.loc[i, "PLAYER_NAME"]), (d.loc[i, "px"], d.loc[i, "py"]),
                    fontsize=8.5, xytext=(5, 3), textcoords="offset points", fontweight="bold")
ax.set_xlabel(f"PC1（{res['pca_var'][0]*100:.0f}%）"); ax.set_ylabel(f"PC2（{res['pca_var'][1]*100:.0f}%）")
ax.set_title(f"① プレースタイル・マップ（PCA, {res['n_players']}名, 2024-25）\n"
             "近いほどスタイルが似ている（色=6つのスタイル群）", fontsize=12)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig1_pca_map.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig2: top comps for 3 query players ----
show = [q for q in ["Jokić", "Şengün", "Gilgeous-Alexander"] if q in sim_results]
fig, axes = plt.subplots(1, len(show), figsize=(4.4 * len(show), 5.2))
if len(show) == 1:
    axes = [axes]
for ax, q in zip(axes, show):
    cc = sim_results[q]["comps"][:8][::-1]
    ax.barh(range(len(cc)), [c["sim"] for c in cc], color="#1d4e89")
    for i, c in enumerate(cc):
        ax.text(c["sim"] - 0.004, i, f"{c['sim']:.2f}", va="center", ha="right", color="white", fontsize=8)
    ax.set_yticks(range(len(cc))); ax.set_yticklabels([f"{last(c['player'])} ({c['team']})" for c in cc], fontsize=8.5)
    ax.set_xlim(min(c["sim"] for c in cc) - 0.03, 1.0)
    ax.set_title(f"{sim_results[q]['player'].split(chr(32))[-1]} に似た選手", fontsize=11)
    ax.set_xlabel("類似度（コサイン）")
fig.suptitle("② 『この選手に似た10人』 ―― 類似度エンジン", fontsize=13, y=1.03)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig2_comps.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig3: radar — query player vs its top comp (standardized profile) ----
Xz = pd.DataFrame(X, columns=FEATS)
qname = "Şengün" if "Şengün" in sim_results else show[0]
qi = find(qname); topcomp = sim_results[qname]["comps"][0]["player"]; ci = find(topcomp)
angles = np.linspace(0, 2 * np.pi, len(FEATS), endpoint=False).tolist(); angles += angles[:1]
fig, ax = plt.subplots(figsize=(7.6, 7.2), subplot_kw=dict(polar=True))
for who, i, col in [(d.loc[qi, "PLAYER_NAME"], qi, "#c8102e"), (topcomp, ci, "#1d4e89")]:
    vals = Xz.loc[i, FEATS].tolist(); vals += vals[:1]
    ax.plot(angles, vals, color=col, lw=2, label=last(who))
    ax.fill(angles, vals, color=col, alpha=0.12)
ax.set_xticks(angles[:-1]); ax.set_xticklabels([FEAT_JP[f] for f in FEATS], fontsize=9)
ax.set_yticklabels([])
ax.legend(loc="upper right", bbox_to_anchor=(1.15, 1.1), fontsize=10)
ax.set_title(f"③ プロフィール比較（標準化, リーグ平均=中心）\n{last(d.loc[qi,'PLAYER_NAME'])} vs 最類似 {last(topcomp)}", fontsize=11.5, pad=20)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig3_radar.png"), dpi=150, bbox_inches="tight"); plt.close()

print(f"players {len(d)} | PCA var {res['pca_var']}")
for q in show:
    print(f"  {q} ~ ", [(last(c["player"]), c["sim"]) for c in sim_results[q]["comps"][:5]])
print("Charts + results_sim.json written.")
