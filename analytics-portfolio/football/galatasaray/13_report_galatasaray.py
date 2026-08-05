# -*- coding: utf-8 -*-
"""
13_report_galatasaray.py — Japanese PDF for the Galatasaray 2025-26 Süper Lig vs
Champions League analysis. Reads data/results_gala.json + fig/fig1-6, writes
report/galatasaray_2025_26_report.pdf. Matches the portfolio template.
"""
import os, json
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
FIG = os.path.join(HERE, "fig")
REPORT = os.path.join(HERE, "report")
os.makedirs(REPORT, exist_ok=True)

DRED = "#7A1128"; GOLD = "#C8890B"; GREY = "#666666"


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


def record_table(res, sans):
    from reportlab.platypus import Table, TableStyle
    from reportlab.lib import colors
    r = res["record"]
    header = ["大会", "試合", "勝-分-敗", "勝点", "得点", "失点", "得失差"]
    rows = [header]
    for comp, lbl in [("Süper Lig", "スュペル・リグ"), ("Champions League", "チャンピオンズリーグ")]:
        x = r[comp]
        gd = x["gf"] - x["ga"]
        rows.append([lbl, str(x["gp"]), f"{x['W']}-{x['D']}-{x['L']}", str(x["pts"]),
                     str(x["gf"]), str(x["ga"]), f"{gd:+d}"])
    t = Table(rows, colWidths=[135, 45, 78, 48, 48, 48, 55], repeatRows=1)
    t.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, -1), sans), ("FONTSIZE", (0, 0), (-1, -1), 9.5),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(DRED)),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ALIGN", (1, 0), (-1, -1), "CENTER"), ("ALIGN", (0, 0), (0, -1), "LEFT"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#faf3e0"), colors.white]),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cccccc")),
        ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    return t


def build_pdf(res, sans, serif):
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import mm
    from reportlab.lib import colors
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Image,
                                    PageBreak, HRFlowable)

    out = os.path.join(REPORT, "galatasaray_2025_26_report.pdf")
    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=17 * mm, rightMargin=17 * mm,
                            topMargin=15 * mm, bottomMargin=15 * mm,
                            title="Galatasaray 2025-26: League vs UCL", author="Utku Özdemir")
    H1 = ParagraphStyle("H1", fontName=sans, fontSize=17, leading=22,
                        textColor=colors.HexColor(DRED), spaceAfter=4)
    H2 = ParagraphStyle("H2", fontName=sans, fontSize=13, leading=18,
                        textColor=colors.HexColor(DRED), spaceBefore=8, spaceAfter=5)
    SUB = ParagraphStyle("SUB", fontName=serif, fontSize=10.5, leading=15,
                         textColor=colors.HexColor("#444444"))
    BODY = ParagraphStyle("BODY", fontName=serif, fontSize=10.2, leading=16.3,
                          wordWrap="CJK", spaceAfter=6, alignment=4)
    BULLET = ParagraphStyle("BULLET", fontName=serif, fontSize=10.2, leading=15.8,
                            wordWrap="CJK", leftIndent=12, spaceAfter=3)
    SMALL = ParagraphStyle("SMALL", fontName=serif, fontSize=8.5, leading=12.3,
                           wordWrap="CJK", textColor=colors.HexColor("#666666"))
    CAP = ParagraphStyle("CAP", fontName=serif, fontSize=8.5, leading=12,
                         textColor=colors.HexColor("#666666"), alignment=1,
                         spaceBefore=2, spaceAfter=8)

    def img(path, width_mm, max_h_mm=225):
        ir = Image(str(path))
        iw, ih = ir.drawWidth, ir.drawHeight
        w = width_mm * mm
        h = ih * (w / iw)
        if h > max_h_mm * mm:
            h = max_h_mm * mm; w = iw * (h / ih)
        ir.drawWidth, ir.drawHeight = w, h
        return ir

    A, D, S, T = res["attack"], res["defense"], res["style"], res["timing"]
    sd = res["shotdiff"]
    sl, cl = "Süper Lig", "Champions League"
    story = []
    P = story.append

    # ---- PAGE 1 ----
    P(Paragraph("ガラタサライ 2025-26：リーグ vs チャンピオンズリーグ", H1))
    P(Paragraph("同じチームが、2つの舞台でどう変わるか — 攻撃・守備・時間帯・スタイルの徹底比較", H2))
    P(Paragraph("データ：FBref（スュペル・リグ全34試合 ＋ UCL全12試合） &nbsp;|&nbsp; "
                "作成：Utku Özdemir", SUB))
    P(HRFlowable(width="100%", thickness=1, color=colors.HexColor(DRED),
                 spaceBefore=6, spaceAfter=9))
    P(Paragraph("概要（エグゼクティブ・サマリー）", H2))
    P(Paragraph(
        "ガラタサライの2025-26シーズンを、<b>国内リーグ（スュペル・リグ）</b>と"
        "<b>チャンピオンズリーグ（UCL）</b>の2舞台で比較する。結論は明快で、"
        "<b>国内では圧倒的な支配者、欧州の頂点では現実に直面</b>——同じチームが"
        "対戦相手のレベルによって全く異なる姿を見せた。", BODY))
    P(record_table(res, sans))
    P(Spacer(1, 6))
    P(Paragraph("主な発見：", BODY))
    P(Paragraph(
        f"● <b>国内は支配：</b>リーグ{res['record'][sl]['W']}勝、得失差 "
        f"<b>{res['record'][sl]['gf']-res['record'][sl]['ga']:+d}</b>。シュート数で相手を圧倒し"
        f"（自 {A[sl]['shots_pg']} 対 被 {D[sl]['opp_shots_pg']}、差 <b>{sd[sl]:+.1f}</b>/試合）、"
        f"平均ポゼッション {S[sl]['poss']}%、失点はわずか {D[sl]['cpg']}/試合。", BULLET))
    P(Paragraph(
        f"● <b>欧州は互角以下：</b>UCLはR16到達（プレーオフでユヴェントス撃破、"
        f"R16でリヴァプールに敗退）も、<b>シュート数で逆に上回られ</b>"
        f"（自 {A[cl]['shots_pg']} 対 被 {D[cl]['opp_shots_pg']}、差 <b>{sd[cl]:+.1f}</b>/試合）、"
        f"失点は {D[cl]['cpg']}/試合に悪化。決定率も {A[sl]['conv']:.2f}→{A[cl]['conv']:.2f} に低下。", BULLET))
    P(Paragraph(
        f"● <b>時間帯：</b>得点は試合を通じて広く分布し、特にリーグでは終盤に強い"
        f"（75分以降に得点の {T[sl]['For']['late75']*100:.0f}%）。"
        "イカルディら途中投入も効き、遅い時間の得点が目立つ。", BULLET))
    P(Paragraph(
        f"● <b>得点源：</b>オシムヘンが2大会合計 <b>22得点</b>で牽引"
        f"（うちUCL 7）。イカルディはリーグで14得点も、UCLでは沈黙。"
        "エースの一発が欧州での生命線だった。", BULLET))
    P(Spacer(1, 4))
    P(Paragraph("※ 本分析はFBrefの集計＋ゴールログに基づく。スュペル・リグはxG・"
                "シュート位置データが提供されないため、本稿は「得点数・シュート・時間帯・"
                "スタイル」に基づく比較である（限界は末尾）。", SMALL))

    # ---- PAGE 2 : method + attack ----
    P(PageBreak())
    P(Paragraph("1. データと手法", H2))
    P(Paragraph(
        "<b>データ：</b>FBref のガラタサライ2025-26（スュペル・リグ34試合、UCL12試合）。"
        "試合結果・シュート（自/被）・雑多スタッツ（クロス・ファウル・カード等）・"
        "選手成績・<b>ゴールログ（全得点/失点の時間・得点者）</b>をCSVで取得し解析。", BODY))
    P(Paragraph(
        "<b>手法：</b>2大会それぞれで攻撃・守備・シュート支配・時間帯・スタイルを"
        "1試合あたりに正規化して比較。<b>xGは提供されないため使用せず</b>、"
        "実測のシュート・得点・時間データで「レベルの違い」を可視化する。", BODY))
    P(Spacer(1, 4))
    P(Paragraph("2. 攻撃プロファイル", H2))
    P(img(os.path.join(FIG, "fig1_attack.png"), 172))
    P(Paragraph("図1：攻撃指標の比較（金＝リーグ／臙脂＝UCL）。各指標は独立した縦軸。", CAP))
    P(Paragraph(
        f"リーグでは1試合 {A[sl]['shots_pg']} 本のシュートで {A[sl]['gpg']} 得点。"
        f"UCLではシュートが {A[cl]['shots_pg']} 本に減り、決定率も "
        f"{A[sl]['conv']:.2f}→{A[cl]['conv']:.2f} へ低下——相手GK・守備の質が上がり、"
        "同じ形が通用しにくくなったことを示す（枠内率だけはUCLでやや高い）。", BODY))

    # ---- PAGE 3 : defense + shot dominance ----
    P(PageBreak())
    P(Paragraph("3. 守備プロファイル", H2))
    P(img(os.path.join(FIG, "fig2_defense.png"), 150))
    P(Paragraph("図2：守備指標の比較。失点/試合・被シュート・被決定率いずれもUCLで悪化。", CAP))
    P(Paragraph(
        f"失点は国内 {D[sl]['cpg']}/試合に対しUCL {D[cl]['cpg']}/試合と約2倍。"
        f"被シュートも {D[sl]['opp_shots_pg']}→{D[cl]['opp_shots_pg']} に増え、"
        "<b>守備で受ける圧力の差</b>が最も明確に表れた領域である。", BODY))
    P(Spacer(1, 4))
    P(Paragraph("4. シュート支配力", H2))
    P(img(os.path.join(FIG, "fig3_shotdiff.png"), 172))
    P(Paragraph("図3：1試合ごとの「自シュート−被シュート」。緑＝上回る／赤＝下回る。", CAP))
    P(Paragraph(
        f"リーグでは平均 <b>{sd[sl]:+.1f}</b> と大半の試合で相手を上回るが、"
        f"UCLでは平均 <b>{sd[cl]:+.1f}</b> と逆転。最も沈んだ試合はリヴァプール戦"
        "（アウェイ0-4、シュート差−28）で、頂点との差が可視化された。", BODY))

    # ---- PAGE 4 : timing ----
    P(PageBreak())
    P(Paragraph("5. ゴールの時間帯（いつ入り・いつ失うか）", H2))
    P(img(os.path.join(FIG, "fig4_timing.png"), 178))
    P(Paragraph("図4：得点（色）と失点（灰）の時間帯分布。45+・90+はアディショナルタイム、"
                "延長はUCLプレーオフ。", CAP))
    P(Paragraph(
        f"リーグでは<b>後半・終盤の得点力</b>が際立ち、76分以降だけで多くの得点を挙げた"
        f"（平均得点時間 {T[sl]['For']['avg']}分）。一方UCLでは、"
        f"<b>失点が61-75分に集中</b>（相手の質が上がる時間帯に耐えきれない）傾向がみられる。"
        "終盤の集中力は国内での勝ち切りに直結した一方、欧州では逆に隙となった。", BODY))

    # ---- PAGE 5 : style + scorers ----
    P(PageBreak())
    P(Paragraph("6. スタイルと規律", H2))
    P(img(os.path.join(FIG, "fig5_style.png"), 178))
    P(Paragraph("図5：スタイル・規律の比較。", CAP))
    P(Paragraph(
        f"国内では高いポゼッション（{S[sl]['poss']}%）と多くのクロス"
        f"（{S[sl]['crosses_pg']}/試合）で押し込むが、UCLではポゼッションが "
        f"{S[cl]['poss']}% まで下がり、クロス偏重の攻撃も {S[cl]['crosses_pg']}/試合に減少。"
        "オフサイドはUCLでやや増え、相手の高いラインとの駆け引きの難しさがうかがえる。", BODY))
    P(Spacer(1, 4))
    P(Paragraph("7. 得点者", H2))
    P(img(os.path.join(FIG, "fig6_scorers.png"), 165))
    P(Paragraph("図6：得点者（PK・OG除く、ゴールログ集計）。金＝リーグ／臙脂＝UCL。", CAP))

    # ---- PAGE : statistical contrast (v2) ----
    P(PageBreak())
    P(Paragraph("8. 統計的検証：リーグ vs UCL の差は本物か", H2))
    ct = res["contrast"]; cm = ct["metrics"]
    P(Paragraph(
        f"『国内王者・欧州の現実』という差は目に見えるが、UCLは<b>わずか{ct['n_cl']}試合</b>。"
        "各差が実力か、それとも小標本の偶然かを、試合単位のブートストラップ95%信頼区間と"
        f"並べ替え検定（各{ct['B']:,}反復）で検証した。", BODY))
    P(img(os.path.join(FIG, "fig7_contrast.png"), 172))
    P(Paragraph("図7：標準化効果（リーグ−UCL）÷ ブートストラップSD。灰帯（±1.96）の外＝有意（金）。", CAP))
    P(Paragraph(
        f"● <b>『支配力』の低下は本物：</b>シュート差（p={cm['shotdiff']['p']:.3f}）と"
        f"支配率（p={cm['poss']['p']:.3f}）はUCLで<b>有意に低下</b>。ガラタサライは欧州で"
        "『押し込む』territory を統計的に失っている。", BULLET))
    P(Paragraph(
        f"● <b>『結果』の差は未証明：</b>得点（p={cm['gf_pg']['p']:.2f}）・失点（p={cm['ga_pg']['p']:.2f}）・"
        f"決定率（p={cm['conv']['p']:.2f}）は方向こそUCL不利だが、{ct['n_cl']}試合では有意水準に届かない。"
        "差はありそうだが『確実』とは言えない。", BULLET))
    P(Paragraph(
        "● <b>教訓：</b>目に見える大きな差でも、小標本では偶然と切り分けられないことがある。"
        "支配は確実に落ち、フィニッシュ・守備の悪化は<b>示唆に留まる</b> ―― これが誠実な読み方だ。", BULLET))

    # ---- PAGE 6 : conclusion ----
    P(PageBreak())
    P(Paragraph("9. 結論", H2))
    P(Paragraph(
        "● <b>二面性のシーズン：</b>ガラタサライは国内で圧倒的（得失差"
        f"{res['record'][sl]['gf']-res['record'][sl]['ga']:+d}、"
        f"シュート差{sd[sl]:+.1f}）だが、UCLでは支配を<b>有意に</b>失い（シュート差{sd[cl]:+.1f}、"
        f"p={cm['shotdiff']['p']:.3f}）、結果面の悪化は方向は明確だが小標本で未証明。"
        "「レベルの壁」は territory で確実、finish では示唆に留まる。", BULLET))
    P(Paragraph(
        "● <b>課題：</b>欧州で勝ち進むには、①相手に許すシュートの抑制（守備の強度）、"
        "②押し込めない相手からの得点創出（決定率の維持）、③失点が集中する時間帯"
        "（61-75分）の管理、が鍵。", BULLET))
    P(Paragraph(
        "● <b>強み：</b>オシムヘンという欧州でも通用する決定力、終盤に得点できる"
        "勝負強さ、国内での圧倒的な試合支配。これらは次の欧州挑戦の土台になる。", BULLET))
    P(Spacer(1, 4))
    P(Paragraph("限界とデータ出典", H2))
    P(Paragraph(
        "● <b>xG・シュート位置・体の部位のデータは無い</b>（スュペル・リグはFBrefで"
        "Opta系の高度データが未提供）。本分析は実測のシュート・得点・時間・スタイルに"
        "基づく比較であり、チャンスの「質」は評価していない。<br/>"
        "● 単一シーズン（リーグ34＋UCL12試合）のため、特にUCLはサンプルが小さい"
        "（第8章でブートストラップ／並べ替え検定により有意性を明示）。"
        "得点数には相手のオウンゴールを含む（得点者集計では除外）。<br/>"
        "● データ：FBref（Sports Reference）— Galatasaray 2025-26、ユーザーが取得した"
        "CSVエクスポート（fixtures / shooting / misc / standard / goal logs）。<br/>"
        "● 生成コード：12_analyze_galatasaray.py → 13_report_galatasaray.py。"
        "保存CSVから再実行で完全に再現可能。", SMALL))

    doc.build(story)
    return out


def main():
    with open(os.path.join(DATA, "results_gala.json"), encoding="utf-8") as f:
        res = json.load(f)
    sans, serif = register_pdf_fonts()
    out = build_pdf(res, sans, serif)
    print("PDF:", out)


if __name__ == "__main__":
    main()
