# -*- coding: utf-8 -*-
"""03_report.py — Japanese PDF for the NPB style (Central vs Pacific, NPB vs MLB) analysis."""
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
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, HRFlowable, Table, TableStyle
    out = os.path.join(REPORT, "npb_league_style_report.pdf")
    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=17*mm, rightMargin=17*mm, topMargin=15*mm, bottomMargin=15*mm,
                            title="NPB 2024 Style", author="Utku Özdemir")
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

    def tbl():
        keys = list(res["central"].keys())
        header = ["指標", "セ・リーグ", "パ・リーグ", "MLB"]
        rows = [header]
        for k in keys:
            rows.append([k, f"{res['central'][k]}", f"{res['pacific'][k]}", f"{res['mlb'][k]}"])
        t = Table(rows, colWidths=[110, 90, 90, 90], repeatRows=1)
        t.setStyle(TableStyle([
            ("FONTNAME", (0, 0), (-1, -1), sans), ("FONTSIZE", (0, 0), (-1, -1), 9.5),
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(NAVY)), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("ALIGN", (1, 0), (-1, -1), "CENTER"), ("ALIGN", (0, 0), (0, -1), "LEFT"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#eef2f6")]),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#ccc")),
            ("TOPPADDING", (0, 0), (-1, -1), 3.4), ("BOTTOMPADDING", (0, 0), (-1, -1), 3.4)]))
        return t

    st = []; P = st.append
    P(Paragraph("NPB 2024 スタイル分析 ―― スモールベースボールの数値", H1))
    P(Paragraph("セ・リーグ vs パ・リーグ、そして NPB vs MLB の戦い方の違い", H2))
    P(Paragraph("データ：npb.jp（NPB 2024）＋ MLB Stats API（MLB 2024） &nbsp;|&nbsp; 作成：Utku Özdemir", SUB))
    P(HRFlowable(width="100%", thickness=1, color=colors.HexColor(NAVY), spaceBefore=6, spaceAfter=9))
    P(Paragraph("概要", H2))
    P(Paragraph(
        "日本野球は『スモールベースボール』―― バント・進塁打・接触重視 ―― で知られる。"
        "本分析はNPBのセ・パ両リーグのスタイルを比較し、さらにMLBと対比して、"
        "その違いを<b>数値で</b>裏づける。", BODY))
    P(Paragraph("主な発見：", BODY))
    P(Paragraph(
        f"● <b>バントはMLBの約{res['sh_ratio']:.0f}倍：</b>犠打/試合はNPB {res['npb_sh_pg']} vs MLB {res['mlb_sh_pg']}。"
        "『送りバント』はNPBの象徴的戦術で、MLBではほぼ絶滅。", BULLET))
    P(Paragraph(
        f"● <b>パワーは控えめ：</b>本塁打/試合はNPB約0.57 vs MLB {res['mlb']['本塁打/試合']} ―― "
        "MLBの約半分。球場・球・打撃思想の違いを反映。", BULLET))
    P(Paragraph(
        f"● <b>接触重視：</b>三振率はNPB約19% vs MLB {res['mlb']['三振率']*100:.0f}% ―― NPBの方が三振が少なく、"
        "『当てる』野球。", BULLET))
    P(Paragraph(
        f"● <b>意外：盗塁はMLBが上：</b>盗塁/試合はMLB {res['mlb']['盗塁/試合']} > NPB。"
        "MLBの2023年ルール改正で走塁が急増 ―― NPBの『スモールボール』は今や主に<b>バント</b>のこと。", BULLET))
    P(Paragraph(
        f"● <b>セ vs パ：</b>パ・リーグの方がやや得点・盗塁が多く（DH制の影響）、"
        f"セ・リーグはバントがやや多い。", BULLET))
    P(Spacer(1, 5))
    P(Paragraph("表：スタイル指標（1試合あたり）", H2))
    P(tbl())
    P(Paragraph("犠打=送りバント。三振率=三振/打席。NPBはチーム平均、MLBはリーグ平均。", SMALL))
    P(Spacer(1, 4))
    P(Paragraph("1. セ・リーグ vs パ・リーグ", H2))
    P(img(os.path.join(FIG, "fig1_cen_pac.png"), 165))
    P(Paragraph("図1：両リーグのスタイル指標（対数軸, 指標で単位が異なるため）。", CAP))

    P(Paragraph("2. スモールベースボール：NPB vs MLB", H2))
    P(img(os.path.join(FIG, "fig2_npb_vs_mlb.png"), 172))
    P(Paragraph("図2：犠打/試合（左）と盗塁/試合（右）。バントはNPB圧倒、盗塁はMLBが上。", CAP))
    P(Paragraph(
        "『スモールボール＝バント＋盗塁』というイメージだが、データは分解を促す。"
        "NPBはバントで突出する一方、盗塁ではMLB（ルール改正後）に及ばない。"
        "ステレオタイプを数値で更新できる好例だ。", BODY))
    P(Paragraph("3. パワー vs スピード（チーム別）", H2))
    P(img(os.path.join(FIG, "fig3_power_speed.png"), 155))
    P(Paragraph("図3：本塁打/試合 × 盗塁/試合。★=MLB平均。NPBはパワー軸で明確に下。", CAP))
    P(Paragraph("4. 結論", H2))
    P(Paragraph(
        "● <b>『当てて・送る』NPB vs 『振り抜く』MLB：</b>バント多・三振少・本塁打少がNPBの数値的特徴。", BULLET))
    P(Paragraph(
        "● <b>ステレオタイプの更新：</b>盗塁ではMLBが上回るなど、通説はデータで見直せる。", BULLET))
    P(Spacer(1, 4))
    P(Paragraph("限界とデータ出典", H2))
    P(Paragraph(
        "● リーグ集計の比較（球場・ボール・DH制・試合数143 vs 162の違いは正規化しきれない）。"
        "per-game化で試合数差は緩和。単季（2024）。<br/>"
        "● データ：npb.jp（NPBチーム打撃）＋ MLB Stats API（MLBリーグ打撃）。"
        "生成：01_fetch → 02_analyze → 03_report。", SMALL))
    doc.build(st); return out


def main():
    with open(os.path.join(DATA, "results_style.json"), encoding="utf-8") as f:
        res = json.load(f)
    sans, serif = register_pdf_fonts()
    print("PDF:", build(res, sans, serif))


if __name__ == "__main__":
    main()
