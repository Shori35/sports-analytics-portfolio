# -*- coding: utf-8 -*-
"""
02_analyze.py — NBA 2025-26 player archetypes via k-means clustering on rate-based
playstyle features (usage, playmaking, rebounding, 3P tendency, foul-drawing, efficiency,
steals, blocks). PCA for a 2-D archetype map. Outputs fig/*.png + data/results_arch.json.
"""
import os, json, warnings
warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data"); FIG = os.path.join(HERE, "fig"); os.makedirs(FIG, exist_ok=True)
for fp in [r"C:\Windows\Fonts\meiryo.ttc", r"C:\Windows\Fonts\YuGothM.ttc"]:
    if os.path.exists(fp):
        font_manager.fontManager.addfont(fp)
        matplotlib.rcParams["font.family"] = font_manager.FontProperties(fname=fp).get_name(); break
matplotlib.rcParams["axes.unicode_minus"] = False
K = 6
PALETTE = ["#1f3b57", "#e07a3f", "#2a9d8f", "#c0453b", "#6a4c93", "#e0a63f"]

base = pd.read_csv(os.path.join(DATA, "league_base.csv"))
adv = pd.read_csv(os.path.join(DATA, "league_adv.csv"))
df = base.merge(adv[["PLAYER_ID", "USG_PCT", "AST_PCT", "REB_PCT", "TS_PCT"]], on="PLAYER_ID", how="left")
df = df[(df["GP"] >= 40) & (df["MIN"] >= 15)].copy()
df["3PAr"] = df["FG3A"] / df["FGA"].replace(0, np.nan)
df["FTr"] = df["FTA"] / df["FGA"].replace(0, np.nan)
df["STL36"] = df["STL"] / df["MIN"] * 36
df["BLK36"] = df["BLK"] / df["MIN"] * 36
df["PTS36"] = df["PTS"] / df["MIN"] * 36
FEATS = ["USG_PCT", "AST_PCT", "REB_PCT", "TS_PCT", "3PAr", "FTr", "STL36", "BLK36", "PTS36"]
df = df.dropna(subset=FEATS).reset_index(drop=True)
print("players:", len(df))

X = StandardScaler().fit_transform(df[FEATS])
km = KMeans(n_clusters=K, random_state=7, n_init=20).fit(X)
df["cluster"] = km.labels_
pca = PCA(n_components=2).fit(X)
xy = pca.transform(X)
df["pc1"], df["pc2"] = xy[:, 0], xy[:, 1]

# centroid profile (standardized means per cluster)
cent = pd.DataFrame(km.cluster_centers_, columns=FEATS)
print("\ncluster sizes:", df["cluster"].value_counts().sort_index().to_dict())
print("standardized centroids:")
print(cent.round(2).to_string())

# name by dominant traits (ordered, mutually-exclusive rules on standardized centroid)
def name_cluster(c):
    z = cent.loc[c]
    if z["USG_PCT"] > 1.0:
        return "主力スコアラー・クリエイター"          # ball-dominant stars
    if z["BLK36"] > 1.0 and z["REB_PCT"] > 1.0:
        return "リムプロテクター・ビッグ"              # rim-protecting/finishing bigs
    if z["STL36"] > 1.0:
        return "守備型ガード（ボールホーク）"          # defensive ball-hawks
    if z["3PAr"] > 0.7 and z["USG_PCT"] < 0.0:
        return "3&Dシューター"                          # spot-up 3&D
    if z["AST_PCT"] > 0.5:
        return "セカンダリー・ハンドラー"              # secondary creators / combo guards
    return "万能フォワード（ツーウェイ）"              # two-way forwards


names = {c: name_cluster(c) for c in range(K)}
# de-duplicate names if collisions (append index)
seen = {}
for c in range(K):
    n = names[c]
    if n in seen.values():
        names[c] = n + f"（{c}）"
    seen[c] = names[c]
df["arch"] = df["cluster"].map(names)

def shortnm(n):
    return str(n).split()[-1]


res = {"k": K, "n": int(len(df)), "features": FEATS,
       "clusters": {}}
for c in range(K):
    sub = df[df["cluster"] == c]
    exemplars = sub.reindex(sub["MIN"].sort_values(ascending=False).index).head(6)["PLAYER_NAME"].tolist()
    res["clusters"][names[c]] = {
        "size": int(len(sub)),
        "examples": exemplars,
        "profile": {f: round(float(cent.loc[c, f]), 2) for f in FEATS},
    }
with open(os.path.join(DATA, "results_arch.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2, default=str)

# fig1: PCA archetype map
fig, ax = plt.subplots(figsize=(10.5, 7.4))
for c in range(K):
    sub = df[df["cluster"] == c]
    ax.scatter(sub["pc1"], sub["pc2"], s=34, color=PALETTE[c], alpha=0.6, edgecolor="none", label=f"{names[c]} ({len(sub)})")
# label a few stars
STARS = ["Nikola Jokić", "Alperen Sengun", "Luka Dončić", "Stephen Curry", "Victor Wembanyama",
         "Giannis Antetokounmpo", "LeBron James", "Shai Gilgeous-Alexander", "Rudy Gobert", "Trae Young"]
for _, r in df[df["PLAYER_NAME"].isin(STARS)].iterrows():
    ax.annotate(shortnm(r["PLAYER_NAME"]), (r["pc1"], r["pc2"]), fontsize=8, fontweight="bold",
                xytext=(4, 3), textcoords="offset points")
ax.set_xlabel("主成分1 (PC1)"); ax.set_ylabel("主成分2 (PC2)")
ax.set_title(f"① NBA プレースタイル・マップ：{K}つの選手アーキタイプ（k-means, 2025-26）", fontsize=12.5)
ax.legend(fontsize=8, loc="best", framealpha=0.9)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig1_map.png"), dpi=150, bbox_inches="tight"); plt.close()

# fig2: cluster profile heatmap (standardized centroids)
FEAT_JP = {"USG_PCT": "使用率", "AST_PCT": "アシスト率", "REB_PCT": "リバウンド率", "TS_PCT": "効率TS",
           "3PAr": "3P傾向", "FTr": "FT獲得", "STL36": "スティール", "BLK36": "ブロック", "PTS36": "得点/36"}
cent2 = cent.copy(); cent2.index = [names[c] for c in range(K)]
cent2 = cent2.rename(columns=FEAT_JP)
fig, ax = plt.subplots(figsize=(9.6, 5.2))
im = ax.imshow(cent2.values, cmap="RdBu_r", vmin=-1.6, vmax=1.6, aspect="auto")
ax.set_xticks(range(len(cent2.columns))); ax.set_xticklabels(cent2.columns, rotation=35, ha="right", fontsize=9)
ax.set_yticks(range(len(cent2.index))); ax.set_yticklabels(cent2.index, fontsize=9)
for i in range(cent2.shape[0]):
    for j in range(cent2.shape[1]):
        ax.text(j, i, f"{cent2.values[i, j]:+.1f}", ha="center", va="center", fontsize=7.5,
                color="white" if abs(cent2.values[i, j]) > 0.9 else "#333")
plt.colorbar(im, label="標準化スコア（リーグ平均=0）")
ax.set_title("② アーキタイプ別プロファイル（標準化, 赤=多い/青=少ない）", fontsize=12)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig2_profiles.png"), dpi=150, bbox_inches="tight"); plt.close()

# fig3: cluster sizes
sizes = df["arch"].value_counts()
fig, ax = plt.subplots(figsize=(9.0, 4.8))
ax.barh(range(len(sizes)), sizes.values, color=[PALETTE[[names[c] for c in range(K)].index(n)] for n in sizes.index])
ax.set_yticks(range(len(sizes))); ax.set_yticklabels(sizes.index, fontsize=9.5)
for i, v in enumerate(sizes.values):
    ax.text(v + 0.5, i, str(v), va="center", fontsize=9)
ax.set_xlabel("選手数"); ax.set_title("③ アーキタイプ別の人数（主力選手内）", fontsize=12)
ax.invert_yaxis()
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig3_sizes.png"), dpi=150, bbox_inches="tight"); plt.close()

print("\narchetype names:", names)
for c in range(K):
    print(f"  {names[c]}: {res['clusters'][names[c]]['examples'][:4]}")
print("Charts + results_arch.json written.")
