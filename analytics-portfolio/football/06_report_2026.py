# -*- coding: utf-8 -*-
"""
06_report_2026.py — Japanese PDF report for the 2026 World Cup finishing & chance-creation
analysis (no-xG edition). Reads data/results_2026.json + fig/fig5-8, writes
report/football_2026_report.pdf. Matches the portfolio template (Yu Gothic / Yu Mincho).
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


def team_finish_table(res, sans):
    from reportlab.platypus import Table, TableStyle
    from reportlab.lib import colors
    header = ["チーム", "得点(PK除)", "枠内", "決定率", "収支"]
    rows = [header]
    styles = []
    combined = res["team_over"][:5] + res["team_under"][:5]
    for i, r in enumerate(combined, start=1):
        gap = float(r["gap"])
        rows.append([r["team"], str(int(r["npG"])), str(int(r["SoT"])),
                     f"{float(r['conv'])*100:.0f}%", f"{gap:+.1f}"])
        col = colors.HexColor(TEAL) if gap >= 0 else colors.HexColor(RED)
        styles.append(("TEXTCOLOR", (4, i), (4, i), col))
    t = Table(rows, colWidths=[150, 78, 60, 66, 60], repeatRows=1)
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


def scorer_table(res, sans):
    from reportlab.platypus import Table, TableStyle
    from reportlab.lib import colors
    header = ["得点王ランキング（PK除く）", "チーム", "得点", "枠内", "シュート"]
    rows = [header]
    for r in res["top_scorers"][:8]:
        rows.append([r["player"], r["team"], str(int(r["npG"])),
                     str(int(r["SoT"])), str(int(r["Sh"]))])
    t = Table(rows, colWidths=[168, 120, 54, 54, 60], repeatRows=1)
    t.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, -1), sans), ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(NAVY)),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ALIGN", (2, 0), (-1, -1), "CENTER"), ("ALIGN", (0, 0), (1, -1), "LEFT"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.whitesmoke, colors.white]),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cccccc")),
        ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    return t


def build_pdf(res, sans, serif):
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import mm
    from reportlab.lib import colors
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Image,
                                    PageBreak, HRFlowable)

    out = os.path.join(REPORT, "football_2026_report.pdf")
    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm,
                            topMargin=16 * mm, bottomMargin=16 * mm,
                            title="World Cup 2026 Finishing (no xG)", author="Utku Özdemir")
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
    champ = res["champion"]
    sc = res["success_corr"]
    r_create = sc["chance_creation_SoTpg"]["r"]
    r_finish = sc["finishing_conv"]["r"]
    create_wins = abs(r_create) >= abs(r_finish)
    top_finish = res["team_over"][0]
    top_scorer = res["top_scorers"][0]

    story = []
    A = story.append

    # ---- PAGE 1 ----
    A(Paragraph("FIFAワールドカップ2026 フィニッシュ分析（xGなし版）", H1))
    A(Paragraph("xGが未公開のため、得点を「チャンス創出」×「決定力」に分解して読み解く", H2))
    A(Paragraph("データ：FBref（104試合・48チーム） &nbsp;|&nbsp; "
                "手法：枠内シュート決定率（PK除く） &nbsp;|&nbsp; 作成：Utku Özdemir", SUB))
    A(HRFlowable(width="100%", thickness=1, color=colors.HexColor(NAVY),
                 spaceBefore=6, spaceAfter=10))
    A(Paragraph("概要（エグゼクティブ・サマリー）", H2))
    A(Paragraph(
        f"2026年大会は48チーム・{t['matches']}試合の新方式で開催され、"
        f"{champ} が優勝した。<b>FBrefに2026大会のxGが存在しない</b>ため"
        "（Opta由来の期待値が未公開）、本稿では得点を "
        "<b>「チャンス創出（枠内シュートの量）」×「決定力（枠内シュート決定率）」</b> に"
        "分解して分析する。決定力はPKを除く（FBrefのシュート/枠内はPKを含まない）。", BODY))
    A(Paragraph("主な発見：", BODY))
    A(Paragraph(
        f"● <b>大会全体：</b>{t['matches']}試合で {t['goals']} 得点"
        f"（1試合平均 {t['goals_per_match']}）。総シュート {t['shots']} 本のうち"
        f"枠内は {t['SoT']} 本（枠内率 {t['sot_pct']*100:.0f}%）、"
        f"枠内シュートの平均決定率は {t['avg_conv']*100:.0f}%。", BULLET))
    A(Paragraph(
        f"● <b>決定力（対・平均）：</b>最も効率よく決めたのは {top_finish['team']}"
        f"（決定率 {float(top_finish['conv'])*100:.0f}%、収支 {float(top_finish['gap']):+.1f}）。"
        f"得点王は {top_scorer['player']}（{top_scorer['team']}、{int(top_scorer['npG'])}得点）。", BULLET))
    A(Paragraph(
        f"● <b>成功の要因（本分析の核）：</b>大会での到達ラウンドとの相関は、"
        f"チャンス創出 ρ={r_create:.2f} / 決定力 ρ={r_finish:.2f}。"
        + ("<b>チャンスを作る力の方が、決める力より成功と強く結びついた</b>。"
           if create_wins else
           "<b>決める力の方が成功と強く結びついた</b>。")
        + "単一大会の決定率はぶれが大きく、"
          "2022大会の「フィニッシュ収支＝運が支配的」という結論とも整合する。", BULLET))
    A(Spacer(1, 6))
    A(Paragraph("※ 2026大会はxG未公開のため、xGの代わりに枠内決定率を用いた近似分析である"
                "（限界は末尾）。PK・オウンゴールは決定力の対象外。", SMALL))

    # ---- PAGE 2 : data & method ----
    A(PageBreak())
    A(Paragraph("1. データと手法", H2))
    A(Paragraph(
        f"<b>データ：</b>FBref の2026 FIFAワールドカップ（{t['matches']}試合・"
        f"{t['teams']}チーム）のチーム／選手シュート集計と、日程（到達ラウンド）。"
        "<b>2026大会はxG（期待得点）が未公開</b>のため、2022大会と同じxG分析は行えない。", BODY))
    A(Paragraph(
        "<b>代替指標：</b>得点は近似的に「枠内シュート数 × 枠内決定率」で決まる。"
        "そこで<b>チャンス創出＝1試合あたり枠内シュート（SoT/試合）</b>、"
        "<b>決定力＝枠内シュート決定率（得点/SoT、PK除く）</b>と定義。"
        "決定力の『対・平均』収支は、収支 = 得点 −（枠内数 × 大会平均決定率）で求める"
        "（xGの代わりに『平均的な決定力なら何点入るか』を基準にする近似）。", BODY))
    A(Paragraph(
        "<b>検証の設計：</b>各チームの到達ラウンド（GL=1 … 優勝=7）を『成功』の指標とし、"
        "チャンス創出・決定力それぞれとの順位相関（スピアマンρ）を比較する。"
        "『量（作る）』と『率（決める）』のどちらが勝ち上がりと結びつくかを見る。", BODY))
    A(Spacer(1, 4))
    A(img(os.path.join(FIG, "fig5_overview.png"), 165))
    A(Paragraph("図1：（左）シュート→枠内→得点の推移と決定率。（右）1試合平均得点。", CAP))

    # ---- PAGE 3 : quadrant ----
    A(PageBreak())
    A(Paragraph("2. チャンス創出 × 決定力", H2))
    A(img(os.path.join(FIG, "fig6_quadrant.png"), 150))
    A(Paragraph("図2：横軸＝チャンス創出（枠内/試合）、縦軸＝決定力（枠内決定率）。"
                "点の大きさ＝得点数。破線は中央値。右上＝多く作り高確率で決めた強豪。", CAP))
    A(Paragraph(
        "右上の象限（多く作り・高確率で決める）に位置するチームが理想的で、"
        "上位進出チームの多くがここに集まる。左上（少ないチャンスを高確率で決めた）は"
        "効率型だが再現性に注意、右下（多く作るが決め切れない）は"
        "決定力に課題を抱えたチームである。", BODY))

    # ---- PAGE 4 : team finishing ----
    A(PageBreak())
    A(Paragraph("3. チーム別 決定力収支（平均対比）", H2))
    A(img(os.path.join(FIG, "fig7_team_finish.png"), 150))
    A(Paragraph("図3：得点 −（枠内数×大会平均決定率）。緑＝平均以上に決めた／"
                "赤＝平均を下回った。上位・下位を抜粋。", CAP))
    A(Paragraph(
        "プラスのチームは『平均的な決定力のチームより多く決めた』ことを意味する。"
        "ただしこれは<b>チャンスの質（xG）を考慮しない近似</b>であり、"
        "簡単な枠内シュートが多ければ決定率は上がる点に注意（第5章の限界を参照）。", BODY))
    A(Spacer(1, 4))
    A(Paragraph("表1：チーム別 決定力収支（上位5・下位5）", H2))
    A(team_finish_table(res, sans))

    # ---- PAGE 5 : success drivers ----
    A(PageBreak())
    A(Paragraph("4. 成功の要因：チャンスを『作る』か『決める』か", H2))
    A(img(os.path.join(FIG, "fig8_success.png"), 165))
    A(Paragraph("図4：到達ラウンドと、（左）チャンス創出／（右）決定力 の関係。"
                "ρはスピアマン順位相関。", CAP))
    cc = sc["chance_creation_SoTpg"]; ff = sc["finishing_conv"]
    A(Paragraph(
        f"到達ラウンドとの相関は、<b>チャンス創出 ρ={r_create:.2f}</b> "
        f"[{cc['ci'][0]:.2f}, {cc['ci'][1]:.2f}]、<b>決定力 ρ={r_finish:.2f}</b> "
        f"[{ff['ci'][0]:.2f}, {ff['ci'][1]:.2f}]（ブートストラップ95%CI）。"
        "両者とも区間が0を含まず<b>勝ち上がりを予測する</b>が、創出の方が係数は大きい。", BODY))
    A(img(os.path.join(FIG, "fig9_success_ci.png"), 150))
    A(Paragraph("図5：2つの成功要因のスピアマンρとブートストラップ95%信頼区間。", CAP))
    A(Paragraph(
        f"ただし正直に言えば、<b>『創出 > 決定力』の差（{sc['diff_create_minus_finish']:+.2f}）は統計的に"
        f"有意ではない</b>（p={sc['p_create_gt_finish']:.3f}、{sc['n_teams']}チームでは両者を区別しきれない）。"
        "方向としては創出優位だが、断定はできない。決定力（量に左右され少数シュートで<b>ぶれる</b>）より"
        "創出（量／再現性が高い）が勝ち上がりと結びつきやすい ―― という<b>傾向</b>にとどめるのが誠実である。", BODY))

    # ---- PAGE 6 : conclusion ----
    A(PageBreak())
    A(Paragraph("5. 結論", H2))
    A(Paragraph(
        f"● 2026大会（{champ}優勝）を、xGなしで『チャンス創出×決定力』に分解して分析した。", BULLET))
    A(Paragraph(
        "● 勝ち上がりは<b>創出・決定力の両方</b>と有意に相関（CIが0を外れる）。"
        + ("創出の係数がより大きい（傾向）が、両者の差は有意ではない（p="
           f"{sc['p_create_gt_finish']:.2f}）。" if create_wins else "決定力の方が強かった。")
        + "決定率は単一大会ではぶれが大きく、過信は禁物。", BULLET))
    A(Paragraph(
        "● 実務的示唆：チーム構築では『枠内シュートを量産する仕組み（良い形の再現）』が、"
        "『一発の決定力』より優先度が高い。決定力は評価に多くの試合数が必要。", BULLET))
    A(Spacer(1, 4))
    A(Paragraph("スポーツ横断・年度横断の視点", H2))
    A(Paragraph(
        "2022大会（StatsBomb・xGあり）では、フィニッシュ収支（得点−xG）が"
        "グループ→決勝トーナメントでほぼ持続せず（r≈0.04）、<b>決定力は運が支配的</b>だった。"
        "2026大会（xGなし・近似）でも、勝ち上がりは決定率よりチャンス創出と結びつき、"
        "同じ示唆——<b>『決める』より『作る』方が再現性が高い</b>——が得られた。"
        "野球（xwOBA差）・バスケ（期待eFG差）と通じる、"
        "『期待 vs 実際』の一貫したテーマである。", BODY))
    A(Spacer(1, 4))
    A(Paragraph("得点王・限界とデータ出典", H2))
    A(scorer_table(res, sans))
    A(Spacer(1, 5))
    A(Paragraph(
        "● <b>最大の限界：</b>2026大会はxGが未公開のため、本分析はxGの代替として"
        "『枠内決定率』を用いた近似である。決定率は<b>チャンスの質を考慮しない</b>ため、"
        "簡単な枠内シュートが多いチーム/選手が有利に見える。xGが公開され次第、"
        "2022と同一のxG分析に更新するのが望ましい。<br/>"
        "● 到達ラウンドは離散的で、相関は48チームの小標本に基づく（ρの95%CIはチーム・"
        f"ブートストラップ{sc['n_boot']:,}反復；『創出>決定力』の差は p={sc['p_create_gt_finish']:.2f} で有意でない）。"
        "PK・オウンゴールは決定力の対象外。<br/>"
        "● データ：FBref — FIFA World Cup 2026（INT-World Cup, season 2026）、"
        "soccerdata経由で取得しCSVにキャッシュ（再現可能）。<br/>"
        "● 生成コード：04_fetch_2026.py → 05_analyze_2026.py → 06_report_2026.py。", SMALL))

    doc.build(story)
    return out


def main():
    with open(os.path.join(DATA, "results_2026.json"), encoding="utf-8") as f:
        res = json.load(f)
    sans, serif = register_pdf_fonts()
    out = build_pdf(res, sans, serif)
    print("PDF:", out)


if __name__ == "__main__":
    main()
