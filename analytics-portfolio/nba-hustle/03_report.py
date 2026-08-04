# -*- coding: utf-8 -*-
"""03_report.py — Japanese PDF for the NBA 2024-25 hustle-stats analysis."""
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
    out = os.path.join(REPORT, "nba_hustle_report.pdf")
    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=17*mm, rightMargin=17*mm, topMargin=15*mm, bottomMargin=15*mm,
                            title="NBA 2024-25 Hustle", author="Utku Özdemir")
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

    def last(n):
        toks = [t for t in str(n).replace(".", "").split() if t not in {"Jr", "Sr", "II", "III", "IV"}]
        return toks[-1] if toks else str(n)
    ti = res["top_index"]
    st = []; P = st.append
    P(Paragraph("NBA 2024-25 ハッスル分析 ―― 数字に出ない『泥仕事』", H1))
    P(Paragraph("ディフレクション・スクリーン・ボックスアウト…努力プレーを指数化する", H2))
    P(Paragraph(f"データ：stats.nba.com（nba_api ハッスル・トラッキング, ≥40試合・≥15分の{res['n']}人） &nbsp;|&nbsp; 作成：Utku Özdemir", SUB))
    P(HRFlowable(width="100%", thickness=1, color=colors.HexColor(NAVY), spaceBefore=6, spaceAfter=9))
    P(Paragraph("概要", H2))
    P(Paragraph(
        "得点やアシストには表れないが勝敗を左右する『努力プレー』―― ディフレクション（パスカット）、"
        "コンテスト（シュートへの寄せ）、ルーズボール奪取、チャージ誘発、スクリーンアシスト、"
        "ボックスアウト。本分析はこれら6項目を標準化して合成した<b>ハッスル指数</b>で、"
        "『泥仕事』の担い手を可視化する。", BODY))
    P(Paragraph("主な発見：", BODY))
    P(Paragraph(
        f"● <b>ハッスル指数トップ：</b>{last(ti[0]['PLAYER_NAME'])}（{ti[0]['TEAM_ABBREVIATION']}, "
        f"指数 {ti[0]['hustle_index']:.1f}）。{last(ti[1]['PLAYER_NAME'])}・{last(ti[2]['PLAYER_NAME'])}が続く ―― "
        "スクリーン・ボックスアウト・寄せを一手に担うビッグが上位。", BULLET))
    P(Paragraph(
        "● <b>ハッスルは役割で分業：</b>ガードはディフレクションやルーズボール、ビッグはスクリーンや"
        "ボックスアウトで貢献。単一の『努力量』でなく、ポジション毎の泥仕事がある。", BULLET))
    P(Paragraph(
        "● <b>『目に見えない価値』：</b>ボックススコアに出ないこれらのプレーは、"
        "味方の得点機会創出（スクリーン）や相手の得点阻止（コンテスト/ディフレクション）に直結する。", BULLET))
    P(Paragraph(
        "● <b>実務用途：</b>ハッスル指標は、伝統スタッツで過小評価されがちな『接着剤(glue)』選手の"
        "価値を可視化し、ロースター補完やロールプレーヤー評価に役立つ。", BULLET))
    P(Spacer(1, 6))
    P(Paragraph("1. ハッスル指数リーダー", H2))
    P(img(os.path.join(FIG, "fig1_index.png"), 165))
    P(Paragraph("図1：6項目を標準化(z)して合計したハッスル指数 上位15。", CAP))
    P(Paragraph(
        "上位は総合的な努力量が突出した選手。多くはビッグだが、これは項目にスクリーン・"
        "ボックスアウトが含まれるため。項目別（図3）で見ると分業構造がより明確になる。", BODY))
    P(Paragraph("2. ハッスルのタイプ：ガード型 vs ビッグ型", H2))
    P(img(os.path.join(FIG, "fig2_type.png"), 168))
    P(Paragraph("図2：横=ペリメーター系（ディフレクション等）、縦=インテリア系（スクリーン等）。色=総合指数。", CAP))

    P(PageBreak())
    P(Paragraph("3. 項目別リーダー", H2))
    P(img(os.path.join(FIG, "fig3_categories.png"), 175))
    P(Paragraph("図3：各ハッスル項目の1試合あたり上位5。項目ごとに担い手が異なる。", CAP))
    P(Paragraph(
        "ディフレクションやルーズボールはガード/ウイング、スクリーンアシストやボックスアウトは"
        "センターが上位を占める。『ハッスル』は一括りでなく、役割に応じた複数の技能の集合だと分かる。", BODY))
    P(Paragraph("4. 結論", H2))
    P(Paragraph(
        "● <b>努力は測れる：</b>トラッキングにより『泥仕事』が定量化され、"
        "ボックススコアの外にある貢献を評価できる。", BULLET))
    P(Paragraph(
        "● <b>役割で読む：</b>ハッスル指数は総合像、項目別は分業構造。両方で"
        "『接着剤選手』の真価を捉えられる。", BULLET))
    P(Spacer(1, 4))
    P(Paragraph("限界とデータ出典", H2))
    P(Paragraph(
        "● ハッスル統計はポジション・戦術・出場時間に依存する（ビッグはスクリーン/ボックスアウトが"
        "構造的に多い）。合成指数は6項目の等ウェイトで、価値の重みづけは恣意的。単季。<br/>"
        "● データ：stats.nba.com（nba_api: leaguehustlestatsplayer, PerGame）。"
        "生成：01_fetch → 02_analyze → 03_report。", SMALL))
    doc.build(st); return out


def main():
    with open(os.path.join(DATA, "results_hustle.json"), encoding="utf-8") as f:
        res = json.load(f)
    sans, serif = register_pdf_fonts()
    print("PDF:", build(res, sans, serif))


if __name__ == "__main__":
    main()
