# -*- coding: utf-8 -*-
"""03_report.py — Japanese PDF for the Alperen Şengün 2025-26 deep-dive."""
import os, json
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data")
FIG = os.path.join(HERE, "fig"); REPORT = os.path.join(HERE, "report"); os.makedirs(REPORT, exist_ok=True)
RED = "#c8102e"; NAVY = "#1f3b57"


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
    out = os.path.join(REPORT, "sengun_deep_dive_report.pdf")
    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=17*mm, rightMargin=17*mm, topMargin=15*mm, bottomMargin=15*mm,
                            title="Alperen Sengun 2025-26 Deep Dive", author="Utku Özdemir")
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

    def cmp_table():
        header = ["選手", "得点", "アシスト", "リバウンド", "AST%", "USG%", "TS%"]
        rows = [header]
        for r in res["comparison"]:
            rows.append([r["jp"], f"{r['PTS']:.1f}", f"{r['AST']:.1f}", f"{r['REB']:.1f}",
                         f"{r['AST_PCT']*100:.0f}", f"{r['USG_PCT']*100:.0f}", f"{r['TS_PCT']*100:.0f}"])
        t = Table(rows, colWidths=[110, 55, 66, 74, 52, 52, 52], repeatRows=1)
        t.setStyle(TableStyle([
            ("FONTNAME", (0, 0), (-1, -1), sans), ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(RED)), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("ALIGN", (1, 0), (-1, -1), "CENTER"), ("ALIGN", (0, 0), (0, -1), "LEFT"),
            ("BACKGROUND", (0, 1), (-1, 1), colors.HexColor("#fde8ea")),
            ("ROWBACKGROUNDS", (0, 2), (-1, -1), [colors.white, colors.HexColor("#f2f2f2")]),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#ccc")),
            ("TOPPADDING", (0, 0), (-1, -1), 3.3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3.3)]))
        return t

    def similar_table():
        header = ["類似選手（kNN）", "距離", "得点", "アシスト", "リバウンド", "AST%", "TS%"]
        rows = [header]
        for r in res.get("similar", [])[:6]:
            nm = r["name"].split()[-1] if len(r["name"].split()) > 1 else r["name"]
            rows.append([nm, f"{r['dist']:.2f}", f"{r['PTS']:.1f}", f"{r['AST']:.1f}",
                         f"{r['REB']:.1f}", f"{r['AST_PCT']*100:.0f}", f"{r['TS_PCT']*100:.0f}"])
        t = Table(rows, colWidths=[130, 46, 55, 66, 74, 48, 48], repeatRows=1)
        t.setStyle(TableStyle([
            ("FONTNAME", (0, 0), (-1, -1), sans), ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(NAVY)), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("ALIGN", (1, 0), (-1, -1), "CENTER"), ("ALIGN", (0, 0), (0, -1), "LEFT"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f2f2f2")]),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#ccc")),
            ("TOPPADDING", (0, 0), (-1, -1), 3.3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3.3)]))
        return t

    s = res["sengun"]; oo = res["onoff"]
    sims = res.get("similar", [])
    sim_names = "・".join(c["name"].split()[-1] for c in sims[:4]) if sims else ""
    st = []; P = st.append
    P(Paragraph("アルペレン・シェングン 2025-26 徹底分析", H1))
    P(Paragraph("ヒューストンの司令塔センター ―― 『パスを捌くビッグマン』の価値と伸びしろ", H2))
    P(Paragraph(f"データ：stats.nba.com（nba_api、{s['gp']}試合・{s['min']:.0f}分/試合） &nbsp;|&nbsp; 作成：Utku Özdemir", SUB))
    P(HRFlowable(width="100%", thickness=1, color=colors.HexColor(RED), spaceBefore=6, spaceAfter=9))
    P(Paragraph("概要（エグゼクティブ・サマリー）", H2))
    P(Paragraph(
        f"トルコ代表のアルペレン・シェングンは、ヒューストンの攻撃の中心を担う"
        f"<b>ポイント・センター</b>。2025-26は {s['pts']:.1f}点 {s['ast']:.1f}アシスト "
        f"{s['reb']:.1f}リバウンド、USG {s['usg']*100:.0f}%・AST {s['ast_pct']*100:.0f}%と、"
        "<b>ビッグマンとしては異例の高アシスト</b>を記録した。", BODY))
    P(Paragraph("主な発見：", BODY))
    P(Paragraph(
        f"● <b>エリートの万能ビッグ：</b>得点80・アシスト87・リバウンド92・ブロック90"
        "パーセンタイル（主力内）。ボールを持ち、捌き、守るオールラウンダー。", BULLET))
    P(Paragraph(
        f"● <b>司令塔としての希少性：</b>AST% {s['ast_pct']*100:.0f}%（84パーセンタイル）は"
        "ガード級。ヨキッチとサボニスの中間に位置する『高使用×高アシスト』の稀少なビッグ。", BULLET))
    P(Paragraph(
        f"● <b>伸びしろ＝効率：</b>TS% {s['ts']*100:.0f}% はリーグ30パーセンタイルと平均以下。"
        "量とプレーメイクは一流だが、決定効率が次の課題（ただし試合ログの信頼区間は広い＝不確実）。", BULLET))
    if sim_names:
        P(Paragraph(
            f"● <b>データ駆動の類似像＝『ポイント・フォワード』：</b>プロフィールを標準化した最近傍(kNN)は "
            f"<b>{sim_names}</b> 型 ―― 伝統的センターより、ボールを持つ大型フォワード群に近い"
            "（恣意的な比較でなく数値上の隣人）。", BULLET))
    P(Paragraph(
        f"● <b>On/Off（要注意の示唆）：</b>出場時は攻撃が向上（{oo['on']['off']}→ベンチ時{oo['off']['off']}）"
        f"する一方、チームのNetはベンチ時の方が高い（ON {oo['on']['net']:+.1f} / OFF {oo['off']['net']:+.1f}）。"
        "差は主に守備で、彼は<b>攻撃エンジンだが守備は伸びしろ</b>（On/Offは文脈依存で断定不可）。", BULLET))
    P(Spacer(1, 5))
    P(Paragraph("表1：プレーメイキング・ビッグ比較", H2))
    P(cmp_table())

    P(PageBreak())
    P(Paragraph("1. プロフィール（主力内パーセンタイル ＋ 信頼区間）", H2))
    P(img(os.path.join(FIG, "fig1_profile.png"), 165))
    P(Paragraph(f"図1：主力内パーセンタイル。ひげ＝{res.get('n_games', 72)}試合ログのブートストラップ95%CI"
                "（箱スコアから計算できる指標のみ）。", CAP))
    P(Paragraph(
        "得点・アシスト・リバウンド・ブロックは<b>狭い信頼区間で確実に上位</b>。一方 TS%（効率）は"
        "点推定で30パーセンタイル、しかも区間が広く（不確実だが概ね平均以下）、スティールも不安定。"
        "『量と多才さ』は堅く一流、『決定効率』が伸びしろ ―― 不確実性まで含めて読む。", BODY))
    P(Paragraph("2. 類似選手：恣意的比較 vs データ駆動(kNN)", H2))
    P(img(os.path.join(FIG, "fig2_bigs.png"), 168))
    P(Paragraph("図2：伝統的な『プレーメイキング・ビッグ』比較（シェングン vs ヨキッチ vs サボニス）。各指標は独立軸。", CAP))
    P(Paragraph(
        "上の3人は直感的な比較だが、恣意的でもある。そこで全主力を8指標で標準化し、"
        "シェングンに<b>数値上最も近い選手（最近傍kNN）</b>を客観的に抽出した（下表）。", BODY))
    P(Paragraph("表2：データ駆動の類似選手（標準化プロフィールの最近傍）", H2))
    P(similar_table())
    P(Paragraph(
        "興味深いことに、隣人は伝統的センターではなく<b>ボールを持つ大型フォワード</b>（ポイント・フォワード）"
        "が中心。シェングンの本質が『捌く大型プレーメーカー』であることを、恣意性なく裏づける。", SMALL))

    P(PageBreak())
    P(Paragraph("3. 『高使用×高アシスト』の希少性", H2))
    P(img(os.path.join(FIG, "fig4_usg_ast.png"), 160))
    P(Paragraph("図3：USG%（ボール保持量）× AST%（捌く量）。右上ほど『主役かつ司令塔』。", CAP))
    P(Paragraph(
        "右上の象限に入るビッグは極めて少ない。シェングンはヨキッチに次ぐ位置におり、"
        "『得点源でありながらチームの起点にもなる』現代的なセンター像を体現する。", BODY))

    P(PageBreak())
    P(Paragraph("4. ヒューストン On/Off", H2))
    P(img(os.path.join(FIG, "fig3_onoff.png"), 150))
    P(Paragraph("図4：シェングン出場時(ON) vs ベンチ時(OFF)のチーム・レーティング。", CAP))
    P(Paragraph(
        f"攻撃はON時に向上（{oo['on']['off']} vs {oo['off']['off']}）＝攻撃の生命線。"
        f"一方で守備はON時に悪化（被{oo['on']['def']} vs {oo['off']['def']}）し、"
        "総合Netはベンチ時が上。守備面の改善が、彼と（チーム）が次の段階へ進む鍵。"
        "（On/Offは併用選手・相手の質に依存し、因果ではない点に注意。）", BODY))
    P(Paragraph("5. 結論", H2))
    P(Paragraph(
        "● シェングンは<b>エリートの若きポイント・センター</b>：得点・プレーメイク・"
        "リバウンド・リムプロテクトを高水準で兼備。", BULLET))
    P(Paragraph(
        "● <b>次の一歩＝効率（TS%）と守備インパクト</b>。ここが伸びれば、"
        "ヨキッチ型のオールNBA級ビッグに近づく。", BULLET))
    P(Spacer(1, 4))
    P(Paragraph("限界とデータ出典", H2))
    P(Paragraph(
        "● パーセンタイルは主力（GP≥40・24分以上、166名）内。パーセンタイルの95%CIは"
        f"シェングンの{res.get('n_games', 72)}試合ログを再標本化（箱スコア由来指標のみ）。"
        "類似選手は8指標を標準化したユークリッド最近傍。On/Offは記述的で併用・相手・"
        "サンプルに依存（因果ではない）。単一シーズン。<br/>"
        "● データ：stats.nba.com（nba_api: leaguedashplayerstats Base/Advanced, "
        "teamplayeronoffdetails, playergamelog）。生成：01_fetch → 02_analyze → 03_report。", SMALL))
    doc.build(st); return out


def main():
    with open(os.path.join(DATA, "results_sengun.json"), encoding="utf-8") as f:
        res = json.load(f)
    sans, serif = register_pdf_fonts()
    print("PDF:", build(res, sans, serif))


if __name__ == "__main__":
    main()
