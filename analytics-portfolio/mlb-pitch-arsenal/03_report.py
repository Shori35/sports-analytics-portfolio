# -*- coding: utf-8 -*-
"""03_report.py — Japanese PDF for the MLB 2026 pitch-arsenal / stuff analysis."""
import os, json
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data")
FIG = os.path.join(HERE, "fig"); REPORT = os.path.join(HERE, "report"); os.makedirs(REPORT, exist_ok=True)
NAVY = "#1f3b57"


def register_pdf_fonts():
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.pdfbase.pdfmetrics import registerFontFamily
    from reportlab.pdfbase.cidfonts import UnicodeCIDFont

    def reg(fam, reg_, bold):
        if not os.path.exists(reg_[0]):
            return False
        try:
            pdfmetrics.registerFont(TTFont(fam, reg_[0], subfontIndex=reg_[1])); bn = fam
            if bold and os.path.exists(bold[0]):
                pdfmetrics.registerFont(TTFont(fam + "-Bold", bold[0], subfontIndex=bold[1])); bn = fam + "-Bold"
            registerFontFamily(fam, normal=fam, bold=bn, italic=fam, boldItalic=bn); return True
        except Exception:
            return False
    F = r"C:\Windows\Fonts"
    s = reg("JPSans", (rf"{F}\YuGothM.ttc", 0), (rf"{F}\YuGothB.ttc", 0)) or reg("JPSans", (rf"{F}\meiryo.ttc", 0), (rf"{F}\meiryob.ttc", 0))
    r_ = reg("JPSerif", (rf"{F}\yumin.ttf", 0), (rf"{F}\yumindb.ttf", 0)) or reg("JPSerif", (rf"{F}\msmincho.ttc", 0), None)
    if s and r_:
        return "JPSans", "JPSerif"
    if s:
        return "JPSans", "JPSans"
    pdfmetrics.registerFont(UnicodeCIDFont("HeiseiKakuGo-W5")); pdfmetrics.registerFont(UnicodeCIDFont("HeiseiMin-W3"))
    return "HeiseiKakuGo-W5", "HeiseiMin-W3"


def type_table(res, sans):
    from reportlab.platypus import Table, TableStyle
    from reportlab.lib import colors
    header = ["球種", "使用%", "空振り%", "被wOBA"]
    rows = [header]
    for r in res["by_type"]:
        rows.append([r["pitch"], f"{r['usage']:.0f}", f"{r['whiff']:.0f}", f"{r['woba']:.3f}"])
    t = Table(rows, colWidths=[130, 70, 80, 80], repeatRows=1)
    t.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, -1), sans), ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(NAVY)), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ALIGN", (1, 0), (-1, -1), "CENTER"), ("ALIGN", (0, 0), (0, -1), "LEFT"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#eef2f6"), colors.white]),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#ccc")),
        ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
    return t


def build(res, sans, serif):
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import mm
    from reportlab.lib import colors
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, PageBreak, HRFlowable
    out = os.path.join(REPORT, "mlb_pitch_arsenal_report.pdf")
    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=17*mm, rightMargin=17*mm, topMargin=15*mm, bottomMargin=15*mm,
                            title="MLB 2026 Pitch Arsenal / Stuff", author="Utku Özdemir")
    H1 = ParagraphStyle("H1", fontName=sans, fontSize=16.5, leading=21, textColor=colors.HexColor(NAVY), spaceAfter=4)
    H2 = ParagraphStyle("H2", fontName=sans, fontSize=13, leading=18, textColor=colors.HexColor(NAVY), spaceBefore=8, spaceAfter=5)
    SUB = ParagraphStyle("SUB", fontName=serif, fontSize=10.5, leading=15, textColor=colors.HexColor("#444"))
    BODY = ParagraphStyle("BODY", fontName=serif, fontSize=10.2, leading=16.3, wordWrap="CJK", spaceAfter=6, alignment=4)
    BULLET = ParagraphStyle("B", fontName=serif, fontSize=10.2, leading=15.8, wordWrap="CJK", leftIndent=12, spaceAfter=3)
    SMALL = ParagraphStyle("S", fontName=serif, fontSize=8.5, leading=12.3, wordWrap="CJK", textColor=colors.HexColor("#666"))
    CAP = ParagraphStyle("C", fontName=serif, fontSize=8.5, leading=12, textColor=colors.HexColor("#666"), alignment=1, spaceBefore=2, spaceAfter=8)

    def img(p, wmm, hmm=225):
        ir = Image(str(p)); iw, ih = ir.drawWidth, ir.drawHeight
        w = wmm*mm; h = ih*(w/iw)
        if h > hmm*mm:
            h = hmm*mm; w = iw*(h/ih)
        ir.drawWidth, ir.drawHeight = w, h; return ir

    nast = res["nastiest"]
    st = []; P = st.append
    P(Paragraph("MLB 2026 球種分析 ―― どの球が『バットを外す』か（Stuff）", H1))
    P(Paragraph("球種別の空振り率・使用割合・被wOBA、そして最も支配的な個別球種", H2))
    P(Paragraph("データ：Baseball Savant（pitch-arsenal-stats、2026、投手×球種） &nbsp;|&nbsp; 作成：Utku Özdemir", SUB))
    P(HRFlowable(width="100%", thickness=1, color=colors.HexColor(NAVY), spaceBefore=6, spaceAfter=9))
    P(Paragraph("概要（エグゼクティブ・サマリー）", H2))
    P(Paragraph(
        "投手の『Stuff（球の強さ）』を、球種別の空振り率（whiff%）・被wOBA・使用割合から分析する。"
        "結論：<b>変化球/オフスピードがバットを外し、速球は“量とセットアップ”</b>の役割。", BODY))
    P(Paragraph("主な発見：", BODY))
    P(Paragraph(
        "● <b>空振りは変化球の仕事：</b>スプリット(35%)・スライダー(34%)・カーブ(34%)・"
        "スイーパー(33%)・チェンジ(32%)が高空振り＆低被wOBA。決め球はここ。", BULLET))
    P(Paragraph(
        "● <b>速球は“土台”：</b>4シームは全投球の<b>37%</b>と最多だが空振りは22%、"
        "シンカーは13%と最低（被wOBAも高い）。空振りではなくカウント/ゴロ/セットアップ役。", BULLET))
    P(Paragraph(
        "● <b>スイーパーの台頭：</b>近年普及した新球種スイーパーが使用7%・空振り33%と"
        "確立。アーセナルは進化を続けている。", BULLET))
    P(Paragraph(
        f"● <b>最も支配的な個別球種：</b>{nast[0]['name']}のスライダー（whiff {nast[0]['whiff_percent']:.0f}%）を"
        "筆頭に、エリートのスライダー/スプリット/チェンジが50%超の空振りを奪う。", BULLET))
    P(Spacer(1, 5))
    P(Paragraph("表1：球種別サマリー（2026・使用数加重）", H2))
    P(type_table(res, sans))

    P(PageBreak())
    P(Paragraph("1. 球種別 空振り率", H2))
    P(img(os.path.join(FIG, "fig1_whiff_by_type.png"), 168))
    P(Paragraph("図1：球種別の空振り率（スイングに対する空振り）。", CAP))
    P(Paragraph("2. 球種別 使用割合", H2))
    P(img(os.path.join(FIG, "fig2_usage.png"), 168))
    P(Paragraph("図2：全投球に占める割合。4シームが依然支配的、シンカーが続く。", CAP))

    P(PageBreak())
    P(Paragraph("3. 最も『バットを外す』個別球種", H2))
    P(img(os.path.join(FIG, "fig3_nastiest.png"), 168))
    P(Paragraph(f"図3：空振り率が最も高い個別球種（{res['min_pitches_indiv']}球以上）。", CAP))
    P(Paragraph("4. 球種の質：空振り × 被wOBA", H2))
    P(img(os.path.join(FIG, "fig4_quality.png"), 150))
    P(Paragraph("図4：右上ほど『外して打たれにくい』理想の球（円＝使用割合）。", CAP))
    P(Paragraph(
        "変化球/オフスピードは右上（高空振り・低被wOBA＝決め球）、速球は左下"
        "（低空振り・高被wOBA＝量/セットアップ）。良いアーセナルは"
        "<b>使用の多い速球で土台を作り、変化球で仕留める</b>組み合わせ。", BODY))

    P(PageBreak())
    P(Paragraph("5. 結論", H2))
    P(Paragraph("● 『Stuff＝バットを外す力』は変化球/オフスピードに集中。速球は量と設定役。", BULLET))
    P(Paragraph("● スイーパー等の新球種が普及し、球種構成は進化を続ける。", BULLET))
    P(Paragraph(
        "● 示唆：投手の評価/育成では、決め球（スライダー/スプリット等）の空振り力と、"
        "それを引き立てる速球のコマンドをセットで見る。", BULLET))
    P(Spacer(1, 4))
    P(Paragraph("限界とデータ出典", H2))
    P(Paragraph(
        "● whiff%はスイングに対する空振り。球速・変化量は含まない（結果ベースのStuff）。"
        "リーグ集計は使用数加重、2026はシーズン途中。個別球種は250球以上に限定。<br/>"
        "● データ：Baseball Savant pitch-arsenal-stats（type=pitcher, 2026）。"
        "生成：01_fetch → 02_analyze → 03_report。", SMALL))
    doc.build(st); return out


def main():
    with open(os.path.join(DATA, "results_arsenal.json"), encoding="utf-8") as f:
        res = json.load(f)
    sans, serif = register_pdf_fonts()
    print("PDF:", build(res, sans, serif))


if __name__ == "__main__":
    main()
