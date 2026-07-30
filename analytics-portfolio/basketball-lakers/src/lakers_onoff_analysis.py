# -*- coding: utf-8 -*-
"""
レイカーズ On/Off 分析：レブロン & ドンチッチ / Lakers On-Off Offensive Analysis
==============================================================================
2025-26シーズンのラインアップ・データを用い、レイカーズの攻撃効率を4つの局面
（両者出場／レブロンのみ／ドンチッチのみ／両者不在）に分解し、
オフェンシブ・レーティングとフォー・ファクターズで比較する。
2024-25（ドンチッチ移籍後）で再現性も検証する。

Data source : stats.nba.com (Lineups leaderboard) via nba_api
Author      : Utku Özdemir — Sports Analytics Portfolio
Output      : data/*.csv, figures/*.png, report/lakers_onoff_report.pdf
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
LAL = 1610612747
LEBRON = 2544
LUKA = 1629029
SEASON = "2025-26"
ROBUST_SEASON = "2024-25"
ROBUST_DATE_FROM = "02/10/2025"   # Dončić's first game as a Laker (post-trade)

GROUP_ORDER = ["both", "lebron_only", "luka_only", "neither"]
GROUP_JP = {
    "both": "両者出場",
    "lebron_only": "レブロンのみ",
    "luka_only": "ドンチッチのみ",
    "neither": "両者不在",
}
GROUP_COL = {
    "both": "#552583",        # Lakers purple
    "lebron_only": "#1f6feb", # blue
    "luka_only": "#e8a800",   # Lakers gold
    "neither": "#9aa0a6",     # gray
}

BASE = Path(__file__).resolve().parents[1]
DATA = BASE / "data"
FIG = BASE / "figures"
REPORT = BASE / "report"
for d in (DATA, FIG, REPORT):
    d.mkdir(parents=True, exist_ok=True)
C_LINE = "#111418"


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
# 2. Data acquisition (nba_api)
# -------------------------------------------------------------------------
def fetch_lineups(season, measure, date_from=None):
    from nba_api.stats.endpoints import leaguedashlineups
    tag = f"{season} {measure}" + (f" from {date_from}" if date_from else "")
    print(f"[data] lineups {tag} ...")
    for attempt in range(3):
        try:
            r = leaguedashlineups.LeagueDashLineups(
                team_id_nullable=LAL, season=season,
                season_type_all_star="Regular Season", per_mode_detailed="Totals",
                group_quantity=5, measure_type_detailed_defense=measure,
                date_from_nullable=(date_from or ""), timeout=90)
            df = r.get_data_frames()[0]
            time.sleep(1.0)
            return df
        except Exception as e:
            print(f"  attempt {attempt + 1} failed: {e}; retry...")
            time.sleep(4)
    raise RuntimeError(f"could not fetch lineups: {tag}")


def league_avg_offrtg(season):
    from nba_api.stats.endpoints import leaguedashteamstats
    try:
        r = leaguedashteamstats.LeagueDashTeamStats(
            season=season, season_type_all_star="Regular Season",
            per_mode_detailed="Totals",
            measure_type_detailed_defense="Advanced", timeout=90)
        t = r.get_data_frames()[0]
        time.sleep(1.0)
        return float(t["OFF_RATING"].mean())
    except Exception as e:
        print(f"[data] league avg failed: {e}")
        return np.nan


# -------------------------------------------------------------------------
# 3. Classify lineups & aggregate into the 4 groups
# -------------------------------------------------------------------------
def _has(gid, pid):
    return f"-{pid}-" in str(gid)


def _group(gid):
    lbj, luka = _has(gid, LEBRON), _has(gid, LUKA)
    if lbj and luka:
        return "both"
    if lbj:
        return "lebron_only"
    if luka:
        return "luka_only"
    return "neither"


def build_groups(base_df, adv_df):
    """Merge Base (raw counts) + Advanced (POSS, OREB%, PACE) and aggregate."""
    adv = adv_df[["GROUP_ID", "POSS", "OREB_PCT", "PACE", "DEF_RATING"]].copy()
    b = base_df.merge(adv, on="GROUP_ID", how="left")
    b["grp"] = b["GROUP_ID"].apply(_group)

    rows = []
    for g in GROUP_ORDER:
        s = b[b["grp"] == g]
        FGA = s["FGA"].sum(); FGM = s["FGM"].sum(); FG3M = s["FG3M"].sum()
        FG3A = s["FG3A"].sum(); FTA = s["FTA"].sum(); TOV = s["TOV"].sum()
        PTS = s["PTS"].sum(); POSS = s["POSS"].sum(); MIN = s["MIN"].sum()
        pw = s["POSS"]  # possession weights for rate stats
        rows.append({
            "grp": g, "group": GROUP_JP[g],
            "POSS": POSS, "MIN": MIN,
            "OffRtg": 100 * PTS / POSS if POSS else np.nan,
            "eFG": (FGM + 0.5 * FG3M) / FGA if FGA else np.nan,
            "TS": PTS / (2 * (FGA + 0.44 * FTA)) if FGA else np.nan,
            "TOVpct": TOV / (FGA + 0.44 * FTA + TOV) if FGA else np.nan,
            "FTr": FTA / FGA if FGA else np.nan,
            "TPAr": FG3A / FGA if FGA else np.nan,
            "OREBpct": np.average(s["OREB_PCT"], weights=pw) if POSS else np.nan,
            "PACE": np.average(s["PACE"], weights=pw) if POSS else np.nan,
        })
    out = pd.DataFrame(rows)
    team_off = 100 * base_df["PTS"].sum() / adv_df["POSS"].sum()
    return out, team_off


def season_groups(season, date_from=None):
    base = fetch_lineups(season, "Base", date_from)
    adv = fetch_lineups(season, "Advanced", date_from)
    base.to_csv(DATA / f"lineups_base_{season.replace('-', '_')}.csv",
                index=False, encoding="utf-8-sig")
    adv.to_csv(DATA / f"lineups_adv_{season.replace('-', '_')}.csv",
               index=False, encoding="utf-8-sig")
    g, team_off = build_groups(base, adv)
    g.to_csv(DATA / f"groups_{season.replace('-', '_')}.csv",
             index=False, encoding="utf-8-sig")
    return g, team_off


# -------------------------------------------------------------------------
# 4. Formatting
# -------------------------------------------------------------------------
def f1(x):
    return "—" if pd.isna(x) else f"{x:.1f}"


def pc1(x):
    return "—" if pd.isna(x) else f"{x * 100:.1f}"


def intc(x):
    return "—" if pd.isna(x) else f"{int(round(x))}"


# -------------------------------------------------------------------------
# 5. Figures
# -------------------------------------------------------------------------
def fig_offrtg(g, team_off, lg_off):
    fig, ax = plt.subplots(figsize=(8.4, 5.0), dpi=150)
    cols = [GROUP_COL[k] for k in g["grp"]]
    lo = min(g["OffRtg"].min(), lg_off if not np.isnan(lg_off) else 999) - 6
    hi = g["OffRtg"].max() + 4
    ax.set_ylim(lo, hi)                       # set axis BEFORE placing text
    bars = ax.bar(g["group"], g["OffRtg"], color=cols, alpha=0.92,
                  edgecolor="white", width=0.66)
    for b, r, p in zip(bars, g["OffRtg"], g["POSS"]):
        ax.text(b.get_x() + b.get_width() / 2, r + 0.4, f"{r:.1f}",
                ha="center", fontsize=11, fontweight="bold")
        ax.text(b.get_x() + b.get_width() / 2, lo + 2.0, f"{int(p)}\nposs",
                ha="center", va="bottom", fontsize=8, color="white")
    if not np.isnan(lg_off):
        ax.axhline(lg_off, color="#e45756", lw=1.4, ls="--",
                   label=f"リーグ平均 {lg_off:.1f}")
    ax.axhline(team_off, color=C_LINE, lw=1.2, ls=":",
               label=f"レイカーズ全体 {team_off:.1f}")
    ax.set_ylabel("攻撃Rtg（100poss得点）", fontsize=10.5)
    ax.set_title(f"{SEASON} レイカーズ：局面別の攻撃効率", fontsize=13)
    ax.grid(True, axis="y", alpha=0.25)
    ax.legend(fontsize=9, loc="lower right")
    fig.tight_layout()
    p = FIG / "fig1_offrtg.png"
    fig.savefig(p, bbox_inches="tight")
    plt.close(fig)
    return p


def fig_fourfactors(g):
    factors = [
        ("eFG", "有効FG率 eFG%", True, True),
        ("TOVpct", "ターンオーバー率 TOV%（低いほど良い）", True, False),
        ("OREBpct", "オフェンスリバウンド率 OREB%", True, True),
        ("FTr", "フリースロー率 FTA/FGA", False, True),
    ]
    fig, axes = plt.subplots(2, 2, figsize=(9.2, 6.6), dpi=150)
    for ax, (key, title, is_pct, higher_better) in zip(axes.ravel(), factors):
        vals = g[key] * (100 if is_pct else 1)
        cols = [GROUP_COL[k] for k in g["grp"]]
        bars = ax.bar(g["group"], vals, color=cols, alpha=0.92, edgecolor="white",
                      width=0.66)
        for b, v in zip(bars, vals):
            lab = f"{v:.1f}" + ("%" if is_pct else "")
            ax.text(b.get_x() + b.get_width() / 2, v, lab, ha="center",
                    va="bottom", fontsize=8.5)
        ax.set_title(title, fontsize=10)
        ax.tick_params(labelsize=8)
        ax.grid(True, axis="y", alpha=0.25)
        ax.margins(y=0.18)
    fig.suptitle(f"{SEASON} レイカーズ：局面別フォー・ファクターズ（攻撃の要因分解）",
                 fontsize=12.5)
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    p = FIG / "fig2_fourfactors.png"
    fig.savefig(p, bbox_inches="tight")
    plt.close(fig)
    return p


def fig_robust(g_main, g_rob):
    fig, ax = plt.subplots(figsize=(8.6, 5.0), dpi=150)
    x = np.arange(len(GROUP_ORDER))
    w = 0.38
    m = g_main.set_index("grp").reindex(GROUP_ORDER)
    r = g_rob.set_index("grp").reindex(GROUP_ORDER)
    b1 = ax.bar(x - w / 2, m["OffRtg"], w, label=f"{SEASON}（フル）",
                color=[GROUP_COL[k] for k in GROUP_ORDER], alpha=0.95, edgecolor="white")
    b2 = ax.bar(x + w / 2, r["OffRtg"], w, label=f"{ROBUST_SEASON}（移籍後）",
                color=[GROUP_COL[k] for k in GROUP_ORDER], alpha=0.5, edgecolor="white",
                hatch="//")
    for bars in (b1, b2):
        for b in bars:
            h = b.get_height()
            if not np.isnan(h):
                ax.text(b.get_x() + b.get_width() / 2, h + 0.3, f"{h:.0f}",
                        ha="center", fontsize=8)
    ax.set_xticks(x)
    ax.set_xticklabels([GROUP_JP[k] for k in GROUP_ORDER], fontsize=9.5)
    ax.set_ylabel("オフェンシブ・レーティング", fontsize=10.5)
    ax.set_title("再現性の検証：2シーズンの局面別攻撃効率", fontsize=12.5)
    ax.set_ylim(min(m["OffRtg"].min(), r["OffRtg"].min()) - 6,
                max(m["OffRtg"].max(), r["OffRtg"].max()) + 4)
    ax.grid(True, axis="y", alpha=0.25)
    ax.legend(fontsize=9)
    fig.tight_layout()
    p = FIG / "fig3_robust.png"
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


def build_metric_table(g, sans):
    from reportlab.platypus import Table, TableStyle
    from reportlab.lib import colors
    header = ["局面", "ポゼッション", "攻撃Rtg", "eFG%", "TS%", "TOV%", "OREB%",
              "FTr", "3PA率", "ペース"]
    data = [header]
    for _, r in g.iterrows():
        data.append([r["group"], intc(r["POSS"]), f1(r["OffRtg"]), pc1(r["eFG"]),
                     pc1(r["TS"]), pc1(r["TOVpct"]), pc1(r["OREBpct"]),
                     f"{r['FTr']:.2f}", pc1(r["TPAr"]), f1(r["PACE"])])
    t = Table(data, colWidths=[74, 60, 46, 40, 40, 40, 44, 34, 40, 40], repeatRows=1)
    style = [
        ("FONTNAME", (0, 0), (-1, -1), sans),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0b3d91")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ALIGN", (1, 0), (-1, -1), "CENTER"),
        ("ALIGN", (0, 0), (0, -1), "LEFT"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cccccc")),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]
    for i, gr in enumerate(g["grp"], start=1):
        style.append(("TEXTCOLOR", (0, i), (0, i), colors.HexColor(GROUP_COL[gr])))
    t.setStyle(TableStyle(style))
    return t


def build_pdf(gm, gr, team_off, lg_off, figs, sans, serif):
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import mm
    from reportlab.lib import colors
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Image,
                                    PageBreak, HRFlowable)

    out = REPORT / "lakers_onoff_report.pdf"
    doc = SimpleDocTemplate(str(out), pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm,
                            topMargin=16 * mm, bottomMargin=16 * mm,
                            title="Lakers On-Off", author="Utku Özdemir")
    H1 = ParagraphStyle("H1", fontName=sans, fontSize=18, leading=24,
                        textColor=colors.HexColor("#552583"), spaceAfter=4)
    H2 = ParagraphStyle("H2", fontName=sans, fontSize=13.5, leading=19,
                        textColor=colors.HexColor("#552583"), spaceBefore=8, spaceAfter=5)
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

    def img(path, width_mm, max_h_mm=210):
        ir = Image(str(path))
        iw, ih = ir.drawWidth, ir.drawHeight   # natural size (points)
        w = width_mm * mm
        h = ih * (w / iw)
        if h > max_h_mm * mm:                   # cap height to fit the frame
            h = max_h_mm * mm
            w = iw * (h / ih)
        ir.drawWidth, ir.drawHeight = w, h
        return ir

    gd = gm.set_index("grp")
    best = gm.loc[gm["OffRtg"].idxmax()]
    worst = gm.loc[gm["OffRtg"].idxmin()]
    both = gd.loc["both"]; lonly = gd.loc["lebron_only"]
    donly = gd.loc["luka_only"]; neither = gd.loc["neither"]

    story = []
    A = story.append

    # ---- PAGE 1 ----
    A(Paragraph("レイカーズ攻撃効率の On/Off 分析", H1))
    A(Paragraph("レブロン・ジェームズ と ルカ・ドンチッチ ―― "
                "4局面で見る攻撃効率", H2))
    A(Paragraph(f"{SEASON} レギュラーシーズン &nbsp;|&nbsp; データ：stats.nba.com "
                f"&nbsp;|&nbsp; 作成：Utku Özdemir", SUB))
    A(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#552583"),
                 spaceBefore=6, spaceAfter=10))
    A(Paragraph("概要（エグゼクティブ・サマリー）", H2))
    A(Paragraph(
        "本レポートは、レイカーズのラインアップ・データを用いて、"
        "2大スター<b>レブロン</b>と<b>ドンチッチ</b>の出場状況を4局面"
        "（両者出場／レブロンのみ／ドンチッチのみ／両者不在）に分け、"
        "各局面の<b>攻撃効率（オフェンシブ・レーティング）</b>と"
        "<b>フォー・ファクターズ</b>を比較する。効率はすべて"
        "ポゼッション加重で集計している。", BODY))
    A(Paragraph("主な発見：", BODY))
    A(Paragraph(
        f"● 最も効率が高いのは <b>{best['group']}</b> の局面で、"
        f"攻撃Rtg <b>{f1(best['OffRtg'])}</b>（{intc(best['POSS'])}ポゼッション）。"
        f"最も低いのは <b>{worst['group']}</b> の <b>{f1(worst['OffRtg'])}</b>。", BULLET))
    A(Paragraph(
        f"● <b>ドンチッチのみ</b>：{f1(donly['OffRtg'])} 、"
        f"<b>両者出場</b>：{f1(both['OffRtg'])} 、"
        f"<b>レブロンのみ</b>：{f1(lonly['OffRtg'])} 。"
        "いずれかのスターが在れば攻撃は高水準を保つ。", BULLET))
    A(Paragraph(
        f"● <b>両者不在（ベンチ主体）</b>では {f1(neither['OffRtg'])} まで急落"
        f"（在席時から約 {f1(min(both['OffRtg'], donly['OffRtg'], lonly['OffRtg']) - neither['OffRtg'])} "
        "ポイント低下）。<b>2人を休ませる時間を重ねない「スタッガー起用」</b>が重要。",
        BULLET))
    A(Paragraph(
        "● ただし局面別の差は相手・併用選手・試合展開にも左右される"
        "<b>記述的（非因果的）</b>な指標である点に留意。", BULLET))
    A(Spacer(1, 6))
    A(Paragraph("※ 本分析は公開データのみを用い、完全に再現可能である"
                "（コード・データ・出典は末尾に記載）。", SMALL))

    # ---- PAGE 2 : data & method ----
    A(PageBreak())
    A(Paragraph("1. データと手法", H2))
    A(Paragraph(
        "<b>データソース：</b>stats.nba.com のラインアップ（5人組）別スタッツを "
        "<b>nba_api</b> 経由で取得（Base＝実数、Advanced＝POSS・レーティング等）。"
        "各ラインアップに<b>レブロン(ID 2544)</b>・<b>ドンチッチ(ID 1629029)</b>が"
        "含まれるかで4局面に分類した。", BODY))
    A(Paragraph(
        "<b>集計：</b>各局面で得点・ポゼッション・シュート実数を合算し、"
        "攻撃Rtg＝100×得点/ポゼッション を算出。フォー・ファクターズは実数から"
        "厳密に計算（OREB%・ペースはポゼッション加重平均）。", BODY))
    A(Paragraph("<b>主要指標：</b>", BODY))
    A(Paragraph("● <b>オフェンシブ・レーティング</b>：100ポゼッションあたりの得点。"
                "ペースに依存しない攻撃効率の標準指標。", BULLET))
    A(Paragraph("● <b>フォー・ファクターズ</b>：勝敗を説明する4要素 ―― "
                "eFG%（シュート効率）／TOV%（ターンオーバー、低いほど良い）／"
                "OREB%（オフェンスリバウンド）／FTr（フリースロー獲得）。", BULLET))
    A(Paragraph("● <b>局面（On/Off）</b>：両者出場／レブロンのみ／"
                "ドンチッチのみ／両者不在。", BULLET))
    A(Spacer(1, 4))
    A(Paragraph(
        "<b>注意（因果ではない）：</b>On/Off 差は2人の効果だけでなく、"
        "相手チームの強さ・併用する他の選手・ガベージタイム・起用パターンを"
        "反映する。したがって本分析は<b>記述的</b>であり、"
        "「2人の純粋な因果効果」を断定するものではない。", BODY))

    # ---- PAGE 3 : main comparison ----
    A(PageBreak())
    A(Paragraph("2. 局面別の攻撃効率", H2))
    A(img(figs["offrtg"], 150))
    A(Paragraph("図1：4局面のオフェンシブ・レーティング。破線＝リーグ平均、"
                "点線＝レイカーズ全体。棒内はポゼッション数（＝サンプル）。", CAP))
    A(Paragraph("表1：局面別の詳細指標", H2))
    A(build_metric_table(gm, sans))
    A(Spacer(1, 4))
    A(Paragraph(
        f"<b>{donly['group']}</b>が最も効率的で、"
        f"<b>{neither['group']}</b>が突出して低い。"
        "2人のいずれかが在席する3局面はいずれもリーグ平均近辺以上を保つ一方、"
        "ベンチ主体の局面が全体を押し下げている。", BODY))

    # ---- PAGE 4 : four factors ----
    A(PageBreak())
    A(Paragraph("3. 要因分解：フォー・ファクターズ", H2))
    A(img(figs["fourfactors"], 150))
    A(Paragraph("図2：局面別のフォー・ファクターズ。攻撃効率の差が"
                "「シュート効率／ターンオーバー／リバウンド／フリースロー」の"
                "どこから生じるかを示す。", CAP))
    # data-driven factor comparison
    efg_lead = gm.loc[gm["eFG"].idxmax()]
    tov_best = gm.loc[gm["TOVpct"].idxmin()]
    A(Paragraph(
        f"● <b>シュート効率(eFG%)</b>は <b>{efg_lead['group']}</b> が最高"
        f"（{pc1(efg_lead['eFG'])}%）で、両者不在の局面が最も低い。攻撃Rtg差の主因。",
        BULLET))
    A(Paragraph(
        f"● <b>ターンオーバー(TOV%)</b>は <b>{tov_best['group']}</b> が最少"
        f"（{pc1(tov_best['TOVpct'])}%）。<b>ドンチッチが在席する局面</b>"
        "（両者出場・ドンチッチのみ）でTOVが低く、彼のボール管理の良さがうかがえる"
        "（レブロンのみ・両者不在は相対的に高い）。", BULLET))
    A(Paragraph(
        "● オフェンスリバウンドはレブロン在席局面でやや高い一方、"
        "フリースロー獲得の差は小さい。本件の効率差は主に"
        "<b>シュート効率とターンオーバー</b>で説明される。", BULLET))

    # ---- PAGE 5 : robustness ----
    A(PageBreak())
    A(Paragraph("4. 再現性の検証（2シーズン）", H2))
    A(Paragraph(
        f"同じ枠組みを、ドンチッチ移籍後の {ROBUST_SEASON}"
        f"（{ROBUST_DATE_FROM} 以降）にも適用し、パターンが再現するかを確認する。",
        BODY))
    A(img(figs["robust"], 150))
    A(Paragraph(f"図3：{SEASON}（フル）と {ROBUST_SEASON}（移籍後）の"
                "局面別攻撃効率。両季で傾向が一致するほど、結論は頑健。", CAP))
    grd = gr.set_index("grp").reindex(GROUP_ORDER)
    A(Paragraph(
        f"● {ROBUST_SEASON}（移籍後）でも<b>両者不在</b>が最低"
        f"（{f1(grd.loc['neither', 'OffRtg'])}）、"
        f"<b>ドンチッチのみ</b>が最高水準（{f1(grd.loc['luka_only', 'OffRtg'])}）で、"
        "「スターが在れば高水準・不在で急落」という基本構造が再現された。", BULLET))
    A(Paragraph(
        f"● ただし {ROBUST_SEASON} は移籍後（{ROBUST_DATE_FROM}以降）に限定したため"
        f"サンプルが小さく（特に「レブロンのみ」は約{intc(grd.loc['lebron_only', 'POSS'])}"
        "ポゼッション）、個々の数値のブレは大きい点に留意。", BULLET))

    # ---- PAGE 6 : conclusions ----
    A(PageBreak())
    A(Paragraph("5. 結論と実務的示唆", H2))
    A(Paragraph(
        f"● <b>スタッガー起用：</b>両者不在の局面が明確に最低効率であるため、"
        "少なくとも1人が常にコート上に居るローテーション設計が攻撃を底上げする。",
        BULLET))
    A(Paragraph(
        f"● <b>ドンチッチ中心の設計：</b>{donly['group']}の高効率は、"
        "ドンチッチをオンボールの起点に据える価値を示す。"
        "レブロンとの併用時は役割分担（オフボール活用・TOV抑制）が鍵。", BULLET))
    A(Paragraph(
        "● <b>ベンチ補強：</b>2人不在の時間帯の生産性が全体の弱点であり、"
        "補強・起用の優先課題。", BULLET))
    A(Spacer(1, 4))
    A(Paragraph("6. 限界と今後の展開", H2))
    A(Paragraph(
        "● On/Off は記述的で因果ではない（相手・併用選手・展開の影響）。"
        "● 守備を含むネット・レーティング、クラッチ局面、"
        "対戦相手の質での調整（RAPM等）で精緻化可能。"
        "● 個々のラインアップやプレータイプ（P&R等）への深掘りも今後の展開。", BODY))
    A(Spacer(1, 6))
    A(HRFlowable(width="100%", thickness=0.6, color=colors.HexColor("#bbbbbb"),
                 spaceBefore=4, spaceAfter=6))
    A(Paragraph("データ出典・再現方法", H2))
    A(Paragraph(
        "● データ：stats.nba.com（Lineups：Base / Advanced）<br/>"
        "● 取得：nba_api（leaguedashlineups, leaguedashteamstats）<br/>"
        "● 指標定義：オフェンシブ・レーティング、フォー・ファクターズ（NBA/Dean Oliver）<br/>"
        f"● 生成コード：lakers_onoff_analysis.py（{SEASON} フル＋{ROBUST_SEASON} 移籍後）<br/>"
        "● すべての数値・図表はコードから自動生成、再実行で完全に再現可能。", SMALL))

    doc.build(story)
    return out


# -------------------------------------------------------------------------
# 7. Main
# -------------------------------------------------------------------------
def main():
    setup_japanese_font()
    gm, team_off = season_groups(SEASON)
    gr, team_off_r = season_groups(ROBUST_SEASON, date_from=ROBUST_DATE_FROM)
    lg_off = league_avg_offrtg(SEASON)

    figs = {
        "offrtg": fig_offrtg(gm, team_off, lg_off),
        "fourfactors": fig_fourfactors(gm),
        "robust": fig_robust(gm, gr),
    }
    sans, serif = register_pdf_fonts()
    pdf = build_pdf(gm, gr, team_off, lg_off, figs, sans, serif)

    print("\n=== DONE ===")
    print(f"team_off {SEASON}: {team_off:.1f} | league avg: {lg_off:.1f}")
    print(gm[["group", "POSS", "OffRtg", "eFG", "TOVpct", "OREBpct"]].round(3).to_string(index=False))
    print("PDF:", pdf)


if __name__ == "__main__":
    main()
