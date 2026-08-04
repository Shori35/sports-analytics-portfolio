# -*- coding: utf-8 -*-
"""03_report.py — Japanese PDF for the B.League 2025-26 league-wide efficiency analysis."""
import os, json
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data")
FIG = os.path.join(HERE, "fig"); REPORT = os.path.join(HERE, "report"); os.makedirs(REPORT, exist_ok=True)
NAVY = "#1d4e89"; KYO = "#6a1b9a"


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
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, HRFlowable, PageBreak
    out = os.path.join(REPORT, "bleague_efficiency_report.pdf")
    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=17*mm, rightMargin=17*mm, topMargin=15*mm, bottomMargin=15*mm,
                            title="B.League 2025-26 Efficiency", author="Utku Özdemir")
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

    top = res["top"]; kyo = res["kyoto"][0] if res["kyoto"] else None
    st = []; P = st.append
    P(Paragraph("B.League 2025-26 リーグ全体 効率分析", H1))
    P(Paragraph("全26チームの攻守効率マップ ―― 京都ハンナリーズを添えて", H2))
    P(Paragraph(f"データ：RealGM（日本Bリーグ, league 105, {res['n']}チーム, in-appブラウザで取得） &nbsp;|&nbsp; 作成：Utku Özdemir", SUB))
    P(HRFlowable(width="100%", thickness=1, color=colors.HexColor(NAVY), spaceBefore=6, spaceAfter=9))
    P(Paragraph("概要", H2))
    P(Paragraph(
        "Bリーグ全26チームを<b>100possあたりの得失点（効率）</b>で評価する。"
        "オフェンス効率(ORtg)・ディフェンス効率(DRtg)・ネット効率(eDiff)で地力を測り、"
        "『何が良いオフェンスを作るか』をシュート効率(TS%)で分解。"
        "（別レポートで深掘りした<b>京都ハンナリーズ</b>をリーグ内に位置づける。）", BODY))
    P(Paragraph("主な発見：", BODY))
    P(Paragraph(
        f"● <b>リーグ最強：</b>{top[0]['Team']}（eDiff {top[0]['eDiff']:+.1f}）、"
        f"{top[1]['Team']}（{top[1]['eDiff']:+.1f}）。攻守とも上位で他を圧倒。", BULLET))
    P(Paragraph(
        f"● <b>シュート効率がオフェンスを決める：</b>TS%とORtgの相関は <b>r={res['corr_ts_ortg']}</b> ―― "
        "得点力の大部分は『効率よく決めること』で説明できる。", BULLET))
    if kyo:
        P(Paragraph(
            f"● <b>京都ハンナリーズの位置：</b>ORtg {kyo['ORtg']:.1f}・DRtg {kyo['DRtg']:.1f}・"
            f"eDiff {kyo['eDiff']:+.1f}（下位）。TS% {kyo['TS%']:.3f}・TOV% {kyo['TOV%']:.1f} ―― "
            "得点効率とターンオーバーに課題（深掘り分析と整合）。", BULLET))
    P(Paragraph(
        "● <b>効率で見る順位：</b>ネット効率のランキングは、勝敗の背後にある地力の序列を示す。", BULLET))
    P(Spacer(1, 6))
    P(Paragraph("1. 攻守効率マップ", H2))
    P(img(os.path.join(FIG, "fig1_map.png"), 168))
    P(Paragraph("図1：横=ORtg、縦=DRtg（上が良い）。緑=プラス効率/赤=マイナス、紫=京都。右上ほど強い。", CAP))
    P(Paragraph(
        "右上に位置するチームが攻守で優れた強豪。京都は左下寄り（攻守とも平均以下）で、"
        "リーグ内での立ち位置が一目で分かる。", BODY))
    P(Paragraph("2. ネット効率ランキング", H2))
    P(img(os.path.join(FIG, "fig2_ranking.png"), 150))
    P(Paragraph("図2：eDiff（ORtg−DRtg）順位。紫=京都。", CAP))

    P(PageBreak())
    P(Paragraph("3. シュート効率がオフェンスを決める", H2))
    P(img(os.path.join(FIG, "fig3_ts_ortg.png"), 165))
    P(Paragraph("図3：TS% × ORtg。強い相関＝『効率よく決める』ことが得点力の核心。", CAP))
    P(Paragraph(
        "オフェンス効率はシュート効率(TS%)とほぼ線形に連動する。京都はTS%が低位で、"
        "オフェンス改善の第一歩が『シュートの質/決定率』であることを示す。", BODY))
    P(Paragraph("4. 結論", H2))
    P(Paragraph(
        "● <b>効率で地力を測る：</b>ORtg/DRtg/eDiffは、勝敗の背後にあるチーム力を要約する。", BULLET))
    P(Paragraph(
        "● <b>改善の指針：</b>オフェンスはまずTS%（シュート効率）、京都のように弱い場合は"
        "ターンオーバー削減とシュート選択が鍵。", BULLET))
    P(Spacer(1, 4))
    P(Paragraph("限界とデータ出典", H2))
    P(Paragraph(
        "● RealGMの集計値（ORtg/DRtg/Poss推定を含む）に依拠。シーズン途中（2025-26）の可能性があり、"
        "サンプルは確定値でない。相手の質・日程は未統制。<br/>"
        "● データ：RealGM（Japanese B.League, league 105, team/opponent/advanced）。"
        "RealGMはスクリプト遮断のため in-app ブラウザで取得（Kyotoモジュール由来）。"
        "生成：01_fetch → 02_analyze → 03_report。", SMALL))
    doc.build(st); return out


def main():
    with open(os.path.join(DATA, "results_bl.json"), encoding="utf-8") as f:
        res = json.load(f)
    sans, serif = register_pdf_fonts()
    print("PDF:", build(res, sans, serif))


if __name__ == "__main__":
    main()
