# -*- coding: utf-8 -*-
"""
03_report.py — Japanese PDF for the MLB 2026 pitcher skill-vs-luck (ERA vs xERA) analysis.
Reads data/results_pitcher.json + fig/*.png, writes report/mlb_pitcher_luck_report.pdf.
"""
import os, json
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
FIG = os.path.join(HERE, "fig")
REPORT = os.path.join(HERE, "report")
os.makedirs(REPORT, exist_ok=True)

NAVY = "#1f3b57"; RED = "#c0453b"; BLUE = "#2c6fbb"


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


def watch_table(res, sans):
    from reportlab.platypus import Table, TableStyle
    from reportlab.lib import colors
    header = ["幸運（ERA上昇の見込み）", "ERA", "xERA", "不運（改善の見込み）", "ERA", "xERA"]
    rows = [header]
    lu, un = res["lucky"], res["unlucky"]
    for i in range(6):
        a, b = lu[i], un[i]
        rows.append([a["short"], f"{a['era']:.2f}", f"{a['xera']:.2f}",
                     b["short"], f"{b['era']:.2f}", f"{b['xera']:.2f}"])
    t = Table(rows, colWidths=[122, 42, 46, 122, 42, 46], repeatRows=1)
    t.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, -1), sans), ("FONTSIZE", (0, 0), (-1, -1), 8.6),
        ("BACKGROUND", (0, 0), (2, 0), colors.HexColor(BLUE)),
        ("BACKGROUND", (3, 0), (5, 0), colors.HexColor(RED)),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ALIGN", (1, 0), (2, -1), "CENTER"), ("ALIGN", (4, 0), (5, -1), "CENTER"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#eef2f6"), colors.white]),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cccccc")),
        ("LINEAFTER", (2, 0), (2, -1), 1, colors.HexColor("#999999")),
        ("TOPPADDING", (0, 0), (-1, -1), 3.3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3.3),
    ]))
    return t


def build_pdf(res, sans, serif):
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import mm
    from reportlab.lib import colors
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Image,
                                    PageBreak, HRFlowable)

    out = os.path.join(REPORT, "mlb_pitcher_luck_report.pdf")
    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=17 * mm, rightMargin=17 * mm,
                            topMargin=15 * mm, bottomMargin=15 * mm,
                            title="MLB 2026 Pitcher Luck (ERA vs xERA)", author="Utku Özdemir")
    H1 = ParagraphStyle("H1", fontName=sans, fontSize=16.5, leading=21, textColor=colors.HexColor(NAVY), spaceAfter=4)
    H2 = ParagraphStyle("H2", fontName=sans, fontSize=13, leading=18, textColor=colors.HexColor(NAVY), spaceBefore=8, spaceAfter=5)
    SUB = ParagraphStyle("SUB", fontName=serif, fontSize=10.5, leading=15, textColor=colors.HexColor("#444444"))
    BODY = ParagraphStyle("BODY", fontName=serif, fontSize=10.2, leading=16.3, wordWrap="CJK", spaceAfter=6, alignment=4)
    BULLET = ParagraphStyle("BULLET", fontName=serif, fontSize=10.2, leading=15.8, wordWrap="CJK", leftIndent=12, spaceAfter=3)
    SMALL = ParagraphStyle("SMALL", fontName=serif, fontSize=8.5, leading=12.3, wordWrap="CJK", textColor=colors.HexColor("#666666"))
    CAP = ParagraphStyle("CAP", fontName=serif, fontSize=8.5, leading=12, textColor=colors.HexColor("#666666"), alignment=1, spaceBefore=2, spaceAfter=8)

    def img(path, width_mm, max_h_mm=225):
        ir = Image(str(path)); iw, ih = ir.drawWidth, ir.drawHeight
        w = width_mm * mm; h = ih * (w / iw)
        if h > max_h_mm * mm:
            h = max_h_mm * mm; w = iw * (h / ih)
        ir.drawWidth, ir.drawHeight = w, h
        return ir

    lu, un, tal = res["lucky"], res["unlucky"], res["talent"]
    cb = res["corr_barrel_xera"]
    story = []
    P = story.append

    # ---- PAGE 1 ----
    P(Paragraph("MLB 2026 投手の実力 vs 運 — ERA と xERA の乖離", H1))
    P(Paragraph("『幸運/不運』な投手は誰か、そして誰が本当に良いのか（xERA＝期待ERA）", H2))
    P(Paragraph(f"データ：Baseball Savant / Statcast（2026シーズン途中、{res['n']}投手）"
                " &nbsp;|&nbsp; 作成：Utku Özdemir", SUB))
    P(HRFlowable(width="100%", thickness=1, color=colors.HexColor(NAVY), spaceBefore=6, spaceAfter=9))
    P(Paragraph("概要（エグゼクティブ・サマリー）", H2))
    P(Paragraph(
        "ERA（防御率）は運（打球の並び・BABIP・残塁率）に大きく左右される。"
        "<b>xERA（期待ERA）</b>は許した打球の質から算出され、より実力に近い。"
        "本稿は2026年の投手を対象に、<b>ERAとxERAの乖離＝運</b>を用いて"
        "『今後どちらに回帰しそうか』を評価する（打者のxwOBA分析の投手版）。", BODY))
    P(Paragraph("主な発見：", BODY))
    P(Paragraph(
        f"● <b>乖離は大きい：</b>|ERA − xERA| の平均は <b>{res['mean_abs_diff']:.2f}</b>。"
        "シーズン途中のERAには相当な運が含まれる。", BULLET))
    P(Paragraph(
        f"● <b>幸運（ERA上昇の見込み）：</b>{lu[0]['short']}（ERA {lu[0]['era']:.2f} / "
        f"xERA {lu[0]['xera']:.2f}）を筆頭に、実際の結果が打球の質より大幅に良い投手群。"
        "今後の反動（ERA悪化）に注意。", BULLET))
    P(Paragraph(
        f"● <b>不運（改善の見込み）：</b>{un[0]['short']}（ERA {un[0]['era']:.2f} / "
        f"xERA {un[0]['xera']:.2f}）を筆頭に、内容は良いのにERAが悪い投手群。"
        "『買い時』候補。", BULLET))
    P(Paragraph(
        f"● <b>真の実力トップ（xERA最小）：</b>{tal[0]['short']}・{tal[1]['short']}・"
        f"{tal[2]['short']} ら。<b>xERAは被バレル%と強く連動</b>"
        f"（r = {cb['r']:.2f}）＝ハードコンタクトを防ぐ力が実力の核。", BULLET))
    _ms = res.get("multiseason")
    if _ms:
        P(Paragraph(
            f"● <b>【複数シーズンで検証済み】</b>2021-2026の全連続対（{_ms['n']}対）で、"
            f"ERA−xERAの乖離は翌年<b>約{_ms['pct_reversed']}%が消える</b>"
            f"（傾き {_ms['slope']} [{_ms['slope_ci'][0]}, {_ms['slope_ci'][1]}]）＝ほぼ純粋な運。"
            f"翌年ERAの予測も xERA(r={_ms['r_xera_next']}) が ERA(r={_ms['r_era_next']}) を上回る。", BULLET))
    P(Spacer(1, 5))
    P(Paragraph("表1：回帰ウォッチ（幸運＝反動注意 ／ 不運＝買い時）", H2))
    P(watch_table(res, sans))

    # ---- PAGE 2 : scatter ----
    P(PageBreak())
    P(Paragraph("1. ERA vs xERA：運の地図", H2))
    P(img(os.path.join(FIG, "fig1_era_xera.png"), 165))
    P(Paragraph("図1：横軸xERA（実力）× 縦軸ERA（実際）。対角線より下＝幸運、上＝不運。"
                "色＝ERA−xERA。", CAP))
    P(Paragraph(
        "対角線から離れた投手ほど『運』の影響が大きい。右下（xERA高いのにERA低い）は"
        "幸運＝反動リスク、左上（xERA低いのにERA高い）は不運＝改善余地。"
        "xERAは翌期間のERAをERA自身より良く予測することが知られており、"
        "評価には<b>ERAよりxERAを見るべき</b>。", BODY))

    # ---- PAGE 3 : luck bars ----
    P(PageBreak())
    P(Paragraph("2. 幸運 vs 不運の投手", H2))
    P(img(os.path.join(FIG, "fig2_luck.png"), 168))
    P(Paragraph("図2：ERA − xERA が大きい投手。青＝幸運（今後ERA上昇の見込み）／"
                "赤＝不運（改善の見込み）。", CAP))
    P(Paragraph(
        f"<b>{lu[0]['short']}</b> はERA {lu[0]['era']:.2f} と好成績だが、xERAは "
        f"{lu[0]['xera']:.2f} と内容が伴っておらず、今後の反動が濃厚。"
        f"逆に <b>{un[0]['short']}</b> はERA {un[0]['era']:.2f} と悪いが、"
        f"xERA {un[0]['xera']:.2f} が示す通り内容は良く、改善が見込まれる典型的な『買い時』。", BODY))

    # ---- PAGE 4 : talent + driver + conclusion ----
    P(PageBreak())
    P(Paragraph("3. 真の実力トップ（xERA最小）", H2))
    P(img(os.path.join(FIG, "fig3_talent.png"), 165))
    P(Paragraph("図3：xERA（実力）が最も低い投手＋実際のERA。ERAがxERAより高い選手は"
                "『不運で過小評価』の可能性。", CAP))
    P(Paragraph("4. なぜxERAが実力なのか：打球の質", H2))
    P(img(os.path.join(FIG, "fig4_driver.png"), 140))
    P(Paragraph(f"図4：被バレル% × xERA。r = {cb['r']:.2f}。ハードコンタクトを防ぐほどxERAは低い。", CAP))
    P(Paragraph(
        "xERAは許した打球の質（被バレル％・被ハードヒット％）から算出されるため、"
        "運（打球の並び・守備・球場）を除いた<b>投手自身の抑止力</b>を反映する。", BODY))
    # ---- multi-season validation (v2) ----
    if _ms:
        P(PageBreak())
        P(Paragraph("5. 検証：乖離は本当に平均回帰するか（2021-2026）", H2))
        P(Paragraph(
            "単一シーズンの『幸運/不運』判定が正しいなら、乖離は翌年に消えるはず。そこで"
            f"<b>2021-2026の全連続シーズン対</b>（両季300打者以上、{_ms['n']}対）をプールし、"
            "『今季の乖離 → 翌年ERA変化』を推定した。", BODY))
        P(img(os.path.join(FIG, "fig5_multiseason.png"), 175))
        P(Paragraph("図5：左＝今季ERA−xERA と翌年ERA変化（回帰直線）。右＝翌年ERAとの相関（ERA vs xERA）。", CAP))
        P(Paragraph(
            f"● <b>乖離はほぼ全て運：</b>回帰の傾きは <b>{_ms['slope']}</b> "
            f"[{_ms['slope_ci'][0]}, {_ms['slope_ci'][1]}]（ブートストラップ95%CI）＝乖離の"
            f"<b>約{_ms['pct_reversed']}%が翌年に消える</b>。打者のwOBA乖離（約78%回帰）より"
            "さらに運の比率が高く、投手のERAは特に当てにならない。", BULLET))
        P(Paragraph(
            f"● <b>xERAが翌年をより予測：</b>翌年ERAとの相関は xERA {_ms['r_xera_next']} > ERA {_ms['r_era_next']}。"
            "5対すべてで傾きは強い負（-0.76〜-1.30）＝単年の偶然でなく毎年繰り返される構造。", BULLET))
    P(Paragraph("6. 結論", H2))
    P(Paragraph(
        "● ERAの乖離（平均±0.76）は運。ERAが実力を過大/過小評価している投手を"
        "xERAで見抜ける。", BULLET))
    P(Paragraph(
        "● <b>実務的示唆：</b>トレード期限・補強・来季予測では"
        "<b>ERAではなくxERA（＋被バレル%）で投手を評価</b>する。"
        "幸運な投手は『売り時』、不運な投手は『買い時』。", BULLET))
    P(Paragraph(
        "● 打者版（xwOBA・bat tracking）と合わせ、攻守両面で"
        "『期待 vs 実際』の枠組みが一貫して有効であることを示す。", BULLET))
    P(Spacer(1, 4))
    P(Paragraph("限界とデータ出典", H2))
    P(Paragraph(
        "● xERAは打球の質ベースで、配球の並び・守備力・球場・故障は完全には織り込まない。"
        "2026年は<b>シーズン途中</b>のため確定値ではない。乖離は相関・記述であり因果ではない。<br/>"
        "● リーダーボードは十分な打球数の投手に限定（bip≥120）。先発/救援を区別していない。<br/>"
        "● 検証（第5章）は Savant 期待統計を2021-2026で取得し、両季300打者以上の連続対を"
        "プール（傾きはブートストラップ10,000反復のCI）。<br/>"
        "● データ：Baseball Savant 期待統計リーダーボード（xERA, 2021-2026）＋ pybaseball"
        "（statcast_pitcher_exitvelo_barrels, 2026）。<br/>"
        "● 生成コード：01_fetch_data.py → 02_analyze.py → 03_report.py。保存CSVから再現可能。", SMALL))

    doc.build(story)
    return out


def main():
    with open(os.path.join(DATA, "results_pitcher.json"), encoding="utf-8") as f:
        res = json.load(f)
    sans, serif = register_pdf_fonts()
    print("PDF:", build_pdf(res, sans, serif))


if __name__ == "__main__":
    main()
