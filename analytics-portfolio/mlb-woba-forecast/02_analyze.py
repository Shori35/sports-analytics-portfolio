# -*- coding: utf-8 -*-
"""
02_analyze.py — SIGNATURE PROJECT (v2, strengthened): forecasting next-season wOBA.
Question: which hitters will rise/fall next year, and can we beat the naive "assume they repeat"?

v2 upgrades over the first version (addressing a professional review):
  (A) AGE + aging curve — a known-strong predictor of next-year change that v1 omitted. We add age
      (and age^2) as features and show the aging curve directly.
  (B) WALK-FORWARD cross-validation — instead of a single 2024->2025 holdout, we evaluate on 3
      successive held-out target years (2023, 2024, 2025), each trained only on earlier data. Averages
      are far more trustworthy than one lucky/unlucky year.
  (C) PA-WEIGHTED training + SURVIVORSHIP — the target next-season wOBA is noisier for low-PA seasons,
      so we weight training by next-season PA; and we quantify the survivorship bias from requiring
      >=250 PA in both seasons (who drops out, and are they systematically worse?).
  (D) PREDICTION-INTERVAL filter on buy/sell — flag which calls actually exceed the model's own 80% PI
      (i.e. are outside the noise band) instead of presenting every delta as actionable.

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
FEATURES_BASE = ["est_woba", "woba", "est_woba_minus_woba_diff", "est_slg", "est_ba",
                 "brl_percent", "avg_hit_speed", "ev95percent", "anglesweetspotpercent"]
FEATURES = FEATURES_BASE + ["age"]     # (A) age (linear); the aging curve is shown descriptively in fig5


def name(s):
    s = str(s)
    return f"{s.split(',')[1].strip()} {s.split(',')[0].strip()}" if "," in s else s


def last(s):
    return str(s).split(",")[0].strip()


df = pd.read_csv(os.path.join(DATA, "hitter_seasons.csv"))
df = df[df["pa"] >= MIN_PA].copy()

# build consecutive-season pairs: features from year N, target woba (+PA, for weighting) from year N+1
nxt = df[["player_id", "year", "woba", "pa"]].rename(columns={"year": "yprev", "woba": "woba_next", "pa": "pa_next"})
nxt["yprev"] = nxt["yprev"] - 1
pairs = df.merge(nxt, left_on=["player_id", "year"], right_on=["player_id", "yprev"], how="inner")
pairs = pairs.dropna(subset=FEATURES + ["woba_next", "pa_next"])
pairs["name"] = pairs["last_name, first_name"].apply(name)
pairs["last"] = pairs["last_name, first_name"].apply(last)


def scores(y, p):
    return {"rmse": float(np.sqrt(mean_squared_error(y, p))), "mae": float(mean_absolute_error(y, p)),
            "r2": float(r2_score(y, p))}


def fit_models(train, feats):
    """PA-weighted (train-only) Ridge + GBM on given features. Returns fitted (ridge, gbm)."""
    Xtr, ytr, wtr = train[feats].values, train["woba_next"].values, train["pa_next"].values
    ridge = make_pipeline(StandardScaler(), Ridge(alpha=3.0)).fit(Xtr, ytr, ridge__sample_weight=wtr)
    gbm = GradientBoostingRegressor(n_estimators=300, max_depth=3, learning_rate=0.03,
                                    subsample=0.8, random_state=42).fit(Xtr, ytr, sample_weight=wtr)
    return ridge, gbm


# ---- (B) WALK-FORWARD CV: test target years 2023, 2024, 2025 (train only on earlier pairs) ----
MODELS = ["ナイーブ(今季wOBA)", "xwOBA基準", "Ridge回帰", "勾配ブースティング"]
fold_targets = [2023, 2024, 2025]
fold_rows = []             # per (fold, model) rmse/mae/r2
ridge_base_rmse, ridge_age_rmse = [], []   # age ablation (Ridge without vs with age)
resid_pool = []            # residuals of best-family (Ridge, age) across folds -> PI
showcase = None            # keep the 2024->2025 fold for the pred-vs-actual figure

for T in fold_targets:
    tr = pairs[pairs["year"] <= T - 2]
    te = pairs[pairs["year"] == T - 1]
    if len(tr) < 50 or len(te) < 20:
        continue
    ridge, gbm = fit_models(tr, FEATURES)
    ridge_b, _ = fit_models(tr, FEATURES_BASE)
    yte = te["woba_next"].values
    preds = {"ナイーブ(今季wOBA)": te["woba"].values, "xwOBA基準": te["est_woba"].values,
             "Ridge回帰": ridge.predict(te[FEATURES].values),
             "勾配ブースティング": gbm.predict(te[FEATURES].values)}
    for mname, p in preds.items():
        s = scores(yte, p); s.update({"fold": T, "model": mname}); fold_rows.append(s)
    ridge_base_rmse.append(np.sqrt(mean_squared_error(yte, ridge_b.predict(te[FEATURES_BASE].values))))
    ridge_age_rmse.append(np.sqrt(mean_squared_error(yte, preds["Ridge回帰"])))
    resid_pool.append(yte - preds["Ridge回帰"])
    if T == 2025:
        showcase = {"test": te.copy(), "pred": preds["Ridge回帰"], "y": yte}

fold_df = pd.DataFrame(fold_rows)
mean_scores = {m: {k: float(fold_df[fold_df["model"] == m][k].mean()) for k in ["rmse", "mae", "r2"]}
               for m in MODELS}
best_name = min(mean_scores, key=lambda k: mean_scores[k]["rmse"])
naive_rmse = mean_scores["ナイーブ(今季wOBA)"]["rmse"]; best_rmse = mean_scores[best_name]["rmse"]
improve_pct = 100 * (naive_rmse - best_rmse) / naive_rmse
resid_all = np.concatenate(resid_pool)
pi80 = float(np.percentile(np.abs(resid_all), 80))
age_gain_pct = 100 * (np.mean(ridge_base_rmse) - np.mean(ridge_age_rmse)) / np.mean(ridge_base_rmse)

# ---- stickiness: which signal repeats year to year (regression-to-mean core) ----
stick = {}
for col, lab in [("woba", "wOBA(結果)"), ("est_woba", "xwOBA(実力)"),
                 ("brl_percent", "バレル%"), ("ev95percent", "ハードヒット%")]:
    nx = df[["player_id", "year", col]].rename(columns={"year": "yp", col: col + "_n"})
    nx["yp"] -= 1
    mrg = df.merge(nx, left_on=["player_id", "year"], right_on=["player_id", "yp"], how="inner").dropna(subset=[col, col + "_n"])
    stick[lab] = round(float(np.corrcoef(mrg[col], mrg[col + "_n"])[0, 1]), 3)

# ---- (C) SURVIVORSHIP bias: 2024 hitters >=250 PA — who retains a 2025 >=250 PA season? ----
elig = df[(df["year"] == 2024)].copy()                      # already >=250 PA (df filtered)
retained_ids = set(pairs[pairs["year"] == 2024]["player_id"])
elig["retained"] = elig["player_id"].isin(retained_ids)
n_elig = int(len(elig)); n_ret = int(elig["retained"].sum()); n_drop = n_elig - n_ret
woba_ret = float(elig[elig["retained"]]["woba"].mean())
woba_drop = float(elig[~elig["retained"]]["woba"].mean())

# ---- final model on ALL complete pairs (target <=2025) for feature importance + 2026 application ----
full_train = pairs[pairs["year"] <= 2024]                   # complete pairs (target 2022..2025)
ridge_full, gbm_full = fit_models(full_train, FEATURES)
best_model = ridge_full if best_name == "Ridge回帰" else gbm_full
imp = sorted(zip(FEATURES, gbm_full.feature_importances_), key=lambda x: -x[1])

# aging curve: mean (woba_next - woba) by age bucket
pairs["dw"] = pairs["woba_next"] - pairs["woba"]
age_bins = [(20, 23), (24, 26), (27, 29), (30, 32), (33, 40)]
aging = []
for lo, hi in age_bins:
    seg = pairs[(pairs["age"] >= lo) & (pairs["age"] <= hi)]
    if len(seg):
        aging.append({"lab": f"{lo}-{hi}", "dw": float(seg["dw"].mean()), "n": int(len(seg))})

# ---- 2026 application: predict from 2025, flag buy-low / sell-high (with PI filter) ----
live = pairs[pairs["year"] == 2025].copy()
live["pred_next"] = best_model.predict(live[FEATURES].values)
live["delta"] = live["pred_next"] - live["woba"]
live["confident"] = live["delta"].abs() > pi80              # (D) outside the 80% noise band?
buy = live.sort_values("delta", ascending=False).head(8)
sell = live.sort_values("delta").head(8)

res = {
    "min_pa": MIN_PA, "n_pairs": int(len(pairs)), "features": FEATURES,
    "cv": "walk-forward (targets 2023,2024,2025)", "fold_targets": fold_targets,
    "model_scores": {k: {kk: round(vv, 4) for kk, vv in v.items()} for k, v in mean_scores.items()},
    "fold_detail": [{"fold": int(r["fold"]), "model": r["model"], "rmse": round(r["rmse"], 4)} for r in fold_rows],
    "best_model": best_name, "pi80": round(pi80, 3),
    "naive_rmse": round(naive_rmse, 4), "best_rmse": round(best_rmse, 4), "improve_pct": round(improve_pct, 1),
    "age_gain_pct": round(float(age_gain_pct), 1),
    "stickiness": stick,
    "importance": [{"feat": f, "imp": round(float(i), 3)} for f, i in imp],
    "aging": aging,
    "survivorship": {"year": 2024, "n_eligible": n_elig, "n_retained": n_ret, "n_dropped": n_drop,
                     "drop_rate": round(n_drop / n_elig, 3),
                     "woba_retained": round(woba_ret, 3), "woba_dropped": round(woba_drop, 3)},
    "buy_low": buy[["name", "woba", "est_woba", "pred_next", "delta", "confident"]].round(3).to_dict("records"),
    "sell_high": sell[["name", "woba", "est_woba", "pred_next", "delta", "confident"]].round(3).to_dict("records"),
}
with open(os.path.join(DATA, "results_forecast.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2, default=str)

# ================= CHARTS =================
# fig1: walk-forward model comparison (mean RMSE with per-fold spread) + R2
fig, ax = plt.subplots(1, 2, figsize=(11, 4.7))
names = MODELS
rmses = [mean_scores[n]["rmse"] * 1000 for n in names]
rmse_err = [fold_df[fold_df["model"] == n]["rmse"].std(ddof=0) * 1000 for n in names]
r2s = [mean_scores[n]["r2"] for n in names]
cols = [GREEN if n == best_name else (GREY if "ナイーブ" in n else BLUE) for n in names]
ax[0].bar(range(len(names)), rmses, yerr=rmse_err, color=cols, capsize=4,
          error_kw=dict(ecolor="#555", lw=1.2))
for i, v in enumerate(rmses):
    ax[0].text(i, v + max(rmse_err) + 0.2, f"{v:.1f}", ha="center", fontsize=9, fontweight="bold")
ax[0].set_xticks(range(len(names))); ax[0].set_xticklabels(names, fontsize=8.5, rotation=12)
ax[0].set_ylabel("RMSE（wOBAポイント ×1000, 低いほど良い）")
ax[0].set_title("予測誤差 — walk-forward CV 平均（3年）", fontsize=11)
ax[0].set_ylim(0, max(rmses) * 1.20)
ax[1].bar(range(len(names)), r2s, color=cols)
for i, v in enumerate(r2s):
    ax[1].text(i, v + 0.005, f"{v:.2f}", ha="center", fontsize=9, fontweight="bold")
ax[1].set_xticks(range(len(names))); ax[1].set_xticklabels(names, fontsize=8.5, rotation=12)
ax[1].set_ylabel("R²（高いほど良い）"); ax[1].set_title("説明力 R²（3年平均）", fontsize=11)
fig.suptitle(f"① モデル比較（walk-forward）：来季wOBA予測 ―― ナイーブ比 誤差 {improve_pct:+.0f}%", fontsize=12.5, y=1.02)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig1_model_compare.png"), dpi=150, bbox_inches="tight"); plt.close()

# fig2: predicted vs actual (showcase 2024->2025 fold) + prediction interval
sc_pred, sc_y, sc_n = showcase["pred"], showcase["y"], len(showcase["y"])
sc_r2 = r2_score(sc_y, sc_pred); sc_rmse = np.sqrt(mean_squared_error(sc_y, sc_pred))
fig, ax = plt.subplots(figsize=(8.6, 7.2))
lo, hi = 0.240, 0.440
ax.plot([lo, hi], [lo, hi], color=GREY, lw=1.6, ls="--", label="完全予測（対角線）")
ax.fill_between([lo, hi], [lo - pi80, hi - pi80], [lo + pi80, hi + pi80], color=GREEN, alpha=0.10,
                label=f"80%予測区間 (±{pi80:.3f})")
ax.scatter(sc_pred, sc_y, s=34, color=NAVY, alpha=0.55, edgecolor="white", lw=0.4, zorder=3)
ax.set_xlabel(f"予測 来季wOBA（{best_name}, PA重み付き）"); ax.set_ylabel("実際の来季wOBA (2025)")
ax.set_xlim(lo, hi); ax.set_ylim(lo, hi)
ax.legend(loc="upper left", fontsize=9)
ax.set_title(f"② 予測 vs 実際（ホールドアウト 2024→2025, n={sc_n}）\n"
             f"R²={sc_r2:.2f}, RMSE={sc_rmse*1000:.0f}pt", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig2_pred_vs_actual.png"), dpi=150, bbox_inches="tight"); plt.close()

# fig3: stickiness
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

# fig4: 2026 buy-low / sell-high with PI filter (solid = outside noise band, hatched = within)
sel = pd.concat([buy.head(8), sell.head(8)]).drop_duplicates("player_id").sort_values("delta")
fig, ax = plt.subplots(figsize=(9.8, 7.6))
for i, (_, r) in enumerate(sel.iterrows()):
    d = r["delta"]; conf = r["confident"]
    base = GREEN if d > 0 else RED
    ax.barh(i, d * 1000, color=base, alpha=1.0 if conf else 0.34,
            hatch="" if conf else "///", edgecolor=base, lw=1.0)
    off = 1.0 if d > 0 else -1.0
    tag = "" if conf else " (区間内)"
    ax.text(d * 1000 + off, i, f"{d*1000:+.0f}pt ({r['woba']:.3f}→予{r['pred_next']:.3f}){tag}",
            va="center", ha="left" if d > 0 else "right", fontsize=7.6)
ax.axvspan(-pi80 * 1000, pi80 * 1000, color=GREY, alpha=0.12, zorder=0)
ax.axvline(0, color="#333", lw=0.9)
ax.set_yticks(range(len(sel))); ax.set_yticklabels(sel["last"], fontsize=8.6)
ax.set_xlabel("モデル予測 − 2025実績 wOBA（×1000）")
mx = max(abs(sel["delta"].min()), abs(sel["delta"].max())) * 1000
ax.set_xlim(-mx * 1.7, mx * 1.7)
ax.set_title("④ 2026 の狙い目：買い時(不運/過小) vs 売り時(幸運/過大)\n"
             f"濃色＝80%予測区間(±{pi80*1000:.0f}pt, 灰帯)を超える『確信度の高い』予想／薄色＝区間内(ノイズ級)", fontsize=11)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig4_buy_sell.png"), dpi=150, bbox_inches="tight"); plt.close()

# fig5 (NEW): aging curve — mean next-year wOBA change by age
fig, ax = plt.subplots(figsize=(9.0, 4.8))
albs = [a["lab"] for a in aging]; adw = [a["dw"] * 1000 for a in aging]; ans = [a["n"] for a in aging]
colsA = [GREEN if v > 0 else RED for v in adw]
ax.bar(range(len(albs)), adw, color=colsA)
for i, (v, nseg) in enumerate(zip(adw, ans)):
    ax.text(i, v + (0.6 if v >= 0 else -0.6), f"{v:+.1f}pt\n(n={nseg})", ha="center",
            va="bottom" if v >= 0 else "top", fontsize=8.6)
ax.axhline(0, color="#333", lw=0.9)
ax.set_xticks(range(len(albs))); ax.set_xticklabels(albs, fontsize=10)
ax.set_xlabel("年齢帯"); ax.set_ylabel("翌年 wOBA 変化の平均（×1000）")
pad = max(abs(min(adw)), abs(max(adw))) * 0.35
ax.set_ylim(min(adw) - pad - 1, max(adw) + pad + 1)
ax.set_title("⑤ エイジングカーブ：若手は上昇・ベテランは下降（母集団では明確）\n"
             f"ただし個人予測への上乗せはほぼ0（誤差 {age_gain_pct:+.1f}%）＝打球の質/xwOBAが年齢を既に内包", fontsize=11)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig5_aging.png"), dpi=150, bbox_inches="tight"); plt.close()

print(f"pairs {len(pairs)} | features {len(FEATURES)} (incl age)")
print("Walk-forward mean RMSE (x1000):", {k: round(v['rmse']*1000, 1) for k, v in mean_scores.items()})
print(f"Best: {best_name} | improve vs naive: {improve_pct:.1f}% | age gain (Ridge): {age_gain_pct:+.1f}% | PI80 ±{pi80:.3f}")
print("Per-fold RMSE (x1000):")
for T in fold_targets:
    row = {r['model'].split('(')[0][:6]: round(r['rmse']*1000, 1) for r in fold_rows if r['fold'] == T}
    print(f"  target {T}: {row}")
print("Stickiness:", stick)
print("Aging (dw x1000):", {a['lab']: round(a['dw']*1000, 1) for a in aging})
print(f"Survivorship 2024: {n_drop}/{n_elig} dropped ({n_drop/n_elig*100:.0f}%) | woba retained {woba_ret:.3f} vs dropped {woba_drop:.3f}")
print("Top importance:", [f"{f}:{i:.2f}" for f, i in imp[:5]])
print("Buy-low:", [f"{r['name']} {r['delta']*1000:+.0f}{'*' if r['confident'] else ''}" for r in res["buy_low"][:5]])
print("Sell-high:", [f"{r['name']} {r['delta']*1000:+.0f}{'*' if r['confident'] else ''}" for r in res["sell_high"][:5]])
print("Charts + results_forecast.json written.")
