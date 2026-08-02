# -*- coding: utf-8 -*-
"""
17_report_assist.py — Japanese PDF for the Galatasaray goal-creation / assist network.
Reads data/results_network.json + fig/net_*.png, writes report/galatasaray_assist_network_report.pdf.
"""
import os, json
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
FIG = os.path.join(HERE, "fig")
REPORT = os.path.join(HERE, "report")
os.makedirs(REPORT, exist_ok=True)

DRED = "#7A1128"; GOLD = "#C8890B"; TEAL = "#2a9d8f"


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


SHORT = {"Barış Alper Yılmaz": "B. A. Yılmaz", "Victor Osimhen": "Osimhen",
         "Mauro Icardi": "Icardi", "Leroy Sané": "Sané", "Yunus Akgün": "Y. Akgün",
         "Gabriel Sara": "Sara", "Lucas Torreira": "Torreira", "Eren Elmalı": "Elmalı",
         "İlkay Gündoğan": "Gündoğan", "Davinson Sánchez": "D. Sánchez",
         "Wilfried Singo": "Singo", "Mario Lemina": "Lemina", "Roland Sallai": "Sallai",
         "Noa Lang": "Lang", "Sacha Boey": "Boey", "Kaan Ayhan": "K. Ayhan",
         "Renato Nhaga": "Nhaga"}
def sh(n): return SHORT.get(n, str(n).split()[-1])


def creators_table(res, sans):
    from reportlab.platypus import Table, TableStyle
    from reportlab.lib import colors
    sc = dict(res["top_scorers"]); asg = dict(res["top_assisters"])
    players = sorted(set(list(sc) + list(asg)), key=lambda p: -(sc.get(p, 0) + asg.get(p, 0)))[:8]
    header = ["選手", "得点", "アシスト", "関与 (G+A)"]
    rows = [header]
    for p in players:
        g, a = sc.get(p, 0), asg.get(p, 0)
        rows.append([sh(p), str(g), str(a), str(g + a)])
    t = Table(rows, colWidths=[150, 70, 80, 90], repeatRows=1)
    t.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, -1), sans), ("FONTSIZE", (0, 0), (-1, -1), 9.5),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(DRED)),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ALIGN", (1, 0), (-1, -1), "CENTER"), ("ALIGN", (0, 0), (0, -1), "LEFT"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#faf3e0"), colors.white]),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cccccc")),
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

    out = os.path.join(REPORT, "galatasaray_assist_network_report.pdf")
    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=17 * mm, rightMargin=17 * mm,
                            topMargin=15 * mm, bottomMargin=15 * mm,
                            title="Galatasaray Assist Network 2025-26", author="Utku Özdemir")
    H1 = ParagraphStyle("H1", fontName=sans, fontSize=16.5, leading=21,
                        textColor=colors.HexColor(DRED), spaceAfter=4)
    H2 = ParagraphStyle("H2", fontName=sans, fontSize=13, leading=18,
                        textColor=colors.HexColor(DRED), spaceBefore=8, spaceAfter=5)
    SUB = ParagraphStyle("SUB", fontName=serif, fontSize=10.5, leading=15,
                         textColor=colors.HexColor("#444444"))
    BODY = ParagraphStyle("BODY", fontName=serif, fontSize=10.2, leading=16.3,
                          wordWrap="CJK", spaceAfter=6, alignment=4)
    BULLET = ParagraphStyle("BULLET", fontName=serif, fontSize=10.2, leading=15.8,
                            wordWrap="CJK", leftIndent=12, spaceAfter=3)
    SMALL = ParagraphStyle("SMALL", fontName=serif, fontSize=8.5, leading=12.3,
                           wordWrap="CJK", textColor=colors.HexColor("#666666"))
    CAP = ParagraphStyle("CAP", fontName=serif, fontSize=8.5, leading=12,
                         textColor=colors.HexColor("#666666"), alignment=1, spaceBefore=2, spaceAfter=8)

    def img(path, width_mm, max_h_mm=225):
        ir = Image(str(path)); iw, ih = ir.drawWidth, ir.drawHeight
        w = width_mm * mm; h = ih * (w / iw)
        if h > max_h_mm * mm:
            h = max_h_mm * mm; w = iw * (h / ih)
        ir.drawWidth, ir.drawHeight = w, h
        return ir

    ng, na = res["n_goals"], res["assisted"]
    top_s = [(sh(p), c) for p, c in res["top_scorers"]]
    top_a = [(sh(p), c) for p, c in res["top_assisters"]]
    story = []
    P = story.append

    # ---- PAGE 1 ----
    P(Paragraph("ガラタサライ 得点創出ネットワーク — 2025-26", H1))
    P(Paragraph("誰が誰に託すのか：アシスト網、創出役とフィニッシャー、最強コンビ", H2))
    P(Paragraph("データ：FBref ゴールログ（スュペル・リグ＋チャンピオンズリーグ） &nbsp;|&nbsp; "
                "作成：Utku Özdemir", SUB))
    P(HRFlowable(width="100%", thickness=1, color=colors.HexColor(DRED), spaceBefore=6, spaceAfter=9))
    P(Paragraph("概要（エグゼクティブ・サマリー）", H2))
    P(Paragraph(
        f"ガラタサライの2大会 全{ng}得点（オウンゴール除く）を、"
        "<b>「アシスト→得点者」のネットワーク</b>として分析する。"
        f"得点の <b>{res['assisted_pct']*100:.0f}%（{na}/{ng}）がアシスト付き</b>で、"
        "個人技より<b>連携で崩す</b>チームであることが分かる。", BODY))
    P(Paragraph("主な発見：", BODY))
    P(Paragraph(
        f"● <b>創出の中心はバルシュ・アルペル・ユルマズ</b>：{top_a[0][1]}アシストで"
        f"チーム最多、しかも{dict(top_s).get('B. A. Yılmaz',0)}得点も挙げる"
        "<b>二刀流（クリエイター兼フィニッシャー）</b>。", BULLET))
    P(Paragraph(
        f"● <b>フィニッシュはオシムヘンとイカルディに集中</b>："
        f"オシムヘン{dict(top_s).get('Osimhen',0)}点・イカルディ{dict(top_s).get('Icardi',0)}点。"
        "特にイカルディは典型的な『点取り屋』（創出はほぼ無し）。", BULLET))
    P(Paragraph(
        "● <b>ユヌス・アクギュンがハブ</b>：得点・アシストともに上位で、"
        "多くの選手を繋ぐ結節点。創出が特定選手に偏らず<b>複数の供給源</b>を持つ。", BULLET))
    P(Paragraph(
        f"● <b>最強コンビ</b>：{res['top_duos'][0][0][0]}→{res['top_duos'][0][0][1]}、"
        f"サネ→オシムヘン、ユヌス→オシムヘン（各{res['top_duos'][0][1]}得点）が代表的な連携。", BULLET))
    P(Spacer(1, 5))
    P(Paragraph("表1：得点関与ランキング（得点＋アシスト、上位8名）", H2))
    P(creators_table(res, sans))

    # ---- PAGE 2 : network ----
    P(PageBreak())
    P(Paragraph("1. 得点創出ネットワーク", H2))
    P(img(os.path.join(FIG, "net_fig1_network.png"), 178))
    P(Paragraph("図1：アシスト→得点者の有向ネットワーク（関与2以上）。"
                "金＝フィニッシャー型／緑＝クリエイター型、丸＝関与量、矢印＝連携得点数。", CAP))
    P(Paragraph(
        "オシムヘン（大きな金）に多方向から矢印が集まる一方、"
        "バルシュ・アルペルとユヌス（緑寄り）は<b>供給源</b>として多数の矢印を発している。"
        "攻撃が『創出は分散、フィニッシュは集中』という構造であることが視覚的に分かる。", BODY))

    # ---- PAGE 3 : create vs finish + duos ----
    P(PageBreak())
    P(Paragraph("2. 創出役 vs フィニッシャー", H2))
    P(img(os.path.join(FIG, "net_fig2_create_finish.png"), 150))
    P(Paragraph("図2：横軸アシスト（創出）× 縦軸得点（フィニッシュ）。対角線より上＝得点型、下＝創出型。", CAP))
    P(Paragraph(
        "オシムヘン・イカルディは左上（純フィニッシャー）、"
        "バルシュ・アルペルは右下寄り（創出＞得点）。"
        "ユヌス・サネ・サラは対角線付近で<b>創出と得点を両立</b>する万能型である。", BODY))
    P(Spacer(1, 4))
    P(Paragraph("3. 最強コンビ", H2))
    P(img(os.path.join(FIG, "net_fig3_duos.png"), 150))
    P(Paragraph("図3：最も多く得点を生んだ「アシスト→得点者」コンビ。", CAP))

    # ---- PAGE 4 : spread + conclusion ----
    P(PageBreak())
    P(Paragraph("4. 創出の広がり", H2))
    P(img(os.path.join(FIG, "net_fig4_spread.png"), 165))
    P(Paragraph("図4：（左）アシスト有無の割合、（右）アシスト提供トップ7。", CAP))
    P(Paragraph(
        f"得点の {res['assisted_pct']*100:.0f}% がアシスト付きで、"
        f"アシストは{res['unique_assisters']}人が記録。特定の司令塔に依存せず、"
        "サイド（バルシュ・アルペル、サネ）と中盤（ユヌス、サラ、トレイラ）から"
        "多様に供給される、<b>分散型の創出</b>が特徴である。", BODY))
    P(Spacer(1, 4))
    P(Paragraph("5. 結論", H2))
    P(Paragraph(
        "● ガラタサライの攻撃は<b>連携主体</b>（アシスト率72%）。創出は複数選手に分散し、"
        "フィニッシュはオシムヘン／イカルディに集中する二層構造。", BULLET))
    P(Paragraph(
        "● <b>バルシュ・アルペル・ユルマズが攻撃のエンジン</b>：最多アシスト＋二桁関与の"
        "二刀流で、サイドからの創出とフィニッシュ双方を担う。", BULLET))
    P(Paragraph(
        "● <b>示唆</b>：創出が分散しているため1人欠けても崩壊しにくいが、"
        "フィニッシュはエースへの依存が強い（→オシムヘンon/off分析と整合）。"
        "スカウティングでは供給源の遮断より『フィニッシャーの抑制』が有効。", BULLET))
    P(Spacer(1, 4))
    P(Paragraph("限界とデータ出典", H2))
    P(Paragraph(
        "● アシストはFBrefの定義（得点に直結した最後のパス）。ビルドアップや"
        "プレアシストは含まない。オウンゴール（5点）は対象外。<br/>"
        "● 単一シーズン・全89得点の集計。ネットワーク図は関与2以上の選手に限定して表示。<br/>"
        "● データ：FBref — Galatasaray 2025-26 ゴールログ（ユーザーのCSVエクスポート）。<br/>"
        "● 生成コード：16_assist_network.py → 17_report_assist.py。", SMALL))

    doc.build(story)
    return out


def main():
    with open(os.path.join(DATA, "results_network.json"), encoding="utf-8") as f:
        res = json.load(f)
    sans, serif = register_pdf_fonts()
    print("PDF:", build_pdf(res, sans, serif))


if __name__ == "__main__":
    main()
