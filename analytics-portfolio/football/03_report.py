# -*- coding: utf-8 -*-
"""
03_report.py — Build the Japanese PDF report for the World Cup 2022 finishing analysis.

Reads data/results.json + fig/*.png and lays out a ~6-page A4 report with reportlab,
matching the rest of the portfolio (Yu Gothic / Yu Mincho fonts, same section flow:
概要 / データと手法 / 全体像 / 個別分析 / 検証 / 結論).
"""
import os, json
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
FIG = os.path.join(HERE, "fig")
REPORT = os.path.join(HERE, "report")
os.makedirs(REPORT, exist_ok=True)

NAME_MAP = [
    ("Mbapp", "Mbappé"), ("Messi", "Messi"), ("Julián Álvarez", "J. Álvarez"),
    ("Richarlison", "Richarlison"), ("Gonçalo", "G. Ramos"), ("Valencia", "E. Valencia"),
    ("Giroud", "Giroud"), ("Mitrović", "Mitrović"), ("Lautaro", "Lautaro Martínez"),
    ("Lukaku", "Lukaku"), ("Lewandowski", "Lewandowski"), ("Ronaldo", "Ronaldo"),
    ("Sarr", "Sarr"), ("Embolo", "Embolo"), ("Kane", "Kane"), ("Neymar", "Neymar"),
    ("Rashford", "Rashford"), ("Morata", "Morata"), ("Musiala", "Musiala"),
    ("Füllkrug", "Füllkrug"), ("Kolo Muani", "Kolo Muani"), ("Bruno", "B. Fernandes"),
]


def disp(full):
    for k, s in NAME_MAP:
        if k in full:
            return s
    return full.split()[-1]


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


NAVY = "#1f3b57"; TEAL = "#2a9d8f"; RED = "#c0453b"


def team_table(res, sans):
    from reportlab.platypus import Table, TableStyle
    from reportlab.lib import colors
    header = ["チーム", "得点", "xG", "収支(G−xG)"]
    rows = [header]
    styles = []
    combined = res["team_over"][:5] + res["team_under"][:5]
    for i, r in enumerate(combined, start=1):
        gap = float(r["gap"])
        rows.append([r["team"], str(int(r["G"])), f"{float(r['xG']):.1f}", f"{gap:+.1f}"])
        col = colors.HexColor(TEAL) if gap >= 0 else colors.HexColor(RED)
        styles.append(("TEXTCOLOR", (3, i), (3, i), col))
    t = Table(rows, colWidths=[150, 70, 70, 100], repeatRows=1)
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


def tercile_table(res, sans):
    from reportlab.platypus import Table, TableStyle
    from reportlab.lib import colors
    tc = res["terciles"]
    header = ["グループ成績群", "グループ：1本あたり収支", "決勝T：1本あたり収支"]
    order = [("over", "上位（決めていた群）"), ("mid", "中位"), ("under", "下位（外していた群）")]
    rows = [header]
    for key, label in order:
        rows.append([label, f"{tc[key]['grp']:+.3f}", f"{tc[key]['ko']:+.3f}"])
    t = Table(rows, colWidths=[170, 120, 120], repeatRows=1)
    t.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, -1), sans), ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(NAVY)),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ALIGN", (1, 0), (-1, -1), "CENTER"), ("ALIGN", (0, 0), (0, -1), "LEFT"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.whitesmoke, colors.white]),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cccccc")),
        ("TOPPADDING", (0, 0), (-1, -1), 3.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
    ]))
    return t


def build_pdf(res, sans, serif):
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import mm
    from reportlab.lib import colors
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Image,
                                    PageBreak, HRFlowable)

    out = os.path.join(REPORT, "football_xg_report.pdf")
    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm,
                            topMargin=16 * mm, bottomMargin=16 * mm,
                            title="World Cup 2022 xG Finishing", author="Utku Özdemir")
    H1 = ParagraphStyle("H1", fontName=sans, fontSize=18, leading=24,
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
    pers = res["persistence"]
    tc = res["terciles"]
    top = res["player_over"][0]
    worst = res["player_under"][0]

    story = []
    A = story.append

    # ---- PAGE 1 : title + summary ----
    A(Paragraph("FIFAワールドカップ2022 フィニッシュ分析", H1))
    A(Paragraph("期待得点（xG）と実際の得点の差から、"
                "「決定力」は本物か、それとも運か を検証する", H2))
    A(Paragraph("データ：StatsBomb オープンデータ（全64試合）"
                " &nbsp;|&nbsp; 手法：xGと得点の差（G−xG、PKを除く） &nbsp;|&nbsp; "
                "作成：Utku Özdemir", SUB))
    A(HRFlowable(width="100%", thickness=1, color=colors.HexColor(NAVY),
                 spaceBefore=6, spaceAfter=10))
    A(Paragraph("概要（エグゼクティブ・サマリー）", H2))
    A(Paragraph(
        f"シュート1本ごとの<b>期待得点（xG）</b>を、実際の得点と比較する。"
        f"差（G−xG）がプラスなら「チャンスをxG以上に決めた」、"
        f"マイナスなら「決め切れなかった」ことを意味する。"
        f"<b>PK（ペナルティ）は「決定力」とは別の技術のため除外</b>し、"
        f"以下はすべてPKを除く数値である。本大会のPKを除くシュート {t['shots']} 本では、"
        f"得点 <b>{t['goals']}</b> に対し xG合計 <b>{t['xg']}</b>、"
        f"全体の収支は <b>{t['gap']:+.1f}</b> だった。", BODY))
    A(Paragraph("主な発見：", BODY))
    A(Paragraph(
        f"● <b>大会全体：</b>PKを除いても得点はxGを約1割上回り（{t['gap']:+.1f}）、"
        "世界最高峰の選手が集う大会らしく、決定機は期待をやや上回る効率で決まった"
        f"（PKを含めると {res['tournament_all']['goals']}得点／xG "
        f"{res['tournament_all']['xg']}）。", BULLET))
    A(Paragraph(
        f"● <b>選手別：</b>最も「決めた」のは {disp(top['player'])}"
        f"（{top['team']}、{int(top['G'])}得点／xG {float(top['xG']):.1f}、"
        f"{float(top['gap']):+.1f}）。逆に最も「外した」のは {disp(worst['player'])}"
        f"（{worst['team']}、{int(worst['G'])}得点／xG {float(worst['xG']):.1f}、"
        f"{float(worst['gap']):+.1f}）。", BULLET))
    A(Paragraph(
        f"● <b>有意性検定（各選手）：</b>各選手のシュートを xG 確率でコイン投げするモンテカルロ検定では、"
        f"xGを上回った{res['n_players_qualified']}名の候補のうち<b>偶然を超えた（有意）のは "
        f"{res['n_sig_over']}名（{disp(top['player'])}）のみ</b>、下振れ側は {res['n_sig_under']}名。"
        "大半の「決定力」は<b>小標本の偶然の範囲内</b>だった。", BULLET))
    A(Paragraph(
        f"● <b>検証（本分析の核）：</b>大会全体の収支 {t['gap']:+.1f} すら偶然の範囲"
        f"（p = {res['tournament']['sim_p']:.2f}）で、グループの「決定力」は決勝トーナメントに"
        f"<b>ほとんど持続しなかった</b>（r = {pers['r']:.2f}、n = {pers['n_teams']}）。"
        "単一大会のフィニッシュ収支の大半は<b>再現性の低い変動</b>であり、"
        "「決定力」を安定した実力と読むのは危険である。", BULLET))
    A(Spacer(1, 6))
    A(Paragraph("※ xGはStatsBombのモデル値。フィニッシュ分析は<b>PK戦・試合中のPKをともに除外</b>"
                "（決定力とは別技術のため）。得点はシュート由来のみで、オウンゴールは含まない（詳細は末尾）。", SMALL))

    # ---- PAGE 2 : data & method ----
    A(PageBreak())
    A(Paragraph("1. データと手法", H2))
    A(Paragraph(
        f"<b>データ：</b>StatsBomb オープンデータの2022 FIFAワールドカップ"
        f"（全64試合、イベント単位）。各シュートに付与された "
        "<b>StatsBomb xG</b>（そのシュートが得点になる確率）を用いる。"
        f"PK戦のキックに加え、<b>試合中のPKも除外</b>（PKは約0.79xGと高く、"
        f"「決定力」ではなく別の技術を測るため）。分析対象はPKを除く {t['shots']} 本。", BODY))
    A(Paragraph(
        "<b>指標：</b>選手・チームごとに xGを合計し、実際の得点との差 "
        "<b>収支 = 得点 − xG</b> を求める。プラスは「チャンスをxG以上に決めた」、"
        "マイナスは「決め切れなかった」。これは他競技（野球のxwOBA差、"
        "バスケの期待eFG%差）と同じ「期待 vs 実際」の枠組みである。", BODY))
    A(Paragraph(
        "<b>検証の設計：</b>フィニッシュ収支が<b>実力</b>なら局面をまたいで持続し、"
        "<b>運・変動</b>なら平均へ回帰するはず。そこで決勝トーナメント進出16チームについて、"
        "「グループステージの1本あたり収支」が「決勝トーナメントの1本あたり収支」を"
        "予測できるかを相関で検証する（本数の違いを補正するため1本あたりで比較）。", BODY))
    A(Spacer(1, 4))
    A(img(os.path.join(FIG, "fig1_overview.png"), 165))
    A(Paragraph("図1：（左）大会全体のxGと実際の得点。"
                "（右）局面別のxGと得点。いずれも得点がxGをやや上回る。", CAP))

    # ---- PAGE 3 : team level ----
    A(PageBreak())
    A(Paragraph("2. 全体像：チーム別のフィニッシュ収支", H2))
    A(img(os.path.join(FIG, "fig2_teams.png"), 150))
    A(Paragraph("図2：チーム別の収支（得点 − xG）。緑＝xG以上に決めた／"
                "赤＝決め切れなかった。上位・下位を抜粋。", CAP))
    A(Paragraph(
        "オランダ・ポルトガル・イングランド・スペイン・フランスなどが"
        "xGを大きく上回って得点した一方、カナダ・ベルギー・ブラジルなどは"
        "作ったチャンスほど決められなかった。ただしW杯のチーム試合数は"
        "3〜7試合と少なく、この収支の多くは小標本の変動を含む点に注意。", BODY))
    A(Spacer(1, 4))
    A(Paragraph("表1：チーム別フィニッシュ収支（上位5・下位5）", H2))
    A(team_table(res, sans))

    # ---- PAGE 4 : player level ----
    A(PageBreak())
    A(Paragraph("3. 個別分析：選手別のフィニッシュ収支", H2))
    A(img(os.path.join(FIG, "fig3_players.png"), 160))
    A(Paragraph(f"図3：xG {res['min_xg']} 以上を記録した選手のうち、"
                "収支の上位・下位8名。緑＝決めた／赤＝外した。", CAP))
    A(Paragraph(
        f"{disp(top['player'])}（{top['team']}）が {float(top['gap']):+.1f} で最高。"
        "少ないチャンスも確実に沈めた決勝トーナメントでの活躍が反映されている。"
        "J. アルバレス、モラタ、ラッシュフォードらもPKなしで大きくプラス。", BULLET))
    A(Paragraph(
        f"逆に {disp(worst['player'])}（{worst['team']}）は {float(worst['gap']):+.1f} と"
        "大きくマイナス。ルカク、ロナウドなど著名ストライカーもPKを除くと"
        "xGを下回った。ただし選手単位のサンプルは数本〜十数本と極めて小さく、"
        "1〜2本の外し/決めで順位が大きく動く点に注意が必要（第4章で定量的に検証）。", BULLET))
    A(Paragraph(
        "<b>補足（PKの扱い）：</b>試合中のPKを含めるとメッシ（PK5本中4本成功）のような"
        "PKの名手が「決定力上位」に見えてしまう。PKは別技術のため本分析では除外しており、"
        "上図はより純粋な<b>オープンプレーでのフィニッシュ</b>を表す。", SMALL))

    # ---- PAGE 4b : Monte Carlo significance (v2) ----
    A(PageBreak())
    A(Paragraph("4. 決定力は『偶然』を超えたか（モンテカルロ有意性検定）", H2))
    A(Paragraph(
        "上位・下位の顔ぶれは作れるが、選手ごとのシュート数は数本〜十数本と少ない。"
        "そこで<b>各選手の実際のシュートを、その xG を確率とするコイン投げ</b>で "
        f"{20000:,} 回シミュレーションし、観測された収支が「xGモデルの偶然」で"
        "どれだけ起こりうるかを検定した。灰帯＝偶然で起こりうる収支の90%範囲。", BODY))
    A(img(os.path.join(FIG, "fig10_player_significance.png"), 158))
    A(Paragraph("図5：各選手の収支（点）と、偶然で起こりうる範囲（灰帯90%）。"
                "点が帯の外に出た選手だけが『偶然を超えた』（✓＝有意）。", CAP))
    A(Paragraph(
        f"● xGを上回った{res['n_players_qualified']}名の候補のうち、偶然を超えて"
        f"「本当に決めた」と言えるのは<b>{res['n_sig_over']}名（{disp(top['player'])}）だけ</b>。"
        f"J. アルバレスやモラタらの上振れも、下振れの{disp(worst['player'])}らも、"
        "大半は<b>帯の内側＝小標本の偶然の範囲</b>にとどまった。", BULLET))
    A(img(os.path.join(FIG, "fig9_tournament_sim.png"), 150))
    A(Paragraph("図6：大会全体の総得点をシミュレーションした帰無分布と、実際の得点（赤線）。", CAP))
    A(Paragraph(
        f"● 大会全体でも、実際の得点 {t['goals']} は帰無分布の95%区間 "
        f"[{res['tournament']['sim_ci'][0]}, {res['tournament']['sim_ci'][1]}] の内側にあり、"
        f"収支 {t['gap']:+.1f} は<b>統計的に有意ではない（p = {res['tournament']['sim_p']:.2f}）</b>。"
        "「世界最高峰だから1割上振れた」という見かけの効率も、偶然の範囲で説明できてしまう。", BULLET))

    # ---- PAGE 5 : validation ----
    A(PageBreak())
    A(Paragraph("5. 検証：フィニッシュ収支は次の局面に持続するか", H2))
    A(img(os.path.join(FIG, "fig4_persistence.png"), 135))
    A(Paragraph("図4：決勝トーナメント進出16チームの、グループ（横軸）と"
                "決勝トーナメント（縦軸）の1本あたり収支。点の大きさ＝決勝Tのシュート数。", CAP))
    A(Paragraph(
        f"両者の相関は <b>r = {pers['r']:.2f}（p = {pers['p']:.2f}、n = {pers['n_teams']}）</b> と"
        "ほぼ<b>ゼロ</b>。グループで「決めていた」チームが、決勝トーナメントでも"
        "決め続けられる保証はまったくなかった。", BODY))
    A(Paragraph("表2：グループ成績群ごとの、決勝トーナメントでの収支（平均への回帰）", H2))
    A(tercile_table(res, sans))
    A(Paragraph(
        f"グループで最も決めていた上位群（1本あたり {tc['over']['grp']:+.3f}）は、"
        f"決勝トーナメントで {tc['over']['ko']:+.3f} まで急落し、"
        "ほぼ平均（ゼロ）へ回帰した。これは「単一大会のフィニッシュ収支は"
        "実力よりも運・変動が大きい」という、野球のxwOBA分析と同じ結論である"
        "（一方バスケの『シュートを決める力』は中程度に持続した）。", BODY))

    # ---- PAGE 6 : conclusion ----
    A(PageBreak())
    A(Paragraph("6. 結論", H2))
    A(Paragraph(
        f"● 2022年W杯全体（PK除く）では得点（{t['goals']}）はxG（{t['xg']}）を約1割上回ったが"
        f"（{t['gap']:+.1f}）、モンテカルロ検定では<b>偶然の範囲</b>（p = {res['tournament']['sim_p']:.2f}）。"
        "見かけの高効率も統計的には有意でない。", BULLET))
    A(Paragraph(
        "● 「決定力ランキング」は作れるが、偶然を超えた選手は"
        f"{res['n_players_qualified']}名中 <b>{res['n_sig_over']}名のみ</b>、"
        f"収支は次の局面にも持続せず（r = {pers['r']:.2f}）、大半が<b>小標本の変動</b>で説明される。", BULLET))
    A(Paragraph(
        "● 実務的な示唆：単一大会の「決めた/外した」で選手・戦術を評価するのは危険。"
        "<b>xGはショットの質（チャンス創出）を測る指標として最も信頼でき</b>、"
        "『決定力』を実力と断ずるには、より多くの試合数の積み上げが必要。", BULLET))
    A(Spacer(1, 4))
    A(Paragraph("スポーツ横断の視点", H2))
    A(Paragraph(
        "本ポートフォリオでは、野球（xwOBA差）・バスケ（期待eFG%差）・"
        "サッカー（xG差）で共通して「期待 vs 実際」を分析した。"
        "野球のヒットの巡り合わせとサッカーのフィニッシュ収支は"
        "<b>運・変動が支配的で平均回帰</b>する一方、"
        "バスケのシュートを決める力は<b>比較的持続</b>した。"
        "同じ枠組みでも、競技によって『実力 vs 運』の比率が異なることが示唆される。", BODY))
    A(Spacer(1, 4))
    A(Paragraph("限界とデータ出典", H2))
    A(Paragraph(
        "● xGはStatsBombのモデル推定であり、シュート後の枠内精度（xGOT）は含まない。"
        "フィニッシュ分析はPK戦・試合中のPKをともに除外、得点はシュート由来のみ"
        "（オウンゴールは対象外）。<br/>"
        "● 単一大会のため試合数・シュート数が少なく、選手単位の収支は特に不安定。"
        "相関検定は16チーム・グループ8本以上を対象とした小標本の結果である。<br/>"
        "● 有意性検定：各シュートを xG 確率とする独立ベルヌーイ試行のモンテカルロ"
        f"（{20000:,}反復、両側p、90%『偶然帯』）。<br/>"
        "● データ：StatsBomb Open Data（FIFA World Cup 2022、competition 43 / season 106）。<br/>"
        "● 生成コード：01_fetch_shots.py → 02_analyze.py → 03_report.py。"
        "保存データから再実行で完全に再現可能。", SMALL))

    doc.build(story)
    return out


def main():
    with open(os.path.join(DATA, "results.json"), encoding="utf-8") as f:
        res = json.load(f)
    sans, serif = register_pdf_fonts()
    out = build_pdf(res, sans, serif)
    print("PDF:", out)


if __name__ == "__main__":
    main()
