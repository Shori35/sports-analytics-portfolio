# -*- coding: utf-8 -*-
"""03_report.py — Japanese PDF for the MLB league-trend time-series forecast."""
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
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, PageBreak, HRFlowable
    out = os.path.join(REPORT, "mlb_trends_forecast_report.pdf")
    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=17*mm, rightMargin=17*mm, topMargin=15*mm, bottomMargin=15*mm,
                            title="MLB League Trends Forecast", author="Utku Özdemir")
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

    fc = res["forecast"]
    st = []; P = st.append
    P(Paragraph("MLB リーグ・トレンド時系列予測 ―― 三振の時代", H1))
    P(Paragraph("『三つの真の結果(TTO)』の四半世紀とARIMAによる先読み", H2))
    P(Paragraph(f"データ：MLB Stats API（リーグ打撃集計 {res['seasons'][0]}-{res['seasons'][1]}, 26シーズン） &nbsp;|&nbsp; "
                f"手法：ARIMA{tuple(res['arima_order'])} &nbsp;|&nbsp; 作成：Utku Özdemir", SUB))
    P(HRFlowable(width="100%", thickness=1, color=colors.HexColor(NAVY), spaceBefore=6, spaceAfter=9))
    P(Paragraph("概要", H2))
    P(Paragraph(
        "過去四半世紀でMLBの打席は劇的に変わった。<b>三振・本塁打・四球</b>（＝守備が関与しない"
        "『三つの真の結果, TTO』）が増え、打率は下がった。本分析はこの<b>時系列</b>を可視化し、"
        "三振率に<b>ARIMAモデル</b>を当てはめて今後3年を<b>予測区間つき</b>で予測する。", BODY))
    P(Paragraph("主な発見：", BODY))
    P(Paragraph(
        f"● <b>三振の急増と頭打ち：</b>三振率は {res['k_rate_2000']}%（2000）から "
        f"{res['k_rate_peak']}%（{res['k_rate_peak_year']}ピーク）まで上昇後、"
        f"{res['k_rate_2025']}%（2025）へやや低下。急増期は終わり<b>プラトー</b>入り。", BULLET))
    P(Paragraph(
        f"● <b>予測（ARIMA）：</b>今後は概ね横ばい ―― {fc[0]['year']} {fc[0]['k_rate']}%、"
        f"{fc[-1]['year']} {fc[-1]['k_rate']}%（95%区間 [{fc[-1]['lo']}, {fc[-1]['hi']}]）。"
        "不確実性は年々広がる（予測区間が拡大）。", BULLET))
    P(Paragraph(
        f"● <b>本塁打も増加、打率は低下：</b>本塁打率は {res['hr_rate_2000']}→{res['hr_rate_2025']}%、"
        f"打率は {res['ba_2000']}→{res['ba_2025']}。『当てにいく』野球から『振り抜く』野球へ。", BULLET))
    P(Paragraph(
        "● <b>TTOの台頭：</b>三振+四球+本塁打で決まる打席の比率が上昇 ―― "
        "インプレー（守備が関与する打球）の割合が構造的に減った。", BULLET))
    P(Spacer(1, 6))
    P(Paragraph("1. 三振率の推移と予測", H2))
    P(img(os.path.join(FIG, "fig1_k_forecast.png"), 170))
    P(Paragraph("図1：三振率の実績（紺）とARIMA予測（赤破線）＋95%予測区間。", CAP))
    P(Paragraph(
        "2000年代〜2010年代の一貫した上昇の後、近年は頭打ち。ARIMAは直近の水準の継続を予測し、"
        "『三振急増時代は成熟局面に入った』と読める。予測区間は将来ほど広がり、"
        "断定でなく確率的な見通しを与える。", BODY))
    P(Paragraph("2. 野球はどう変わったか（2000年比）", H2))
    P(img(os.path.join(FIG, "fig2_multi_trend.png"), 170))
    P(Paragraph("図2：三振・本塁打・四球・打率を2000年=100で指数化。", CAP))

    P(PageBreak())
    P(Paragraph("3. 『三つの真の結果(TTO)』の比率", H2))
    P(img(os.path.join(FIG, "fig3_tto.png"), 168))
    P(Paragraph("図3：(三振+四球+本塁打)/打席。守備が関与しない打席の割合の上昇。", CAP))
    P(Paragraph(
        "TTO率の上昇は、現代野球の構造変化そのものだ。投手の球速上昇、フライボール革命、"
        "打者のスイング最適化が重なり、打席の帰結が『三振か一発か』に寄っていった。"
        "ルール改正（守備シフト制限・ピッチクロック）がこの流れをどう変えるかが今後の注目点。", BODY))
    P(Paragraph("4. 結論と用途", H2))
    P(Paragraph(
        "● <b>トレンドは可視化し、予測できる：</b>長期の構造変化を捉え、"
        "ARIMAで先を（不確実性つきで）見通す ―― 時系列分析の基本作法。", BULLET))
    P(Paragraph(
        "● <b>用途：</b>リーグの将来像予測、ルール改正の効果評価のベースライン、"
        "球団の長期戦略（どんな打者/投手が価値を持つか）の材料。", BULLET))
    P(Spacer(1, 4))
    P(Paragraph("限界とデータ出典", H2))
    P(Paragraph(
        f"● ARIMA{tuple(res['arima_order'])}はAICで選択したが、26点の短い年次系列では次数選択・予測とも不確実性が大きい。"
        "構造変化（ルール改正等）は外挿では捉えきれない ―― 予測は『現状継続』の仮定に依存。<br/>"
        "● データ：MLB Stats API（teams/stats hitting, 2000-2025）。手法：statsmodels ARIMA。"
        "生成：01_fetch → 02_analyze → 03_report。", SMALL))
    doc.build(st); return out


def main():
    with open(os.path.join(DATA, "results_ts.json"), encoding="utf-8") as f:
        res = json.load(f)
    sans, serif = register_pdf_fonts()
    print("PDF:", build(res, sans, serif))


if __name__ == "__main__":
    main()
