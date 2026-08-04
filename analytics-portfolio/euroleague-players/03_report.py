# -*- coding: utf-8 -*-
"""03_report.py — Japanese PDF for the EuroLeague 2024-25 player-value analysis."""
import os, json
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data")
FIG = os.path.join(HERE, "fig"); REPORT = os.path.join(HERE, "report"); os.makedirs(REPORT, exist_ok=True)
NAVY = "#1d4e89"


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
    out = os.path.join(REPORT, "euroleague_players_report.pdf")
    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=17*mm, rightMargin=17*mm, topMargin=15*mm, bottomMargin=15*mm,
                            title="EuroLeague 2024-25 Player Value", author="Utku Özdemir")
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

    def sn(n):
        p = str(n).split(", ")
        return f"{p[1][0]}. {p[0].title()}" if len(p) == 2 else str(n).title()
    tp = res["top_pir"]; tr = res["turkish_top"]
    st = []; P = st.append
    P(Paragraph("EuroLeague 2024-25 選手価値分析 ―― PIRで測る", H1))
    P(Paragraph("総合貢献(PIR)・時間あたり効率・得点量×効率で選手を評価", H2))
    P(Paragraph(f"データ：EuroLeague公式API（euroleague_api, {res['n']}選手 ≥15試合・≥15分） &nbsp;|&nbsp; 作成：Utku Özdemir", SUB))
    P(HRFlowable(width="100%", thickness=1, color=colors.HexColor(NAVY), spaceBefore=6, spaceAfter=9))
    P(Paragraph("概要", H2))
    P(Paragraph(
        "EuroLeagueの公式総合指標<b>PIR（Performance Index Rating）</b>は、得点・リバウンド・アシスト等の"
        "貢献から失敗（ミス・被ブロック等）を引いた総合値だ。本分析はPIRで選手を評価し、"
        "<b>時間あたり効率（PIR/40分）</b>と<b>得点量×効率(TS%)</b>の視点を加え、"
        "トルコ勢（フェネルバフチェ・エフェス）の主力を位置づける。", BODY))
    P(Paragraph("主な発見：", BODY))
    P(Paragraph(
        f"● <b>リーグ最高のPIR：</b>{sn(tp[0]['name'])}（{tp[0]['team']}, PIR {tp[0]['pir']:.1f}）。"
        f"{sn(tp[1]['name'])}・{sn(tp[2]['name'])}が続く ―― リーグを代表するスター。", BULLET))
    P(Paragraph(
        f"● <b>トルコ勢の主力：</b>{sn(tr[0]['name'])}（{tr[0]['team']}, PIR {tr[0]['pir']:.1f}）が最上位。"
        f"{sn(tr[1]['name'])}らが牽引 ―― 両チームの上位進出を個人でも裏づける。", BULLET))
    P(Paragraph(
        "● <b>時間あたり効率：</b>PIR/40分で見ると、出場時間が短くても高効率の選手が浮かぶ。"
        "起用拡大の候補（伸びしろ）を見つける視点。", BULLET))
    P(Paragraph(
        "● <b>量と効率の両立：</b>得点/40分とTS%の散布図で、『撃って決める』真のスコアラーと、"
        "効率型の役割選手を切り分けられる。", BULLET))
    P(Spacer(1, 6))
    P(Paragraph("1. PIR リーダー", H2))
    P(img(os.path.join(FIG, "fig1_pir.png"), 165))
    P(Paragraph("図1：PIR/試合 上位15（赤=トルコ勢, 括弧内=出場時間）。", CAP))
    P(Paragraph(
        "PIRは総合力の便利な要約。ただし出場時間に依存するため、次の『時間あたり』指標と併読すると"
        "役割の違い（主力 vs 効率型ロール）が見えてくる。", BODY))
    P(Paragraph("2. 時間あたり効率（PIR/40分）", H2))
    P(img(os.path.join(FIG, "fig2_pir40.png"), 165))
    P(Paragraph("図2：PIR/40分 上位15。出場時間で正規化した効率。", CAP))

    P(PageBreak())
    P(Paragraph("3. 得点量 × 効率", H2))
    P(img(os.path.join(FIG, "fig3_volume_eff.png"), 170))
    P(Paragraph("図3：横=得点/40分、縦=TS%。円=PIR、赤=トルコ勢。右上＝多く得点し効率も高いエース。", CAP))
    P(Paragraph(
        "右上の選手は『量と効率の両立』ができる希少な得点源。左上は効率型（少ない試投で高効率）、"
        "右下は量は多いが効率に課題。補強では、チームに欠けるタイプを狙うのが定石。", BODY))
    P(Paragraph("4. 結論", H2))
    P(Paragraph(
        "● <b>PIRは出発点：</b>総合力を1指標で掴めるが、時間あたり効率・得点効率と併せて"
        "初めて役割と価値が立体的に見える。", BULLET))
    P(Paragraph(
        "● <b>トルコ勢の芯：</b>フェネルバフチェ/エフェスは複数の高PIR選手を擁し、"
        "チーム成績（別レポートの効率分析）と整合する。", BULLET))
    P(Spacer(1, 4))
    P(Paragraph("限界とデータ出典", H2))
    P(Paragraph(
        "● PIRは出来高の総合値で、守備の質やオフボール貢献を完全には反映しない。TS%等はper-game由来。"
        "≥15試合・≥15分に限定。レギュラーシーズン、単季。<br/>"
        "● データ：EuroLeague公式API（euroleague_api: player_stats traditional/advanced）。"
        "生成：01_fetch → 02_analyze → 03_report。", SMALL))
    doc.build(st); return out


def main():
    with open(os.path.join(DATA, "results_elp.json"), encoding="utf-8") as f:
        res = json.load(f)
    sans, serif = register_pdf_fonts()
    print("PDF:", build(res, sans, serif))


if __name__ == "__main__":
    main()
