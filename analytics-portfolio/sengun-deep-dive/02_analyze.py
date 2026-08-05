# -*- coding: utf-8 -*-
"""
02_analyze.py — Alperen Şengün 2025-26 deep-dive: an elite playmaking center.
Percentile profile vs league regulars, comparison to other playmaking bigs (Jokić, Sabonis),
Houston on/off impact, and the rare high-usage + high-assist big (USG% x AST% map).
Outputs fig/*.png + data/results_sengun.json.
"""
import os, json, warnings
warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data"); FIG = os.path.join(HERE, "fig"); os.makedirs(FIG, exist_ok=True)
for fp in [r"C:\Windows\Fonts\meiryo.ttc", r"C:\Windows\Fonts\YuGothM.ttc"]:
    if os.path.exists(fp):
        font_manager.fontManager.addfont(fp)
        matplotlib.rcParams["font.family"] = font_manager.FontProperties(fname=fp).get_name(); break
matplotlib.rcParams["axes.unicode_minus"] = False
RED = "#c8102e"; NAVY = "#1f3b57"; GREY = "#9aa5b1"; GOLD = "#e0a63f"; TEAL = "#2a9d8f"
SENGUN = 1630578

base = pd.read_csv(os.path.join(DATA, "league_base.csv"))
adv = pd.read_csv(os.path.join(DATA, "league_adv.csv"))
df = base.merge(adv[["PLAYER_ID", "USG_PCT", "AST_PCT", "REB_PCT", "TS_PCT",
                     "OFF_RATING", "DEF_RATING", "NET_RATING"]], on="PLAYER_ID", how="left")
reg = df[(df["GP"] >= 40) & (df["MIN"] >= 24)].copy()
print("regulars:", len(reg))
s = df[df["PLAYER_ID"] == SENGUN].iloc[0]


def pct(col, val):
    return round(100 * (reg[col] < val).mean(), 0)


METRICS = [("得点", "PTS"), ("アシスト", "AST"), ("リバウンド", "REB"), ("スティール", "STL"),
           ("ブロック", "BLK"), ("USG%", "USG_PCT"), ("AST%", "AST_PCT"), ("TS%", "TS_PCT")]
prof = {jp: {"val": round(float(s[col]), 3), "pct": pct(col, s[col])} for jp, col in METRICS}

# playmaking bigs comparison (substring match, accent-tolerant)
TARGETS = [("Sengun", "シェングン"), ("Jok", "ヨキッチ"), ("Sabonis", "サボニス")]
def find_row(sub):
    m = df[df["PLAYER_NAME"].str.contains(sub, case=False, na=False)]
    return m.iloc[0] if len(m) else None
crows = []
for sub, jp in TARGETS:
    r = find_row(sub)
    if r is not None:
        crows.append({"PLAYER_NAME": r["PLAYER_NAME"], "jp": jp, "PLAYER_ID": r["PLAYER_ID"],
                      "PTS": r["PTS"], "AST": r["AST"], "REB": r["REB"],
                      "USG_PCT": r["USG_PCT"], "AST_PCT": r["AST_PCT"], "TS_PCT": r["TS_PCT"]})
cmp = pd.DataFrame(crows)
NAMES = {r["PLAYER_NAME"]: r["jp"] for r in crows}

# on/off
onc = pd.read_csv(os.path.join(DATA, "rox_oncourt.csv"))
offc = pd.read_csv(os.path.join(DATA, "rox_offcourt.csv"))
def grab(fr):
    r = fr[fr["VS_PLAYER_NAME"].astype(str).str.contains("engun", case=False, na=False)].iloc[0]
    return {"off": round(float(r["OFF_RATING"]), 1), "def": round(float(r["DEF_RATING"]), 1), "net": round(float(r["NET_RATING"]), 1)}
onoff = {"on": grab(onc), "off": grab(offc)}

# ---- (v2 A) DATA-DRIVEN comps: nearest neighbours in standardized profile space ----
FEATS = ["PTS", "AST", "REB", "STL", "BLK", "USG_PCT", "AST_PCT", "TS_PCT"]
Xr = reg[FEATS].astype(float)
mu = Xr.mean(); sd = Xr.std(ddof=0).replace(0, 1)
Zr = (Xr - mu) / sd
zs = ((s[FEATS].astype(float) - mu) / sd).values
dist = np.sqrt(((Zr.values - zs) ** 2).sum(axis=1))
regd = reg.copy(); regd["dist"] = dist
sim = regd[regd["PLAYER_ID"] != SENGUN].nsmallest(6, "dist")
similar = [{"name": r["PLAYER_NAME"], "dist": round(float(r["dist"]), 2),
            "PTS": round(float(r["PTS"]), 1), "AST": round(float(r["AST"]), 1),
            "REB": round(float(r["REB"]), 1), "USG_PCT": round(float(r["USG_PCT"]), 3),
            "AST_PCT": round(float(r["AST_PCT"]), 3), "TS_PCT": round(float(r["TS_PCT"]), 3)}
           for _, r in sim.iterrows()]

# ---- (v2 B) BOOTSTRAP CI on season averages & percentile ranks (from game log) ----
gl = pd.read_csv(os.path.join(DATA, "sengun_gamelog.csv"))
for c in ["PTS", "AST", "REB", "STL", "BLK", "FGA", "FTA"]:
    gl[c] = pd.to_numeric(gl[c], errors="coerce")
ng = len(gl); rng = np.random.default_rng(42); Bn = 10000
BOOT = [("得点", "PTS"), ("アシスト", "AST"), ("リバウンド", "REB"),
        ("スティール", "STL"), ("ブロック", "BLK"), ("TS%", "TS")]
regcol = {"PTS": reg["PTS"].values, "AST": reg["AST"].values, "REB": reg["REB"].values,
          "STL": reg["STL"].values, "BLK": reg["BLK"].values, "TS": reg["TS_PCT"].values}
bp = {jp: np.empty(Bn) for jp, _ in BOOT}
for b in range(Bn):
    g = gl.iloc[rng.integers(0, ng, ng)]
    v = {"PTS": g["PTS"].mean(), "AST": g["AST"].mean(), "REB": g["REB"].mean(),
         "STL": g["STL"].mean(), "BLK": g["BLK"].mean(),
         "TS": g["PTS"].sum() / (2 * (g["FGA"].sum() + 0.44 * g["FTA"].sum()))}
    for jp, col in BOOT:
        bp[jp][b] = 100 * (regcol[col] < v[col]).mean()
prof_ci = {jp: {"pct_lo": round(float(np.percentile(bp[jp], 2.5))),
                "pct_hi": round(float(np.percentile(bp[jp], 97.5)))} for jp, _ in BOOT}

res = {"profile": prof, "onoff": onoff, "similar": similar, "profile_ci": prof_ci, "n_games": ng,
       "sengun": {"pts": float(s["PTS"]), "ast": float(s["AST"]), "reb": float(s["REB"]),
                  "usg": float(s["USG_PCT"]), "ast_pct": float(s["AST_PCT"]), "ts": float(s["TS_PCT"]),
                  "gp": int(s["GP"]), "min": float(s["MIN"])},
       "comparison": cmp.round(3).to_dict("records")}
with open(os.path.join(DATA, "results_sengun.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2, default=str)

# fig1: percentile profile
labels = [jp for jp, _ in METRICS]
pcts = [prof[jp]["pct"] for jp in labels]
fig, ax = plt.subplots(figsize=(8.8, 5.2))
colors = [RED if p >= 80 else (GOLD if p >= 60 else GREY) for p in pcts]
ax.barh(range(len(labels)), pcts, color=colors)
ax.set_yticks(range(len(labels))); ax.set_yticklabels(labels, fontsize=10)
ax.set_xlim(0, 100); ax.axvline(50, color=GREY, ls="--", lw=0.8, label="リーグ中央値")
# bootstrap 95% CI (game-log) on percentile rank, for metrics computable from the box score
for i, jp in enumerate(labels):
    if jp in prof_ci:
        lo, hi = prof_ci[jp]["pct_lo"], prof_ci[jp]["pct_hi"]; p = prof[jp]["pct"]
        ax.errorbar(p, i, xerr=[[max(p - lo, 0)], [max(hi - p, 0)]], fmt="none",
                    ecolor="#222", elinewidth=1.3, capsize=3, zorder=6)
for i, (jp, p) in enumerate(zip(labels, pcts)):
    ax.text(min(p + 2.5, 95), i, f"{p:.0f}%タイル ({prof[jp]['val']:g})", va="center", fontsize=8)
ax.set_xlabel("パーセンタイル（主力選手内, GP≥40・24分以上）／ ひげ＝試合ログ・ブートストラップ95%CI")
ax.set_title(f"① シェングンのプロフィール（{res['sengun']['gp']}試合, {res['sengun']['min']:.0f}分）\n"
             "アシスト/AST%で『ビッグマン離れ』した数値（信頼区間付き）", fontsize=12)
ax.invert_yaxis(); ax.legend(fontsize=8, loc="lower right")
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig1_profile.png"), dpi=150, bbox_inches="tight"); plt.close()

# fig2: playmaking-big comparison
order = ["シェングン", "ヨキッチ", "サボニス"]
c = cmp.set_index("jp").reindex(order)
mets = [("得点", "PTS"), ("アシスト", "AST"), ("リバウンド", "REB"), ("AST%", "AST_PCT"), ("USG%", "USG_PCT")]
fig, axes = plt.subplots(1, len(mets), figsize=(2.3 * len(mets), 3.9))
palette = {"シェングン": RED, "ヨキッチ": NAVY, "サボニス": GREY}
for ax, (jp, col) in zip(axes, mets):
    vals = c[col].values
    ax.bar(order, vals, color=[palette[o] for o in order], width=0.66)
    for i, v in enumerate(vals):
        ax.text(i, v, f"{v:.1f}" if col not in ("AST_PCT", "USG_PCT", "TS_PCT") else f"{v*100:.0f}", ha="center", va="bottom", fontsize=9)
    ax.set_title(jp, fontsize=10.5); ax.tick_params(labelsize=8.5)
    ax.set_ylim(0, max(vals) * 1.25)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
fig.suptitle("② プレーメイキング・ビッグ比較：シェングン vs ヨキッチ vs サボニス", fontsize=12.5, y=1.04)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig2_bigs.png"), dpi=150, bbox_inches="tight"); plt.close()

# fig3: on/off
fig, ax = plt.subplots(figsize=(7.6, 4.4))
cats = ["OFF Rtg", "DEF Rtg", "NET Rtg"]
on = [onoff["on"]["off"], onoff["on"]["def"], onoff["on"]["net"]]
off = [onoff["off"]["off"], onoff["off"]["def"], onoff["off"]["net"]]
x = np.arange(3); w = 0.38
ax.bar(x - w/2, on, w, label="シェングン 出場(ON)", color=RED)
ax.bar(x + w/2, off, w, label="ベンチ(OFF)", color=GREY)
for i, (a, b) in enumerate(zip(on, off)):
    ax.text(i - w/2, a + (0.4 if a >= 0 else -0.4), f"{a:.1f}", ha="center", va="bottom" if a >= 0 else "top", fontsize=8.5)
    ax.text(i + w/2, b + (0.4 if b >= 0 else -0.4), f"{b:.1f}", ha="center", va="bottom" if b >= 0 else "top", fontsize=8.5)
ax.set_xticks(x); ax.set_xticklabels(cats, fontsize=10); ax.axhline(0, color="#333", lw=0.7)
ax.set_title("③ ヒューストン On/Off：シェングン 出場時 vs ベンチ時", fontsize=12); ax.legend(fontsize=9)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig3_onoff.png"), dpi=150, bbox_inches="tight"); plt.close()

# fig4: USG% vs AST% league map, highlight Sengun + bigs
fig, ax = plt.subplots(figsize=(8.4, 6.2))
ax.scatter(reg["USG_PCT"] * 100, reg["AST_PCT"] * 100, s=22, color=GREY, alpha=0.45, edgecolor="none")
hi = df[df["PLAYER_NAME"].isin(NAMES)]
for _, r in hi.iterrows():
    col = RED if r["PLAYER_ID"] == SENGUN else NAVY
    ax.scatter(r["USG_PCT"] * 100, r["AST_PCT"] * 100, s=120, color=col, edgecolor="w", zorder=5)
    ax.annotate(NAMES[r["PLAYER_NAME"]], (r["USG_PCT"] * 100, r["AST_PCT"] * 100), fontsize=9.5,
                fontweight="bold", xytext=(6, 3), textcoords="offset points")
ax.set_xlabel("USG%（使用率）→ボールを持つ量"); ax.set_ylabel("AST%（アシスト率）→捌く量")
ax.set_title("④ 『高使用×高アシスト』の希少なビッグ（灰＝主力全体）", fontsize=12)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig4_usg_ast.png"), dpi=150, bbox_inches="tight"); plt.close()

print("profile:", {k: (v["val"], v["pct"]) for k, v in prof.items()})
print("profile_ci (pct):", {k: (v["pct_lo"], v["pct_hi"]) for k, v in prof_ci.items()})
print("onoff:", onoff)
print(f"data-driven comps (n_games={ng}):", [(c["name"], c["dist"]) for c in similar])
print("Charts + results_sengun.json written.")
