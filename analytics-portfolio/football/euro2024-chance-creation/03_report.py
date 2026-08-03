# -*- coding: utf-8 -*-
"""03_report.py — Japanese PDF for EURO 2024 chance creation (xA)."""
import os, json
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data")
FIG = os.path.join(HERE, "fig"); REPORT = os.path.join(HERE, "report"); os.makedirs(REPORT, exist_ok=True)
NAVY = "#1f3b57"; TEAL = "#2a9d8f"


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
    out = os.path.join(REPORT, "euro2024_chance_creation_report.pdf")
    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=17*mm, rightMargin=17*mm, topMargin=15*mm, bottomMargin=15*mm,
                            title="EURO 2024 Chance Creation (xA)", author="Utku Özdemir")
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

    tx = res["top_xa"]; un = res["unlucky"]
    st = []; P = st.append
    P(Paragraph("EURO 2024 チャンスクリエーション ―― xA（期待アシスト）", H1))
    P(Paragraph("誰が決定機を『作った』か：フィニッシュ運を除いた創出の質", H2))
    P(Paragraph("データ：StatsBomb オープンデータ（全51試合、パス→シュートの連鎖） &nbsp;|&nbsp; 作成：Utku Özdemir", SUB))
    P(HRFlowable(width="100%", thickness=1, color=colors.HexColor(NAVY), spaceBefore=6, spaceAfter=9))
    P(Paragraph("概要（エグゼクティブ・サマリー）", H2))
    P(Paragraph(
        "アシスト数は『味方が決めたか』に左右される。<b>xA（期待アシスト）</b>は、"
        "各選手が作った決定機（キーパス）の<b>xGの合計</b>で、フィニッシュ運を除いた"
        "『創出の質』を測る。EURO2024の真のチャンスメーカーを特定する。", BODY))
    P(Paragraph("主な発見：", BODY))
    P(Paragraph(
        f"● <b>大会最高の創出者はラミン・ヤマル</b>（スペイン、xA <b>{tx[0]['xA']:.2f}</b>）。"
        "17歳が優勝チームの攻撃を牽引した。ハプ、コンセイソン、ロナウドが続く。", BULLET))
    P(Paragraph(
        f"● <b>『作ったのに決まらなかった』創出者：</b>{un[0]['name']}（xA {un[0]['xA']:.2f}・"
        f"アシスト{int(un[0]['assists'])}）やデ・ブライネ（xA 1.0・0）は、"
        "良い決定機を作ったが味方が決め切れなかった＝不運な創出。", BULLET))
    P(Paragraph(
        "● <b>チャンス量：</b>キーパス数はエリクセン(17)・クロース(15)・ラミン・ヤマル(14)が上位。"
        "量（キーパス）と質（xA）の両面でヤマルが傑出。", BULLET))
    P(Spacer(1, 6))
    P(Paragraph("1. チャンスメーカー：xA トップ12", H2))
    P(img(os.path.join(FIG, "fig1_top_xa.png"), 168))
    P(Paragraph("図1：xA（作った決定機のxG合計）上位。", CAP))

    P(PageBreak())
    P(Paragraph("2. 作った vs 決まった", H2))
    P(img(os.path.join(FIG, "fig2_xa_vs_ast.png"), 160))
    P(Paragraph("図2：xA × 実際のアシスト。対角線の下＝作ったのに味方が決め切れず（不運な創出）。", CAP))
    P(Paragraph(
        "アシストは運に左右されるが、xAは創出者の実力をより安定して表す。"
        "対角線から下に外れる選手（コンセイソン、デ・ブライネ等）は、"
        "本来もっとアシストがついてよい『過小評価された創出者』である。", BODY))
    P(Paragraph("3. チャンス量：キーパス", H2))
    P(img(os.path.join(FIG, "fig3_keypass.png"), 168))
    P(Paragraph("図3：キーパス（シュートに繋がったパス）数の上位。", CAP))

    P(PageBreak())
    P(Paragraph("4. 結論", H2))
    P(Paragraph(
        f"● ラミン・ヤマルがEURO2024最高のチャンスメーカー（xA {tx[0]['xA']:.2f}）。"
        "量・質ともに傑出し、スペイン優勝の起点となった。", BULLET))
    P(Paragraph(
        "● xAはアシストのフィニッシュ運を除くため、創出者の評価に有効。"
        "『作ったが決まらなかった』選手は次に報われる可能性が高い（買い/評価対象）。", BULLET))
    P(Paragraph(
        "● 示唆：スカウティング/評価では、アシスト数だけでなくxA・キーパスで"
        "『チャンスを生む力』を分離して見るべき（フィニッシュは別能力）。", BULLET))
    P(Spacer(1, 4))
    P(Paragraph("限界とデータ出典", H2))
    P(Paragraph(
        "● xAは各キーパスが作ったシュートのStatsBomb xGを合計（pass→shotの連鎖）。"
        "出場時間は未調整（トーナメント合計）。単一大会、PK戦除外。<br/>"
        "● データ：StatsBomb Open Data（UEFA Euro 2024, comp 55 / season 282）。"
        "生成：01_fetch → 02_analyze → 03_report。", SMALL))
    doc.build(st); return out


def main():
    with open(os.path.join(DATA, "results_xa.json"), encoding="utf-8") as f:
        res = json.load(f)
    sans, serif = register_pdf_fonts()
    print("PDF:", build(res, sans, serif))


if __name__ == "__main__":
    main()
