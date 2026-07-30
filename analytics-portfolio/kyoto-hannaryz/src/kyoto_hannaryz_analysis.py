# -*- coding: utf-8 -*-
"""
京都ハンナリーズ 2025-26 分析 / Kyoto Hannaryz 2025-26 Analysis
===============================================================
B.LEAGUE (B1) 2025-26シーズンのチームデータを用い、京都ハンナリーズの
オフェンス・ディフェンス効率をリーグ平均と比較し、弱点を特定して
「どこをどう改善すれば良いか」を定量的に提案する。

Data : RealGM — Japanese B.League 2025-26 (Advanced / Team / Opponent).
       RealGM はスクリプト経由アクセスを 403 で拒否するため、ブラウザで取得し
       data/bleague_2025_26_raw.json にキャッシュ（本コードはそれを読む）。
Author : Utku Özdemir — Sports Analytics Portfolio
Output : data/*.csv, figures/*.png, report/kyoto_hannaryz_report.pdf
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")   # console may be a non-UTF8 codepage
except Exception:
    pass

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

TEAM = "Kyoto Hannaryz"
TEAM_JP = "京都ハンナリーズ"
SEASON = "2025-26"

BASE = Path(__file__).resolve().parents[1]
DATA = BASE / "data"
FIG = BASE / "figures"
REPORT = BASE / "report"
for d in (DATA, FIG, REPORT):
    d.mkdir(parents=True, exist_ok=True)

C_KYOTO = "#8e2b4e"    # Kyoto crimson
C_OTHER = "#c7ccd1"    # other teams (gray)
C_LEAGUE = "#3b5bdb"   # league average marker
C_GOOD = "#2f9e44"
C_BAD = "#e03131"
C_LINE = "#111418"


def setup_japanese_font():
    for f in (r"C:\Windows\Fonts\meiryo.ttc", r"C:\Windows\Fonts\YuGothM.ttc",
              r"C:\Windows\Fonts\msgothic.ttc"):
        if os.path.exists(f):
            try:
                font_manager.fontManager.addfont(f)
                name = font_manager.FontProperties(fname=f).get_name()
                matplotlib.rcParams["font.family"] = name
                matplotlib.rcParams["axes.unicode_minus"] = False
                print(f"[font] matplotlib -> {name}")
                return
            except Exception as e:
                print(f"[font] {f} failed: {e}")


# -------------------------------------------------------------------------
# 1. Load & parse the captured RealGM tables
# -------------------------------------------------------------------------
def _to_df(rows):
    df = pd.DataFrame(rows[1:], columns=rows[0])
    df["Team"] = df["Team"].str.strip()
    for c in df.columns:
        if c in ("#", "Team"):
            continue
        df[c] = pd.to_numeric(df[c].astype(str).str.replace(",", "", regex=False),
                              errors="coerce")
    return df


def load_data():
    raw = json.loads((DATA / "bleague_2025_26_raw.json").read_text(encoding="utf-8"))
    adv = _to_df(raw["advanced"])
    team = _to_df(raw["team"])
    opp = _to_df(raw["opponent"])
    # save tidy CSVs (documented cache of the browser-captured data)
    adv.to_csv(DATA / "bleague_advanced.csv", index=False, encoding="utf-8-sig")
    team.to_csv(DATA / "bleague_team.csv", index=False, encoding="utf-8-sig")
    opp.to_csv(DATA / "bleague_opponent.csv", index=False, encoding="utf-8-sig")

    # merge into one table (team offense + opponent defense + advanced)
    o = opp.add_prefix("OPP_").rename(columns={"OPP_Team": "Team"})
    m = adv.merge(team, on="Team", suffixes=("", "_tm")).merge(
        o[["Team", "OPP_FG%", "OPP_3P%", "OPP_PPG", "OPP_ORB", "OPP_TOV"]], on="Team")
    return adv, team, opp, m


# -------------------------------------------------------------------------
# 2. Metric spec + league comparison
# -------------------------------------------------------------------------
# (column, japanese label, higher_is_better, kind) kind: 'prop'(.xxx) or 'num'
METRICS = [
    ("ORtg", "オフェンス効率 ORtg", True, "num"),
    ("DRtg", "ディフェンス効率 DRtg", False, "num"),
    ("eDiff", "効率差 (Net)", True, "num"),
    ("eFG%", "eFG%（有効FG率）", True, "prop"),
    ("TS%", "TS%（真の得点効率）", True, "prop"),
    ("3P%", "3P成功率", True, "prop"),
    ("FT%", "FT成功率", True, "prop"),
    ("TOV%", "ターンオーバー率", False, "num"),
    ("ORB%", "オフェンスリバウンド率", True, "num"),
    ("DRB%", "ディフェンスリバウンド率", True, "num"),
    ("AST%", "アシスト率", True, "num"),
    ("STL%", "スティール率", True, "num"),
    ("OPP_FG%", "被FG%（相手FG成功率）", False, "prop"),
    ("OPP_3P%", "被3P%（相手3P成功率）", False, "prop"),
]


def compare_table(m):
    kyo = m[m["Team"] == TEAM].iloc[0]
    n = len(m)
    rows = []
    for col, label, hib, kind in METRICS:
        vals = m[col].astype(float)
        kv = float(kyo[col])
        mean = float(vals.mean())
        # rank: 1 = best in the good direction
        asc = not hib   # if higher better, rank descending
        rank = int((vals.rank(ascending=asc, method="min")[m["Team"] == TEAM]).iloc[0])
        z = (kv - mean) / vals.std(ddof=0)
        if not hib:
            z = -z
        rows.append({"col": col, "label": label, "kind": kind, "hib": hib,
                     "kyoto": kv, "league": mean, "rank": rank, "n": n, "z": z})
    return pd.DataFrame(rows), kyo


# -------------------------------------------------------------------------
# 3. Improvement impact estimates (offense)
# -------------------------------------------------------------------------
def improvement_estimates(adv, team, m):
    kyo_adv = adv[adv["Team"] == TEAM].iloc[0]
    kyo_tm = team[team["Team"] == TEAM].iloc[0]
    poss_pg = float(kyo_adv["Poss"]) / float(kyo_tm["GP"])
    fga_per_poss = float(kyo_tm["FGA"]) / poss_pg

    lg_efg = float(m["eFG%"].mean())
    lg_tov = float(m["TOV%"].mean())
    lg_ft = float(m["FT%"].mean())

    efg_gap = lg_efg - float(kyo_adv["eFG%"])           # proportion
    tov_gap = float(kyo_adv["TOV%"]) - lg_tov           # per 100 (points ~= TO)
    ft_gap = lg_ft - float(kyo_tm["FT%"])               # proportion
    fta_pg = float(kyo_tm["FTA"])

    d_efg = 200 * efg_gap * fga_per_poss                 # ORtg pts / 100 poss
    d_tov = tov_gap * 1.0                                 # ~1 pt per extra TO/100
    d_ft = (ft_gap * fta_pg) / poss_pg * 100             # ORtg pts / 100 poss
    return {
        "poss_pg": poss_pg,
        "lg_efg": lg_efg, "lg_tov": lg_tov, "lg_ft": lg_ft,
        "d_efg": d_efg, "d_tov": d_tov, "d_ft": d_ft,
        "total": d_efg + d_tov + d_ft,
        "kyo_ortg": float(kyo_adv["ORtg"]), "lg_ortg": float(m["ORtg"].mean()),
    }


# -------------------------------------------------------------------------
# 4. Figures
# -------------------------------------------------------------------------
def fig_positioning(m):
    fig, ax = plt.subplots(figsize=(8.2, 6.0), dpi=150)
    x, y = m["ORtg"].astype(float), m["DRtg"].astype(float)
    ax.scatter(x, y, s=42, c=C_OTHER, edgecolors="white", linewidths=0.5, zorder=2)
    lgx, lgy = x.mean(), y.mean()
    ax.axvline(lgx, color=C_LEAGUE, lw=1.1, ls="--", alpha=0.7)
    ax.axhline(lgy, color=C_LEAGUE, lw=1.1, ls="--", alpha=0.7)
    ax.text(lgx, y.max() + 0.3, f"リーグ平均 ORtg {lgx:.1f}", color=C_LEAGUE,
            fontsize=8, ha="center")
    kyo = m[m["Team"] == TEAM].iloc[0]
    ax.scatter([kyo["ORtg"]], [kyo["DRtg"]], s=160, c=C_KYOTO, edgecolors="white",
               linewidths=1.2, zorder=5)
    ax.annotate(TEAM_JP, (kyo["ORtg"], kyo["DRtg"]), textcoords="offset points",
                xytext=(10, 8), fontsize=10, color=C_KYOTO, fontweight="bold")
    # annotate a couple of extremes
    for _, r in m.iterrows():
        if r["Team"] in ("Nagasaki Velca", "Akita Northern Happinets"):
            ax.annotate(r["Team"].split()[0], (r["ORtg"], r["DRtg"]),
                        textcoords="offset points", xytext=(6, 4), fontsize=7.5,
                        color="#555555")
    ax.invert_yaxis()   # up = better defense
    ax.set_xlabel("オフェンス効率 ORtg（右ほど良い）", fontsize=11)
    ax.set_ylabel("ディフェンス効率 DRtg（上ほど良い）", fontsize=11)
    ax.set_title(f"{SEASON} B.LEAGUE：オフェンス×ディフェンス効率\n"
                 f"（右上＝強い。{TEAM_JP}は左下＝両面で平均以下）", fontsize=12)
    ax.grid(True, alpha=0.25)
    ax.text(0.02, 0.03, "左下＝弱い", transform=ax.transAxes, fontsize=8,
            color=C_BAD, alpha=0.8)
    ax.text(0.98, 0.97, "右上＝強い", transform=ax.transAxes, fontsize=8,
            color=C_GOOD, alpha=0.8, ha="right", va="top")
    fig.tight_layout()
    p = FIG / "fig1_positioning.png"
    fig.savefig(p, bbox_inches="tight")
    plt.close(fig)
    return p


def fig_fourfactors(cmp, m):
    """Kyoto vs league average on key offensive & defensive factors."""
    keys = ["eFG%", "TOV%", "ORB%", "FT%", "OPP_FG%", "DRB%"]
    labels = ["eFG%\n(攻撃)", "TOV%\n(攻撃・低い程良)", "ORB%\n(攻撃)",
              "FT%\n(攻撃)", "被FG%\n(守備・低い程良)", "DRB%\n(守備)"]
    fig, axes = plt.subplots(1, 6, figsize=(10.4, 3.9), dpi=150, sharey=False)
    for ax, k, lab in zip(axes, keys, labels):
        kv = float(m[m["Team"] == TEAM][k].iloc[0])
        lv = float(m[k].astype(float).mean())
        is_prop = k in ("eFG%", "FT%", "OPP_FG%")
        scale = 100 if is_prop else 1
        bars = ax.bar(["京都", "リーグ"], [kv * scale, lv * scale],
                      color=[C_KYOTO, C_OTHER], edgecolor="white", width=0.68)
        for b, v in zip(bars, [kv * scale, lv * scale]):
            ax.text(b.get_x() + b.get_width() / 2, v, f"{v:.1f}", ha="center",
                    va="bottom", fontsize=8)
        ax.set_title(lab, fontsize=8.5)
        ax.tick_params(labelsize=8)
        ax.margins(y=0.2)
        ax.grid(True, axis="y", alpha=0.2)
    fig.suptitle(f"{TEAM_JP} vs リーグ平均：主要ファクター", fontsize=12)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    p = FIG / "fig2_fourfactors.png"
    fig.savefig(p, bbox_inches="tight")
    plt.close(fig)
    return p


def fig_ranks(cmp):
    """Kyoto's league rank (of n) on each metric — visualises strengths/weaknesses."""
    d = cmp.copy()
    n = int(d["n"].iloc[0])
    d["good"] = d["z"] >= 0
    d = d.sort_values("rank")
    fig, ax = plt.subplots(figsize=(8.6, 6.2), dpi=150)
    colors = [C_GOOD if g else C_BAD for g in d["good"]]
    ax.barh(d["label"], d["rank"], color=colors, alpha=0.9, edgecolor="white")
    ax.axvline((n + 1) / 2, color=C_LINE, lw=1.0, ls="--", label="リーグ中央")
    for i, (_, r) in enumerate(d.iterrows()):
        ax.text(r["rank"], i, f" {int(r['rank'])}位", va="center", fontsize=8)
    ax.invert_yaxis()
    ax.set_xlim(0, n + 2)
    ax.set_xlabel(f"リーグ内順位（1位＝最良／{n}チーム中、左ほど良い）", fontsize=10.5)
    ax.set_title(f"{TEAM_JP}：指標別リーグ順位（緑＝強み／赤＝弱み）", fontsize=12)
    ax.grid(True, axis="x", alpha=0.25)
    ax.legend(fontsize=8.5, loc="lower right")
    fig.tight_layout()
    p = FIG / "fig3_ranks.png"
    fig.savefig(p, bbox_inches="tight")
    plt.close(fig)
    return p


def fig_impact(est):
    fig, ax = plt.subplots(figsize=(8.2, 4.4), dpi=150)
    labels = ["現状\nORtg", "①TO削減", "②eFG改善", "③FT改善", "改善後\n(推定)"]
    base = est["kyo_ortg"]
    steps = [est["d_tov"], est["d_efg"], est["d_ft"]]
    vals = [base]
    running = base
    for s in steps:
        running += s
        vals.append(running)
    vals.append(running)  # final
    # waterfall-ish bars
    xs = np.arange(len(labels))
    colors = [C_KYOTO, C_GOOD, C_GOOD, C_GOOD, C_LEAGUE]
    heights = [base, est["d_tov"], est["d_efg"], est["d_ft"], running]
    bottoms = [0, base, base + est["d_tov"], base + est["d_tov"] + est["d_efg"], 0]
    bars = ax.bar(xs, heights, bottom=bottoms, color=colors, edgecolor="white", width=0.6)
    ax.text(0, base, f"{base:.1f}", ha="center", va="bottom", fontsize=9, fontweight="bold")
    ax.text(4, running, f"{running:.1f}", ha="center", va="bottom", fontsize=9, fontweight="bold")
    for i, s in enumerate(steps, start=1):
        ax.text(i, bottoms[i] + s, f"+{s:.1f}", ha="center", va="bottom", fontsize=8.5,
                color=C_GOOD)
    ax.axhline(est["lg_ortg"], color=C_LINE, lw=1.1, ls="--",
               label=f"リーグ平均 ORtg {est['lg_ortg']:.1f}")
    ax.set_xticks(xs); ax.set_xticklabels(labels, fontsize=9)
    ax.set_ylim(base - 6, running + 4)
    ax.set_ylabel("オフェンス効率 ORtg", fontsize=10.5)
    ax.set_title("改善インパクト（推定）：3つの弱点をリーグ平均並みにすると", fontsize=12)
    ax.grid(True, axis="y", alpha=0.25)
    ax.legend(fontsize=9, loc="lower right")
    fig.tight_layout()
    p = FIG / "fig4_impact.png"
    fig.savefig(p, bbox_inches="tight")
    plt.close(fig)
    return p


# -------------------------------------------------------------------------
# 5. PDF
# -------------------------------------------------------------------------
def register_pdf_fonts():
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.pdfbase.pdfmetrics import registerFontFamily
    from reportlab.pdfbase.cidfonts import UnicodeCIDFont

    def reg(fam, regular, bold):
        if not os.path.exists(regular[0]):
            return False
        try:
            pdfmetrics.registerFont(TTFont(fam, regular[0], subfontIndex=regular[1]))
            bn = fam
            if bold and os.path.exists(bold[0]):
                pdfmetrics.registerFont(TTFont(fam + "-Bold", bold[0], subfontIndex=bold[1]))
                bn = fam + "-Bold"
            registerFontFamily(fam, normal=fam, bold=bn, italic=fam, boldItalic=bn)
            return True
        except Exception as e:
            print(f"[font] {fam} failed: {e}")
            return False

    F = r"C:\Windows\Fonts"
    s = reg("JPSans", (rf"{F}\YuGothM.ttc", 0), (rf"{F}\YuGothB.ttc", 0)) or \
        reg("JPSans", (rf"{F}\meiryo.ttc", 0), (rf"{F}\meiryob.ttc", 0))
    r_ = reg("JPSerif", (rf"{F}\yumin.ttf", 0), (rf"{F}\yumindb.ttf", 0)) or \
        reg("JPSerif", (rf"{F}\msmincho.ttc", 0), None)
    if s and r_:
        print("[font] reportlab -> Yu Gothic / Yu Mincho")
        return "JPSans", "JPSerif"
    if s:
        return "JPSans", "JPSans"
    pdfmetrics.registerFont(UnicodeCIDFont("HeiseiKakuGo-W5"))
    pdfmetrics.registerFont(UnicodeCIDFont("HeiseiMin-W3"))
    return "HeiseiKakuGo-W5", "HeiseiMin-W3"


def fmt_val(v, kind):
    if kind == "prop":
        s = f"{v:.3f}"
        return s[1:] if s.startswith("0.") else s
    return f"{v:.1f}"


def build_compare_table(cmp, sans):
    from reportlab.platypus import Table, TableStyle
    from reportlab.lib import colors
    header = ["指標", "京都", "リーグ平均", "順位", "評価"]
    data = [header]
    styles = []
    for i, (_, r) in enumerate(cmp.iterrows(), start=1):
        good = r["z"] >= 0
        judge = "強み" if r["z"] >= 0.5 else ("弱み" if r["z"] <= -0.5 else "平均的")
        data.append([r["label"], fmt_val(r["kyoto"], r["kind"]),
                     fmt_val(r["league"], r["kind"]),
                     f"{int(r['rank'])} / {int(r['n'])}", judge])
        col = colors.HexColor("#2f9e44") if r["z"] >= 0.5 else \
            (colors.HexColor("#e03131") if r["z"] <= -0.5 else colors.HexColor("#888888"))
        styles.append(("TEXTCOLOR", (4, i), (4, i), col))
    t = Table(data, colWidths=[176, 60, 74, 66, 56], repeatRows=1)
    base = [
        ("FONTNAME", (0, 0), (-1, -1), sans), ("FONTSIZE", (0, 0), (-1, -1), 8.5),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#8e2b4e")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ALIGN", (1, 0), (-1, -1), "CENTER"), ("ALIGN", (0, 0), (0, -1), "LEFT"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.whitesmoke, colors.white]),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cccccc")),
        ("TOPPADDING", (0, 0), (-1, -1), 2.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
    ]
    t.setStyle(TableStyle(base + styles))
    return t


def build_pdf(adv, team, opp, m, cmp, kyo, est, figs, sans, serif):
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import mm
    from reportlab.lib import colors
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Image,
                                    PageBreak, HRFlowable)

    out = REPORT / "kyoto_hannaryz_report.pdf"
    doc = SimpleDocTemplate(str(out), pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm,
                            topMargin=16 * mm, bottomMargin=16 * mm,
                            title="Kyoto Hannaryz 2025-26", author="Utku Özdemir")
    H1 = ParagraphStyle("H1", fontName=sans, fontSize=18, leading=24,
                        textColor=colors.HexColor("#8e2b4e"), spaceAfter=4)
    H2 = ParagraphStyle("H2", fontName=sans, fontSize=13.5, leading=19,
                        textColor=colors.HexColor("#8e2b4e"), spaceBefore=8, spaceAfter=5)
    SUB = ParagraphStyle("SUB", fontName=serif, fontSize=10.5, leading=15,
                         textColor=colors.HexColor("#444444"))
    BODY = ParagraphStyle("BODY", fontName=serif, fontSize=10.2, leading=16.5,
                          wordWrap="CJK", spaceAfter=6, alignment=4)
    BULLET = ParagraphStyle("BULLET", fontName=serif, fontSize=10.2, leading=16,
                            wordWrap="CJK", leftIndent=12, spaceAfter=3)
    SMALL = ParagraphStyle("SMALL", fontName=serif, fontSize=8.6, leading=12.5,
                           wordWrap="CJK", textColor=colors.HexColor("#666666"))
    CAP = ParagraphStyle("CAP", fontName=serif, fontSize=8.6, leading=12,
                         textColor=colors.HexColor("#666666"), alignment=1,
                         spaceBefore=2, spaceAfter=8)

    def img(path, width_mm, max_h_mm=205):
        ir = Image(str(path))
        iw, ih = ir.drawWidth, ir.drawHeight
        w = width_mm * mm
        h = ih * (w / iw)
        if h > max_h_mm * mm:
            h = max_h_mm * mm
            w = iw * (h / ih)
        ir.drawWidth, ir.drawHeight = w, h
        return ir

    n = len(m)
    ortg_rank = int(cmp[cmp["col"] == "ORtg"]["rank"].iloc[0])
    drtg_rank = int(cmp[cmp["col"] == "DRtg"]["rank"].iloc[0])
    ediff_rank = int(cmp[cmp["col"] == "eDiff"]["rank"].iloc[0])

    story = []
    A = story.append

    # ---- PAGE 1 ----
    A(Paragraph(f"{TEAM_JP} 2025-26 シーズン分析", H1))
    A(Paragraph("オフェンス・ディフェンス効率、リーグ内の弱点、"
                "そして改善の方向性", H2))
    A(Paragraph(f"B.LEAGUE B1 {SEASON} &nbsp;|&nbsp; データ：RealGM（全{n}チーム）"
                f" &nbsp;|&nbsp; 作成：Utku Özdemir", SUB))
    A(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#8e2b4e"),
                 spaceBefore=6, spaceAfter=10))
    A(Paragraph("概要（エグゼクティブ・サマリー）", H2))
    A(Paragraph(
        f"{TEAM_JP}の{SEASON}シーズンを、B1全{n}チームの中で相対評価する。"
        f"チームの効率差（Net）は <b>{kyo['eDiff']:+.1f}</b>（リーグ{ediff_rank}位）で、"
        "オフェンス・ディフェンスの両面がリーグ平均を下回った。"
        "特に<b>オフェンスが主たる課題</b>である。", BODY))
    A(Paragraph("主な発見：", BODY))
    A(Paragraph(
        f"● <b>オフェンス（ORtg {kyo['ORtg']:.1f}、{ortg_rank}位）：</b>"
        f"アシスト率は高く（リーグ上位、良い連携）、オフェンスリバウンドも取れているが、"
        f"<b>シュートを確実に決め切れず</b>（eFG {fmt_val(kyo['eFG%'],'prop')}）、"
        f"<b>ターンオーバーが多い</b>（TOV% {kyo['TOV%']:.1f}、ワースト級）。", BULLET))
    A(Paragraph(
        f"● <b>ディフェンス（DRtg {kyo['DRtg']:.1f}、{drtg_rank}位）：</b>"
        f"スティールは奪える（プレッシャーは機能）一方、"
        f"<b>相手に効率よく決められ</b>（被FG% {fmt_val(kyo['OPP_FG%'],'prop')}）、"
        f"<b>ディフェンスリバウンドが弱い</b>（DRB% {kyo['DRB%']:.1f}）。", BULLET))
    A(Paragraph(
        f"● <b>改善の核（定量）：</b>①ターンオーバー削減 ②eFG改善 ③FT改善 の3点を"
        f"リーグ平均並みにすると、オフェンス効率は推定 <b>{est['kyo_ortg']:.1f} → "
        f"{est['kyo_ortg']+est['total']:.1f}</b>（約 +{est['total']:.1f}）まで上がり、"
        "リーグ平均圏に到達しうる（第5章）。", BULLET))
    A(Spacer(1, 6))
    A(Paragraph("※ 公開データ（RealGM）に基づく相対分析。効率指標は推定を含み、"
                "断定的な因果評価ではない（詳細は末尾）。", SMALL))

    # ---- PAGE 2 : data & method ----
    A(PageBreak())
    A(Paragraph("1. データと手法", H2))
    A(Paragraph(
        f"<b>データ：</b>RealGM の B.LEAGUE {SEASON}（B1、全{n}チーム）の"
        "チーム集計（Advanced／Team／Opponent）。"
        "RealGM はスクリプト経由アクセスを拒否するため<b>ブラウザで取得</b>し、"
        "生データを保存（本分析は保存済みデータから完全に再現可能）。", BODY))
    A(Paragraph(
        "<b>手法：</b>各指標について、京都の値をリーグ平均・リーグ内順位・"
        "標準化スコア（z）で相対評価し、平均から大きく外れる指標を"
        "<b>強み／弱み</b>として抽出。オフェンスは自チーム、ディフェンスは"
        "相手チーム（被）スタッツで診断する。", BODY))
    A(Paragraph("<b>主要指標：</b>ORtg／DRtg（100ポゼッションあたり得点／失点）、"
                "効率差 eDiff、eFG%・TS%・3P%・FT%、TOV%、"
                "ORB%・DRB%、AST%・STL%、被FG%・被3P%。", BODY))
    A(Spacer(1, 4))
    A(Paragraph("表1：主要指標のリーグ相対評価", H2))
    A(build_compare_table(cmp, sans))

    # ---- PAGE 3 : positioning ----
    A(PageBreak())
    A(Paragraph("2. リーグ内ポジショニング", H2))
    A(img(figs["positioning"], 145))
    A(Paragraph(f"図1：全{n}チームのORtg（横）×DRtg（縦・反転）。右上ほど強い。"
                f"{TEAM_JP}は左下＝オフェンス・ディフェンスとも平均以下。", CAP))
    A(Paragraph(
        f"{TEAM_JP}は効率差 {kyo['eDiff']:+.1f}（{ediff_rank}位）。"
        f"オフェンス（{ortg_rank}位）がディフェンス（{drtg_rank}位）より深刻で、"
        "まずは<b>攻撃の立て直し</b>が優先課題であることが分かる。", BODY))

    # ---- PAGE 4 : offense & defense diagnosis ----
    A(PageBreak())
    A(Paragraph("3. 要因診断：どこが弱いのか", H2))
    A(img(figs["fourfactors"], 165))
    A(Paragraph("図2：主要ファクターの京都 vs リーグ平均。"
                "TOV%・被FG%は低いほど良い。", CAP))
    A(img(figs["ranks"], 150))
    A(Paragraph("図3：指標別リーグ順位（緑＝強み／赤＝弱み）。", CAP))
    A(Paragraph(
        "<b>強み</b>：アシスト率・スティール率・オフェンスリバウンド率は上位で、"
        "「ボールを動かし、前線から圧力をかけ、攻撃リバウンドに絡む」土台はある。", BULLET))
    A(Paragraph(
        f"<b>弱み（攻撃）</b>：eFG%/TS%/3P%/FT% が軒並み下位で、"
        f"<b>フィニッシュ精度</b>が最大の問題。加えて TOV% {kyo['TOV%']:.1f} は"
        "リーグ最悪級で、せっかく作った攻撃機会を失っている。", BULLET))
    A(Paragraph(
        f"<b>弱み（守備）</b>：被FG% {fmt_val(kyo['OPP_FG%'],'prop')} と"
        f"DRB% {kyo['DRB%']:.1f} が低く、相手に良いショットとセカンドチャンスを"
        "与えている。", BULLET))

    # ---- PAGE 5 : improvement ----
    A(PageBreak())
    A(Paragraph("4. どう良くなれるか（改善提案）", H2))
    A(img(figs["impact"], 150))
    A(Paragraph("図4：攻撃の3弱点をリーグ平均並みにした場合のORtg改善（推定）。", CAP))
    A(Paragraph(
        f"● <b>①ターンオーバー削減（最優先・効果 約+{est['d_tov']:.1f} ORtg）：</b>"
        f"TOV% {kyo['TOV%']:.1f} → リーグ平均 {est['lg_tov']:.1f}。"
        "ハンドラー分散・簡素なセット・ライブボール喪失の抑制。"
        "アシスト率が高い＝良い形は作れているので、最後の判断とパスの精度が鍵。", BULLET))
    A(Paragraph(
        f"● <b>②シュート効率改善（効果 約+{est['d_efg']:.1f} ORtg）：</b>"
        f"eFG {fmt_val(kyo['eFG%'],'prop')} → リーグ平均 {fmt_val(est['lg_efg'],'prop')}。"
        "リムと3Pへショットを寄せる（低効率ミッドの削減）、"
        "オープン3Pの創出、決定力ある選手への配球。", BULLET))
    A(Paragraph(
        f"● <b>③フリースロー改善（即効・効果 約+{est['d_ft']:.1f} ORtg）：</b>"
        f"FT% {fmt_val(kyo['FT%'],'prop')} → リーグ平均 {fmt_val(est['lg_ft'],'prop')}。"
        "反復練習で最も改善しやすい「タダの得点」。", BULLET))
    A(Paragraph(
        f"<b>合計インパクト（推定）：</b>ORtg {est['kyo_ortg']:.1f} → "
        f"約 {est['kyo_ortg']+est['total']:.1f}（+{est['total']:.1f}）。"
        f"これはリーグ平均 ORtg {est['lg_ortg']:.1f} 圏で、"
        "効率差（Net）を大幅に改善する。", BODY))
    A(Paragraph(
        "<b>守備側の優先：</b>ディフェンスリバウンドの確保（ボックスアウト徹底）と、"
        "被FG%の抑制（クローズアウト・リム保護）。スティール力という長所を活かしつつ、"
        "ギャンブルに伴う失点リスクを管理する。", BODY))

    # ---- PAGE 6 : conclusion ----
    A(PageBreak())
    A(Paragraph("5. 結論", H2))
    A(Paragraph(
        f"● {TEAM_JP}は{SEASON}、効率差 {kyo['eDiff']:+.1f}（{ediff_rank}位）と"
        "苦しんだが、<b>問題は明確で、かつ改善余地が具体的</b>。", BULLET))
    A(Paragraph(
        "● <b>攻撃が最優先</b>：ターンオーバー削減・シュート/フリースロー効率の改善だけで、"
        "オフェンスをリーグ平均圏へ引き上げられる（推定）。", BULLET))
    A(Paragraph(
        "● <b>長所（連携・プレッシャー・攻撃リバウンド）を土台に</b>、"
        "フィニッシュとボール管理、守備リバウンドを補えば、"
        "順位の大幅な改善が見込める。", BULLET))
    A(Spacer(1, 4))
    A(Paragraph("限界とデータ出典", H2))
    A(Paragraph(
        "● 相対分析であり、対戦相手の質・怪我・ロスター変更・戦術文脈は未調整。"
        "改善インパクトは単純化した推定（各弱点が独立に平均化する前提）。"
        "● 効率指標（ORtg/DRtg/Poss）は RealGM の推定に基づく。<br/>"
        f"● データ：RealGM — Japanese B.League {SEASON}（Advanced／Team／Opponent、"
        f"全{n}チーム）。RealGM のアクセス制限のためブラウザで取得しキャッシュ。<br/>"
        "● 生成コード：kyoto_hannaryz_analysis.py。図表・数値は保存データから"
        "自動生成され、再実行で完全に再現可能。", SMALL))

    doc.build(story)
    return out


# -------------------------------------------------------------------------
# 6. Main
# -------------------------------------------------------------------------
def main():
    setup_japanese_font()
    adv, team, opp, m = load_data()
    cmp, kyo = compare_table(m)
    est = improvement_estimates(adv, team, m)

    figs = {
        "positioning": fig_positioning(m),
        "fourfactors": fig_fourfactors(cmp, m),
        "ranks": fig_ranks(cmp),
        "impact": fig_impact(est),
    }
    sans, serif = register_pdf_fonts()
    pdf = build_pdf(adv, team, opp, m, cmp, kyo, est, figs, sans, serif)

    print("\n=== DONE ===")
    print(cmp[["label", "kyoto", "league", "rank", "z"]].round(3).to_string(index=False))
    print("\nimprovement:", {k: round(v, 2) for k, v in est.items()})
    print("PDF:", pdf)


if __name__ == "__main__":
    main()
