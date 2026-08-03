# -*- coding: utf-8 -*-
"""
02_analyze.py — SIGNATURE PROJECT: forecasting next-season wOBA (regression to the mean).
Question: which hitters will rise/fall next year, and can we beat the naive "assume they repeat"?
Method: build N->N+1 player-season pairs; TEMPORAL train/test (train on older seasons, test on a
held-out season pair); compare a naive persistence baseline, an xwOBA baseline, Ridge, and Gradient
Boosting; quantify with RMSE/MAE/R2 + prediction intervals; then flag 2026 buy-low / sell-high.
Outputs fig/*.png + data/results_forecast.json.
"""
import os, json
import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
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
MIN_PA = 250
FEATURES = ["est_woba", "woba", "est_woba_minus_woba_diff", "est_slg", "est_ba",
            "brl_percent", "avg_hit_speed", "ev95percent", "anglesweetspotpercent"]


def name(s):
    s = str(s)
    return f"{s.split(',')[1].strip()} {s.split(',')[0].strip()}" if "," in s else s


def last(s):
    return str(s).split(",")[0].strip()


df = pd.read_csv(os.path.join(DATA, "hitter_seasons.csv"))
df = df[df["pa"] >= MIN_PA].copy()

# build consecutive-season pairs: features from year N, target woba from year N+1
nxt = df[["player_id", "year", "woba"]].rename(columns={"year": "yprev", "woba": "woba_next"})
nxt["yprev"] = nxt["yprev"] - 1
pairs = df.merge(nxt, left_on=["player_id", "year"], right_on=["player_id", "yprev"], how="inner")
pairs = pairs.dropna(subset=FEATURES + ["woba_next"])
pairs["name"] = pairs["last_name, first_name"].apply(name)
pairs["last"] = pairs["last_name, first_name"].apply(last)

train = pairs[pairs["year"] <= 2023]     # targets 2022,2023,2024
test = pairs[pairs["year"] == 2024]      # target 2025 (held-out)
live = pairs[pairs["year"] == 2025]      # target 2026 (in-progress; for application + partial check)

Xtr, ytr = train[FEATURES].values, train["woba_next"].values
Xte, yte = test[FEATURES].values, test["woba_next"].values

# ---- models ----
ridge = make_pipeline(StandardScaler(), Ridge(alpha=3.0)).fit(Xtr, ytr)
gbm = GradientBoostingRegressor(n_estimators=300, max_depth=3, learning_rate=0.03,
                                subsample=0.8, random_state=42).fit(Xtr, ytr)

def scores(y, p):
    return {"rmse": float(np.sqrt(mean_squared_error(y, p))), "mae": float(mean_absolute_error(y, p)),
            "r2": float(r2_score(y, p))}

preds_test = {
    "ナイーブ(今季wOBA)": test["woba"].values,        # persistence
    "xwOBA基準": test["est_woba"].values,             # skill baseline
    "Ridge回帰": ridge.predict(Xte),
    "勾配ブースティング": gbm.predict(Xte),
}
model_scores = {k: scores(yte, v) for k, v in preds_test.items()}
best_name = min(model_scores, key=lambda k: model_scores[k]["rmse"])
best_model = ridge if best_name == "Ridge回帰" else gbm
best_pred_test = preds_test[best_name]
resid = yte - best_pred_test
pi80 = float(np.percentile(np.abs(resid), 80))   # 80% prediction interval half-width

# ---- stickiness: which signal repeats year to year (regression-to-mean core) ----
stick = {}
for col, lab in [("woba", "wOBA(結果)"), ("est_woba", "xwOBA(実力)"),
                 ("brl_percent", "バレル%"), ("ev95percent", "ハードヒット%")]:
    a = pairs[col].values
    nx = df[["player_id", "year", col]].rename(columns={"year": "yp", col: col + "_n"})
    nx["yp"] -= 1
    mrg = df.merge(nx, left_on=["player_id", "year"], right_on=["player_id", "yp"], how="inner").dropna(subset=[col, col + "_n"])
    stick[lab] = round(float(np.corrcoef(mrg[col], mrg[col + "_n"])[0, 1]), 3)

# ---- feature importance (GBM) ----
imp = sorted(zip(FEATURES, gbm.feature_importances_), key=lambda x: -x[1])

# ---- 2026 application: predict from 2025, flag buy-low / sell-high ----
Xliv = live[FEATURES].values
live = live.copy()
live["pred_next"] = best_model.predict(Xliv)
live["delta"] = live["pred_next"] - live["woba"]        # +: model expects rise (2025 unlucky)
live_val = live.dropna(subset=["woba_next"])            # 2026-to-date actual (partial)
buy = live.sort_values("delta", ascending=False).head(8)
sell = live.sort_values("delta").head(8)

res = {
    "min_pa": MIN_PA, "n_pairs": int(len(pairs)), "n_train": int(len(train)), "n_test": int(len(test)),
    "test_pair": "2024→2025",
    "model_scores": {k: {kk: round(vv, 4) for kk, vv in v.items()} for k, v in model_scores.items()},
    "best_model": best_name, "pi80": round(pi80, 3),
    "stickiness": stick,
    "importance": [{"feat": f, "imp": round(float(i), 3)} for f, i in imp],
    "buy_low": buy[["name", "woba", "est_woba", "pred_next", "delta"]].round(3).to_dict("records"),
    "sell_high": sell[["name", "woba", "est_woba", "pred_next", "delta"]].round(3).to_dict("records"),
    "naive_rmse": round(model_scores["ナイーブ(今季wOBA)"]["rmse"], 4),
    "best_rmse": round(model_scores[best_name]["rmse"], 4),
}
res["improve_pct"] = round(100 * (res["naive_rmse"] - res["best_rmse"]) / res["naive_rmse"], 1)
with open(os.path.join(DATA, "results_forecast.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2, default=str)

# ---- fig1: model comparison (RMSE lower=better, R2) ----
fig, ax = plt.subplots(1, 2, figsize=(11, 4.6))
names = list(model_scores.keys())
rmses = [model_scores[n]["rmse"] * 1000 for n in names]   # x1000 wOBA points
r2s = [model_scores[n]["r2"] for n in names]
cols = [GREEN if n == best_name else (GREY if "ナイーブ" in n else BLUE) for n in names]
ax[0].bar(range(len(names)), rmses, color=cols)
for i, v in enumerate(rmses):
    ax[0].text(i, v + 0.2, f"{v:.1f}", ha="center", fontsize=9, fontweight="bold")
ax[0].set_xticks(range(len(names))); ax[0].set_xticklabels(names, fontsize=8.5, rotation=12)
ax[0].set_ylabel("RMSE（wOBAポイント ×1000, 低いほど良い）"); ax[0].set_title("予測誤差 (2024→2025 検証)", fontsize=11)
ax[0].set_ylim(0, max(rmses) * 1.18)
ax[1].bar(range(len(names)), r2s, color=cols)
for i, v in enumerate(r2s):
    ax[1].text(i, v + 0.005, f"{v:.2f}", ha="center", fontsize=9, fontweight="bold")
ax[1].set_xticks(range(len(names))); ax[1].set_xticklabels(names, fontsize=8.5, rotation=12)
ax[1].set_ylabel("R²（高いほど良い）"); ax[1].set_title("説明力 R²", fontsize=11)
fig.suptitle("① モデル比較：来季wOBA予測 ―― モデルは『今季をそのまま』より優れるか", fontsize=12.5, y=1.02)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig1_model_compare.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig2: predicted vs actual (held-out) + prediction interval ----
fig, ax = plt.subplots(figsize=(8.6, 7.2))
lo, hi = 0.240, 0.440
ax.plot([lo, hi], [lo, hi], color=GREY, lw=1.6, ls="--", label="完全予測（対角線）")
ax.fill_between([lo, hi], [lo - pi80, hi - pi80], [lo + pi80, hi + pi80], color=GREEN, alpha=0.10,
                label=f"80%予測区間 (±{pi80:.3f})")
ax.scatter(best_pred_test, yte, s=34, color=NAVY, alpha=0.55, edgecolor="white", lw=0.4, zorder=3)
ax.set_xlabel(f"予測 来季wOBA（{best_name}）"); ax.set_ylabel("実際の来季wOBA (2025)")
ax.set_xlim(lo, hi); ax.set_ylim(lo, hi)
ax.legend(loc="upper left", fontsize=9)
ax.set_title(f"② 予測 vs 実際（2024→2025 検証, n={len(test)}）\n"
             f"R²={model_scores[best_name]['r2']:.2f}, RMSE={model_scores[best_name]['rmse']*1000:.0f}pt "
             f"(ナイーブ比 {res['improve_pct']:+.0f}%誤差)", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig2_pred_vs_actual.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig3: stickiness (why xwOBA > wOBA for prediction) ----
fig, ax = plt.subplots(figsize=(8.8, 4.8))
labs = list(stick.keys()); vals = list(stick.values())
cols3 = [RED if "結果" in l else GREEN if "実力" in l else GOLD for l in labs]
ax.bar(range(len(labs)), vals, color=cols3)
for i, v in enumerate(vals):
    ax.text(i, v + 0.01, f"{v:.2f}", ha="center", fontsize=10, fontweight="bold")
ax.set_xticks(range(len(labs))); ax.set_xticklabels(labs, fontsize=10)
ax.set_ylabel("翌年との相関（再現性, 高いほど安定）"); ax.set_ylim(0, 1)
ax.set_title("③ なぜ xwOBA で予測するのか：シグナルの再現性\n"
             "打球の質(バレル/ハードヒット)と xwOBA は安定、wOBA(結果)は運を含み不安定", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig3_stickiness.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig4: 2026 buy-low / sell-high ----
sel = pd.concat([buy.head(8), sell.head(8)]).drop_duplicates("player_id").sort_values("delta")
fig, ax = plt.subplots(figsize=(9.6, 7.4))
cols4 = [GREEN if d > 0 else RED for d in sel["delta"]]
ax.barh(range(len(sel)), sel["delta"] * 1000, color=cols4)
for i, (d, w, p) in enumerate(zip(sel["delta"], sel["woba"], sel["pred_next"])):
    off = 1.0 if d > 0 else -1.0
    ax.text(d * 1000 + off, i, f"{d*1000:+.0f}pt ({w:.3f}→予{p:.3f})",
            va="center", ha="left" if d > 0 else "right", fontsize=7.8)
ax.axvline(0, color="#333", lw=0.9)
ax.set_yticks(range(len(sel))); ax.set_yticklabels(sel["last"], fontsize=8.6)
ax.set_xlabel("モデル予測 − 2025実績 wOBA（×1000）")
mx = max(abs(sel["delta"].min()), abs(sel["delta"].max())) * 1000
ax.set_xlim(-mx * 1.6, mx * 1.6)
ax.set_title("④ 2026 の狙い目：買い時(過小評価/不運) vs 売り時(過大評価/幸運)\n"
             "緑=モデルは上昇を予想（2025は不運）／赤=下落を予想（2025は幸運）", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig4_buy_sell.png"), dpi=150, bbox_inches="tight"); plt.close()

print(f"pairs {len(pairs)} | train {len(train)} | test {len(test)} | live {len(live)}")
print("Model RMSE (x1000):", {k: round(v['rmse']*1000, 1) for k, v in model_scores.items()})
print("Best:", best_name, "| improve vs naive:", res["improve_pct"], "%")
print("Stickiness:", stick)
print("Top importance:", [f"{f}:{i:.2f}" for f, i in imp[:4]])
print("Buy-low:", [f"{r['name']} {r['delta']*1000:+.0f}" for r in res["buy_low"][:4]])
print("Charts + results_forecast.json written.")
