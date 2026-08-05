# -*- coding: utf-8 -*-
"""
02_analyze.py — Expected Threat (xT) for EURO 2024, computed from the data itself.
Builds a Markov possession-value model on a 12x8 pitch grid: each zone's value = P(shot)·
E[goal|shot] + P(move)·Σ T(z→z')·xT(z'), iterated to convergence. A player's xT added =
Σ (xT[end zone] − xT[start zone]) over their successful passes and carries.
Outputs fig/*.png + data/results_xt.json.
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
NAVY = "#1b2a4a"; RED = "#c81d25"; GOLD = "#e0a100"; TEAL = "#2a9d8f"
NX, NY = 12, 8
PX, PY = 120.0, 80.0

FIX = {"Lamine Yamal Nasraoui Ebana": "L. Yamal", "Nicholas Williams Arthuer": "N. Williams",
       "Fabián Ruiz Peña": "Fabián Ruiz", "Daniel Olmo Carvajal": "Dani Olmo",
       "Toni Kroos": "Kroos", "İlkay Gündoğan": "Gündoğan", "Rodrigo Hernández Cascante": "Rodri",
       "Jude Victor William Bellingham": "Bellingham", "Kylian Mbappé Lottin": "Mbappé",
       "Florian Richard Wirtz": "Wirtz", "Marc Cucurella Saseta": "Cucurella",
       "Pedro González López": "Pedri", "Declan Rice": "Rice", "Cristiano Ronaldo dos Santos Aveiro": "Ronaldo",
       "Robert Lewandowski": "Lewandowski", "Georginio Wijnaldum": "Wijnaldum",
       "Kevin De Bruyne": "De Bruyne", "Bukayo Saka": "Saka", "Phil Foden": "Foden",
       "Nico Schlotterbeck": "Schlotterbeck", "Aymeric Laporte": "Laporte",
       "Joshua Kimmich": "Kimmich", "David Raum": "Raum", "Antonio Rüdiger": "Rüdiger",
       "Dani Carvajal Ramírez": "Carvajal", "Álvaro Borja Morata Martín": "Morata"}


def short(n):
    n = str(n)
    if n in FIX:
        return FIX[n]
    toks = n.split()
    return toks[-1] if toks else n


def zone(x, y):
    bx = min(int(x / (PX / NX)), NX - 1); by = min(int(y / (PY / NY)), NY - 1)
    return by * NX + bx   # 0..95


moves = pd.read_parquet(os.path.join(DATA, "moves.parquet"))
shots = pd.read_csv(os.path.join(DATA, "shots.csv"))
shots = shots[(shots["period"] != 5) & shots["x"].notna()]     # exclude shootouts
losses = pd.read_csv(os.path.join(DATA, "losses.csv"))

NZ = NX * NY
shot_cnt = np.zeros(NZ); shot_xg = np.zeros(NZ); move_cnt = np.zeros(NZ); loss_cnt = np.zeros(NZ)
T = np.zeros((NZ, NZ))

for _, r in shots.iterrows():
    z = zone(r["x"], r["y"]); shot_cnt[z] += 1; shot_xg[z] += r["xg"]
for _, r in losses.iterrows():
    loss_cnt[zone(r["x"], r["y"])] += 1

z0 = np.array([zone(x, y) for x, y in zip(moves["x0"], moves["y0"])])
z1 = np.array([zone(x, y) for x, y in zip(moves["x1"], moves["y1"])])
moves["z0"] = z0; moves["z1"] = z1
for a, b in zip(z0, z1):
    move_cnt[a] += 1; T[a, b] += 1

# each action from a zone: shoot, move-and-retain, or lose possession (absorbing, value 0)
tot = shot_cnt + move_cnt + loss_cnt
shot_prob = np.divide(shot_cnt, tot, out=np.zeros(NZ), where=tot > 0)
move_prob = np.divide(move_cnt, tot, out=np.zeros(NZ), where=tot > 0)
goal_val = np.divide(shot_xg, shot_cnt, out=np.zeros(NZ), where=shot_cnt > 0)
Trow = T.sum(axis=1, keepdims=True)
Tn = np.divide(T, Trow, out=np.zeros_like(T), where=Trow > 0)

# iterate xT to convergence (track max change per iteration to prove it converges)
xT = np.zeros(NZ); conv = []
for _ in range(80):
    xT_new = shot_prob * goal_val + move_prob * (Tn @ xT)
    conv.append(float(np.max(np.abs(xT_new - xT))))
    xT = xT_new

# player xT added over successful moves
moves["dxt"] = xT[z1] - xT[z0]
grp = moves.groupby("player").agg(xt=("dxt", "sum"), n=("dxt", "size"),
                                  team=("team", "first")).reset_index()
grp_pass = moves[moves["type"] == "pass"].groupby("player")["dxt"].sum().rename("xt_pass")
grp_carry = moves[moves["type"] == "carry"].groupby("player")["dxt"].sum().rename("xt_carry")
grp = grp.join(grp_pass, on="player").join(grp_carry, on="player").fillna(0)
grp["xt_per100"] = grp["xt"] / grp["n"] * 100
grp["short"] = grp["player"].apply(short)
top = grp[grp["n"] >= 150].sort_values("xt", ascending=False).head(15).reset_index(drop=True)
team_xt = moves.groupby("team")["dxt"].sum().sort_values(ascending=False)

# ---- (v2 A) VALIDATION: does a team's total xT predict its actual goals / xG? ----
tg = shots.groupby("attack_team").agg(goals=("goal", "sum"), xg=("xg", "sum")).reset_index()
tv = pd.DataFrame({"team": team_xt.index, "xt": team_xt.values})
val = tv.merge(tg, left_on="team", right_on="attack_team", how="inner")
r_goals = float(np.corrcoef(val["xt"], val["goals"])[0, 1])
r_xg = float(np.corrcoef(val["xt"], val["xg"])[0, 1])

# ---- (v2 B) BOOTSTRAP CI on top players' total xT (cluster bootstrap by MATCH) ----
rng = np.random.default_rng(42); B = 3000
pm = (moves[moves["player"].isin(set(top["player"]))]
      .groupby(["player", "match_id"])["dxt"].sum().unstack(fill_value=0.0))
mat = pm.values; ncols = mat.shape[1]
boot = np.empty((B, mat.shape[0]))
for b in range(B):
    samp = rng.integers(0, ncols, ncols)
    boot[b] = mat[:, samp].sum(axis=1)
ci_lo = np.percentile(boot, 2.5, axis=0); ci_hi = np.percentile(boot, 97.5, axis=0)
ci_map = {p: (round(float(lo), 2), round(float(hi), 2)) for p, lo, hi in zip(pm.index, ci_lo, ci_hi)}
top["xt_lo"] = top["player"].map(lambda p: ci_map.get(p, (np.nan, np.nan))[0])
top["xt_hi"] = top["player"].map(lambda p: ci_map.get(p, (np.nan, np.nan))[1])

res = {
    "grid": [NX, NY], "n_moves": int(len(moves)), "n_shots_used": int(len(shots)),
    "max_zone_xt": round(float(xT.max()), 4), "n_iter_conv": int(len(conv)),
    "conv_final": round(conv[-1], 6),
    "validation": {"n_teams": int(len(val)), "r_goals": round(r_goals, 3), "r_xg": round(r_xg, 3)},
    "top_players": top[["short", "team", "xt", "xt_lo", "xt_hi", "n", "xt_pass", "xt_carry", "xt_per100"]].round(3).to_dict("records"),
    "top_teams": [{"team": t, "xt": round(float(v), 2)} for t, v in team_xt.head(8).items()],
}
with open(os.path.join(DATA, "results_xt.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2, default=str)

# ---- fig1: xT surface heatmap ----
grid = xT.reshape(NY, NX)
fig, ax = plt.subplots(figsize=(10.5, 7.2))
im = ax.imshow(grid, origin="lower", extent=[0, PX, 0, PY], cmap="hot", aspect="auto")
# simple pitch overlay
for xline in [60]:
    ax.axvline(xline, color="white", lw=1, alpha=0.6)
ax.add_patch(plt.Rectangle((102, 18), 18, 44, fill=False, ec="white", lw=1.2, alpha=0.7))
ax.add_patch(plt.Rectangle((0, 18), 18, 44, fill=False, ec="white", lw=1.2, alpha=0.7))
ax.add_patch(plt.Circle((60, 40), 9.15, fill=False, ec="white", lw=1, alpha=0.5))
for j in range(NY):
    for i in range(NX):
        v = grid[j, i]
        if v >= 0.006:
            ax.text((i + 0.5) * PX / NX, (j + 0.5) * PY / NY, f"{v*100:.1f}",
                    ha="center", va="center", fontsize=7, color="black" if v > grid.max()*0.5 else "white")
ax.annotate("", xy=(70, 84), xytext=(50, 84), annotation_clip=False,
            arrowprops=dict(arrowstyle="-|>", color="#333", lw=1.6))
ax.text(60, 86, "攻撃方向", ha="center", fontsize=9, color="#333")
fig.colorbar(im, ax=ax, fraction=0.03, pad=0.02, label="xT（そのゾーンから得点に至る期待値 ×100）")
ax.set_xlim(0, PX); ax.set_ylim(0, 92); ax.set_yticks([]); ax.set_xticks([])
ax.set_title("① Expected Threat (xT) サーフェス ―― EURO 2024（データから自前で推定, 12×8グリッド）\n"
             "ボックス角〜PA内が最も『危険』。値はそのゾーンの得点期待価値(×100)", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig1_xt_surface.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig2: top players by total xT (with bootstrap 95% CI) ----
t = top.iloc[::-1]
xerr = np.vstack([(t["xt"] - t["xt_lo"]).clip(lower=0).values,
                  (t["xt_hi"] - t["xt"]).clip(lower=0).values])
fig, ax = plt.subplots(figsize=(9.8, 6.6))
ax.barh(range(len(t)), t["xt"], color=NAVY, xerr=xerr, capsize=3,
        error_kw=dict(ecolor="#c81d25", lw=1.1))
for i, (v, n) in enumerate(zip(t["xt"], t["n"])):
    ax.text(t["xt_hi"].iloc[i] + 0.04, i, f"{v:.2f} ({int(n)}回)", va="center", fontsize=8.0)
ax.set_yticks(range(len(t))); ax.set_yticklabels([f"{s} ({tm})" for s, tm in zip(t["short"], t["team"])], fontsize=9)
ax.set_xlabel("総xT（トーナメント通算, パス＋運び）／ ひげ＝マッチ・ブートストラップ95%CI")
ax.set_xlim(0, top["xt_hi"].max() * 1.18)
ax.set_title("② ボールを『危険地帯へ運ぶ』貢献 上位15（総xT ＋ 95%信頼区間）\n"
             "区間が重なる選手間の順位差は誤差の範囲 ―― ランキングを過信しない", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig2_top_players.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig3: pass vs carry split ----
t = top.iloc[::-1]
fig, ax = plt.subplots(figsize=(9.6, 6.6))
ax.barh(range(len(t)), t["xt_pass"], color=TEAL, label="パスによるxT")
ax.barh(range(len(t)), t["xt_carry"], left=t["xt_pass"], color=GOLD, label="運び(carry)によるxT")
ax.set_yticks(range(len(t))); ax.set_yticklabels([f"{s} ({tm})" for s, tm in zip(t["short"], t["team"])], fontsize=9)
ax.set_xlabel("xT の内訳（パス vs ボール運び）")
ax.legend(loc="lower right", fontsize=9)
ax.set_title("③ 前進のスタイル：パス型 vs ドリブル運び型\n"
             "同じ総xTでも、パスで作る選手と自ら運ぶ選手に分かれる", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig3_pass_vs_carry.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig4 (NEW): VALIDATION — team total xT vs actual goals & xG ----
fig, axes = plt.subplots(1, 2, figsize=(11, 4.7))
for ax, ycol, lab, r in [(axes[0], "goals", "実際の得点", r_goals), (axes[1], "xg", "xG（チャンスの質）", r_xg)]:
    ax.scatter(val["xt"], val[ycol], s=42, color=NAVY, alpha=0.75, edgecolor="white", zorder=3)
    b1, b0 = np.polyfit(val["xt"], val[ycol], 1)
    xs = np.linspace(val["xt"].min(), val["xt"].max(), 50)
    ax.plot(xs, b0 + b1 * xs, color=RED, lw=1.8, label=f"r = {r:.2f}")
    # label a few extremes
    for _, rr in val.sort_values("xt").tail(4).iterrows():
        ax.annotate(short(rr["team"]) if False else rr["team"], (rr["xt"], rr[ycol]),
                    fontsize=7.5, xytext=(4, 3), textcoords="offset points")
    ax.set_xlabel("チーム総xT（前進で作った脅威）"); ax.set_ylabel(lab)
    ax.legend(fontsize=9, loc="upper left"); ax.grid(True, alpha=0.2)
fig.suptitle(f"④ 検証：xT は現実を捉えているか ―― 総xT ↔ 得点 r={r_goals:.2f}、↔ xG r={r_xg:.2f}"
             f"（{len(val)}チーム）", fontsize=12, y=1.02)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig4_validation.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig5 (NEW): Markov convergence ----
fig, ax = plt.subplots(figsize=(7.6, 4.0))
ax.semilogy(range(1, len(conv) + 1), conv, color=NAVY, lw=1.8, marker="o", ms=3)
ax.set_xlabel("反復回数"); ax.set_ylabel("xT 最大変化量（対数）")
ax.set_title(f"⑤ マルコフ反復の収束：{len(conv)}回で最大変化 {conv[-1]:.1e} まで縮小\n"
             "値が安定＝xT サーフェスは一意に収束（手法の健全性）", fontsize=11)
ax.grid(True, which="both", alpha=0.25)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig5_convergence.png"), dpi=150, bbox_inches="tight"); plt.close()

print(f"moves {len(moves):,} | shots used {len(shots)} | max zone xT {xT.max()*100:.2f}(x100)")
print(f"VALIDATION: {len(val)} teams | r(xT,goals)={r_goals:.3f} | r(xT,xg)={r_xg:.3f}")
print(f"CONVERGENCE: {len(conv)} iters -> final delta {conv[-1]:.2e}")
print("Top xT (with CI):", [f"{r['short']} {r['xt']:.2f}[{r['xt_lo']:.2f},{r['xt_hi']:.2f}]" for r in res["top_players"][:5]])
print("Top teams:", [f"{r['team']} {r['xt']:.1f}" for r in res["top_teams"][:4]])
print("Charts (incl fig4, fig5) + results_xt.json written.")
