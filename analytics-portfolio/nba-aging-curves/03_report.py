# -*- coding: utf-8 -*-
"""03_report.py — Japanese PDF for the NBA aging-curve (delta method) analysis."""
import os, json
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data")
FIG = os.path.join(HERE, "fig"); REPORT = os.path.join(HERE, "report"); os.makedirs(REPORT, exist_ok=True)
BLUE = "#1d4e89"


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
    out = os.path.join(REPORT, "nba_aging_curves_report.pdf")
    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=17*mm, rightMargin=17*mm, topMargin=15*mm, bottomMargin=15*mm,
                            title="NBA Aging Curves (Delta Method)", author="Utku Özdemir")
    H1 = ParagraphStyle("H1", fontName=sans, fontSize=16.5, leading=21, textColor=colors.HexColor(BLUE), spaceAfter=4)
    H2 = ParagraphStyle("H2", fontName=sans, fontSize=13, leading=18, textColor=colors.HexColor(BLUE), spaceBefore=8, spaceAfter=5)
    SUB = ParagraphStyle("SUB", fontName=serif, fontSize=10.5, leading=15, textColor=colors.HexColor("#444"))
    BODY = ParagraphStyle("BODY", fontName=serif, fontSize=10.2, leading=16.3, wordWrap="CJK", spaceAfter=6, alignment=4)
    BULLET = ParagraphStyle("B", fontName=serif, fontSize=10.2, leading=15.8, wordWrap="CJK", leftIndent=12, spaceAfter=3)
    SMALL = ParagraphStyle("S", fontName=serif, fontSize=8.5, leading=12.3, wordWrap="CJK", textColor=colors.HexColor("#666"))
    CAP = ParagraphStyle("C", fontName=serif, fontSize=8.5, leading=12, textColor=colors.HexColor("#666"), alignment=1, spaceBefore=2, spaceAfter=8)

    def img(p, wmm, hmm=225):
        from reportlab.platypus import Image
        ir = Image(str(p)); iw, ih = ir.drawWidth, ir.drawHeight
        w = wmm*mm; h = ih*(w/iw)
        if h > hmm*mm:
            h = hmm*mm; w = iw*(h/ih)
        ir.drawWidth, ir.drawHeight = w, h; return ir

    st = []; P = st.append
    P(Paragraph("NBA 加齢曲線 ―― 選手はいつピークを迎え、どう衰えるか", H1))
    P(Paragraph("デルタ法による、年齢と生産性の関係の推定", H2))
    P(Paragraph(f"データ：stats.nba.com（nba_api, {res['seasons']}, 12シーズン） &nbsp;|&nbsp; "
                f"{res['n_players']}名・{res['n_pairs']:,}の連続シーズンペア &nbsp;|&nbsp; 作成：Utku Özdemir", SUB))
    P(HRFlowable(width="100%", thickness=1, color=colors.HexColor(BLUE), spaceBefore=6, spaceAfter=9))
    P(Paragraph("概要（エグゼクティブ・サマリー）", H2))
    P(Paragraph(
        "『選手は何歳がピークか』は、単純に年齢別の平均を取ると誤る ―― 高齢まで残るのは優秀な選手"
        "だけ（生存バイアス）だからだ。本分析は<b>デルタ法</b>（同一選手の『翌年との差』を年齢ごとに"
        "平均し累積する手法）でこのバイアスを除き、加齢と生産性の関係を推定した。", BODY))
    P(Paragraph("主な発見：", BODY))
    _cc = res["peak_ci"]["comp36"]; _cp = res["peak_ci"]["pts36"]; _ct = res["peak_ci"]["ts"]
    P(Paragraph(
        f"● <b>総合生産性のピークは {res['peak_comp36']}歳（95%CI [{_cc[0]}, {_cc[1]}]）：</b>"
        "得点・リバウンド・アシスト・スティール・ブロックからターンオーバーを引いた総合力(impact/36)は"
        "20代前半で急伸し、20代中盤で頂点に達する（信頼区間は選手ブートストラップで推定）。", BULLET))
    P(Paragraph(
        f"● <b>『量』は早く、『効率』は遅い（ただし傾向）：</b>得点量のピークは {res['peak_pts36']}歳 "
        f"[{_cp[0]}, {_cp[1]}]、シュート効率(TS%)は {res['peak_ts']}歳 [{_ct[0]}, {_ct[1]}] と遅い。"
        f"ただし『効率が有意に遅い』かは p={res['peak_diff_ts_pts_p']:.3f} で<b>断定できない（方向性のみ）</b>。", BULLET))
    P(Paragraph(
        "● <b>下降は加速する：</b>ピーク後の低下は緩やかに始まるが、30代に入ると加速する。"
        "契約・トレード評価では『残り年数』をこの曲線で見積もるのが定石。", BULLET))
    P(Paragraph(
        "● <b>実務的含意：</b>若手（20代前半）はまだ伸びしろがあり、ベテランは総合力が落ちても"
        "効率（役割を絞れば）で貢献し得る ―― 補強の年齢戦略に直結する。", BULLET))
    P(Spacer(1, 6))
    P(Paragraph("1. 総合生産性の加齢曲線（信頼区間付き）", H2))
    P(img(os.path.join(FIG, "fig1_aging_composite.png"), 168))
    P(Paragraph("図1：impact/36 の累積デルタ曲線（ピーク=0）。青帯＝選手ブートストラップ95%区間、金帯＝ピーク年齢の95%CI。", CAP))
    P(Paragraph(
        f"曲線は19歳から{res['peak_comp36']}歳まで一貫して上昇し、その後低下する。"
        f"ピーク年齢の95%CIは [{res['peak_ci']['comp36'][0]}, {res['peak_ci']['comp36'][1]}] と"
        "『20代中盤』に収まる。デルタ法ゆえ絶対値ではなく『ピークからの相対差』を表す点に注意。", BODY))

    P(PageBreak())
    P(Paragraph("2. 『量』と『効率』のピークのズレ", H2))
    P(img(os.path.join(FIG, "fig2_scoring_vs_efficiency.png"), 168))
    P(Paragraph("図2：得点/36（赤）とTS%効率（緑）を各々のピーク=1.0で正規化し形状比較。", CAP))
    P(Paragraph(
        "得点量は身体能力（スピード・爆発力）に依存し早くピークアウトするのに対し、"
        "シュート効率は技術・判断・経験に依存し、ピークが遅い傾向。"
        f"ただし両ピーク差の検定は p={res['peak_diff_ts_pts_p']:.3f} で、"
        "『効率が有意に遅い』とまでは言えない ―― <b>方向は明確だが確証には至らない</b>のが誠実な結論"
        "（TS%ピークの信頼区間が広いため）。", BODY))
    P(Paragraph("3. 成長 vs 衰え（年齢別の前年比変化）", H2))
    P(img(os.path.join(FIG, "fig3_dev_vs_decline.png"), 165))
    P(Paragraph("図3：年齢ごとの平均前年比変化。緑=平均で成長、赤=平均で低下。ゼロ交差がピーク帯。", CAP))

    P(PageBreak())
    P(Paragraph("4. 結論", H2))
    P(Paragraph(
        f"● <b>ピークは中盤の20代（総合 {res['peak_comp36']}歳）：</b>直感より少し早い。"
        "若手の伸びは大きく、20代後半で頭打ち、30代で下降が加速。", BULLET))
    P(Paragraph(
        "● <b>スキルは長持ちする：</b>効率(TS%)は遅くピークを迎え長く保たれる。"
        "ベテランの価値は『量』ではなく『効率と役割最適化』にある。", BULLET))
    P(Paragraph(
        "● <b>意思決定への応用：</b>複数年契約やトレードの是非は、選手の現年齢を"
        "この曲線に当てはめ『残存価値』を見積もることで、より根拠を持って判断できる。", BULLET))
    P(Spacer(1, 5))
    P(Paragraph("限界とデータ出典", H2))
    P(Paragraph(
        f"● デルタ法は生存バイアスを軽減するが、除去はしない（衰えた選手は翌年に規定分を満たさず"
        f"ペアから抜ける＝『生き残った選手』の変化に寄る＝下降を過小評価しがち）。"
        f"対象は各季{res['min_minutes']}分以上のローテ選手、各年齢は{res['min_pairs']}ペア以上。"
        f"ピーク年齢・曲線の95%CIは選手単位のクラスター・ブートストラップ（{res['B']:,}反復）。"
        "impact/36 は簡易な箱スコア合成（位置・守備の質は反映しない）。<br/>"
        "● データ：stats.nba.com（nba_api: leaguedashplayerstats, Base/Totals, 2013-14〜2024-25）。"
        "生成：01_fetch → 02_analyze → 03_report。", SMALL))
    doc.build(st); return out


def main():
    with open(os.path.join(DATA, "results_aging.json"), encoding="utf-8") as f:
        res = json.load(f)
    sans, serif = register_pdf_fonts()
    print("PDF:", build(res, sans, serif))


if __name__ == "__main__":
    main()
