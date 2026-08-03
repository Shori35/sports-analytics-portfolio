# -*- coding: utf-8 -*-
"""03_report.py — Japanese PDF for the NBA 5-man lineup optimization analysis."""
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
    out = os.path.join(REPORT, "nba_lineups_report.pdf")
    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=17*mm, rightMargin=17*mm, topMargin=15*mm, bottomMargin=15*mm,
                            title="NBA Lineup Optimization", author="Utku Özdemir")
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

    def tbl(rows, title_color, cols_extra):
        header = ["5人ユニット", "T", "分", "Net"] if not cols_extra else ["5人ユニット", "T", "分", "Off", "Def", "Net"]
        data = [header]
        for r in rows:
            base = [r["lineup"], r["TEAM_ABBREVIATION"], str(int(r["MIN"]))]
            if cols_extra:
                base += [f"{r['OFF_RATING']:.1f}", f"{r['DEF_RATING']:.1f}", f"{r['NET_RATING']:+.1f}"]
            else:
                base += [f"{r['NET_RATING']:+.1f}"]
            data.append(base)
        cw = [196, 34, 40, 44, 44, 48] if cols_extra else [244, 40, 46, 54]
        t = Table(data, colWidths=cw, repeatRows=1)
        t.setStyle(TableStyle([
            ("FONTNAME", (0, 0), (-1, -1), sans), ("FONTSIZE", (0, 0), (-1, -1), 8.4),
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(title_color)), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("ALIGN", (1, 0), (-1, -1), "CENTER"), ("ALIGN", (0, 0), (0, -1), "LEFT"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#eef2f6")]),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#ccc")),
            ("TOPPADDING", (0, 0), (-1, -1), 2.4), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.4)]))
        return t

    b = res["best"]; g = res["underused_gems"]; o = res["overused"]
    st = []; P = st.append
    P(Paragraph("NBA 5人ユニット最適化 ―― どの5人が勝っているか", H1))
    P(Paragraph("ネットレーティングで最良/最悪ユニット、そして『使われ方』を検証（2024-25）", H2))
    P(Paragraph(f"データ：stats.nba.com（nba_api, 5人ラインナップ Advanced） &nbsp;|&nbsp; "
                f"対象：≥{res['min_minutes']}分の{res['n_lineups']}組 &nbsp;|&nbsp; 作成：Utku Özdemir", SUB))
    P(HRFlowable(width="100%", thickness=1, color=colors.HexColor(NAVY), spaceBefore=6, spaceAfter=9))
    P(Paragraph("概要", H2))
    P(Paragraph(
        "バスケの成否は『どの5人を同時に置くか』で大きく変わる。本分析は各5人ユニットの"
        "<b>ネットレーティング</b>（100possあたり得失点差）で最良/最悪を特定し、さらに"
        "『良いユニットに十分な時間を与えているか』という<b>最適化</b>の視点で検証した。", BODY))
    P(Paragraph("主な発見：", BODY))
    P(Paragraph(
        f"● <b>最強ユニット：</b>{b[0]['lineup']}（{b[0]['TEAM_ABBREVIATION']}, Net {b[0]['NET_RATING']:+.1f}）。"
        "100possあたりで相手を大きく上回る。", BULLET))
    P(Paragraph(
        f"● <b>埋もれた好ユニット（少用×好成績）：</b>{g[0]['lineup']}（{g[0]['TEAM_ABBREVIATION']}, "
        f"{int(g[0]['MIN'])}分, Net {g[0]['NET_RATING']:+.1f}）ら ―― もっと使えば伸びしろがあるかも。", BULLET))
    P(Paragraph(
        f"● <b>使い過ぎ（多用×不振）：</b>{o[0]['lineup']}（{o[0]['TEAM_ABBREVIATION']}, "
        f"{int(o[0]['MIN'])}分, Net {o[0]['NET_RATING']:+.1f}）は大きくマイナスなのに多く起用。改善余地。", BULLET))
    P(Paragraph(
        "● <b>攻守のバランス：</b>最強ユニットは攻守とも平均以上。オフェンスだけ/ディフェンスだけの"
        "偏りがあるユニットは、対戦相手次第で機能しなくなる。", BULLET))
    P(Spacer(1, 5))
    P(Paragraph("表1：最良ユニット トップ8", H2))
    P(tbl(b, "#2a9d8f", True))
    P(Spacer(1, 4))
    P(Paragraph("表2：埋もれた好ユニット（少用×好成績）", H2))
    P(tbl(g, "#c8a415", False))

    P(PageBreak())
    P(Paragraph("1. 最良 & 最悪の5人ユニット", H2))
    P(img(os.path.join(FIG, "fig1_best_worst.png"), 160))
    P(Paragraph("図1：ネットレーティング（緑=プラス/赤=マイナス、括弧内=出場時間）。", CAP))
    P(Paragraph(
        "上位ユニットは100possあたり+20超で相手を圧倒する一方、下位は大きくマイナス。"
        "ユニット単位の成績は、個人スタッツでは見えない『組み合わせの相性』を映す。", BODY))
    P(Paragraph("2. 使用時間 vs 質（最適化の視点）", H2))
    P(img(os.path.join(FIG, "fig2_minutes_vs_net.png"), 170))
    P(Paragraph("図2：横=出場時間、縦=ネットレーティング。左上=埋もれた好ユニット、右下=使い過ぎ。", CAP))

    P(PageBreak())
    P(Paragraph("3. ユニットの攻守バランス", H2))
    P(img(os.path.join(FIG, "fig3_off_def.png"), 150))
    P(Paragraph("図3：各ユニットのOff×Defレーティング（色=Net, 大きさ=時間）。右上ほど攻守優秀。", CAP))
    P(Paragraph(
        "攻守どちらかに偏るユニットは平均近辺に散らばり、両立するユニットだけが右上（高Net）に集まる。"
        "『どの5人を組ませ、どの局面で使うか』の設計が勝敗を分ける。", BODY))
    P(Paragraph("4. 結論と用途", H2))
    P(Paragraph(
        "● <b>ユニットで見る：</b>個人の良し悪しだけでなく『5人の相性』が成績を左右する。", BULLET))
    P(Paragraph(
        "● <b>最適化＝時間配分：</b>好ユニットに時間を、不振ユニットから時間を移すだけで"
        "改善余地がある（ローテーション設計の意思決定材料）。", BULLET))
    P(Spacer(1, 4))
    P(Paragraph("限界とデータ出典", H2))
    P(Paragraph(
        f"● 少サンプル（≥{res['min_minutes']}分でも数百poss）ではネットレーティングの分散が大きく、"
        "相手の質・試合状況（ガベージタイム等）を統制していない。『埋もれた好ユニット』が少用なのは"
        "怪我・マッチアップ都合の場合もあり、単純に『使え』とは言えない。単季。<br/>"
        "● データ：stats.nba.com（nba_api: leaguedashlineups, group_quantity=5, Advanced）。"
        "生成：01_fetch → 02_analyze → 03_report。", SMALL))
    doc.build(st); return out


def main():
    with open(os.path.join(DATA, "results_lineups.json"), encoding="utf-8") as f:
        res = json.load(f)
    sans, serif = register_pdf_fonts()
    print("PDF:", build(res, sans, serif))


if __name__ == "__main__":
    main()
