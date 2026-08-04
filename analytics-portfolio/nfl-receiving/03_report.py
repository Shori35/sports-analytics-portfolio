# -*- coding: utf-8 -*-
"""03_report.py — Japanese PDF for the NFL 2025 receiver value analysis."""
import os, json
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data")
FIG = os.path.join(HERE, "fig"); REPORT = os.path.join(HERE, "report"); os.makedirs(REPORT, exist_ok=True)
NAVY = "#013369"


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
    out = os.path.join(REPORT, "nfl_receiving_report.pdf")
    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=17*mm, rightMargin=17*mm, topMargin=15*mm, bottomMargin=15*mm,
                            title="NFL 2025 Receiver Value", author="Utku Özdemir")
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

    def last(n): return str(n).split(".")[-1] if "." in str(n) else str(n)

    def epa_table():
        header = ["#", "選手", "T", "ターゲット", "EPA/t", "aDOT", "YAC/rec", "獲得yd"]
        rows = [header]
        for i, r in enumerate(res["top_epa"], 1):
            rows.append([str(i), last(r["name"]), r["team"], str(int(r["tgt"])),
                         f"{r['epa_per_target']:.2f}", f"{r['adot']:.1f}", f"{r['yac_per_rec']:.1f}", str(int(r["rec_yards"]))])
        t = Table(rows, colWidths=[22, 96, 34, 66, 50, 46, 56, 52], repeatRows=1)
        t.setStyle(TableStyle([
            ("FONTNAME", (0, 0), (-1, -1), sans), ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(NAVY)), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("ALIGN", (2, 0), (-1, -1), "CENTER"), ("ALIGN", (0, 0), (0, -1), "CENTER"), ("ALIGN", (1, 0), (1, -1), "LEFT"),
            ("BACKGROUND", (0, 1), (-1, 1), colors.HexColor("#d9e2ef")),
            ("ROWBACKGROUNDS", (0, 2), (-1, -1), [colors.white, colors.HexColor("#f2f2f2")]),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#ccc")),
            ("TOPPADDING", (0, 0), (-1, -1), 3.2), ("BOTTOMPADDING", (0, 0), (-1, -1), 3.2)]))
        return t

    te = res["top_epa"]; dp = res["deep"]; yk = res["yac_kings"]
    st = []; P = st.append
    P(Paragraph("NFL 2025 レシーバー価値分析 ―― エア vs YAC", H1))
    P(Paragraph("誰が『深さ』で、誰が『キャッチ後』で稼ぐか；量と効率の両立", H2))
    P(Paragraph(f"データ：nflverse（{res['season']} レギュラーシーズン, ≥{res['min_tgt']}ターゲットの{res['n']}人） "
                "&nbsp;|&nbsp; 作成：Utku Özdemir", SUB))
    P(HRFlowable(width="100%", thickness=1, color=colors.HexColor(NAVY), spaceBefore=6, spaceAfter=9))
    P(Paragraph("概要", H2))
    P(Paragraph(
        "同じ『レシービングヤード』でも中身は違う。深く狙われて<b>空中で</b>稼ぐタイプと、"
        "短く受けて<b>キャッチ後(YAC)</b>に走るタイプがいる。本分析は各レシーバーを "
        "<b>aDOT（平均エアヤード）</b>と<b>YAC/レセプション</b>で分類し、"
        "<b>EPA/ターゲット</b>（効率）と<b>ターゲットシェア</b>（起用量）で価値を評価する。", BODY))
    P(Paragraph("主な発見：", BODY))
    P(Paragraph(
        f"● <b>最効率レシーバー：</b>{last(te[0]['name'])}（EPA/t {te[0]['epa_per_target']:.2f}）、"
        f"{last(te[1]['name'])}、{last(te[2]['name'])}。1ターゲットあたり最も得点期待を生む。", BULLET))
    P(Paragraph(
        f"● <b>深さ型 vs YAC型：</b>最も深く狙われるのは {last(dp[0]['name'])}（aDOT {dp[0]['adot']:.1f}）ら。"
        f"逆にYACで稼ぐのは {last(yk[0]['name'])}（{yk[0]['yac_per_rec']:.1f}yd/rec）ら ―― "
        "多くはランニングバックで、短い受けを走って伸ばす。", BULLET))
    P(Paragraph(
        "● <b>役割で価値が違う：</b>ヤードの内訳（エア vs YAC）は、スキームやQBとの関係を映す。"
        "『縦の脅威』か『ラン後創出』か ―― 補強で補うべき型が明確になる。", BULLET))
    P(Paragraph(
        "● <b>エースは量×効率：</b>ターゲットシェアが高く、かつEPA/ターゲットも高い選手が真のNo.1。"
        "量は多いが非効率な選手は、起用の再考余地がある。", BULLET))
    P(Spacer(1, 5))
    P(Paragraph("表：EPA/ターゲット 上位10", H2))
    P(epa_table())
    P(Paragraph("EPA/t=1ターゲットあたり期待得点added。aDOT=平均エアヤード。YAC/rec=キャッチ後獲得。", SMALL))

    P(PageBreak())
    P(Paragraph("1. 創出スタイル：エア vs YAC", H2))
    P(img(os.path.join(FIG, "fig1_style.png"), 170))
    P(Paragraph("図1：横=aDOT、縦=YAC/rec。円=ターゲット数、色=EPA/ターゲット（緑=効率的）。", CAP))
    P(Paragraph(
        "右下＝深い狙いの縦型、左上＝短い受けをYACで伸ばす型（多くはRB）。中央にWRエースが集まる。"
        "色が緑の選手はスタイルを問わず効率的で、チームの得点を押し上げている。", BODY))
    P(Paragraph("2. 効率ランキング（EPA/ターゲット）", H2))
    P(img(os.path.join(FIG, "fig2_epa_rank.png"), 165))
    P(Paragraph("図2：EPA/ターゲット上位15（ターゲット数併記）。", CAP))

    P(PageBreak())
    P(Paragraph("3. レシービングヤードの内訳（エア vs YAC）", H2))
    P(img(os.path.join(FIG, "fig3_air_vs_yac.png"), 165))
    P(Paragraph("図3：獲得ヤード上位15。紺=空中で獲得、金=キャッチ後(YAC)。", CAP))
    P(Paragraph("4. 起用量 vs 効率", H2))
    P(img(os.path.join(FIG, "fig4_volume_eff.png"), 160))
    P(Paragraph("図4：ターゲットシェア（起用量）× EPA/ターゲット（効率）。右上＝真のエース。", CAP))
    P(Paragraph("5. 結論と用途", H2))
    P(Paragraph(
        "● <b>『ヤード』を分解する：</b>aDOTとYACで、同じ数字の裏にある役割の違いを可視化できる。", BULLET))
    P(Paragraph(
        "● <b>効率と量の両立が価値：</b>EPA/ターゲットとターゲットシェアの二軸で、"
        "真のNo.1と『量頼み』を切り分けられる ―― ドラフト/FA評価に直結。", BULLET))
    P(Spacer(1, 4))
    P(Paragraph("限界とデータ出典", H2))
    P(Paragraph(
        f"● レシーバー価値はQB・スキーム・被カバレッジに依存し、個人能力を完全には切り出せない。"
        f"ターゲット≥{res['min_tgt']}に限定。エアヤード/YACはnflfastR由来。単一シーズン。<br/>"
        "● データ：nflverse / nfl_data_py（import_pbp_data, {}）。生成：01_fetch → 02_analyze → 03_report。".format(res["season"]), SMALL))
    doc.build(st); return out


def main():
    with open(os.path.join(DATA, "results_wr.json"), encoding="utf-8") as f:
        res = json.load(f)
    sans, serif = register_pdf_fonts()
    print("PDF:", build(res, sans, serif))


if __name__ == "__main__":
    main()
