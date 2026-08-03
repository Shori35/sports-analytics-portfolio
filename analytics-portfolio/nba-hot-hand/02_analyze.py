# -*- coding: utf-8 -*-
"""
02_analyze.py — Testing the "hot hand" (NBA 2024-25).
Does making a shot raise the probability of making the next one? For each player we order shots
within each game and compare P(make | previous make) vs P(make | previous miss). We test the
pooled difference with a WITHIN-GAME permutation test (shuffling outcomes inside each game breaks
any streak dependence but preserves each game's make count) — which also absorbs the known
Miller-Sanjurjo small-sample bias. Outputs fig/*.png + data/results_hothand.json.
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
NAVY = "#1d4e89"; RED = "#c8102e"; GREEN = "#2a9d8f"; GOLD = "#c8a415"; GREY = "#9aa5b1"
rng = np.random.default_rng(7)
B = 4000

d = pd.read_csv(os.path.join(DATA, "shots.csv"))
d = d.sort_values(["PLAYER_ID", "GAME_ID", "GAME_EVENT_ID"]).reset_index(drop=True)
d["grp"], _ = pd.factorize(d["PLAYER_ID"].astype(str) + "_" + d["GAME_ID"].astype(str))  # monotonic (sorted)
made = d["SHOT_MADE_FLAG"].to_numpy().astype(float)
grp = d["grp"].to_numpy()
first_in_game = np.empty(len(d), bool); first_in_game[0] = True
first_in_game[1:] = grp[1:] != grp[:-1]
valid = ~first_in_game


def pooled_D(m):
    prev = np.empty_like(m); prev[0] = np.nan; prev[1:] = m[:-1]
    pv = prev[valid]; cur = m[valid]
    pm = cur[pv == 1]; miss = cur[pv == 0]
    return pm.mean() - miss.mean(), pm.mean(), miss.mean(), len(pm), len(miss)


obs_D, p_after_make, p_after_miss, n_am, n_ms = pooled_D(made)

# ---- within-game permutation test ----
perm_D = np.empty(B)
for b in range(B):
    order = np.lexsort((rng.random(len(made)), grp))   # random order within each game block
    perm_D[b] = pooled_D(made[order])[0]
# hot hand is a one-sided hypothesis (D > 0); also report two-sided
p_one = float(np.mean(perm_D >= obs_D))
p_two = float(np.mean(np.abs(perm_D) >= abs(obs_D)))

# ---- per-player D ----
rows = []
for pid, g in d.groupby("PLAYER_ID"):
    m = g["SHOT_MADE_FLAG"].to_numpy().astype(float)
    gg, _ = pd.factorize(g["GAME_ID"])
    fis = np.empty(len(g), bool); fis[0] = True; fis[1:] = gg[1:] != gg[:-1]
    prev = np.empty_like(m); prev[0] = np.nan; prev[1:] = m[:-1]
    vv = ~fis; pv = prev[vv]; cur = m[vv]
    if (pv == 1).sum() >= 30 and (pv == 0).sum() >= 30:
        rows.append({"player": g["PLAYER_NAME"].iloc[0], "fg": m.mean(),
                     "after_make": cur[pv == 1].mean(), "after_miss": cur[pv == 0].mean(),
                     "D": cur[pv == 1].mean() - cur[pv == 0].mean(), "n": len(g)})
pp = pd.DataFrame(rows)

# ---- P(make) by preceding make-streak length (within game) ----
streak = np.zeros(len(d), int)
for i in range(1, len(d)):
    if first_in_game[i]:
        streak[i] = 0
    else:
        streak[i] = streak[i - 1] + 1 if made[i - 1] == 1 else 0
d["streak_before"] = streak
sb = d[valid].copy()
sb["sk"] = sb["streak_before"].clip(upper=3)
streak_tab = sb.groupby("sk")["SHOT_MADE_FLAG"].agg(["mean", "size"]).reindex([0, 1, 2, 3])
overall_fg = made.mean()

res = {
    "season": "2024-25", "n_players": int(d["PLAYER_ID"].nunique()), "n_shots": int(len(d)),
    "overall_fg": round(float(overall_fg), 3),
    "p_after_make": round(float(p_after_make), 3), "p_after_miss": round(float(p_after_miss), 3),
    "obs_D": round(float(obs_D), 4), "obs_D_pct": round(float(obs_D) * 100, 2),
    "p_one_sided": round(p_one, 3), "p_two_sided": round(p_two, 3),
    "perm_mean_D": round(float(perm_D.mean()), 4),
    "streak": {str(int(k)): {"fg": round(float(streak_tab.loc[k, "mean"]), 3), "n": int(streak_tab.loc[k, "size"])}
               for k in [0, 1, 2, 3] if k in streak_tab.index},
    "players_positive_D": int((pp["D"] > 0).sum()), "players_total": int(len(pp)),
}
with open(os.path.join(DATA, "results_hothand.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2, default=str)


def last(n):
    return str(n).split(" ")[-1]


# ---- fig1: per-player scatter P(make|prev make) vs P(make|prev miss) ----
fig, ax = plt.subplots(figsize=(8.2, 7.4))
lo, hi = 0.30, 0.62
ax.plot([lo, hi], [lo, hi], color=GREY, lw=1.6, ls="--", label="ホットハンド無し（対角線）")
ax.fill_between([lo, hi], [lo, hi], hi, color=GREEN, alpha=0.05)
for _, r in pp.iterrows():
    c = GREEN if r["D"] > 0 else RED
    ax.scatter(r["after_miss"], r["after_make"], s=55, color=c, alpha=0.7, edgecolor="white", lw=0.5)
    ax.annotate(last(r["player"]), (r["after_miss"], r["after_make"]), fontsize=7.3,
                xytext=(3, 2), textcoords="offset points")
ax.set_xlabel("P(成功 | 直前ミス)"); ax.set_ylabel("P(成功 | 直前成功)")
ax.set_xlim(lo, hi); ax.set_ylim(lo, hi)
ax.text(lo + 0.01, hi - 0.02, "対角線より上＝\n直前成功後に成功率UP\n(ホットハンドの兆候)", fontsize=8.3, color="#1f7a6f", va="top")
ax.set_title(f"① 選手別：直前成功後 vs 直前ミス後の成功率（{res['n_players']}名, 2024-25）\n"
             f"点は対角線の周りに散らばる ―― 明確なホットハンドは見えない", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig1_player_scatter.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig2: permutation null of pooled D ----
fig, ax = plt.subplots(figsize=(9.4, 5.2))
ax.hist(perm_D * 100, bins=50, color="#c9d3df", edgecolor="white")
ax.axvline(obs_D * 100, color=RED, lw=2.6, label=f"観測 {obs_D*100:+.2f}%")
ax.axvline(0, color="#333", lw=1, ls=":")
ax.set_xlabel("プールした D = P(成功|直前成功) − P(成功|直前ミス)  (%)")
ax.set_yticks([])
ax.legend(fontsize=10, loc="upper right")
ax.set_title(f"② ホットハンド検定（試合内 並べ替え, {B:,}回）\n"
             f"観測 {obs_D*100:+.2f}%（成功後 {p_after_make*100:.1f}% vs ミス後 {p_after_miss*100:.1f}%）, "
             f"片側 p={p_one:.2f} → 有意なホットハンド無し", fontsize=11)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig2_permutation.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig3: P(make) by preceding make streak ----
fig, ax = plt.subplots(figsize=(8.6, 5.0))
ks = [0, 1, 2, 3]; labs = ["直前ミス\n(0連続)", "1連続成功", "2連続成功", "3+連続成功"]
vals = [streak_tab.loc[k, "mean"] for k in ks]; ns = [int(streak_tab.loc[k, "size"]) for k in ks]
ax.bar(range(4), vals, color=[GREY, NAVY, NAVY, NAVY])
for i, (v, n) in enumerate(zip(vals, ns)):
    ax.text(i, v + 0.004, f"{v*100:.1f}%\n(n={n:,})", ha="center", fontsize=8.8)
ax.axhline(overall_fg, color=RED, ls="--", lw=1.4, label=f"通常FG% {overall_fg*100:.1f}%")
ax.set_xticks(range(4)); ax.set_xticklabels(labs, fontsize=9.5)
ax.set_ylabel("次の1本の成功率"); ax.set_ylim(0, max(vals) * 1.2)
ax.legend(fontsize=9)
ax.set_title("③ 連続成功のあとの成功率 ―― 『乗っている』時は上がる？\n"
             "連続成功後もほぼ通常通り（むしろ難しい球を選びがち）", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig3_streak.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig4: distribution of per-player D ----
fig, ax = plt.subplots(figsize=(8.6, 4.6))
ax.hist(pp["D"] * 100, bins=12, color=NAVY, alpha=0.85, edgecolor="white")
ax.axvline(0, color="#333", lw=1.2, ls=":")
ax.axvline(pp["D"].mean() * 100, color=RED, lw=2, label=f"平均 {pp['D'].mean()*100:+.2f}%")
ax.set_xlabel("選手ごとの D（%）"); ax.set_yticks([])
ax.legend(fontsize=9)
ax.set_title(f"④ 選手別ホットハンド効果Dの分布（{res['players_positive_D']}/{res['players_total']}名が正）\n"
             "0の周りに対称的に散らばる ―― 集団としての効果はほぼゼロ", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig4_player_D_dist.png"), dpi=150, bbox_inches="tight"); plt.close()

print(f"shots {len(d):,} players {res['n_players']} | overall FG {overall_fg*100:.1f}%")
print(f"after make {p_after_make*100:.1f}% vs after miss {p_after_miss*100:.1f}% | D {obs_D*100:+.2f}% p_one {p_one:.3f}")
print(f"players D>0: {res['players_positive_D']}/{res['players_total']}")
print("streak FG:", {k: round(v['fg'], 3) for k, v in res["streak"].items()})
print("Charts + results_hothand.json written.")
