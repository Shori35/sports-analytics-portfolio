# -*- coding: utf-8 -*-
"""
01_analyze.py — Barış Alper Yılmaz deep-dive (GALATASARAY only; national-team matches excluded).
From user-provided FBref exports (career stats, goal/assist log, 2025-26 match logs):
career trajectory, 2025-26 all-round role (end product + creation + work rate), positional
versatility, Süper Lig vs CL, goal timing, and creator connections (who he sets up / feeds him).

Outputs fig/*.png + data/results_bay.json.
"""
import os, io, re, json
from collections import Counter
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
GS_RED = "#B00028"; GOLD = "#E1A100"; NAVY = "#1f3b57"; GREY = "#9aa5b1"; TEAL = "#2a9d8f"


def short(n):
    fix = {"Victor Osimhen": "Osimhen", "Mauro Icardi": "Icardi", "Yunus Akgün": "Y. Akgün",
           "Leroy Sané": "Sané", "Dries Mertens": "Mertens", "Kerem Aktürkoğlu": "Aktürkoğlu",
           "Roland Sallai": "Sallai", "İlkay Gündoğan": "Gündoğan", "Noa Lang": "Lang",
           "Lucas Torreira": "Torreira", "Wilfried Singo": "Singo", "Mario Lemina": "Lemina",
           "Eren Elmalı": "Elmalı", "Gabriel Sara": "Sara", "Davinson Sánchez": "D. Sánchez",
           "Kaan Ayhan": "K. Ayhan", "Hakim Ziyech": "Ziyech", "Wilfried Zaha": "Zaha",
           "Michy Batshuayi": "Batshuayi", "Nicolò Zaniolo": "Zaniolo", "Kerem Demirbay": "Demirbay",
           "Milot Rashica": "Rashica", "Derrick Köhn": "Köhn", "Abdülkerim Bardakcı": "Bardakcı"}
    return fix.get(str(n).strip(), str(n).strip().split()[-1] if str(n).strip() else n)


def season_of(datestr):
    d = pd.to_datetime(datestr)
    return f"{d.year}-{str(d.year+1)[2:]}" if d.month >= 7 else f"{d.year-1}-{str(d.year)[2:]}"


# ---- career file (3 sections) -> Süper Lig per-season ----
def parse_career(path):
    txt = open(path, encoding="utf-8-sig").read().splitlines()
    blocks = {}
    cur = None; hdr = None; buf = []
    def flush():
        if cur and hdr and buf:
            blocks[cur] = pd.read_csv(io.StringIO("\n".join([hdr] + buf)))
    for l in txt:
        s = l.strip()
        if s in ("Shooting", "Playing Time", "Miscellaneous Stats"):
            flush(); cur = s; hdr = None; buf = []
        elif s.startswith("Season,"):
            hdr = l; buf = []
        elif hdr and s and re.match(r"^\d{4}-\d{4},", s):   # season rows only (skip totals)
            buf.append(l)
    flush()
    return blocks


cb = parse_career(os.path.join(DATA, "raw_career.csv"))
sh = cb["Shooting"]; pt = cb["Playing Time"]; ms = cb["Miscellaneous Stats"]
sl = lambda df: df[df["Comp"] == "1. Süper Lig"].copy()
sh_sl, pt_sl, ms_sl = sl(sh), sl(pt), sl(ms)
career = sh_sl[["Season", "90s", "Gls"]].merge(ms_sl[["Season", "Crs", "Fld", "TklW"]], on="Season")
career = career.merge(pt_sl[["Season", "+/-90", "On-Off"]], on="Season")
for c in ["90s", "Gls", "Crs", "Fld", "TklW"]:
    career[c] = pd.to_numeric(career[c], errors="coerce")
career["+/-90"] = pd.to_numeric(career["+/-90"].astype(str).str.replace("+", ""), errors="coerce")

# ---- goal log + assist log (Galatasaray only) ----
def parse_goallog(path):
    lines = open(path, encoding="utf-8-sig").read().splitlines()
    idx_g = next(i for i, l in enumerate(lines) if l.startswith("Rk,Date,Comp,Round,Venue,Squad"))
    idx_a = next(i for i, l in enumerate(lines) if l.startswith("Rk,Date,Comp,Round,Venue,Scorer"))
    goals = pd.read_csv(io.StringIO("\n".join(lines[idx_g:idx_a - 1])))
    asts = pd.read_csv(io.StringIO("\n".join(lines[idx_a:])))
    goals = goals[goals["Squad"] == "Galatasaray"].dropna(subset=["Minute"])
    asts = asts[asts["Squad"] == "Galatasaray"].dropna(subset=["Minute"])
    return goals, asts


goals, asts = parse_goallog(os.path.join(DATA, "raw_goallog.csv"))
# who assists HIM (providers) & whom HE assists (targets)
providers = Counter(short(a) for a in goals["Assist"].dropna() if str(a).strip())
targets = Counter(short(s) for s in asts["Scorer"].dropna() if str(s).strip())
# goal minutes (base minute)
def base_min(m):
    m = str(m)
    return int(m.split("+")[0]) if "+" in m else int(float(m))
goal_mins = [base_min(m) for m in goals["Minute"]]

# ---- 2025-26 match logs (Galatasaray only) ----
ml = pd.read_csv(os.path.join(DATA, "raw_matchlog.csv"), skiprows=4)
ml = ml[ml["Squad"].astype(str).str.contains("Galatasaray", na=False)].copy()
for c in ["Min", "Gls", "Ast", "Sh", "SoT", "Crs", "Fld", "TklW"]:
    ml[c] = pd.to_numeric(ml[c], errors="coerce").fillna(0)
def agg_comp(sub):
    n90 = sub["Min"].sum() / 90
    return {"matches": int(len(sub)), "min": int(sub["Min"].sum()),
            "G": int(sub["Gls"].sum()), "A": int(sub["Ast"].sum()),
            "Sh90": round(sub["Sh"].sum() / n90, 2), "SoT90": round(sub["SoT"].sum() / n90, 2),
            "Crs90": round(sub["Crs"].sum() / n90, 2), "Fld90": round(sub["Fld"].sum() / n90, 2),
            "TklW90": round(sub["TklW"].sum() / n90, 2),
            "G90": round(sub["Gls"].sum() / n90, 2), "A90": round(sub["Ast"].sum() / n90, 2),
            "GA90": round((sub["Gls"].sum() + sub["Ast"].sum()) / n90, 2)}
sll = ml[ml["Comp"] == "Süper Lig"]; cll = ml[ml["Comp"] == "Champions Lg"]
s2526 = {"Süper Lig": agg_comp(sll), "Champions Lg": agg_comp(cll)}
positions = Counter(p for p in ml["Pos"].dropna() if str(p).strip())

res = {"career": career.to_dict("records"), "s2526": s2526,
       "positions": dict(positions),
       "providers": providers.most_common(8), "targets": targets.most_common(8),
       "n_goals_gs": len(goals), "n_assists_gs": len(asts)}
with open(os.path.join(DATA, "results_bay.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2, default=str)

# ================= CHARTS =================
# fig1: career trajectory — G + crosses per season
c = career.sort_values("Season")
fig, ax = plt.subplots(figsize=(9.0, 5.0))
x = np.arange(len(c))
ax.bar(x, c["Gls"], color=GS_RED, width=0.55, label="ゴール（リーグ）")
for i, v in enumerate(c["Gls"]):
    ax.text(i, v + 0.2, f"{int(v)}", ha="center", fontsize=9, fontweight="bold")
ax.set_xticks(x); ax.set_xticklabels(c["Season"], fontsize=9)
ax.set_ylabel("ゴール数（スュペル・リグ）", color=GS_RED); ax.set_ylim(0, max(c["Gls"]) * 1.35)
ax2 = ax.twinx()
ax2.plot(x, c["Crs"], color=GOLD, marker="o", lw=2.5, label="クロス数")
for i, v in enumerate(c["Crs"]):
    ax2.text(i, v + 4, f"{int(v)}", ha="center", fontsize=8, color="#9a7000")
ax2.set_ylabel("クロス数（右軸）", color="#9a7000"); ax2.set_ylim(0, max(c["Crs"]) * 1.25)
ax.set_title("① キャリアの軌跡：得点とクロス（ガラタサライ、スュペル・リグ）\n"
             "得点を伸ばしつつ、クロス量が急増＝ウイングとして進化", fontsize=12)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig1_career.png"), dpi=150, bbox_inches="tight"); plt.close()

# fig2: 2025-26 role card (Süper Lig per-90)
S = s2526["Süper Lig"]
mets = [("ゴール/90", S["G90"]), ("アシスト/90", S["A90"]), ("シュート/90", S["Sh90"]),
        ("枠内/90", S["SoT90"]), ("クロス/90", S["Crs90"]), ("被ファウル/90", S["Fld90"]),
        ("守備奪取/90", S["TklW90"])]
labels = [m[0] for m in mets]; vals = [m[1] for m in mets]
fig, ax = plt.subplots(figsize=(8.6, 5.2))
cols = [GS_RED, GS_RED, GOLD, GOLD, TEAL, TEAL, NAVY]
ax.barh(range(len(labels)), vals, color=cols)
for i, v in enumerate(vals):
    ax.text(v + max(vals) * 0.01, i, f"{v}", va="center", fontsize=9)
ax.set_yticks(range(len(labels))); ax.set_yticklabels(labels, fontsize=10); ax.invert_yaxis()
ax.set_title(f"② 2025-26 ロールカード（スュペル・リグ, 90分あたり）\n"
             f"{S['matches']}試合 {S['min']}分：{S['G']}ゴール {S['A']}アシスト "
             "＝ 得点・創出・守備貢献の三拍子", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig2_rolecard.png"), dpi=150, bbox_inches="tight"); plt.close()

# fig3: positions + Süper Lig vs CL output
fig, ax = plt.subplots(1, 2, figsize=(10, 4.2))
posmap = {"FW": "FW\n(ウイング/CF)", "AM": "AM\n(攻撃的MF)", "LM": "LM\n(左MF)", "RM": "RM", "RW": "RW", "LW": "LW"}
po = sorted(positions.items(), key=lambda kv: -kv[1])
ax[0].bar([posmap.get(p, p) for p, _ in po], [n for _, n in po], color=GS_RED, width=0.6)
for i, (_, n) in enumerate(po):
    ax[0].text(i, n + 0.2, str(n), ha="center", fontsize=9)
ax[0].set_ylabel("試合数"); ax[0].set_title("ポジション別 起用（2025-26, GS）", fontsize=11)
ax[0].set_ylim(0, max(positions.values()) * 1.2)
comps = ["Süper Lig", "Champions Lg"]; lab = ["リーグ", "CL"]
ga = [s2526[c]["GA90"] for c in comps]
ax[1].bar(lab, ga, color=[GOLD, GS_RED], width=0.55)
for i, v in enumerate(ga):
    ax[1].text(i, v + 0.02, f"{v}", ha="center", fontsize=10, fontweight="bold")
ax[1].set_ylabel("G+A / 90"); ax[1].set_title("リーグ vs CL：90分あたり得点関与", fontsize=11)
ax[1].set_ylim(0, max(ga) * 1.3)
fig.suptitle("③ 万能性：複数ポジション & 舞台別の生産性", fontsize=12.5, y=1.03)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig3_versatility.png"), dpi=150, bbox_inches="tight"); plt.close()

# fig4: creator connections — whom he assists / who assists him
fig, ax = plt.subplots(1, 2, figsize=(10.4, 4.6))
tg = targets.most_common(7)[::-1]
ax[0].barh([t for t, _ in tg], [n for _, n in tg], color=GS_RED)
for i, (_, n) in enumerate(tg):
    ax[0].text(n + 0.05, i, str(n), va="center", fontsize=8.5)
ax[0].set_title("彼が『アシストした』相手 (GS通算)", fontsize=11); ax[0].set_xlabel("アシスト数")
pv = providers.most_common(7)[::-1]
ax[1].barh([p for p, _ in pv], [n for _, n in pv], color=GOLD)
for i, (_, n) in enumerate(pv):
    ax[1].text(n + 0.05, i, str(n), va="center", fontsize=8.5)
ax[1].set_title("彼に『アシストした』選手 (GS通算)", fontsize=11); ax[1].set_xlabel("アシスト数")
fig.suptitle("④ 連係：誰を活かし、誰に活かされるか", fontsize=12.5, y=1.03)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig4_connections.png"), dpi=150, bbox_inches="tight"); plt.close()

# fig5: goal timing (GS career)
def bucket(m):
    return "1-15" if m <= 15 else "16-30" if m <= 30 else "31-45" if m <= 45 else \
           "46-60" if m <= 60 else "61-75" if m <= 75 else "76-90" if m <= 90 else "90+"
order = ["1-15", "16-30", "31-45", "46-60", "61-75", "76-90", "90+"]
tc = pd.Series([bucket(m) for m in goal_mins]).value_counts().reindex(order).fillna(0).astype(int)
fig, ax = plt.subplots(figsize=(8.6, 4.2))
ax.bar(range(len(order)), [tc[b] for b in order], color=GS_RED)
for i, b in enumerate(order):
    if tc[b]:
        ax.text(i, tc[b] + 0.1, str(tc[b]), ha="center", fontsize=9)
ax.set_xticks(range(len(order))); ax.set_xticklabels(order)
ax.set_ylabel("ゴール数")
ax.set_title(f"⑤ ゴールの時間帯（ガラタサライ通算 {len(goal_mins)}ゴール、平均 {np.mean(goal_mins):.0f}分）", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig5_timing.png"), dpi=150, bbox_inches="tight"); plt.close()

print("career SL:", career[["Season", "Gls", "Crs", "+/-90"]].to_string(index=False))
print("2025-26:", s2526)
print("positions:", dict(positions))
print("targets:", res["targets"][:5])
print("providers:", res["providers"][:5])
print(f"GS goals {res['n_goals_gs']} assists {res['n_assists_gs']}; goal avg min {np.mean(goal_mins):.0f}")
print("Charts + results_bay.json written.")
