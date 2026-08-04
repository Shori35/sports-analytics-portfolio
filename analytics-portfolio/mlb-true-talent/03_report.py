# -*- coding: utf-8 -*-
"""03_report.py — Japanese PDF for the empirical-Bayes true-talent analysis."""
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
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, PageBreak, HRFlowable, Table, TableStyle
    out = os.path.join(REPORT, "mlb_true_talent_report.pdf")
    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=17*mm, rightMargin=17*mm, topMargin=15*mm, bottomMargin=15*mm,
                            title="MLB True-Talent (Empirical Bayes)", author="Utku Özdemir")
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

    def last(n): return str(n).split(" ")[-1]

    def tt_table():
        header = ["#", "選手", "打数", "生打率", "真の実力", "90%区間"]
        rows = [header]
        for i, r in enumerate(res["true_talent_top"][:8], 1):
            rows.append([str(i), last(r["player"]), str(int(r["AB"])), f"{r['avg']:.3f}",
                         f"{r['shrunk']:.3f}", f"{r['ci_lo']:.3f}–{r['ci_hi']:.3f}"])
        t = Table(rows, colWidths=[22, 120, 54, 62, 66, 96], repeatRows=1)
        t.setStyle(TableStyle([
            ("FONTNAME", (0, 0), (-1, -1), sans), ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(NAVY)), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("ALIGN", (2, 0), (-1, -1), "CENTER"), ("ALIGN", (0, 0), (0, -1), "CENTER"), ("ALIGN", (1, 0), (1, -1), "LEFT"),
            ("BACKGROUND", (0, 1), (-1, 1), colors.HexColor("#d7e0ec")),
            ("ROWBACKGROUNDS", (0, 2), (-1, -1), [colors.white, colors.HexColor("#f2f2f2")]),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#ccc")),
            ("TOPPADDING", (0, 0), (-1, -1), 3.2), ("BOTTOMPADDING", (0, 0), (-1, -1), 3.2)]))
        return t

    tt = res["true_talent_top"]
    st = []; P = st.append
    P(Paragraph("MLB 『真の実力』打率 ―― 経験ベイズ（縮小推定）", H1))
    P(Paragraph("小標本の .400 は本物か？ サンプル数に応じて平均へ引き寄せる", H2))
    P(Paragraph(f"データ：MLB Stats API（{res['season']}, {res['n']}打者の安打/打数） &nbsp;|&nbsp; "
                "手法：Beta-二項の経験ベイズ &nbsp;|&nbsp; 作成：Utku Özdemir", SUB))
    P(HRFlowable(width="100%", thickness=1, color=colors.HexColor(NAVY), spaceBefore=6, spaceAfter=9))
    P(Paragraph("問い", H2))
    P(Paragraph(
        "10打数4安打（.400）と500打数150安打（.300）―― どちらが『本当に上手い』のか？"
        "少ない打数の極端な打率はほとんど<b>ノイズ</b>だ。<b>経験ベイズ（縮小推定）</b>は、"
        "各打者の打率をリーグ分布（事前分布）へ、<b>サンプル数に応じた強さ</b>で引き寄せ、"
        "『真の実力』を推定する ―― 少打数ほど大きく、多打数ほどわずかに。", BODY))
    P(Paragraph("主な発見：", BODY))
    P(Paragraph(
        f"● <b>事前分布：</b>リーグ打率分布に Beta(α={res['alpha']:.0f}, β={res['beta']:.0f}) を当てはめ"
        f"（平均 {res['prior_mean']:.3f}）。縮小の『強さ』は約 <b>{res['K_ab']:.0f}打数分</b> ―― "
        "打数がこれに満たないうちは、データより事前が優勢。", BULLET))
    P(Paragraph(
        f"● <b>真の実力トップ：</b>{last(tt[0]['player'])}（推定 {tt[0]['shrunk']:.3f}）、"
        f"{last(tt[1]['player'])}（{tt[1]['shrunk']:.3f}）。多打数の裏付けがあり、信用区間も高位で安定。", BULLET))
    P(Paragraph(
        "● <b>小標本の錯覚：</b>15〜99打数の .400超や .050以下は、推定では大きく平均へ補正される。"
        "『開幕好調/不振』の多くは実力でなく偶然 ―― これを定量化できる。", BULLET))
    P(Paragraph(
        "● <b>不確実性の明示：</b>各推定に90%信用区間を付与。打数が少ないほど区間は広く、"
        "『分からなさ』を正直に示す ―― 点推定だけの順位表より誠実。", BULLET))
    P(Spacer(1, 5))
    P(Paragraph("表：真の実力 打率 上位8（AB≥100）", H2))
    P(tt_table())
    P(Paragraph("真の実力＝縮小後の推定打率、生打率＝H/AB。90%区間＝Beta事後分布の信用区間。", SMALL))

    P(PageBreak())
    P(Paragraph("1. 縮小の効果（ファネル）", H2))
    P(img(os.path.join(FIG, "fig1_funnel.png"), 170))
    P(Paragraph("図1：打数(対数) vs 打率。灰=生、紺=縮小後。少打数ほど平均へ強く引き寄せられる。", CAP))
    P(Paragraph(
        "生の打率は少打数で極端に散る（.000〜.667）が、縮小後は打数に応じて妥当な範囲へ収束する。"
        "打数が増えるほどデータが事前を上書きし、縮小後も実力差が広がって見える ―― これが核心。", BODY))
    P(Paragraph("2. 小標本の錯覚（生 → 真の実力）", H2))
    P(img(os.path.join(FIG, "fig2_illusions.png"), 165))
    P(Paragraph("図2：少打数の極端打率が推定でどこへ動くか。灰=生、紺=推定、矢印=縮小の向き。", CAP))

    P(PageBreak())
    P(Paragraph("3. 『真の実力』リーダーボード（信用区間つき）", H2))
    P(img(os.path.join(FIG, "fig3_true_talent.png"), 168))
    P(Paragraph("図3：AB≥100の縮小推定＋90%信用区間（●）と生打率（✕）。区間が実力の不確実性。", CAP))
    P(Paragraph("4. 事前分布の当てはめ", H2))
    P(img(os.path.join(FIG, "fig4_prior.png"), 160))
    P(Paragraph("図4：規定打者の打率分布とBeta当てはめ。この形が縮小の『引き寄せ先』。", CAP))
    P(Paragraph("5. 結論と用途", H2))
    P(Paragraph(
        "● <b>サンプル数を尊重する：</b>同じ打率でも打数で信頼度が違う。縮小推定は"
        "『どれだけ信じてよいか』を打数に応じて自動調整する。", BULLET))
    P(Paragraph(
        "● <b>用途：</b>開幕/小標本の過大評価の回避、若手・控えの真の実力見積もり、"
        "順位表の『まぐれ』検出 ―― スカウティング/補強の意思決定に直結。", BULLET))
    P(Spacer(1, 4))
    P(Paragraph("限界とデータ出典", H2))
    P(Paragraph(
        "● 打率は打者能力の一部にすぎない（出塁・長打は別）。事前分布は当季規定打者から推定（全体でなく）。"
        "打者ごとの真の分布は同一と仮定（プール）―― 極端な打者タイプでは緩い近似。単季。<br/>"
        "● データ：MLB Stats API（stats: season hitting, playerPool=All）。手法：Beta-二項 経験ベイズ"
        "（scipy）。生成：01_fetch → 02_analyze → 03_report。", SMALL))
    doc.build(st); return out


def main():
    with open(os.path.join(DATA, "results_tt.json"), encoding="utf-8") as f:
        res = json.load(f)
    sans, serif = register_pdf_fonts()
    print("PDF:", build(res, sans, serif))


if __name__ == "__main__":
    main()
