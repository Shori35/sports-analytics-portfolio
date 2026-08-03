# -*- coding: utf-8 -*-
"""03_report.py — Japanese PDF for the MLB 2026 fielding (OAA) analysis."""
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
    out = os.path.join(REPORT, "mlb_fielding_oaa_report.pdf")
    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=17*mm, rightMargin=17*mm, topMargin=15*mm, bottomMargin=15*mm,
                            title="MLB 2026 Fielding (OAA)", author="Utku Özdemir")
    H1 = ParagraphStyle("H1", fontName=sans, fontSize=16.5, leading=21, textColor=colors.HexColor(NAVY), spaceAfter=4)
    H2 = ParagraphStyle("H2", fontName=sans, fontSize=13, leading=18, textColor=colors.HexColor(NAVY), spaceBefore=8, spaceAfter=5)
    SUB = ParagraphStyle("SUB", fontName=serif, fontSize=10.5, leading=15, textColor=colors.HexColor("#444"))
    BODY = ParagraphStyle("BODY", fontName=serif, fontSize=10.2, leading=16.3, wordWrap="CJK", spaceAfter=6, alignment=4)
    BULLET = ParagraphStyle("B", fontName=serif, fontSize=10.2, leading=15.8, wordWrap="CJK", leftIndent=12, spaceAfter=3)
    SMALL = ParagraphStyle("S", fontName=serif, fontSize=8.5, leading=12.3, wordWrap="CJK", textColor=colors.HexColor("#666"))
    CAP = ParagraphStyle("C", fontName=serif, fontSize=8.5, leading=12, textColor=colors.HexColor("#666"), alignment=1, spaceBefore=2, spaceAfter=8)

    def img(p, wmm, hmm=228):
        ir = Image(str(p)); iw, ih = ir.drawWidth, ir.drawHeight
        w = wmm*mm; h = ih*(w/iw)
        if h > hmm*mm:
            h = hmm*mm; w = iw*(h/ih)
        ir.drawWidth, ir.drawHeight = w, h; return ir

    def top_table():
        header = ["#", "選手", "Pos", "チーム", "OAA", "失点防止", "実成功率", "推定"]
        rows = [header]
        for i, r in enumerate(res["top"][:10], 1):
            rows.append([str(i), r["name"], r["pos"], r["team"], f"{int(r['oaa']):+d}",
                         f"{int(r['frp']):+d}", f"{r['act']:.0f}%", f"{r['exp']:.0f}%"])
        t = Table(rows, colWidths=[22, 138, 38, 86, 46, 56, 58, 46], repeatRows=1)
        t.setStyle(TableStyle([
            ("FONTNAME", (0, 0), (-1, -1), sans), ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(NAVY)), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("ALIGN", (2, 0), (-1, -1), "CENTER"), ("ALIGN", (0, 0), (0, -1), "CENTER"), ("ALIGN", (1, 0), (1, -1), "LEFT"),
            ("BACKGROUND", (0, 1), (-1, 1), colors.HexColor("#d7e0ec")),
            ("ROWBACKGROUNDS", (0, 2), (-1, -1), [colors.white, colors.HexColor("#f2f2f2")]),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#ccc")),
            ("TOPPADDING", (0, 0), (-1, -1), 3.2), ("BOTTOMPADDING", (0, 0), (-1, -1), 3.2)]))
        return t

    ss_spread = res["pos_spread"].get("SS"); f1_spread = res["pos_spread"].get("1B")
    st = []; P = st.append
    P(Paragraph("MLB 2026 守備分析 ―― Outs Above Average (OAA)", H1))
    P(Paragraph("見過ごされる価値：グラブで防ぐ失点を測る", H2))
    P(Paragraph(f"データ：Baseball Savant / Statcast（OAAリーダーボード, {res['year']}） &nbsp;|&nbsp; "
                f"規定守備者 {res['n_fielders']}名（捕手を除く） &nbsp;|&nbsp; 作成：Utku Özdemir", SUB))
    P(HRFlowable(width="100%", thickness=1, color=colors.HexColor(NAVY), spaceBefore=6, spaceAfter=9))
    P(Paragraph("概要（エグゼクティブ・サマリー）", H2))
    P(Paragraph(
        "打撃や投球に比べ、守備は伝統的に軽視されてきた（失策数は運と記録者次第）。"
        "Statcastの<b>OAA（Outs Above Average）</b>は、各打球の捕球難易度をトラッキングで推定し、"
        "『平均的な野手なら何アウトか』に対する<b>実際のアウト上乗せ数</b>を測る。"
        "本分析はこれで2026年の守備価値を可視化した。", BODY))
    P(Paragraph("主な発見：", BODY))
    P(Paragraph(
        f"● <b>最高のグラブ：</b>{res['top'][0]['name']}（{res['top'][0]['pos']}）が OAA "
        f"{int(res['top'][0]['oaa']):+d}・失点防止 {int(res['top'][0]['frp']):+d}点でリーグ最高。"
        "守備だけで数点をチームにもたらす。", BULLET))
    P(Paragraph(
        f"● <b>守備価値はポジション依存：</b>OAAの散らばりはショート（σ={ss_spread}）が最大、"
        f"一塁（σ={f1_spread}）が最小。<b>『中央』（SS/CF/2B）ほど守備が優劣を分ける</b>ため、"
        "守備型選手の価値はポジションで大きく変わる。", BULLET))
    P(Paragraph(
        "● <b>OAAの仕組み＝期待 vs 実際：</b>難しい打球（低い期待成功率）を平均以上に処理する野手が"
        "プラスOAAになる。失策率では見えない『到達範囲(range)』の価値を捉える。", BULLET))
    P(Paragraph(
        "● <b>実務含意：</b>OAAは失点（runs prevented）に換算でき、打撃のwRC+等と同じ土俵で"
        "選手を総合評価できる ―― ロースター構築・守備位置最適化の材料になる。", BULLET))
    P(Spacer(1, 5))
    P(Paragraph("表1：OAA 上位10（2026, 守備の名手）", H2))
    P(top_table())
    P(Paragraph("OAA=平均比アウト数。失点防止=fielding runs prevented（点）。"
                "実成功率=実際のアウト率、推定=打球難易度から期待されるアウト率。", SMALL))

    P(PageBreak())
    P(Paragraph("1. 守備の名手とワースト", H2))
    P(img(os.path.join(FIG, "fig1_best_worst.png"), 165))
    P(Paragraph("図1：OAA上位15＆下位8。色=ポジション。括弧内=失点防止(点)。", CAP))
    P(Paragraph(
        "上位にはショート・センター・セカンドが多い一方、下位にも同ポジションが並ぶ。"
        "これは中央の守備が『上手い/下手』の差を最も生むことの裏返しである。", BODY))
    P(Paragraph("2. 守備価値はポジションで違う", H2))
    P(img(os.path.join(FIG, "fig2_by_position.png"), 165))
    P(Paragraph("図2：ポジション別OAA分布（点=選手, 太線=中央値, σ=標準偏差）。散らばりが大きいほど守備が差になる。", CAP))

    P(PageBreak())
    P(Paragraph("3. OAAの仕組み：期待アウト率 vs 実際", H2))
    P(img(os.path.join(FIG, "fig3_expected_vs_actual.png"), 150))
    P(Paragraph("図3：横=打球難易度から期待されるアウト率、縦=実際。対角線より上＝平均以上に処理（プラスOAA）。", CAP))
    P(Paragraph(
        "OAAは『同じ難易度の打球を、平均的な野手と比べてどれだけアウトにできたか』。"
        "対角線からの距離が守備の上乗せ分であり、これを季間で積み上げたものが各選手のOAAになる。", BODY))
    P(Paragraph("4. 結論", H2))
    P(Paragraph(
        "● <b>守備は測れる、そして点になる：</b>OAAは失策率が捉えられない到達範囲を数値化し、"
        "失点防止（点）としてチーム価値に直結する。", BULLET))
    P(Paragraph(
        "● <b>ポジション文脈が鍵：</b>同じ+10 OAAでも、SS/CFの+10は1B/LFの+10より希少で価値が高い。"
        "守備評価は必ずポジションの難易度と併せて読む。", BULLET))
    P(Spacer(1, 4))
    P(Paragraph("限界とデータ出典", H2))
    P(Paragraph(
        "● 捕手は対象外（フレーミング／ブロッキングは別指標）。OAAはトラッキング推定に依存し、"
        "守備機会数・打球分布・シフトの影響を受ける。単一シーズン（進行中）で、規定到達者のみ。<br/>"
        "● データ：Baseball Savant（leaderboard/outs_above_average, type=Fielder, 2026, 規定）。"
        "生成：01_fetch → 02_analyze → 03_report。", SMALL))
    doc.build(st); return out


def main():
    with open(os.path.join(DATA, "results_oaa.json"), encoding="utf-8") as f:
        res = json.load(f)
    sans, serif = register_pdf_fonts()
    print("PDF:", build(res, sans, serif))


if __name__ == "__main__":
    main()
