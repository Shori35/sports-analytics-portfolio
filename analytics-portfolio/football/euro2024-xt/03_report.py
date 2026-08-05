# -*- coding: utf-8 -*-
"""03_report.py — Japanese PDF for the EURO 2024 Expected Threat (xT) analysis."""
import os, json
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data")
FIG = os.path.join(HERE, "fig"); REPORT = os.path.join(HERE, "report"); os.makedirs(REPORT, exist_ok=True)
NAVY = "#1b2a4a"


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
    out = os.path.join(REPORT, "euro2024_xt_report.pdf")
    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=17*mm, rightMargin=17*mm, topMargin=15*mm, bottomMargin=15*mm,
                            title="EURO 2024 Expected Threat (xT)", author="Utku Özdemir")
    H1 = ParagraphStyle("H1", fontName=sans, fontSize=16, leading=20, textColor=colors.HexColor(NAVY), spaceAfter=4)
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

    def player_table():
        header = ["#", "選手", "代表", "総xT", "回数", "パス", "運び", "100回あたり"]
        rows = [header]
        for i, r in enumerate(res["top_players"][:10], 1):
            rows.append([str(i), r["short"], r["team"], f"{r['xt']:.2f}", str(int(r["n"])),
                         f"{r['xt_pass']:.2f}", f"{r['xt_carry']:.2f}", f"{r['xt_per100']:.3f}"])
        t = Table(rows, colWidths=[22, 108, 96, 50, 46, 48, 48, 72], repeatRows=1)
        t.setStyle(TableStyle([
            ("FONTNAME", (0, 0), (-1, -1), sans), ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(NAVY)), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("ALIGN", (2, 0), (-1, -1), "CENTER"), ("ALIGN", (0, 0), (0, -1), "CENTER"), ("ALIGN", (1, 0), (1, -1), "LEFT"),
            ("BACKGROUND", (0, 1), (-1, 1), colors.HexColor("#d7dced")),
            ("ROWBACKGROUNDS", (0, 2), (-1, -1), [colors.white, colors.HexColor("#f2f2f2")]),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#ccc")),
            ("TOPPADDING", (0, 0), (-1, -1), 3.2), ("BOTTOMPADDING", (0, 0), (-1, -1), 3.2)]))
        return t

    tp = res["top_players"]; tt = res["top_teams"]
    st = []; P = st.append
    P(Paragraph("EURO 2024 Expected Threat (xT) 分析", H1))
    P(Paragraph("『ゴールの一歩手前』を測る ―― 誰がボールを危険地帯へ運ぶのか", H2))
    P(Paragraph(f"データ：StatsBomb Open Data（EURO 2024, 51試合, {res['n_moves']:,}回のパス＋運び） &nbsp;|&nbsp; "
                "xTは本データから自前推定（12×8グリッドのマルコフ・モデル） &nbsp;|&nbsp; 作成：Utku Özdemir", SUB))
    P(HRFlowable(width="100%", thickness=1, color=colors.HexColor(NAVY), spaceBefore=6, spaceAfter=9))
    P(Paragraph("概要（エグゼクティブ・サマリー）", H2))
    P(Paragraph(
        "ゴールやアシストは『結果』しか捉えず、点に至る<b>過程の貢献</b>を見落とす。"
        "<b>Expected Threat (xT)</b> はピッチを区画に分け、各区画から得点に至る期待値を求め、"
        "『ボールをより危険な区画へ動かした』プレーを評価する指標だ。本分析は EURO 2024 の"
        "全パス・ボール運びから、xTを<b>データ自身で（マルコフ連鎖で）推定</b>して構築した。", BODY))
    P(Paragraph("主な発見：", BODY))
    P(Paragraph(
        f"● <b>最大の脅威源は {tp[0]['short']}（{tp[0]['team']}）：</b>総xT {tp[0]['xt']:.2f} でトーナメント最高。"
        "17歳の新星が、EUROで最もボールを危険地帯へ運んだ選手であることをデータが裏づける。", BULLET))
    P(Paragraph(
        f"● <b>ディープ・プレーメーカーの価値：</b>{tp[1]['short']}（{tp[1]['team']}）が {tp[1]['xt']:.2f} で2位。"
        "得点・アシストに表れにくい『後方からの前進パス』の貢献が可視化される。", BULLET))
    P(Paragraph(
        f"● <b>チームでは{tt[0]['team']}が首位（総xT {tt[0]['xt']}）：</b>"
        f"{tt[1]['team']}・{tt[2]['team']}が続く。優勝した{tt[0]['team']}が最も効果的に"
        "ボールを前進させたことと整合する。", BULLET))
    P(Paragraph(
        "● <b>前進の『型』は分かれる：</b>クロースは<b>パス</b>で、"
        "ヤマルやデンベレは<b>ドリブル運び</b>でxTを稼ぐ ―― 同じ貢献量でもスタイルが異なる。", BULLET))
    P(Paragraph(
        f"● <b>【検証済み】xTは現実を捉える：</b>チームの総xTは実際の <b>xG と r = {res['validation']['r_xg']}</b>、"
        f"<b>得点と r = {res['validation']['r_goals']}</b>（{res['validation']['n_teams']}チーム）で強く相関。"
        "ただし個人ランキングは単一大会では不確実で、上位陣の95%信頼区間は大きく重なる（順位を過信しない）。", BULLET))
    P(Spacer(1, 5))
    P(Paragraph("表1：総xT 上位10（EURO 2024, パス＋運び）", H2))
    P(player_table())
    P(Paragraph("総xT=区画価値の増分の通算。回数=パス＋運びの数。100回あたり=効率。150回以上でランキング。", SMALL))

    P(PageBreak())
    P(Paragraph("1. xT サーフェス（ピッチ価値マップ）", H2))
    P(img(os.path.join(FIG, "fig1_xt_surface.png"), 172))
    P(Paragraph("図1：各区画から得点に至る期待価値(×100)。守備陣地はほぼゼロ、PA内〜ボックス角が最大。", CAP))
    P(Paragraph(
        "自陣ではボールを持っても得点期待はごく低く、相手PA内に近づくほど急激に価値が高まる。"
        "この非線形な価値勾配こそがxTの核心で、『どこへボールを動かしたか』を点数化できる。", BODY))
    P(Paragraph("2. ボールを危険地帯へ運ぶ貢献（総xT ＋ 95%信頼区間）", H2))
    P(img(os.path.join(FIG, "fig2_top_players.png"), 165))
    P(Paragraph("図2：総xT上位15とマッチ・ブートストラップ95%CI（赤ひげ）。区間が重なる選手の順位差は誤差の範囲。", CAP))
    P(Paragraph(
        "ヤマルが最高値だが、上位陣の信頼区間は大きく重なる。単一大会（数試合）の個人xTは"
        "本質的に不確実で、『1位 vs 2位』のような細かい順位差を実力差と読むべきではない ―― "
        "点推定に不確実性を併記するのは分析者の基本姿勢である。", BODY))

    P(PageBreak())
    P(Paragraph("3. 前進のスタイル：パス型 vs ドリブル運び型", H2))
    P(img(os.path.join(FIG, "fig3_pass_vs_carry.png"), 165))
    P(Paragraph("図3：総xTのパス／ボール運び内訳。緑=パス、金=運び。", CAP))
    P(Paragraph(
        "同じ総xTでも中身は選手ごとに異なる。深い位置から縦パスで刺す司令塔型と、自らボールを運ぶ"
        "ドリブラー型 ―― xTはこの<b>役割の違い</b>まで映す。編成では不足する『型』を補う視点で読める。", BODY))
    P(Paragraph("4. 検証と頑健性：xT は現実を捉えているか", H2))
    P(img(os.path.join(FIG, "fig4_validation.png"), 170))
    P(Paragraph("図4：チーム総xT vs 実際の得点（左）と xG（右）。xTが高いチームほど実際に多く得点・創出。", CAP))
    P(Paragraph(
        f"モデルの妥当性検証：チームの総xTは実際の <b>xG と r = {res['validation']['r_xg']}</b>（ほぼ線形）、"
        f"<b>得点と r = {res['validation']['r_goals']}</b> で強く相関した。"
        "xTが単なる数式でなく<b>現実の得点力を捉えている</b>ことの直接的な証拠である"
        "（フランスは高xT・低得点＝作ったが決めきれなかった好例）。", BODY))
    P(img(os.path.join(FIG, "fig5_convergence.png"), 150))
    P(Paragraph(f"図5：マルコフ反復の収束（対数）。{res['n_iter_conv']}回で最大変化 {res['conv_final']:.1e} まで縮小。", CAP))
    P(Paragraph(
        "xTは反復計算で求めるため、<b>解が一意に収束すること</b>を確認した。数十回で変化はほぼ消え、"
        "得られたサーフェスが安定した推定値であることを示す（手法の健全性）。", BODY))
    P(Paragraph("5. 結論", H2))
    P(Paragraph(
        "● <b>xTは過程を評価する：</b>ゴール／アシストの手前にある『前進の貢献』を定量化し、"
        "目立たないが重要な選手（後方の配球役など）を可視化する。", BULLET))
    P(Paragraph(
        "● <b>スタイルまで捉える：</b>パスで作るか、運ぶかを分解でき、"
        "チーム編成やプレースタイル分析に直結する実務的な指標である。", BULLET))
    P(Spacer(1, 4))
    P(Paragraph("限界とデータ出典", H2))
    P(Paragraph(
        f"● xTは本大会データのみから推定（12×8グリッド、{res['n_shots_used']}本のシュートで区画のシュート価値を"
        "較正）。サンプルが限られるため区画推定にノイズがあり、<b>個人の総xTは信頼区間が広い</b>"
        "（マッチ・ブートストラップで定量化）。守備action・パスの難易度・受け手の状況は捉えない。"
        "PK戦（第5ピリオド）は除外。<br/>"
        "● 検証：チーム総xT ↔ 実得点/xG の相関、および反復の収束で妥当性・健全性を確認。<br/>"
        "● データ：StatsBomb Open Data（competition 55 / season 282, 成功パス＋Carry＋Shot＋ロスト）。"
        "手法：マルコフ連鎖の反復＋マッチ・ブートストラップCI＋チームレベル検証。生成：01_fetch → 02_analyze → 03_report。", SMALL))
    doc.build(st); return out


def main():
    with open(os.path.join(DATA, "results_xt.json"), encoding="utf-8") as f:
        res = json.load(f)
    sans, serif = register_pdf_fonts()
    print("PDF:", build(res, sans, serif))


if __name__ == "__main__":
    main()
