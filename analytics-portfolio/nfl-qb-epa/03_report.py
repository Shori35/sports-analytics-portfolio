# -*- coding: utf-8 -*-
"""03_report.py — Japanese PDF for the NFL 2025 QB EPA/CPOE analysis."""
import os, json
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data")
FIG = os.path.join(HERE, "fig"); REPORT = os.path.join(HERE, "report"); os.makedirs(REPORT, exist_ok=True)
NAVY = "#013369"; RED = "#D50A0A"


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


def label(n):
    return n.split(".")[-1] if "." in str(n) else str(n)


def build(res, sans, serif):
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import mm
    from reportlab.lib import colors
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, PageBreak, HRFlowable, Table, TableStyle
    out = os.path.join(REPORT, "nfl_qb_epa_report.pdf")
    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=17*mm, rightMargin=17*mm, topMargin=15*mm, bottomMargin=15*mm,
                            title="NFL 2025 QB Efficiency (EPA/CPOE)", author="Utku Özdemir")
    H1 = ParagraphStyle("H1", fontName=sans, fontSize=16.5, leading=21, textColor=colors.HexColor(NAVY), spaceAfter=4)
    H2 = ParagraphStyle("H2", fontName=sans, fontSize=13, leading=18, textColor=colors.HexColor(NAVY), spaceBefore=8, spaceAfter=5)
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

    def qb_table():
        header = ["#", "QB", "チーム", "DB", "EPA/DB", "CPOE", "成功率", "TD", "INT"]
        rows = [header]
        for i, r in enumerate(res["top"], 1):
            rows.append([str(i), label(r["name"]), r["posteam"], str(int(r["db"])),
                         f"{r['epa']:.3f}", f"{r['cpoe']:+.1f}", f"{r['success']*100:.0f}%",
                         str(int(r["td"])), str(int(r["intc"]))])
        t = Table(rows, colWidths=[24, 92, 52, 44, 62, 52, 56, 40, 40], repeatRows=1)
        t.setStyle(TableStyle([
            ("FONTNAME", (0, 0), (-1, -1), sans), ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(NAVY)), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("ALIGN", (2, 0), (-1, -1), "CENTER"), ("ALIGN", (0, 0), (0, -1), "CENTER"), ("ALIGN", (1, 0), (1, -1), "LEFT"),
            ("BACKGROUND", (0, 1), (-1, 1), colors.HexColor("#d9e2ef")),
            ("ROWBACKGROUNDS", (0, 2), (-1, -1), [colors.white, colors.HexColor("#f2f2f2")]),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#ccc")),
            ("TOPPADDING", (0, 0), (-1, -1), 3.2), ("BOTTOMPADDING", (0, 0), (-1, -1), 3.2)]))
        return t

    st = []; P = st.append
    P(Paragraph("NFL 2025 QB効率分析 ―― EPA と CPOE", H1))
    P(Paragraph("『価値』と『正確性』でクォーターバックを測る ―― 誰が本物のエリートか", H2))
    P(Paragraph(f"データ：nflverse（nfl_data_py, {res['season']}レギュラーシーズン play-by-play） &nbsp;|&nbsp; "
                f"対象：{res['n_qual']}名（≥{res['min_db']}ドロップバック） &nbsp;|&nbsp; 作成：Utku Özdemir", SUB))
    P(HRFlowable(width="100%", thickness=1, color=colors.HexColor(NAVY), spaceBefore=6, spaceAfter=9))
    P(Paragraph("概要（エグゼクティブ・サマリー）", H2))
    P(Paragraph(
        "NFLの現代的な選手評価は、伝統的な『パスヤード』や『パサーレイティング』ではなく、"
        "<b>EPA（期待得点added＝1プレーが得点期待値をどれだけ動かしたか）</b>と "
        "<b>CPOE（completion % over expected＝状況を考慮した『期待を上回る正確性』）</b>を軸にする。"
        "本分析はこの2軸でQBを分類し、『価値』と『正確性』の関係を定量化した。", BODY))
    P(Paragraph("主な発見：", BODY))
    P(Paragraph(
        f"● <b>正確性は価値の土台：</b>CPOE と EPA/ドロップバックの相関は <b>r={res['corr_epa_cpoe']}</b>"
        f"（R²={res['r2']}）。QBの価値の約{int(res['r2']*100)}%は『期待を上回る正確性』で説明できる。", BULLET))
    P(Paragraph(
        f"● <b>2025のエリート：</b>{label(res['top'][0]['name'])}（{res['top'][0]['posteam']}）が "
        f"EPA/DB {res['top'][0]['epa']:.3f}・CPOE {res['top'][0]['cpoe']:+.1f} で頭一つ抜ける。"
        "『正確 × 高価値』の右上象限に位置する真のトップ層。", BULLET))
    P(Paragraph(
        "● <b>正確性を超える価値：</b>マホームズやC.ウィリアムズらは CPOE（純粋な正確性）は平均以下でも "
        "EPA は高い ―― ディープボール、スキーム、YAC（キャッチ後の獲得）、機動力で"
        "『正確性以上の価値』を生む別タイプのエリート。", BULLET))
    P(Paragraph(
        "● <b>ただし順位は不確実：</b>EPAランキングのブートストラップ95%CIは広く重なり、"
        "スプリットハーフ信頼性でも<b>成功率が最も再現的・CPOEは意外に不安定</b> ―― "
        "細かい順位差を過信せず、幅を持って読むべき（第2・4章）。", BULLET))
    P(Spacer(1, 5))
    P(Paragraph("表1：EPA/ドロップバック 上位10（2025 レギュラーシーズン）", H2))
    P(qb_table())
    P(Paragraph("DB=ドロップバック（パス企図＋サック）。EPA/DB=1ドロップバックあたり期待得点added。"
                "CPOE=期待を上回る完成率(%)。成功率=EPA>0のプレー割合。", SMALL))

    P(PageBreak())
    P(Paragraph("1. QB価値マップ：EPA × CPOE", H2))
    P(img(os.path.join(FIG, "fig1_quadrant.png"), 170))
    P(Paragraph("図1：横軸=EPA/ドロップバック（価値）、縦軸=CPOE（正確性）。破線=リーグ平均で4象限に分割。", CAP))
    P(Paragraph(
        "右上（緑）＝正確かつ高価値の『エリート』。右下（紺）＝正確性は平均以下でも価値を出す"
        "『正確性を超える』タイプ（深投・スキーム・機動力）。左上（金）＝正確だが価値が低い"
        "（安全なチェックダウン中心）。左下（赤）＝不振。", BODY))
    P(Paragraph("2. 効率ランキング ＋ 信頼区間", H2))
    P(img(os.path.join(FIG, "fig2_epa_rank.png"), 165))
    P(Paragraph("図2：上位15名のEPA/DBとプレー再標本ブートストラップ95%CI。色は図1の象限に対応。", CAP))
    P(Paragraph(
        "重要な但し書き：信頼区間は<b>広く、大きく重なる</b>。1シーズン数百プレーのEPAは誤差が大きく、"
        "『1位 vs 5位』のような細かい順位差を実力差と読むのは危険 ―― ランキングは幅を持って解釈する。", BODY))

    P(PageBreak())
    P(Paragraph("3. 『正確性』は『価値』をどれだけ説明するか", H2))
    P(img(os.path.join(FIG, "fig3_regression.png"), 170))
    P(Paragraph("図3：CPOE→EPA の回帰。緑=回帰線より上振れ（正確性以上に稼ぐ）、赤=下振れ。", CAP))
    P(Paragraph(
        f"回帰の R²={res['r2']} は『正確性が価値の主要因だが、全てではない』ことを示す。"
        "残差（回帰線からの上下）が、そのQBのプレースタイル ―― 深いパス、YAC creation、"
        "機動力、サック回避の巧拙 ―― を映す。", BODY))
    rl = res["reliability"]
    P(Paragraph("4. どの指標が『実力』か：シーズン内の再現性", H2))
    P(img(os.path.join(FIG, "fig4_reliability.png"), 158))
    P(Paragraph("図4：偶数/奇数プレーで各QBを2分割し、両半分の相関からスプリットハーフ信頼性（Spearman-Brown補正）を算出。", CAP))
    P(Paragraph(
        f"どの指標を『実力』として信じるべきか？ プレーを偶数/奇数に分け、同一シーズン内で再現するかを測った。"
        f"結果は直感に反する：<b>最も安定なのは成功率（{rl['success']['reliability']:.2f}）</b>、EPA/DBは中程度"
        f"（{rl['EPA/db']['reliability']:.2f}）、そして<b>CPOE は最も不安定（{rl['CPOE']['reliability']:.2f}）</b>。"
        "『正確性(CPOE)は安定した技術』という通説に反し、単一シーズンのCPOEはノイズが大きく、"
        "その順位は当てにしづらい ―― <b>指標ごとに信頼度が違う</b>ことを踏まえて読む必要がある。", BODY))

    P(PageBreak())
    P(Paragraph("5. 結論", H2))
    P(Paragraph(
        "● <b>2軸で見る：</b>EPA（価値）だけでも CPOE（正確性）だけでも不十分。"
        "両者の位置関係がQBのタイプを語る。", BULLET))
    P(Paragraph(
        f"● <b>順位は幅で読む：</b>EPAランキングのCIは広く重なり、成功率が最も再現的"
        f"（{rl['success']['reliability']:.2f}）でCPOEは意外に不安定（{rl['CPOE']['reliability']:.2f}）。"
        "点推定の細かい順位差より、幅・再現性を踏まえた評価が実務的。", BULLET))
    P(Spacer(1, 4))
    P(Paragraph("限界とデータ出典", H2))
    P(Paragraph(
        "● ドロップバック＝パス企図＋サック（スクランブルは passer 不記載のため除外）。"
        "対象はレギュラーシーズンで≥{}DBの{}名。EPA/CPOEは nflfastR モデルによる推定値で、"
        "OL・レシーバー・対戦相手・スキームの影響を完全には分離しない（QB個人の純粋な能力ではない）。単一シーズン。<br/>"
        "● 不確実性：EPA/DBのCIはプレー再標本ブートストラップ（4,000反復）。再現性は偶数/奇数プレー"
        "分割のスプリットハーフ（Spearman-Brown補正）。<br/>"
        "● データ：nflverse / nfl_data_py（import_pbp_data, {}）。生成：01_fetch → 02_analyze → 03_report。".format(
            res["min_db"], res["n_qual"], res["season"]), SMALL))
    doc.build(st); return out


def main():
    with open(os.path.join(DATA, "results_nfl.json"), encoding="utf-8") as f:
        res = json.load(f)
    sans, serif = register_pdf_fonts()
    print("PDF:", build(res, sans, serif))


if __name__ == "__main__":
    main()
