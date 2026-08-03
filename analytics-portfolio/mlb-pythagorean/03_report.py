# -*- coding: utf-8 -*-
"""03_report.py — Japanese PDF for the MLB Pythagorean (luck vs skill) analysis."""
import os, json
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data")
FIG = os.path.join(HERE, "fig"); REPORT = os.path.join(HERE, "report"); os.makedirs(REPORT, exist_ok=True)
NAVY = "#0a2342"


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
    out = os.path.join(REPORT, "mlb_pythagorean_report.pdf")
    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=17*mm, rightMargin=17*mm, topMargin=15*mm, bottomMargin=15*mm,
                            title="MLB Pythagorean Expectation", author="Utku Özdemir")
    H1 = ParagraphStyle("H1", fontName=sans, fontSize=16, leading=20, textColor=colors.HexColor(NAVY), spaceAfter=4)
    H2 = ParagraphStyle("H2", fontName=sans, fontSize=13, leading=18, textColor=colors.HexColor(NAVY), spaceBefore=8, spaceAfter=5)
    SUB = ParagraphStyle("SUB", fontName=serif, fontSize=10.5, leading=15, textColor=colors.HexColor("#444"))
    BODY = ParagraphStyle("BODY", fontName=serif, fontSize=10.2, leading=16.3, wordWrap="CJK", spaceAfter=6, alignment=4)
    BULLET = ParagraphStyle("B", fontName=serif, fontSize=10.2, leading=15.8, wordWrap="CJK", leftIndent=12, spaceAfter=3)
    SMALL = ParagraphStyle("S", fontName=serif, fontSize=8.5, leading=12.3, wordWrap="CJK", textColor=colors.HexColor("#666"))
    CAP = ParagraphStyle("C", fontName=serif, fontSize=8.5, leading=12, textColor=colors.HexColor("#666"), alignment=1, spaceBefore=2, spaceAfter=8)

    def img(pp, wmm, hmm=225):
        ir = Image(str(pp)); iw, ih = ir.drawWidth, ir.drawHeight
        w = wmm*mm; h = ih*(w/iw)
        if h > hmm*mm:
            h = hmm*mm; w = iw*(h/ih)
        ir.drawWidth, ir.drawHeight = w, h; return ir

    def luck_table(rows, title_color):
        header = ["球団", "実勝", "期待勝", "運", "得失点差"]
        data = [header]
        for r in rows:
            data.append([r["team"], str(int(r["W"])), f"{r['exp_W']:.0f}", f"{r['luck_W']:+.1f}", f"{int(r['run_diff']):+d}"])
        t = Table(data, colWidths=[130, 50, 60, 50, 66], repeatRows=1)
        t.setStyle(TableStyle([
            ("FONTNAME", (0, 0), (-1, -1), sans), ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(title_color)), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("ALIGN", (1, 0), (-1, -1), "CENTER"), ("ALIGN", (0, 0), (0, -1), "LEFT"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f2f2f2")]),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#ccc")),
            ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
        return t

    st = []; P = st.append
    P(Paragraph("MLB ピタゴラス勝率 ―― 勝敗のどこまでが『実力』か", H1))
    P(Paragraph("得失点から期待される勝率と、実際の勝率のズレ＝運を測る", H2))
    P(Paragraph(f"データ：MLB Stats API（公式, {res['season']} 30球団の勝敗・得失点） &nbsp;|&nbsp; "
                f"作成：Utku Özdemir", SUB))
    P(HRFlowable(width="100%", thickness=1, color=colors.HexColor(NAVY), spaceBefore=6, spaceAfter=9))
    P(Paragraph("概要（エグゼクティブ・サマリー）", H2))
    P(Paragraph(
        "野球の勝敗は<b>得失点差</b>でほぼ決まる。ビル・ジェームズの<b>ピタゴラス期待勝率</b>"
        "（RS^k/(RS^k+RA^k)）は、得点・失点から『あるべき勝率』を推定する。実際の勝率との差は、"
        "<b>接戦での勝ち運・ブルペンの巡り合わせ</b>など、来季に持ち越しにくい『運』の成分だ。", BODY))
    P(Paragraph("主な発見：", BODY))
    P(Paragraph(
        f"● <b>得失点差が勝利をほぼ決める：</b>得失点差と勝利数の相関は <b>r={res['corr_rundiff_wins']}</b>。"
        f"ピタゴラス式の平均誤差はわずか {res['pyth_mae_wins']:.1f}勝で、勝敗の大半は実力（得失点）で説明できる。", BULLET))
    P(Paragraph(
        f"● <b>最も幸運：</b>{res['luckiest'][0]['team']}（実{int(res['luckiest'][0]['W'])}勝 vs 期待"
        f"{res['luckiest'][0]['exp_W']:.0f}勝, <b>{res['luckiest'][0]['luck_W']:+.1f}</b>）。"
        "接戦を勝ち切ったが、来季は反動（回帰）に注意。", BULLET))
    P(Paragraph(
        f"● <b>最も不運：</b>{res['unluckiest'][-1]['team']}（{res['unluckiest'][-1]['luck_W']:+.1f}）。"
        "得失点ほど勝てなかった ―― 実力に対して負けが込んだ、反発余地のある球団。", BULLET))
    P(Paragraph(
        f"● <b>実務含意：</b>順位表だけを見ると誤る。得失点ベースの期待勝率で見れば、"
        "『来季も強い球団』と『今季は運が良かった球団』を切り分けられる（補強・評価の判断材料）。", BULLET))
    P(Spacer(1, 6))
    P(Paragraph("表：最も幸運な5球団 / 最も不運な5球団", H2))
    P(luck_table(res["luckiest"], "#2a9d8f"))
    P(Spacer(1, 3))
    P(luck_table(res["unluckiest"][::-1], "#c8102e"))
    P(Paragraph(f"運＝実勝−期待勝（ピタゴラス, k={res['k']}）。当季データにフィットした指数は k={res['k_fitted']}。", SMALL))

    P(PageBreak())
    P(Paragraph("1. 実際 vs 期待の勝率", H2))
    P(img(os.path.join(FIG, "fig1_actual_vs_pyth.png"), 150))
    P(Paragraph("図1：横=ピタゴラス期待勝率、縦=実際の勝率。対角線より上=幸運、下=不運。", CAP))
    P(Paragraph(
        "ほとんどの球団は対角線の近くに並び、得失点で勝率がよく説明される。"
        "対角線から大きく外れた球団だけが『運』の球団で、その乖離は翌年に縮む傾向がある（平均回帰）。", BODY))
    P(Paragraph("2. 幸運 vs 不運のランキング", H2))
    P(img(os.path.join(FIG, "fig2_luck_ranking.png"), 150))
    P(Paragraph("図2：運（実勝−期待勝）。緑=得失点以上に勝った、赤=不運。", CAP))

    P(PageBreak())
    P(Paragraph("3. 得失点差 → 勝利数", H2))
    P(img(os.path.join(FIG, "fig3_rundiff_wins.png"), 165))
    P(Paragraph("図3：得失点差と勝利数（回帰）。傾きは『約10点差 ≈ 1勝』の経験則に対応。", CAP))
    P(Paragraph(
        "得失点差はほぼ直線的に勝利数へ変換される（約10点で1勝）。この直線から大きく外れる点が、"
        "接戦の勝ち負けに恵まれた／泣かされた球団であり、その要因は再現性が低い。", BODY))
    P(Paragraph("4. 結論", H2))
    P(Paragraph(
        "● <b>勝敗の大半は実力（得失点）：</b>順位表の裏で、ピタゴラス勝率が『本当の地力』を示す。", BULLET))
    P(Paragraph(
        "● <b>運の球団は回帰する：</b>今季の幸運/不運は来季には縮小しやすい。"
        "期待勝率からの乖離は、翌季の伸び/沈みを見積もる手掛かりになる。", BULLET))
    P(Spacer(1, 4))
    P(Paragraph("限界とデータ出典", H2))
    P(Paragraph(
        f"● ピタゴラス式は近似（指数kは環境依存 ―― Pythagenpat では得点環境で調整）。単季で、"
        "『運』はブルペン運用・監督采配など再現性ある要素も一部含み得る（純粋な偶然ではない）。<br/>"
        "● データ：MLB Stats API（statsapi.mlb.com, standings, 2025）。scipy で指数フィット・回帰。"
        "生成：01_fetch → 02_analyze → 03_report。", SMALL))
    doc.build(st); return out


def main():
    with open(os.path.join(DATA, "results_pyth.json"), encoding="utf-8") as f:
        res = json.load(f)
    sans, serif = register_pdf_fonts()
    print("PDF:", build(res, sans, serif))


if __name__ == "__main__":
    main()
