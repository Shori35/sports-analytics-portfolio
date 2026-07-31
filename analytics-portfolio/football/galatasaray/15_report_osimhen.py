# -*- coding: utf-8 -*-
"""
15_report_osimhen.py — Japanese PDF for the Osimhen ON/OFF analysis (Galatasaray, Süper
Lig 2025-26). Reads data/results_osimhen.json + fig/onoff_*.png, writes
report/osimhen_onoff_report.pdf.
"""
import os, json
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
FIG = os.path.join(HERE, "fig")
REPORT = os.path.join(HERE, "report")
os.makedirs(REPORT, exist_ok=True)

DRED = "#7A1128"; GOLD = "#C8890B"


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


def onoff_table(res, sans):
    from reportlab.platypus import Table, TableStyle
    from reportlab.lib import colors
    ON, OFF = res["ON"], res["OFF"]
    header = ["指標", "あり (22試合)", "なし (12試合)", "差"]
    def row(lbl, on, off, fmt="{:.2f}", pct=False):
        diff = on - off
        return [lbl, fmt.format(on), fmt.format(off),
                (f"{diff:+.2f}" if not pct else f"{diff*100:+.0f}%")]
    rows = [header,
            ["勝-分-敗", f"{ON['W']}-{ON['D']}-{ON['L']}", f"{OFF['W']}-{OFF['D']}-{OFF['L']}", ""],
            row("勝点 / 試合", ON["ppg"], OFF["ppg"]),
            row("勝率", ON["win_pct"], OFF["win_pct"], "{:.0%}"),
            row("得点 / 試合", ON["gf_pg"], OFF["gf_pg"]),
            row("シュート / 試合", ON["sh_pg"], OFF["sh_pg"], "{:.1f}"),
            row("枠内 / 試合", ON["sot_pg"], OFF["sot_pg"], "{:.1f}"),
            row("決定率 (G/Sh)", ON["conv"], OFF["conv"], "{:.3f}"),
            row("ポゼッション", ON["poss"], OFF["poss"], "{:.1f}"),
            row("失点 / 試合", ON["ga_pg"], OFF["ga_pg"])]
    t = Table(rows, colWidths=[150, 110, 110, 70], repeatRows=1)
    st = [
        ("FONTNAME", (0, 0), (-1, -1), sans), ("FONTSIZE", (0, 0), (-1, -1), 9.3),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(DRED)),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ALIGN", (1, 0), (-1, -1), "CENTER"), ("ALIGN", (0, 0), (0, -1), "LEFT"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#faf3e0"), colors.white]),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cccccc")),
        ("TOPPADDING", (0, 0), (-1, -1), 3.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
    ]
    t.setStyle(TableStyle(st))
    return t


def build_pdf(res, sans, serif):
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import mm
    from reportlab.lib import colors
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Image,
                                    PageBreak, HRFlowable)

    out = os.path.join(REPORT, "osimhen_onoff_report.pdf")
    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=17 * mm, rightMargin=17 * mm,
                            topMargin=15 * mm, bottomMargin=15 * mm,
                            title="Osimhen ON/OFF — Galatasaray 2025-26", author="Utku Özdemir")
    H1 = ParagraphStyle("H1", fontName=sans, fontSize=17, leading=22,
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
                         textColor=colors.HexColor("#666666"), alignment=1,
                         spaceBefore=2, spaceAfter=8)

    def img(path, width_mm, max_h_mm=225):
        ir = Image(str(path)); iw, ih = ir.drawWidth, ir.drawHeight
        w = width_mm * mm; h = ih * (w / iw)
        if h > max_h_mm * mm:
            h = max_h_mm * mm; w = iw * (h / ih)
        ir.drawWidth, ir.drawHeight = w, h
        return ir

    ON, OFF, dr, o = res["ON"], res["OFF"], res["drop"], res["osimhen"]
    story = []
    P = story.append

    # ---- PAGE 1 ----
    P(Paragraph("オシムヘン ON/OFF 分析 — ガラタサライ 2025-26", H1))
    P(Paragraph("エースがいる時といない時で、チームの攻撃はどれだけ変わるか（スュペル・リグ）", H2))
    P(Paragraph("データ：FBref（ガラタサライ全34試合 ＋ オシムヘンの試合ログ） &nbsp;|&nbsp; "
                "作成：Utku Özdemir", SUB))
    P(HRFlowable(width="100%", thickness=1, color=colors.HexColor(DRED), spaceBefore=6, spaceAfter=9))
    P(Paragraph("概要（エグゼクティブ・サマリー）", H2))
    P(Paragraph(
        f"ヴィクター・オシムヘンはスュペル・リグ全34試合のうち <b>22試合に出場、12試合を欠場</b>した。"
        "この差を利用し、彼の<b>いる試合（ON）といない試合（OFF）</b>でチームの攻撃がどう変わるかを"
        "比較する（NBAのLeBron on/off分析のサッカー版）。", BODY))
    P(Paragraph("主な発見：", BODY))
    P(Paragraph(
        f"● <b>得点力の低下：</b>オシムヘンなしでチームの得点は "
        f"{ON['gf_pg']}→{OFF['gf_pg']}/試合（<b>−{dr['gf_pg_pct']:.0f}%</b>）、"
        f"勝点も {ON['ppg']}→{OFF['ppg']}/試合（−{dr['ppg_pct']:.0f}%）に落ちた。", BULLET))
    P(Paragraph(
        f"● <b>問題は『決め切る力』：</b>興味深いことに、彼がいない試合でも"
        f"<b>シュート数はほぼ同じ</b>（{ON['sh_pg']}→{OFF['sh_pg']}）で、"
        f"<b>ポゼッションはむしろ高い</b>（{ON['poss']}→{OFF['poss']}%）。"
        f"しかし<b>決定率が {ON['conv']:.3f}→{OFF['conv']:.3f}（−{dr['conv_pct']:.0f}%）</b>に低下。"
        "＝チャンスは作れるが、フィニッシャーがいない。", BULLET))
    P(Paragraph(
        f"● <b>圧倒的な関与度：</b>オシムヘンは出場22試合で <b>{o['goals']}得点 {o['assists']}アシスト</b>、"
        f"チーム総得点の <b>{o['involvement_pct']*100:.0f}%</b> に直接関与（得点の{o['goal_share']*100:.0f}%、"
        f"シュートの{o['shot_share']*100:.0f}%を1人で担う）。", BULLET))
    P(Spacer(1, 5))
    P(Paragraph("表1：チーム成績　オシムヘンあり vs なし", H2))
    P(onoff_table(res, sans))

    # ---- PAGE 2 : contribution ----
    P(PageBreak())
    P(Paragraph("1. データと手法", H2))
    P(Paragraph(
        "<b>データ：</b>FBref のガラタサライ2025-26スュペル・リグ全34試合と、オシムヘンの"
        "試合ログ（出場・得点・アシスト・シュート）。彼が出場した試合を「ON」（22試合）、"
        "欠場した試合を「OFF」（12試合）と分類し、チームの1試合あたり攻撃指標を比較する。", BODY))
    P(Paragraph(
        "<b>注意（手法の限界）：</b>これは<b>試合単位</b>のON/OFFであり、LeBron分析のような"
        "「ピッチ上/外」（分単位）ではない。相手の質・ホーム/アウェイ・他の負傷など交絡因子は"
        "調整していない（betimleyici＝記述的分析）。", BODY))
    P(Spacer(1, 4))
    P(Paragraph("2. オシムヘンの貢献度", H2))
    P(img(os.path.join(FIG, "onoff_fig3_contribution.png"), 172))
    P(Paragraph("図1：（左）出場試合のチーム得点への関与、（右）1試合平均の個人スタッツ。", CAP))
    P(Paragraph(
        f"オシムヘンは出場した22試合で <b>90分あたり {o['goals_per90']}得点</b> を記録し、"
        f"1試合平均 {round(o['shots']/o['matches'],1)} 本のシュートを放った。"
        f"チームがその22試合で挙げた {o['team_gf_on']} 得点のうち "
        f"<b>{o['involvement_pct']*100:.0f}%</b>（得点＋アシスト）に絡んでおり、"
        "攻撃が彼を中心に回っていたことが分かる。", BODY))

    # ---- PAGE 3 : team ON vs OFF ----
    P(PageBreak())
    P(Paragraph("3. チームの攻撃：ありvsなし", H2))
    P(img(os.path.join(FIG, "onoff_fig1_team.png"), 175))
    P(Paragraph("図2：1試合あたりの攻撃指標（金＝あり／灰＝なし）。各指標は独立した縦軸。", CAP))
    P(Paragraph(
        f"最も重要な発見は、<b>シュート数（{ON['sh_pg']}→{OFF['sh_pg']}）がほとんど変わらない</b>のに、"
        f"<b>決定率（{ON['conv']:.3f}→{OFF['conv']:.3f}）と得点（{ON['gf_pg']}→{OFF['gf_pg']}）が"
        "大きく落ちる</b>点である。チャンス創出の量は保たれるが、"
        "それを決め切る質＝フィニッシュがオシムヘンに強く依存している。", BODY))
    P(Spacer(1, 4))
    P(Paragraph("4. 勝敗への影響", H2))
    P(img(os.path.join(FIG, "onoff_fig2_results.png"), 150))
    P(Paragraph("図3：勝敗内訳。あり試合は勝率が大きく高い。", CAP))
    P(Paragraph(
        f"オシムヘンあり試合の勝率は <b>{ON['win_pct']*100:.0f}%</b>（{ON['W']}勝{ON['D']}分{ON['L']}敗）、"
        f"なし試合は <b>{OFF['win_pct']*100:.0f}%</b>（{OFF['W']}勝{OFF['D']}分{OFF['L']}敗）。"
        "得点力の低下が勝点差に直結している。", BODY))

    # ---- PAGE 4 : timeline + conclusion ----
    P(PageBreak())
    P(Paragraph("5. 試合ごとの推移", H2))
    P(img(os.path.join(FIG, "onoff_fig4_timeline.png"), 178))
    P(Paragraph("図4：34試合のチーム得点。金＝オシムヘンあり／灰＝なし。破線は各平均。", CAP))
    P(Spacer(1, 2))
    P(Paragraph("6. 結論", H2))
    P(Paragraph(
        f"● オシムヘンはガラタサライ攻撃の<b>中心</b>：出場時は得点 {ON['gf_pg']}/試合・"
        f"勝率 {ON['win_pct']*100:.0f}%、欠場時は {OFF['gf_pg']}/試合・{OFF['win_pct']*100:.0f}%。", BULLET))
    P(Paragraph(
        "● <b>本質は『決定力への依存』</b>：彼がいなくてもボール支配とシュート数は保たれるが、"
        "決定率が2割落ちる。つまり課題は『チャンスを作ること』ではなく『決め切ること』。", BULLET))
    P(Paragraph(
        "● <b>編成上の示唆</b>：オシムヘン不在時に得点力を保つには、"
        "同等の決定力を持つ第2のフィニッシャー（実際、リーグではイカルディが担った）や、"
        "決定率を補うセットプレー等の得点源の整備が重要になる。", BULLET))
    P(Spacer(1, 4))
    P(Paragraph("限界とデータ出典", H2))
    P(Paragraph(
        "● 試合単位のON/OFF（分単位のピッチ上/外ではない）。相手の質・ホーム/アウェイ・"
        "他の負傷等は未調整で、因果ではなく相関・記述である。OFFは12試合と小標本。<br/>"
        "● 守備（失点）の差は主にオシムヘンの効果ではなく対戦相手等による可能性が高い。"
        "得点にはオウンゴールを含む（関与率の分母）。xG・シュート位置データは無い。<br/>"
        "● データ：FBref — Galatasaray 2025-26 スュペル・リグ ＋ V. Osimhen 試合ログ"
        "（ユーザーのCSVエクスポート）。<br/>"
        "● 生成コード：14_osimhen_onoff.py → 15_report_osimhen.py。保存CSVから再現可能。", SMALL))

    doc.build(story)
    return out


def main():
    with open(os.path.join(DATA, "results_osimhen.json"), encoding="utf-8") as f:
        res = json.load(f)
    sans, serif = register_pdf_fonts()
    out = build_pdf(res, sans, serif)
    print("PDF:", out)


if __name__ == "__main__":
    main()
