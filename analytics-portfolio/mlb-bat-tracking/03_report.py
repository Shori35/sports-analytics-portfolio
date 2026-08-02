# -*- coding: utf-8 -*-
"""
03_report.py — Japanese PDF for the MLB 2026 bat-tracking analysis.
Reads data/results_bat.json + fig/*.png, writes report/mlb_bat_tracking_report.pdf.
"""
import os, json
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
FIG = os.path.join(HERE, "fig")
REPORT = os.path.join(HERE, "report")
os.makedirs(REPORT, exist_ok=True)

NAVY = "#1f3b57"; RED = "#c0453b"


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
                pdfmetrics.registerFont(TTFont(fam + "-Bold", bold[0], subfontIndex=bold[1]))
                bn = fam + "-Bold"
            registerFontFamily(fam, normal=fam, bold=bn, italic=fam, boldItalic=bn)
            return True
        except Exception as e:
            print(f"[font] {fam} failed: {e}")
            return False

    F = r"C:\Windows\Fonts"
    s = reg("JPSans", (rf"{F}\YuGothM.ttc", 0), (rf"{F}\YuGothB.ttc", 0)) or \
        reg("JPSans", (rf"{F}\meiryo.ttc", 0), (rf"{F}\meiryob.ttc", 0))
    r_ = reg("JPSerif", (rf"{F}\yumin.ttf", 0), (rf"{F}\yumindb.ttf", 0)) or \
        reg("JPSerif", (rf"{F}\msmincho.ttc", 0), None)
    if s and r_:
        return "JPSans", "JPSerif"
    if s:
        return "JPSans", "JPSans"
    pdfmetrics.registerFont(UnicodeCIDFont("HeiseiKakuGo-W5"))
    pdfmetrics.registerFont(UnicodeCIDFont("HeiseiMin-W3"))
    return "HeiseiKakuGo-W5", "HeiseiMin-W3"


def leaders_table(res, sans):
    from reportlab.platypus import Table, TableStyle
    from reportlab.lib import colors
    header = ["最速バットスピード", "mph", "バレル%", "ブラスト率 上位", "blast%"]
    rows = [header]
    tb = res["top_bat_speed"]; bl = res["top_blast"]
    for i in range(7):
        a = tb[i]; b = bl[i]
        rows.append([a["short"], f"{a['avg_bat_speed']:.1f}", f"{a['brl_percent']:.1f}",
                     b["short"], f"{b['blast_per_swing']*100:.0f}%"])
    t = Table(rows, colWidths=[130, 50, 60, 130, 60], repeatRows=1)
    t.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, -1), sans), ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(NAVY)),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ALIGN", (1, 0), (2, -1), "CENTER"), ("ALIGN", (4, 0), (4, -1), "CENTER"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#eef2f6"), colors.white]),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cccccc")),
        ("LINEAFTER", (2, 0), (2, -1), 1, colors.HexColor("#999999")),
        ("TOPPADDING", (0, 0), (-1, -1), 3.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
    ]))
    return t


def build_pdf(res, sans, serif):
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import mm
    from reportlab.lib import colors
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Image,
                                    PageBreak, HRFlowable)

    out = os.path.join(REPORT, "mlb_bat_tracking_report.pdf")
    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=17 * mm, rightMargin=17 * mm,
                            topMargin=15 * mm, bottomMargin=15 * mm,
                            title="MLB 2026 Bat Tracking", author="Utku Özdemir")
    H1 = ParagraphStyle("H1", fontName=sans, fontSize=16.5, leading=21, textColor=colors.HexColor(NAVY), spaceAfter=4)
    H2 = ParagraphStyle("H2", fontName=sans, fontSize=13, leading=18, textColor=colors.HexColor(NAVY), spaceBefore=8, spaceAfter=5)
    SUB = ParagraphStyle("SUB", fontName=serif, fontSize=10.5, leading=15, textColor=colors.HexColor("#444444"))
    BODY = ParagraphStyle("BODY", fontName=serif, fontSize=10.2, leading=16.3, wordWrap="CJK", spaceAfter=6, alignment=4)
    BULLET = ParagraphStyle("BULLET", fontName=serif, fontSize=10.2, leading=15.8, wordWrap="CJK", leftIndent=12, spaceAfter=3)
    SMALL = ParagraphStyle("SMALL", fontName=serif, fontSize=8.5, leading=12.3, wordWrap="CJK", textColor=colors.HexColor("#666666"))
    CAP = ParagraphStyle("CAP", fontName=serif, fontSize=8.5, leading=12, textColor=colors.HexColor("#666666"), alignment=1, spaceBefore=2, spaceAfter=8)

    def img(path, width_mm, max_h_mm=225):
        ir = Image(str(path)); iw, ih = ir.drawWidth, ir.drawHeight
        w = width_mm * mm; h = ih * (w / iw)
        if h > max_h_mm * mm:
            h = max_h_mm * mm; w = iw * (h / ih)
        ir.drawWidth, ir.drawHeight = w, h
        return ir

    C = res["corr"]
    story = []
    P = story.append

    # ---- PAGE 1 ----
    P(Paragraph("MLB 2026 バットトラッキング分析 — 速く振ることは正義か？", H1))
    P(Paragraph("Statcast最新データ（2024年〜）で読み解く「スイング速度 → パワー → コンタクト」のトレードオフ", H2))
    P(Paragraph(f"データ：Baseball Savant / Statcast（2026シーズン途中、{res['n']}打者、100スイング以上）"
                " &nbsp;|&nbsp; 作成：Utku Özdemir", SUB))
    P(HRFlowable(width="100%", thickness=1, color=colors.HexColor(NAVY), spaceBefore=6, spaceAfter=9))
    P(Paragraph("概要（エグゼクティブ・サマリー）", H2))
    P(Paragraph(
        "MLBは2024年から<b>バットトラッキング</b>（スイング速度・スイング長など）を公開した。"
        "本稿は2026シーズン（途中）の全打者を対象に、<b>「速く振ること」が本当に得点生産に"
        "つながるのか</b>を検証する。結論：速さはパワーを生むが空振りも増やす——"
        "<b>鍵は『速く、かつ芯で捉える』こと</b>。", BODY))
    P(Paragraph("主な発見：", BODY))
    P(Paragraph(
        f"● <b>速さ → パワー（本物）：</b>平均バットスピードとバレル%の相関は "
        f"<b>r = {C['batspeed_barrel']['r']:.2f}</b>。速く振るほど長打質の当たりが増える。", BULLET))
    P(Paragraph(
        f"● <b>速さ → 空振り（代償）：</b>バットスピードと空振り率の相関は "
        f"<b>r = {C['batspeed_whiff']['r']:.2f}</b>。速いスイングはコンタクトを犠牲にする。", BULLET))
    P(Paragraph(
        f"● <b>だから生の速さは生産性を弱くしか予測しない：</b>"
        f"バットスピード↔xwOBA は <b>r = {C['batspeed_woba']['r']:.2f}</b> どまり。", BULLET))
    P(Paragraph(
        f"● <b>核心：『ブラスト率』（速く＋芯で捉えた最良のスイング）がxwOBAを最も予測</b>"
        f"（<b>r = {C['blast_woba']['r']:.2f}</b>）。生の速さの約2倍の説明力。"
        "「どれだけ速く振るか」ではなく「速さを芯で当てられるか」が本質。", BULLET))
    P(Paragraph(
        f"● <b>体現する選手：</b>アルバレス、ソト、大谷、ウッドらが『速さ×精度』の"
        "エリート（右上）。最速はカミネロ／スタントン。", BULLET))
    P(Spacer(1, 5))
    P(Paragraph("表1：リーダーボード（最速バットスピード ／ ブラスト率）", H2))
    P(leaders_table(res, sans))

    # ---- PAGE 2 : speed->power, speed->whiff ----
    P(PageBreak())
    P(Paragraph("1. 速く振る → パワー？", H2))
    P(img(os.path.join(FIG, "fig1_speed_power.png"), 145))
    P(Paragraph(f"図1：平均バットスピード × バレル%。r = {C['batspeed_barrel']['r']:.2f}（強い正の相関）。", CAP))
    P(Paragraph(
        "バットスピードが速いほどバレル（長打になりやすい理想的な打球）の割合が高い。"
        "パワーの土台としてスイング速度が効いていることが明確に分かる。", BODY))
    P(Paragraph("2. 速く振る → 空振り？（コンタクトの代償）", H2))
    P(img(os.path.join(FIG, "fig2_speed_whiff.png"), 145))
    P(Paragraph(f"図2：平均バットスピード × 空振り率。r = {C['batspeed_whiff']['r']:.2f}。", CAP))
    P(Paragraph(
        "一方で、速いスイングは空振りも増やす。スイングが長く・強くなるほどコンタクトが"
        "難しくなる、という<b>トレードオフ</b>が存在する（スイング長↔空振り "
        f"r = {C['swinglen_whiff']['r']:.2f}）。", BODY))

    # ---- PAGE 3 : quadrant + leaders ----
    P(PageBreak())
    P(Paragraph("3. 速さ × 精度：エリートはどこにいるか", H2))
    P(img(os.path.join(FIG, "fig3_quadrant.png"), 160))
    P(Paragraph("図3：横軸バットスピード × 縦軸スクエアアップ率、色＝xwOBA。"
                "右上（速く・芯で捉える）に最良の打者が集まる。", CAP))
    P(Paragraph(
        "全体では『速く振るほど芯を捉えにくい』負の傾向があるが、"
        "アルバレス・ソト・大谷・ウッドらは<b>高速スイングを維持しながら芯で捉える</b>"
        "希少な存在で、高いxwOBA（明るい色）を記録している。", BODY))
    P(Paragraph("4. リーダー：生の速さ vs 最良のスイング", H2))
    P(img(os.path.join(FIG, "fig4_leaders.png"), 172))
    P(Paragraph("図4：（左）最速バットスピード、（右）ブラスト率（速く＋芯で捉えたスイングの割合）。", CAP))

    # ---- PAGE 4 : predictors + conclusion ----
    P(PageBreak())
    P(Paragraph("5. 何が生産性を予測するか", H2))
    P(img(os.path.join(FIG, "fig5_predictors.png"), 165))
    P(Paragraph("図5：xwOBAとの相関。生バットスピード vs スクエアアップ率 vs ブラスト率。", CAP))
    P(Paragraph(
        f"生のバットスピード（r={C['batspeed_woba']['r']:.2f}）や芯で捉える率単体"
        f"（r={C['squaredup_woba']['r']:.2f}）よりも、"
        f"両者を掛け合わせた<b>ブラスト率（r={C['blast_woba']['r']:.2f}）</b>が"
        "生産性を圧倒的に強く予測する。<b>速さは芯に当ててこそ意味を持つ</b>。", BODY))
    P(Paragraph("6. 結論", H2))
    P(Paragraph(
        "● スイング速度はパワー（バレル）を生むが、空振りという代償を伴う諸刃の剣。", BULLET))
    P(Paragraph(
        "● 生産性（xwOBA）を決めるのは『生の速さ』ではなく<b>『速さ×精度＝ブラスト』</b>。"
        "評価・育成では raw なバットスピードの数字に飛びつかないことが重要。", BULLET))
    P(Paragraph(
        "● <b>実務的示唆：</b>スカウティング／育成では、バットスピードを上げつつ"
        "スクエアアップ（芯で捉える技術）を落とさない選手を評価する。"
        "速いだけの選手は空振りリスク、遅く当てるだけの選手は上限が低い。", BULLET))
    P(Spacer(1, 4))
    P(Paragraph("限界とデータ出典", H2))
    P(Paragraph(
        "● 相関であり因果ではない。バットスピードは球種・カウント・打者の狙いにも依存する。"
        "2026年は<b>シーズン途中</b>のため標本は確定値ではない（100スイング以上に限定）。<br/>"
        "● バレル%・xwOBAはStatcastの打球ベース指標。フリースイング以外の要素"
        "（選球眼・走力等）は本分析の対象外。<br/>"
        "● データ：Baseball Savant バットトラッキング リーダーボード ＋ pybaseball"
        "（statcast_batter_expected_stats / exitvelo_barrels）、2026。<br/>"
        "● 生成コード：01_fetch_data.py → 02_analyze.py → 03_report.py。保存CSVから再現可能。", SMALL))

    doc.build(story)
    return out


def main():
    with open(os.path.join(DATA, "results_bat.json"), encoding="utf-8") as f:
        res = json.load(f)
    sans, serif = register_pdf_fonts()
    print("PDF:", build_pdf(res, sans, serif))


if __name__ == "__main__":
    main()
