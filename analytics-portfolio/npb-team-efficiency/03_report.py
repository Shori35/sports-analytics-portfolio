# -*- coding: utf-8 -*-
"""03_report.py — Japanese PDF for the NPB 2024 team efficiency & Pythagorean analysis."""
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
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, HRFlowable, PageBreak
    out = os.path.join(REPORT, "npb_team_efficiency_report.pdf")
    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=17*mm, rightMargin=17*mm, topMargin=15*mm, bottomMargin=15*mm,
                            title="NPB 2024 Team Efficiency", author="Utku Özdemir")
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

    lu = res["luckiest"]; un = res["unluckiest"]; br = res["best_rundiff"]
    st = []; P = st.append
    P(Paragraph("NPB 2024 球団効率分析 ―― 実力と運（ピタゴラス）", H1))
    P(Paragraph("得失点から見た12球団の地力と、順位に潜む運", H2))
    P(Paragraph("データ：npb.jp 公式（2024, セ・パ12球団 打撃＋投球） &nbsp;|&nbsp; 作成：Utku Özdemir", SUB))
    P(HRFlowable(width="100%", thickness=1, color=colors.HexColor(NAVY), spaceBefore=6, spaceAfter=9))
    P(Paragraph("概要", H2))
    P(Paragraph(
        "プロ野球の勝敗も<b>得失点差</b>でほぼ決まる。ビル・ジェームズの<b>ピタゴラス期待勝率</b>で"
        "『あるべき勝率』を推定し、実際の順位との差＝<b>運</b>を測る。MLB版と同じ枠組みをNPBに適用した。", BODY))
    P(Paragraph("主な発見：", BODY))
    P(Paragraph(
        f"● <b>得失点が勝利をほぼ決める：</b>得失点差と勝利の相関 r={res['corr_rundiff_wins']}、"
        f"ピタゴラス平均誤差 {res['pyth_mae']:.1f}勝 ―― 地力＝得失点で説明できる。", BULLET))
    P(Paragraph(
        f"● <b>圧倒的な地力：</b>得失点差トップは {br[0]['team']}（{br[0]['run_diff']:+d}, {br[0]['W']}勝）。"
        "投打とも他を圧倒したシーズン。", BULLET))
    P(Paragraph(
        f"● <b>最も幸運：</b>{lu[0]['team']}（{lu[0]['league'][0]}, 実{int(lu[0]['W'])}勝 vs 期待{lu[0]['exp_W']:.0f}, "
        f"{lu[0]['luck_W']:+.1f}）。接戦を勝ち切り、得失点以上の順位を得た。", BULLET))
    P(Paragraph(
        f"● <b>最も不運：</b>{un[-1]['team']}（{un[-1]['luck_W']:+.1f}）。得失点ほど勝てず、反発余地あり。", BULLET))
    P(Spacer(1, 6))
    P(Paragraph("1. 実際 vs 期待勝率", H2))
    P(img(os.path.join(FIG, "fig1_pyth.png"), 155))
    P(Paragraph("図1：横=ピタゴラス期待勝率、縦=実際の勝率。対角線より上=幸運。赤=セ/青=パ。", CAP))
    P(Paragraph(
        "多くの球団は対角線近くに並び、得失点で順位がよく説明される。大きく外れた球団だけが"
        "『運』の球団で、その乖離は翌季に縮む傾向がある（平均回帰）。", BODY))
    P(Paragraph("2. 幸運 vs 不運のランキング", H2))
    P(img(os.path.join(FIG, "fig2_luck.png"), 155))
    P(Paragraph("図2：運（実勝−期待勝）。緑=得失点以上に勝った、赤=不運。", CAP))

    P(PageBreak())
    P(Paragraph("3. 攻守の効率", H2))
    P(img(os.path.join(FIG, "fig3_off_def.png"), 155))
    P(Paragraph("図3：得点/試合 × 失点/試合（円=勝利数）。右上ほど強い。", CAP))
    P(Paragraph(
        "得点力と失点抑止の両面で球団を位置づけると、強豪は右上（攻守とも優秀）に集まる。"
        "片方だけ優れた球団は順位が伸び悩みやすい。", BODY))
    P(Paragraph("4. 結論", H2))
    P(Paragraph(
        "● <b>順位表の裏を読む：</b>ピタゴラスは『本当の地力』を示す。順位が地力より上/下の球団は、"
        "翌季に反動が起きやすい。", BULLET))
    P(Paragraph(
        "● <b>手法の汎用性：</b>MLBと同じ枠組みでNPBを評価でき、リーグ横断の比較が可能。", BULLET))
    P(Spacer(1, 4))
    P(Paragraph("限界とデータ出典", H2))
    P(Paragraph(
        "● ピタゴラス指数kは近似（環境依存）。引き分けがある（勝率=勝/(勝+負)で扱った）。単季。"
        "『運』はブルペン運用等の再現性ある要素も一部含む。<br/>"
        "● データ：npb.jp 公式スタッツ（チーム打撃 tmb・投球 tmp, 2024）。"
        "生成：01_fetch → 02_analyze → 03_report。", SMALL))
    doc.build(st); return out


def main():
    with open(os.path.join(DATA, "results_npb.json"), encoding="utf-8") as f:
        res = json.load(f)
    sans, serif = register_pdf_fonts()
    print("PDF:", build(res, sans, serif))


if __name__ == "__main__":
    main()
