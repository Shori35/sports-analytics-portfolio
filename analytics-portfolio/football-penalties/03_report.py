# -*- coding: utf-8 -*-
"""03_report.py — Japanese PDF for the penalty placement & conversion analysis."""
import os, json
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data")
FIG = os.path.join(HERE, "fig"); REPORT = os.path.join(HERE, "report"); os.makedirs(REPORT, exist_ok=True)
NAVY = "#1b2a4a"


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
    out = os.path.join(REPORT, "football_penalties_report.pdf")
    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=17*mm, rightMargin=17*mm, topMargin=15*mm, bottomMargin=15*mm,
                            title="Penalty Placement & Conversion", author="Utku Özdemir")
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

    ss = res["side_share"]; hs = res["height_share"]; bz = res["zone_best"]
    st = []; P = st.append
    P(Paragraph("ペナルティキック分析 ―― どこを狙うと入るか", H1))
    P(Paragraph("着弾点の空間分析：配置とゴール成功率", H2))
    P(Paragraph(f"データ：StatsBomb Open Data（WC2018/2022・EURO2020/2024・Copa America 2024, "
                f"{res['n']}本のPK） &nbsp;|&nbsp; 作成：Utku Özdemir", SUB))
    P(HRFlowable(width="100%", thickness=1, color=colors.HexColor(NAVY), spaceBefore=6, spaceAfter=9))
    P(Paragraph("概要", H2))
    P(Paragraph(
        "ペナルティは1対1の心理戦であり、<b>どこを狙うか</b>が結果を大きく左右する。"
        "本分析は5大会272本のPKについて、ゴール内の<b>着弾点（横位置×高さ）</b>を空間的に可視化し、"
        "ゾーンごとの決定率を算出した。", BODY))
    P(Paragraph("主な発見：", BODY))
    P(Paragraph(
        f"● <b>全体決定率 {res['conv']*100:.0f}%、枠内率 {res['on_frame_pct']*100:.0f}%：</b>"
        f"PK戦 {res['shootout_conv']*100:.0f}% と試合中 {res['ingame_conv']*100:.0f}% はほぼ同水準。", BULLET))
    P(Paragraph(
        f"● <b>キッカーは『隅・低め』を好む：</b>横は左 {ss['左']*100:.0f}%／右 {ss['右']*100:.0f}%に対し"
        f"中央はわずか {ss['中央']*100:.0f}%。高さは低め {hs['低']*100:.0f}%が主流。"
        "キーパーの届きにくい隅を突くのが定石。", BULLET))
    P(Paragraph(
        f"● <b>最も決まるのは『上の隅』：</b>{bz[0]['zone']}が {bz[0]['rate']*100:.0f}%（n={bz[0]['n']}）で最高。"
        "上隅はキーパーがほぼ届かない ―― ただし枠を外すリスクと表裏一体。", BULLET))
    P(Paragraph(
        "● <b>中央は避けられるが、実は有効：</b>中央・低めの決定率は高い（キーパーが跳ぶため）"
        "が、本数は少ない ―― 『真ん中は勇気がいる』という心理が表れている。", BULLET))
    P(Spacer(1, 6))
    P(Paragraph("1. 着弾点マップ（アウトカム別）", H2))
    P(img(os.path.join(FIG, "fig1_placement.png"), 172))
    P(Paragraph("図1：ゴール枠内の着弾点。緑=ゴール、赤=セーブ、灰=枠外/ポスト。点線はゾーン境界。", CAP))
    P(Paragraph(
        "ゴール（緑）は四隅と最下部に集中し、セーブ（赤）は中央寄り・中間の高さ"
        "（キーパーの手が届く帯）に固まる。『隅に low で蹴る』ほど成功率が高いことが視覚的に分かる。", BODY))
    P(Paragraph("2. ゾーン別 決定率", H2))
    P(img(os.path.join(FIG, "fig2_zone_conversion.png"), 135))
    P(Paragraph("図2：ゴールを6ゾーンに分けた決定率（n=本数）。上の左右隅が最高、中央は相対的に低い。", CAP))

    P(PageBreak())
    P(Paragraph("3. 着弾点の密度", H2))
    P(img(os.path.join(FIG, "fig3_density.png"), 172))
    P(Paragraph("図3：着弾点の密度（hexbin）。左右の下隅に強く集中する。", CAP))
    P(Paragraph(
        "キッカーの狙いは左右の下隅に集中している。これは『キーパーが読んでも届きにくい』"
        "最も合理的な選択だが、同時にキーパーもそこに跳ぶため、上隅ほどの成功率にはならない。"
        "『低い隅（安全）』か『上隅（高確率だが枠外リスク）』かのトレードオフが存在する。", BODY))
    P(Paragraph("4. 結論と示唆", H2))
    P(Paragraph(
        "● <b>配置が成否を決める：</b>隅を突くほど決まりやすく、中央・中間の高さはセーブされやすい。", BULLET))
    P(Paragraph(
        "● <b>リスクとリターン：</b>上隅は最高確率だが枠外リスク大。下隅は安全だがキーパーに読まれやすい。"
        "『どこを蹴るか』は確率とリスク許容度の設計問題。", BULLET))
    P(Paragraph(
        "● <b>実務用途：</b>特定キッカー／キーパーの傾向（好む隅・跳ぶ方向）と組み合わせれば、"
        "PK戦の事前準備（GKへのスカウティング資料）に直結する。", BULLET))
    P(Spacer(1, 4))
    P(Paragraph("限界とデータ出典", H2))
    P(Paragraph(
        "● 着弾点はボールが到達した位置であり、キッカーの『意図』そのものではない（外した＝狙い外れ）。"
        "キーパーの跳んだ方向・身長・キッカーの利き足別分析は本レポートでは限定的。"
        "PK戦と試合中PKを合算（心理的文脈は異なり得る）。向きは固定カメラ基準。<br/>"
        "● データ：StatsBomb Open Data（shot_type='Penalty', shot_end_location=[x,y,z]）。"
        "5大会（WC2018/2022, EURO2020/2024, Copa2024）。生成：01_fetch → 02_analyze → 03_report。", SMALL))
    doc.build(st); return out


def main():
    with open(os.path.join(DATA, "results_pen.json"), encoding="utf-8") as f:
        res = json.load(f)
    sans, serif = register_pdf_fonts()
    print("PDF:", build(res, sans, serif))


if __name__ == "__main__":
    main()
