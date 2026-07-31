# -*- coding: utf-8 -*-
"""
14_osimhen_onoff.py — Osimhen ON/OFF analysis (Galatasaray 2025-26 Süper Lig).
Analogous to the LeBron on/off piece: split the team's 34 league matches into
"Osimhen played" (22) vs "Osimhen missed" (12) using his match log, and compare the
team's attacking output. Also quantifies Osimhen's own contribution (G/A/shots/involvement).

Match-LEVEL split (not minute-level on-pitch/off-pitch — that data isn't available).
Outputs fig/onoff_*.png + data/results_osimhen.json.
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

for fp in [r"C:\Windows\Fonts\meiryo.ttc", r"C:\Windows\Fonts\YuGothM.ttc"]:
    if os.path.exists(fp):
        font_manager.fontManager.addfont(fp)
        matplotlib.rcParams["font.family"] = font_manager.FontProperties(fname=fp).get_name()
        break
matplotlib.rcParams["axes.unicode_minus"] = False

ON_C = "#E1A100"    # Osimhen ON = gold
OFF_C = "#8a8f98"   # OFF = grey
DRED = "#7A1128"; GREEN = "#2a9d8f"; NAVY = "#1f3b57"
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def parse_fixtures(path):
    with open(path, encoding="utf-8-sig") as f:
        lines = [l.rstrip("\n") for l in f]
    out, comp, buf, header = {}, None, [], None
    def flush():
        if comp and header and buf:
            df = pd.read_csv(io.StringIO("\n".join([header] + buf))).dropna(subset=["Date", "Opponent"])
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
    flush()
    return out


def parse_osimhen(path):
    with open(path, encoding="utf-8-sig") as f:
        lines = [l.rstrip("\n") for l in f]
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
    flush()
    return out


# ---------------------------------------------------------------- load
fx = parse_fixtures(os.path.join(DATA, "raw_fixtures.csv"))["Süper Lig"]
sf = parse_matchlog(os.path.join(DATA, "raw_shooting.csv"))[("Süper Lig", "For")]
sa = parse_matchlog(os.path.join(DATA, "raw_shooting.csv"))[("Süper Lig", "Against")]
osi = parse_osimhen(os.path.join(DATA, "raw_osimhen_matchlog.csv"))["Süper Lig"]

for df in (fx,):
    for c in ["GF", "GA", "Poss"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
for c in ["Sh", "SoT"]:
    sf[c] = pd.to_numeric(sf[c], errors="coerce")
    sa[c] = pd.to_numeric(sa[c], errors="coerce")
for c in ["Min", "Gls", "Ast", "Sh", "SoT", "PK"]:
    osi[c] = pd.to_numeric(osi[c], errors="coerce")

# team per-match table
team = fx[["Date", "Venue", "Result", "GF", "GA", "Poss", "Opponent"]].copy()
team = team.merge(sf[["Date", "Sh", "SoT"]].rename(columns={"Sh": "team_Sh", "SoT": "team_SoT"}), on="Date", how="left")
team = team.merge(sa[["Date", "Sh"]].rename(columns={"Sh": "opp_Sh"}), on="Date", how="left")

on_dates = set(osi["Date"])
team["ON"] = team["Date"].isin(on_dates)

# ---------------------------------------------------------------- aggregate ON vs OFF
def agg(sub):
    n = len(sub)
    w = int((sub["Result"] == "W").sum()); d = int((sub["Result"] == "D").sum()); l = int((sub["Result"] == "L").sum())
    return {
        "matches": n, "W": w, "D": d, "L": l, "ppg": round((w * 3 + d) / n, 2),
        "gf": int(sub["GF"].sum()), "gf_pg": round(sub["GF"].sum() / n, 2),
        "ga": int(sub["GA"].sum()), "ga_pg": round(sub["GA"].sum() / n, 2),
        "sh_pg": round(sub["team_Sh"].sum() / n, 1),
        "sot_pg": round(sub["team_SoT"].sum() / n, 1),
        "conv": round(sub["GF"].sum() / sub["team_Sh"].sum(), 3),
        "poss": round(sub["Poss"].mean(), 1),
        "win_pct": round(w / n, 3),
    }

ON = agg(team[team["ON"]]); OFF = agg(team[~team["ON"]])

# Osimhen contribution in ON matches
osi_g, osi_a = int(osi["Gls"].sum()), int(osi["Ast"].sum())
osi_sh, osi_sot = int(osi["Sh"].sum()), int(osi["SoT"].sum())
team_gf_on = team[team["ON"]]["GF"].sum()
team_sh_on = team[team["ON"]]["team_Sh"].sum()
involvement = round((osi_g + osi_a) / team_gf_on, 3)
goal_share = round(osi_g / team_gf_on, 3)
shot_share = round(osi_sh / team_sh_on, 3)

res = {
    "ON": ON, "OFF": OFF,
    "drop": {
        "gf_pg_pct": round(100 * (ON["gf_pg"] - OFF["gf_pg"]) / ON["gf_pg"], 1),
        "conv_pct": round(100 * (ON["conv"] - OFF["conv"]) / ON["conv"], 1),
        "ppg_pct": round(100 * (ON["ppg"] - OFF["ppg"]) / ON["ppg"], 1),
    },
    "osimhen": {
        "matches": int(len(osi)), "starts": int((osi["Start"] == "Y").sum()),
        "min": int(osi["Min"].sum()), "goals": osi_g, "assists": osi_a,
        "ga": osi_g + osi_a, "shots": osi_sh, "sot": osi_sot,
        "goals_per90": round(osi_g / (osi["Min"].sum() / 90), 2),
        "involvement_pct": involvement, "goal_share": goal_share, "shot_share": shot_share,
        "team_gf_on": int(team_gf_on),
    },
}

# ================================================================ CHARTS
def sm(metrics, on_vals, off_vals, suptitle, fname, fmts):
    n = len(metrics)
    fig, axes = plt.subplots(1, n, figsize=(2.2 * n, 3.8))
    if n == 1:
        axes = [axes]
    for ax, m, a, b, fmt in zip(axes, metrics, on_vals, off_vals, fmts):
        ax.bar(["オシムヘン\nあり", "なし"], [a, b], color=[ON_C, OFF_C], width=0.62)
        ax.set_ylim(0, max(a, b) * 1.3)
        for x, v in zip([0, 1], [a, b]):
            ax.text(x, v, fmt.format(v), ha="center", va="bottom", fontsize=10, fontweight="bold")
        ax.set_title(m, fontsize=10.5)
        ax.tick_params(labelsize=8.5)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
    fig.suptitle(suptitle, fontsize=13, y=1.04)
    plt.tight_layout(); plt.savefig(os.path.join(FIG, fname), dpi=150, bbox_inches="tight"); plt.close()


# fig1: team attacking output ON vs OFF
sm(["得点 / 試合", "シュート / 試合", "決定率 (G/Sh)", "勝点 / 試合"],
   [ON["gf_pg"], ON["sh_pg"], ON["conv"], ON["ppg"]],
   [OFF["gf_pg"], OFF["sh_pg"], OFF["conv"], OFF["ppg"]],
   "① チームの攻撃：オシムヘンあり (22試合) vs なし (12試合)", "onoff_fig1_team.png",
   ["{:.2f}", "{:.1f}", "{:.3f}", "{:.2f}"])

# fig2: results split (W/D/L %) ON vs OFF
fig, ax = plt.subplots(figsize=(7.2, 3.4))
groups = ["あり (22)", "なし (12)"]
W = [ON["win_pct"], OFF["win_pct"]]
Dd = [ON["D"] / ON["matches"], OFF["D"] / OFF["matches"]]
L = [ON["L"] / ON["matches"], OFF["L"] / OFF["matches"]]
y = np.arange(2)[::-1]
ax.barh(y, W, color=GREEN, label=f"勝")
ax.barh(y, Dd, left=W, color="#c9c9c9", label="分")
ax.barh(y, L, left=[W[i] + Dd[i] for i in range(2)], color=DRED, label="敗")
ax.set_yticks(y); ax.set_yticklabels(groups, fontsize=10)
for i, yi in zip(range(2), y):
    ax.text(W[i] / 2, yi, f"{ON['W'] if i==0 else OFF['W']}勝", ha="center", va="center", color="w", fontsize=9)
ax.set_xlim(0, 1); ax.set_xlabel("試合割合")
ax.set_title("② 勝敗の内訳：オシムヘンあり vs なし", fontsize=12)
ax.legend(fontsize=9, ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.18))
plt.tight_layout(); plt.savefig(os.path.join(FIG, "onoff_fig2_results.png"), dpi=150, bbox_inches="tight"); plt.close()

# fig3: Osimhen contribution — his share of goals in ON matches + shot share
fig, ax = plt.subplots(1, 2, figsize=(9.4, 4.0))
# left: goals in ON matches split
o = res["osimhen"]
parts = [o["goals"], o["assists"], team_gf_on - o["goals"] - o["assists"]]
labels = [f"オシムヘン得点\n{o['goals']}", f"オシムヘンアシスト\n{o['assists']}",
          f"その他\n{int(parts[2])}"]
ax[0].pie(parts, labels=labels, colors=[ON_C, "#f0c96b", "#d9dbe0"], autopct="%1.0f%%",
          startangle=90, textprops={"fontsize": 9})
ax[0].set_title(f"あり試合の全{int(team_gf_on)}得点への関与\n(関与率 {o['involvement_pct']*100:.0f}%)", fontsize=11)
# right: his per-game output
mets = ["得点", "アシスト", "シュート", "枠内"]
per90 = [o["goals"], o["assists"], o["shots"], o["sot"]]
pg = [round(v / o["matches"], 2) for v in per90]
ax[1].bar(mets, pg, color=[ON_C, "#f0c96b", NAVY, "#4d7ea8"])
for i, v in enumerate(pg):
    ax[1].text(i, v, f"{v}", ha="center", va="bottom", fontsize=9.5, fontweight="bold")
ax[1].set_ylim(0, max(pg) * 1.25)
ax[1].set_title("オシムヘンの1試合平均 (出場22試合)", fontsize=11)
fig.suptitle("③ オシムヘンの貢献度", fontsize=13, y=1.03)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "onoff_fig3_contribution.png"), dpi=150, bbox_inches="tight"); plt.close()

# fig4: per-match team goals over season, colored ON/OFF
fig, ax = plt.subplots(figsize=(10.2, 3.6))
t = team.reset_index(drop=True)
colors = [ON_C if on else OFF_C for on in t["ON"]]
ax.bar(range(len(t)), t["GF"], color=colors)
ax.axhline(ON["gf_pg"], color=ON_C, ls="--", lw=1.4, label=f"あり平均 {ON['gf_pg']}")
ax.axhline(OFF["gf_pg"], color=OFF_C, ls="--", lw=1.4, label=f"なし平均 {OFF['gf_pg']}")
ax.set_xlabel("スュペル・リグ 第1〜34節"); ax.set_ylabel("チーム得点")
ax.set_title("④ 試合ごとのチーム得点（金＝オシムヘンあり／灰＝なし）", fontsize=12)
ax.legend(fontsize=9, loc="upper right")
plt.tight_layout(); plt.savefig(os.path.join(FIG, "onoff_fig4_timeline.png"), dpi=150, bbox_inches="tight"); plt.close()

with open(os.path.join(DATA, "results_osimhen.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2, default=str)

print("ON :", ON)
print("OFF:", OFF)
print("DROP:", res["drop"])
print("OSIMHEN:", res["osimhen"])
print("Charts + results_osimhen.json written.")
