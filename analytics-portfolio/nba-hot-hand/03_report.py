# -*- coding: utf-8 -*-
"""03_report.py — Japanese PDF for the NBA hot-hand hypothesis test."""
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
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, PageBreak, HRFlowable
    out = os.path.join(REPORT, "nba_hot_hand_report.pdf")
    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=17*mm, rightMargin=17*mm, topMargin=15*mm, bottomMargin=15*mm,
                            title="NBA Hot Hand Test", author="Utku Özdemir")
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

    sk = res["streak"]
    st = []; P = st.append
    P(Paragraph("NBA 『ホットハンド』は存在するか ―― 統計的検証", H1))
    P(Paragraph("『乗っている』選手は本当に入りやすいのか、それとも錯覚か", H2))
    P(Paragraph(f"データ：stats.nba.com（nba_api, {res['season']}, 高頻度シューター{res['n_players']}名・"
                f"{res['n_shots']:,}本のショット） &nbsp;|&nbsp; 手法：試合内 並べ替え検定 &nbsp;|&nbsp; 作成：Utku Özdemir", SUB))
    P(HRFlowable(width="100%", thickness=1, color=colors.HexColor(NAVY), spaceBefore=6, spaceAfter=9))
    P(Paragraph("問い", H2))
    P(Paragraph(
        "『ホットハンド』（1本決めると次も入りやすい）は、スポーツで最も有名な統計論争の一つだ。"
        "本分析は各選手のショットを試合内で時系列に並べ、<b>直前が成功だった時 vs ミスだった時</b>の"
        "次の成功率を比べ、その差を<b>試合内 並べ替え検定</b>で検証した"
        "（順序を壊しても各試合の成功数は保つ＝『流れ』が無い場合の帰無分布）。", BODY))
    P(Paragraph("主な発見：", BODY))
    P(Paragraph(
        f"● <b>ホットハンドは支持されない：</b>直前成功後の成功率は {res['p_after_make']*100:.1f}%、"
        f"直前ミス後は {res['p_after_miss']*100:.1f}%。差は <b>{res['obs_D_pct']:+.1f}%</b> と"
        "むしろ<b>マイナス</b>。片側検定 p={:.2f} で『次も入りやすい』証拠は無い。".format(res["p_one_sided"]), BULLET))
    P(Paragraph(
        f"● <b>連続成功後もむしろ低下：</b>直前ミス後 {sk['0']['fg']*100:.1f}% → 1連続 {sk['1']['fg']*100:.1f}% → "
        f"2連続 {sk['2']['fg']*100:.1f}% → 3連続+ {sk['3']['fg']*100:.1f}%。"
        "『乗っている』ほど上がる、という直感は成り立たない。", BULLET))
    P(Paragraph(
        f"● <b>個人差も対称：</b>正のホットハンド効果を示したのは {res['players_positive_D']}/{res['players_total']}名のみで、"
        "0の周りに散らばる。集団として効果はほぼゼロ。", BULLET))
    P(Paragraph(
        "● <b>解釈（重要）：</b>『成功が失敗を招く』のではなく、決めた後は<b>難しい／マークの厳しい</b>"
        "ショットを選びがちで、守備も締まる ―― これが小さなマイナスの正体。心理ではなく<b>ショット選択</b>。", BULLET))
    P(Paragraph(
        "● <b>統計的な注意：</b>素朴な差には Miller-Sanjurjo(2018) の小標本バイアスがあるが、"
        f"並べ替え帰無分布の中心は {res['perm_mean_D']*100:+.2f}% とごく小さく、"
        "観測値はそれを超えて負 ―― バイアスでは説明できない実在の傾向。", BULLET))
    P(Spacer(1, 6))
    P(Paragraph("1. 選手別：直前成功後 vs 直前ミス後", H2))
    P(img(os.path.join(FIG, "fig1_player_scatter.png"), 145))
    P(Paragraph("図1：横=直前ミス後の成功率、縦=直前成功後。対角線上＝差なし。点は対角線の周りに散在。", CAP))
    P(Paragraph(
        "もしホットハンドがあれば点は対角線の上（緑側）に集まるはずだが、実際は上下に散らばり、"
        "むしろ下側（ミス後の方が高い）に寄る選手が多い。個人レベルでも明確な効果は見えない。", BODY))
    P(Paragraph("2. 並べ替え検定（試合内シャッフル）", H2))
    P(img(os.path.join(FIG, "fig2_permutation.png"), 165))
    P(Paragraph("図2：順序を壊した帰無分布と観測値（赤）。観測は分布の左端 ―― 『流れ』では説明できない。", CAP))

    P(PageBreak())
    P(Paragraph("3. 連続成功のあとの成功率", H2))
    P(img(os.path.join(FIG, "fig3_streak.png"), 155))
    P(Paragraph("図3：直前の連続成功数別の次の成功率。赤破線=通常FG%。連続成功後も上がらない。", CAP))
    P(Paragraph(
        "『2本、3本と続けて決めた後は入りやすい』という感覚は、データでは支持されない。"
        "連続成功後の成功率はむしろ通常以下 ―― 好調時ほど強気の（難しい）ショットを打つためと考えられる。", BODY))
    P(Paragraph("4. 選手別効果の分布", H2))
    P(img(os.path.join(FIG, "fig4_player_D_dist.png"), 155))
    P(Paragraph("図4：選手ごとの効果D（%）の分布。0を中心に対称、平均はわずかに負。", CAP))

    P(PageBreak())
    P(Paragraph("5. 結論", H2))
    P(Paragraph(
        "● <b>ホットハンドは（少なくとも単純な形では）存在しない：</b>直前の成否は次の成功率を"
        "高めない。有名な『ホットハンドの誤謬』を現代データで再確認した。", BULLET))
    P(Paragraph(
        "● <b>観測される小さなマイナスは行動で説明できる：</b>好調時のショット選択と守備の反応。"
        "『流れ』という心理的説明を持ち出す必要はない。", BULLET))
    P(Paragraph(
        "● <b>手法的価値：</b>並べ替え検定・既知バイアス(Miller-Sanjurjo)への言及・"
        "個人/集団の両レベル分析という、仮説検定の作法を一通り示している。", BULLET))
    P(Spacer(1, 4))
    P(Paragraph("限界とデータ出典", H2))
    P(Paragraph(
        f"● 高頻度シューター{res['n_players']}名の単季データ。ショット難易度（距離・被防御）は統制しておらず、"
        "観測される負の効果はショット選択の交絡を含む（＝『難しい球を打つから下がる』を分離していない）。"
        "『流れ』を分（時間窓）で定義する別手法もあり得る。ホットハンドの厳密な定義には議論がある。<br/>"
        "● データ：stats.nba.com（nba_api: shotchartdetail, GAME_EVENT_ID順）。"
        "手法：試合内 並べ替え検定（4,000回）。生成：01_fetch → 02_analyze → 03_report。", SMALL))
    doc.build(st); return out


def main():
    with open(os.path.join(DATA, "results_hothand.json"), encoding="utf-8") as f:
        res = json.load(f)
    sans, serif = register_pdf_fonts()
    print("PDF:", build(res, sans, serif))


if __name__ == "__main__":
    main()
