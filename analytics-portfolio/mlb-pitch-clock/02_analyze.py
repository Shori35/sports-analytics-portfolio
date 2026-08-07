# -*- coding: utf-8 -*-
"""
02_analyze.py — the 2023 pitch-clock rule change as a natural experiment (MLB 2021-2025).
Compare BEFORE (2021-22) vs AFTER (2023-25): game time, stolen bases & success rate, and offense.
The pitch clock aimed to speed up games; bigger bases + pickoff limits aimed to revive the steal.
Outputs fig/*.png + data/results_clock.json.
"""
import os, json
import numpy as np
import pandas as pd
from scipy import stats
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
NAVY = "#0a2342"; RED = "#c8102e"; GREEN = "#2a9d8f"; GOLD = "#c8a415"; GREY = "#9aa5b1"; BLUE = "#1d4e89"

d = pd.read_csv(os.path.join(DATA, "league_by_season.csv"))
d["games"] = d["gamesPlayed"] / 2.0
d["sb_pg"] = d["stolenBases"] / d["games"]
d["sb_att_pg"] = (d["stolenBases"] + d["caughtStealing"]) / d["games"]
d["sb_success"] = d["stolenBases"] / (d["stolenBases"] + d["caughtStealing"])
d["runs_pg"] = d["runs"] / d["gamesPlayed"]     # per team per game (~4.4)
d["avg"] = d["hits"] / d["atBats"]
d["k_rate"] = d["strikeOuts"] / d["plateAppearances"]
d = d.sort_values("season").reset_index(drop=True)

before = d[d["season"] <= 2022]; after = d[d["season"] >= 2023]
def chg(col):
    b, a = before[col].mean(), after[col].mean()
    return {"before": round(float(b), 3), "after": round(float(a), 3),
            "pct": round(100 * (a - b) / b, 1), "abs": round(float(a - b), 2)}


metrics = {"game_time_min": "試合時間(分)", "sb_pg": "盗塁/試合", "sb_success": "盗塁成功率",
           "runs_pg": "得点/試合", "avg": "打率", "k_rate": "三振率"}
summary = {m: chg(m) for m in metrics}

# ---- (v2) natural-experiment SIGNIFICANCE: before(2021-22) vs after(2023-25) ----
# League-season aggregates give only 5 points; test at finer grain instead:
#   game time  -> game-level sample (~380 games)   |   steals -> per-team-season (150 obs)
rng = np.random.default_rng(42); B = 10000


def welch_boot(after, before):
    after = np.asarray(after, float); before = np.asarray(before, float)
    diff = float(after.mean() - before.mean())
    t, p = stats.ttest_ind(after, before, equal_var=False)
    bd = np.array([after[rng.integers(0, len(after), len(after))].mean()
                   - before[rng.integers(0, len(before), len(before))].mean() for _ in range(B)])
    return {"diff": round(diff, 2), "ci": [round(float(np.percentile(bd, 2.5)), 2), round(float(np.percentile(bd, 97.5)), 2)],
            "p": round(float(p), 6), "n_after": int(len(after)), "n_before": int(len(before)),
            "before_mean": round(float(before.mean()), 2), "after_mean": round(float(after.mean()), 2)}


gt = pd.read_csv(os.path.join(DATA, "game_times.csv"))
gt_sig = welch_boot(gt[gt["season"] >= 2023]["game_time_min"].values,
                    gt[gt["season"] <= 2022]["game_time_min"].values)
tb = pd.read_csv(os.path.join(DATA, "team_by_season.csv"))
tb["sb_pg"] = tb["stolenBases"] / tb["gamesPlayed"]          # per team per game
sb_sig = welch_boot(tb[tb["season"] >= 2023]["sb_pg"].values,
                    tb[tb["season"] <= 2022]["sb_pg"].values)
tb["runs_pg"] = tb["runs"] / tb["gamesPlayed"]
runs_sig = welch_boot(tb[tb["season"] >= 2023]["runs_pg"].values,
                      tb[tb["season"] <= 2022]["runs_pg"].values)

res = {
    "seasons": "2021-2025", "rule_year": 2023,
    "by_season": d[["season", "game_time_min", "sb_pg", "sb_att_pg", "sb_success", "runs_pg", "avg", "k_rate"]].round(3).to_dict("records"),
    "summary": {metrics[m]: summary[m] for m in metrics},
    "significance": {"game_time_min": gt_sig, "steals_per_team_game": sb_sig, "runs_per_team_game": runs_sig},
}
with open(os.path.join(DATA, "results_clock.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2, default=str)


def mark_rule(ax):
    ax.axvspan(2022.5, d["season"].max() + 0.4, color=GREEN, alpha=0.06)
    ax.axvline(2022.5, color=RED, lw=1.6, ls="--")
    ax.text(2022.5, ax.get_ylim()[1], " ← 2023 ピッチクロック導入", color=RED, fontsize=8.5, va="top")


# ---- fig1: headline — game time (bar) + steals/game (line) ----
fig, ax = plt.subplots(figsize=(9.6, 5.6))
ax.bar(d["season"], d["game_time_min"], color=[GREY if s < 2023 else BLUE for s in d["season"]], width=0.6)
for s, v in zip(d["season"], d["game_time_min"]):
    ax.text(s, v + 1, f"{v:.0f}分", ha="center", fontsize=9, fontweight="bold")
ax.set_ylabel("平均試合時間（分）", color=BLUE); ax.set_ylim(140, 200)
ax2 = ax.twinx()
ax2.plot(d["season"], d["sb_pg"], color=RED, marker="o", lw=2.6, label="盗塁/試合")
for s, v in zip(d["season"], d["sb_pg"]):
    ax2.text(s, v + 0.04, f"{v:.2f}", ha="center", fontsize=8.5, color=RED)
ax2.set_ylabel("盗塁数/試合（両軍計）", color=RED); ax2.set_ylim(0.8, 1.9)
ax.axvline(2022.5, color=RED, lw=1.6, ls="--")
ax.text(2022.5, 197, " 2023 ピッチクロック", color=RED, fontsize=9, va="top")
ax.set_xticks(d["season"])
ax.set_title("① ピッチクロックの二大効果：試合が短く、盗塁が増えた\n"
             f"試合時間 {summary['game_time_min']['abs']:+.0f}分・盗塁 {summary['sb_pg']['pct']:+.0f}%（2021-22 vs 2023-25）", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig1_headline.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig2: steal attempts & success rate ----
fig, ax = plt.subplots(figsize=(9.2, 5.2))
ax.bar(d["season"] - 0.15, d["sb_att_pg"], width=0.3, color=GOLD, label="盗塁企図/試合")
ax.bar(d["season"] + 0.15, d["sb_pg"], width=0.3, color=RED, label="盗塁成功/試合")
ax.set_ylabel("回数/試合"); ax.set_xticks(d["season"])
ax2 = ax.twinx()
ax2.plot(d["season"], d["sb_success"] * 100, color=NAVY, marker="s", lw=2.4, label="成功率(%)")
for s, v in zip(d["season"], d["sb_success"]):
    ax2.text(s, v * 100 + 0.3, f"{v*100:.0f}%", ha="center", fontsize=8.5, color=NAVY)
ax2.set_ylabel("盗塁成功率（%）", color=NAVY); ax2.set_ylim(70, 82)
ax.axvline(2022.5, color=RED, lw=1.5, ls="--")
ax.legend(loc="upper left", fontsize=8.5)
ax.set_title("② 盗塁の復活：企図も成功率も上昇\n"
             "大きいベース＋牽制制限で『走りやすく』なった", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig2_steals.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig3: offense roughly unchanged ----
fig, ax = plt.subplots(figsize=(9.2, 5.2))
ax.plot(d["season"], d["runs_pg"], color=GREEN, marker="o", lw=2.4, label="得点/試合")
for s, v in zip(d["season"], d["runs_pg"]):
    ax.text(s, v + 0.03, f"{v:.2f}", ha="center", fontsize=8.5, color=GREEN)
ax.set_ylabel("得点/試合（片チーム）", color=GREEN); ax.set_ylim(4.0, 5.0); ax.set_xticks(d["season"])
ax2 = ax.twinx()
ax2.plot(d["season"], d["avg"], color=BLUE, marker="^", lw=2.2, ls="--", label="打率")
ax2.set_ylabel("打率", color=BLUE); ax2.set_ylim(0.23, 0.26)
ax.axvline(2022.5, color=RED, lw=1.5, ls="--")
ax.text(2022.5, 4.95, " 2023", color=RED, fontsize=9)
ax.set_title("③ 得点環境はほぼ不変 ―― 『速く』なったが『貧打』にはなっていない\n"
             f"得点/試合 {summary['runs_pg']['pct']:+.0f}%・打率 {summary['avg']['abs']:+.3f}", fontsize=11)
ax.legend(loc="upper left", fontsize=9); ax2.legend(loc="upper right", fontsize=9)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig3_offense.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig4: before vs after % change summary ----
order = ["game_time_min", "sb_pg", "sb_success", "runs_pg", "avg", "k_rate"]
pcts = [summary[m]["pct"] for m in order]
fig, ax = plt.subplots(figsize=(9.2, 5.2))
cols = [BLUE if m == "game_time_min" else RED if m in ("sb_pg", "sb_success") else GREY for m in order]
ax.bar(range(len(order)), pcts, color=cols)
for i, (m, p) in enumerate(zip(order, pcts)):
    ax.text(i, p + (0.6 if p >= 0 else -0.6), f"{p:+.0f}%", ha="center",
            va="bottom" if p >= 0 else "top", fontsize=10, fontweight="bold")
ax.axhline(0, color="#333", lw=0.9)
ax.set_xticks(range(len(order))); ax.set_xticklabels([metrics[m] for m in order], fontsize=9.5)
ax.set_ylabel("変化率（2021-22 → 2023-25, %）")
ax.set_title("④ ルール前後の変化まとめ ―― 試合短縮＆盗塁激増、打撃は微変化", fontsize=12)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig4_summary.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig5 (NEW): before vs after distributions with significance (game time & steals) ----
fig, axes = plt.subplots(1, 2, figsize=(11, 4.8))
panels = [
    (axes[0], gt[gt["season"] <= 2022]["game_time_min"].values, gt[gt["season"] >= 2023]["game_time_min"].values,
     gt_sig, "試合時間（分／試合）", "分"),
    (axes[1], tb[tb["season"] <= 2022]["sb_pg"].values, tb[tb["season"] >= 2023]["sb_pg"].values,
     sb_sig, "盗塁（1チーム1試合あたり）", ""),
]
for ax, bef, aft, sig, title, unit in panels:
    bp = ax.boxplot([bef, aft], tick_labels=["前\n(2021-22)", "後\n(2023-25)"], widths=0.55,
                    patch_artist=True, showmeans=True, meanprops=dict(marker="D", markerfacecolor="white", markeredgecolor="#333"))
    for patch, c in zip(bp["boxes"], [GREY, BLUE]):
        patch.set_facecolor(c); patch.set_alpha(0.65)
    ax.set_ylabel(title, fontsize=10)
    sg = "有意" if sig["p"] < 0.05 else "有意でない"
    ptxt = "p<0.001" if sig["p"] < 0.001 else f"p={sig['p']:.3f}"
    ax.set_title(f"{sig['before_mean']}{unit} → {sig['after_mean']}{unit}（差 {sig['diff']:+.2f} "
                 f"[{sig['ci'][0]:+.2f}, {sig['ci'][1]:+.2f}], {ptxt}, {sg}）", fontsize=9.8)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
fig.suptitle("⑤ 自然実験の有意性：2023ルール前後（試合＝ゲーム単位, 盗塁＝チーム単位）\n"
             "試合時間は有意に短縮、盗塁は有意に増加 ―― 見かけの変化は統計的に本物", fontsize=12, y=1.04)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig5_significance.png"), dpi=150, bbox_inches="tight"); plt.close()

print("Before vs After:")
for m in order:
    print(f"  {metrics[m]:10s} {summary[m]['before']} -> {summary[m]['after']} ({summary[m]['pct']:+.0f}%)")
print(f"SIGNIFICANCE game_time: {gt_sig['diff']:+.1f}min [{gt_sig['ci']}], p={gt_sig['p']:.2e} (n {gt_sig['n_before']}/{gt_sig['n_after']})")
print(f"SIGNIFICANCE steals/team: {sb_sig['diff']:+.2f} [{sb_sig['ci']}], p={sb_sig['p']:.2e}")
print(f"SIGNIFICANCE runs/team: {runs_sig['diff']:+.2f} [{runs_sig['ci']}], p={runs_sig['p']:.3f}")
print("Charts (incl fig5) + results_clock.json written.")
