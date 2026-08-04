# -*- coding: utf-8 -*-
"""
02_analyze.py — forecasting MLB league trends (2000-2025) with ARIMA.
Track strikeout / walk / home-run rates per plate appearance (the "three true outcomes" era) and
batting average, then fit an ARIMA to the strikeout rate and forecast 2026-2028 with confidence
intervals. Outputs fig/*.png + data/results_ts.json.
"""
import os, json, warnings
warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd
from statsmodels.tsa.arima.model import ARIMA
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

d = pd.read_csv(os.path.join(DATA, "league_trends.csv")).sort_values("season").reset_index(drop=True)
d["k_rate"] = d["strikeOuts"] / d["plateAppearances"] * 100
d["bb_rate"] = d["baseOnBalls"] / d["plateAppearances"] * 100
d["hr_rate"] = d["homeRuns"] / d["plateAppearances"] * 100
d["ba"] = d["hits"] / d["atBats"]
d["tto"] = (d["strikeOuts"] + d["baseOnBalls"] + d["homeRuns"]) / d["plateAppearances"] * 100

y = d["k_rate"].values
# pick ARIMA order by AIC among a few candidates (short annual series)
best = None
for order in [(0, 1, 1), (1, 1, 0), (1, 1, 1), (2, 1, 1), (1, 1, 2)]:
    try:
        m = ARIMA(y, order=order).fit()
        if best is None or m.aic < best[1]:
            best = (order, m.aic, m)
    except Exception:
        continue
order, aic, model = best
H = 3
fc = model.get_forecast(steps=H)
fmean = fc.predicted_mean; ci = fc.conf_int(alpha=0.05)
fyears = list(range(int(d["season"].max()) + 1, int(d["season"].max()) + 1 + H))

res = {
    "seasons": [int(d["season"].min()), int(d["season"].max())],
    "arima_order": list(order), "aic": round(float(aic), 1),
    "k_rate_2000": round(float(d["k_rate"].iloc[0]), 1), "k_rate_2025": round(float(d["k_rate"].iloc[-1]), 1),
    "k_rate_peak": round(float(d["k_rate"].max()), 1), "k_rate_peak_year": int(d.loc[d["k_rate"].idxmax(), "season"]),
    "forecast": [{"year": y_, "k_rate": round(float(m_), 1), "lo": round(float(l_), 1), "hi": round(float(h_), 1)}
                 for y_, m_, l_, h_ in zip(fyears, fmean, ci[:, 0], ci[:, 1])],
    "hr_rate_2000": round(float(d["hr_rate"].iloc[0]), 2), "hr_rate_2025": round(float(d["hr_rate"].iloc[-1]), 2),
    "ba_2000": round(float(d["ba"].iloc[0]), 3), "ba_2025": round(float(d["ba"].iloc[-1]), 3),
}
with open(os.path.join(DATA, "results_ts.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2, default=str)

# ---- fig1: K rate + ARIMA forecast ----
fig, ax = plt.subplots(figsize=(9.8, 5.8))
ax.plot(d["season"], d["k_rate"], color=NAVY, lw=2.4, marker="o", ms=4, label="実績 三振率")
ax.plot(fyears, fmean, color=RED, lw=2.4, marker="s", ms=5, ls="--", label="ARIMA予測")
ax.fill_between(fyears, ci[:, 0], ci[:, 1], color=RED, alpha=0.15, label="95%予測区間")
ax.axvline(2025.5, color=GREY, lw=1, ls=":")
ax.set_xlabel("シーズン"); ax.set_ylabel("三振率（打席あたり %）")
ax.legend(fontsize=9, loc="upper left")
ax.set_title(f"① 三振率の推移と予測（{res['seasons'][0]}-{res['seasons'][1]} + ARIMA{tuple(order)}）\n"
             f"2000 {res['k_rate_2000']}% → ピーク {res['k_rate_peak']}%({res['k_rate_peak_year']}) → 2025 {res['k_rate_2025']}%（頭打ち）", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig1_k_forecast.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig2: multi-metric normalized (2000=100) ----
fig, ax = plt.subplots(figsize=(9.8, 5.8))
for col, lab, c in [("k_rate", "三振率", NAVY), ("hr_rate", "本塁打率", RED),
                    ("bb_rate", "四球率", GREEN), ("ba", "打率", GOLD)]:
    idx = d[col] / d[col].iloc[0] * 100
    ax.plot(d["season"], idx, color=c, lw=2.2, marker="o", ms=3, label=lab)
ax.axhline(100, color=GREY, lw=1, ls="--")
ax.set_xlabel("シーズン"); ax.set_ylabel("2000年=100 とした指数")
ax.legend(fontsize=9)
ax.set_title("② 野球はどう変わったか（2000年比）\n"
             "三振・本塁打は大幅増、打率は低下 ―― 『三つの真の結果(TTO)』時代", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig2_multi_trend.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig3: three-true-outcomes share ----
fig, ax = plt.subplots(figsize=(9.6, 5.6))
ax.fill_between(d["season"], 0, d["tto"], color=BLUE, alpha=0.25)
ax.plot(d["season"], d["tto"], color=BLUE, lw=2.6, marker="o", ms=4)
for yr in [2000, 2025]:
    v = d[d["season"] == yr]["tto"].iloc[0]
    ax.annotate(f"{v:.0f}%", (yr, v), fontsize=10, fontweight="bold", xytext=(0, 8), textcoords="offset points", ha="center")
ax.set_xlabel("シーズン"); ax.set_ylabel("TTO率＝(三振+四球+本塁打)/打席 %")
ax.set_title("③ 『三つの真の結果』の比率上昇 ―― 守備が関与しない打席の増加\n"
             "打席の3分の1超が三振・四球・本塁打で決まる時代へ", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig3_tto.png"), dpi=150, bbox_inches="tight"); plt.close()

print(f"ARIMA{order} AIC {aic:.1f}")
print(f"K rate: 2000 {res['k_rate_2000']}% peak {res['k_rate_peak']}%({res['k_rate_peak_year']}) 2025 {res['k_rate_2025']}%")
print("Forecast:", [(f["year"], f["k_rate"], f"[{f['lo']},{f['hi']}]") for f in res["forecast"]])
print("Charts + results_ts.json written.")
