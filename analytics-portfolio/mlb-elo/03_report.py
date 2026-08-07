# -*- coding: utf-8 -*-
"""03_report.py — Japanese PDF for the MLB Elo power-ratings analysis."""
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
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, PageBreak, HRFlowable
    out = os.path.join(REPORT, "mlb_elo_report.pdf")
    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=17*mm, rightMargin=17*mm, topMargin=15*mm, bottomMargin=15*mm,
                            title="MLB Elo Power Ratings", author="Utku Özdemir")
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

    def short(t):
        toks = t.split(); return " ".join(toks[-2:]) if toks[-1] in ("Sox", "Jays") else toks[-1]
    tp = res["top"]; bt = res["bottom"]
    st = []; P = st.append
    P(Paragraph("MLB Eloパワーレーティング（2025）", H1))
    P(Paragraph("試合ごとに更新する『地力』指標 ―― 構築・可視化・予測検証", H2))
    P(Paragraph(f"データ：MLB Stats API（公式, {res['n_games']:,}試合の結果） &nbsp;|&nbsp; "
                f"設定：全球団1500開始・ホーム補正{res['hfa']:.0f}・K={res['k']:.0f} &nbsp;|&nbsp; 作成：Utku Özdemir", SUB))
    P(HRFlowable(width="100%", thickness=1, color=colors.HexColor(NAVY), spaceBefore=6, spaceAfter=9))
    P(Paragraph("概要", H2))
    P(Paragraph(
        "Eloレーティングは、チェス発祥の『相手の強さを考慮して勝敗ごとに点数を移動する』手法だ。"
        "本分析はMLB2025の全試合を時系列に処理し、各球団の<b>Elo（地力）</b>を構築。"
        "ホーム補正と得点差（大勝ほど大きく動く）を織り込み、"
        "シーズンを通じた強さの推移・最終ランキング・<b>予測精度の検証</b>まで行った。", BODY))
    P(Paragraph("主な発見：", BODY))
    P(Paragraph(
        f"● <b>最終トップ：</b>{short(tp[0]['team'])}（Elo {tp[0]['elo']:.0f}, {int(tp[0]['W'])}勝）、"
        f"{short(tp[1]['team'])}、{short(tp[2]['team'])}。最下位は {short(bt[-1]['team'])}（{bt[-1]['elo']:.0f}）。", BULLET))
    P(Paragraph(
        f"● <b>妥当性チェック：</b>最終Eloと実際の勝率の相関は <b>r={res['corr_elo_winpct']}</b>。"
        "Eloが地力をよく捉えていることを裏づける。", BULLET))
    P(Paragraph(
        f"● <b>予測はよく較正されているが、ベースライン超えは僅か：</b>Elo的中率 {res['elo_acc']*100:.1f}% "
        f"[{res['elo_acc_ci'][0]*100:.1f}, {res['elo_acc_ci'][1]*100:.1f}] はホーム有利 {res['home_acc']*100:.1f}% を "
        f"{res['edge']*100:+.1f}pt 上回るが、この差は<b>統計的に有意でない</b>（p={res['edge_p']:.2f}）。"
        f"Brier Skill Score {res['bss']:+.3f} も僅少 ―― 野球の1試合予測は本質的に難しい（正直な限界）。", BULLET))
    P(Paragraph(
        f"● <b>確率較正は良好：</b>予測ホーム勝率を十分位に分けると実際の勝率とほぼ対角線に乗る"
        f"（Brier {res['brier']:.3f} < ベースライン {res['brier_base']:.3f}）＝確率としては信頼できる。", BULLET))
    P(Paragraph(
        "● <b>推移が物語を語る：</b>レーティングの折れ線は、各球団の浮沈（好調期・失速・"
        "終盤の追い上げ）を1本の線で可視化する。", BULLET))
    P(Spacer(1, 6))
    P(Paragraph("1. Eloレーティングの推移", H2))
    P(img(os.path.join(FIG, "fig1_trajectories.png"), 170))
    P(Paragraph("図1：注目5球団のElo推移（全球団1500開始）。上昇=地力向上、下降=低迷。", CAP))
    P(Paragraph(
        "強豪は右肩上がり、下位は下降を続ける。順位表が『結果』を示すのに対し、Eloの推移は"
        "『いつ強くなった/崩れたか』という過程を捉える。連勝・連敗の効果も曲線の傾きに表れる。", BODY))
    P(Paragraph("2. 最終Elo パワーランキング", H2))
    P(img(os.path.join(FIG, "fig2_ranking.png"), 150))
    P(Paragraph("図2：シーズン終了時のElo（1500=平均, 括弧内=勝敗）。", CAP))

    P(PageBreak())
    P(Paragraph("3. 予測精度の検証（ブートストラップCI付き）", H2))
    P(img(os.path.join(FIG, "fig3_accuracy.png"), 140))
    P(Paragraph("図3：事前Elo予想の的中率＋95%CI。コイン投げ・ホーム有利ベースラインと比較。", CAP))
    P(Paragraph(
        "モデルは『作って終わり』ではなく予測力で評価すべきだ。ただし正直に言えば、Eloのホーム"
        f"有利ベースラインに対する上乗せは <b>{res['edge']*100:+.1f}pt（p={res['edge_p']:.2f}）で有意水準に届かない</b>。"
        "野球は1試合の分散が極端に大きく（強豪でも4割負ける）、どんなモデルでも的中率の天井は低い。"
        "『体系的な優位はごく僅か』と示すことこそ、誠実な予測評価である。", BODY))
    P(Paragraph("4. 較正（キャリブレーション）と適正スコア", H2))
    P(img(os.path.join(FIG, "fig5_calibration.png"), 128))
    P(Paragraph("図5：予測ホーム勝率（十分位）vs 実際のホーム勝率。対角線に乗るほど確率が正確。", CAP))
    P(Paragraph(
        "的中率（0/1）だけでなく<b>確率としての正確さ</b>も評価した。予測勝率をビンに分けると"
        "実際の勝率とほぼ対角線に乗り、モデルは<b>よく較正されている</b>。Brier="
        f"{res['brier']:.3f}（ベースライン {res['brier_base']:.3f}, Brier Skill Score {res['bss']:+.3f}）、"
        f"対数損失 {res['logloss']:.3f}（ベースライン {res['logloss_base']:.3f}）。"
        "＝確率の質は僅かに勝るが、単一試合の識別力は限られる、という二面を同時に示す。", BODY))
    P(Paragraph("5. 最終Elo vs 実際の勝率", H2))
    P(img(os.path.join(FIG, "fig4_elo_vs_wins.png"), 145))
    P(Paragraph("図4：最終Eloと実際の勝率の関係（相関の高さ＝構築の妥当性）。", CAP))
    P(Paragraph("6. 結論と用途", H2))
    P(Paragraph(
        "● <b>単一指標で地力を要約：</b>Eloは相手の強さ・ホーム・得点差を織り込んだ、"
        "順位表より情報量の多い『パワーランキング』を提供する。", BULLET))
    P(Paragraph(
        "● <b>用途：</b>試合前の勝率予測、プレーオフ確率のシミュレーション入力、"
        "移籍/監督交代など介入前後の地力変化の測定などに使える。", BULLET))
    P(Spacer(1, 4))
    P(Paragraph("限界とデータ出典", H2))
    P(Paragraph(
        f"● Eloのハイパラ（K={res['k']:.0f}, ホーム補正{res['hfa']:.0f}, 得点差乗数）は簡易設定で、"
        "最適化していない（先発投手・故障・移動などは未考慮）。1500開始のため序盤は不安定。"
        "野球の1試合予測は上限が低い点に留意（本分析でも有意なベースライン超えは示せず）。単季。<br/>"
        "● 評価：予測は事前（online/prequential）。的中率CIと『ベースライン超え』はゲーム再標本"
        "ブートストラップ（10,000反復）。確率評価は Brier / Brier Skill Score / 対数損失 / 十分位較正。<br/>"
        "● データ：MLB Stats API（statsapi.mlb.com/schedule, gameType=R, 2025）。"
        "生成：01_fetch → 02_analyze → 03_report。", SMALL))
    doc.build(st); return out


def main():
    with open(os.path.join(DATA, "results_elo.json"), encoding="utf-8") as f:
        res = json.load(f)
    sans, serif = register_pdf_fonts()
    print("PDF:", build(res, sans, serif))


if __name__ == "__main__":
    main()
