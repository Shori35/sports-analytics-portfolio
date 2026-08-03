# -*- coding: utf-8 -*-
"""
02_analyze.py — MLB 2026 plate discipline: chase (O-Swing) & contact.
Uses the per-batter discipline metrics computed from Statcast pitches (01_fetch_data.py),
merged with names + xwOBA (Savant expected-stats). Who controls the strike zone, and does
plate discipline translate to production? Outputs fig/*.png + data/results_disc.json.
"""
import os, io, json, warnings
warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd
import requests
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data"); FIG = os.path.join(HERE, "fig"); os.makedirs(FIG, exist_ok=True)
for fp in [r"C:\Windows\Fonts\meiryo.ttc", r"C:\Windows\Fonts\YuGothM.ttc"]:
    if os.path.exists(fp):
        font_manager.fontManager.addfont(fp)
        matplotlib.rcParams["font.family"] = font_manager.FontProperties(fname=fp).get_name(); break
matplotlib.rcParams["axes.unicode_minus"] = False
NAVY = "#1f3b57"; RED = "#c0453b"; TEAL = "#2a9d8f"; GREY = "#9aa5b1"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120 Safari/537.36"}


def last(n):
    return str(n).split(",")[0].strip()


d = pd.read_csv(os.path.join(DATA, "plate_discipline_2026.csv"))
# names + xwOBA from Savant expected-stats (batter)
url = ("https://baseballsavant.mlb.com/leaderboard/expected_statistics?type=batter&year=2026"
       "&position=&team=&filterType=bip&min=q&csv=true")
xs = pd.read_csv(io.StringIO(requests.get(url, headers=UA, timeout=60).text))
xs["short"] = xs["last_name, first_name"].map(last)
d = d.merge(xs[["player_id", "short", "est_woba", "woba"]], on="player_id", how="left")
d = d.dropna(subset=["short"])
print("merged:", len(d))

r_chase, p_chase = stats.pearsonr(d["chase_pct"], d["est_woba"])
r_con, p_con = stats.pearsonr(d["contact_pct"], d["est_woba"])
med_ch, med_con = d["chase_pct"].median(), d["contact_pct"].median()

res = {
    "n": int(len(d)),
    "lg_chase": round(float(d["chase_pct"].mean()), 1),
    "lg_contact": round(float(d["contact_pct"].mean()), 1),
    "corr_chase_woba": {"r": round(float(r_chase), 3), "p": round(float(p_chase), 4)},
    "corr_contact_woba": {"r": round(float(r_con), 3), "p": round(float(p_con), 4)},
    "low_chase": d.nsmallest(10, "chase_pct")[["short", "chase_pct", "contact_pct", "est_woba"]].round(3).to_dict("records"),
    "high_contact": d.nlargest(10, "contact_pct")[["short", "contact_pct", "chase_pct", "est_woba"]].round(3).to_dict("records"),
    # elite plate skills = low chase AND high contact, ranked by est_woba
    "elite": d[(d["chase_pct"] <= med_ch) & (d["contact_pct"] >= med_con)]
             .nlargest(8, "est_woba")[["short", "chase_pct", "contact_pct", "est_woba"]].round(3).to_dict("records"),
}
with open(os.path.join(DATA, "results_disc.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2, default=str)

# fig1: chase vs contact quadrant, color = est_woba
fig, ax = plt.subplots(figsize=(8.8, 6.6))
sc = ax.scatter(d["chase_pct"], d["contact_pct"], c=d["est_woba"], cmap="viridis",
                s=42, alpha=0.85, edgecolor="w", linewidth=0.3)
ax.axvline(med_ch, color=GREY, ls="--", lw=0.8); ax.axhline(med_con, color=GREY, ls="--", lw=0.8)
# label elite (low chase, high contact) + a few extremes
lab = pd.concat([d.nsmallest(4, "chase_pct"), d.nlargest(4, "contact_pct"),
                 d[(d["chase_pct"] <= med_ch) & (d["contact_pct"] >= med_con)].nlargest(5, "est_woba")]).drop_duplicates("player_id")
for _, r in lab.iterrows():
    ax.annotate(r["short"], (r["chase_pct"], r["contact_pct"]), fontsize=7.5, xytext=(3, 2), textcoords="offset points")
plt.colorbar(sc, label="xwOBA (est_wOBA)")
ax.set_xlabel("チェイス率 O-Swing%（ゾーン外に手を出す）→左ほど選球眼◎")
ax.set_ylabel("コンタクト率 Contact%（振って当てる）→上ほど当てる")
ax.set_title("① 選球眼 × コンタクト：左上＝ゾーン支配（色＝xwOBA）", fontsize=12)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig1_quadrant.png"), dpi=150, bbox_inches="tight"); plt.close()

# fig2: most disciplined (lowest chase)
lc = d.nsmallest(12, "chase_pct").sort_values("chase_pct", ascending=False)
fig, ax = plt.subplots(figsize=(8.6, 5.6))
ax.barh(lc["short"], lc["chase_pct"], color=TEAL)
ax.axvline(res["lg_chase"], color=RED, ls="--", lw=1, label=f"リーグ平均 {res['lg_chase']}%")
for i, v in enumerate(lc["chase_pct"]):
    ax.text(v + 0.2, i, f"{v:.0f}%", va="center", fontsize=8)
ax.set_xlabel("チェイス率 O-Swing% (低いほど良い)")
ax.set_title("② 最も選球眼が良い打者（チェイス率 最小）", fontsize=12); ax.legend(fontsize=9)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig2_low_chase.png"), dpi=150, bbox_inches="tight"); plt.close()

# fig3: best contact
hc = d.nlargest(12, "contact_pct").sort_values("contact_pct")
fig, ax = plt.subplots(figsize=(8.6, 5.6))
ax.barh(hc["short"], hc["contact_pct"], color=NAVY)
ax.axvline(res["lg_contact"], color=RED, ls="--", lw=1, label=f"リーグ平均 {res['lg_contact']}%")
for i, v in enumerate(hc["contact_pct"]):
    ax.text(v + 0.1, i, f"{v:.0f}%", va="center", fontsize=8)
ax.set_xlim(res["lg_contact"] - 4, hc["contact_pct"].max() + 2)
ax.set_xlabel("コンタクト率 Contact% (高いほど良い)")
ax.set_title("③ 最もバットに当てる打者（コンタクト率 最大）", fontsize=12); ax.legend(fontsize=9, loc="lower right")
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig3_high_contact.png"), dpi=150, bbox_inches="tight"); plt.close()

# fig4: does discipline pay? chase vs est_woba
fig, ax = plt.subplots(figsize=(8.2, 5.4))
ax.scatter(d["chase_pct"], d["est_woba"], s=26, color=NAVY, alpha=0.45, edgecolor="none")
b, a = np.polyfit(d["chase_pct"], d["est_woba"], 1)
xs2 = np.linspace(d["chase_pct"].min(), d["chase_pct"].max(), 50)
ax.plot(xs2, a + b * xs2, color=RED, lw=2, label=f"r = {r_chase:.2f}")
ax.set_xlabel("チェイス率 O-Swing%"); ax.set_ylabel("xwOBA")
ax.set_title("④ 選球眼は生産性に直結するか？", fontsize=12); ax.legend(fontsize=9)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig4_chase_woba.png"), dpi=150, bbox_inches="tight"); plt.close()

print("lg chase", res["lg_chase"], "lg contact", res["lg_contact"])
print("corr chase~woba", res["corr_chase_woba"], "contact~woba", res["corr_contact_woba"])
print("low chase:", [(r["short"], r["chase_pct"]) for r in res["low_chase"][:5]])
print("high contact:", [(r["short"], r["contact_pct"]) for r in res["high_contact"][:5]])
print("elite:", [(r["short"], r["est_woba"]) for r in res["elite"][:5]])
print("Charts + results_disc.json written.")
