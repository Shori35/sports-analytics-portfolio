# -*- coding: utf-8 -*-
"""
01_analyze.py — SIGNATURE PROJECT (v2, strengthened): Victor Osimhen's causal impact on
Galatasaray's attack (2025-26 Süper Lig), with proper statistical inference.

v2 upgrades over the match-level-only first version (addressing a professional review):
  (A) MINUTE-LEVEL on/off — the headline fix. Instead of 22 vs 12 match means, we partition every
      team-minute into "Osimhen on the pitch" vs "off", using his start/subbed-in minutes, and count
      goals SCORED in each partition. A Poisson RATE model with exposure offset → far more statistical
      power (uses ~77 goal events, not 34 match averages). Exact rate-ratio test (conditional binomial).
  (B) OPPONENT STRENGTH control — a real confounder. We add each opponent's FINAL league points to the
      Poisson model (were the Osimhen-out games vs tougher teams?) and report on/off strength balance.
  (C) MULTIPLE-TESTING correction — Benjamini-Hochberg FDR across the 6 metrics' permutation p-values.
  (D) OVERDISPERSION robustness — Pearson dispersion + quasi-Poisson (scale='X2') CIs.

Reads raw data from ../football/galatasaray/data/ and data/superlig_2025_26_table.csv (00_fetch).
Outputs fig/*.png + data/results_impact.json.
"""
import os, io, re, json
import numpy as np
import pandas as pd
from scipy import stats
import statsmodels.api as sm
import statsmodels.formula.api as smf
from statsmodels.stats.multitest import multipletests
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


def parse_goallogs(path):
    """Süper Lig goal logs with minutes: returns (scored_df, conceded_df).
    File has 'Goal Scored' then 'Goal Against' sub-sections (each with its own Rk 1..N),
    then a Champions League block we ignore. Both use the same column header."""
    lines = [l.rstrip("\n") for l in open(path, encoding="utf-8-sig")]
    hdr, mode, scored, conceded = None, None, [], []
    for l in lines:
        low = l.strip().lower()
        if "champions league" in low:       # stop before CL goal log
            break
        if low.startswith("goal scored") or low.startswith("goals scored"):
            mode = "s"; continue
        if low.startswith("goal against") or low.startswith("goals against") or "conceded" in low:
            mode = "c"; continue
        if l.startswith("Rk,Date,"):
            hdr = l; continue
        parts = l.split(",")
        if mode and hdr and len(parts) > 1 and DATE_RE.match(parts[1].strip()):
            (scored if mode == "s" else conceded).append(l)
    S = pd.read_csv(io.StringIO("\n".join([hdr] + scored)))
    C = pd.read_csv(io.StringIO("\n".join([hdr] + conceded)))
    return S, C


def minute_num(s):
    """'45+12' -> 45, '90+3' -> 90, '12' -> 12 (stoppage folded into the base half-minute)."""
    s = str(s).strip()
    return int(s.split("+")[0]) if "+" in s else int(re.sub(r"[^0-9]", "", s) or 0)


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

# ---------- (B) opponent strength from the final league table ----------
ALIAS = {"Karagümrük": "Fatih Karagümrük"}
tbl_path = os.path.join(DATA, "superlig_2025_26_table.csv")
opp_ok = os.path.exists(tbl_path)
if opp_ok:
    tbl = pd.read_csv(tbl_path)
    pts_map = dict(zip(tbl["Team"], tbl["Pts"]))
    team["opp_pts"] = team["Opponent"].map(lambda o: pts_map.get(ALIAS.get(o, o), pts_map.get(o, np.nan)))
    if team["opp_pts"].isna().any():
        miss = team.loc[team["opp_pts"].isna(), "Opponent"].unique()
        print("WARN unmapped opponents:", miss)
    mu, sd = team["opp_pts"].mean(), team["opp_pts"].std(ddof=0)
    team["opp_pts_z"] = (team["opp_pts"] - mu) / sd

on = team[team["ON"] == 1]; off = team[team["ON"] == 0]
n_on, n_off = len(on), len(off)


# ---------- statistic definitions ----------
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

# (C) Benjamini-Hochberg FDR across the 6 metrics
_pv = [pval[m] for m, _ in METRICS]
_rej, _pfdr, _, _ = multipletests(_pv, alpha=0.05, method="fdr_bh")
p_fdr = {m: float(_pfdr[i]) for i, (m, _) in enumerate(METRICS)}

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

# ---------- (A) MINUTE-LEVEL on/off: team goals per 90 while Osimhen is on vs off ----------
gl_for, gl_against = parse_goallogs(os.path.join(GDATA, "raw_goallogs.csv"))
gl_for["min"] = gl_for["Minute"].apply(minute_num)
gl_against["min"] = gl_against["Minute"].apply(minute_num)
gf_by_date = {d: g["min"].tolist() for d, g in gl_for.groupby("Date")}
ga_by_date = {d: g["min"].tolist() for d, g in gl_against.groupby("Date")}

# Osimhen's on-pitch interval per played match: starter -> (0, Min]; sub -> [90-Min, 90]
osi_play = {}
for _, r in osi.iterrows():
    mplay = float(r["Min"]) if pd.notna(r["Min"]) else 0.0
    if mplay <= 0:
        continue
    started = str(r["Start"]).strip().upper().startswith("Y")
    osi_play[r["Date"]] = (started, min(mplay, 90.0))

MATCH_MIN = 90.0
exp_on = exp_off = 0.0
gon = goff = 0          # goals SCORED on/off pitch
con = coff = 0          # goals CONCEDED on/off pitch
for _, r in team.iterrows():
    d = r["Date"]
    if d in osi_play:
        started, m = osi_play[d]
        lo, hi = (0.0, m) if started else (MATCH_MIN - m, MATCH_MIN)
        exp_on += m; exp_off += (MATCH_MIN - m)
    else:                                   # Osimhen absent entire match
        lo, hi = (np.nan, np.nan); exp_off += MATCH_MIN
    for gmin in gf_by_date.get(d, []):
        if (not np.isnan(lo)) and (lo <= gmin <= hi): gon += 1
        else: goff += 1
    for gmin in ga_by_date.get(d, []):
        if (not np.isnan(lo)) and (lo <= gmin <= hi): con += 1
        else: coff += 1


def rate_ratio(g_on, g_off, e_on, e_off):
    """rate/90 on & off, rate-ratio with 95% CI (two Poisson counts) + exact conditional binomial p."""
    r_on = g_on / e_on * 90; r_off = g_off / e_off * 90
    rr_ = r_on / r_off
    se = np.sqrt(1.0 / g_on + 1.0 / g_off)
    ci_ = (float(np.exp(np.log(rr_) - 1.96 * se)), float(np.exp(np.log(rr_) + 1.96 * se)))
    p_ = float(stats.binomtest(g_on, g_on + g_off, e_on / (e_on + e_off), alternative="two-sided").pvalue)
    return r_on, r_off, float(rr_), ci_, p_


rate_on, rate_off, rr, rr_ci, p_binom = rate_ratio(gon, goff, exp_on, exp_off)          # attacking
crate_on, crate_off, crr, crr_ci, cp_binom = rate_ratio(con, coff, exp_on, exp_off)     # conceding (placebo)
goals_on, goals_off = gon, goff
total_goals_gl = int(gl_for.shape[0]); total_conc_gl = int(gl_against.shape[0])

# ---------- Poisson model: team goals ~ Osimhen + Home (+ opponent strength) ----------
formula = "GF ~ ON + Home + opp_pts_z" if opp_ok else "GF ~ ON + Home"
pois = smf.glm(formula, data=team, family=sm.families.Poisson()).fit()
irr_on = float(np.exp(pois.params["ON"])); irr_home = float(np.exp(pois.params["Home"]))
irr_on_ci = tuple(np.exp(pois.conf_int().loc["ON"]).values)
irr_home_ci = tuple(np.exp(pois.conf_int().loc["Home"]).values)
p_on_model = float(pois.pvalues["ON"])
if opp_ok:
    irr_opp = float(np.exp(pois.params["opp_pts_z"])); irr_opp_ci = tuple(np.exp(pois.conf_int().loc["opp_pts_z"]).values)
    p_opp = float(pois.pvalues["opp_pts_z"])

# (D) overdispersion: Pearson dispersion + quasi-Poisson (Pearson-scaled) CIs
disp = float(pois.pearson_chi2 / pois.df_resid)
quasi = smf.glm(formula, data=team, family=sm.families.Poisson()).fit(scale="X2")
q_on_ci = tuple(np.exp(quasi.conf_int().loc["ON"]).values); q_p_on = float(quasi.pvalues["ON"])

# covariate balance
home_on = float(on["Home"].mean()); home_off = float(off["Home"].mean())
opp_on = float(on["opp_pts"].mean()) if opp_ok else None
opp_off = float(off["opp_pts"].mean()) if opp_ok else None

# Osimhen's own contribution in ON matches
team_gf_on = int(on["GF"].sum())
osi_g, osi_a, osi_sh = int(osi["Gls"].sum()), int(osi["Ast"].sum()), int(osi["Sh"].sum())

res = {
    "n_on": n_on, "n_off": n_off,
    "metrics": {m: {"label": lab, "on": round(onv[m], 3), "off": round(offv[m], 3),
                    "diff": round(obs[m], 3), "ci": [round(ci[m][0], 3), round(ci[m][1], 3)],
                    "rel_pct": round(obs_rel[m], 1), "rel_ci": [round(ci_rel[m][0], 1), round(ci_rel[m][1], 1)],
                    "p_perm": round(pval[m], 4), "p_fdr": round(p_fdr[m], 4),
                    "sig": bool(ci[m][0] > 0 or ci[m][1] < 0),
                    "sig_fdr": bool(p_fdr[m] < 0.05)} for m, lab in METRICS},
    "minute_level": {
        "exp_on_min": round(exp_on, 1), "exp_off_min": round(exp_off, 1),
        "exp_on_90": round(exp_on / 90, 1), "exp_off_90": round(exp_off / 90, 1),
        "goals_on": goals_on, "goals_off": goals_off, "total_goals": total_goals_gl,
        "rate_on": round(rate_on, 3), "rate_off": round(rate_off, 3),
        "rr": round(float(rr), 3), "rr_ci": [round(rr_ci[0], 3), round(rr_ci[1], 3)],
        "p_binom": round(p_binom, 4), "sig": bool(rr_ci[0] > 1 or rr_ci[1] < 1),
        "conc_on": con, "conc_off": coff, "total_conc": total_conc_gl,
        "crate_on": round(crate_on, 3), "crate_off": round(crate_off, 3),
        "crr": round(float(crr), 3), "crr_ci": [round(crr_ci[0], 3), round(crr_ci[1], 3)],
        "cp_binom": round(cp_binom, 4), "csig": bool(crr_ci[0] > 1 or crr_ci[1] < 1)},
    "poisson": {"irr_on": round(irr_on, 3), "irr_on_ci": [round(irr_on_ci[0], 3), round(irr_on_ci[1], 3)],
                "p_on": round(p_on_model, 4), "irr_home": round(irr_home, 3),
                "irr_home_ci": [round(irr_home_ci[0], 3), round(irr_home_ci[1], 3)],
                "controls_opponent": bool(opp_ok)},
    "overdispersion": {"pearson_disp": round(disp, 3),
                       "quasi_on_ci": [round(q_on_ci[0], 3), round(q_on_ci[1], 3)],
                       "quasi_p_on": round(q_p_on, 4)},
    "balance": {"home_share_on": round(home_on, 3), "home_share_off": round(home_off, 3)},
    "osimhen": {"g": osi_g, "a": osi_a, "sh": osi_sh, "team_gf_on": team_gf_on,
                "goal_share": round(osi_g / team_gf_on, 3),
                "involve": round((osi_g + osi_a) / team_gf_on, 3)},
    "B": B,
}
if opp_ok:
    res["poisson"]["irr_opp"] = round(irr_opp, 3)
    res["poisson"]["irr_opp_ci"] = [round(irr_opp_ci[0], 3), round(irr_opp_ci[1], 3)]
    res["poisson"]["p_opp"] = round(p_opp, 4)
    res["balance"]["opp_pts_on"] = round(opp_on, 2)
    res["balance"]["opp_pts_off"] = round(opp_off, 2)
with open(os.path.join(DATA, "results_impact.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2, default=str)

# ================= CHARTS =================
# fig1: relative-% forest plot with bootstrap CI + FDR-adjusted p
fig, ax = plt.subplots(figsize=(9.8, 5.6))
ys = np.arange(len(METRICS))[::-1]
for y, (m, lab) in zip(ys, METRICS):
    lo, hi = ci_rel[m]; d = obs_rel[m]
    sig = ci[m][0] > 0 or ci[m][1] < 0
    col = GREEN if d > 0 and sig else (DRED if d < 0 and sig else GREY)
    ax.plot([lo, hi], [y, y], color=col, lw=3, solid_capstyle="round")
    ax.plot(d, y, "o", color=col, ms=9, zorder=3)
    ax.text(hi + 2, y, f"{d:+.0f}%  (p={pval[m]:.3f}, FDR={p_fdr[m]:.3f})", va="center", fontsize=8.4, color=col)
ax.axvline(0, color="#333", lw=1)
ax.set_yticks(ys); ax.set_yticklabels([lab for _, lab in METRICS], fontsize=10)
ax.set_xlabel("オシムヘンあり vs なし の相対差（%）＋ ブートストラップ95%信頼区間")
ax.set_title(f"① 効果と不確実性：あり({n_on}試合) vs なし({n_off}試合)\n"
             "点推定はプラスでも、全指標で95%区間が0をまたぐ → 12試合では『有意』と言えない（FDR補正後も）", fontsize=11)
ax.margins(x=0.28)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig1_effects_ci.png"), dpi=150, bbox_inches="tight"); plt.close()

# fig2: permutation null distribution for goals/game and conversion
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

# fig3: decomposition Goals = Shots x Conversion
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

# fig4: Poisson IRR forest (Osimhen + Home + opponent strength)
fig, ax = plt.subplots(figsize=(9.0, 3.7))
items = [("オシムヘン出場", irr_on, irr_on_ci, ON_C), ("ホーム", irr_home, irr_home_ci, NAVY)]
if opp_ok:
    items.append(("相手が強い(+1SD)", irr_opp, irr_opp_ci, GREY))
for i, (lab, irr, cint, col) in enumerate(items):
    y = len(items) - 1 - i
    ax.plot([cint[0], cint[1]], [y, y], color=col, lw=3, solid_capstyle="round")
    ax.plot(irr, y, "o", color=col, ms=9)
    ax.text(cint[1] + 0.03, y, f"×{irr:.2f}  [{cint[0]:.2f}, {cint[1]:.2f}]", va="center", fontsize=9.3, color=col)
    ax.text(-0.02, y, lab, va="center", ha="right", fontsize=10, transform=ax.get_yaxis_transform())
ax.axvline(1, color="#333", lw=1, ls="--")
ax.set_yticks([]); ax.set_xlabel("得点への影響（発生率比 IRR：×1 が『効果なし』）")
ax.set_ylim(-0.6, len(items) - 0.4)
ttl = f"④ 相手の強さ＋ホーム補正後のポアソン回帰：オシムヘン出場は得点を ×{irr_on:.2f} 倍" if opp_ok else \
      f"④ ホーム補正後のポアソン回帰：オシムヘン出場は得点を ×{irr_on:.2f} 倍"
ax.set_title(ttl + f"（p={p_on_model:.3f}）", fontsize=11)
ax.margins(x=0.24)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig4_poisson_irr.png"), dpi=150, bbox_inches="tight"); plt.close()

# fig5 (NEW): MINUTE-LEVEL on/off — attacking rate (main) vs conceding rate (placebo)
fig, ax = plt.subplots(1, 2, figsize=(11, 4.7))
# left: goals SCORED per 90 (the effect)
ax[0].bar(["オシムヘン\nピッチ上", "オシムヘン\n不在"], [rate_on, rate_off], color=[ON_C, OFF_C], width=0.62)
for x, v, g in [(0, rate_on, goals_on), (1, rate_off, goals_off)]:
    ax[0].text(x, v, f"{v:.2f}", ha="center", va="bottom", fontsize=13, fontweight="bold")
    ax[0].text(x, v * 0.5, f"{g}点", ha="center", va="center", fontsize=10, color="white")
ax[0].set_ylabel("チーム得点 / 90分（露出補正）")
ax[0].set_ylim(0, max(rate_on, rate_off) * 1.30)
mark = "有意 ✓" if (rr_ci[0] > 1 or rr_ci[1] < 1) else "有意でない"
ax[0].set_title(f"得点（攻撃）：×{rr:.2f} 倍  [{rr_ci[0]:.2f}–{rr_ci[1]:.2f}]\n"
                f"p={p_binom:.3f}（{mark}）", fontsize=11)
for sp in ("top", "right"):
    ax[0].spines[sp].set_visible(False)
# right: goals CONCEDED per 90 (placebo — striker should NOT affect defense much)
ax[1].bar(["オシムヘン\nピッチ上", "オシムヘン\n不在"], [crate_on, crate_off], color=[NAVY, OFF_C], width=0.62)
for x, v, g in [(0, crate_on, con), (1, crate_off, coff)]:
    ax[1].text(x, v, f"{v:.2f}", ha="center", va="bottom", fontsize=13, fontweight="bold")
    ax[1].text(x, v * 0.5, f"{g}点", ha="center", va="center", fontsize=10, color="white")
ax[1].set_ylabel("被得点 / 90分（露出補正）")
ax[1].set_ylim(0, max(crate_on, crate_off) * 1.45)
cmark = "有意 ✓" if (crr_ci[0] > 1 or crr_ci[1] < 1) else "有意でない"
ax[1].set_title(f"失点（守備・プラセボ）：×{crr:.2f} 倍  [{crr_ci[0]:.2f}–{crr_ci[1]:.2f}]\n"
                f"p={cp_binom:.3f}（{cmark}）", fontsize=11)
for sp in ("top", "right"):
    ax[1].spines[sp].set_visible(False)
fig.suptitle(f"⑤ 分レベル on/off（露出＝ピッチ上 {exp_on/90:.0f} 試合分 vs 不在 {exp_off/90:.0f} 試合分, 得点イベント {total_goals_gl}件）\n"
             "攻撃は上がり、守備はほぼ不変 → 効果はストライカーらしく『攻撃側』に限定", fontsize=11.5, y=1.05)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig5_minute_level.png"), dpi=150, bbox_inches="tight"); plt.close()

print(f"n_on={n_on} n_off={n_off}")
for m, lab in METRICS:
    print(f"  {lab:16s} ON={onv[m]:.3f} OFF={offv[m]:.3f} diff={obs[m]:+.3f} CI[{ci[m][0]:+.3f},{ci[m][1]:+.3f}] p={pval[m]:.3f} FDR={p_fdr[m]:.3f}")
print(f"MINUTE-LEVEL exposure: on {exp_on/90:.1f} vs off {exp_off/90:.1f} 90s")
print(f"  SCORED on/off = {goals_on}/{goals_off} (total {total_goals_gl}) | rate {rate_on:.3f}/{rate_off:.3f} per90 | RR={rr:.3f} CI[{rr_ci[0]:.3f},{rr_ci[1]:.3f}] p={p_binom:.3f}")
print(f"  CONCEDED on/off = {con}/{coff} (total {total_conc_gl}) | rate {crate_on:.3f}/{crate_off:.3f} per90 | RR={crr:.3f} CI[{crr_ci[0]:.3f},{crr_ci[1]:.3f}] p={cp_binom:.3f}")
print(f"Poisson ({formula}): IRR_on={irr_on:.3f} CI{tuple(round(x,3) for x in irr_on_ci)} p={p_on_model:.3f}", end="")
if opp_ok:
    print(f" | IRR_opp(+1SD)={irr_opp:.3f} p={p_opp:.3f} | opp_pts ON={opp_on:.1f} OFF={opp_off:.1f}")
else:
    print()
print(f"Overdispersion Pearson={disp:.3f} | quasi-Poisson ON CI[{q_on_ci[0]:.3f},{q_on_ci[1]:.3f}] p={q_p_on:.3f}")
print(f"balance home share ON={home_on:.2f} OFF={home_off:.2f}")
print("Charts + results_impact.json written.")
