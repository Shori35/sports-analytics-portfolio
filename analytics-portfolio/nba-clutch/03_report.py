# -*- coding: utf-8 -*-
"""03_report.py — Japanese PDF for the NBA 2025-26 clutch reputation-vs-reality analysis."""
import os, json
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data")
FIG = os.path.join(HERE, "fig"); REPORT = os.path.join(HERE, "report"); os.makedirs(REPORT, exist_ok=True)
BLUE = "#1d4e89"; RED = "#c8102e"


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


def last(n):
    toks = [t for t in str(n).replace(".", "").split() if t not in {"Jr", "Sr", "II", "III", "IV"}]
    return toks[-1] if toks else str(n)


def build(res, sans, serif):
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import mm
    from reportlab.lib import colors
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, PageBreak, HRFlowable, Table, TableStyle
    out = os.path.join(REPORT, "nba_clutch_report.pdf")
    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=17*mm, rightMargin=17*mm, topMargin=15*mm, bottomMargin=15*mm,
                            title="NBA 2025-26 Clutch: Reputation vs Reality", author="Utku Özdemir")
    H1 = ParagraphStyle("H1", fontName=sans, fontSize=16.5, leading=21, textColor=colors.HexColor(BLUE), spaceAfter=4)
    H2 = ParagraphStyle("H2", fontName=sans, fontSize=13, leading=18, textColor=colors.HexColor(BLUE), spaceBefore=8, spaceAfter=5)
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

    def scorer_table():
        header = ["#", "選手", "T", "GP", "得点", "TS%", "通常TS%", "増減", "36分得点"]
        rows = [header]
        for i, r in enumerate(res["scorers"], 1):
            rows.append([str(i), last(r["PLAYER_NAME"]), r["TEAM_ABBREVIATION"], str(int(r["GP"])),
                         str(int(r["PTS"])), f"{r['clutch_ts']*100:.0f}", f"{r['over_ts']*100:.0f}",
                         f"{r['ts_delta']*100:+.0f}", f"{r['clutch_pts36']:.0f}"])
        t = Table(rows, colWidths=[22, 108, 34, 38, 48, 50, 58, 46, 60], repeatRows=1)
        t.setStyle(TableStyle([
            ("FONTNAME", (0, 0), (-1, -1), sans), ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(BLUE)), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("ALIGN", (2, 0), (-1, -1), "CENTER"), ("ALIGN", (0, 0), (0, -1), "CENTER"), ("ALIGN", (1, 0), (1, -1), "LEFT"),
            ("BACKGROUND", (0, 1), (-1, 1), colors.HexColor("#dbe6f3")),
            ("ROWBACKGROUNDS", (0, 2), (-1, -1), [colors.white, colors.HexColor("#f2f2f2")]),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#ccc")),
            ("TOPPADDING", (0, 0), (-1, -1), 3.2), ("BOTTOMPADDING", (0, 0), (-1, -1), 3.2)]))
        return t

    lt = res["league_ts"] * 100
    st = []; P = st.append
    P(Paragraph("NBA 2025-26 『クラッチ』の実像 ―― 評判 vs 現実", H1))
    P(Paragraph("残り5分・5点差以内 ―― 誰が本当に勝負所で決めているのか", H2))
    P(Paragraph(f"データ：stats.nba.com（nba_api, クラッチ＝Last 5 Min・±5点） &nbsp;|&nbsp; "
                f"対象：{res['n_qual']}名（クラッチ試投≥{res['min_clutch_fga']}本） &nbsp;|&nbsp; 作成：Utku Özdemir", SUB))
    P(HRFlowable(width="100%", thickness=1, color=colors.HexColor(BLUE), spaceBefore=6, spaceAfter=9))
    P(Paragraph("概要（エグゼクティブ・サマリー）", H2))
    P(Paragraph(
        "『クラッチ』は語られ方が大きい割に、感覚で評価されがちだ。本分析は勝負所（残り5分・"
        "5点差以内）の得点を、<b>量（託される度合い）</b>と<b>効率（TS%＝真の得点効率）</b>の"
        "2軸で分解し、さらに各選手の<b>通常時に対するTS%の増減</b>で『上げる/縮む』を可視化した。", BODY))
    P(Paragraph("主な発見：", BODY))
    P(Paragraph(
        f"● <b>本物のクラッチ得点源：</b>{last(res['scorers'][0]['PLAYER_NAME'])} は勝負所で "
        f"{int(res['scorers'][0]['PTS'])}点を TS {res['scorers'][0]['clutch_ts']*100:.0f}%（リーグ平均 {lt:.0f}%）で叩き出す。"
        "『量も効率も高い』右上象限が真のトップ層。", BULLET))
    P(Paragraph(
        "● <b>『上げる』選手：</b>" +
        "、".join(f"{last(r['PLAYER_NAME'])}（{r['ts_delta']*100:+.0f}pt）" for r in res["elevate"][:3]) +
        " は通常より勝負所でむしろ効率が上がる。", BULLET))
    P(Paragraph(
        "● <b>『縮む』選手：</b>" +
        "、".join(f"{last(r['PLAYER_NAME'])}（{r['ts_delta']*100:+.0f}pt）" for r in res["shrink"][:3]) +
        " は名前は大きいが勝負所で効率を落とす ―― 評判と現実のギャップ。", BULLET))
    P(Paragraph(
        "● <b>『量≠質』：</b>クラッチで多く撃つこと自体は価値ではない。撃つが決まらない（赤）タイプは、"
        "チームの勝負所オフェンスの再設計余地を示す。", BULLET))
    P(Spacer(1, 5))
    P(Paragraph("表1：クラッチ総得点 上位12（2025-26）", H2))
    P(scorer_table())
    P(Paragraph(f"TS%（True Shooting）＝得点÷(2×(FGA+0.44×FTA))。増減＝クラッチTS%−通常TS%。"
                f"36分得点＝クラッチ時間の得点ペース。リーグ平均TS {lt:.1f}%。", SMALL))

    P(PageBreak())
    P(Paragraph("1. クラッチの実像：量 × 効率", H2))
    P(img(os.path.join(FIG, "fig1_clutch_map.png"), 170))
    P(Paragraph("図1：横軸=クラッチ得点量(36分換算)、縦軸=クラッチTS%。円の大きさ=クラッチ総得点。破線=リーグ平均TS/量の中央値。", CAP))
    P(Paragraph(
        "右上（緑）＝『託されて、かつ決める』本物のクラッチ。右下（赤）＝撃つが効率が伴わない。"
        "左上（金）＝効率は高いが主役ではない。左下（灰）＝控えめ。"
        "スター選手でも右下に沈む例があり、『クラッチ＝スター』という直感を検証できる。", BODY))
    P(Paragraph("2. 『上げる』選手 vs 『縮む』選手", H2))
    P(img(os.path.join(FIG, "fig2_elevate_shrink.png"), 165))
    P(Paragraph("図2：クラッチTS%−通常TS%（ポイント）。緑=勝負所で効率が上がる、赤=下がる。括弧内は 通常%→クラッチ%。", CAP))

    P(PageBreak())
    P(Paragraph("3. クラッチ総得点ランキング", H2))
    P(img(os.path.join(FIG, "fig3_clutch_scorers.png"), 165))
    P(Paragraph("図3：クラッチ総得点 上位15。色は図1の効率バケツに対応。", CAP))
    P(Paragraph(
        "得点量のリーダーが必ずしも効率のリーダーではない。総得点（＝信頼と機会）と TS%（＝結果）を"
        "併せて見ることで、『勝負所で本当に頼れる選手』と『量は多いが効率が課題の選手』を切り分けられる。", BODY))
    P(Paragraph("4. 結論", H2))
    P(Paragraph(
        "● <b>クラッチは量×効率で見る：</b>「たくさん撃つ」ことと「決める」ことは別。"
        "右上象限の選手こそ、勝負所で価値を生む。", BULLET))
    P(Paragraph(
        "● <b>評判と現実にはギャップがある：</b>一部のスターは勝負所で効率を落とし（縮む）、"
        "逆に地味な選手が効率を上げる（上げる）。サンプルは小さいため単季の傾向として扱うべき。", BULLET))
    P(Spacer(1, 4))
    P(Paragraph("限界とデータ出典", H2))
    P(Paragraph(
        f"● クラッチ定義＝残り5分・5点差以内（stats.nba.com標準）。サンプルが小さく（1試合数分）、"
        f"年ごとの変動が大きい ―― 単季のクラッチTS%は『才能』より『分散』を多く含む点に注意。"
        f"対象はクラッチ試投≥{res['min_clutch_fga']}本の{res['n_qual']}名。<br/>"
        "● データ：stats.nba.com（nba_api: leaguedashplayerclutch, leaguedashplayerstats, Base/Totals）。"
        "生成：01_fetch → 02_analyze → 03_report。", SMALL))
    doc.build(st); return out


def main():
    with open(os.path.join(DATA, "results_clutch.json"), encoding="utf-8") as f:
        res = json.load(f)
    sans, serif = register_pdf_fonts()
    print("PDF:", build(res, sans, serif))


if __name__ == "__main__":
    main()
