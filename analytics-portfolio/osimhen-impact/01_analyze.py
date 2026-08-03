# -*- coding: utf-8 -*-
"""
01_analyze.py — SIGNATURE PROJECT: Quantifying Victor Osimhen's causal impact on
Galatasaray's attack (2025-26 Süper Lig), with proper statistical inference.

The descriptive on/off split (galatasaray/14_osimhen_onoff.py) showed the team scores less
without Osimhen. This flagship asks the harder question a data analyst must answer:
  "How much of that gap is REAL (attributable to him) vs noise, given only 12 games without him?"

Methods: (1) bootstrap 95% CIs on every on/off difference; (2) permutation tests (is the gap
beyond chance?); (3) a Poisson model of team goals controlling for home advantage; (4) a
Goals = Shots x Conversion decomposition to locate WHERE the effect lives (creation vs finishing).

Reads raw data from ../football/galatasaray/data/. Outputs fig/*.png + data/results_impact.json.
"""
import os, io, re, json
import numpy as np
import pandas as pd
from scipy import stats
import statsmodels.api as sm
import statsmodels.formula.api as smf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

HERE = os.path.dirname(os.path.abspath(__file__))
GDATA = os.path.abspath(os.path.join(HERE, "..", "football", "galatasaray", "data"))
DATA = os.path.join(HERE, "data"); FIG = os.path.join(HERE, "fig")
os.makedirs(DATA, exist_ok=True); os.makedirs(FIG, exist_ok=True)
for fp in [r"C:\Windows\Fonts\meiryo.ttc", r"C:\Windows\Fonts\YuGothM.ttc"]:
    if os.path.exists(fp):
        font_manager.fontManager.addfont(fp)
        matplotlib.rcParams["font.family"] = font_manager.FontProperties(fname=fp).get_name(); break
matplotlib.rcParams["axes.unicode_minus"] = False
ON_C = "#E1A100"; OFF_C = "#8a8f98"; DRED = "#7A1128"; GREEN = "#2a9d8f"; NAVY = "#1f3b57"; GREY = "#9aa5b1"
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
rng = np.random.default_rng(42)
B = 20000


# ---------- parsers (from the descriptive script) ----------
def parse_fixtures(path):
    lines = [l.rstrip("\n") for l in open(path, encoding="utf-8-sig")]
    out, comp, buf, header = {}, None, [], None
    def flush():
        if comp and header and buf:
            out[comp] = pd.read_csv(io.StringIO("\n".join([header] + buf))).dropna(subset=["Date", "Opponent"])
    for l in lines:
        s = l.strip()
        if s in ("Süper Lig", "Champions League"):
            flush(); comp, buf, header = s, [], None
        elif s.startswith("Date,"):
            header = l; buf = []
        elif comp and s and not s.startswith(","):
            buf.append(l)
    flush(); return out


def parse_matchlog(path):
    lines = [l.rstrip("\n") for l in open(path, encoding="utf-8-sig")]
    out, comp, side, header, buf = {}, None, None, None, []
    def flush():
        if comp and side and header and buf:
            df = pd.read_csv(io.StringIO("\n".join([header] + buf)))
            out[(comp, side)] = df[df["Result"].astype(str).str.match(r"^[WDL]$", na=False)]
    for l in lines:
        s = l.strip(); low = s.lower()
        if "süper lig" in low:
            flush(); comp, header, buf = "Süper Lig", None, []
        elif "champions league" in low:
            flush(); comp, header, buf = "Champions League", None, []
        elif low in ("for galatasaray", "for galatarasay"):
            flush(); side, header, buf = "For", None, []
        elif low == "against galatasaray":
            flush(); side, header, buf = "Against", None, []
        elif s.startswith("Date,"):
            header = l; buf = []
        elif header and s and not s.startswith(","):
            buf.append(l)
    flush(); return out


def parse_osimhen(path):
    lines = [l.rstrip("\n") for l in open(path, encoding="utf-8-sig")]
    out, comp, header, buf = {}, None, None, []
    def flush():
        if comp and header and buf:
            out[comp] = pd.read_csv(io.StringIO("\n".join([header] + buf)))
    for l in lines:
        low = l.lower()
        if "süper lig match logs" in low:
            flush(); comp, header, buf = "Süper Lig", None, []
        elif "champions league match logs" in low:
            flush(); comp, header, buf = "Champions League", None, []
        elif l.startswith("Date,"):
            header = l; buf = []
        elif header and DATE_RE.match(l.split(",")[0].strip()):
            buf.append(l)
    flush(); return out


# ---------- build per-match team table ----------
fx = parse_fixtures(os.path.join(GDATA, "raw_fixtures.csv"))["Süper Lig"]
sf = parse_matchlog(os.path.join(GDATA, "raw_shooting.csv"))[("Süper Lig", "For")]
sa = parse_matchlog(os.path.join(GDATA, "raw_shooting.csv"))[("Süper Lig", "Against")]
osi = parse_osimhen(os.path.join(GDATA, "raw_osimhen_matchlog.csv"))["Süper Lig"]
for c in ["GF", "GA", "Poss"]:
    fx[c] = pd.to_numeric(fx[c], errors="coerce")
for c in ["Sh", "SoT"]:
    sf[c] = pd.to_numeric(sf[c], errors="coerce"); sa[c] = pd.to_numeric(sa[c], errors="coerce")
for c in ["Min", "Gls", "Ast", "Sh", "SoT"]:
    osi[c] = pd.to_numeric(osi[c], errors="coerce")

team = fx[["Date", "Venue", "Result", "GF", "GA", "Poss", "Opponent"]].copy()
team = team.merge(sf[["Date", "Sh", "SoT"]].rename(columns={"Sh": "team_Sh", "SoT": "team_SoT"}), on="Date", how="left")
team = team.merge(sa[["Date", "Sh"]].rename(columns={"Sh": "opp_Sh"}), on="Date", how="left")
team["ON"] = team["Date"].isin(set(osi["Date"])).astype(int)
team["Home"] = (team["Venue"].astype(str).str.strip() == "Home").astype(int)
team["pts"] = team["Result"].map({"W": 3, "D": 1, "L": 0})
team["conv_match"] = team["GF"] / team["team_Sh"]

on = team[team["ON"] == 1]; off = team[team["ON"] == 0]
n_on, n_off = len(on), len(off)


# ---------- statistic definitions on a boolean/int ON mask ----------
def stat(df, metric):
    if metric == "gf_pg":   return df["GF"].mean()
    if metric == "sh_pg":   return df["team_Sh"].mean()
    if metric == "conv":    return df["GF"].sum() / df["team_Sh"].sum()
    if metric == "ppg":     return df["pts"].mean()
    if metric == "poss":    return df["Poss"].mean()
    if metric == "oppsh_pg":return df["opp_Sh"].mean()


METRICS = [("gf_pg", "得点/試合"), ("sh_pg", "シュート/試合"), ("conv", "決定率 (G/Sh)"),
           ("ppg", "勝点/試合"), ("poss", "支配率 (%)"), ("oppsh_pg", "被シュート/試合")]

obs = {m: stat(on, m) - stat(off, m) for m, _ in METRICS}
onv = {m: stat(on, m) for m, _ in METRICS}
offv = {m: stat(off, m) for m, _ in METRICS}

# permutation test: shuffle ON labels, recompute difference
idx = np.arange(len(team))
perm = {m: np.empty(B) for m, _ in METRICS}
for b in range(B):
    on_idx = rng.choice(idx, size=n_on, replace=False)
    mask = np.zeros(len(team), bool); mask[on_idx] = True
    a = team[mask]; c = team[~mask]
    for m, _ in METRICS:
        perm[m][b] = stat(a, m) - stat(c, m)
pval = {m: float(np.mean(np.abs(perm[m]) >= abs(obs[m]) - 1e-12)) for m, _ in METRICS}

# bootstrap 95% CI of the difference (resample each group independently), absolute + relative
onarr = on.reset_index(drop=True); offarr = off.reset_index(drop=True)
boot = {m: np.empty(B) for m, _ in METRICS}
boot_rel = {m: np.empty(B) for m, _ in METRICS}
for b in range(B):
    a = onarr.iloc[rng.integers(0, n_on, n_on)]; c = offarr.iloc[rng.integers(0, n_off, n_off)]
    for m, _ in METRICS:
        sa_, sc_ = stat(a, m), stat(c, m)
        boot[m][b] = sa_ - sc_
        boot_rel[m][b] = (sa_ - sc_) / sc_ * 100
ci = {m: (float(np.percentile(boot[m], 2.5)), float(np.percentile(boot[m], 97.5))) for m, _ in METRICS}
obs_rel = {m: (onv[m] - offv[m]) / offv[m] * 100 for m, _ in METRICS}
ci_rel = {m: (float(np.percentile(boot_rel[m], 2.5)), float(np.percentile(boot_rel[m], 97.5))) for m, _ in METRICS}

# ---------- Poisson model: team goals ~ Osimhen + Home ----------
pois = smf.glm("GF ~ ON + Home", data=team, family=sm.families.Poisson()).fit()
irr_on = float(np.exp(pois.params["ON"])); irr_home = float(np.exp(pois.params["Home"]))
irr_on_ci = tuple(np.exp(pois.conf_int().loc["ON"]).values)
irr_home_ci = tuple(np.exp(pois.conf_int().loc["Home"]).values)
p_on_model = float(pois.pvalues["ON"])

# covariate balance (is venue confounding the split?)
home_on = float(on["Home"].mean()); home_off = float(off["Home"].mean())

# Osimhen's own contribution in ON matches
team_gf_on = int(on["GF"].sum())
osi_g, osi_a, osi_sh = int(osi["Gls"].sum()), int(osi["Ast"].sum()), int(osi["Sh"].sum())

res = {
    "n_on": n_on, "n_off": n_off,
    "metrics": {m: {"label": lab, "on": round(onv[m], 3), "off": round(offv[m], 3),
                    "diff": round(obs[m], 3), "ci": [round(ci[m][0], 3), round(ci[m][1], 3)],
                    "rel_pct": round(obs_rel[m], 1), "rel_ci": [round(ci_rel[m][0], 1), round(ci_rel[m][1], 1)],
                    "p_perm": round(pval[m], 4),
                    "sig": bool(ci[m][0] > 0 or ci[m][1] < 0)} for m, lab in METRICS},
    "poisson": {"irr_on": round(irr_on, 3), "irr_on_ci": [round(irr_on_ci[0], 3), round(irr_on_ci[1], 3)],
                "p_on": round(p_on_model, 4), "irr_home": round(irr_home, 3),
                "irr_home_ci": [round(irr_home_ci[0], 3), round(irr_home_ci[1], 3)]},
    "balance": {"home_share_on": round(home_on, 3), "home_share_off": round(home_off, 3)},
    "osimhen": {"g": osi_g, "a": osi_a, "sh": osi_sh, "team_gf_on": team_gf_on,
                "goal_share": round(osi_g / team_gf_on, 3),
                "involve": round((osi_g + osi_a) / team_gf_on, 3)},
    "B": B,
}
with open(os.path.join(DATA, "results_impact.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2, default=str)

# ================= CHARTS =================
# fig1: effect-with-uncertainty forest plot — RELATIVE % differences (comparable scale)
fig, ax = plt.subplots(figsize=(9.8, 5.6))
ys = np.arange(len(METRICS))[::-1]
for y, (m, lab) in zip(ys, METRICS):
    lo, hi = ci_rel[m]; d = obs_rel[m]
    sig = ci[m][0] > 0 or ci[m][1] < 0
    col = GREEN if d > 0 and sig else (DRED if d < 0 and sig else GREY)
    ax.plot([lo, hi], [y, y], color=col, lw=3, solid_capstyle="round")
    ax.plot(d, y, "o", color=col, ms=9, zorder=3)
    ax.text(hi + 2, y, f"{d:+.0f}%  (p={pval[m]:.3f})", va="center", fontsize=8.7, color=col)
ax.axvline(0, color="#333", lw=1)
ax.set_yticks(ys); ax.set_yticklabels([lab for _, lab in METRICS], fontsize=10)
ax.set_xlabel("オシムヘンあり vs なし の相対差（%）＋ ブートストラップ95%信頼区間")
ax.set_title(f"① 効果と不確実性：あり({n_on}試合) vs なし({n_off}試合)\n"
             "点推定はプラスでも、全指標で95%区間が0をまたぐ → 12試合では『有意』と言えない", fontsize=11.5)
ax.margins(x=0.22)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig1_effects_ci.png"), dpi=150, bbox_inches="tight"); plt.close()

# fig2: permutation null distribution for goals/game
fig, ax = plt.subplots(1, 2, figsize=(11, 4.4))
for axi, m, lab in [(ax[0], "gf_pg", "得点/試合の差"), (ax[1], "conv", "決定率(G/Sh)の差")]:
    axi.hist(perm[m], bins=45, color="#c9d3df", edgecolor="white")
    axi.axvline(obs[m], color=DRED, lw=2.4)
    axi.axvline(-obs[m], color=DRED, lw=1, ls=":")
    axi.set_title(f"{lab}：並べ替え検定\n観測 {obs[m]:+.3f}（p={pval[m]:.3f}）", fontsize=11)
    axi.set_xlabel("『オシムヘンは無関係』とした帰無分布での差")
    axi.set_yticks([])
fig.suptitle("② これは偶然か？ 実力か ―― 並べ替え(permutation)検定", fontsize=13, y=1.02)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig2_permutation.png"), dpi=150, bbox_inches="tight"); plt.close()

# fig3: decomposition Goals = Shots x Conversion (creation vs finishing)
fig, axd = plt.subplots(1, 2, figsize=(9.6, 4.4))
for axi, m, lab, fmt in [(axd[0], "sh_pg", "シュート/試合（チャンス創出）", "{:.1f}"),
                         (axd[1], "conv", "決定率 G/Sh（フィニッシュ）", "{:.3f}")]:
    a, c = onv[m], offv[m]
    axi.bar(["あり", "なし"], [a, c], color=[ON_C, OFF_C], width=0.6)
    for x, v in zip([0, 1], [a, c]):
        axi.text(x, v, fmt.format(v), ha="center", va="bottom", fontsize=11, fontweight="bold")
    star = "有意 ✓" if (ci[m][0] > 0 or ci[m][1] < 0) else "有意でない"
    axi.set_title(f"{lab}\n(p={pval[m]:.3f}, {star})", fontsize=10.5)
    axi.set_ylim(0, max(a, c) * 1.28)
    for sp in ("top", "right"):
        axi.spines[sp].set_visible(False)
fig.suptitle("③ どこで差が出るか：創出 vs フィニッシュ\n"
             "シュート数はほぼ不変、差は『決定率』に集中 → 欠くのは創出でなく仕留める力", fontsize=12, y=1.06)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig3_decomposition.png"), dpi=150, bbox_inches="tight"); plt.close()

# fig4: Poisson IRR forest (controlling for home)
fig, ax = plt.subplots(figsize=(8.8, 3.4))
items = [("オシムヘン出場", irr_on, irr_on_ci, ON_C), ("ホーム", irr_home, irr_home_ci, NAVY)]
for i, (lab, irr, cint, col) in enumerate(items):
    y = len(items) - 1 - i
    ax.plot([cint[0], cint[1]], [y, y], color=col, lw=3, solid_capstyle="round")
    ax.plot(irr, y, "o", color=col, ms=9)
    ax.text(cint[1] + 0.03, y, f"×{irr:.2f}  [{cint[0]:.2f}, {cint[1]:.2f}]", va="center", fontsize=9.5, color=col)
    ax.text(-0.02, y, lab, va="center", ha="right", fontsize=10, transform=ax.get_yaxis_transform())
ax.axvline(1, color="#333", lw=1, ls="--")
ax.set_yticks([]); ax.set_xlabel("得点への影響（発生率比 IRR：×1 が『効果なし』）")
ax.set_ylim(-0.6, len(items) - 0.4)
ax.set_title(f"④ ホーム補正後のポアソン回帰：オシムヘン出場は得点を ×{irr_on:.2f} 倍\n"
             f"（モデル内 p={p_on_model:.3f}）", fontsize=11.5)
ax.margins(x=0.2)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig4_poisson_irr.png"), dpi=150, bbox_inches="tight"); plt.close()

print(f"n_on={n_on} n_off={n_off}")
for m, lab in METRICS:
    print(f"  {lab:16s} ON={onv[m]:.3f} OFF={offv[m]:.3f} diff={obs[m]:+.3f} CI[{ci[m][0]:+.3f},{ci[m][1]:+.3f}] p={pval[m]:.3f}")
print(f"Poisson IRR_on={irr_on:.3f} CI{tuple(round(x,3) for x in irr_on_ci)} p={p_on_model:.3f} | IRR_home={irr_home:.3f}")
print(f"balance home share ON={home_on:.2f} OFF={home_off:.2f}")
print("Charts + results_impact.json written.")
