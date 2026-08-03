# -*- coding: utf-8 -*-
"""03_report.py — Japanese PDF for the MLB 2026 plate-discipline (chase & contact) analysis."""
import os, json
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data")
FIG = os.path.join(HERE, "fig"); REPORT = os.path.join(HERE, "report"); os.makedirs(REPORT, exist_ok=True)
NAVY = "#1f3b57"


def register_pdf_fonts():
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.pdfbase.pdfmetrics import registerFontFamily
    from reportlab.pdfbase.cidfonts import UnicodeCIDFont

    def reg(fam, r_, bold):
        if not os.path.exists(r_[0]):
            return False
        try:
            pdfmetrics.registerFont(TTFont(fam, r_[0], subfontIndex=r_[1])); bn = fam
            if bold and os.path.exists(bold[0]):
                pdfmetrics.registerFont(TTFont(fam + "-Bold", bold[0], subfontIndex=bold[1])); bn = fam + "-Bold"
            registerFontFamily(fam, normal=fam, bold=bn, italic=fam, boldItalic=bn); return True
        except Exception:
            return False
    F = r"C:\Windows\Fonts"
    s = reg("JPSans", (rf"{F}\YuGothM.ttc", 0), (rf"{F}\YuGothB.ttc", 0)) or reg("JPSans", (rf"{F}\meiryo.ttc", 0), (rf"{F}\meiryob.ttc", 0))
    r2 = reg("JPSerif", (rf"{F}\yumin.ttf", 0), (rf"{F}\yumindb.ttf", 0)) or reg("JPSerif", (rf"{F}\msmincho.ttc", 0), None)
    if s and r2:
        return "JPSans", "JPSerif"
    if s:
        return "JPSans", "JPSans"
    pdfmetrics.registerFont(UnicodeCIDFont("HeiseiKakuGo-W5")); pdfmetrics.registerFont(UnicodeCIDFont("HeiseiMin-W3"))
    return "HeiseiKakuGo-W5", "HeiseiMin-W3"


def build(res, sans, serif):
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import mm
    from reportlab.lib import colors
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, PageBreak, HRFlowable, Table, TableStyle
    out = os.path.join(REPORT, "mlb_plate_discipline_report.pdf")
    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=17*mm, rightMargin=17*mm, topMargin=15*mm, bottomMargin=15*mm,
                            title="MLB 2026 Plate Discipline", author="Utku Özdemir")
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

    def elite_table():
        header = ["ゾーン支配エリート", "チェイス%", "コンタクト%", "xwOBA"]
        rows = [header]
        for r in res["elite"]:
            rows.append([r["short"], f"{r['chase_pct']:.0f}", f"{r['contact_pct']:.0f}", f"{r['est_woba']:.3f}"])
        t = Table(rows, colWidths=[150, 70, 84, 70], repeatRows=1)
        t.setStyle(TableStyle([
            ("FONTNAME", (0, 0), (-1, -1), sans), ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(NAVY)), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("ALIGN", (1, 0), (-1, -1), "CENTER"), ("ALIGN", (0, 0), (0, -1), "LEFT"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#eef2f6"), colors.white]),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#ccc")),
            ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
        return t

    cc = res["corr_chase_woba"]; ck = res["corr_contact_woba"]
    st = []; P = st.append
    P(Paragraph("MLB 2026 プレートディシプリン ―― 選球眼とコンタクト", H1))
    P(Paragraph("誰がストライクゾーンを支配するか、そして『振らない/当てる』は生産性に結びつくか", H2))
    P(Paragraph(f"データ：Statcast 投球単位から算出（2026、{res['n']}打者、750球以上） &nbsp;|&nbsp; 作成：Utku Özdemir", SUB))
    P(HRFlowable(width="100%", thickness=1, color=colors.HexColor(NAVY), spaceBefore=6, spaceAfter=9))
    P(Paragraph("概要（エグゼクティブ・サマリー）", H2))
    P(Paragraph(
        "打者のゾーン支配を、<b>チェイス率（O-Swing%＝ボール球に手を出す割合）</b>と"
        "<b>コンタクト率</b>で評価し、生産性（xwOBA）との関係を検証する。", BODY))
    P(Paragraph("主な発見：", BODY))
    P(Paragraph(
        f"● <b>選球眼は効く（緩やかに）：</b>チェイス率とxwOBAの相関は <b>r = {cc['r']:.2f}</b>。"
        "ボール球を振らない打者ほど生産性が高い傾向。", BULLET))
    P(Paragraph(
        f"● <b>だが『当てるだけ』は価値ではない：</b>コンタクト率とxwOBAは "
        f"<b>r = {ck['r']:.2f}</b>（ほぼ無相関〜わずかに負）。"
        "アラエス・クワンのような超コンタクト型はパワーと引き換えで、"
        "<b>コンタクト＝生産性ではない</b>。", BULLET))
    P(Paragraph(
        "● <b>本物は両立：</b>アルバレス・ソト・トラウト・フリーマンは"
        "『低チェイス＋十分なコンタクト＋パワー』でゾーンを支配し、高xwOBAを実現。", BULLET))
    P(Paragraph(
        f"● 最も選球眼が良いのはワード（チェイス{res['low_chase'][0]['chase_pct']:.0f}%）、"
        f"最も当てるのはアラエス（コンタクト{res['high_contact'][0]['contact_pct']:.0f}%）。", BULLET))
    P(Spacer(1, 5))
    P(Paragraph("表1：ゾーン支配エリート（低チェイス＋高コンタクト、xwOBA上位）", H2))
    P(elite_table())

    P(PageBreak())
    P(Paragraph("1. 選球眼 × コンタクト マップ", H2))
    P(img(os.path.join(FIG, "fig1_quadrant.png"), 165))
    P(Paragraph("図1：チェイス率（左＝良い）× コンタクト率（上＝良い）、色＝xwOBA。"
                "左上ほどゾーン支配だが、最も明るい（高xwOBA）はパワーも併せ持つ打者。", CAP))
    P(Paragraph(
        "コンタクトの王（右上のアラエス等）は必ずしも色が明るくない＝生産性最上位ではない。"
        "一方アルバレス/ソトは左寄り＋そこそこのコンタクト＋濃い色で、"
        "<b>ゾーン支配とダメージの両立</b>が本当の価値であることを示す。", BODY))

    P(PageBreak())
    P(Paragraph("2. 最も選球眼が良い打者", H2))
    P(img(os.path.join(FIG, "fig2_low_chase.png"), 165))
    P(Paragraph("図2：チェイス率が最も低い（ボール球を振らない）打者。", CAP))
    P(Paragraph("3. 最もバットに当てる打者", H2))
    P(img(os.path.join(FIG, "fig3_high_contact.png"), 165))
    P(Paragraph("図3：コンタクト率が最も高い打者。", CAP))

    P(PageBreak())
    P(Paragraph("4. 選球眼は生産性に直結するか？", H2))
    P(img(os.path.join(FIG, "fig4_chase_woba.png"), 155))
    P(Paragraph(f"図4：チェイス率 × xwOBA。r = {cc['r']:.2f}（負＝振らないほど生産的）。", CAP))
    P(Paragraph("5. 結論", H2))
    P(Paragraph(
        "● 選球眼（低チェイス）は生産性に緩やかに効く。だが単なるコンタクトは価値と直結しない。", BULLET))
    P(Paragraph(
        "● <b>示唆：</b>『当てる』ことより『ボール球を振らず、良い球を強く叩く』"
        "＝ゾーン支配とダメージの両立を評価すべき（→bat trackingの"
        "『速さ×精度＝ブラスト』と同じ発想）。", BULLET))
    P(Spacer(1, 4))
    P(Paragraph("限界とデータ出典", H2))
    P(Paragraph(
        "● チェイス/コンタクトはStatcastの投球単位から算出（ゾーン1-9=ストライク、11-14=ボール）。"
        "生産性はパワー・走力等にも依存し、選球眼は一要素。2026はシーズン途中、750球以上に限定。<br/>"
        "● データ：Statcast（pybaseball statcast）＋ Savant xwOBA。"
        "生成：01_fetch → 02_analyze → 03_report。", SMALL))
    doc.build(st); return out


def main():
    with open(os.path.join(DATA, "results_disc.json"), encoding="utf-8") as f:
        res = json.load(f)
    sans, serif = register_pdf_fonts()
    print("PDF:", build(res, sans, serif))


if __name__ == "__main__":
    main()
