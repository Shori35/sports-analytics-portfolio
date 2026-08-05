# -*- coding: utf-8 -*-
"""
02_analyze.py — QB efficiency: EPA/dropback (value) vs CPOE (accuracy over expected).
Aggregates qualifying QBs, builds the value×accuracy quadrant map, rankings, and the
regression that shows how much of a QB's value is explained by accuracy.
Outputs fig/*.png + data/results_nfl.json.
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
NAVY = "#013369"; RED = "#D50A0A"; GOLD = "#c8a415"; GREY = "#9aa5b1"; GREEN = "#2a9d8f"
MIN_DB = 250

d = pd.read_csv(os.path.join(DATA, "nfl_2025_dropbacks.csv"))
# team = most-used team per QB (handles mid-season trades)
team = d.groupby("passer_player_id")["posteam"].agg(lambda s: s.value_counts().index[0])
g = d.groupby("passer_player_id").agg(
    name=("passer_player_name", "first"),
    db=("epa", "size"),
    epa=("epa", "mean"),
    cpoe=("cpoe", "mean"),
    success=("success", "mean"),
    adot=("air_yards", "mean"),
    td=("pass_touchdown", "sum"),
    intc=("interception", "sum"),
    sacks=("sack", "sum"),
    comp=("complete_pass", "sum"),
    att=("pass_attempt", "sum"),
).join(team)
q = g[g["db"] >= MIN_DB].copy()
q["sack_rate"] = q["sacks"] / q["db"] * 100
q["td_rate"] = q["td"] / q["att"] * 100
q["int_rate"] = q["intc"] / q["att"] * 100
q = q.sort_values("epa", ascending=False).reset_index()

mean_epa = q["epa"].mean(); mean_cpoe = q["cpoe"].mean()
# regression: how much of EPA is explained by accuracy-over-expected (CPOE)?
lr = stats.linregress(q["cpoe"], q["epa"])
q["epa_pred"] = lr.intercept + lr.slope * q["cpoe"]
q["resid"] = q["epa"] - q["epa_pred"]   # + => more value than accuracy alone predicts


def quad(r):
    hi_e = r["epa"] >= mean_epa; hi_c = r["cpoe"] >= mean_cpoe
    if hi_e and hi_c:
        return "elite"        # accurate AND valuable
    if hi_e and not hi_c:
        return "beyond_acc"   # value beyond accuracy (deep/scheme/YAC/legs)
    if not hi_e and hi_c:
        return "accurate_ltd" # accurate but low value (checkdown)
    return "struggling"


q["quad"] = q.apply(quad, axis=1)
QC = {"elite": GREEN, "beyond_acc": NAVY, "accurate_ltd": GOLD, "struggling": RED}

# ---- (v2) BOOTSTRAP CI on EPA/db per QB (rankings are uncertain over a few hundred plays) ----
rng = np.random.default_rng(42); Bn = 4000
by_pid = {pid: grp for pid, grp in d.groupby("passer_player_id")}
epa_ci = {}
for pid in q["passer_player_id"]:
    arr = by_pid[pid]["epa"].values; n = len(arr)
    bs = np.array([arr[rng.integers(0, n, n)].mean() for _ in range(Bn)])
    epa_ci[pid] = (float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5)))
q["epa_lo"] = q["passer_player_id"].map(lambda p: epa_ci[p][0])
q["epa_hi"] = q["passer_player_id"].map(lambda p: epa_ci[p][1])

# ---- (v2) SPLIT-HALF reliability: which signal repeats within a season (skill vs noise)? ----
def split_half(metric):
    h1, h2 = [], []
    for pid, grp in d.groupby("passer_player_id"):
        if len(grp) < MIN_DB:
            continue
        v = grp[metric].dropna().values
        if len(v) < MIN_DB:
            continue
        h1.append(v[0::2].mean()); h2.append(v[1::2].mean())
    r = float(np.corrcoef(h1, h2)[0, 1])
    sb = 2 * r / (1 + r)                      # Spearman-Brown full-length correction
    return {"r_half": round(r, 3), "reliability": round(sb, 3), "n": len(h1)}


reliab = {m: split_half(col) for m, col in [("EPA/db", "epa"), ("CPOE", "cpoe"), ("success", "success")]}

res = {
    "season": 2025, "min_db": MIN_DB, "n_qual": int(len(q)),
    "mean_epa": round(mean_epa, 3), "mean_cpoe": round(mean_cpoe, 2),
    "corr_epa_cpoe": round(float(np.corrcoef(q["cpoe"], q["epa"])[0, 1]), 2),
    "r2": round(lr.rvalue ** 2, 2),
    "reliability": reliab,
    "top": q.head(10)[["name", "posteam", "db", "epa", "cpoe", "success", "td", "intc"]].round(3).to_dict("records"),
    "bottom": q.tail(6)[["name", "posteam", "db", "epa", "cpoe", "success", "td", "intc"]].round(3).to_dict("records"),
    "beyond_acc": q[q["quad"] == "beyond_acc"].sort_values("resid", ascending=False)[["name", "posteam", "epa", "cpoe", "resid"]].round(3).to_dict("records"),
    "elite": q[q["quad"] == "elite"]["name"].tolist(),
}
with open(os.path.join(DATA, "results_nfl.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2, default=str)


def label(n):  # "P.Mahomes" -> "Mahomes"
    return n.split(".")[-1] if "." in str(n) else str(n)


# ---- fig1: value × accuracy quadrant map ----
fig, ax = plt.subplots(figsize=(10.2, 7.4))
ax.axvline(mean_epa, color=GREY, lw=1, ls="--"); ax.axhline(mean_cpoe, color=GREY, lw=1, ls="--")
for _, r in q.iterrows():
    ax.scatter(r["epa"], r["cpoe"], s=70, color=QC[r["quad"]], edgecolor="white", lw=0.6, zorder=3)
# label the notable ones (top/bottom EPA + extreme CPOE)
notable = set(q.head(12)["passer_player_id"]) | set(q.tail(5)["passer_player_id"]) | \
          set(q.nlargest(4, "cpoe")["passer_player_id"]) | set(q.nsmallest(3, "cpoe")["passer_player_id"])
for _, r in q.iterrows():
    if r["passer_player_id"] in notable:
        ax.annotate(label(r["name"]), (r["epa"], r["cpoe"]), fontsize=8.3,
                    xytext=(4, 3), textcoords="offset points", color="#222")
ax.set_xlabel("EPA／ドロップバック  →  1プレーの価値（高いほど良い）", fontsize=11)
ax.set_ylabel("CPOE（%）  →  期待を上回る正確性", fontsize=11)
xa, ya = ax.get_xlim(), ax.get_ylim()
ax.text(xa[1], ya[1], "エリート\n(正確 × 高価値)", ha="right", va="top", fontsize=9, color=GREEN, fontweight="bold")
ax.text(xa[1], ya[0], "正確性を超える価値\n(ディープ/スキーム/YAC)", ha="right", va="bottom", fontsize=9, color=NAVY, fontweight="bold")
ax.text(xa[0], ya[1], "正確だが\n低価値", ha="left", va="top", fontsize=9, color="#8a7200", fontweight="bold")
ax.text(xa[0], ya[0], "不振", ha="left", va="bottom", fontsize=9, color=RED, fontweight="bold")
ax.set_title(f"① QB 価値マップ：EPA/ドロップバック × CPOE（NFL 2025 レギュラーシーズン, {len(q)}名 ≥{MIN_DB}DB）\n"
             "破線＝リーグ平均。右上ほど『正確かつ効率的』", fontsize=12)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig1_quadrant.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig2: EPA/dropback ranking (top 15) with bootstrap 95% CI ----
top = q.head(15).iloc[::-1]
xerr = np.vstack([(top["epa"] - top["epa_lo"]).clip(lower=0).values,
                  (top["epa_hi"] - top["epa"]).clip(lower=0).values])
fig, ax = plt.subplots(figsize=(9.6, 6.4))
cols = [QC[qd] for qd in top["quad"]]
ax.barh(range(len(top)), top["epa"], color=cols, xerr=xerr, capsize=2.5,
        error_kw=dict(ecolor="#555", lw=1.0))
for i, e in enumerate(top["epa"]):
    ax.text(top["epa_hi"].iloc[i] + 0.006, i, f"{e:.3f}", va="center", fontsize=8.2)
ax.axvline(mean_epa, color=GREY, lw=1, ls="--")
ax.text(mean_epa, len(top) - 0.4, f" リーグ平均 {mean_epa:.3f}", fontsize=8, color="#555")
ax.set_yticks(range(len(top))); ax.set_yticklabels([f"{label(n)} ({t})" for n, t in zip(top["name"], top["posteam"])], fontsize=9)
ax.set_xlabel("EPA／ドロップバック（ひげ＝プレー再標本ブートストラップ95%CI）")
ax.set_title("② 効率ランキング上位15 ＋ 95%信頼区間\n"
             "区間が広く重なる ―― 1シーズンのEPA順位は誤差が大きく、細かい順位差は過信禁物", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig2_epa_rank.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig3: EPA ~ CPOE regression + residual highlight ----
fig, ax = plt.subplots(figsize=(9.8, 6.6))
xs = np.linspace(q["cpoe"].min() - 1, q["cpoe"].max() + 1, 50)
ax.plot(xs, lr.intercept + lr.slope * xs, color=GREY, lw=2, ls="--",
        label=f"回帰: EPA = {lr.slope:.3f}·CPOE + {lr.intercept:.3f}  (R²={lr.rvalue**2:.2f})")
ax.scatter(q["cpoe"], q["epa"], s=60, color=NAVY, alpha=0.5, edgecolor="white", lw=0.5, zorder=3)
# highlight biggest positive residuals (value beyond accuracy) and negative
hi = q.nlargest(3, "resid"); lo = q.nsmallest(3, "resid")
for _, r in pd.concat([hi, lo]).iterrows():
    c = GREEN if r["resid"] > 0 else RED
    ax.scatter(r["cpoe"], r["epa"], s=90, color=c, edgecolor="black", lw=0.7, zorder=4)
    ax.annotate(f"{label(r['name'])} ({r['resid']:+.2f})", (r["cpoe"], r["epa"]), fontsize=8.4,
                xytext=(5, 4), textcoords="offset points", color=c, fontweight="bold")
ax.set_xlabel("CPOE（%）＝期待を上回る正確性"); ax.set_ylabel("EPA／ドロップバック＝価値")
ax.legend(loc="upper left", fontsize=9)
ax.set_title(f"③ 正確性は価値をどれだけ説明するか（相関 r={res['corr_epa_cpoe']}, R²={res['r2']}）\n"
             "緑＝正確性以上に稼ぐQB（深投/スキーム/YAC/機動力）、赤＝正確性ほど価値が出ないQB", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig3_regression.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig4 (NEW): split-half reliability — which QB signal is repeatable within a season? ----
order = sorted(["EPA/db", "CPOE", "success"], key=lambda m: -reliab[m]["reliability"])
labs_jp = {"CPOE": "CPOE（正確性）", "EPA/db": "EPA/ドロップバック（価値）", "success": "成功率"}
vals = [reliab[m]["reliability"] for m in order]
colsr = [GREEN if v >= 0.7 else (GOLD if v >= 0.5 else RED) for v in vals]
fig, ax = plt.subplots(figsize=(8.8, 4.7))
ax.bar(range(len(order)), vals, color=colsr, width=0.6)
for i, m in enumerate(order):
    ax.text(i, vals[i] + 0.02, f"{vals[i]:.2f}\n(半分相関 {reliab[m]['r_half']:.2f})", ha="center", fontsize=9)
ax.axhline(0.7, color="#333", lw=1, ls="--")
ax.set_xticks(range(len(order))); ax.set_xticklabels([labs_jp[m] for m in order], fontsize=10)
ax.set_ylabel("スプリットハーフ信頼性（Spearman-Brown補正）"); ax.set_ylim(0, 1)
ax.set_title(f"④ どの指標が『実力』として再現的か（{reliab['EPA/db']['n']}名, 偶数/奇数プレー分割）\n"
             f"成功率が最も安定（{reliab['success']['reliability']:.2f}）。意外にも CPOE は"
             f"1シーズンでは不安定（{reliab['CPOE']['reliability']:.2f}）＝ランキングの誤差が大きい", fontsize=11)
for sp in ("top", "right"):
    ax.spines[sp].set_visible(False)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig4_reliability.png"), dpi=150, bbox_inches="tight"); plt.close()

print(f"Qualifiers: {len(q)} | mean EPA/db {mean_epa:.3f} | mean CPOE {mean_cpoe:.2f} | r(EPA,CPOE)={res['corr_epa_cpoe']} R2={res['r2']}")
print("Top5:", [f"{label(r['name'])} {r['epa']:.3f}/{r['cpoe']:.1f}" for r in res["top"][:5]])
print("SPLIT-HALF reliability:", {m: reliab[m] for m in order})
print("Charts (incl fig4) + results_nfl.json written.")
