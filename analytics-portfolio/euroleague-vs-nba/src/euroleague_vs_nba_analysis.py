# -*- coding: utf-8 -*-
"""
NBA vs EuroLeague スタイル比較 / NBA vs EuroLeague Style Comparison
==================================================================
2024-25レギュラーシーズンの公開データを用い、NBA と EuroLeague の
「オフェンスのテンポ（ショットクロックの使い方）・シュートセレクション・
効率・フィジカル/ディフェンス」の違いを定量比較する。
試合時間（48分 vs 40分）とペースの違いを、分数ベースの正規化と
100ポゼッションあたり指標で吸収して公平に比較する。

Data : stats.nba.com (nba_api) / EuroLeague API (euroleague_api)
Author : Utku Özdemir — Sports Analytics Portfolio
Output : data/*.csv, figures/*.png, report/euroleague_vs_nba_report.pdf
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
# 0. Config
# -------------------------------------------------------------------------
NBA_SEASON = "2024-25"
EL_SEASON = 2024                 # EuroLeague season start year -> 2024-25

BASE = Path(__file__).resolve().parents[1]
DATA = BASE / "data"
FIG = BASE / "figures"
REPORT = BASE / "report"
for d in (DATA, FIG, REPORT):
    d.mkdir(parents=True, exist_ok=True)

C_NBA = "#1d428a"     # NBA blue
C_EL = "#e8641c"      # EuroLeague orange
C_LINE = "#111418"

# EuroLeague shot coordinates are in cm from the basket; rim = within 150 cm
RIM_CM = 150.0


# -------------------------------------------------------------------------
# 1. Japanese font
# -------------------------------------------------------------------------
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
# 2. Core totals -> metrics (identical method for both leagues)
# -------------------------------------------------------------------------
def metrics_from_totals(league, gp, team_min, pts, fga, fgm, fg3a, fg3m,
                        fta, oreb, dreb, tov, ast):
    poss = fga + 0.44 * fta - oreb + tov
    total_game_sec = (team_min / 2) * 60          # two teams share the clock
    return {
        "league": league,
        "team_games": gp,
        "pace40": (poss / gp) * (40 / (team_min / gp)),
        "poss_len": total_game_sec / poss,
        "OffRtg": 100 * pts / poss,
        "eFG": 100 * (fgm + 0.5 * fg3m) / fga,
        "TS": 100 * pts / (2 * (fga + 0.44 * fta)),
        "TPAr": 100 * fg3a / fga,
        "FTr": fta / fga,
        "TOVpct": 100 * tov / poss,
        "OREBpct": 100 * oreb / (oreb + dreb),
        "AST100": 100 * ast / poss,
        "FG3pct": 100 * fg3m / fg3a,
    }


# -------------------------------------------------------------------------
# 3. EuroLeague data
# -------------------------------------------------------------------------
def fetch_el_core():
    from euroleague_api import team_stats
    el = team_stats.TeamStats(competition="E").get_team_stats_single_season(
        endpoint="traditional", season=EL_SEASON, phase_type_code=None,
        statistic_mode="Accumulated")
    el.to_csv(DATA / f"el_team_totals_{EL_SEASON}.csv", index=False, encoding="utf-8-sig")
    S = lambda c: float(el[c].sum())
    return metrics_from_totals(
        "EuroLeague", S("gamesPlayed"), S("minutesPlayed"), S("pointsScored"),
        S("twoPointersAttempted") + S("threePointersAttempted"),
        S("twoPointersMade") + S("threePointersMade"),
        S("threePointersAttempted"), S("threePointersMade"),
        S("freeThrowsAttempted"), S("offensiveRebounds"), S("defensiveRebounds"),
        S("turnovers"), S("assists"))


def fetch_el_shot_shares():
    """rim / mid / three share of FGA from EuroLeague shot data (cached)."""
    cache = DATA / f"el_shots_{EL_SEASON}.csv"
    if cache.exists():
        df = pd.read_csv(cache)
    else:
        from euroleague_api import shot_data
        print("[data] pulling EuroLeague shot data (one-time, ~minutes) ...")
        df = shot_data.ShotData(competition="E").get_game_shot_data_single_season(EL_SEASON)
        df.to_csv(cache, index=False, encoding="utf-8-sig")
    df = df[df["Phase"] == "RS"].copy()
    # keep field goals only (exclude free throws)
    idc = df["ID_ACTION"].astype(str)
    fg = df[idc.str.contains("FG")].copy()
    fg["is3"] = idc[fg.index].str.startswith("3")
    dist = np.sqrt(fg["COORD_X"].astype(float) ** 2 + fg["COORD_Y"].astype(float) ** 2)
    n = len(fg)
    three = int(fg["is3"].sum())
    rim = int(((~fg["is3"]) & (dist < RIM_CM)).sum())
    mid = n - three - rim
    return {"rim": 100 * rim / n, "mid": 100 * mid / n, "three": 100 * three / n}


# -------------------------------------------------------------------------
# 4. NBA data
# -------------------------------------------------------------------------
def fetch_nba_core():
    from nba_api.stats.endpoints import leaguedashteamstats
    nb = leaguedashteamstats.LeagueDashTeamStats(
        season=NBA_SEASON, season_type_all_star="Regular Season",
        per_mode_detailed="Totals", measure_type_detailed_defense="Base",
        timeout=60).get_data_frames()[0]
    nb.to_csv(DATA / f"nba_team_totals_{NBA_SEASON}.csv", index=False, encoding="utf-8-sig")
    N = lambda c: float(nb[c].sum())
    return metrics_from_totals(
        "NBA", N("GP"), N("MIN"), N("PTS"), N("FGA"), N("FGM"), N("FG3A"),
        N("FG3M"), N("FTA"), N("OREB"), N("DREB"), N("TOV"), N("AST"))


def fetch_nba_shot_shares():
    from nba_api.stats.endpoints import leaguedashplayershotlocations
    r = leaguedashplayershotlocations.LeagueDashPlayerShotLocations(
        season=NBA_SEASON, per_mode_detailed="Totals", timeout=90)
    df = r.get_data_frames()[0]

    def zsum(zone):
        return pd.to_numeric(df[(zone, "FGA")], errors="coerce").fillna(0).sum()

    rim = zsum("Restricted Area")
    mid = zsum("In The Paint (Non-RA)") + zsum("Mid-Range")
    three = zsum("Left Corner 3") + zsum("Right Corner 3") + zsum("Above the Break 3")
    tot = rim + mid + three
    return {"rim": 100 * rim / tot, "mid": 100 * mid / tot, "three": 100 * three / tot}


# -------------------------------------------------------------------------
# 5. Figures
# -------------------------------------------------------------------------
def _duo_bar(ax, nba_v, el_v, title, fmt="{:.1f}", ylabel="", note=""):
    bars = ax.bar(["NBA", "EuroLeague"], [nba_v, el_v], color=[C_NBA, C_EL],
                  alpha=0.92, edgecolor="white", width=0.6)
    for b, v in zip(bars, [nba_v, el_v]):
        ax.text(b.get_x() + b.get_width() / 2, v, fmt.format(v), ha="center",
                va="bottom", fontsize=10.5, fontweight="bold")
    ax.set_title(title, fontsize=11)
    if ylabel:
        ax.set_ylabel(ylabel, fontsize=9.5)
    ax.grid(True, axis="y", alpha=0.25)
    ax.margins(y=0.2)
    if note:
        ax.set_xlabel(note, fontsize=8.5, color="#666666")


def fig_tempo(nba, el):
    fig, axes = plt.subplots(1, 2, figsize=(8.6, 4.4), dpi=150)
    _duo_bar(axes[0], nba["pace40"], el["pace40"], "ペース（40分あたりポゼッション）",
             fmt="{:.1f}", ylabel="ポゼッション/40分")
    _duo_bar(axes[1], nba["poss_len"], el["poss_len"],
             "平均ポゼッション時間（秒）\n＝ショットクロックの使い方",
             fmt="{:.1f}s", ylabel="秒/ポゼッション")
    fig.suptitle("テンポ：NBA は速く、EuroLeague は時間を使う", fontsize=12.5)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    p = FIG / "fig1_tempo.png"
    fig.savefig(p, bbox_inches="tight")
    plt.close(fig)
    return p


def fig_shots(nba_s, el_s, nba, el):
    fig, axes = plt.subplots(1, 2, figsize=(9.2, 4.6), dpi=150)
    # left: rim/mid/three distribution grouped
    cats = ["リム", "ミッド", "3P"]
    x = np.arange(3); w = 0.38
    axes[0].bar(x - w / 2, [nba_s["rim"], nba_s["mid"], nba_s["three"]], w,
                label="NBA", color=C_NBA, alpha=0.92, edgecolor="white")
    axes[0].bar(x + w / 2, [el_s["rim"], el_s["mid"], el_s["three"]], w,
                label="EuroLeague", color=C_EL, alpha=0.92, edgecolor="white")
    for i, (a, b) in enumerate(zip([nba_s["rim"], nba_s["mid"], nba_s["three"]],
                                   [el_s["rim"], el_s["mid"], el_s["three"]])):
        axes[0].text(i - w / 2, a, f"{a:.0f}", ha="center", va="bottom", fontsize=8)
        axes[0].text(i + w / 2, b, f"{b:.0f}", ha="center", va="bottom", fontsize=8)
    axes[0].set_xticks(x); axes[0].set_xticklabels(cats)
    axes[0].set_ylabel("全FG試投に占める割合(%)", fontsize=9.5)
    axes[0].set_title("シュートの位置構成", fontsize=11)
    axes[0].legend(fontsize=8.5); axes[0].grid(True, axis="y", alpha=0.25)
    axes[0].margins(y=0.18)
    # right: 3PA rate
    _duo_bar(axes[1], nba["TPAr"], el["TPAr"], "3P試投率（3PA/FGA）",
             fmt="{:.1f}%", ylabel="%")
    fig.suptitle("シュートセレクション：3P比率はほぼ同等、2Pの中身が違う", fontsize=12.5)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    p = FIG / "fig2_shots.png"
    fig.savefig(p, bbox_inches="tight")
    plt.close(fig)
    return p


def fig_efficiency(nba, el):
    metrics = [
        ("eFG", "eFG%", "{:.1f}"),
        ("TS", "TS%", "{:.1f}"),
        ("OREBpct", "オフェンスリバウンド率%", "{:.1f}"),
        ("TOVpct", "ターンオーバー率%", "{:.1f}"),
        ("FTr", "フリースロー率(FTA/FGA)", "{:.2f}"),
        ("OffRtg", "攻撃効率(100poss得点)", "{:.1f}"),
    ]
    fig, axes = plt.subplots(2, 3, figsize=(9.4, 6.2), dpi=150)
    for ax, (key, title, fmt) in zip(axes.ravel(), metrics):
        _duo_bar(ax, nba[key], el[key], title, fmt=fmt)
        ax.tick_params(labelsize=8.5)
    fig.suptitle("効率とフィジカル：EuroLeague は高効率・高リバウンド・高TOV",
                 fontsize=12.5)
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    p = FIG / "fig3_efficiency.png"
    fig.savefig(p, bbox_inches="tight")
    plt.close(fig)
    return p


# -------------------------------------------------------------------------
# 6. PDF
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


def build_compare_table(nba, el, nba_s, el_s, sans):
    from reportlab.platypus import Table, TableStyle
    from reportlab.lib import colors

    def diff(n, e, fmt="{:+.1f}"):
        return fmt.format(e - n)

    rows = [
        ("ペース（poss/40分）", f"{nba['pace40']:.1f}", f"{el['pace40']:.1f}", diff(nba['pace40'], el['pace40'])),
        ("平均ポゼッション時間(秒)", f"{nba['poss_len']:.1f}", f"{el['poss_len']:.1f}", diff(nba['poss_len'], el['poss_len'])),
        ("攻撃効率 OffRtg", f"{nba['OffRtg']:.1f}", f"{el['OffRtg']:.1f}", diff(nba['OffRtg'], el['OffRtg'])),
        ("eFG%", f"{nba['eFG']:.1f}", f"{el['eFG']:.1f}", diff(nba['eFG'], el['eFG'])),
        ("TS%", f"{nba['TS']:.1f}", f"{el['TS']:.1f}", diff(nba['TS'], el['TS'])),
        ("3P試投率%", f"{nba['TPAr']:.1f}", f"{el['TPAr']:.1f}", diff(nba['TPAr'], el['TPAr'])),
        ("3P成功率%", f"{nba['FG3pct']:.1f}", f"{el['FG3pct']:.1f}", diff(nba['FG3pct'], el['FG3pct'])),
        ("リム試投比率%", f"{nba_s['rim']:.0f}", f"{el_s['rim']:.0f}", diff(nba_s['rim'], el_s['rim'], "{:+.0f}")),
        ("ミッド試投比率%", f"{nba_s['mid']:.0f}", f"{el_s['mid']:.0f}", diff(nba_s['mid'], el_s['mid'], "{:+.0f}")),
        ("3P試投比率%", f"{nba_s['three']:.0f}", f"{el_s['three']:.0f}", diff(nba_s['three'], el_s['three'], "{:+.0f}")),
        ("ターンオーバー率%", f"{nba['TOVpct']:.1f}", f"{el['TOVpct']:.1f}", diff(nba['TOVpct'], el['TOVpct'])),
        ("オフェンスリバウンド率%", f"{nba['OREBpct']:.1f}", f"{el['OREBpct']:.1f}", diff(nba['OREBpct'], el['OREBpct'])),
        ("フリースロー率(FTA/FGA)", f"{nba['FTr']:.2f}", f"{el['FTr']:.2f}", diff(nba['FTr'], el['FTr'], "{:+.2f}")),
        ("アシスト/100poss", f"{nba['AST100']:.1f}", f"{el['AST100']:.1f}", diff(nba['AST100'], el['AST100'])),
    ]
    from reportlab.lib import colors as C
    data = [["指標", "NBA", "EuroLeague", "差(EL−NBA)"]] + [list(r) for r in rows]
    t = Table(data, colWidths=[168, 66, 84, 78], repeatRows=1)
    t.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, -1), sans),
        ("FONTSIZE", (0, 0), (-1, -1), 8.5),
        ("BACKGROUND", (0, 0), (-1, 0), C.HexColor("#0b3d91")),
        ("TEXTCOLOR", (0, 0), (-1, 0), C.white),
        ("TEXTCOLOR", (1, 0), (1, 0), C.white),
        ("ALIGN", (1, 0), (-1, -1), "CENTER"),
        ("ALIGN", (0, 0), (0, -1), "LEFT"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [C.whitesmoke, C.white]),
        ("GRID", (0, 0), (-1, -1), 0.4, C.HexColor("#cccccc")),
        ("TOPPADDING", (0, 0), (-1, -1), 2.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
    ]))
    return t


def build_pdf(nba, el, nba_s, el_s, figs, sans, serif):
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import mm
    from reportlab.lib import colors
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Image,
                                    PageBreak, HRFlowable)

    out = REPORT / "euroleague_vs_nba_report.pdf"
    doc = SimpleDocTemplate(str(out), pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm,
                            topMargin=16 * mm, bottomMargin=16 * mm,
                            title="NBA vs EuroLeague", author="Utku Özdemir")
    H1 = ParagraphStyle("H1", fontName=sans, fontSize=18, leading=24,
                        textColor=colors.HexColor("#1d428a"), spaceAfter=4)
    H2 = ParagraphStyle("H2", fontName=sans, fontSize=13.5, leading=19,
                        textColor=colors.HexColor("#1d428a"), spaceBefore=8, spaceAfter=5)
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

    def img(path, width_mm, max_h_mm=200):
        ir = Image(str(path))
        iw, ih = ir.drawWidth, ir.drawHeight
        w = width_mm * mm
        h = ih * (w / iw)
        if h > max_h_mm * mm:
            h = max_h_mm * mm
            w = iw * (h / ih)
        ir.drawWidth, ir.drawHeight = w, h
        return ir

    story = []
    A = story.append

    # ---- PAGE 1 ----
    A(Paragraph("NBA vs EuroLeague スタイル比較", H1))
    A(Paragraph("テンポ・シュートセレクション・効率・フィジカルの違いを"
                "データで読む", H2))
    A(Paragraph(f"{NBA_SEASON} / {EL_SEASON}-{(EL_SEASON+1)%100:02d} レギュラーシーズン "
                f"&nbsp;|&nbsp; データ：stats.nba.com・EuroLeague API "
                f"&nbsp;|&nbsp; 作成：Utku Özdemir", SUB))
    A(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#1d428a"),
                 spaceBefore=6, spaceAfter=10))
    A(Paragraph("概要（エグゼクティブ・サマリー）", H2))
    A(Paragraph(
        "NBA（48分）と EuroLeague（40分）の攻撃スタイルを、"
        "分数ベースの正規化と<b>100ポゼッションあたり</b>指標で公平に比較する。"
        "同じショットクロック（24秒）でも、両リーグの"
        "<b>テンポ・シュートの中身・フィジカル</b>は大きく異なる。", BODY))
    A(Paragraph("主な発見：", BODY))
    A(Paragraph(
        f"● <b>テンポ：</b>NBA は速い（ペース {nba['pace40']:.1f} vs "
        f"EuroLeague {el['pace40']:.1f}／40分）。1ポゼッションの平均時間は "
        f"NBA <b>{nba['poss_len']:.1f}秒</b> に対し EuroLeague は "
        f"<b>{el['poss_len']:.1f}秒</b>――<b>ショットクロックをより長く使う</b>。", BULLET))
    A(Paragraph(
        f"● <b>シュートセレクション：</b>3P試投率はほぼ同等"
        f"（NBA {nba['TPAr']:.0f}% vs EL {el['TPAr']:.0f}%）で"
        "「NBA だけが3Pを撃つ」時代は終わった。ただし2Pの中身が異なり、"
        f"EuroLeague は<b>ミッドレンジ比率が高い</b>"
        f"（{el_s['mid']:.0f}% vs NBA {nba_s['mid']:.0f}%）。", BULLET))
    A(Paragraph(
        f"● <b>効率：</b>シュート効率は EuroLeague がやや上"
        f"（eFG% {el['eFG']:.1f} vs {nba['eFG']:.1f}）。"
        "3Pラインが近い（6.75m vs 7.24m）ことも一因。", BULLET))
    A(Paragraph(
        f"● <b>フィジカル/ディフェンス：</b>EuroLeague は"
        f"<b>オフェンスリバウンド率</b>（{el['OREBpct']:.0f}% vs {nba['OREBpct']:.0f}%）と"
        f"<b>ターンオーバー率</b>（{el['TOVpct']:.1f}% vs {nba['TOVpct']:.1f}%）が高く、"
        "ゾーン合法・接触の多い、より重い攻防を反映する。", BULLET))
    A(Spacer(1, 6))
    A(Paragraph("※ 公開データのみを使用し完全に再現可能。ポゼッションは標準式による"
                "推定で、絶対値は公式値と若干異なりうるが、両リーグに同一手法を適用した"
                "公平な比較である（詳細は末尾）。", SMALL))

    # ---- PAGE 2 : data & method + structural table ----
    A(PageBreak())
    A(Paragraph("1. データと手法", H2))
    A(Paragraph(
        "<b>データ：</b>NBA は stats.nba.com（nba_api：チーム集計＋ショット位置）、"
        "EuroLeague は EuroLeague 公式API（euroleague_api：チーム集計＋ショット座標）。"
        f"対象は両リーグの {NBA_SEASON} レギュラーシーズン。", BODY))
    A(Paragraph(
        "<b>正規化：</b>試合時間が異なる（NBA 48分／EL 40分）ため、"
        "効率は<b>100ポゼッションあたり</b>、テンポは実際の出場分数から"
        "<b>40分換算</b>で比較。ポゼッション＝FGA＋0.44×FTA−OREB＋TOV。", BODY))
    A(Paragraph("<b>主要指標：</b>ペース（40分あたりポゼッション）、"
                "平均ポゼッション時間（秒）、攻撃効率（OffRtg）、eFG%/TS%、"
                "3P試投率、リム/ミッド/3Pのショット構成、TOV%・OREB%・FTr。", BODY))
    A(Spacer(1, 4))
    A(Paragraph("表1：主なルール・構造の違い（スタイル差の背景）", H2))
    from reportlab.platypus import Table, TableStyle
    from reportlab.lib import colors as CC
    rule = [["項目", "NBA", "EuroLeague (FIBA)"],
            ["試合時間", "48分（12分×4）", "40分（10分×4）"],
            ["ショットクロック", "24秒", "24秒（同じ）"],
            ["3Pライン", "7.24m（コーナー6.70m）", "6.75m（コーナー6.60m）＝近い"],
            ["ゾーンDF", "制限あり（DF3秒ルール）", "完全に合法"],
            ["コート", "28.65m × 15.24m", "28m × 15m（やや狭い）"]]
    rt = Table(rule, colWidths=[92, 168, 168], repeatRows=1)
    rt.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, -1), sans), ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("BACKGROUND", (0, 0), (-1, 0), CC.HexColor("#1d428a")),
        ("TEXTCOLOR", (0, 0), (-1, 0), CC.white),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [CC.whitesmoke, CC.white]),
        ("GRID", (0, 0), (-1, -1), 0.4, CC.HexColor("#cccccc")),
        ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
    A(rt)
    A(Spacer(1, 6))
    A(Paragraph(
        "これらの構造差が、以降で見るテンポ・シュート・フィジカルの違いの背景にある"
        "（短い3Pライン→高いシュート効率、ゾーン合法→ハーフコート重視、"
        "40分制→1試合の密度）。", BODY))

    # ---- PAGE 3 : tempo ----
    A(PageBreak())
    A(Paragraph("2. テンポとショットクロックの使い方", H2))
    A(img(figs["tempo"], 150))
    A(Paragraph("図1：左＝40分あたりポゼッション（ペース）、右＝1ポゼッションの平均時間。",
                CAP))
    A(Paragraph(
        f"NBA は EuroLeague より約 {el['poss_len']-nba['poss_len']:.1f}秒 短いポゼッションで、"
        "トランジション（速攻）と早い展開を多用する。EuroLeague は"
        "ハーフコートでセットを組み、<b>ショットクロックを使い切る</b>傾向が強い。"
        "同じ24秒でも「時間の使い方」の哲学が異なる。", BODY))

    # ---- PAGE 4 : shot selection ----
    A(PageBreak())
    A(Paragraph("3. シュートセレクション", H2))
    A(img(figs["shots"], 155))
    A(Paragraph("図2：左＝ショットの位置構成（リム/ミッド/3P、全FG試投比）、"
                "右＝3P試投率。NBA=リム定義は Restricted Area、"
                "EuroLeague=バスケットから150cm以内。", CAP))
    A(Paragraph(
        f"<b>3P比率はほぼ同等</b>（NBA {nba['TPAr']:.0f}% / EL {el['TPAr']:.0f}%）で、"
        "EuroLeague も現代化し3Pを多投する。違いは2Pの中身で、"
        f"NBA は<b>リムへの攻撃</b>が多く（{nba_s['rim']:.0f}% vs {el_s['rim']:.0f}%）、"
        f"EuroLeague は<b>ミッドレンジ</b>が相対的に多い"
        f"（{el_s['mid']:.0f}% vs {nba_s['mid']:.0f}%）。"
        "アスレチックなリム・アタック中心の NBA と、"
        "スペーシングとスキルでミッドも使う EuroLeague の対比。", BODY))

    # ---- PAGE 5 : efficiency & physicality ----
    A(PageBreak())
    A(Paragraph("4. 効率とフィジカル（ディフェンスの違い）", H2))
    A(img(figs["efficiency"], 150))
    A(Paragraph("図3：効率（eFG%/TS%/OffRtg）とフィジカル指標"
                "（OREB%/TOV%/FTr）の比較。", CAP))
    A(Paragraph(
        f"● <b>シュート効率</b>は EuroLeague がやや高い（eFG% {el['eFG']:.1f} / "
        f"NBA {nba['eFG']:.1f}）。短い3Pラインとセットオフェンスの精度が効く。", BULLET))
    A(Paragraph(
        f"● <b>ディフェンス/フィジカル：</b>EuroLeague は"
        f"ターンオーバー率が高く（{el['TOVpct']:.1f}% / NBA {nba['TOVpct']:.1f}%）、"
        "ゾーンと接触を許すフィジカルな守備でボールを難しくする。", BULLET))
    A(Paragraph(
        f"● <b>オフェンスリバウンド</b>も EuroLeague が高い"
        f"（{el['OREBpct']:.0f}% / NBA {nba['OREBpct']:.0f}%）。"
        "トランジションが少なくリバウンドに人数をかけられるため、"
        "セカンドチャンスで効率を底上げする。", BULLET))
    A(Paragraph(
        f"● <b>フリースロー率</b>も高め（{el['FTr']:.2f} / NBA {nba['FTr']:.2f}）で、"
        "接触の多さを示す。", BULLET))

    # ---- PAGE 6 : full table + conclusions ----
    A(PageBreak())
    A(Paragraph("5. 全指標の比較表", H2))
    A(build_compare_table(nba, el, nba_s, el_s, sans))
    A(Spacer(1, 8))
    A(Paragraph("6. 結論", H2))
    A(Paragraph(
        "● <b>NBA＝速さとリム/3P</b>：トランジションを多用し、短いポゼッションで"
        "アスレチックにリムと3Pを攻める。", BULLET))
    A(Paragraph(
        "● <b>EuroLeague＝時間と精度とフィジカル</b>：ショットクロックを使い切り、"
        "セットオフェンスの高効率、ミッドも使う多彩さ、"
        "オフェンスリバウンドとフィジカルなゾーン守備。", BULLET))
    A(Paragraph(
        "● 3P比率の収れんは、両リーグの<b>スタイル接近</b>を示す一方、"
        "テンポ・フィジカル・2Pの中身には根強い哲学差が残る。", BULLET))
    A(Spacer(1, 4))
    A(Paragraph("限界とデータ出典", H2))
    A(Paragraph(
        "● ポゼッションは標準推定式（FGA＋0.44FTA−OREB＋TOV）で、"
        "絶対値は各リーグ公式値と若干異なりうる（両リーグに同一手法を適用し公平性を担保）。"
        "● リム/ミッドの定義はリーグ間で厳密には一致しない"
        "（NBA=Restricted Area、EL=150cm以内）。<br/>"
        "● データ：stats.nba.com（nba_api：leaguedashteamstats／"
        "leaguedashplayershotlocations）、EuroLeague API"
        "（euroleague_api：team_stats／shot_data）。<br/>"
        f"● 生成コード：euroleague_vs_nba_analysis.py（{NBA_SEASON} レギュラーシーズン）。"
        "数値・図表はコードから自動生成、再実行で再現可能。", SMALL))

    doc.build(story)
    return out


# -------------------------------------------------------------------------
# 7. Main
# -------------------------------------------------------------------------
def main():
    setup_japanese_font()
    nba = fetch_nba_core()
    el = fetch_el_core()
    nba_s = fetch_nba_shot_shares()
    el_s = fetch_el_shot_shares()

    figs = {
        "tempo": fig_tempo(nba, el),
        "shots": fig_shots(nba_s, el_s, nba, el),
        "efficiency": fig_efficiency(nba, el),
    }
    sans, serif = register_pdf_fonts()
    pdf = build_pdf(nba, el, nba_s, el_s, figs, sans, serif)

    comp = pd.DataFrame([nba, el]).set_index("league").round(2)
    print("\n=== core metrics ===")
    print(comp.T.to_string())
    print("NBA shots:", {k: round(v, 1) for k, v in nba_s.items()})
    print("EL  shots:", {k: round(v, 1) for k, v in el_s.items()})
    print("PDF:", pdf)


if __name__ == "__main__":
    main()
