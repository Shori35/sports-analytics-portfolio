# -*- coding: utf-8 -*-
"""03_report.py — Japanese PDF for the NBA in-game Win Probability model."""
import os, json
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data")
FIG = os.path.join(HERE, "fig"); REPORT = os.path.join(HERE, "report"); os.makedirs(REPORT, exist_ok=True)
NAVY = "#1d4e89"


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
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, PageBreak, HRFlowable
    out = os.path.join(REPORT, "nba_win_prob_report.pdf")
    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=17*mm, rightMargin=17*mm, topMargin=15*mm, bottomMargin=15*mm,
                            title="NBA In-Game Win Probability", author="Utku Özdemir")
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

    cb = res["biggest_comebacks"]
    st = []; P = st.append
    P(Paragraph("NBA 試合中 勝利確率モデル（Win Probability）", H1))
    P(Paragraph("点差と残り時間から、その瞬間の勝率を推定する", H2))
    P(Paragraph(f"データ：stats.nba.com（nba_api, 2024-25, {res['n_games']}試合・{res['n_states']:,}局面のPBP） &nbsp;|&nbsp; "
                "手法：ロジスティック回帰・試合分割検証 &nbsp;|&nbsp; 作成：Utku Özdemir", SUB))
    P(HRFlowable(width="100%", thickness=1, color=colors.HexColor(NAVY), spaceBefore=6, spaceAfter=9))
    P(Paragraph("概要", H2))
    P(Paragraph(
        "『今、どちらが勝ちそうか』を数値化するのが<b>勝利確率(WP)モデル</b>だ。"
        "本分析はプレーバイプレーから各局面の<b>点差と残り時間</b>を抽出し、"
        "『時間が減るほどリードの価値が増す』という<b>時間レバレッジ</b>特徴量を用いた"
        "ロジスティック回帰でWPを推定。別の試合群で予測精度を検証した。", BODY))
    P(Paragraph("主な発見：", BODY))
    P(Paragraph(
        f"● <b>高い予測精度：</b>検証セットで AUC <b>{res['auc']}</b>、Brier {res['brier']}、"
        f"的中率 {res['accuracy']*100:.0f}%。局面から勝敗をよく判別できる。", BULLET))
    P(Paragraph(
        "● <b>『同じ点差でも時間で価値が激変』：</b>残り36分の5点差はわずかな優位だが、"
        "残り1分の5点差はほぼ勝ち。WPカーブの傾きが終盤ほど急になる。", BULLET))
    P(Paragraph(
        "● <b>ホームアドバンテージ：</b>点差0の局面でもホーム勝率は約55%。"
        "モデルはホーム有利を自然に学習している。", BULLET))
    P(Paragraph(
        f"● <b>大逆転の可視化：</b>勝者が一度 勝率 {cb[0]['min_winner_wp']*100:.0f}% まで落ちてから"
        f"生還した試合（{cb[0]['home']} vs {cb[0]['away']}）など、劇的な展開を1本の曲線で捉える。", BULLET))
    P(Spacer(1, 6))
    P(Paragraph("1. 勝利確率カーブ（点差 × 残り時間）", H2))
    P(img(os.path.join(FIG, "fig1_wp_curves.png"), 170))
    P(Paragraph("図1：横=ホームの点差、縦=ホーム勝率。線=残り時間。終盤ほどカーブが急。", CAP))
    P(Paragraph(
        "同じ『5点リード』でも、残り時間で勝率は大きく変わる。この非線形性こそWPモデルの核心で、"
        "『いつのリードか』を正しく価値づける。実況の『まだ分からない/ほぼ決まり』を数値化できる。", BODY))
    P(Paragraph("2. 較正（モデル検証）", H2))
    P(img(os.path.join(FIG, "fig2_calibration.png"), 130))
    P(Paragraph("図2：予測勝率 vs 実際の勝率（検証セット）。対角線に近いほど『予測が当たっている』。", CAP))

    P(PageBreak())
    P(Paragraph("3. 大逆転ゲームの勝率推移", H2))
    P(img(os.path.join(FIG, "fig3_comebacks.png"), 170))
    P(Paragraph("図3：勝者視点の勝率推移。試合中に大きく落ち込んでから生還した試合。", CAP))
    P(Paragraph(
        "WPの時系列は試合の『物語』を描く。勝者が一時 数%まで落ちてから逆転した試合は、"
        "曲線が谷から山へ駆け上がる。こうした可視化は放送・ファン体験・"
        "監督の意思決定（どの局面で主力を戻すか）に活用される。", BODY))
    P(Paragraph("4. 結論と用途", H2))
    P(Paragraph(
        "● <b>局面価値の定量化：</b>点差と時間から勝率を出すことで、"
        "試合の緊張度・重要局面（レバレッジ）を客観的に測れる。", BULLET))
    P(Paragraph(
        "● <b>用途：</b>放送のリアルタイム表示、選手の『クラッチ度』評価（高レバレッジ局面での貢献）、"
        "監督の交代判断、ファン向け可視化など。", BULLET))
    P(Spacer(1, 4))
    P(Paragraph("限界とデータ出典", H2))
    P(Paragraph(
        f"● 特徴量は点差と残り時間のみ（ボール保持・ファウル数・両チームの地力・OTは簡略）。"
        f"{res['n_games']}試合の標本で学習（全試合ではない）。延長は最終ピリオド扱いに簡略化。"
        "予測は確率であり、逆転は起こり得る（低確率＝不可能ではない）。<br/>"
        "● データ：stats.nba.com（nba_api: leaguegamelog, playbyplayv3）。"
        "手法：scikit-learn ロジスティック回帰（時間レバレッジ特徴量）、試合単位 train/test。"
        "生成：01_fetch → 02_analyze → 03_report。", SMALL))
    doc.build(st); return out


def main():
    with open(os.path.join(DATA, "results_wp.json"), encoding="utf-8") as f:
        res = json.load(f)
    sans, serif = register_pdf_fonts()
    print("PDF:", build(res, sans, serif))


if __name__ == "__main__":
    main()
