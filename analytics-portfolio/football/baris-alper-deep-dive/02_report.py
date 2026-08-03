# -*- coding: utf-8 -*-
"""02_report.py — Japanese PDF for the Barış Alper Yılmaz deep-dive (Galatasaray only)."""
import os, json
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data")
FIG = os.path.join(HERE, "fig"); REPORT = os.path.join(HERE, "report"); os.makedirs(REPORT, exist_ok=True)
RED = "#B00028"; NAVY = "#1f3b57"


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
    out = os.path.join(REPORT, "baris_alper_deep_dive_report.pdf")
    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=17*mm, rightMargin=17*mm, topMargin=15*mm, bottomMargin=15*mm,
                            title="Baris Alper Yilmaz Deep Dive (Galatasaray)", author="Utku Özdemir")
    H1 = ParagraphStyle("H1", fontName=sans, fontSize=16.5, leading=21, textColor=colors.HexColor(RED), spaceAfter=4)
    H2 = ParagraphStyle("H2", fontName=sans, fontSize=13, leading=18, textColor=colors.HexColor(RED), spaceBefore=8, spaceAfter=5)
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

    def career_table():
        header = ["シーズン", "出場(90分)", "得点", "クロス", "被ファウル", "守備奪取", "+/-90"]
        rows = [header]
        for r in res["career"]:
            rows.append([r["Season"], f"{float(r['90s']):.1f}", f"{int(r['Gls'])}", f"{int(r['Crs'])}",
                         f"{int(r['Fld'])}", f"{int(r['TklW'])}", f"{float(r['+/-90']):+.2f}"])
        t = Table(rows, colWidths=[92, 78, 52, 60, 74, 72, 62], repeatRows=1)
        t.setStyle(TableStyle([
            ("FONTNAME", (0, 0), (-1, -1), sans), ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(RED)), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("ALIGN", (1, 0), (-1, -1), "CENTER"), ("ALIGN", (0, 0), (0, -1), "LEFT"),
            ("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#fde8ea")),
            ("ROWBACKGROUNDS", (0, 1), (-1, -2), [colors.white, colors.HexColor("#f2f2f2")]),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#ccc")),
            ("TOPPADDING", (0, 0), (-1, -1), 3.3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3.3)]))
        return t

    S = res["s2526"]["Süper Lig"]; C = res["s2526"]["Champions Lg"]
    ng = res["n_goals_gs"]; na = res["n_assists_gs"]
    st = []; P = st.append
    P(Paragraph("バルシュ・アルペル・ユルマズ 徹底分析", H1))
    P(Paragraph("ガラタサライの万能ウイング ―― 得点・創出・運動量を兼ね備えた右サイドの心臓", H2))
    P(Paragraph("データ：FBref（ユーザー書き出し：通算スタッツ／ゴール・アシスト記録／2025-26 全試合ログ） "
                "&nbsp;|&nbsp; ※代表（トルコ）の試合は除外し、<b>ガラタサライのみ</b>を集計 &nbsp;|&nbsp; 作成：Utku Özdemir", SUB))
    P(HRFlowable(width="100%", thickness=1, color=colors.HexColor(RED), spaceBefore=6, spaceAfter=9))
    P(Paragraph("概要（エグゼクティブ・サマリー）", H2))
    P(Paragraph(
        "バルシュ・アルペル・ユルマズは、ガラタサライの右サイドを担う<b>万能型ウイング</b>。"
        "無得点だった加入初期から、シーズンごとに得点力とチャンス創出を積み上げ、"
        "現在はリーグ屈指の<b>『点を取れて、作れて、走れる』両サイドの脅威</b>へと成長した。", BODY))
    P(Paragraph("主な発見：", BODY))
    P(Paragraph(
        "● <b>右肩上がりのキャリア：</b>スュペル・リグ得点は 0→4→6→12→8、"
        "クロス数は 11→34→79→105→<b>131</b> と激増。得点者から<b>創出者へ役割が拡張</b>した。", BULLET))
    P(Paragraph(
        f"● <b>2025-26は得点・創出・守備の三拍子：</b>スュペル・リグ {S['matches']}試合で "
        f"{S['G']}ゴール {S['A']}アシスト（90分あたり G+A {S['GA90']}）。"
        f"さらにクロス {S['Crs90']}／被ファウル {S['Fld90']}／守備奪取 {S['TklW90']}（いずれも90分）と貢献が多面的。", BULLET))
    P(Paragraph(
        f"● <b>戦術的な万能性：</b>2025-26は攻撃的MF {res['positions'].get('AM',0)}試合・"
        f"FW {res['positions'].get('FW',0)}試合・左MF {res['positions'].get('LM',0)}試合と複数ポジションで起用。"
        "監督にとって使い勝手の良い『マルチロール』。", BULLET))
    P(Paragraph(
        f"● <b>連係のハブ：</b>ガラタサライ通算でイカルディ（5）・オスィンヘン（3）ら決定力ある FW を"
        "アシストする一方、ユヌス・アクギュン／メルテンス／アクトゥルコールらから供給を受ける"
        "<b>双方向のチャンス創出役</b>。", BULLET))
    P(Paragraph(
        f"● <b>舞台の差＝伸びしろ：</b>CL では {C['matches']}試合で得点関与 90分 {C['GA90']}"
        f"（リーグの {S['GA90']}）。国内での高い生産性を欧州の舞台でどう再現するかが次の課題。", BULLET))
    P(Spacer(1, 5))
    P(Paragraph("表1：ガラタサライでのキャリア推移（スュペル・リグ）", H2))
    P(career_table())
    P(Paragraph("※ 代表（トルコ）およびカップ戦を除いた、スュペル・リグのみの数値。最終行が今季（2025-26）。", SMALL))

    P(PageBreak())
    P(Paragraph("1. キャリアの軌跡 ―― 得点者から『創出者』へ", H2))
    P(img(os.path.join(FIG, "fig1_career.png"), 165))
    P(Paragraph("図1：スュペル・リグの得点（棒）とクロス数（線、右軸）。", CAP))
    P(Paragraph(
        "加入当初は出場も限られ無得点だったが、2022-23以降は毎季ゴールを重ねた。"
        "特筆すべきはクロス数の急増で、5シーズンで11本→131本へ。"
        "『個で仕掛けて自ら決める』段階から、『味方を活かす』段階へと役割が広がったことを示す。", BODY))
    P(Paragraph("2. 2025-26 ロールカード（スュペル・リグ, 90分あたり）", H2))
    P(img(os.path.join(FIG, "fig2_rolecard.png"), 165))
    P(Paragraph("図2：主要スタッツの90分換算。赤=得点、金=シュート、緑=創出・被ファウル、紺=守備。", CAP))
    P(Paragraph(
        f"得点（{S['G90']}）とアシスト（{S['A90']}）を両立しつつ、"
        f"クロス {S['Crs90']}／被ファウル {S['Fld90']} と<b>攻撃の起点</b>になり、"
        f"守備奪取 {S['TklW90']} で前線からの守備にも貢献。単なる『点取り屋』ではなく、"
        "攻守両面でチームに効くウイングであることが分かる。", BODY))

    P(PageBreak())
    P(Paragraph("3. 万能性 ―― 複数ポジション & 舞台別の生産性", H2))
    P(img(os.path.join(FIG, "fig3_versatility.png"), 170))
    P(Paragraph("図3：（左）2025-26のポジション別起用数。（右）リーグ vs CL の 90分あたり得点関与（G+A）。", CAP))
    P(Paragraph(
        "右ウイング／攻撃的MF／左MF と複数の役割をこなし、システムに柔軟に適応する。"
        f"一方で得点関与はリーグ（{S['GA90']}）と CL（{C['GA90']}）で差があり、"
        "国内で示す生産性を欧州最高峰でどこまで再現できるかが、次のステップとなる。", BODY))
    P(Paragraph("4. 連係 ―― 誰を活かし、誰に活かされるか", H2))
    P(img(os.path.join(FIG, "fig4_connections.png"), 170))
    P(Paragraph("図4：（左）彼がアシストした相手。（右）彼にアシストした選手。いずれもガラタサライ通算。", CAP))
    P(Paragraph(
        "ゴール前の決定力を持つイカルディやオスィンヘンへのラストパスが多く、"
        "同時にアクトゥルコール、メルテンス、ユヌス・アクギュンら周囲のクリエイターからも供給を受ける。"
        "右サイドで<b>ボールを引き出し、また配る</b>ハブとして機能している。", BODY))

    P(PageBreak())
    P(Paragraph("5. ゴールの時間帯", H2))
    P(img(os.path.join(FIG, "fig5_timing.png"), 165))
    P(Paragraph(f"図5：ガラタサライ通算 {ng}ゴールの時間帯分布。", CAP))
    P(Paragraph(
        "得点は特定の時間帯に偏らず、試合を通じてまんべんなく生まれている。"
        "立ち上がりから終盤まで走り続け、90分どこでも決められる<b>持久力と一貫性</b>が持ち味。", BODY))
    P(Paragraph("6. 結論", H2))
    P(Paragraph(
        "● バルシュ・アルペルは<b>ガラタサライの右サイドの心臓</b>：得点・チャンス創出・"
        "運動量・前線守備を高水準で兼ね備える。", BULLET))
    P(Paragraph(
        "● キャリアを通じて<b>役割を拡張</b>してきた成長曲線が最大の魅力。"
        "残る課題は欧州（CL）での生産性の再現と、決定機の質の向上。", BULLET))
    P(Spacer(1, 4))
    P(Paragraph("限界とデータ出典", H2))
    P(Paragraph(
        "● 本分析は<b>ガラタサライでの出場のみ</b>を対象とし、トルコ代表の試合（W杯・予選・親善試合）は"
        "すべて除外した。<br/>"
        "● データは FBref のユーザー書き出し（通算スタッツ／ゴール・アシスト記録／2025-26 全試合ログ）に基づく。"
        "xG/xA など期待値系の指標は含まず、実測のカウント・スタッツによる記述的分析。単一選手・限定サンプル。<br/>"
        "● 生成：01_analyze → 02_report。", SMALL))
    doc.build(st); return out


def main():
    with open(os.path.join(DATA, "results_bay.json"), encoding="utf-8") as f:
        res = json.load(f)
    sans, serif = register_pdf_fonts()
    print("PDF:", build(res, sans, serif))


if __name__ == "__main__":
    main()
