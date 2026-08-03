# -*- coding: utf-8 -*-
"""
02_analyze.py — Clutch reputation vs reality (NBA 2025-26).
Compares each player's clutch (last 5 min, ±5) scoring efficiency and volume to their
full-game baseline: who actually elevates, who shrinks, and who just shoots more.
Outputs fig/*.png + data/results_clutch.json.
"""
import os, json
import numpy as np
import pandas as pd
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
BLUE = "#1d4e89"; RED = "#c8102e"; GREEN = "#2a9d8f"; GOLD = "#c8a415"; GREY = "#9aa5b1"
MIN_CLUTCH_FGA = 40   # enough clutch shot volume for a stable TS%


def ts(pts, fga, fta):
    denom = 2 * (fga + 0.44 * fta)
    return np.where(denom > 0, pts / denom, np.nan)


c = pd.read_csv(os.path.join(DATA, "clutch_totals.csv"))
o = pd.read_csv(os.path.join(DATA, "overall_totals.csv"))
c["clutch_ts"] = ts(c["PTS"], c["FGA"], c["FTA"])
c["clutch_min"] = c["MIN"]
c["clutch_pts36"] = c["PTS"] / c["clutch_min"] * 36
o["over_ts"] = ts(o["PTS"], o["FGA"], o["FTA"])
o["over_pts36"] = o["PTS"] / o["MIN"] * 36

m = c.merge(o[["PLAYER_ID", "over_ts", "over_pts36", "MIN"]].rename(columns={"MIN": "over_min"}),
            on="PLAYER_ID", how="left")
league_ts = ts(o["PTS"].sum(), o["FGA"].sum(), o["FTA"].sum()).item()

q = m[m["FGA"] >= MIN_CLUTCH_FGA].copy()
q["ts_delta"] = q["clutch_ts"] - q["over_ts"]            # + => more efficient when clutch
q["scoring_delta"] = q["clutch_pts36"] - q["over_pts36"]  # + => hunts shots in clutch
q = q.sort_values("PTS", ascending=False).reset_index(drop=True)

med_vol = q["clutch_pts36"].median()


def bucket(r):
    hi_vol = r["clutch_pts36"] >= med_vol
    hi_eff = r["clutch_ts"] >= league_ts
    if hi_vol and hi_eff:
        return "clutch_real"   # high volume + efficient = genuine clutch
    if hi_vol and not hi_eff:
        return "volume_ineff"  # takes the shots but misfires
    if not hi_vol and hi_eff:
        return "efficient_low" # efficient but not a focal point
    return "quiet"


q["bucket"] = q.apply(bucket, axis=1)
BC = {"clutch_real": GREEN, "volume_ineff": RED, "efficient_low": GOLD, "quiet": GREY}

elevate = q.sort_values("ts_delta", ascending=False).head(8)
shrink = q.sort_values("ts_delta").head(8)

res = {
    "season": "2025-26", "min_clutch_fga": MIN_CLUTCH_FGA, "n_qual": int(len(q)),
    "league_ts": round(league_ts, 3),
    "scorers": q.head(12)[["PLAYER_NAME", "TEAM_ABBREVIATION", "GP", "clutch_min", "PTS",
                           "clutch_ts", "over_ts", "ts_delta", "clutch_pts36"]].round(3).to_dict("records"),
    "elevate": elevate[["PLAYER_NAME", "TEAM_ABBREVIATION", "clutch_ts", "over_ts", "ts_delta", "PTS"]].round(3).to_dict("records"),
    "shrink": shrink[["PLAYER_NAME", "TEAM_ABBREVIATION", "clutch_ts", "over_ts", "ts_delta", "PTS"]].round(3).to_dict("records"),
    "clutch_real": q[q["bucket"] == "clutch_real"].sort_values("PTS", ascending=False)["PLAYER_NAME"].head(10).tolist(),
}
with open(os.path.join(DATA, "results_clutch.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2, default=str)


def last(n):
    toks = [t for t in str(n).replace(".", "").split() if t not in {"Jr", "Sr", "II", "III", "IV"}]
    return toks[-1] if toks else str(n)


# ---- fig1: clutch scoring volume × clutch efficiency ----
fig, ax = plt.subplots(figsize=(10.2, 7.4))
ax.axhline(league_ts, color=GREY, lw=1, ls="--")
ax.axvline(med_vol, color=GREY, lw=1, ls="--")
sizes = (q["PTS"] / q["PTS"].max() * 320 + 40)
for _, r in q.iterrows():
    ax.scatter(r["clutch_pts36"], r["clutch_ts"], s=sizes[_] if _ in sizes.index else 60,
               color=BC[r["bucket"]], alpha=0.75, edgecolor="white", lw=0.7, zorder=3)
lab = set(q.head(14).index) | set(q.nlargest(4, "clutch_ts").index) | set(q.nlargest(4, "clutch_pts36").index)
for i, r in q.iterrows():
    if i in lab:
        ax.annotate(last(r["PLAYER_NAME"]), (r["clutch_pts36"], r["clutch_ts"]),
                    fontsize=8.2, xytext=(4, 3), textcoords="offset points", color="#222")
ax.text(0.99, league_ts + 0.004, f"リーグ平均TS {league_ts*100:.1f}%", transform=ax.get_yaxis_transform(),
        ha="right", fontsize=8, color="#555")
ax.set_xlabel("クラッチ得点量（36分換算 得点）→ ボールを託される度合い", fontsize=11)
ax.set_ylabel("クラッチ TS%（真の得点効率）", fontsize=11)
ax.set_title(f"① クラッチの実像：量 × 効率（NBA 2025-26, 残り5分・5点差以内, {len(q)}名 ≥{MIN_CLUTCH_FGA}本試投）\n"
             "右上＝『託されて、かつ決める』本物のクラッチ。緑=本物/赤=撃つが外す/金=堅実/灰=控えめ", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig1_clutch_map.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig2: elevators vs shrinkers (clutch TS - overall TS) ----
sel = pd.concat([elevate.head(8), shrink.head(8)]).drop_duplicates("PLAYER_ID")
sel = sel.sort_values("ts_delta")
fig, ax = plt.subplots(figsize=(9.6, 7.2))
cols = [GREEN if d > 0 else RED for d in sel["ts_delta"]]
ax.barh(range(len(sel)), sel["ts_delta"] * 100, color=cols)
for i, (d, ct, ot) in enumerate(zip(sel["ts_delta"], sel["clutch_ts"], sel["over_ts"])):
    off = 0.3 if d > 0 else -0.3
    ax.text(d * 100 + off, i, f"{d*100:+.1f}pt  ({ot*100:.0f}%→{ct*100:.0f}%)",
            va="center", ha="left" if d > 0 else "right", fontsize=8)
ax.axvline(0, color="#333", lw=0.8)
ax.set_yticks(range(len(sel))); ax.set_yticklabels([f"{last(n)} ({t})" for n, t in zip(sel["PLAYER_NAME"], sel["TEAM_ABBREVIATION"])], fontsize=9)
ax.set_xlabel("クラッチTS% − 通常TS%（ポイント）")
ax.set_title("② 『上げる』選手 vs 『縮む』選手\n通常時に対するクラッチTS%の増減（高試投量の主力内）", fontsize=12)
mx = max(abs(sel["ts_delta"].min()), abs(sel["ts_delta"].max())) * 100
ax.set_xlim(-mx * 1.5, mx * 1.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig2_elevate_shrink.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig3: top clutch scorers, colored by efficiency ----
top = q.head(15).iloc[::-1]
fig, ax = plt.subplots(figsize=(9.6, 6.6))
cols = [BC[b] for b in top["bucket"]]
ax.barh(range(len(top)), top["PTS"], color=cols)
for i, (p, ct) in enumerate(zip(top["PTS"], top["clutch_ts"])):
    ax.text(p + 1, i, f"{int(p)}  (TS {ct*100:.0f}%)", va="center", fontsize=8.3)
ax.set_yticks(range(len(top))); ax.set_yticklabels([f"{last(n)} ({t})" for n, t in zip(top["PLAYER_NAME"], top["TEAM_ABBREVIATION"])], fontsize=9)
ax.set_xlabel("クラッチ総得点")
ax.set_xlim(0, top["PTS"].max() * 1.2)
ax.set_title("③ クラッチ総得点 上位15（色＝効率バケツ）", fontsize=12)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig3_clutch_scorers.png"), dpi=150, bbox_inches="tight"); plt.close()

print(f"Qualifiers {len(q)} | league TS {league_ts*100:.1f}% | median clutch pts36 {med_vol:.1f}")
print("Top clutch scorers:", [f"{last(r['PLAYER_NAME'])} {int(r['PTS'])}/{r['clutch_ts']*100:.0f}%" for r in res["scorers"][:5]])
print("Elevators:", [f"{last(r['PLAYER_NAME'])} {r['ts_delta']*100:+.0f}" for r in res["elevate"][:5]])
print("Shrinkers:", [f"{last(r['PLAYER_NAME'])} {r['ts_delta']*100:+.0f}" for r in res["shrink"][:5]])
print("Charts + results_clutch.json written.")
