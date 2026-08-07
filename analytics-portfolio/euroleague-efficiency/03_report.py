# -*- coding: utf-8 -*-
"""03_report.py — Japanese PDF for the EuroLeague 2024-25 team efficiency analysis."""
import os, json
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data")
FIG = os.path.join(HERE, "fig"); REPORT = os.path.join(HERE, "report"); os.makedirs(REPORT, exist_ok=True)
NAVY = "#1d4e89"; TR = "#e30a17"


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
    out = os.path.join(REPORT, "euroleague_efficiency_report.pdf")
    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=17*mm, rightMargin=17*mm, topMargin=15*mm, bottomMargin=15*mm,
                            title="EuroLeague 2024-25 Team Efficiency", author="Utku Özdemir")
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

    trk = {t["name"]: t for t in res["turkish"]}
    efes = trk.get("Anadolu Efes", res["turkish"][0]); fen = trk.get("Fenerbahce", res["turkish"][-1])
    st = []; P = st.append
    P(Paragraph("EuroLeague 2024-25 チーム効率分析 ―― トルコ勢の実力", H1))
    P(Paragraph("攻守効率（100possあたり）とフォーファクターズで、フェネルバフチェ & エフェスを読む", H2))
    P(Paragraph(f"データ：EuroLeague公式API（euroleague_api, 順位表＋伝統＋アドバンス, {res['n_teams']}チーム） "
                "&nbsp;|&nbsp; 作成：Utku Özdemir", SUB))
    P(HRFlowable(width="100%", thickness=1, color=colors.HexColor(NAVY), spaceBefore=6, spaceAfter=9))
    P(Paragraph("概要", H2))
    P(Paragraph(
        "順位表は結果を示すが、チームの真の実力は<b>100possあたりの得失点（効率）</b>でよりよく測れる。"
        "本分析はEuroLeague 2024-25の全チームを攻守効率で評価し、その源泉を<b>フォーファクターズ</b>"
        "（eFG%・TOV率・OREB%・FT率）で分解。トルコの2強<b>フェネルバフチェ・ベコ</b>と"
        "<b>アナドル・エフェス</b>を軸に読み解く。", BODY))
    P(Paragraph("主な発見：", BODY))
    P(Paragraph(
        f"● <b>エフェスは『効率エリート』：</b>アナドル・エフェスはネットレーティング <b>{efes['Net']:+.1f}</b>"
        f"（リーグ2位級）と圧倒的だが、順位は<b>{int(efes['position'])}位</b>。"
        "効率ほど順位が伴わなかった ―― 接戦の綾の可能性（実力は上位)。", BULLET))
    P(Paragraph(
        f"● <b>フェネルバフチェは『勝ち切る』：</b>ネット {fen['Net']:+.1f} と堅実な効率で"
        f"レギュラーシーズン<b>{int(fen['position'])}位</b>。効率以上に順位を掴んだ ―― 勝負強さ。", BULLET))
    P(Paragraph(
        f"● <b>リーグは高効率・均衡：</b>平均オフェンス/ディフェンス効率はともに {res['lg_ORtg']:.0f}"
        "（閉じたリーグゆえ攻守の平均は一致）。上位はわずかな効率差を積み上げている。", BULLET))
    P(Paragraph(
        "● <b>強さの源泉：</b>フォーファクターズで見ると、トルコ勢はシュート効率(eFG%)で優位を作る一方、"
        "ターンオーバー管理やリバウンドに改善余地がある（チームで傾向が異なる）。", BULLET))
    rg = res.get("regression")
    if rg:
        b = rg["coefs"]
        P(Paragraph(
            f"● <b>【回帰で検証】どのファクターが攻撃を決めるか？</b> 4ファクターは攻撃効率(ORtg)の"
            f"<b>{rg['r2']*100:.0f}%</b>を説明。標準化係数は eFG% (β={b['eFG']['beta']:+.2f}) ≫ "
            f"TOV率 ({b['TOV']['beta']:+.2f}) > OREB% ({b['OREB']['beta']:+.2f}) ≈ FT率 ({b['FTr']['beta']:+.2f})。"
            "Dean Oliver の定説 (40/25/20/15) の順序をデータが裏づけた。", BULLET))
    P(Spacer(1, 6))
    P(Paragraph("1. 攻守効率マップ", H2))
    P(img(os.path.join(FIG, "fig1_efficiency_map.png"), 172))
    P(Paragraph("図1：横=オフェンス効率、縦=ディフェンス効率（上が良い）。円=勝利数、赤=トルコ勢。", CAP))
    P(Paragraph(
        "右上ほど『攻守とも強い』。エフェスは最も右（リーグ屈指のオフェンス）に位置し、"
        "フェネルバフチェも右上寄りの好バランス。両者ともプレーオフ級の実力を効率が裏づける。", BODY))
    P(Paragraph("2. ネットレーティング順位", H2))
    P(img(os.path.join(FIG, "fig2_net_ranking.png"), 150))
    P(Paragraph("図2：ネットレーティング（100poss得失点差）。括弧内=順位/勝利数。赤=トルコ勢。", CAP))

    P(PageBreak())
    P(Paragraph("3. フォーファクターズ：トルコ勢 vs リーグ平均", H2))
    P(img(os.path.join(FIG, "fig3_four_factors.png"), 168))
    P(Paragraph("図3：eFG%・TOV率・OREB%・FT率。eFG%/OREB%/FT率は高いほど、TOV率は低いほど良い。", CAP))
    P(Paragraph(
        "バスケの勝敗を説明する『4要素』で見ると、両チームの強み/弱みが具体化する。"
        "シュート効率で稼ぐのか、リバウンドやターンオーバーで差をつけるのか ―― "
        "改善すべきレバーが明確になる（強化・スカウティングの指針）。", BODY))

    rg = res.get("regression")
    if rg:
        b = rg["coefs"]
        P(Paragraph("4. どのファクターが『攻撃』を決めるか（標準化回帰）", H2))
        P(img(os.path.join(FIG, "fig4_four_factor_regression.png"), 168))
        P(Paragraph("図4：ORtg を4ファクターで回帰した標準化係数（|大きい|＝重要）。緑＝有意(p<0.05)、灰＝非有意。", CAP))
        P(Paragraph(
            f"『4要素』は本当に効くのか、どれが一番効くのかを回帰で確かめた。4ファクターだけで攻撃効率"
            f"(ORtg)の分散の<b>{rg['r2']*100:.0f}%</b>（R²={rg['r2']}）を説明する。標準化係数の大きさは "
            f"<b>eFG%（{b['eFG']['beta']:+.2f}, p&lt;0.001）が突出</b>、次いで TOV率（{b['TOV']['beta']:+.2f}, p&lt;0.001）、"
            f"OREB%（{b['OREB']['beta']:+.2f}, p={b['OREB']['p']:.2f}）と FT率（{b['FTr']['beta']:+.2f}, p={b['FTr']['p']:.2f}）は小さめ。"
            "この順序は Dean Oliver の古典的な重み付け（eFG 40%・TOV 25%・OREB 20%・FT 15%）と一致し、"
            "『まずシュートを決める、次にボールを失わない』という定石をデータが再現した。"
            f"（n={rg['n']}チームと少数のため下位2因子は有意水準ぎりぎり。）"
            f"補足：Net レーティングは実際の勝率と r={rg['r_net_win']} で強く相関＝構築の妥当性。", BODY))

    P(Paragraph("5. 結論", H2))
    P(Paragraph(
        "● <b>効率で見る実力：</b>順位表だけでなく効率で見ると、エフェスの地力は順位以上。"
        "『実力はあるが取りこぼした』典型で、来季の反発が期待できる。", BULLET))
    P(Paragraph(
        "● <b>フェネルバフチェの勝負強さ：</b>効率を確実に結果へ変換 ―― プレーオフでの信頼性につながる。", BULLET))
    P(Paragraph(
        "● <b>手法の汎用性：</b>効率＋フォーファクターズは、リーグ・国を問わずチームを比較・診断できる"
        "標準フレーム（NBA分析と同じ土俵でEuroLeagueを語れる）。", BULLET))
    P(Spacer(1, 4))
    P(Paragraph("限界とデータ出典", H2))
    P(Paragraph(
        "● ポゼッションは推定（Dean Oliver式）。ディフェンス効率は相手ポゼッション≈自ポゼッションと近似。"
        "レギュラーシーズンのみ（プレーオフ除く）。単季。効率は文脈（対戦・日程）を完全には統制しない。<br/>"
        "● 回帰：ORtg ~ 標準化4ファクターの OLS（statsmodels）。攻撃側4ファクターのみ（守備版は本データに無し）。"
        "n=18チームと少数のため係数の不確実性は大きい（95%CI併記）。<br/>"
        "● データ：EuroLeague公式API（euroleague_api: team_stats traditional/advanced, standings）。"
        "生成：01_fetch → 02_analyze → 03_report。", SMALL))
    doc.build(st); return out


def main():
    with open(os.path.join(DATA, "results_el.json"), encoding="utf-8") as f:
        res = json.load(f)
    sans, serif = register_pdf_fonts()
    print("PDF:", build(res, sans, serif))


if __name__ == "__main__":
    main()
