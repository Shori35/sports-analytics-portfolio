# -*- coding: utf-8 -*-
"""
01_analyze.py — EURO 2024 goalkeeper shot-stopping (goals prevented vs expected).
For each keeper, sum the pre-shot xG of the on-target, non-penalty shots they faced and
compare to goals actually conceded: xG_faced - goals = goals prevented (a GSAA-style proxy).
Data (keeper_shots.csv) is produced by the shared fetch in ../euro2024-xt/01_fetch.py.
Outputs fig/*.png + data/results_gk.json.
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
NAVY = "#1b3a5b"; RED = "#c81d25"; GREEN = "#2a9d8f"; GOLD = "#e0a100"; GREY = "#9aa5b1"
MIN_FACED = 8   # min on-target non-penalty shots faced to qualify

FIX = {"Giorgi Mamardashvili": "Mamardashvili", "Diogo Meireles Costa": "Diogo Costa",
       "Mike Maignan": "Maignan", "Jordan Pickford": "Pickford", "Unai Simón Mendibil": "U. Simón",
       "Manuel Neuer": "Neuer", "Yann Sommer": "Sommer", "Gianluigi Donnarumma": "Donnarumma",
       "Anatoliy Trubin": "Trubin", "Bart Verbruggen": "Verbruggen", "Mert Günok": "Günok",
       "Jindřich Staněk": "Staněk", "Wojciech Szczęsny": "Szczęsny", "Predrag Rajković": "Rajković",
       "Đorđe Petrović": "Petrović", "Dominik Livaković": "Livaković", "Łukasz Skorupski": "Skorupski",
       "Danijel Zagorac": "Zagorac", "Maarten Vandevoordt": "Vandevoordt", "Illya Zabarnyi": "Zabarnyi",
       "Kasper Schmeichel": "Schmeichel", "Guglielmo Vicario": "Vicario"}


def short(n):
    n = str(n)
    return FIX.get(n, n.split()[-1] if n and n != "nan" else n)


s = pd.read_csv(os.path.join(DATA, "keeper_shots.csv"))
s = s[(s["period"] != 5) & (s["keeper"].notna()) & (s["shot_type"] != "Penalty")]  # in-play, non-penalty
ot = s[s["on_target"]].copy()   # keeper's save opportunities

# Calibrate: pre-shot xG under-estimates goal prob GIVEN a shot is on target (open data has no
# post-shot xG). Scale by k so the tournament's expected on-target goals = actual → each keeper is
# then judged vs an AVERAGE keeper facing on-target shots of the same pre-shot-xG profile.
K = ot["goal"].sum() / ot["xg"].sum()
g = ot.groupby("keeper").agg(
    team=("defend_team", "first"),
    faced=("on_target", "size"),
    xg_faced=("xg", "sum"),
    goals=("goal", "sum"),
).reset_index()
g["exp_goals"] = g["xg_faced"] * K                # calibrated expected goals for an average keeper
g["prevented"] = g["exp_goals"] - g["goals"]      # + => saved more than an average keeper would
g["save_pct"] = (1 - g["goals"] / g["faced"]) * 100
g["diff_per_shot"] = g["xg_faced"] / g["faced"]   # avg difficulty faced (pre-shot xG per shot)
g["short"] = g["keeper"].apply(short)
q = g[g["faced"] >= MIN_FACED].sort_values("prevented", ascending=False).reset_index(drop=True)

res = {
    "tournament": "EURO 2024", "min_faced": MIN_FACED, "n_keepers": int(len(q)),
    "calibration_k": round(float(K), 2), "n_on_target": int(len(ot)), "total_goals": int(ot["goal"].sum()),
    "leaders": q.head(8)[["short", "team", "faced", "xg_faced", "exp_goals", "goals", "prevented", "save_pct"]].round(2).to_dict("records"),
    "worst": q.tail(5)[["short", "team", "faced", "xg_faced", "exp_goals", "goals", "prevented", "save_pct"]].round(2).to_dict("records"),
}
with open(os.path.join(DATA, "results_gk.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2, default=str)

# ---- fig1: goals prevented ranking ----
qq = q.sort_values("prevented")
fig, ax = plt.subplots(figsize=(9.6, 7.6))
cols = [GREEN if v > 0 else RED for v in qq["prevented"]]
ax.barh(range(len(qq)), qq["prevented"], color=cols)
for i, (v, sp, f) in enumerate(zip(qq["prevented"], qq["save_pct"], qq["faced"])):
    off = 0.03 if v >= 0 else -0.03
    ax.text(v + off, i, f"{v:+.1f}  (被枠内{int(f)}・save {sp:.0f}%)",
            va="center", ha="left" if v >= 0 else "right", fontsize=7.8)
ax.axvline(0, color="#333", lw=0.9)
ax.set_yticks(range(len(qq))); ax.set_yticklabels([f"{s} ({t})" for s, t in zip(qq["short"], qq["team"])], fontsize=8.6)
ax.set_xlabel("防いだ失点 = 期待失点（平均的GK基準）− 実失点")
mx = max(abs(qq["prevented"].min()), abs(qq["prevented"].max()))
ax.set_xlim(-mx * 1.5, mx * 1.5)
ax.set_title(f"① EURO 2024 キーパーのシュートストップ：防いだ失点\n"
             f"平均的GK比の防いだ失点（枠内・非PK, 被枠内≥{MIN_FACED}本の{res['n_keepers']}名）。緑=好守", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig1_goals_prevented.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig2: expected (calibrated) vs actual goals conceded ----
fig, ax = plt.subplots(figsize=(9.0, 7.2))
hi = max(q["exp_goals"].max(), q["goals"].max()) + 1
ax.plot([0, hi], [0, hi], color=GREY, lw=1.5, ls="--", label="期待どおり（対角線）")
sizes = q["faced"] / q["faced"].max() * 300 + 40
ax.scatter(q["exp_goals"], q["goals"], s=sizes, color=NAVY, alpha=0.6, edgecolor="white", lw=0.6, zorder=3)
for _, r in q.iterrows():
    ax.annotate(r["short"], (r["exp_goals"], r["goals"]), fontsize=8,
                xytext=(4, 3), textcoords="offset points")
ax.fill_between([0, hi], [0, hi], hi, color=RED, alpha=0.05)
ax.fill_between([0, hi], 0, [0, hi], color=GREEN, alpha=0.05)
ax.text(hi * 0.05, hi * 0.9, "対角線より上＝\n期待より多く失点", fontsize=8.5, color=RED)
ax.text(hi * 0.55, hi * 0.12, "対角線より下＝\n期待より少なく失点（好守）", fontsize=8.5, color="#1f7a6f")
ax.set_xlabel("期待失点（平均的GK基準, 較正済み）"); ax.set_ylabel("実際の失点")
ax.set_xlim(0, hi); ax.set_ylim(0, hi)
ax.set_title("② 期待失点 vs 実失点（円の大きさ＝被枠内数）\n対角線からの距離が『シュートストップの上乗せ』", fontsize=12)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig2_xg_vs_goals.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig3: save% vs difficulty faced ----
fig, ax = plt.subplots(figsize=(9.4, 6.4))
ax.scatter(q["diff_per_shot"], q["save_pct"], s=sizes, color=GOLD, alpha=0.7, edgecolor="white", lw=0.5, zorder=3)
for _, r in q.iterrows():
    ax.annotate(r["short"], (r["diff_per_shot"], r["save_pct"]), fontsize=7.8,
                xytext=(4, 3), textcoords="offset points")
ax.axhline(q["save_pct"].median(), color=GREY, lw=1, ls="--")
ax.axvline(q["diff_per_shot"].median(), color=GREY, lw=1, ls="--")
ax.set_xlabel("被弾の難易度（被枠内シュート1本あたり平均xG）")
ax.set_ylabel("セーブ率（%）")
ax.set_title("③ 難易度 × セーブ率：楽な状況か、実力か\n右上＝難しい球を止めた（真の好守）／左上＝易しい球中心", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig3_difficulty_savepct.png"), dpi=150, bbox_inches="tight"); plt.close()

print(f"Keepers {len(q)} | on-target non-pen shots {int(ot['on_target'].sum())}")
print("Best:", [f"{r['short']} {r['prevented']:+.1f}" for r in res["leaders"][:5]])
print("Worst:", [f"{r['short']} {r['prevented']:+.1f}" for r in res["worst"][:3]])
print("Charts + results_gk.json written.")
