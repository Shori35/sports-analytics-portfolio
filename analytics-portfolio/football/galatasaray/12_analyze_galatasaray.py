# -*- coding: utf-8 -*-
"""
12_analyze_galatasaray.py — Galatasaray 2025-26 two-competition analysis:
Süper Lig vs Champions League. Parses the FBref CSV exports the user provided
(fixtures / shooting / miscellaneous / standard / goal logs), computes per-competition
profiles and per-match series, and writes fig/*.png + data/results_gala.json.

No xG available (Süper Lig not covered), so this is a counting-stat + goal-timing analysis:
attack, defence, shot dominance, goal timing (from goal logs), style/discipline, scorers.
"""
import os, io, re, json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
FIG = os.path.join(HERE, "fig")
os.makedirs(FIG, exist_ok=True)

for fp in [r"C:\Windows\Fonts\meiryo.ttc", r"C:\Windows\Fonts\YuGothM.ttc"]:
    if os.path.exists(fp):
        font_manager.fontManager.addfont(fp)
        matplotlib.rcParams["font.family"] = font_manager.FontProperties(fname=fp).get_name()
        break
matplotlib.rcParams["axes.unicode_minus"] = False

# Galatasaray palette: Süper Lig = gold, Champions League = dark red
GOLD = "#E1A100"; DRED = "#7A1128"; NAVY = "#1f3b57"; GREY = "#9aa5b1"
TEAL = "#2a9d8f"; REDX = "#c0453b"
COMPS = ["Süper Lig", "Champions League"]
CCOL = {"Süper Lig": GOLD, "Champions League": DRED}
GP = {"Süper Lig": 34, "Champions League": 12}
TOTRE = re.compile(r"^\d+-\d+-\d+$")


# ---------------------------------------------------------------- parsers
def _num(x):
    try:
        return float(str(x).replace("%", "").strip())
    except (ValueError, AttributeError):
        return np.nan


def parse_fixtures(path):
    with open(path, encoding="utf-8-sig") as f:
        lines = [l.rstrip("\n") for l in f]
    out, comp, buf, header = {}, None, [], None
    def flush():
        if comp and header and buf:
            df = pd.read_csv(io.StringIO("\n".join([header] + buf)))
            df = df.dropna(subset=["Date", "Opponent"])
            out[comp] = df
    for l in lines:
        s = l.strip()
        if s in ("Süper Lig", "Champions League"):
            flush(); comp, buf, header = s, [], None
        elif s.startswith("Date,"):
            header = l; buf = []
        elif comp and s and not s.startswith(","):
            buf.append(l)
    flush()
    return out


def parse_matchlog(path):
    """Shooting / Misc exports -> {(comp, side): per-match DataFrame} (totals dropped)."""
    with open(path, encoding="utf-8-sig") as f:
        lines = [l.rstrip("\n") for l in f]
    out, comp, side, header, buf = {}, None, None, None, []
    def flush():
        if comp and side and header and buf:
            df = pd.read_csv(io.StringIO("\n".join([header] + buf)))
            df = df[df["Result"].astype(str).str.match(r"^[WDL]$", na=False)]
            out[(comp, side)] = df
    for l in lines:
        s = l.strip(); low = s.lower()
        if "süper lig" in low:
            flush(); comp, side, header, buf = "Süper Lig", side, None, []
        elif "champions league" in low:
            flush(); comp, side, header, buf = "Champions League", side, None, []
        elif low in ("for galatasaray", "for galatarasay"):
            flush(); side, header, buf = "For", None, []
        elif low == "against galatasaray":
            flush(); side, header, buf = "Against", None, []
        elif s.startswith("Date,"):
            header = l; buf = []
        elif header and s and not s.startswith(","):
            buf.append(l)
    flush()
    return out


def parse_goallogs(path):
    """Goal logs -> {(comp, side): DataFrame with parsed minute}."""
    with open(path, encoding="utf-8-sig") as f:
        lines = [l.rstrip("\n") for l in f]
    out, comp, side, header, buf = {}, None, None, None, []
    def flush():
        if comp and side and header and buf:
            df = pd.read_csv(io.StringIO("\n".join([header] + buf)))
            df = df.dropna(subset=["Scorer"])
            out[(comp, side)] = df
    for l in lines:
        s = l.strip(); low = s.lower()
        if "champions league" in low:          # flush the previous comp's buffer FIRST
            flush(); comp, side, header, buf = "Champions League", None, None, []
        elif "süper lig" in low:
            flush(); comp, side, header, buf = "Süper Lig", None, None, []
        elif low.startswith("goal scored") or low.startswith("goals scored"):
            flush(); side, header, buf = "For", None, []
        elif low.startswith("goal against") or low.startswith("goals against"):
            flush(); side, header, buf = "Against", None, []
        elif s.startswith("Rk,"):
            header = l; buf = []
        elif header and s and s[0].isdigit():
            buf.append(l)
    flush()
    return out


def parse_standard(path):
    with open(path, encoding="utf-8-sig") as f:
        lines = [l.rstrip("\n") for l in f]
    out, comp, header, buf = {}, None, None, []
    def flush():
        if comp and header and buf:
            df = pd.read_csv(io.StringIO("\n".join([header] + buf)))
            df = df[~df["Player"].isin(["Squad Total", "Opponent Total"])].dropna(subset=["Min"])
            out[comp] = df
    for l in lines:
        s = l.strip()
        if s in ("Süper Lig", "Champions League"):
            flush(); comp, header, buf = s, None, []
        elif s.startswith("Player,"):
            header = l; buf = []
        elif header and s and not s.startswith(",") and "Total" not in s:
            buf.append(l)
    flush()
    return out


def minute_bucket(minute_str):
    s = str(minute_str).strip()
    add = 0
    if "+" in s:
        base, add = s.split("+"); base = int(base); add = int(add)
    else:
        base = int(float(s))
    if base > 90:
        return "延長", base
    if base <= 45:
        if base == 45 and add > 0:
            return "45+", 45
        return ("1-15" if base <= 15 else "16-30" if base <= 30 else "31-45"), base
    if base == 90 and add > 0:
        return "90+", 90
    return ("46-60" if base <= 60 else "61-75" if base <= 75 else "76-90"), base


BUCKETS = ["1-15", "16-30", "31-45", "45+", "46-60", "61-75", "76-90", "90+", "延長"]


# ---------------------------------------------------------------- load
fx = parse_fixtures(os.path.join(DATA, "raw_fixtures.csv"))
shoot = parse_matchlog(os.path.join(DATA, "raw_shooting.csv"))
misc = parse_matchlog(os.path.join(DATA, "raw_misc.csv"))
logs = parse_goallogs(os.path.join(DATA, "raw_goallogs.csv"))
std = parse_standard(os.path.join(DATA, "raw_standard.csv"))

res = {"record": {}, "attack": {}, "defense": {}, "style": {}, "timing": {},
       "shotdiff": {}}

for comp in COMPS:
    gp = GP[comp]
    f = fx[comp]
    sf = shoot[(comp, "For")]; sa = shoot[(comp, "Against")]
    mf = misc[(comp, "For")]
    for c in ["GF", "GA", "Poss"]:
        f[c] = pd.to_numeric(f[c], errors="coerce")
    for c in ["Gls", "Sh", "SoT", "PK"]:
        sf[c] = pd.to_numeric(sf[c], errors="coerce"); sa[c] = pd.to_numeric(sa[c], errors="coerce")
    for c in ["CrdY", "CrdR", "Fls", "Off", "Crs"]:
        mf[c] = pd.to_numeric(mf[c], errors="coerce")

    gf, ga = int(f["GF"].sum()), int(f["GA"].sum())
    w = int((f["Result"] == "W").sum()); d = int((f["Result"] == "D").sum()); l = int((f["Result"] == "L").sum())
    res["record"][comp] = {"gp": gp, "W": w, "D": d, "L": l, "pts": w * 3 + d,
                           "gf": gf, "ga": ga}
    res["attack"][comp] = {
        "goals": gf, "gpg": round(gf / gp, 2),
        "shots": int(sf["Sh"].sum()), "shots_pg": round(sf["Sh"].sum() / gp, 1),
        "sot_pct": round(100 * sf["SoT"].sum() / sf["Sh"].sum(), 1),
        "conv": round(gf / sf["Sh"].sum(), 3), "pk": int(sf["PK"].sum()),
        "poss": round(f["Poss"].mean(), 1),
    }
    res["defense"][comp] = {
        "conceded": ga, "cpg": round(ga / gp, 2),
        "opp_shots": int(sa["Sh"].sum()), "opp_shots_pg": round(sa["Sh"].sum() / gp, 1),
        "opp_conv": round(ga / sa["Sh"].sum(), 3),
    }
    res["shotdiff"][comp] = round(sf["Sh"].sum() / gp - sa["Sh"].sum() / gp, 1)
    res["style"][comp] = {
        "poss": round(f["Poss"].mean(), 1),
        "crosses_pg": round(mf["Crs"].sum() / gp, 1),
        "fouls_pg": round(mf["Fls"].sum() / gp, 1),
        "cards_pg": round((mf["CrdY"].sum() + mf["CrdR"].sum()) / gp, 2),
        "offsides_pg": round(mf["Off"].sum() / gp, 1),
    }
    # timing
    trow = {}
    for side in ["For", "Against"]:
        gl = logs[(comp, side)]
        buckets = [minute_bucket(m)[0] for m in gl["Minute"]]
        vals = [minute_bucket(m)[1] for m in gl["Minute"]]
        cnt = pd.Series(buckets).value_counts().reindex(BUCKETS).fillna(0).astype(int)
        trow[side] = {"buckets": cnt.to_dict(), "avg": round(float(np.mean(vals)), 1),
                      "late75": round(float(np.mean([v >= 75 for v in vals])), 3),
                      "n": len(gl)}
    res["timing"][comp] = trow

# scorers (from goal logs, exclude own goals)
def scorers(comp):
    gl = logs[(comp, "For")].copy()
    gl = gl[~gl["Notes"].astype(str).str.contains("Own Goal", na=False)]
    return gl["Scorer"].value_counts()

res["scorers"] = {c: scorers(c).head(8).to_dict() for c in COMPS}

# per-match shot differential series
shotdiff_series = {}
for comp in COMPS:
    sf = shoot[(comp, "For")].reset_index(drop=True)
    sa = shoot[(comp, "Against")].reset_index(drop=True)
    shotdiff_series[comp] = (pd.to_numeric(sf["Sh"], errors="coerce") -
                             pd.to_numeric(sa["Sh"], errors="coerce")).tolist()

# ================================================================ CHARTS
def small_multiples(metrics, sl, cl, suptitle, fname, fmts):
    """One mini bar-pair (Lig gold vs CL red) per metric, each with its own y-scale."""
    n = len(metrics)
    fig, axes = plt.subplots(1, n, figsize=(2.15 * n, 3.7))
    if n == 1:
        axes = [axes]
    for ax, m, a, b, fmt in zip(axes, metrics, sl, cl, fmts):
        ax.bar(["リーグ", "CL"], [a, b], color=[GOLD, DRED], width=0.62)
        ax.set_ylim(0, max(a, b) * 1.28)
        for x, v in zip([0, 1], [a, b]):
            ax.text(x, v, fmt.format(v), ha="center", va="bottom", fontsize=9.5, fontweight="bold")
        ax.set_title(m, fontsize=10.5)
        ax.tick_params(labelsize=9)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
    fig.suptitle(suptitle, fontsize=13, y=1.03)
    plt.tight_layout()
    plt.savefig(os.path.join(FIG, fname), dpi=150, bbox_inches="tight")
    plt.close()


# fig1: attack
A = res["attack"]
small_multiples(
    ["得点 / 試合", "シュート / 試合", "枠内率 (%)", "決定率 (G/Sh)"],
    [A["Süper Lig"]["gpg"], A["Süper Lig"]["shots_pg"], A["Süper Lig"]["sot_pct"], A["Süper Lig"]["conv"]],
    [A["Champions League"]["gpg"], A["Champions League"]["shots_pg"], A["Champions League"]["sot_pct"], A["Champions League"]["conv"]],
    "① 攻撃プロファイル：リーグ vs チャンピオンズリーグ", "fig1_attack.png",
    ["{:.2f}", "{:.1f}", "{:.1f}", "{:.2f}"])

# fig2: defense
D = res["defense"]
small_multiples(
    ["失点 / 試合", "被シュート / 試合", "被決定率 (G/Sh)"],
    [D["Süper Lig"]["cpg"], D["Süper Lig"]["opp_shots_pg"], D["Süper Lig"]["opp_conv"]],
    [D["Champions League"]["cpg"], D["Champions League"]["opp_shots_pg"], D["Champions League"]["opp_conv"]],
    "② 守備プロファイル：リーグ vs チャンピオンズリーグ", "fig2_defense.png",
    ["{:.2f}", "{:.1f}", "{:.3f}"])

# fig3: shot dominance per match
fig, axes = plt.subplots(1, 2, figsize=(10.4, 4.6), gridspec_kw={"width_ratios": [34, 12]})
for ax, comp in zip(axes, COMPS):
    vals = shotdiff_series[comp]
    colors = [TEAL if v >= 0 else REDX for v in vals]
    ax.bar(range(len(vals)), vals, color=colors)
    m = np.nanmean(vals)
    ax.axhline(m, color=CCOL[comp], lw=2, ls="--", label=f"平均 {m:+.1f}")
    ax.axhline(0, color="#333", lw=0.6)
    ax.set_title(f"{comp}", fontsize=11); ax.set_xlabel("試合"); ax.legend(fontsize=9)
    ax.set_ylabel("シュート差（自 − 相手）")
fig.suptitle("③ シュート支配力：1試合ごとの (自シュート − 被シュート)", fontsize=12.5, y=1.02)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig3_shotdiff.png"), dpi=150, bbox_inches="tight"); plt.close()

# fig4: goal timing (scored vs conceded), one panel per comp
fig, axes = plt.subplots(1, 2, figsize=(11, 4.4), sharey=True)
xb = np.arange(len(BUCKETS)); w = 0.4
for ax, comp in zip(axes, COMPS):
    sc = [res["timing"][comp]["For"]["buckets"][b] for b in BUCKETS]
    cc = [res["timing"][comp]["Against"]["buckets"][b] for b in BUCKETS]
    ax.bar(xb - w/2, sc, w, label=f"得点 (平均{res['timing'][comp]['For']['avg']}分)", color=CCOL[comp])
    ax.bar(xb + w/2, cc, w, label=f"失点 (平均{res['timing'][comp]['Against']['avg']}分)", color=GREY)
    ax.set_xticks(xb); ax.set_xticklabels(BUCKETS, fontsize=7.5, rotation=45)
    ax.set_title(f"{comp}", fontsize=11); ax.legend(fontsize=8.5)
axes[0].set_ylabel("ゴール数")
fig.suptitle("④ ゴールの時間帯：得点 vs 失点（ゴールログより）", fontsize=12.5, y=1.02)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig4_timing.png"), dpi=150, bbox_inches="tight"); plt.close()

# fig5: style & discipline
S = res["style"]
small_multiples(
    ["ポゼッション (%)", "クロス / 試合", "ファウル / 試合", "カード / 試合", "オフサイド / 試合"],
    [S["Süper Lig"]["poss"], S["Süper Lig"]["crosses_pg"], S["Süper Lig"]["fouls_pg"], S["Süper Lig"]["cards_pg"], S["Süper Lig"]["offsides_pg"]],
    [S["Champions League"]["poss"], S["Champions League"]["crosses_pg"], S["Champions League"]["fouls_pg"], S["Champions League"]["cards_pg"], S["Champions League"]["offsides_pg"]],
    "⑤ スタイルと規律：リーグ vs チャンピオンズリーグ", "fig5_style.png",
    ["{:.1f}", "{:.1f}", "{:.1f}", "{:.2f}", "{:.1f}"])

# fig6: scorers (SL vs CL stacked)
allp = {}
for comp in COMPS:
    for p, n in res["scorers"][comp].items():
        allp.setdefault(p, {})[comp] = n
order = sorted(allp, key=lambda p: -(allp[p].get("Süper Lig", 0) + allp[p].get("Champions League", 0)))[:9]
fig, ax = plt.subplots(figsize=(8.8, 5.2))
sl = [allp[p].get("Süper Lig", 0) for p in order]
cl = [allp[p].get("Champions League", 0) for p in order]
y = np.arange(len(order))[::-1]
ax.barh(y, sl, color=GOLD, label="Süper Lig")
ax.barh(y, cl, left=sl, color=DRED, label="Champions League")
ax.set_yticks(y); ax.set_yticklabels(order, fontsize=9)
for yi, p in zip(y, order):
    tot = allp[p].get("Süper Lig", 0) + allp[p].get("Champions League", 0)
    ax.text(tot + 0.1, yi, str(tot), va="center", fontsize=9, fontweight="bold")
ax.set_xlabel("ゴール数（PK・OG除く／ログ集計）")
ax.set_title("⑥ 得点者：リーグ + CL", fontsize=12); ax.legend(fontsize=9, loc="lower right")
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig6_scorers.png"), dpi=150, bbox_inches="tight"); plt.close()

with open(os.path.join(DATA, "results_gala.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2, default=str)

print("RECORD:", res["record"])
print("ATTACK:", res["attack"])
print("DEFENSE:", res["defense"])
print("SHOTDIFF:", res["shotdiff"])
print("STYLE:", res["style"])
for c in COMPS:
    print(f"TIMING {c}: scored avg {res['timing'][c]['For']['avg']} late75 {res['timing'][c]['For']['late75']} | "
          f"conceded avg {res['timing'][c]['Against']['avg']}")
print("SCORERS SL:", list(res["scorers"]["Süper Lig"].items())[:5])
print("Charts + results_gala.json written.")
