# -*- coding: utf-8 -*-
"""
03_report.py — Japanese PDF for the Lakers 2025-26 shot-profile & defense analysis.
Reads data/results_shots.json + fig/*.png, writes report/lakers_shot_profile_report.pdf.
"""
import os, json
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
FIG = os.path.join(HERE, "fig")
REPORT = os.path.join(HERE, "report")
os.makedirs(REPORT, exist_ok=True)

PURPLE = "#552583"; GOLD = "#B8860B"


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
        return "JPSans", "JPSerif"
    if s:
        return "JPSans", "JPSans"
    pdfmetrics.registerFont(UnicodeCIDFont("HeiseiKakuGo-W5"))
    pdfmetrics.registerFont(UnicodeCIDFont("HeiseiMin-W3"))
    return "HeiseiKakuGo-W5", "HeiseiMin-W3"


def zone_table(res, sans):
    from reportlab.platypus import Table, TableStyle
    from reportlab.lib import colors
    Z = ["リム", "ペイント", "ミッド", "コーナー3", "アバブ3"]
    off, deff = res["offense"], res["defense"]
    header = ["ゾーン", "攻撃FGA%", "攻撃FG%\n(自/リーグ)", "守備 許すFGA%", "被FG%\n(自/リーグ)"]
    rows = [header]
    styles = []
    for i, z in enumerate(Z, start=1):
        o, d = off[z], deff[z]
        rows.append([z, f"{o['lal_share']:.0f}", f"{o['lal_pct']:.0f} / {o['lg_pct']:.0f}",
                     f"{d['lal_share']:.0f}", f"{d['lal_pct']:.0f} / {d['lg_pct']:.0f}"])
        # color offense FG% (good if above league), defense opp FG% (good if below league)
        if o["lal_pct"] >= o["lg_pct"]:
            styles.append(("TEXTCOLOR", (2, i), (2, i), colors.HexColor("#2f9e44")))
        else:
            styles.append(("TEXTCOLOR", (2, i), (2, i), colors.HexColor("#c0453b")))
        if d["lal_pct"] <= d["lg_pct"]:
            styles.append(("TEXTCOLOR", (4, i), (4, i), colors.HexColor("#2f9e44")))
        else:
            styles.append(("TEXTCOLOR", (4, i), (4, i), colors.HexColor("#c0453b")))
    t = Table(rows, colWidths=[70, 74, 96, 92, 96], repeatRows=1)
    t.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, -1), sans), ("FONTSIZE", (0, 0), (-1, -1), 8.8),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(PURPLE)),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ALIGN", (1, 0), (-1, -1), "CENTER"), ("ALIGN", (0, 0), (0, -1), "LEFT"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#f3eefb"), colors.white]),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cccccc")),
        ("TOPPADDING", (0, 0), (-1, -1), 3.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
    ] + styles))
    return t


def build_pdf(res, sans, serif):
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import mm
    from reportlab.lib import colors
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Image,
                                    PageBreak, HRFlowable)

    out = os.path.join(REPORT, "lakers_shot_profile_report.pdf")
    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=17 * mm, rightMargin=17 * mm,
                            topMargin=15 * mm, bottomMargin=15 * mm,
                            title="Lakers Shot Profile & Defense 2025-26", author="Utku Özdemir")
    H1 = ParagraphStyle("H1", fontName=sans, fontSize=16.5, leading=21,
                        textColor=colors.HexColor(PURPLE), spaceAfter=4)
    H2 = ParagraphStyle("H2", fontName=sans, fontSize=13, leading=18,
                        textColor=colors.HexColor(PURPLE), spaceBefore=8, spaceAfter=5)
    SUB = ParagraphStyle("SUB", fontName=serif, fontSize=10.5, leading=15, textColor=colors.HexColor("#444444"))
    BODY = ParagraphStyle("BODY", fontName=serif, fontSize=10.2, leading=16.3, wordWrap="CJK", spaceAfter=6, alignment=4)
    BULLET = ParagraphStyle("BULLET", fontName=serif, fontSize=10.2, leading=15.8, wordWrap="CJK", leftIndent=12, spaceAfter=3)
    SMALL = ParagraphStyle("SMALL", fontName=serif, fontSize=8.5, leading=12.3, wordWrap="CJK", textColor=colors.HexColor("#666666"))
    CAP = ParagraphStyle("CAP", fontName=serif, fontSize=8.5, leading=12, textColor=colors.HexColor("#666666"), alignment=1, spaceBefore=2, spaceAfter=8)

    def img(path, width_mm, max_h_mm=225):
        ir = Image(str(path)); iw, ih = ir.drawWidth, ir.drawHeight
        w = width_mm * mm; h = ih * (w / iw)
        if h > max_h_mm * mm:
            h = max_h_mm * mm; w = iw * (h / ih)
        ir.drawWidth, ir.drawHeight = w, h
        return ir

    og, dg = res["offense_groups"], res["defense_groups"]
    off, deff = res["offense"], res["defense"]
    story = []
    P = story.append

    # ---- PAGE 1 ----
    P(Paragraph("ロサンゼルス・レイカーズ 2025-26 — シュート・プロファイル & 守備", H1))
    P(Paragraph("どこから撃ち、どこで決め、どこを守れているか（ゾーン別・リーグ比較）", H2))
    P(Paragraph("データ：stats.nba.com（nba_api、全30チーム、By Zone） &nbsp;|&nbsp; 作成：Utku Özdemir", SUB))
    P(HRFlowable(width="100%", thickness=1, color=colors.HexColor(PURPLE), spaceBefore=6, spaceAfter=9))
    P(Paragraph("概要（エグゼクティブ・サマリー）", H2))
    P(Paragraph(
        "レイカーズの2025-26シーズンを、シュート位置（ゾーン別）で攻守両面から分析する。"
        "各ゾーンの<b>本数の割合（どこから撃つ/許すか）</b>と<b>決定率（どれだけ決める/防ぐか）</b>を"
        "リーグ平均と比較した。", BODY))
    P(Paragraph("主な発見：", BODY))
    P(Paragraph(
        f"● <b>『モダン』ではないシュート選択：</b>リムからの割合 {og['rim_rate']:.0f}%（リーグ{og['lg_rim_rate']:.0f}%、"
        f"{og['rim_rank']}位）、3P割合 {og['three_rate']:.0f}%（リーグ{og['lg_three_rate']:.0f}%、{og['three_rank']}位）と"
        "<b>ともにリーグ下位</b>。リム＋3を量産する現代型ではなく、ペイント/ミッドに寄る。", BULLET))
    P(Paragraph(
        f"● <b>だが中の決定力は一級品：</b>リムのFG% <b>{off['リム']['lal_pct']:.0f}%</b>"
        f"（リーグ{off['リム']['lg_pct']:.0f}%）と圧倒的。ペイント・ミッドもリーグ平均超え。"
        "<b>量ではなく質（インサイドの決定力）で得点する</b>チーム。"
        f"弱点はコーナー3の精度（{off['コーナー3']['lal_pct']:.0f}% vs リーグ{off['コーナー3']['lg_pct']:.0f}%）。", BULLET))
    P(Paragraph(
        f"● <b>守備の穴はリム：</b>相手のリムFG%を <b>{deff['リム']['lal_pct']:.0f}%</b> 許す"
        f"（リーグ{deff['リム']['lg_pct']:.0f}%）＝<b>リム・プロテクションが弱い</b>。"
        f"一方3P（アバブ）は {deff['アバブ3']['lal_pct']:.0f}%（リーグ{deff['アバブ3']['lg_pct']:.0f}%）と及第点。", BULLET))
    P(Paragraph(
        "● <b>総括：</b>攻守とも<b>インサイド偏重</b>。自分たちは中で決め切るが、相手にも中で"
        "決められる。近代化（3の量/精度）とリム守備の強化が次の課題。", BULLET))
    P(Spacer(1, 5))
    P(Paragraph("表1：ゾーン別サマリー（緑＝リーグより良い／赤＝悪い）", H2))
    P(zone_table(res, sans))

    # ---- PAGE 2 : offense ----
    P(PageBreak())
    P(Paragraph("1. 攻撃：どこから撃つか（シュート・ダイエット）", H2))
    P(img(os.path.join(FIG, "fig1_off_diet.png"), 170))
    P(Paragraph("図1：ゾーン別のFGA割合。レイカーズ vs リーグ平均。", CAP))
    P(Paragraph(
        f"リム（{og['rim_rate']:.0f}%）と3P（{og['three_rate']:.0f}%）がともにリーグ下位で、"
        "代わりにペイント（フローターや短いジャンパー）とミッドの比率が高い。"
        "『リム＋3』を最大化する現代的な設計とは異なる分布である。", BODY))
    P(Paragraph("2. 攻撃：どこで決めるか（決定率）", H2))
    P(img(os.path.join(FIG, "fig2_off_fgpct.png"), 170))
    P(Paragraph("図2：ゾーン別FG%。レイカーズ vs リーグ平均。", CAP))
    P(Paragraph(
        f"リムでの決定力（{off['リム']['lal_pct']:.0f}%）は群を抜き、インサイド全般でリーグ平均を上回る。"
        "少ない本数でも高確率で沈める＝『質』の攻撃。ただしコーナー3は明確な弱点。", BODY))

    # ---- PAGE 3 : defense ----
    P(PageBreak())
    P(Paragraph("3. 守備：どこを撃たせているか", H2))
    P(img(os.path.join(FIG, "fig3_def_diet.png"), 170))
    P(Paragraph("図3：相手に許すシュートのゾーン割合。レイカーズ vs リーグ平均。", CAP))
    P(Paragraph(
        "相手のシュート分布はほぼリーグ平均で、特定のゾーンへ強く誘導できてはいない"
        "（相手の攻め方を大きく制限できていない）。", BODY))
    P(Paragraph("4. 守備：どこで止められているか（被決定率）", H2))
    P(img(os.path.join(FIG, "fig4_def_fgpct.png"), 170))
    P(Paragraph("図4：ゾーン別の相手FG%（低いほど良い守備）。", CAP))
    P(Paragraph(
        f"最大の問題は<b>リムでの被決定率 {deff['リム']['lal_pct']:.0f}%</b>（リーグ{deff['リム']['lg_pct']:.0f}%）。"
        "相手にゴール下で高確率の得点を許しており、リム守備（プロテクター／ヘルプ）の弱さを示す。"
        "外（コーナー3・アバブ3）はリーグ平均並みに抑えられている。", BODY))

    # ---- PAGE 4 : summary + conclusion ----
    P(PageBreak())
    P(Paragraph("5. プロファイル要約", H2))
    P(img(os.path.join(FIG, "fig5_summary.png"), 172))
    P(Paragraph("図5：リム/ミッド/3P率の攻守比較。攻撃＝自分が撃つ割合、守備＝相手に許す割合。", CAP))
    P(Spacer(1, 2))
    P(Paragraph("6. 結論", H2))
    P(Paragraph(
        "● レイカーズは<b>インサイド偏重の攻守</b>：自らはリムで高確率に決め（質重視）、"
        "3の量は少ない。守備では相手にリムを許しやすい。", BULLET))
    P(Paragraph(
        "● <b>強み</b>：インサイドの決定力（リムFG% リーグ最上位級）。"
        "<b>弱み</b>：3Pの量・コーナー3精度（攻撃）、リム守備（守備）。", BULLET))
    P(Paragraph(
        "● <b>示唆</b>：①3Pの創出・精度向上で攻撃の天井を上げる、"
        "②リム守備（ショットブロッカー起用／ヘルプ設計）で最大の失点源を塞ぐ——"
        "この2点が効率を最も動かす。", BULLET))
    P(Spacer(1, 4))
    P(Paragraph("限界とデータ出典", H2))
    P(Paragraph(
        "● ゾーン別FG%は難易度・ディフェンダー距離・ショットクロックを考慮しない記述統計。"
        "フリースローは含まない。チーム集計（ラインナップ調整なし）、単一シーズン。<br/>"
        "● 『割合』は5ゾーン（リム/ペイント/ミッド/コーナー3/アバブ3）合計に対する比率"
        "（バックコートは除外）。リーグ平均は30チームの平均。<br/>"
        "● データ：stats.nba.com（nba_api, leaguedashteamshotlocations, By Zone, PerGame）。<br/>"
        "● 生成コード：01_fetch_data.py → 02_analyze.py → 03_report.py。保存CSVから再現可能。", SMALL))

    doc.build(story)
    return out


def main():
    with open(os.path.join(DATA, "results_shots.json"), encoding="utf-8") as f:
        res = json.load(f)
    sans, serif = register_pdf_fonts()
    print("PDF:", build_pdf(res, sans, serif))


if __name__ == "__main__":
    main()
