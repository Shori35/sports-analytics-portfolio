# -*- coding: utf-8 -*-
"""03_report.py — Japanese PDF for Spain's EURO 2024 passing network."""
import os, json
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data")
FIG = os.path.join(HERE, "fig"); REPORT = os.path.join(HERE, "report"); os.makedirs(REPORT, exist_ok=True)
RED = "#c8102e"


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
    out = os.path.join(REPORT, "euro2024_passing_network_report.pdf")
    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=17*mm, rightMargin=17*mm, topMargin=15*mm, bottomMargin=15*mm,
                            title="Spain EURO 2024 Passing Network", author="Utku Özdemir")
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

    mi = res["most_involved"]; tc = res["top_combos"]
    st = []; P = st.append
    P(Paragraph("スペイン EURO 2024 パスネットワーク", H1))
    P(Paragraph("優勝チームのボール循環の構造 ―― 誰が起点で、どこで繋がるか", H2))
    P(Paragraph(f"データ：StatsBomb オープンデータ（スペイン全{res['matches']}試合、完了パス{res['total_passes']}本） &nbsp;|&nbsp; 作成：Utku Özdemir", SUB))
    P(HRFlowable(width="100%", thickness=1, color=colors.HexColor(RED), spaceBefore=6, spaceAfter=9))
    P(Paragraph("概要（エグゼクティブ・サマリー）", H2))
    P(Paragraph(
        "EURO2024を制したスペインのボール保持を、<b>パスネットワーク</b>で可視化する。"
        "各選手を平均パス位置に配置し、関与量（丸の大きさ）とパス連係（線の太さ）で"
        "チームの循環構造を読み解く。", BODY))
    P(Paragraph("主な発見：", BODY))
    P(Paragraph(
        f"● <b>最も捌いたのは最終ライン＋ピボー：</b>ラポルト({mi[0]['passes']})・"
        f"ロドリ・F.ルイス・ル・ノルマンが循環の中心。<b>後方から丁寧に組み立てる</b>"
        "ポゼッション型の典型。", BULLET))
    P(Paragraph(
        f"● <b>最強連係：</b>{tc[0]['pair']}（{tc[0]['n']}本）を筆頭に、"
        f"F.ルイス↔ロドリ（ダブルピボー）、カルバハル↔ル・ノルマン（右サイド）など、"
        "サイドとセンターの循環が明確。", BULLET))
    P(Paragraph(
        "● <b>幅を取る両翼：</b>ラミン・ヤマル（右）とN.ウィリアムズ（左）が高い位置で"
        "幅を取り、ビルドアップの出口として機能。『後方で作り、両翼で仕留める』構造。", BULLET))
    P(Spacer(1, 6))
    P(Paragraph("1. パスネットワーク", H2))
    P(img(os.path.join(FIG, "net_fig1_network.png"), 176))
    P(Paragraph("図1：平均パス位置に配置したネットワーク。丸＝関与量、線＝連係の強さ。攻撃方向は右。", CAP))

    P(PageBreak())
    P(Paragraph("2. 最もパスを捌いた選手", H2))
    P(img(os.path.join(FIG, "net_fig2_involved.png"), 165))
    P(Paragraph("図2：完了パス数の上位。CB・ピボーが上位を占める。", CAP))
    P(Paragraph(
        "パス量の上位が最終ライン（ラポルト、ル・ノルマン）と中盤の底（ロドリ、F.ルイス）に"
        "集中しているのは、<b>ボールを保持し後方から前進する</b>スペインの設計そのもの。", BODY))
    P(Paragraph("3. 最も強い連係", H2))
    P(img(os.path.join(FIG, "net_fig3_combos.png"), 168))
    P(Paragraph("図3：双方向のパス数が多いコンビ。", CAP))

    P(PageBreak())
    P(Paragraph("4. 結論", H2))
    P(Paragraph(
        "● スペインの循環は<b>『最終ライン＋ダブルピボー』が中心</b>で、"
        "サイドバックが繋ぎ、両翼が幅を取る明確な構造を持つ。", BULLET))
    P(Paragraph(
        "● 特定の司令塔に依存せず、複数の起点（ラポルト/ロドリ/F.ルイス）から"
        "ボールを循環させる<b>分散型のポゼッション</b>が優勝の土台。", BULLET))
    P(Paragraph(
        "● 示唆：パスネットワークはチームの戦術構造・依存関係・弱点（遮断すべき連係）を"
        "可視化でき、対戦相手のスカウティングに直接活用できる。", BULLET))
    P(Spacer(1, 4))
    P(Paragraph("限界とデータ出典", H2))
    P(Paragraph(
        "● 平均位置は全7試合の集計（対戦・交代・フォーメーション差は平均化）。完了パスのみ。"
        "StatsBombは攻撃方向を正規化済み（両ハーフとも左→右）。ノード＝主要14名。<br/>"
        "● データ：StatsBomb Open Data（UEFA Euro 2024, comp 55 / season 282）。"
        "生成：01_fetch → 02_analyze → 03_report。", SMALL))
    doc.build(st); return out


def main():
    with open(os.path.join(DATA, "results_network.json"), encoding="utf-8") as f:
        res = json.load(f)
    sans, serif = register_pdf_fonts()
    print("PDF:", build(res, sans, serif))


if __name__ == "__main__":
    main()
