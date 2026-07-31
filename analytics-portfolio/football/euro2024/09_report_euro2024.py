# -*- coding: utf-8 -*-
"""
09_report_euro2024.py — Japanese PDF for the comprehensive Euro 2024 GOAL analysis.
Reads data/results_euro.json + fig/fig1-5, writes report/euro2024_goals_report.pdf.
Matches the portfolio template (Yu Gothic / Yu Mincho, ~6 pages).
"""
import os, json
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
FIG = os.path.join(HERE, "fig")
REPORT = os.path.join(HERE, "report")
os.makedirs(REPORT, exist_ok=True)

NAVY = "#1f3b57"; TEAL = "#2a9d8f"; RED = "#c0453b"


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


def setpiece_table(res, sans):
    from reportlab.platypus import Table, TableStyle
    from reportlab.lib import colors
    header = ["チーム", "得点", "セットプレー", "割合"]
    rows = [header]
    styles = []
    # deep-run teams (>=5 goals), sorted by set-piece pct
    big = [r for r in res["team_setpiece"] if r["goals"] >= 5]
    big = sorted(big, key=lambda r: -r["sp_pct"])
    avg = res["setpiece_pct"]
    for i, r in enumerate(big, start=1):
        pct = r["sp_pct"]
        rows.append([r["team"], str(int(r["goals"])), str(int(r["sp"])), f"{pct*100:.0f}%"])
        col = colors.HexColor(TEAL) if pct >= avg else colors.HexColor("#888888")
        styles.append(("TEXTCOLOR", (3, i), (3, i), col))
    t = Table(rows, colWidths=[150, 66, 96, 66], repeatRows=1)
    base = [
        ("FONTNAME", (0, 0), (-1, -1), sans), ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(NAVY)),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ALIGN", (1, 0), (-1, -1), "CENTER"), ("ALIGN", (0, 0), (0, -1), "LEFT"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.whitesmoke, colors.white]),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cccccc")),
        ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]
    t.setStyle(TableStyle(base + styles))
    return t


def build_pdf(res, sans, serif):
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import mm
    from reportlab.lib import colors
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Image,
                                    PageBreak, HRFlowable)

    out = os.path.join(REPORT, "euro2024_goals_report.pdf")
    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm,
                            topMargin=16 * mm, bottomMargin=16 * mm,
                            title="Euro 2024 Goal Analysis", author="Utku Özdemir")
    H1 = ParagraphStyle("H1", fontName=sans, fontSize=17.5, leading=23,
                        textColor=colors.HexColor(NAVY), spaceAfter=4)
    H2 = ParagraphStyle("H2", fontName=sans, fontSize=13.5, leading=19,
                        textColor=colors.HexColor(NAVY), spaceBefore=8, spaceAfter=5)
    SUB = ParagraphStyle("SUB", fontName=serif, fontSize=10.5, leading=15,
                         textColor=colors.HexColor("#444444"))
    BODY = ParagraphStyle("BODY", fontName=serif, fontSize=10.2, leading=16.5,
                          wordWrap="CJK", spaceAfter=6, alignment=4)
    BULLET = ParagraphStyle("BULLET", fontName=serif, fontSize=10.2, leading=16,
                            wordWrap="CJK", leftIndent=12, spaceAfter=3)
    SMALL = ParagraphStyle("SMALL", fontName=serif, fontSize=8.6, leading=12.5,
                           wordWrap="CJK", textColor=colors.HexColor("#666666"))
    CAP = ParagraphStyle("CAP", fontName=serif, fontSize=8.6, leading=12,
                         textColor=colors.HexColor("#666666"), alignment=1,
                         spaceBefore=2, spaceAfter=8)

    def img(path, width_mm, max_h_mm=205):
        ir = Image(str(path))
        iw, ih = ir.drawWidth, ir.drawHeight
        w = width_mm * mm
        h = ih * (w / iw)
        if h > max_h_mm * mm:
            h = max_h_mm * mm
            w = iw * (h / ih)
        ir.drawWidth, ir.drawHeight = w, h
        return ir

    t = res["tournament"]
    loc = res["loc"]
    sit = res["situation"]

    story = []
    A = story.append

    # ---- PAGE 1 ----
    A(Paragraph("UEFA EURO 2024 ゴール徹底分析", H1))
    A(Paragraph("得点は「いつ・どこから・どうやって」生まれるか — "
                "そしてチームごとのセットプレー依存度", H2))
    A(Paragraph("データ：StatsBomb オープンデータ（全51試合・24チーム） &nbsp;|&nbsp; "
                "作成：Utku Özdemir", SUB))
    A(HRFlowable(width="100%", thickness=1, color=colors.HexColor(NAVY),
                 spaceBefore=6, spaceAfter=10))
    A(Paragraph("概要（エグゼクティブ・サマリー）", H2))
    A(Paragraph(
        f"EURO 2024の全得点を、<b>時間帯（いつ）・ピッチ上の位置（どこから）・"
        f"生まれ方（どうやって）</b>の3軸で分解する。分析対象はシュートから生まれた "
        f"<b>{t['shot_goals']}得点</b>（オウンゴール約{t['note_owngoals']}点は"
        "シュートではないため対象外、PK戦も除外）。", BODY))
    A(Paragraph("主な発見：", BODY))
    A(Paragraph(
        f"● <b>いつ：</b>平均得点時間は <b>{res['avg_minute']}分</b>。"
        f"後半の得点が <b>{res['second_half_pct']*100:.0f}%</b> を占め、"
        f"<b>75分以降だけで {res['late_75plus_pct']*100:.0f}%</b>。"
        "試合終盤に決着がつく大会だった。", BULLET))
    A(Paragraph(
        f"● <b>どこから：</b>得点の <b>{loc['in_box_pct']*100:.0f}%</b> がペナルティエリア内、"
        f"ゴールから平均 <b>{loc['avg_dist_yd']}ヤード</b>。"
        "エリア外からの得点は少なく、崩してエリア内に入ることが得点の近道。", BULLET))
    A(Paragraph(
        f"● <b>どうやって：</b><b>セットプレー（CK・FK・PK）が全得点の "
        f"{res['setpiece_pct']*100:.0f}%</b> を占めた（うちCK {sit.get('コーナー',0)}・"
        f"FK {sit.get('フリーキック',0)}・PK {sit.get('ペナルティ',0)}）。"
        f"部位別ではヘディングが <b>{res['header_pct']*100:.0f}%</b>。"
        "現代サッカーでセットプレーが持つ比重の大きさを示す。", BULLET))
    A(Paragraph(
        "● <b>チーム差：</b>セットプレー依存度はチームで大きく異なり、"
        "ポーランド・トルコ・イタリアは半分以上をセットプレーで奪った一方、"
        "優勝スペインは大半がオープンプレー（第5章）。", BULLET))
    A(Spacer(1, 6))
    A(Paragraph("※ 得点はシュート由来のみ（オウンゴール除く）。位置はStatsBomb座標"
                "（ピッチ120×80）。セットプレー＝CK・FK起点＋PK（詳細は末尾）。", SMALL))

    # ---- PAGE 2 : data & method + timing ----
    A(PageBreak())
    A(Paragraph("1. データと手法", H2))
    A(Paragraph(
        f"<b>データ：</b>StatsBomb オープンデータの UEFA EURO 2024（全{t['matches']}試合、"
        f"イベント単位）。全シュート {t['total_shots']} 本から、得点となった "
        f"{t['shot_goals']} 本を抽出し、各シュートの<b>時間・位置(x,y)・プレーパターン・"
        "体の部位・シュートタイプ・xG</b>を用いる。", BODY))
    A(Paragraph(
        "<b>セットプレーの定義：</b>コーナー起点（From Corner）、フリーキック起点"
        "（From Free Kick）、およびPK（ペナルティ）を「セットプレー得点」とする。"
        "スローイン起点やカウンターはオープンプレーに分類。オウンゴールは"
        "シュートではないため全分析から除外している。", BODY))
    A(Spacer(1, 4))
    A(Paragraph("2. いつ入るか（時間帯）", H2))
    A(img(os.path.join(FIG, "fig1_timing.png"), 165))
    A(Paragraph("図1：15分刻みの得点分布。紺＝前半／橙＝後半／灰＝延長。"
                "45+・90+はアディショナルタイム。", CAP))
    A(Paragraph(
        f"後半（{res['second_half_pct']*100:.0f}%）が前半を上回り、特に "
        f"<b>75分以降に全体の {res['late_75plus_pct']*100:.0f}%</b> が生まれた。"
        "終盤の運動量低下・選手交代・リスク志向の高まりが、"
        "得点が後ろに偏る一因と考えられる。", BODY))

    # ---- PAGE 3 : where ----
    A(PageBreak())
    A(Paragraph("3. どこから入るか（位置）", H2))
    A(img(os.path.join(FIG, "fig2_locations.png"), 120))
    A(Paragraph("図2：得点が生まれた位置（攻撃方向はゴール側）。"
                "色＝状況（オープンプレー／CK／FK／PK）。", CAP))
    A(Paragraph(
        f"得点の <b>{loc['in_box_pct']*100:.0f}%</b> がペナルティエリア内で、"
        f"うち <b>{loc['in_six_pct']*100:.0f}%</b> はゴールエリア（6ヤード）内。"
        f"ゴールからの平均距離は <b>{loc['avg_dist_yd']}ヤード</b>。"
        "遠距離砲は例外的で、<b>エリア内に侵入すること自体が最大の得点条件</b>である。", BODY))
    A(img(os.path.join(FIG, "fig5_xg_distance.png"), 165))
    A(Paragraph("図3：（左）状況別の得点時xG分布、（右）得点の距離分布。"
                "セットプレーはオープンプレーよりxGが低い＝難しい位置から決めている。", CAP))

    # ---- how (flows after the distance figure to avoid a half-empty page) ----
    A(Spacer(1, 6))
    A(Paragraph("4. どうやって入るか（生まれ方）", H2))
    A(img(os.path.join(FIG, "fig3_howscored.png"), 168))
    A(Paragraph("図4：（左）状況別の得点数と割合、（右）体の部位別。", CAP))
    A(Paragraph(
        f"オープンプレーが <b>{sit.get('オープンプレー',0)/t['shot_goals']*100:.0f}%</b> "
        f"で最多だが、<b>セットプレー合計は {res['setpiece_pct']*100:.0f}%</b> と"
        "3分の1を超える。CK・FKの精度とターゲットの高さ、PK獲得力が、"
        "現代の得点力に直結していることが分かる。", BODY))
    A(Paragraph(
        f"部位別では右足 {res['body_part'].get('右足',0)}・"
        f"左足 {res['body_part'].get('左足',0)}・"
        f"ヘディング {res['body_part'].get('ヘディング',0)}。"
        f"<b>ヘディング得点が {res['header_pct']*100:.0f}%</b> を占め、"
        "クロス・セットプレーからの空中戦が依然として重要な得点源である。", BODY))

    # ---- PAGE 5 : team set-piece ----
    A(PageBreak())
    A(Paragraph("5. チーム別 セットプレー依存度", H2))
    A(img(os.path.join(FIG, "fig4_setpiece_team.png"), 155))
    A(Paragraph("図5：各チームの得点に占めるセットプレーの割合（3得点以上）。"
                "赤破線＝大会平均。括弧内＝セットプレー得点／総得点。", CAP))
    A(Paragraph(
        "セットプレー依存度はチーム戦略を映す。ポーランド・イタリア・トルコなどは"
        "得点の半分以上をセットプレーで奪い、限られたチャンスをセットプレーで"
        "補った。一方、<b>優勝スペインはセットプレー比率が最も低い部類</b>で、"
        "多彩なオープンプレーから得点を重ねた点が対照的である。", BODY))
    A(Spacer(1, 4))
    A(Paragraph("表1：主要チーム（5得点以上）のセットプレー内訳", H2))
    A(setpiece_table(res, sans))

    # ---- PAGE 6 : conclusion ----
    A(PageBreak())
    A(Paragraph("6. 結論", H2))
    A(Paragraph(
        f"● <b>いつ：</b>得点は後半・終盤に偏る（75分以降に{res['late_75plus_pct']*100:.0f}%）。"
        "試合を通じた運動量・交代・戦術の変化が終盤の得点増につながる。", BULLET))
    A(Paragraph(
        f"● <b>どこから：</b>{loc['in_box_pct']*100:.0f}%がPA内。"
        "エリア内侵入が最大の得点条件で、遠距離砲は例外。", BULLET))
    A(Paragraph(
        f"● <b>どうやって：</b>セットプレー{res['setpiece_pct']*100:.0f}%・"
        f"ヘディング{res['header_pct']*100:.0f}%。"
        "セットプレーと空中戦は現代でも主要な得点源。", BULLET))
    A(Paragraph(
        "● <b>実務的示唆：</b>①終盤の集中力・交代策、②エリア内侵入の設計、"
        "③セットプレーの整備（攻守両面）——この3点が得点期待値を最も動かす。"
        "セットプレー依存度の高低はチーム個性であり、スカウティングの起点になる。", BULLET))
    A(Spacer(1, 4))
    A(Paragraph("ポートフォリオ内での位置づけ", H2))
    A(Paragraph(
        "本ポートフォリオの他のサッカー分析（2022 W杯のフィニッシュ収支、"
        "2026 W杯のチャンス創出×決定力）が『得点の"
        "<b>効率</b>』を問うのに対し、本稿は『得点の<b>構造</b>"
        "（いつ・どこから・どうやって）』を記述する補完的な分析である。", BODY))
    A(Spacer(1, 4))
    A(Paragraph("限界とデータ出典", H2))
    A(Paragraph(
        "● 単一大会（51試合・107得点）のため、チーム別のセットプレー割合は"
        "サンプルが小さく変動が大きい（3得点未満は図から除外）。<br/>"
        "● オウンゴール（約10点）はシュートではないため全分析から除外。位置・xGは"
        "StatsBombのモデル/計測値に基づく。<br/>"
        "● データ：StatsBomb Open Data — UEFA Euro 2024（competition 55 / season 282）。<br/>"
        "● 生成コード：07_fetch_euro2024.py → 08_analyze_euro2024.py → 09_report_euro2024.py。"
        "保存データから再実行で完全に再現可能。", SMALL))

    doc.build(story)
    return out


def main():
    with open(os.path.join(DATA, "results_euro.json"), encoding="utf-8") as f:
        res = json.load(f)
    sans, serif = register_pdf_fonts()
    out = build_pdf(res, sans, serif)
    print("PDF:", out)


if __name__ == "__main__":
    main()
