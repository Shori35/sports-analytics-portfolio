# -*- coding: utf-8 -*-
"""
02_analyze.py — in-game Win Probability model (NBA 2024-25).
Learn P(home win | score margin, time remaining) with logistic regression on a time-leverage
feature (a lead is worth more as the clock runs out). Validate with a held-out set of games
(Brier / AUC / calibration), then draw WP curves and the WP trajectory of big comebacks.
Outputs fig/*.png + data/results_wp.json.
"""
import os, json
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, roc_auc_score, accuracy_score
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


def feats(margin, sec):
    lev = margin / np.sqrt(sec + 1)
    return np.column_stack([margin, lev, np.sqrt(sec + 1)])


s = pd.read_csv(os.path.join(DATA, "states.csv"))
games = pd.read_csv(os.path.join(DATA, "games.csv"))
s = s[s["sec_remaining"] >= 0].copy()

rng = np.random.default_rng(0)
gids = s["game_id"].unique()
test_ids = set(rng.choice(gids, size=int(len(gids) * 0.25), replace=False))
tr = s[~s["game_id"].isin(test_ids)]; te = s[s["game_id"].isin(test_ids)]

Xtr = feats(tr["margin"].values, tr["sec_remaining"].values); ytr = tr["home_win"].values
Xte = feats(te["margin"].values, te["sec_remaining"].values); yte = te["home_win"].values
clf = LogisticRegression(max_iter=1000).fit(Xtr, ytr)
pte = clf.predict_proba(Xte)[:, 1]
brier = brier_score_loss(yte, pte); auc = roc_auc_score(yte, pte); acc = accuracy_score(yte, pte > 0.5)


def wp(margin, sec):
    return clf.predict_proba(feats(np.atleast_1d(margin), np.atleast_1d(sec)))[:, 1]


# ---- comeback games: lowest WP ever held by the eventual winner ----
s["wp_home"] = clf.predict_proba(feats(s["margin"].values, s["sec_remaining"].values))[:, 1]
gm = games.set_index("game_id")
rows = []
for gid, g in s.groupby("game_id"):
    if gid not in gm.index:
        continue
    hw = gm.loc[gid, "home_win"]
    winner_wp = g["wp_home"] if hw == 1 else (1 - g["wp_home"])
    rows.append({"game_id": gid, "min_winner_wp": float(winner_wp.min()),
                 "home": gm.loc[gid, "home"], "away": gm.loc[gid, "away"],
                 "home_pts": int(gm.loc[gid, "home_pts"]), "away_pts": int(gm.loc[gid, "away_pts"]), "home_win": int(hw)})
cb = pd.DataFrame(rows).sort_values("min_winner_wp").reset_index(drop=True)

res = {
    "season": "2024-25", "n_games": int(s["game_id"].nunique()), "n_states": int(len(s)),
    "brier": round(float(brier), 3), "auc": round(float(auc), 3), "accuracy": round(float(acc), 3),
    "coef": {"margin": round(float(clf.coef_[0][0]), 4), "leverage": round(float(clf.coef_[0][1]), 4)},
    "biggest_comebacks": cb.head(5)[["home", "away", "home_pts", "away_pts", "home_win", "min_winner_wp"]].round(3).to_dict("records"),
}
with open(os.path.join(DATA, "results_wp.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2, default=str)

# ---- fig1: WP curves vs margin for several times remaining ----
fig, ax = plt.subplots(figsize=(9.4, 6.0))
mgr = np.linspace(-20, 20, 121)
for sec, lab, c in [(2160, "残り36分(Q2開始)", GREY), (720, "残り12分(Q4開始)", NAVY),
                    (300, "残り5分", GOLD), (60, "残り1分", RED)]:
    ax.plot(mgr, [wp(m, sec)[0] for m in mgr], color=c, lw=2.4, label=lab)
ax.axhline(0.5, color="#ccc", lw=1, ls=":"); ax.axvline(0, color="#ccc", lw=1, ls=":")
ax.set_xlabel("ホームの点差（+ = ホームリード）"); ax.set_ylabel("ホーム勝利確率")
ax.legend(fontsize=9, title="残り時間")
ax.set_title("① 勝利確率カーブ：同じ点差でも『残り時間』で価値が激変\n"
             "終盤ほどカーブが急 ―― 少ないリードでもほぼ勝ち", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig1_wp_curves.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig2: calibration ----
bins = np.linspace(0, 1, 11)
te2 = te.assign(p=pte); te2["bin"] = pd.cut(te2["p"], bins)
cal = te2.groupby("bin").agg(pred=("p", "mean"), actual=("home_win", "mean"), n=("home_win", "size")).dropna()
fig, ax = plt.subplots(figsize=(7.4, 7.0))
ax.plot([0, 1], [0, 1], color=GREY, ls="--", lw=1.5, label="完全較正")
ax.plot(cal["pred"], cal["actual"], color=NAVY, marker="o", lw=2)
for _, r in cal.iterrows():
    ax.annotate(f"{int(r['n'])}", (r["pred"], r["actual"]), fontsize=7, xytext=(3, -8), textcoords="offset points", color="#666")
ax.set_xlabel("予測勝率"); ax.set_ylabel("実際の勝率"); ax.set_xlim(0, 1); ax.set_ylim(0, 1)
ax.legend(fontsize=9)
ax.set_title(f"② 較正プロット（検証セット）\nBrier={brier:.3f}, AUC={auc:.3f} ―― 予測は実際とよく一致", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig2_calibration.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig3: WP trajectories of biggest comebacks ----
fig, ax = plt.subplots(figsize=(10, 6.0))
cols = [RED, NAVY, GREEN]
for k, (_, r) in enumerate(cb.head(3).iterrows()):
    g = s[s["game_id"] == r["game_id"]].sort_values("sec_remaining", ascending=False)
    elapsed = (2880 - g["sec_remaining"]) / 60.0
    winner = r["home"] if r["home_win"] else r["away"]
    wp_win = g["wp_home"] if r["home_win"] else (1 - g["wp_home"])
    ax.plot(elapsed, wp_win, color=cols[k], lw=2,
            label=f"{winner} 勝利（最低勝率 {r['min_winner_wp']*100:.0f}%）: {r['home']} {r['home_pts']}-{r['away_pts']} {r['away']}")
ax.axhline(0.5, color="#ccc", lw=1, ls=":")
for x in [12, 24, 36]:
    ax.axvline(x, color="#eee", lw=1)
ax.set_xlabel("経過時間（分）"); ax.set_ylabel("最終的な勝者の勝利確率")
ax.set_ylim(0, 1); ax.set_xlim(0, 48)
ax.legend(fontsize=8, loc="lower right")
ax.set_title("③ 大逆転ゲームの勝利確率推移 ―― どん底からの生還\n"
             "勝者が試合中に一度は大きく劣勢に（低い勝率に）落ちた試合", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig3_comebacks.png"), dpi=150, bbox_inches="tight"); plt.close()

print(f"states {len(s):,} games {s['game_id'].nunique()} | Brier {brier:.3f} AUC {auc:.3f} acc {acc*100:.1f}%")
print("Biggest comeback min WP:", [(r["home"] + " vs " + r["away"], round(r["min_winner_wp"], 3)) for r in res["biggest_comebacks"][:3]])
print("Charts + results_wp.json written.")
