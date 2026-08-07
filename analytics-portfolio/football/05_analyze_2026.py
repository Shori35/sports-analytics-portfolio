# -*- coding: utf-8 -*-
"""
05_analyze_2026.py — 2026 World Cup finishing & chance-creation analysis (NO xG).

Because FBref has no xG for WC2026, we decompose scoring into two parts:
  goals ≈ (shots on target)  ×  (conversion = goals per shot on target)
i.e. CHANCE CREATION (volume/accuracy of shots) × FINISHING (how well those are
converted).  We then ask the portfolio's recurring question — is success driven by the
repeatable part (creating chances) or the noisy part (finishing)? — by correlating each
with how far teams advanced.

Finishing is measured NON-PENALTY: FBref's Sh/SoT already exclude penalties; npG = Gls-PK.

Outputs: fig/fig5_* charts and data/results_2026.json (consumed by the report).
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

for fp in [r"C:\Windows\Fonts\meiryo.ttc", r"C:\Windows\Fonts\YuGothM.ttc"]:
    if os.path.exists(fp):
        font_manager.fontManager.addfont(fp)
        matplotlib.rcParams["font.family"] = font_manager.FontProperties(fname=fp).get_name()
        break
matplotlib.rcParams["axes.unicode_minus"] = False

NAVY = "#1f3b57"; ORANGE = "#e07a3f"; TEAL = "#2a9d8f"; GREY = "#9aa5b1"; RED = "#c0453b"

# round -> progress level (2026 format: 48 teams, Round of 32)
ROUND_LEVEL = {
    "Group stage": 1, "Round of 32": 2, "Round of 16": 3, "Quarter-finals": 4,
    "Semi-finals": 5, "Third-place match": 5, "Third Place": 5, "Final": 6,
}


def games_and_progress(sch):
    """Return per-team games played, furthest-round level, and champion flag."""
    rows = []
    for _, m in sch.iterrows():
        for side in ("home_team", "away_team"):
            rows.append({"team": m[side], "round": m["round"]})
    long = pd.DataFrame(rows)
    games = long.groupby("team").size().rename("games")
    long["level"] = long["round"].map(ROUND_LEVEL).fillna(1)
    prog = long.groupby("team")["level"].max().rename("progress")

    # champion = winner of the Final
    champ = None
    fin = sch[sch["round"].astype(str) == "Final"]
    if len(fin):
        f = fin.iloc[-1]
        if pd.notna(f["home_score"]) and pd.notna(f["away_score"]):
            champ = f["home_team"] if f["home_score"] > f["away_score"] else f["away_team"]
    out = pd.concat([games, prog], axis=1).reset_index()
    out["champion"] = (out["team"] == champ).astype(int)
    out.loc[out["team"] == champ, "progress"] = 7  # champion above finalist
    return out, champ


def main():
    sch = pd.read_csv(os.path.join(DATA, "wc2026_matches.csv"))
    ts = pd.read_csv(os.path.join(DATA, "wc2026_team_shooting.csv"))
    ps = pd.read_csv(os.path.join(DATA, "wc2026_player_shooting.csv"))

    # normalise team-stat column names
    ts = ts.rename(columns={"Gls": "G", "Sh": "Sh", "SoT": "SoT", "PK": "PK",
                            "PKatt": "PKatt", "G/SoT": "G_SoT", "G/Sh": "G_Sh",
                            "SoT%": "SoT_pct"})
    for c in ["G", "Sh", "SoT", "PK", "PKatt"]:
        ts[c] = pd.to_numeric(ts[c], errors="coerce").fillna(0)

    prog, champ = games_and_progress(sch)
    ts = ts.merge(prog, on="team", how="left")

    # non-penalty finishing
    ts["npG"] = ts["G"] - ts["PK"]
    ts["conv"] = np.where(ts["SoT"] > 0, ts["npG"] / ts["SoT"], np.nan)
    ts["SoT_pg"] = ts["SoT"] / ts["games"]
    ts["Sh_pg"] = ts["Sh"] / ts["games"]

    avg_conv = ts["npG"].sum() / ts["SoT"].sum()
    ts["expG"] = ts["SoT"] * avg_conv           # conversion-based expected-goals proxy
    ts["gap"] = (ts["npG"] - ts["expG"]).round(2)

    res = {}
    res["champion"] = champ
    res["tournament"] = {
        "teams": int(len(ts)), "matches": int(len(sch)),
        "goals": int(ts["G"].sum()), "npG": int(ts["npG"].sum()),
        "PK": int(ts["PK"].sum()),
        "shots": int(ts["Sh"].sum()), "SoT": int(ts["SoT"].sum()),
        "avg_conv": round(float(avg_conv), 3),
        "sot_pct": round(float(ts["SoT"].sum() / ts["Sh"].sum()), 3),
        "goals_per_match": round(float(ts["G"].sum() / len(sch)), 2),
    }

    # correlations with success (Spearman; progress is ordinal)
    d = ts.dropna(subset=["conv", "SoT_pg", "progress"])
    r_create, p_create = stats.spearmanr(d["SoT_pg"], d["progress"])
    r_finish, p_finish = stats.spearmanr(d["conv"], d["progress"])
    # bootstrap CI on each Spearman r + test that creation's r EXCEEDS finishing's r
    rng = np.random.default_rng(42); B = 5000
    sot = d["SoT_pg"].values; conv = d["conv"].values; prog = d["progress"].values
    nB = len(d); bc = np.empty(B); bf = np.empty(B)
    for b in range(B):
        s = rng.integers(0, nB, nB)
        bc[b] = stats.spearmanr(sot[s], prog[s]).correlation
        bf[b] = stats.spearmanr(conv[s], prog[s]).correlation
    bc = bc[~np.isnan(bc)]; bf2 = bf[~np.isnan(bf)]
    bd = (bc[:min(len(bc), len(bf2))] - bf2[:min(len(bc), len(bf2))])
    ci_create = [round(float(np.percentile(bc, 2.5)), 3), round(float(np.percentile(bc, 97.5)), 3)]
    ci_finish = [round(float(np.percentile(bf2, 2.5)), 3), round(float(np.percentile(bf2, 97.5)), 3)]
    p_diff = float(np.mean(bd <= 0))               # one-sided: creation > finishing
    res["success_corr"] = {
        "chance_creation_SoTpg": {"r": round(float(r_create), 3), "p": round(float(p_create), 3), "ci": ci_create},
        "finishing_conv":        {"r": round(float(r_finish), 3), "p": round(float(p_finish), 3), "ci": ci_finish},
        "diff_create_minus_finish": round(float(r_create - r_finish), 3),
        "p_create_gt_finish": round(p_diff, 4), "n_teams": int(len(d)), "n_boot": B,
    }

    # team finishing over/under (conversion vs average)
    tt = ts.sort_values("gap", ascending=False)
    res["team_over"] = tt.head(6)[["team", "npG", "SoT", "conv", "gap"]].round(3).to_dict("records")
    res["team_under"] = tt.tail(6).sort_values("gap")[["team", "npG", "SoT", "conv", "gap"]].round(3).to_dict("records")

    # ---- players ----
    ps = ps.rename(columns={"Gls": "G", "Sh": "Sh", "SoT": "SoT", "PK": "PK",
                            "PKatt": "PKatt"})
    for c in ["G", "Sh", "SoT", "PK", "PKatt"]:
        ps[c] = pd.to_numeric(ps[c], errors="coerce").fillna(0)
    ps["npG"] = ps["G"] - ps["PK"]
    top_sc = ps.sort_values("npG", ascending=False).head(10)
    res["top_scorers"] = top_sc[["player", "team", "npG", "SoT", "Sh"]].to_dict("records")
    MIN_SOT = 6
    pf = ps[ps["SoT"] >= MIN_SOT].copy()
    pf["conv"] = pf["npG"] / pf["SoT"]
    pf["expG"] = pf["SoT"] * avg_conv
    pf["gap"] = (pf["npG"] - pf["expG"]).round(2)
    pf = pf.sort_values("gap", ascending=False)
    res["min_sot"] = MIN_SOT
    res["player_over"] = pf.head(8)[["player", "team", "npG", "SoT", "conv", "gap"]].round(3).to_dict("records")
    res["player_under"] = pf.tail(8).sort_values("gap")[["player", "team", "npG", "SoT", "conv", "gap"]].round(3).to_dict("records")

    # ================================================================ CHARTS
    # fig5: overview — shots funnel + goals/match
    fig, ax = plt.subplots(1, 2, figsize=(9.2, 3.6))
    vals = [res["tournament"]["shots"], res["tournament"]["SoT"], res["tournament"]["npG"]]
    ax[0].bar(["シュート", "枠内", "得点(PK除)"], vals, color=[GREY, "#6b8ea6", NAVY], width=0.62)
    for i, v in enumerate(vals):
        ax[0].text(i, v + max(vals) * 0.02, str(v), ha="center", fontweight="bold", fontsize=9)
    ax[0].set_ylim(0, max(vals) * 1.15)
    ax[0].set_title(f"大会全体：シュート→枠内→得点\n枠内率{res['tournament']['sot_pct']*100:.0f}%・"
                    f"枠内決定率{avg_conv*100:.0f}%", fontsize=10)
    # goals per match context
    ax[1].bar(["2026"], [res["tournament"]["goals_per_match"]], color=ORANGE, width=0.5)
    ax[1].set_ylim(0, 3.4)
    ax[1].axhline(res["tournament"]["goals_per_match"], color=GREY, lw=0.6)
    ax[1].text(0, res["tournament"]["goals_per_match"] + 0.05,
               f"{res['tournament']['goals_per_match']} 得点/試合", ha="center", fontweight="bold")
    ax[1].set_title("1試合平均得点", fontsize=10)
    plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig5_overview.png"), dpi=150,
                                    bbox_inches="tight"); plt.close()

    # fig6: quadrant — chance creation (SoT/game) vs finishing (conversion)
    fig, ax = plt.subplots(figsize=(8.2, 6.0))
    mx, my = ts["SoT_pg"].median(), ts["conv"].median()
    ax.axvline(mx, color=GREY, lw=0.7, ls="--"); ax.axhline(my, color=GREY, lw=0.7, ls="--")
    ax.scatter(ts["SoT_pg"], ts["conv"], s=ts["npG"] * 22 + 20, color=NAVY, alpha=0.6, edgecolor="w")
    # label deep-run teams + extremes
    lab = ts[(ts["progress"] >= 4) | (ts["gap"].abs() >= 2) | (ts["SoT_pg"] >= ts["SoT_pg"].quantile(.85))]
    for _, r in lab.iterrows():
        ax.annotate(r["team"], (r["SoT_pg"], r["conv"]), fontsize=7.5,
                    xytext=(4, 3), textcoords="offset points")
    ax.set_xlabel("チャンス創出：1試合あたり枠内シュート（SoT/試合）")
    ax.set_ylabel("決定力：枠内シュート決定率（得点/SoT, PK除く）")
    ax.set_title("チャンス創出 × 決定力（点の大きさ＝得点数）", fontsize=12)
    plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig6_quadrant.png"), dpi=150,
                                    bbox_inches="tight"); plt.close()

    # fig7: team finishing over/under vs average conversion
    sub = pd.concat([tt.head(8), tt.tail(8)]).drop_duplicates("team").sort_values("gap")
    colors = [TEAL if g >= 0 else RED for g in sub["gap"]]
    fig, ax = plt.subplots(figsize=(8.4, 5.4))
    ax.barh(sub["team"], sub["gap"], color=colors)
    ax.axvline(0, color="#333", lw=0.8)
    ax.set_xlabel("得点 − 期待（＝枠内数×平均決定率）  ［PK除く］")
    ax.set_title("チーム別 決定力収支（平均決定率対比・上位下位）", fontsize=12)
    for y, g in enumerate(sub["gap"]):
        ax.text(g + (0.12 if g >= 0 else -0.12), y, f"{g:+.1f}",
                va="center", ha="left" if g >= 0 else "right", fontsize=8.5)
    plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig7_team_finish.png"), dpi=150,
                                    bbox_inches="tight"); plt.close()

    # fig8: success driver — progress vs chance creation, progress vs finishing
    fig, ax = plt.subplots(1, 2, figsize=(9.4, 4.4))
    for a, (xcol, r, p, xlab, title) in zip(ax, [
        ("SoT_pg", r_create, p_create, "枠内シュート/試合", "成功 vs チャンス創出"),
        ("conv", r_finish, p_finish, "枠内決定率", "成功 vs 決定力")]):
        a.scatter(d[xcol], d["progress"], s=40, color=NAVY, alpha=0.6, edgecolor="w")
        b, a0 = np.polyfit(d[xcol], d["progress"], 1)
        xs = np.linspace(d[xcol].min(), d[xcol].max(), 50)
        a.plot(xs, a0 + b * xs, color=ORANGE, lw=2)
        a.set_xlabel(xlab); a.set_title(f"{title}\nρ={r:.2f} (p={p:.2f})", fontsize=10.5)
        a.set_yticks([1, 2, 3, 4, 5, 6, 7])
        a.set_yticklabels(["GL", "R32", "R16", "QF", "SF", "決勝", "優勝"], fontsize=8)
    ax[0].set_ylabel("到達ラウンド")
    plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig8_success.png"), dpi=150,
                                    bbox_inches="tight"); plt.close()

    # fig9 (NEW): the two success-drivers with bootstrap 95% CI + "creation > finishing" test
    sc = res["success_corr"]
    fig, ax = plt.subplots(figsize=(8.4, 4.6))
    labs = ["チャンス創出\n(枠内/試合)", "決定力\n(枠内決定率)"]
    rs = [sc["chance_creation_SoTpg"]["r"], sc["finishing_conv"]["r"]]
    cis = [sc["chance_creation_SoTpg"]["ci"], sc["finishing_conv"]["ci"]]
    err = [[rs[i] - cis[i][0] for i in range(2)], [cis[i][1] - rs[i] for i in range(2)]]
    ax.bar(range(2), rs, yerr=err, color=[TEAL, ORANGE], width=0.55, capsize=6, error_kw=dict(ecolor="#333", lw=1.3))
    for i, v in enumerate(rs):
        ax.text(i, v + 0.03, f"ρ={v:.2f}\n[{cis[i][0]:.2f}, {cis[i][1]:.2f}]", ha="center", fontsize=9.5, fontweight="bold")
    ax.axhline(0, color="#333", lw=0.8)
    ax.set_xticks(range(2)); ax.set_xticklabels(labs, fontsize=10)
    ax.set_ylabel("到達ラウンドとの Spearman ρ")
    ax.set_ylim(min(0, min(c[0] for c in cis)) - 0.1, max(c[1] for c in cis) + 0.18)
    sig = "有意" if sc["p_create_gt_finish"] < 0.05 else "傾向（有意でない）"
    ax.set_title(f"⑨ 成功を分けるのは『創出』か『決定力』か（{sc['n_teams']}チーム, ブートストラップ95%CI）\n"
                 f"創出 ρ {rs[0]:.2f} > 決定力 ρ {rs[1]:.2f}（差={sc['diff_create_minus_finish']:+.2f}, p={sc['p_create_gt_finish']:.3f} {sig}）", fontsize=10.5)
    plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig9_success_ci.png"), dpi=150, bbox_inches="tight"); plt.close()

    with open(os.path.join(DATA, "results_2026.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2, default=str)

    print("champion:", champ)
    print("tournament:", res["tournament"])
    print("success corr:", res["success_corr"])
    print(f"  creation ρ {r_create:.2f} {ci_create} vs finishing ρ {r_finish:.2f} {ci_finish} | creation>finishing p={p_diff:.3f}")
    print("team over:", [(r["team"], r["gap"]) for r in res["team_over"]])
    print("team under:", [(r["team"], r["gap"]) for r in res["team_under"]])
    print("top scorers:", [(r["player"], r["npG"]) for r in res["top_scorers"][:5]])
    print("player over:", [(r["player"], r["gap"]) for r in res["player_over"][:5]])
    print("Charts + results_2026.json written.")


if __name__ == "__main__":
    main()
