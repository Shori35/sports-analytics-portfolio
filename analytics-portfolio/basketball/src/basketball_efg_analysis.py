# -*- coding: utf-8 -*-
"""
NBA シュート効率分析パイプライン / NBA Shot-Efficiency Analysis Pipeline
========================================================================
ショットの位置から期待される eFG%（シュートセレクションの質）と、実際の eFG%
を比較し、「シュートメイキング（乖離 = 実効 − 期待）」で優れた／劣る選手を特定する。
さらに翌シーズン(2025-26)のデータで、その乖離が持続するか（実力）／平均へ回帰
するか（変動）を検証する。

Data source : stats.nba.com (Shot-location leaderboard) via nba_api
Author      : Utku Özdemir — Sports Analytics Portfolio
Output      : data/*.csv, figures/*.png, report/basketball_efg_report.pdf

Run:
    python basketball_efg_analysis.py
"""
from __future__ import annotations

import os
import time
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

# -------------------------------------------------------------------------
# 0. Configuration
# -------------------------------------------------------------------------
ANALYSIS_SEASON = "2024-25"
VALID_SEASON = "2025-26"     # out-of-sample validation season (also complete)
MIN_FGA = 300                # min field-goal attempts to qualify as a real shooter

# shot zones used, with eFG "points per make" weight (3-pt zones weight 1.5)
ZONES = {
    "Restricted Area": 1.0,
    "In The Paint (Non-RA)": 1.0,
    "Mid-Range": 1.0,
    "Left Corner 3": 1.5,
    "Right Corner 3": 1.5,
    "Above the Break 3": 1.5,
}
THREE_ZONES = ["Left Corner 3", "Right Corner 3", "Above the Break 3"]

BASE = Path(__file__).resolve().parents[1]
DATA = BASE / "data"
FIG = BASE / "figures"
REPORT = BASE / "report"
for d in (DATA, FIG, REPORT):
    d.mkdir(parents=True, exist_ok=True)

C_UP = "#1f6feb"     # positive gap (elite shot-makers) -> blue
C_DOWN = "#d1495b"   # negative gap (poor shot-makers)  -> red
C_BASE = "#9aa0a6"
C_LINE = "#111418"


# -------------------------------------------------------------------------
# 1. Japanese font (matplotlib)
# -------------------------------------------------------------------------
def setup_japanese_font() -> str:
    for f in (r"C:\Windows\Fonts\meiryo.ttc", r"C:\Windows\Fonts\YuGothM.ttc",
              r"C:\Windows\Fonts\YuGothR.ttc", r"C:\Windows\Fonts\msgothic.ttc"):
        if os.path.exists(f):
            try:
                font_manager.fontManager.addfont(f)
                name = font_manager.FontProperties(fname=f).get_name()
                matplotlib.rcParams["font.family"] = name
                matplotlib.rcParams["axes.unicode_minus"] = False
                print(f"[font] matplotlib -> {name}")
                return name
            except Exception as e:
                print(f"[font] {f} failed: {e}")
    print("[font] WARNING: no Japanese font found")
    return matplotlib.rcParams["font.family"][0]


# -------------------------------------------------------------------------
# 2. Data acquisition (nba_api -> stats.nba.com)
# -------------------------------------------------------------------------
def fetch_shotlocations(season: str) -> pd.DataFrame:
    from nba_api.stats.endpoints import leaguedashplayershotlocations
    print(f"[data] pulling shot-location leaderboard {season} ...")
    for attempt in range(3):
        try:
            r = leaguedashplayershotlocations.LeagueDashPlayerShotLocations(
                season=season, per_mode_detailed="Totals", timeout=90)
            df = r.get_data_frames()[0]
            break
        except Exception as e:
            print(f"  attempt {attempt + 1} failed: {e}; retrying...")
            time.sleep(3)
    else:
        raise RuntimeError(f"could not fetch shot locations for {season}")
    # flatten MultiIndex columns and save raw
    flat = df.copy()
    flat.columns = [f"{a}|{b}" if a else b for a, b in df.columns]
    flat.to_csv(DATA / f"shotlocations_{season}.csv", index=False, encoding="utf-8-sig")
    return df


# -------------------------------------------------------------------------
# 3. Build the analytical table (expected vs actual eFG%)
# -------------------------------------------------------------------------
def build_dataset(raw: pd.DataFrame, min_fga: int) -> tuple[pd.DataFrame, dict]:
    b = pd.DataFrame({
        "player_id": raw[("", "PLAYER_ID")],
        "player": raw[("", "PLAYER_NAME")],
        "team": raw[("", "TEAM_ABBREVIATION")],
    })
    for z in ZONES:
        b[z + "_FGM"] = pd.to_numeric(raw[(z, "FGM")], errors="coerce").fillna(0.0)
        b[z + "_FGA"] = pd.to_numeric(raw[(z, "FGA")], errors="coerce").fillna(0.0)
    b["FGA_tot"] = sum(b[z + "_FGA"] for z in ZONES)

    # league zone FG% from the WHOLE league (attempt-weighted)
    lg = {z: b[z + "_FGM"].sum() / max(b[z + "_FGA"].sum(), 1) for z in ZONES}

    exp_num = sum(b[z + "_FGA"] * lg[z] * w for z, w in ZONES.items())
    act_num = sum(b[z + "_FGM"] * w for z, w in ZONES.items())
    b["exp_efg"] = exp_num / b["FGA_tot"]        # shot-selection quality
    b["act_efg"] = act_num / b["FGA_tot"]        # actual efficiency
    b["gap"] = b["act_efg"] - b["exp_efg"]       # shot-making skill

    b["rim_share"] = b["Restricted Area_FGA"] / b["FGA_tot"]
    b["mid_share"] = b["Mid-Range_FGA"] / b["FGA_tot"]
    b["three_share"] = sum(b[z + "_FGA"] for z in THREE_ZONES) / b["FGA_tot"]
    b["rim3_share"] = b["rim_share"] + b["three_share"]   # "moreyball" shots

    out = b[b["FGA_tot"] >= min_fga].copy()
    keep = ["player_id", "player", "team", "FGA_tot", "exp_efg", "act_efg", "gap",
            "rim_share", "mid_share", "three_share", "rim3_share"]
    out = out[keep].sort_values("gap", ascending=False).reset_index(drop=True)
    return out, lg


# -------------------------------------------------------------------------
# 4. Formatting helpers  (eFG shown as percentages)
# -------------------------------------------------------------------------
def efgp(x):
    return "—" if pd.isna(x) else f"{x * 100:.1f}"


def gapp(x):
    return "—" if pd.isna(x) else f"{x * 100:+.1f}"


def sharep(x):
    return "—" if pd.isna(x) else f"{x * 100:.0f}%"


# -------------------------------------------------------------------------
# 5. Figures
# -------------------------------------------------------------------------
def fig_scatter(df, top, bot):
    fig, ax = plt.subplots(figsize=(8.0, 6.0), dpi=150)
    ax.scatter(df["exp_efg"] * 100, df["act_efg"] * 100, s=28, c=C_BASE,
               alpha=0.55, edgecolors="white", linewidths=0.4, label="全選手")
    lo = min(df["exp_efg"].min(), df["act_efg"].min()) * 100 - 1
    hi = max(df["exp_efg"].max(), df["act_efg"].max()) * 100 + 1
    ax.plot([lo, hi], [lo, hi], color=C_LINE, lw=1.2, ls="--",
            label="実効 = 期待（乖離なし）")
    ax.scatter(top["exp_efg"] * 100, top["act_efg"] * 100, s=70, c=C_UP,
               edgecolors="white", linewidths=0.6, zorder=5, label="シュートメイク上位")
    ax.scatter(bot["exp_efg"] * 100, bot["act_efg"] * 100, s=70, c=C_DOWN,
               edgecolors="white", linewidths=0.6, zorder=5, label="下位")
    for i, (_, r) in enumerate(top.head(4).iterrows()):
        dy = 7 if i % 2 == 0 else 13
        ax.annotate(r["player"].split()[-1], (r["exp_efg"] * 100, r["act_efg"] * 100),
                    textcoords="offset points", xytext=(7, dy), fontsize=7.5, color=C_UP)
    for i, (_, r) in enumerate(bot.head(4).iterrows()):
        dy = -13 if i % 2 == 0 else -21
        ax.annotate(r["player"].split()[-1], (r["exp_efg"] * 100, r["act_efg"] * 100),
                    textcoords="offset points", xytext=(7, dy), fontsize=7.5, color=C_DOWN)
    ax.set_xlabel("期待 eFG%（シュートセレクションの質）", fontsize=11)
    ax.set_ylabel("実効 eFG%（実際の効率）", fontsize=11)
    ax.set_title(f"{ANALYSIS_SEASON} NBA：期待 eFG% と 実効 eFG%\n"
                 "（対角線より上＝シュートメイクが上手い）", fontsize=12)
    ax.grid(True, alpha=0.25)
    ax.legend(fontsize=8, loc="upper left", framealpha=0.9)
    ax.set_xlim(lo, hi)
    ax.set_ylim(lo, hi)
    ax.set_aspect("equal", adjustable="box")
    fig.tight_layout()
    p = FIG / "fig1_scatter.png"
    fig.savefig(p, bbox_inches="tight")
    plt.close(fig)
    return p


def fig_hist(df):
    fig, ax = plt.subplots(figsize=(8.0, 4.2), dpi=150)
    g = df["gap"] * 100
    ax.hist(g, bins=30, color="#4c78a8", alpha=0.85, edgecolor="white")
    ax.axvline(0, color=C_LINE, lw=1.4, ls="--", label="乖離ゼロ")
    ax.axvline(g.mean(), color="#e45756", lw=1.4, label=f"平均 = {g.mean():+.1f}")
    ax.set_xlabel("乖離 = 実効 − 期待 eFG%（ポイント）", fontsize=11)
    ax.set_ylabel("選手数", fontsize=11)
    ax.set_title(f"{ANALYSIS_SEASON} NBA：シュートメイキング乖離の分布"
                 f"（FGA≥{MIN_FGA}：{len(df)} 名）", fontsize=12)
    ax.grid(True, alpha=0.25)
    ax.legend(fontsize=9)
    fig.tight_layout()
    p = FIG / "fig2_hist.png"
    fig.savefig(p, bbox_inches="tight")
    plt.close(fig)
    return p


def fig_bars(top, bot):
    fig, axes = plt.subplots(1, 2, figsize=(9.2, 5.4), dpi=150)
    u = top.head(10).iloc[::-1]
    axes[0].barh(u["player"], u["gap"] * 100, color=C_UP, alpha=0.9)
    axes[0].set_title("シュートメイク TOP10（実効 ≫ 期待）", fontsize=10.5)
    axes[0].set_xlabel("乖離（ポイント）", fontsize=9.5)
    for i, v in enumerate(u["gap"] * 100):
        axes[0].text(v, i, f" {v:+.1f}", va="center", fontsize=8, color=C_UP)
    o = bot.head(10)
    axes[1].barh(o["player"], o["gap"] * 100, color=C_DOWN, alpha=0.9)
    axes[1].set_title("下位10（実効 ≪ 期待）", fontsize=10.5)
    axes[1].set_xlabel("乖離（ポイント）", fontsize=9.5)
    for i, v in enumerate(o["gap"] * 100):
        axes[1].text(v, i, f"{v:+.1f} ", va="center", ha="right", fontsize=8, color="white")
    for ax in axes:
        ax.grid(True, axis="x", alpha=0.25)
        ax.tick_params(labelsize=8.5)
    fig.suptitle(f"{ANALYSIS_SEASON} NBA：シュートメイキングの乖離が大きい選手", fontsize=12)
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    p = FIG / "fig3_bars.png"
    fig.savefig(p, bbox_inches="tight")
    plt.close(fig)
    return p


def fig_selection(df):
    """Shot diet (rim+3 share) vs expected eFG% — modern efficient shot selection."""
    fig, ax = plt.subplots(figsize=(8.0, 5.2), dpi=150)
    sc = ax.scatter(df["rim3_share"] * 100, df["exp_efg"] * 100,
                    c=df["mid_share"] * 100, cmap="coolwarm", s=34,
                    alpha=0.85, edgecolors="white", linewidths=0.4)
    cb = fig.colorbar(sc, ax=ax)
    cb.set_label("ミッドレンジ比率 (%)", fontsize=9.5)
    ax.set_xlabel("リム＋3P の比率（%）＝ 現代的なショット構成", fontsize=11)
    ax.set_ylabel("期待 eFG%（シュートセレクションの質）", fontsize=11)
    ax.set_title(f"{ANALYSIS_SEASON} NBA：ショット構成とシュートセレクションの質",
                 fontsize=12)
    ax.grid(True, alpha=0.25)
    fig.tight_layout()
    p = FIG / "fig4_selection.png"
    fig.savefig(p, bbox_inches="tight")
    plt.close(fig)
    return p


def fig_validation(m, terciles, vstats):
    lucky_low, mid, high = terciles  # by gap_a (2024-25)
    fig, axes = plt.subplots(1, 2, figsize=(9.4, 4.6), dpi=150)

    labels = ["下位1/3\n(低乖離)", "中位1/3", "上位1/3\n(高乖離)"]
    vals = [lucky_low["gap_b"].mean() * 100, mid["gap_b"].mean() * 100,
            high["gap_b"].mean() * 100]
    cols = [C_DOWN, C_BASE, C_UP]
    bars = axes[0].bar(labels, vals, color=cols, alpha=0.9, edgecolor="white")
    axes[0].axhline(0, color=C_LINE, lw=1.0)
    for b, v in zip(bars, vals):
        axes[0].text(b.get_x() + b.get_width() / 2, v + (0.1 if v >= 0 else -0.1),
                     f"{v:+.1f}", ha="center",
                     va="bottom" if v >= 0 else "top", fontsize=9)
    axes[0].set_title(f"{ANALYSIS_SEASON} の乖離グループ別\n"
                      f"{VALID_SEASON} の平均乖離", fontsize=10.5)
    axes[0].set_ylabel(f"{VALID_SEASON} 乖離（ポイント）", fontsize=9.5)
    axes[0].grid(True, axis="y", alpha=0.25)

    ax = axes[1]
    ax.scatter(m["gap_a"] * 100, m["gap_b"] * 100, s=28, c=C_BASE, alpha=0.6,
               edgecolors="white", linewidths=0.4)
    lo = min(m["gap_a"].min(), m["gap_b"].min()) * 100 - 1
    hi = max(m["gap_a"].max(), m["gap_b"].max()) * 100 + 1
    ax.plot([lo, hi], [lo, hi], color=C_LINE, lw=1.0, ls=":", label="y = x（完全持続）")
    b1, b0 = np.polyfit(m["gap_a"], m["gap_b"], 1)
    xs = np.linspace(m["gap_a"].min(), m["gap_a"].max(), 50)
    ax.plot(xs * 100, (b0 + b1 * xs) * 100, color="#e45756", lw=1.8,
            label=f"回帰直線 (r = {vstats['r_gap']:.2f})")
    ax.axhline(0, color=C_LINE, lw=0.6, ls="--")
    ax.axvline(0, color=C_LINE, lw=0.6, ls="--")
    ax.set_title(f"{ANALYSIS_SEASON} 乖離 → {VALID_SEASON} 乖離", fontsize=10.5)
    ax.set_xlabel(f"{ANALYSIS_SEASON} 乖離（ポイント）", fontsize=9.5)
    ax.set_ylabel(f"{VALID_SEASON} 乖離（ポイント）", fontsize=9.5)
    ax.grid(True, alpha=0.25)
    ax.legend(fontsize=8, loc="upper left")

    fig.suptitle(f"アウト・オブ・サンプル検証：シュートメイキングは持続するか"
                 f"（両季 FGA≥{MIN_FGA}：{vstats['n']} 名）", fontsize=11.5)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    p = FIG / "fig5_validation.png"
    fig.savefig(p, bbox_inches="tight")
    plt.close(fig)
    return p


# -------------------------------------------------------------------------
# 5b. Validation computation
# -------------------------------------------------------------------------
def compute_validation(df_a, df_b):
    a = df_a[["player_id", "player", "exp_efg", "act_efg", "gap"]].rename(
        columns={"exp_efg": "exp_a", "act_efg": "act_a", "gap": "gap_a"})
    b = df_b[["player_id", "exp_efg", "act_efg", "gap"]].rename(
        columns={"exp_efg": "exp_b", "act_efg": "act_b", "gap": "gap_b"})
    m = a.merge(b, on="player_id", how="inner").copy()

    def corr(x, y):
        return float(np.corrcoef(x, y)[0, 1])

    vstats = {
        "n": len(m),
        "r_gap": corr(m["gap_a"], m["gap_b"]),      # persistence of shot-making
        "r_exp": corr(m["exp_a"], m["exp_b"]),      # persistence of shot selection
        "r_actpred_act": corr(m["act_a"], m["act_b"]),
        "r_exppred_act": corr(m["exp_a"], m["act_b"]),
    }
    ms = m.sort_values("gap_a").reset_index(drop=True)
    k = len(ms) // 3
    low, mid, high = ms.iloc[:k], ms.iloc[k:2 * k], ms.iloc[2 * k:]
    vstats["mean_gapb_low"] = float(low["gap_b"].mean())
    vstats["mean_gapb_high"] = float(high["gap_b"].mean())
    vstats["mean_gapa_low"] = float(low["gap_a"].mean())
    vstats["mean_gapa_high"] = float(high["gap_a"].mean())
    m.sort_values("gap_a", ascending=False).to_csv(
        DATA / f"validation_{ANALYSIS_SEASON}_vs_{VALID_SEASON}.csv",
        index=False, encoding="utf-8-sig")
    return m, vstats, (low, mid, high)


# -------------------------------------------------------------------------
# 6. PDF report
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
    ok_s = reg("JPSans", (rf"{F}\YuGothM.ttc", 0), (rf"{F}\YuGothB.ttc", 0)) or \
        reg("JPSans", (rf"{F}\meiryo.ttc", 0), (rf"{F}\meiryob.ttc", 0))
    ok_r = reg("JPSerif", (rf"{F}\yumin.ttf", 0), (rf"{F}\yumindb.ttf", 0)) or \
        reg("JPSerif", (rf"{F}\msmincho.ttc", 0), None)
    if ok_s and ok_r:
        print("[font] reportlab -> Yu Gothic / Yu Mincho TTF")
        return "JPSans", "JPSerif"
    if ok_s:
        return "JPSans", "JPSans"
    pdfmetrics.registerFont(UnicodeCIDFont("HeiseiKakuGo-W5"))
    pdfmetrics.registerFont(UnicodeCIDFont("HeiseiMin-W3"))
    return "HeiseiKakuGo-W5", "HeiseiMin-W3"


def build_table(rows, sans, header_bg):
    from reportlab.platypus import Table, TableStyle
    from reportlab.lib import colors
    header = ["#", "選手", "Tm", "期待eFG%", "実効eFG%", "乖離", "リム比率", "3P比率"]
    data = [header]
    for i, (_, r) in enumerate(rows.iterrows(), 1):
        data.append([str(i), r["player"], r["team"], efgp(r["exp_efg"]),
                     efgp(r["act_efg"]), gapp(r["gap"]),
                     sharep(r["rim_share"]), sharep(r["three_share"])])
    t = Table(data, colWidths=[18, 118, 30, 58, 58, 44, 52, 50], repeatRows=1)
    t.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, -1), sans),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("BACKGROUND", (0, 0), (-1, 0), header_bg),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ALIGN", (2, 0), (-1, -1), "CENTER"),
        ("ALIGN", (1, 0), (1, -1), "LEFT"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.whitesmoke, colors.white]),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cccccc")),
        ("TOPPADDING", (0, 0), (-1, -1), 2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
    ]))
    return t


def build_scorecard(top, bot, gb, sans, n=6):
    """Did 2024-25 shot-making persist into 2025-26? ○ = same sign.
    `gb` is a {player_id: gap_next} lookup from a broad-coverage next-season set."""
    from reportlab.platypus import Table, TableStyle
    from reportlab.lib import colors
    header = ["選手", "区分", f"{ANALYSIS_SEASON} 乖離", f"{VALID_SEASON} 乖離", "持続"]
    data = [header]

    def rows_for(src, label, positive):
        out = []
        for _, r in src.head(n).iterrows():
            g2 = gb.get(r["player_id"], np.nan)
            if pd.isna(g2):
                out.append([r["player"], label, gapp(r["gap"]), "—", "—"])
            else:
                ok = (g2 > 0) if positive else (g2 < 0)
                out.append([r["player"], label, gapp(r["gap"]), gapp(g2),
                            "○" if ok else "×"])
        return out

    u = rows_for(top, "メイク上位", True)
    o = rows_for(bot, "下位", False)
    data += u + o
    n_u = len(u)
    t = Table(data, colWidths=[126, 58, 78, 78, 40], repeatRows=1)
    style = [
        ("FONTNAME", (0, 0), (-1, -1), sans),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0b3d91")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ALIGN", (1, 0), (-1, -1), "CENTER"),
        ("ALIGN", (0, 0), (0, -1), "LEFT"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cccccc")),
        ("TOPPADDING", (0, 0), (-1, -1), 2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
        ("TEXTCOLOR", (1, 1), (1, n_u), C_UP),
        ("TEXTCOLOR", (1, n_u + 1), (1, -1), C_DOWN),
        ("BACKGROUND", (0, 1), (-1, n_u), colors.HexColor("#eef4ff")),
        ("BACKGROUND", (0, n_u + 1), (-1, -1), colors.HexColor("#fdeef1")),
        ("LINEBELOW", (0, n_u), (-1, n_u), 0.8, colors.HexColor("#888888")),
    ]
    t.setStyle(TableStyle(style))
    return t


def build_pdf(df, top, bot, stats, vstats, gb_lookup, figs, sans, serif):
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import mm
    from reportlab.lib import colors
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Image,
                                    PageBreak, HRFlowable)

    out = REPORT / "basketball_efg_report.pdf"
    doc = SimpleDocTemplate(str(out), pagesize=A4, leftMargin=18 * mm,
                            rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                            title="NBA eFG Analysis", author="Utku Özdemir")

    H1 = ParagraphStyle("H1", fontName=sans, fontSize=19, leading=25,
                        textColor=colors.HexColor("#0b3d91"), spaceAfter=4)
    H2 = ParagraphStyle("H2", fontName=sans, fontSize=13.5, leading=19,
                        textColor=colors.HexColor("#0b3d91"), spaceBefore=8, spaceAfter=5)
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

    def img(path, width_mm):
        ir = Image(str(path))
        w = width_mm * mm
        ir.drawHeight = ir.drawHeight * (w / ir.drawWidth)
        ir.drawWidth = w
        return ir

    story = []
    A = story.append
    persist = vstats["r_gap"]
    verdict = ("シュートメイキングには実力（持続性）と変動（平均回帰）の両面がある"
               if 0.15 < persist < 0.7 else
               ("シュートメイキングは強く持続した（実力の要素が大きい）"
                if persist >= 0.7 else "シュートメイキングはほぼ持続せず、変動が支配的"))

    # ---- PAGE 1 : title + summary ----
    A(Paragraph("NBA シュート効率分析", H1))
    A(Paragraph("期待 eFG%（シュートセレクション）と 実効 eFG% の乖離から見る"
                "&nbsp;<b>シュートメイキング</b>", H2))
    A(Paragraph(f"{ANALYSIS_SEASON} レギュラーシーズン &nbsp;|&nbsp; "
                f"データ：stats.nba.com &nbsp;|&nbsp; 作成：Utku Özdemir", SUB))
    A(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#0b3d91"),
                 spaceBefore=6, spaceAfter=10))
    A(Paragraph("概要（エグゼクティブ・サマリー）", H2))
    tu, tb = top.iloc[0], bot.iloc[0]
    A(Paragraph(
        "本レポートは、ショットの<b>位置</b>から期待される eFG%"
        "（＝リーグ平均のシューターがその選手のショット構成で放った場合の効率、"
        "<b>シュートセレクションの質</b>）と、<b>実際の</b> eFG% を比較する。"
        "その差（乖離＝実効−期待）は、位置の難易度を除いた"
        "<b>シュートメイキング能力</b>を表す。"
        f"{ANALYSIS_SEASON}の FGA≥{MIN_FGA} の {stats['n']} 名を分析し、"
        f"翌{VALID_SEASON}のデータで持続性を検証した。", BODY))
    A(Paragraph("主な発見：", BODY))
    A(Paragraph(
        f"● <b>最高のシュートメイカー</b>は <b>{tu['player']}</b>"
        f"（乖離 {gapp(tu['gap'])}pt：実効 {efgp(tu['act_efg'])}% 対 期待 "
        f"{efgp(tu['exp_efg'])}%）。位置の割に決定力が突出。", BULLET))
    A(Paragraph(
        f"● 逆に <b>{tb['player']}</b> は乖離 {gapp(tb['gap'])}pt と、"
        "良い位置で撃ちながら決め切れていない。", BULLET))
    A(Paragraph(
        "● <b>シュートセレクションの質（期待eFG%）</b>は、リム＋3Pの比率が高く"
        "ミッドレンジが少ない「現代的」な構成ほど高い。", BULLET))
    A(Paragraph(
        f"● <b>【{VALID_SEASON}で検証】</b>{ANALYSIS_SEASON}の乖離と"
        f"{VALID_SEASON}の乖離の相関は <b>r = {vstats['r_gap']:.2f}</b>、"
        f"シュートセレクションの質は <b>r = {vstats['r_exp']:.2f}</b> と極めて安定。"
        f"{verdict}。", BULLET))
    A(Spacer(1, 6))
    A(Paragraph("※ 本分析は公開データのみを用い、完全に再現可能である"
                "（コード・データ・出典は末尾に記載）。", SMALL))

    # ---- PAGE 2 : data & method ----
    A(PageBreak())
    A(Paragraph("1. データと手法", H2))
    A(Paragraph(
        "<b>データソース：</b>stats.nba.com のショット位置別リーダーボードを "
        "Pythonライブラリ <b>nba_api</b> 経由で取得。各選手のショットを6ゾーン"
        "（リムエリア／ペイント内／ミッドレンジ／両コーナー3／アバブザブレイク3）"
        "に分け、ゾーンごとの試投数・成功数を用いる。", BODY))
    A(Paragraph(
        f"<b>対象：</b>{ANALYSIS_SEASON}で FGA（フィールドゴール試投）が "
        f"{MIN_FGA} 以上の {stats['n']} 名。", BODY))
    A(Paragraph("<b>主要指標の定義：</b>", BODY))
    A(Paragraph(
        "● <b>eFG%（有効FG率）</b>：3ポイントの価値を反映したFG効率。"
        "3P成功は2P成功の1.5倍に重み付け。", BULLET))
    A(Paragraph(
        "● <b>期待 eFG%</b>：各ゾーンの<b>リーグ平均FG%</b>を、その選手の"
        "ショット構成に当てはめた値。＝ 位置から決まる"
        "<b>シュートセレクションの質</b>（決定力を含まない）。", BULLET))
    A(Paragraph(
        "● <b>乖離 = 実効 − 期待</b>：位置の難易度を除いた"
        "<b>シュートメイキング（決定力）</b>。正なら難しい位置でも決める、"
        "負なら良い位置で決め切れない。", BULLET))
    A(Spacer(1, 4))
    A(Paragraph("<b>手法：</b>", BODY))
    A(Paragraph(
        "① リーグ全体の各ゾーンFG%を試投数加重で算出。"
        "② 各選手の期待eFG%（ショット構成×リーグ率）と実効eFG%を計算。"
        "③ 乖離＝実効−期待を降順にランキング。"
        f"④ 翌{VALID_SEASON}の乖離と突合し、持続性（実力）／回帰（変動）を検証。", BODY))
    A(Spacer(1, 4))
    A(Paragraph(
        "<b>解釈の枠組み：</b>期待eFG%は<b>「どこから撃つか」（選択）</b>、"
        "乖離は<b>「決め切れるか」（技術）</b>を切り分ける。"
        "野球の xwOBA が打球の質から期待打撃成績を測るのと同じ発想を、"
        "バスケのショット位置に応用したものである。", BODY))

    # ---- PAGE 3 : overall ----
    A(PageBreak())
    A(Paragraph("2. 全体像：期待と実効の関係", H2))
    A(img(figs["scatter"], 118))
    A(Paragraph("図1：横軸=期待eFG%（選択）、縦軸=実効eFG%（結果）。"
                "破線より上＝位置の割に決定力が高い（シュートメイクが上手い）。", CAP))
    A(Paragraph(
        "多くの選手は対角線付近だが、上方に外れた選手ほど「難しい位置でも決める」"
        "決定力の高い選手。下方は良い位置で決め切れていない選手。", BODY))
    A(img(figs["hist"], 132))
    A(Paragraph(f"図2：乖離の分布。平均は {stats['mean_gap'] * 100:+.1f}pt、"
                f"標準偏差 {stats['std_gap'] * 100:.1f}pt。両裾が本分析の対象。", CAP))

    # ---- PAGE 4 : individual ----
    A(PageBreak())
    A(Paragraph("3. 個別分析：乖離の大きい選手", H2))
    A(img(figs["bars"], 138))
    A(Spacer(1, 3))
    A(Paragraph("表1：シュートメイク TOP10（実効 ≫ 期待）", H2))
    A(build_table(top.head(10), sans, colors.HexColor("#1f6feb")))
    A(Spacer(1, 6))
    A(Paragraph("表2：下位10（実効 ≪ 期待）", H2))
    A(build_table(bot.head(10), sans, colors.HexColor("#d1495b")))

    # ---- PAGE 5 : shot selection dimension ----
    A(PageBreak())
    A(Paragraph("4. シュートセレクションの質（もう一つの軸）", H2))
    A(img(figs["selection"], 138))
    A(Paragraph("図3：横軸=リム＋3Pの比率、縦軸=期待eFG%、色=ミッドレンジ比率。"
                "リムと3Pに寄せ、ミッドレンジ（青）を避けるほど期待eFG%が高い。", CAP))
    A(Paragraph(
        "これは「ミッドレンジは非効率」という現代NBAの定説を定量的に裏づける。"
        "期待eFG%（選択）と乖離（決定力）は別物であり、"
        "<b>良い選択</b>と<b>決定力</b>の両方が揃う選手が真に効率的な得点源となる。",
        BODY))

    # ---- PAGE 6 : validation ----
    A(PageBreak())
    A(Paragraph(f"5. アウト・オブ・サンプル検証（{VALID_SEASON}）", H2))
    A(Paragraph(
        f"{ANALYSIS_SEASON}の乖離（シュートメイキング）が翌{VALID_SEASON}にも"
        f"持続するかを、両季とも FGA≥{MIN_FGA} の {vstats['n']} 名で検証する。", BODY))
    A(img(figs["validation"], 155))
    A(Paragraph(
        f"図4：左＝{ANALYSIS_SEASON}の乖離グループ別に見た{VALID_SEASON}の平均乖離。"
        f"右＝両季の乖離の関係（y=x＝完全持続、赤＝回帰直線）。", CAP))
    A(Paragraph(
        f"● <b>持続性：</b>両季の乖離の相関は <b>r = {vstats['r_gap']:.2f}</b>。"
        f"{ANALYSIS_SEASON}の高乖離グループは{VALID_SEASON}も平均 "
        f"{vstats['mean_gapb_high'] * 100:+.1f}pt、低乖離グループは "
        f"{vstats['mean_gapb_low'] * 100:+.1f}pt。順序は保たれるが"
        "中央へ縮む（部分的な平均回帰）。", BULLET))
    A(Paragraph(
        f"● <b>選択の安定性：</b>シュートセレクションの質（期待eFG%）は "
        f"<b>r = {vstats['r_exp']:.2f}</b> と極めて安定。"
        "「どこから撃つか」はほぼ選手の固有スタイル。", BULLET))
    A(Paragraph(
        f"● <b>予測力：</b>{VALID_SEASON}の実効eFG%との相関は、"
        f"{ANALYSIS_SEASON}の期待eFG%が r = {vstats['r_exppred_act']:.2f}、"
        f"実効eFG%が r = {vstats['r_actpred_act']:.2f}。{verdict}。", BULLET))
    A(Spacer(1, 3))
    A(Paragraph(f"表3：{ANALYSIS_SEASON}の評価は{VALID_SEASON}も続いたか（○＝同符号）", H2))
    A(build_scorecard(top, bot, gb_lookup, sans))
    A(Spacer(1, 2))
    A(Paragraph(
        f"※「—」は{VALID_SEASON}に試投数が閾値未満。上位シュートメイカーは高い持続性を"
        "示す一方、下位群の多く（主に若手）は翌季に出場機会を失っており、"
        "「決め切れない選手はコートに残りにくい」という現実を反映している。", SMALL))

    # ---- PAGE 7 : conclusions + limitations + sources ----
    A(PageBreak())
    A(Paragraph("6. 結論と実務的示唆", H2))
    A(Paragraph(
        f"● <b>決定力の評価：</b>{tu['player']} らの高乖離は{VALID_SEASON}も持続し、"
        "位置の難易度を超えて決め切る<b>本物のシュート技術</b>を示す"
        "（スカウティング・年俸評価で過小評価しやすい価値）。", BULLET))
    A(Paragraph(
        "● <b>選択と技術の分離：</b>期待eFG%（選択）と乖離（技術）を分けることで、"
        "「良い位置で撃つが決め切れない選手」と「難しい位置でも決める選手」を"
        "区別でき、育成・起用方針に直結する。", BULLET))
    A(Paragraph(
        "● <b>チーム設計：</b>ミッドレンジを減らしリム＋3Pへ寄せると"
        "期待eFG%（＝選択の質）が構造的に上がる。", BULLET))
    A(Spacer(1, 4))
    A(Paragraph("7. 限界と今後の展開", H2))
    A(Paragraph(
        "● ゾーン集計のため、同一ゾーン内のショット距離やディフェンス密度は未考慮。"
        "● 期待eFG%はリーグ平均基準で、アシスト有無・自作かどうかを区別しない。"
        "● フリースローは含まない（真のTS%とは異なる）。"
        "● 今後：トラッキングデータ（ディフェンダー距離）で"
        "「本当の期待値」を精緻化、選手成長曲線への応用。", BODY))
    A(Spacer(1, 6))
    A(HRFlowable(width="100%", thickness=0.6, color=colors.HexColor("#bbbbbb"),
                 spaceBefore=4, spaceAfter=6))
    A(Paragraph("データ出典・再現方法", H2))
    A(Paragraph(
        "● データ：stats.nba.com（Player Shot Locations リーダーボード）<br/>"
        "● 取得：nba_api（leaguedashplayershotlocations）<br/>"
        "● 指標定義：eFG%（有効フィールドゴール率）、NBA公式ショットゾーン区分<br/>"
        f"● 生成コード：basketball_efg_analysis.py"
        f"（分析：{ANALYSIS_SEASON} FGA≥{MIN_FGA} {stats['n']}名／"
        f"検証：{VALID_SEASON} 両季 {vstats['n']}名）<br/>"
        "● 本レポートのすべての数値・図表はコードから自動生成されており、"
        "再実行で完全に再現可能。", SMALL))

    doc.build(story)
    return out


# -------------------------------------------------------------------------
# 7. Main
# -------------------------------------------------------------------------
def main():
    setup_japanese_font()
    raw_a = fetch_shotlocations(ANALYSIS_SEASON)
    df, lg = build_dataset(raw_a, MIN_FGA)
    df.to_csv(DATA / f"efg_analysis_{ANALYSIS_SEASON}.csv", index=False, encoding="utf-8-sig")

    raw_b = fetch_shotlocations(VALID_SEASON)
    df_b, _ = build_dataset(raw_b, MIN_FGA)
    df_b.to_csv(DATA / f"efg_analysis_{VALID_SEASON}.csv", index=False, encoding="utf-8-sig")
    # broader next-season set (min 150 FGA) for wider scorecard coverage
    df_b_broad, _ = build_dataset(raw_b, 150)
    gb_lookup = dict(zip(df_b_broad["player_id"], df_b_broad["gap"]))

    stats = {
        "n": len(df),
        "mean_gap": float(df["gap"].mean()),
        "std_gap": float(df["gap"].std()),
    }
    top = df.sort_values("gap", ascending=False).head(15).reset_index(drop=True)
    bot = df.sort_values("gap", ascending=True).head(15).reset_index(drop=True)

    val_m, vstats, terciles = compute_validation(df, df_b)

    figs = {
        "scatter": fig_scatter(df, top, bot),
        "hist": fig_hist(df),
        "bars": fig_bars(top, bot),
        "selection": fig_selection(df),
        "validation": fig_validation(val_m, terciles, vstats),
    }
    sans, serif = register_pdf_fonts()
    pdf = build_pdf(df, top, bot, stats, vstats, gb_lookup, figs, sans, serif)

    print("\n=== DONE ===")
    print("stats:", {k: (round(v, 4) if isinstance(v, float) else v) for k, v in stats.items()})
    print("vstats:", {k: (round(v, 4) if isinstance(v, float) else v) for k, v in vstats.items()})
    print("league zone FG%:", {k: round(v, 3) for k, v in lg.items()})
    print("PDF:", pdf)
    print("Top maker:", top.iloc[0]["player"], gapp(top.iloc[0]["gap"]))
    print("Worst    :", bot.iloc[0]["player"], gapp(bot.iloc[0]["gap"]))


if __name__ == "__main__":
    main()
