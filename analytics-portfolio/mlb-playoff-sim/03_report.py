# -*- coding: utf-8 -*-
"""03_report.py — Japanese PDF for the 2025 MLB playoff Monte Carlo simulation."""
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
    out = os.path.join(REPORT, "mlb_playoff_sim_report.pdf")
    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=17*mm, rightMargin=17*mm, topMargin=15*mm, bottomMargin=15*mm,
                            title="2025 MLB Playoff Monte Carlo", author="Utku Özdemir")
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

    def odds_table():
        header = ["#", "チーム", "L", "seed", "Elo", "勝", "WS到達%", "優勝%"]
        rows = [header]
        for i, r in enumerate(res["odds"][:8], 1):
            rows.append([str(i), r["team"], r["league"], str(int(r["seed"])), f"{r['elo']:.0f}",
                         str(int(r["wins"])), f"{r['reach_WS']*100:.0f}%", f"{r['champ']*100:.1f}%"])
        t = Table(rows, colWidths=[22, 96, 30, 44, 52, 40, 66, 60], repeatRows=1)
        t.setStyle(TableStyle([
            ("FONTNAME", (0, 0), (-1, -1), sans), ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(NAVY)), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("ALIGN", (2, 0), (-1, -1), "CENTER"), ("ALIGN", (0, 0), (0, -1), "CENTER"), ("ALIGN", (1, 0), (1, -1), "LEFT"),
            ("BACKGROUND", (0, 1), (-1, 1), colors.HexColor("#d7e0ec")),
            ("ROWBACKGROUNDS", (0, 2), (-1, -1), [colors.white, colors.HexColor("#f2f2f2")]),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#ccc")),
            ("TOPPADDING", (0, 0), (-1, -1), 3.2), ("BOTTOMPADDING", (0, 0), (-1, -1), 3.2)]))
        return t

    o = res["odds"]
    st = []; P = st.append
    P(Paragraph("2025 MLB プレーオフ Monte Carlo シミュレーション", H1))
    P(Paragraph("Eloの地力から、ポストシーズンを何万回も回して優勝確率を出す", H2))
    P(Paragraph(f"データ：MLB Stats API（実際のプレーオフ12球団・シード）＋ Elo &nbsp;|&nbsp; "
                f"{res['n_sim']:,}回シミュレーション &nbsp;|&nbsp; 作成：Utku Özdemir", SUB))
    P(HRFlowable(width="100%", thickness=1, color=colors.HexColor(NAVY), spaceBefore=6, spaceAfter=9))
    P(Paragraph("概要", H2))
    P(Paragraph(
        "短期決戦のポストシーズンは『最強＝優勝』とは限らない。本分析は各球団の<b>Eloレーティング</b>"
        "（地力）と<b>実際のブラケット/シード</b>を用い、ワイルドカードからワールドシリーズまでの"
        "全シリーズを<b>Monte Carlo（{:,}回）</b>で再現。各球団の各ラウンド到達率と優勝確率を推定した。".format(res["n_sim"]), BODY))
    P(Paragraph("主な発見：", BODY))
    P(Paragraph(
        f"● <b>本命は{o[0]['team']}：</b>優勝確率 <b>{o[0]['champ']*100:.1f}%</b>。"
        "最高勝率＋バイ（1回戦免除）＋高Eloで最有力だが、それでも5回に1回程度。", BULLET))
    P(Paragraph(
        f"● <b>続いて{o[1]['team']}（{o[1]['champ']*100:.1f}%）・{o[2]['team']}（{o[2]['champ']*100:.1f}%）：</b>"
        "上位シードが優位だが確率は分散。", BULLET))
    P(Paragraph(
        "● <b>短期決戦の不確実性：</b>最強でも優勝確率は約20%。野球のポストシーズンは"
        "『強さ』より『運』の比重が大きく、下位シードにも十分チャンスがある。", BULLET))
    P(Paragraph(
        "● <b>バイの価値：</b>1・2シードは1回戦を免除され、地区シリーズから登場 ―― "
        "到達率で明確なアドバンテージを持つ（ラウンド到達ヒートマップ参照）。", BULLET))
    P(Spacer(1, 5))
    P(Paragraph("表：優勝確率 上位8", H2))
    P(odds_table())
    P(Paragraph("WS到達%＝リーグ優勝（ペナント）確率。優勝%＝ワールドシリーズ制覇確率。", SMALL))

    P(PageBreak())
    P(Paragraph("1. ワールドシリーズ優勝確率", H2))
    P(img(os.path.join(FIG, "fig1_champ_odds.png"), 165))
    P(Paragraph("図1：優勝確率（赤=ア・リーグ / 青=ナ・リーグ, 括弧内=シードと勝利数）。", CAP))
    P(Paragraph(
        "優勝確率は地力（Elo）とシード（バイ・ホーム）で決まる。だが最上位でも確率は限定的で、"
        "『誰が勝ってもおかしくない』というポストシーズンの本質を数値が示す。", BODY))
    P(Paragraph("2. 各ラウンド到達確率", H2))
    P(img(os.path.join(FIG, "fig2_advancement.png"), 150))
    P(Paragraph("図2：DS/LCS/WS到達・優勝の確率（濃いほど高い）。1・2シードはDS到達100%（バイ）。", CAP))

    P(PageBreak())
    P(Paragraph("3. 地力（Elo）と優勝確率", H2))
    P(img(os.path.join(FIG, "fig3_elo_vs_champ.png"), 160))
    P(Paragraph("図3：Elo（地力）が高いほど優勝確率も高いが、短期決戦ゆえ最強でも上限は低い。", CAP))
    P(Paragraph(
        "Eloと優勝確率は正の関係にあるが、傾きは緩やか ―― 地力の差は大きな優位だが、"
        "5〜7試合のシリーズでは『取りこぼし』が頻繁に起こる。これがシミュレーションの核心的な示唆だ。", BODY))
    P(Paragraph("4. 結論と用途", H2))
    P(Paragraph(
        "● <b>確率で語る：</b>『優勝候補』を単一の予想でなく確率分布で示すことで、"
        "期待と不確実性を同時に伝えられる。", BULLET))
    P(Paragraph(
        "● <b>用途：</b>プレーオフ前の優勝オッズ、賭け市場との比較、"
        "フロントの意思決定（『今年勝ちにいく』価値の評価）などに使える。", BULLET))
    P(Spacer(1, 4))
    P(Paragraph("限界とデータ出典", H2))
    P(Paragraph(
        f"● 試合勝率はEloのみ（先発ローテ・故障・当該対戦の相性は未考慮）。Eloは全季1500開始の簡易版。"
        "ホームフィールドはシード規則で近似。これは<b>プレーオフ開始時点の事前確率</b>であり、"
        "実際の結果予測ではない（{:,}回の平均）。<br/>"
        "● データ：MLB Stats API（standings：実シード）＋ ../mlb-elo（game log→Elo）。"
        "生成：01_fetch → 02_analyze → 03_report。".format(res["n_sim"]), SMALL))
    doc.build(st); return out


def main():
    with open(os.path.join(DATA, "results_sim.json"), encoding="utf-8") as f:
        res = json.load(f)
    sans, serif = register_pdf_fonts()
    print("PDF:", build(res, sans, serif))


if __name__ == "__main__":
    main()
