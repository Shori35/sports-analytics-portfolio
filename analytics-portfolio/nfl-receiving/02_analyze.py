# -*- coding: utf-8 -*-
"""
02_analyze.py — NFL 2025 receiver value: air yards vs YAC, efficiency vs volume.
Separate receivers who create downfield (high aDOT) from YAC creators, rank EPA/target efficiency,
decompose receiving yards into air vs after-catch, and contrast target share (volume) with
efficiency. Outputs fig/*.png + data/results_wr.json.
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
NAVY = "#013369"; RED = "#D50A0A"; GREEN = "#2a9d8f"; GOLD = "#c8a415"; GREY = "#9aa5b1"
MIN_TGT = 55

d = pd.read_csv(os.path.join(DATA, "targets_2025.csv"))
for c in ["air_yards", "yards_after_catch", "receiving_yards", "epa"]:
    d[c] = pd.to_numeric(d[c], errors="coerce")
team_tgts = d.groupby("posteam")["pass_attempt"].sum().rename("team_tgts")

g = d.groupby("receiver_player_id").agg(
    name=("receiver_player_name", "first"), team=("posteam", "first"),
    tgt=("pass_attempt", "size"), rec=("complete_pass", "sum"),
    rec_yards=("receiving_yards", "sum"), yac=("yards_after_catch", "sum"),
    adot=("air_yards", "mean"), epa=("epa", "mean")).reset_index()
g = g.join(team_tgts, on="team")
g = g[g["tgt"] >= MIN_TGT].copy()
g["catch_rate"] = g["rec"] / g["tgt"]
g["yac_per_rec"] = g["yac"] / g["rec"]
g["air_yards_total"] = g["rec_yards"] - g["yac"]          # yards gained through the air on catches
g["air_share"] = g["air_yards_total"] / g["rec_yards"]
g["epa_per_target"] = g["epa"]
g["target_share"] = g["tgt"] / g["team_tgts"]

lg_adot = g["adot"].mean(); lg_yac = g["yac_per_rec"].mean()

top_epa = g.sort_values("epa_per_target", ascending=False)
top_yards = g.sort_values("rec_yards", ascending=False)

res = {
    "season": 2025, "min_tgt": MIN_TGT, "n": int(len(g)),
    "lg_adot": round(float(lg_adot), 1), "lg_yac_per_rec": round(float(lg_yac), 1),
    "top_epa": top_epa.head(10)[["name", "team", "tgt", "epa_per_target", "adot", "yac_per_rec", "rec_yards"]].round(2).to_dict("records"),
    "top_yards": top_yards.head(10)[["name", "team", "rec_yards", "air_yards_total", "yac", "target_share"]].round(2).to_dict("records"),
    "deep": g.sort_values("adot", ascending=False).head(5)[["name", "team", "adot"]].round(1).to_dict("records"),
    "yac_kings": g.sort_values("yac_per_rec", ascending=False).head(5)[["name", "team", "yac_per_rec"]].round(1).to_dict("records"),
}
with open(os.path.join(DATA, "results_wr.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2, default=str)


def last(n):
    return str(n).split(".")[-1] if "." in str(n) else str(n)


# ---- fig1: aDOT vs YAC/rec (creation style), color=EPA/target, size=targets ----
fig, ax = plt.subplots(figsize=(10.2, 7.2))
ax.axvline(lg_adot, color=GREY, lw=1, ls="--"); ax.axhline(lg_yac, color=GREY, lw=1, ls="--")
sc = ax.scatter(g["adot"], g["yac_per_rec"], s=g["tgt"] * 1.4, c=g["epa_per_target"],
                cmap="RdYlGn", vmin=-0.2, vmax=0.5, alpha=0.85, edgecolor="white", lw=0.5)
lab = set(top_epa.head(6).index) | set(g.nlargest(4, "adot").index) | set(g.nlargest(4, "yac_per_rec").index) | set(g.nlargest(5, "rec_yards").index)
for i, r in g.iterrows():
    if i in lab:
        ax.annotate(last(r["name"]), (r["adot"], r["yac_per_rec"]), fontsize=8, xytext=(4, 3), textcoords="offset points")
fig.colorbar(sc, ax=ax, fraction=0.035, pad=0.02, label="EPA/ターゲット")
ax.set_xlabel("aDOT（平均エアヤード＝どれだけ深く狙われるか）"); ax.set_ylabel("キャッチ後獲得 YAC/レセプション")
ax.text(ax.get_xlim()[1], ax.get_ylim()[1], "深い狙い", ha="right", va="top", fontsize=9, color=NAVY)
ax.text(ax.get_xlim()[0], ax.get_ylim()[1], "YAC型", ha="left", va="top", fontsize=9, color=GOLD)
ax.set_title(f"① レシーバーの創出スタイル：エア vs YAC（2025, ≥{MIN_TGT}ターゲットの{res['n']}人）\n"
             "円の大きさ=ターゲット数、色=EPA/ターゲット（緑=効率的）", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig1_style.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig2: EPA/target ranking ----
t = top_epa.head(15).iloc[::-1]
fig, ax = plt.subplots(figsize=(9.2, 6.6))
ax.barh(range(len(t)), t["epa_per_target"], color=NAVY)
for i, (v, n2) in enumerate(zip(t["epa_per_target"], t["tgt"])):
    ax.text(v + 0.005, i, f"{v:.2f} ({int(n2)}tgt)", va="center", fontsize=8)
ax.set_yticks(range(len(t))); ax.set_yticklabels([f"{last(n)} ({tm})" for n, tm in zip(t["name"], t["team"])], fontsize=8.5)
ax.set_xlabel("EPA / ターゲット（効率）")
ax.set_title(f"② 最も効率的なレシーバー（EPA/ターゲット, ≥{MIN_TGT}tgt）上位15", fontsize=12)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig2_epa_rank.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig3: air vs YAC decomposition (top yards) ----
t = top_yards.head(15).iloc[::-1]
fig, ax = plt.subplots(figsize=(9.4, 6.6))
ax.barh(range(len(t)), t["air_yards_total"], color=NAVY, label="エアヤード（空中で獲得）")
ax.barh(range(len(t)), t["yac"], left=t["air_yards_total"], color=GOLD, label="YAC（キャッチ後）")
ax.set_yticks(range(len(t))); ax.set_yticklabels([f"{last(n)} ({tm})" for n, tm in zip(t["name"], t["team"])], fontsize=8.5)
ax.set_xlabel("レシービングヤード内訳")
ax.legend(fontsize=9, loc="lower right")
ax.set_title("③ レシービングヤードの内訳：エア vs YAC（獲得ヤード上位15）\n"
             "同じ総ヤードでも『空中型』と『走って稼ぐ型』に分かれる", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig3_air_vs_yac.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig4: target share vs EPA/target (volume vs efficiency) ----
fig, ax = plt.subplots(figsize=(9.4, 6.4))
ax.axhline(g["epa_per_target"].mean(), color=GREY, lw=1, ls="--")
ax.axvline(g["target_share"].mean() * 100, color=GREY, lw=1, ls="--")
ax.scatter(g["target_share"] * 100, g["epa_per_target"], s=60, color=NAVY, alpha=0.55, edgecolor="white", lw=0.4)
for i, r in g.nlargest(8, "target_share").iterrows():
    ax.annotate(last(r["name"]), (r["target_share"] * 100, r["epa_per_target"]), fontsize=7.8, xytext=(4, 3), textcoords="offset points")
ax.set_xlabel("ターゲットシェア（チーム内 %）→ 起用量"); ax.set_ylabel("EPA/ターゲット → 効率")
ax.set_title("④ 起用量 vs 効率：エースは両立できるか\n右上＝多く狙われて、かつ効率的（真のエース）", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig4_volume_eff.png"), dpi=150, bbox_inches="tight"); plt.close()

print(f"receivers {len(g)} | lg aDOT {lg_adot:.1f} YAC/rec {lg_yac:.1f}")
print("Top EPA/tgt:", [(last(r["name"]), r["epa_per_target"]) for r in res["top_epa"][:4]])
print("Deep:", [(last(r["name"]), r["adot"]) for r in res["deep"][:3]])
print("YAC kings:", [(last(r["name"]), r["yac_per_rec"]) for r in res["yac_kings"][:3]])
print("Charts + results_wr.json written.")
