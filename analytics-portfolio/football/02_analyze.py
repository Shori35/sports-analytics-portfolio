# -*- coding: utf-8 -*-
"""
02_analyze.py — Finishing analysis for the 2022 World Cup: actual goals vs xG.

Metric: gap = G - xG.  gap > 0 = overperformed the chances (clinical finishing OR
luck); gap < 0 = underperformed.  We look at the tournament as a whole, at team and
player level, and then test whether finishing over/under-performance PERSISTS from the
group stage into the knockout rounds (skill) or regresses toward zero (luck/variance).

Outputs: charts to fig/ and computed numbers to data/results.json (consumed by the report).
"""
import os, json, warnings
warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
FIG = os.path.join(HERE, "fig")
os.makedirs(FIG, exist_ok=True)

# --- Japanese-capable font for charts (Meiryo, per portfolio convention) ---
for fp in [r"C:\Windows\Fonts\meiryo.ttc", r"C:\Windows\Fonts\YuGothM.ttc"]:
    if os.path.exists(fp):
        font_manager.fontManager.addfont(fp)
        matplotlib.rcParams["font.family"] = font_manager.FontProperties(fname=fp).get_name()
        break
matplotlib.rcParams["axes.unicode_minus"] = False

NAVY = "#1f3b57"; ORANGE = "#e07a3f"; TEAL = "#2a9d8f"; GREY = "#9aa5b1"; RED = "#c0453b"

# StatsBomb stores legal full names; map the well-known finishers to their common names
# (matched by a distinctive substring, first hit wins).
NAME_MAP = [
    ("Mbapp", "Mbappé"), ("Messi", "Messi"), ("Julián Álvarez", "J. Álvarez"),
    ("Richarlison", "Richarlison"), ("Gonçalo", "G. Ramos"), ("Valencia", "E. Valencia"),
    ("Giroud", "Giroud"), ("Mitrović", "Mitrović"), ("Lautaro", "Lautaro Martínez"),
    ("Lukaku", "Lukaku"), ("Lewandowski", "Lewandowski"), ("Ronaldo", "Ronaldo"),
    ("Sarr", "Sarr"), ("Embolo", "Embolo"), ("Kane", "Kane"), ("Neymar", "Neymar"),
    ("Vinícius", "Vinícius Jr."), ("Rodrygo", "Rodrygo"), ("Kramarić", "Kramarić"),
    ("Depay", "Depay"), ("Gakpo", "Gakpo"), ("Saka", "Saka"), ("Rashford", "Rashford"),
    ("Morata", "Morata"), ("Musiala", "Musiala"), ("Füllkrug", "Füllkrug"),
    ("Gavi", "Gavi"), ("Kolo Muani", "Kolo Muani"), ("Bruno", "B. Fernandes"),
]


def display_name(full):
    for key, short in NAME_MAP:
        if key in full:
            return short
    return full.split()[-1]  # fallback: last token

df_all = pd.read_csv(os.path.join(DATA, "wc2022_shots.csv"))
df_all["xg"] = pd.to_numeric(df_all["xg"], errors="coerce").fillna(0.0)

# Finishing SKILL is measured on NON-PENALTY shots (npG vs npxG). In-game penalties
# (~0.79 xG each) measure a different skill and otherwise flatter penalty-takers — e.g.
# Messi's finishing "overperformance" at WC2022 is almost entirely penalties. So the
# whole finishing analysis below uses df (non-penalty); penalties are reported for context.
df = df_all[df_all["type"] != "Penalty"].copy()

res = {}

# --- Monte Carlo finishing significance: goals ~ sum of independent Bernoulli(xg) ---
# For any set of shots, is the observed over/under-performance beyond what chance (the xG model
# itself) would produce? We simulate each shot as a coin-flip weighted by its xG, S times.
_rng = np.random.default_rng(42)
_S = 20000


def finish_sig(xg_arr, obs_goals):
    """Return (two-sided p-value, 5th, 95th pct of simulated gap) for a set of shot xGs."""
    xg_arr = np.asarray(xg_arr, dtype=float)
    if len(xg_arr) == 0:
        return 1.0, 0.0, 0.0
    draws = (_rng.random((_S, len(xg_arr))) < xg_arr).sum(axis=1)
    exp = float(xg_arr.sum())
    p = min(1.0, 2.0 * min(float(np.mean(draws >= obs_goals)), float(np.mean(draws <= obs_goals))))
    lo, hi = np.percentile(draws - exp, [5, 95])
    return float(p), float(lo), float(hi)

# ---------------------------------------------------------------- tournament totals
# Primary = non-penalty (finishing). Also keep all-shots totals for context.
tot_g, tot_xg, n_shots = int(df["goal"].sum()), float(df["xg"].sum()), len(df)
res["tournament"] = {"shots": n_shots, "goals": tot_g, "xg": round(tot_xg, 1),
                     "gap": round(tot_g - tot_xg, 1),
                     "conv_rate": round(tot_g / n_shots, 3),
                     "avg_xg_per_shot": round(tot_xg / n_shots, 3),
                     "basis": "non-penalty"}
res["tournament_all"] = {"shots": len(df_all), "goals": int(df_all["goal"].sum()),
                         "xg": round(float(df_all["xg"].sum()), 1),
                         "gap": round(float(df_all["goal"].sum() - df_all["xg"].sum()), 1)}

# tournament-total finishing significance (is +gap beyond chance across all non-pen shots?)
_tdraws = (_rng.random((_S, n_shots)) < df["xg"].values).sum(axis=1)
res["tournament"]["sim_mean"] = round(float(_tdraws.mean()), 1)
res["tournament"]["sim_ci"] = [round(float(np.percentile(_tdraws, 2.5))),
                               round(float(np.percentile(_tdraws, 97.5)))]
res["tournament"]["sim_p"] = round(min(1.0, 2.0 * min(float(np.mean(_tdraws >= tot_g)),
                                                       float(np.mean(_tdraws <= tot_g)))), 4)

# penalties for context (each in-game pen ~0.79 xG, distorts finishing)
pens = df_all[df_all["type"] == "Penalty"]
res["penalties"] = {"n": int(len(pens)), "goals": int(pens["goal"].sum()),
                    "xg": round(float(pens["xg"].sum()), 1)}

# ---------------------------------------------------------------- team level
team = (df.groupby("team")
          .agg(shots=("goal", "size"), G=("goal", "sum"), xG=("xg", "sum"))
          .reset_index())
team["gap_exact"] = team["G"] - team["xG"]
team["xG"] = team["xG"].round(2)
team["gap"] = (team["G"] - team["xG"]).round(2)
# per-team finishing significance
xg_by_team = {k: g["xg"].values for k, g in df.groupby("team")}
_ts = [finish_sig(xg_by_team[t], gg) for t, gg in zip(team["team"], team["G"])]
team["p_finish"] = [round(s[0], 4) for s in _ts]
team["sig"] = [bool(ge < s[1] or ge > s[2]) for ge, s in zip(team["gap_exact"], _ts)]
team = team.drop(columns=["gap_exact"]).sort_values("gap", ascending=False).reset_index(drop=True)
res["team_over"] = team.head(6).to_dict("records")
res["team_under"] = team.tail(6).sort_values("gap").to_dict("records")
res["n_sig_teams"] = int(team["sig"].sum())

# ---------------------------------------------------------------- player level (min xG)
MIN_XG = 1.0  # non-penalty xG threshold (28 players qualify)
pl = (df.groupby(["player", "team"])
        .agg(shots=("goal", "size"), G=("goal", "sum"), xG=("xg", "sum"))
        .reset_index())
pl = pl[pl["xG"] >= MIN_XG].copy()
pl["gap_exact"] = pl["G"] - pl["xG"]
pl["xG"] = pl["xG"].round(2)
pl["gap"] = (pl["G"] - pl["xG"]).round(2)
# per-player finishing significance (Monte Carlo on each player's own shot xGs)
xg_by_player = {k: g["xg"].values for k, g in df.groupby("player")}
_ps = [finish_sig(xg_by_player[p], gg) for p, gg in zip(pl["player"], pl["G"])]
pl["p_finish"] = [round(s[0], 4) for s in _ps]
pl["band_lo"] = [round(s[1], 2) for s in _ps]
pl["band_hi"] = [round(s[2], 2) for s in _ps]
pl["sig"] = [bool(ge < s[1] or ge > s[2]) for ge, s in zip(pl["gap_exact"], _ps)]
pl = pl.drop(columns=["gap_exact"]).sort_values("gap", ascending=False).reset_index(drop=True)
pl["name"] = pl["player"].map(display_name)
res["min_xg"] = MIN_XG
res["player_over"] = pl.head(8).to_dict("records")
res["player_under"] = pl.tail(8).sort_values("gap").to_dict("records")
res["n_players_qualified"] = int(len(pl))
res["n_sig_over"] = int(((pl["gap"] > 0) & pl["sig"]).sum())
res["n_sig_under"] = int(((pl["gap"] < 0) & pl["sig"]).sum())

# ---------------------------------------------------------------- PERSISTENCE test
# For teams that reached the knockout rounds, does group-stage finishing gap predict
# knockout finishing gap?  Use per-shot gap (gap / shots) to control for volume.
def phase_table(phase):
    t = (df[df["phase"] == phase].groupby("team")
         .agg(shots=("goal", "size"), G=("goal", "sum"), xG=("xg", "sum")).reset_index())
    t["gap_per_shot"] = (t["G"] - t["xG"]) / t["shots"]
    return t

g_tab = phase_table("Group").set_index("team")
k_tab = phase_table("Knockout").set_index("team")
merged = g_tab.join(k_tab, lsuffix="_grp", rsuffix="_ko", how="inner").dropna(
    subset=["gap_per_shot_grp", "gap_per_shot_ko"])
merged = merged[merged["shots_grp"] >= 8]  # need a minimally stable group-stage sample

r_pers, p_pers = stats.pearsonr(merged["gap_per_shot_grp"], merged["gap_per_shot_ko"])
res["persistence"] = {
    "n_teams": int(len(merged)),
    "r": round(float(r_pers), 3),
    "p": round(float(p_pers), 3),
    "min_group_shots": 8,
}

# Regression-to-mean framing: split group teams into terciles by group gap_per_shot,
# then see mean knockout gap_per_shot of each tercile.
merged = merged.sort_values("gap_per_shot_grp").reset_index()
idx = np.array_split(np.arange(len(merged)), 3)
terciles = [merged.iloc[ix] for ix in idx]
res["terciles"] = {
    lbl: {"grp": round(float(t["gap_per_shot_grp"].mean()), 3),
          "ko": round(float(t["gap_per_shot_ko"].mean()), 3),
          "n": int(len(t))}
    for lbl, t in zip(["under", "mid", "over"], terciles)
}
merged = merged.set_index("team")

# ================================================================ CHARTS
# Fig 1: tournament G vs xG + conversion context (two panels)
fig, ax = plt.subplots(1, 2, figsize=(9.2, 3.6))
ax[0].bar(["xG (期待)", "実際の得点"], [tot_xg, tot_g], color=[GREY, NAVY], width=0.6)
ax[0].set_ylim(0, max(tot_g, tot_xg) * 1.18)
for i, v in enumerate([tot_xg, tot_g]):
    ax[0].text(i, v + max(tot_g, tot_xg) * 0.02, f"{v:.0f}", ha="center", fontweight="bold")
ax[0].set_title("大会全体：xG vs 得点（PK除く）", fontsize=11)
ax[0].set_ylabel("得点数")
ph = df.groupby("phase").agg(G=("goal", "sum"), xG=("xg", "sum"))
ph = ph.reindex(["Group", "Knockout"])
x = np.arange(2); w = 0.36
ax[1].bar(x - w/2, ph["xG"], w, label="xG", color=GREY)
ax[1].bar(x + w/2, ph["G"], w, label="得点", color=ORANGE)
ax[1].set_xticks(x); ax[1].set_xticklabels(["グループ", "決勝T"])
ax[1].set_title("局面別：xG vs 得点（PK除く）", fontsize=11); ax[1].legend(fontsize=9)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig1_overview.png"), dpi=150,
                                bbox_inches="tight"); plt.close()

# Fig 2: team over/underperformance (diverging bars)
tt = pd.concat([team.head(8), team.tail(8)]).drop_duplicates("team")
tt = tt.sort_values("gap")
colors = [TEAL if g >= 0 else RED for g in tt["gap"]]
fig, ax = plt.subplots(figsize=(8.4, 5.2))
ax.barh(tt["team"], tt["gap"], color=colors)
ax.axvline(0, color="#333", lw=0.8)
ax.set_xlabel("得点 − xG（PK除く／プラス＝xG以上に決めた）")
ax.set_title("チーム別 フィニッシュ収支（PK除く・上位下位）", fontsize=12)
for y, (g, ) in enumerate(zip(tt["gap"])):
    ax.text(g + (0.15 if g >= 0 else -0.15), y, f"{g:+.1f}",
            va="center", ha="left" if g >= 0 else "right", fontsize=8.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig2_teams.png"), dpi=150,
                                bbox_inches="tight"); plt.close()

# Fig 3: player over/underperformance
pp = pd.concat([pl.head(8), pl.tail(8)]).drop_duplicates(["player", "team"])
pp = pp.sort_values("gap")
labels = [f"{display_name(p)} ({t})" for p, t in zip(pp["player"], pp["team"])]
colors = [TEAL if g >= 0 else RED for g in pp["gap"]]
fig, ax = plt.subplots(figsize=(8.6, 5.6))
ax.barh(range(len(pp)), pp["gap"], color=colors)
ax.set_yticks(range(len(pp))); ax.set_yticklabels(labels, fontsize=8.5)
ax.axvline(0, color="#333", lw=0.8)
ax.set_xlabel("得点 − xG（PK除く）")
ax.set_title(f"選手別 フィニッシュ収支（PK除く・npxG≥{MIN_XG}, 上位下位8名）", fontsize=12)
for y, g in enumerate(pp["gap"]):
    ax.text(g + (0.1 if g >= 0 else -0.1), y, f"{g:+.1f}",
            va="center", ha="left" if g >= 0 else "right", fontsize=8)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig3_players.png"), dpi=150,
                                bbox_inches="tight"); plt.close()

# Fig 4: persistence scatter (group vs knockout gap per shot)
fig, ax = plt.subplots(figsize=(6.6, 5.4))
ax.scatter(merged["gap_per_shot_grp"], merged["gap_per_shot_ko"],
           s=merged["shots_ko"] * 6, color=NAVY, alpha=0.7, edgecolor="w")
for team_name, row in merged.iterrows():
    ax.annotate(team_name, (row["gap_per_shot_grp"], row["gap_per_shot_ko"]),
                fontsize=7.5, xytext=(4, 3), textcoords="offset points")
ax.axhline(0, color=GREY, lw=0.7); ax.axvline(0, color=GREY, lw=0.7)
# regression line
b, a = np.polyfit(merged["gap_per_shot_grp"], merged["gap_per_shot_ko"], 1)
xs = np.linspace(merged["gap_per_shot_grp"].min(), merged["gap_per_shot_grp"].max(), 50)
ax.plot(xs, a + b * xs, color=ORANGE, lw=2,
        label=f"r = {r_pers:.2f} (p = {p_pers:.2f})")
ax.set_xlabel("グループ：1本あたり(得点−xG)（PK除く）")
ax.set_ylabel("決勝T：1本あたり(得点−xG)（PK除く）")
ax.set_title("フィニッシュ収支は次の局面に持続するか？（PK除く）", fontsize=11.5)
ax.legend(fontsize=9)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig4_persistence.png"), dpi=150,
                                bbox_inches="tight"); plt.close()

# Fig 9 (NEW): tournament-total finishing significance — Monte Carlo null distribution
fig, ax = plt.subplots(figsize=(7.8, 4.0))
ax.hist(_tdraws, bins=40, color="#c9d3df", edgecolor="white")
ax.axvline(tot_xg, color=GREY, lw=1.6, ls="--", label=f"xG合計 {tot_xg:.0f}")
ax.axvline(tot_g, color=RED, lw=2.4, label=f"実際の得点 {tot_g}")
ax.set_yticks([])
ax.set_xlabel("シミュレーション上の総得点（各シュートを xG 確率でコイン投げ）")
ax.set_title("⑨ 大会全体：フィニッシュ収支は偶然の範囲か？\n"
             f"帰無分布の平均 {res['tournament']['sim_mean']}、95%区間 "
             f"[{res['tournament']['sim_ci'][0]}, {res['tournament']['sim_ci'][1]}]、"
             f"実際 {tot_g}（p = {res['tournament']['sim_p']:.2f}）", fontsize=11)
ax.legend(fontsize=9)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig9_tournament_sim.png"), dpi=150,
                                bbox_inches="tight"); plt.close()

# Fig 10 (NEW): per-player finishing vs 90% luck band (who beat CHANCE, not just xG)
sel = pd.concat([pl.head(8), pl.tail(8)]).drop_duplicates(["player", "team"]).sort_values("gap")
fig, ax = plt.subplots(figsize=(8.8, 6.2))
for i, (_, r) in enumerate(sel.iterrows()):
    ax.plot([r["band_lo"], r["band_hi"]], [i, i], color=GREY, lw=6, alpha=0.35,
            solid_capstyle="round", zorder=1)
    sigf = bool(r["sig"]); col = TEAL if r["gap"] > 0 else RED
    ax.plot(r["gap"], i, "o", ms=9, color=col, alpha=1.0 if sigf else 0.35,
            markeredgecolor="white", zorder=3)
labels = [f"{display_name(p)} ({t}){' ✓' if s else ''}"
          for p, t, s in zip(sel["player"], sel["team"], sel["sig"])]
ax.axvline(0, color="#333", lw=0.9)
ax.set_yticks(range(len(sel))); ax.set_yticklabels(labels, fontsize=8.6)
ax.set_xlabel("フィニッシュ収支 得点 − xG（点）／ 灰帯＝偶然で起こりうる範囲(90%)")
ax.set_title("⑩ その決定力は『偶然』を超えたか？\n"
             "点が灰帯の外＝xGモデルの偶然では説明しにくい（✓＝有意）／帯の中＝小標本の範囲内",
             fontsize=11.5)
ax.margins(y=0.04)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig10_player_significance.png"), dpi=150,
                                bbox_inches="tight"); plt.close()

with open(os.path.join(DATA, "results.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2, default=str)

print("=== TOURNAMENT (non-pen) ===", res["tournament"])
print("=== TOURNAMENT (all)     ===", res["tournament_all"])
print("=== PENALTIES  ===", res["penalties"])
print("=== TEAM OVER  ===")
for r in res["team_over"]: print("  ", r["team"], r["G"], r["xG"], r["gap"])
print("=== PLAYER OVER ===")
for r in res["player_over"][:5]: print("  ", r["player"], r["G"], r["xG"], r["gap"])
print("=== PLAYER UNDER ===")
for r in res["player_under"][:5]: print("  ", r["player"], r["G"], r["xG"], r["gap"])
print("=== PERSISTENCE ===", res["persistence"])
print("=== TERCILES ===", res["terciles"])
print("=== TOURNAMENT SIM ===", {k: res["tournament"][k] for k in ["gap", "sim_mean", "sim_ci", "sim_p"]})
print(f"=== SIGNIFICANCE === players over sig {res['n_sig_over']}, under sig {res['n_sig_under']} "
      f"of {res['n_players_qualified']} | teams sig {res['n_sig_teams']}")
print("  player_over p:", [(display_name(r["player"]), r["gap"], r["p_finish"], r["sig"]) for r in res["player_over"][:5]])
print("\nCharts (incl fig9, fig10) + results.json written.")
