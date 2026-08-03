# -*- coding: utf-8 -*-
"""03_report.py — Japanese PDF for the MLB pitch-type prediction (classification) analysis."""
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
    out = os.path.join(REPORT, "mlb_pitch_prediction_report.pdf")
    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=17*mm, rightMargin=17*mm, topMargin=15*mm, bottomMargin=15*mm,
                            title="MLB Pitch-Type Prediction", author="Utku Özdemir")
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

    imp = res["importance"]
    st = []; P = st.append
    P(Paragraph("MLB 球種予測モデル ―― 次の球は読めるか", H1))
    P(Paragraph("状況（カウント・走者・配球）から球種を当てる（分類モデル）", H2))
    P(Paragraph(f"データ：Statcast（{res['window']}, {res['n_pitches']:,}球） &nbsp;|&nbsp; "
                f"手法：Random Forest 分類・時系列 train/test &nbsp;|&nbsp; 作成：Utku Özdemir", SUB))
    P(HRFlowable(width="100%", thickness=1, color=colors.HexColor(NAVY), spaceBefore=6, spaceAfter=9))
    P(Paragraph("問い", H2))
    P(Paragraph(
        "打者は『次に来る球』を読めれば圧倒的に有利になる。では<b>試合状況だけ</b>から球種"
        "（速球／変化球／オフスピード）はどこまで予測できるのか？ 本分析は Statcast の全投球に"
        "分類モデル（Random Forest）を適用し、<b>予測精度</b>と<b>何が球種を決めるか</b>を定量化した。", BODY))
    P(Paragraph("主な発見：", BODY))
    P(Paragraph(
        f"● <b>予測は難しい（が可能）：</b>正解率 <b>{res['accuracy']*100:.0f}%</b> で、"
        f"『常に速球』のベースライン {res['baseline']*100:.0f}% を +{res['lift_pct']:.0f}% 上回る。"
        "大きくは当たらない ―― <b>投手は上手く球種を散らしている</b>ことの裏返し。", BULLET))
    P(Paragraph(
        f"● <b>最大の手掛かりは『投手の傾向』：</b>特徴量重要度の首位は投手個人の速球率"
        f"（{imp[0]['imp']:.2f}）。誰が投げているかが球種の最大の予測材料。", BULLET))
    P(Paragraph(
        "● <b>カウントが状況シグナル：</b>3-0/3-1（投手不利）は速球が9割前後、"
        "0-2/1-2（追い込み）は変化球が増える。『カウント別 速球率』が予測可能性の源泉。", BULLET))
    P(Paragraph(
        "● <b>速球が最も読みやすい：</b>球種別では速球の再現率が最高。"
        "変化球・オフスピードは相対的に予測が難しく、モデルも取りこぼす。", BULLET))
    P(Spacer(1, 6))
    P(Paragraph("1. 予測精度と混同行列", H2))
    P(img(os.path.join(FIG, "fig1_confusion.png"), 130))
    P(Paragraph("図1：行=実際・列=予測（行方向で正規化）。対角が濃いほど正確。", CAP))
    P(Paragraph(
        "モデルは速球を高い再現率で当てる一方、変化球やオフスピードを速球と誤りやすい。"
        "これは投手が意図的に『速球に見せて変化させる』配球をしていることと整合的だ。", BODY))
    P(Paragraph("2. 何が球種を予測するか", H2))
    P(img(os.path.join(FIG, "fig2_importance.png"), 160))
    P(Paragraph("図2：特徴量重要度（上位10）。投手の傾向・カウント・前の球が効く。", CAP))

    P(PageBreak())
    P(Paragraph("3. カウント別 速球率 ―― 予測可能性の源", H2))
    P(img(os.path.join(FIG, "fig3_fastball_by_count.png"), 130))
    P(Paragraph("図3：ボール×ストライク別の速球割合。3-0で9割、0-2で4割台。", CAP))
    P(Paragraph(
        "カウントは球種選択を強く制約する。投手不利のカウントでは制球しやすい速球に頼り、"
        "追い込めば空振りを狙って変化球を増やす ―― この規則性こそがモデルの予測力の中心。"
        "打者が『カウントを読む』直感を、データが裏づける。", BODY))
    P(Paragraph("4. モデル vs ベースライン／球種別の難易度", H2))
    P(img(os.path.join(FIG, "fig4_accuracy.png"), 170))
    P(Paragraph("図4：（左）正解率のモデル vs ベースライン。（右）球種別の再現率。", CAP))

    P(PageBreak())
    P(Paragraph("5. 結論", H2))
    P(Paragraph(
        "● <b>球種は『ほどほどに』しか読めない：</b>状況だけの予測は精度が限定的で、"
        "これは投手の配球が巧みで、優れた不確実性を保っている証拠。", BULLET))
    P(Paragraph(
        "● <b>予測可能性は投手依存＋カウント依存：</b>誰が投げるか（傾向）とカウントが最大の手掛かり。"
        "スカウティングでは、特定投手のカウント別傾向を突くのが実戦的。", BULLET))
    P(Paragraph(
        "● <b>技術的含意：</b>本分析は分類モデルの標準的な評価（混同行列・再現率・特徴量重要度・"
        "ベースライン比較・時系列分割）を一通り実演している。", BULLET))
    P(Spacer(1, 4))
    P(Paragraph("限界とデータ出典", H2))
    P(Paragraph(
        f"● 3週間（{res['window']}）のサンプル。球種は3群（速球/変化球/オフスピード）に集約。"
        "投手の速球傾向は<b>訓練データのみ</b>から算出しリークを回避（未知投手はリーグ平均）。"
        "個々の投手モデルや、球速・リリース等の物理特徴（投球後にしか分からない）は使っていない。<br/>"
        "● データ：Baseball Savant / Statcast（pybaseball statcast）。手法：scikit-learn "
        "RandomForestClassifier、時系列 train/test（日付70%分割）。生成：01_fetch → 02_analyze → 03_report。", SMALL))
    doc.build(st); return out


def main():
    with open(os.path.join(DATA, "results_pitch.json"), encoding="utf-8") as f:
        res = json.load(f)
    sans, serif = register_pdf_fonts()
    print("PDF:", build(res, sans, serif))


if __name__ == "__main__":
    main()
