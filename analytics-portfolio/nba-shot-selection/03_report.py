# -*- coding: utf-8 -*-
"""03_report.py — Japanese PDF for the NBA shot-selection / 3-point-revolution analysis."""
import os, json
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data"); FIG = os.path.join(HERE, "fig")
REPORT = os.path.join(HERE, "report"); os.makedirs(REPORT, exist_ok=True)
NAVY = "#1f3b57"; ORANGE = "#e07a3f"


def register_pdf_fonts():
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.pdfbase.pdfmetrics import registerFontFamily
    from reportlab.pdfbase.cidfonts import UnicodeCIDFont

    def reg(fam, regular, bold):
        if not os.path.exists(regular[0]):
            return False
        try:
            pdfmetrics.registerFont(TTFont(fam, regular[0], subfontIndex=regular[1]))
            bn = fam
            if bold and os.path.exists(bold[0]):
                pdfmetrics.registerFont(TTFont(fam + "-Bold", bold[0], subfontIndex=bold[1])); bn = fam + "-Bold"
            registerFontFamily(fam, normal=fam, bold=bn, italic=fam, boldItalic=bn); return True
        except Exception:
            return False
    F = r"C:\Windows\Fonts"
    s = reg("JPSans", (rf"{F}\YuGothM.ttc", 0), (rf"{F}\YuGothB.ttc", 0)) or reg("JPSans", (rf"{F}\meiryo.ttc", 0), (rf"{F}\meiryob.ttc", 0))
    r_ = reg("JPSerif", (rf"{F}\yumin.ttf", 0), (rf"{F}\yumindb.ttf", 0)) or reg("JPSerif", (rf"{F}\msmincho.ttc", 0), None)
    if s and r_:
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
    out = os.path.join(REPORT, "nba_shot_selection_report.pdf")
    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=17*mm, rightMargin=17*mm, topMargin=15*mm, bottomMargin=15*mm,
                            title="NBA Shot Selection & the 3-Point Revolution", author="Utku Özdemir")
    H1 = ParagraphStyle("H1", fontName=sans, fontSize=16.5, leading=21, textColor=colors.HexColor(NAVY), spaceAfter=4)
    H2 = ParagraphStyle("H2", fontName=sans, fontSize=13, leading=18, textColor=colors.HexColor(NAVY), spaceBefore=8, spaceAfter=5)
    SUB = ParagraphStyle("SUB", fontName=serif, fontSize=10.5, leading=15, textColor=colors.HexColor("#444"))
    BODY = ParagraphStyle("BODY", fontName=serif, fontSize=10.2, leading=16.3, wordWrap="CJK", spaceAfter=6, alignment=4)
    BULLET = ParagraphStyle("B", fontName=serif, fontSize=10.2, leading=15.8, wordWrap="CJK", leftIndent=12, spaceAfter=3)
    SMALL = ParagraphStyle("S", fontName=serif, fontSize=8.5, leading=12.3, wordWrap="CJK", textColor=colors.HexColor("#666"))
    CAP = ParagraphStyle("C", fontName=serif, fontSize=8.5, leading=12, textColor=colors.HexColor("#666"), alignment=1, spaceBefore=2, spaceAfter=8)

    def img(p, wmm, hmm=225):
        ir = Image(str(p)); iw, ih = ir.drawWidth, ir.drawHeight
        w = wmm*mm; h = ih*(w/iw)
        if h > hmm*mm:
            h = hmm*mm; w = iw*(h/ih)
        ir.drawWidth, ir.drawHeight = w, h; return ir

    lm = res["league_mix"]; cm = res["corr_more_ortg"]
    st = []; P = st.append
    P(Paragraph("NBA シュート・セレクション ―― 3ポイント革命は勝ったのか", H1))
    P(Paragraph("リーグのシュート構成の変化（2013-14 → 2025-26）と、シュート選択は今も効率に効くのか", H2))
    P(Paragraph("データ：stats.nba.com（nba_api、By Zone、全30チーム） &nbsp;|&nbsp; 作成：Utku Özdemir", SUB))
    P(HRFlowable(width="100%", thickness=1, color=colors.HexColor(NAVY), spaceBefore=6, spaceAfter=9))
    P(Paragraph("概要（エグゼクティブ・サマリー）", H2))
    P(Paragraph(
        "NBAの『3ポイント革命』を、リーグのシュート構成の変化と、チーム横断の"
        "『シュート選択 vs 効率』の関係から検証する。", BODY))
    P(Paragraph("主な発見：", BODY))
    P(Paragraph(
        f"● <b>ミッドレンジの崩壊：</b>ミッドの割合は <b>{res['mid_rate_then']:.0f}% → {res['mid_rate_now']:.0f}%</b> に激減、"
        f"3ポイントは <b>{res['three_rate_then']:.0f}% → {res['three_rate_now']:.0f}%</b> に急増。"
        "『ロング2をやめてリム＋3へ』という革命が完了した。", BULLET))
    P(Paragraph(
        f"● <b>だが選択はもう差別化要因ではない：</b>2025-26では『リム＋3の割合』と"
        f"オフェンス効率（ORtg）の相関は <b>r = {cm['r']:.2f}（ほぼゼロ）</b>。"
        "全チームが採用した今、シュート選択は“標準装備”であり、差は<b>実行力（決定力・"
        "スペーシング・タレント）</b>から生まれる。", BULLET))
    P(Paragraph(
        "● <b>逆説：</b>デンバー（ヨキッチ）やヒューストン（シェングン）は"
        "リム＋3比率がむしろ低い（ミッド/ペイント多め）のにORtg上位。"
        "<b>一流のショットメーカーは“旧式”のショット選択でも勝てる</b>。", BULLET))
    P(Spacer(1, 6))
    P(Paragraph("1. 3ポイント革命：リーグのシュート構成の変化", H2))
    P(img(os.path.join(FIG, "fig1_league_shift.png"), 172))
    P(Paragraph("図1：全FGAに占めるゾーン別割合、2013-14 vs 2025-26。", CAP))

    P(PageBreak())
    P(Paragraph("2. シュート選択は効率に効くか？", H2))
    P(img(os.path.join(FIG, "fig2_more_ortg.png"), 165))
    P(Paragraph(f"図2：チームの『リム＋3割合』× ORtg。r = {cm['r']:.2f}。回帰線はほぼ水平。", CAP))
    P(Paragraph(
        "リム＋3を多く撃つチームが、必ずしも効率が高いわけではない。"
        "右上（多撃＋高効率）も左上（少なめ＋高効率＝デンバー/ヒューストン）も存在し、"
        "選択そのものより<b>誰が撃つか</b>が効率を決めている。", BODY))
    P(Paragraph("3. 最も/最も少なく『リム＋3』を撃つチーム", H2))
    P(img(os.path.join(FIG, "fig3_moreyball_rank.png"), 150))
    P(Paragraph("図3：リム＋3割合の上位・下位。オレンジ＝中央値以上。", CAP))

    P(PageBreak())
    P(Paragraph("4. ミッドレンジ依存 vs 効率", H2))
    P(img(os.path.join(FIG, "fig4_mid_ortg.png"), 160))
    P(Paragraph(f"図4：ミッドレンジ割合 × ORtg。r = {res['corr_mid_ortg']['r']:.2f}。"
                "ミッドが多い＝非効率、とは言い切れない。", CAP))
    P(Paragraph("5. 結論", H2))
    P(Paragraph(
        "● 革命は<b>完了</b>：ロング2は絶滅寸前（10%）、攻撃はリム＋3中心に再編された。", BULLET))
    P(Paragraph(
        "● しかし全員が最適化した結果、<b>シュート選択は効率の説明力を失った</b>"
        f"（r≈{cm['r']:.2f}）。次の競争軸は選択ではなく<b>実行（ショットメイキング／設計）</b>。", BULLET))
    P(Paragraph(
        "● 示唆：チーム評価では『どこから撃つか』だけでなく、"
        "『その選手たちがそのショットをどれだけ決めるか』を重視すべき。"
        "（→レイカーズ シュート・プロファイル、シェングン分析と接続）。", BULLET))
    P(Spacer(1, 4))
    P(Paragraph("限界とデータ出典", H2))
    P(Paragraph(
        "● 2013-14と2025-26の2断面比較（連続トレンドではない）。ORtgは多要因の結果で、"
        "相関は記述的・単一シーズン。ゾーン割合はFGAベース（FT除く）。<br/>"
        "● データ：stats.nba.com（nba_api, leaguedashteamshotlocations By Zone; "
        "leaguedashteamstats Advanced）。生成：01_fetch → 02_analyze → 03_report。", SMALL))
    doc.build(st); return out


def main():
    with open(os.path.join(DATA, "results_shotsel.json"), encoding="utf-8") as f:
        res = json.load(f)
    sans, serif = register_pdf_fonts()
    print("PDF:", build(res, sans, serif))


if __name__ == "__main__":
    main()
