# -*- coding: utf-8 -*-
"""03_report.py — Japanese PDF for the CL ball-in-play / game-continuity analysis."""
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
    out = os.path.join(REPORT, "cl_ball_in_play_report.pdf")
    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=17*mm, rightMargin=17*mm, topMargin=15*mm, bottomMargin=15*mm,
                            title="CL Ball-in-Play", author="Utku Özdemir")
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

    dt = res["avg_dead_by_type"]
    st = []; P = st.append
    P(Paragraph("チャンピオンズリーグ決勝のボールインプレー分析", H1))
    P(Paragraph("『実際にプレーしている時間』とゲームの継続性を測る", H2))
    P(Paragraph(f"データ：StatsBomb Open Data（CL決勝 {res['years'][0]}-{res['years'][1]}, {res['n_finals']}試合） &nbsp;|&nbsp; 作成：Utku Özdemir", SUB))
    P(HRFlowable(width="100%", thickness=1, color=colors.HexColor(NAVY), spaceBefore=6, spaceAfter=9))
    P(Paragraph("概要", H2))
    P(Paragraph(
        "サッカーの90分は『ずっとプレーしている』わけではない ―― スローイン、ゴールキック、"
        "フリーキック、コーナー、負傷などで頻繁に止まる。本分析はCL決勝のイベントデータから"
        "<b>ボールインプレー（実効プレー）時間</b>を推定し、ゲームの<b>継続性</b>とそれを削る"
        "<b>停止要因</b>を分解する。", BODY))
    P(Paragraph("主な発見：", BODY))
    P(Paragraph(
        f"● <b>実効プレーは試合の約6割：</b>CL決勝の平均ボールインプレーは <b>{res['avg_bip_min']:.0f}分</b>"
        f"（実効率 {res['avg_eff_pct']:.0f}%）。残りはデッドタイム（再開待ち）。", BULLET))
    P(Paragraph(
        f"● <b>停止の最大要因はフリーキックとスローイン：</b>1試合平均でフリーキック {dt['フリーキック']}分、"
        f"スローイン {dt['スローイン']}分、ゴールキック {dt['ゴールキック']}分が『死んだ時間』。"
        "ファウルとタッチライン処理が継続性を最も削る。", BULLET))
    P(Paragraph(
        f"● <b>年ごとの明確な傾向は弱い：</b>実効プレー率の年次トレンドは {res['trend_slope_per_yr']:+.2f}%/年"
        f"（p={res['trend_p']}）で、決勝という舞台に限れば試合ごとのばらつきが大きい。", BULLET))
    P(Paragraph(
        "● <b>延長戦は総プレー時間を押し上げる：</b>延長に入った決勝はインプレー時間も長い"
        "（総時間が増えるため）―― 実効『率』とは区別して読む必要がある。", BULLET))
    P(Spacer(1, 6))
    P(Paragraph("1. 試合ごとのボールインプレー時間", H2))
    P(img(os.path.join(FIG, "fig1_bip.png"), 168))
    P(Paragraph("図1：緑=インプレー、灰=デッドタイム(推定)。括弧内=実効率。延長戦は総時間が長い。", CAP))
    P(Paragraph(
        "同じ『決勝』でも実効プレー時間には差がある。テンポの速い試合ほどインプレーが長く、"
        "停止の多い試合ほど短い。観客が『実際に見ているサッカー』の量を可視化する指標だ。", BODY))
    P(Paragraph("2. ゲーム継続性の推移", H2))
    P(img(os.path.join(FIG, "fig2_trend.png"), 165))
    P(Paragraph("図2：決勝の年 vs 実効プレー率。回帰線と傾向（有意でない）。", CAP))

    P(PageBreak())
    P(Paragraph("3. 何が試合を止めるか（停止要因）", H2))
    P(img(os.path.join(FIG, "fig3_stoppages.png"), 165))
    P(Paragraph("図3：再開タイプ別の平均デッドタイム/試合。フリーキック・スローインが最大。", CAP))
    P(Paragraph(
        "継続性を削る主因はファウル（フリーキック）とスローイン。ルール議論（例：時間管理の厳格化、"
        "実効時間制の導入案）で狙うべきターゲットが、この分解から見えてくる。", BODY))
    P(Paragraph("4. 結論と用途", H2))
    P(Paragraph(
        "● <b>『90分』の実態を測る：</b>実効プレー時間は、競技の魅力・テンポ・ルール設計を"
        "論じるための客観的な土台になる。", BULLET))
    P(Paragraph(
        "● <b>用途：</b>ルール改正（実効時間制など）の効果測定、リーグ/大会間のテンポ比較、"
        "放送・ファン体験の設計に応用できる。", BULLET))
    P(Spacer(1, 4))
    P(Paragraph("限界とデータ出典", H2))
    P(Paragraph(
        "● <b>重要：</b>デッドタイムはイベント間の『再開までの間隔』からの<b>推定</b>で、"
        "ボールが出た正確な瞬間は記録されない。短い停止やアドバンテージ中の中断は捉えきれず、"
        "インプレー時間を<b>やや過大評価</b>し得る（本推定の実効率60%台は文献の55%前後よりやや高め）。"
        "対象はCL決勝のみ（緊張度が高く一般試合と異なる）で15試合と少数。<br/>"
        "● データ：StatsBomb Open Data（CL finals, event timestamps + play_pattern）。"
        "生成：01_fetch → 02_analyze → 03_report。", SMALL))
    doc.build(st); return out


def main():
    with open(os.path.join(DATA, "results_bip.json"), encoding="utf-8") as f:
        res = json.load(f)
    sans, serif = register_pdf_fonts()
    print("PDF:", build(res, sans, serif))


if __name__ == "__main__":
    main()
