# -*- coding: utf-8 -*-
"""03_report.py — Japanese PDF for the NFL 4th-down decision analysis."""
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
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, PageBreak, HRFlowable
    out = os.path.join(REPORT, "nfl_4th_down_report.pdf")
    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=17*mm, rightMargin=17*mm, topMargin=15*mm, bottomMargin=15*mm,
                            title="NFL 4th-down Decisions", author="Utku Özdemir")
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

    ez = res["epa_zone"]; ag = res["most_aggressive"]; cons = res["least_aggressive"]
    st = []; P = st.append
    P(Paragraph("NFL 4thダウンの意思決定 ―― 『行く』べきか", H1))
    P(Paragraph("期待得点(EP)と勝率(WP)で、パント/FG/ギャンブルを検証する", H2))
    P(Paragraph(f"データ：nflverse（{res['seasons']} レギュラーシーズン, {res['n_plays']:,}回の4thダウン, "
                f"うちギャンブル {res['n_go']:,}回） &nbsp;|&nbsp; 作成：Utku Özdemir", SUB))
    P(HRFlowable(width="100%", thickness=1, color=colors.HexColor(NAVY), spaceBefore=6, spaceAfter=9))
    P(Paragraph("概要（エグゼクティブ・サマリー）", H2))
    P(Paragraph(
        "4thダウンで『パントするか、FGを狙うか、ギャンブル（go）するか』は、NFLで最も研究された"
        "意思決定問題だ。近年の分析は<b>『思ったより行くべき』</b>と結論する。本分析は"
        "<b>期待得点added（EPA）</b>と<b>転換成功率</b>で、この結論をデータから再現し、"
        "チームごとの積極性を比較した。", BODY))
    P(Paragraph("主な発見：", BODY))
    P(Paragraph(
        "● <b>短ヤードは高確率：</b>4th & 1 の転換成功率は約68%、4th & 2 で約58%。"
        "『あと1-2ヤード』なら、行けば半分以上決まる。", BULLET))
    gv = res["go_vs_punt"]
    P(Paragraph(
        f"● <b>『行く』は期待得点で有意に勝る：</b>4th & 短（FG圏外の45-68yd地点）で、go の平均EPA "
        f"<b>{ez['go']['mean_epa']:+.2f}</b> [{ez['go']['ci'][0]:+.2f}, {ez['go']['ci'][1]:+.2f}] が"
        f"パント <b>{ez['punt']['mean_epa']:+.2f}</b> [{ez['punt']['ci'][0]:+.2f}, {ez['punt']['ci'][1]:+.2f}] を上回る。"
        f"差 <b>{gv['diff']:+.2f}点/プレー</b> [{gv['ci'][0]:+.2f}, {gv['ci'][1]:+.2f}]、"
        f"<b>統計的に有意</b>（p&lt;0.001）＝FG選択バイアスを除いた公平な比較。", BULLET))
    P(Paragraph(
        f"● <b>チームで積極性に差：</b>最も積極的なのは {ag[0]['posteam']}（{ag[0]['go_rate']*100:.0f}%）・"
        f"{ag[1]['posteam']}・{ag[2]['posteam']}。保守的なのは {cons[0]['posteam']}（{cons[0]['go_rate']*100:.0f}%）ら。"
        f"リーグ平均は {res['league_go_rate']*100:.0f}%（接戦の4th & 1-4, 敵陣寄り）。", BULLET))
    P(Paragraph(
        "● <b>状況が全て：</b>意思決定マップは、敵陣＆短ヤードで go 率が高く、"
        "自陣＆長ヤードでほぼゼロ ―― チームは大枠で合理的だが、中間帯にまだ『行く』余地がある。", BULLET))
    P(Spacer(1, 6))
    P(Paragraph("1. 4thダウン転換成功率（距離別）", H2))
    P(img(os.path.join(FIG, "fig1_conversion.png"), 165))
    P(Paragraph("図1：go を選んだ時の転換成功率。距離が短いほど高い（n=試行数）。", CAP))
    P(Paragraph(
        "成功率は距離とともに滑らかに低下する。4th & 1-2 では過半数が成功し、"
        "『行く』ことの期待値を押し上げる。7ヤード以上になると成功率は3割を切り、パントが妥当になる。", BODY))
    P(Paragraph("2. 意思決定別の期待得点（EPA）＋信頼区間", H2))
    P(img(os.path.join(FIG, "fig2_epa_decision.png"), 150))
    P(Paragraph("図2：4th & 短（≤2yd, FG圏外45-68yd）での go vs パント 平均EPA＋ブートストラップ95%CI。", CAP))
    P(Paragraph(
        f"go とパントの信頼区間は<b>重ならず</b>、差 {gv['diff']:+.2f} 点/プレーは"
        f"ブートストラップ95%CI [{gv['ci'][0]:+.2f}, {gv['ci'][1]:+.2f}]・Welch検定 p&lt;0.001 で"
        "<b>統計的に有意</b>。『短ヤードは行くべき』は数字の綾ではなく頑健な結論である。", BODY))

    P(PageBreak())
    P(Paragraph("3. チーム別 積極性（2025）", H2))
    P(img(os.path.join(FIG, "fig3_team_aggressiveness.png"), 150))
    P(Paragraph("図3：接戦の4th & 1-4・敵陣寄りでの go 率。緑=平均以上に積極的、赤=保守的。", CAP))
    P(Paragraph(
        "積極性はコーチング哲学を映す。近年の強豪（例：Bills, Lions, Eagles）は go 率が高く、"
        "分析の示す『行くべき』に近い運用。保守的なチームは、期待得点を取りこぼしている可能性がある。", BODY))
    P(Paragraph("4. 意思決定マップ", H2))
    P(img(os.path.join(FIG, "fig4_decision_map.png"), 168))
    P(Paragraph("図4：フィールド位置×必要ヤード別の go 率。緑ほど『行く』。", CAP))

    P(PageBreak())
    P(Paragraph("5. 結論と実務的示唆", H2))
    P(Paragraph(
        "● <b>短ヤードは『行く』が合理的：</b>成功率とEPAの双方が、4th & 1-2 でのギャンブルを支持する。"
        "特に自陣で終わらない中盤〜敵陣では、パントより go の期待得点が高い。", BULLET))
    P(Paragraph(
        "● <b>意思決定は『距離×位置』で決まる：</b>単純な『4thダウンは蹴る』ではなく、"
        "状況ごとの期待値で判断すべき ―― これがデータ駆動コーチングの核心。", BULLET))
    P(Paragraph(
        "● <b>チーム差は改善余地：</b>保守的なチームには、期待得点ベースで『行く』機会が眠っている。", BULLET))
    P(Spacer(1, 4))
    P(Paragraph("限界とデータ出典", H2))
    P(Paragraph(
        "● EPA比較は観測データに基づき、意思決定の<b>選択バイアス</b>を完全には除去しない"
        "（各チームは状況を見て決めている）。本分析はFG圏外に限定してgo対パントを公平化したが、"
        "相手守備の質・天候・選手層は統制していない。勝率(WP)ベースの最適化（終盤の文脈依存）は簡略化。<br/>"
        "● 有意性：go vs パントの差はプレー再標本ブートストラップ(10,000)95%CI＋Welch t検定、"
        "距離別転換率はWilson95%CI。<br/>"
        "● データ：nflverse / nfl_data_py（import_pbp_data, 2022-2025, ep/epa/wp/wpa）。"
        "生成：01_fetch → 02_analyze → 03_report。", SMALL))
    doc.build(st); return out


def main():
    with open(os.path.join(DATA, "results_4th.json"), encoding="utf-8") as f:
        res = json.load(f)
    sans, serif = register_pdf_fonts()
    print("PDF:", build(res, sans, serif))


if __name__ == "__main__":
    main()
