# -*- coding: utf-8 -*-
"""02_report.py — Japanese PDF for the Osimhen causal-impact SIGNATURE project."""
import os, json
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data")
FIG = os.path.join(HERE, "fig"); REPORT = os.path.join(HERE, "report"); os.makedirs(REPORT, exist_ok=True)
DRED = "#7A1128"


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
    out = os.path.join(REPORT, "osimhen_impact_report.pdf")
    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=17*mm, rightMargin=17*mm, topMargin=15*mm, bottomMargin=15*mm,
                            title="Osimhen Causal Impact (Signature)", author="Utku Özdemir")
    H1 = ParagraphStyle("H1", fontName=sans, fontSize=16, leading=20, textColor=colors.HexColor(DRED), spaceAfter=4)
    H2 = ParagraphStyle("H2", fontName=sans, fontSize=13, leading=18, textColor=colors.HexColor(DRED), spaceBefore=8, spaceAfter=5)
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

    def metrics_table():
        header = ["指標", "あり", "なし", "相対差", "95%信頼区間", "p値", "有意?"]
        rows = [header]
        for m in ["gf_pg", "sh_pg", "conv", "ppg", "poss", "oppsh_pg"]:
            d = res["metrics"][m]
            rows.append([d["label"], f"{d['on']}", f"{d['off']}", f"{d['rel_pct']:+.0f}%",
                         f"[{d['rel_ci'][0]:+.0f}%, {d['rel_ci'][1]:+.0f}%]", f"{d['p_perm']:.3f}",
                         "◯" if d["sig"] else "×"])
        t = Table(rows, colWidths=[110, 44, 44, 54, 118, 46, 42], repeatRows=1)
        t.setStyle(TableStyle([
            ("FONTNAME", (0, 0), (-1, -1), sans), ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(DRED)), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("ALIGN", (1, 0), (-1, -1), "CENTER"), ("ALIGN", (0, 0), (0, -1), "LEFT"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f4eef0")]),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#ccc")),
            ("TOPPADDING", (0, 0), (-1, -1), 3.2), ("BOTTOMPADDING", (0, 0), (-1, -1), 3.2)]))
        return t

    M = res["metrics"]; P_ = res["poisson"]; o = res["osimhen"]; bal = res["balance"]
    st = []; P = st.append
    P(Paragraph("ビクター・オシムヘンの因果的インパクト ―― 統計的に検証する", H1))
    P(Paragraph("【シグネチャー分析】『ガラタサライはオシムヘン頼み』は本当か、それとも小標本の錯覚か", H2))
    P(Paragraph(f"データ：FBref（ガラタサライ 2025-26 スュペル・リグ 34試合, ユーザーCSV export） &nbsp;|&nbsp; "
                f"手法：ブートストラップ・並べ替え検定・ポアソン回帰（{res['B']:,}反復） &nbsp;|&nbsp; 作成：Utku Özdemir", SUB))
    P(HRFlowable(width="100%", thickness=1, color=colors.HexColor(DRED), spaceBefore=6, spaceAfter=9))
    P(Paragraph("問い（ビジネス上の意思決定）", H2))
    P(Paragraph(
        "『スター選手を欠くとチームはどれだけ落ちるか』は、移籍・年俸・ローテーション判断に直結する。"
        f"オシムヘンは{res['n_on']}試合に出場、{res['n_off']}試合を欠場した。素朴に平均を比べれば"
        "『いると強い』と見える ―― だが<b>わずか12試合</b>の差を、実力と断定してよいのか？"
        "本分析は点推定に留まらず、<b>不確実性まで定量化</b>して答える。", BODY))
    P(Paragraph("主な発見：", BODY))
    P(Paragraph(
        f"● <b>点推定は明確にプラス：</b>あり試合は 1試合 {M['gf_pg']['on']}点、なし {M['gf_pg']['off']}点"
        f"（<b>{M['gf_pg']['rel_pct']:+.0f}%</b>）。決定率も {M['conv']['rel_pct']:+.0f}%、勝点も {M['ppg']['rel_pct']:+.0f}%高い。", BULLET))
    P(Paragraph(
        f"● <b>しかし統計的には未証明：</b>全指標でブートストラップ95%信頼区間が0をまたぎ、"
        f"並べ替え検定のp値も 0.17〜0.60。<b>12試合では『偶然ではない』と言い切れない</b>。", BULLET))
    P(Paragraph(
        f"● <b>効果の在り処は『フィニッシュ』：</b>シュート数はほぼ不変（{M['sh_pg']['rel_pct']:+.0f}%, p={M['sh_pg']['p_perm']:.2f}）、"
        f"むしろ支配率は欠場時に高い（{M['poss']['rel_pct']:+.0f}%）。差は<b>決定率</b>に集中 → "
        "欠くのは『チャンス創出』ではなく『仕留める力』。", BULLET))
    P(Paragraph(
        f"● <b>ホーム補正後も同じ：</b>ポアソン回帰でオシムヘン出場は得点を <b>×{P_['irr_on']}</b> 倍"
        f"（95%区間 [{P_['irr_on_ci'][0]}, {P_['irr_on_ci'][1]}], p={P_['p_on']:.2f}）。効果はプラス方向だが、"
        "区間が×1を含むため確証には至らない。", BULLET))
    P(Spacer(1, 5))
    P(Paragraph("表1：オシムヘンあり vs なし ―― 効果と統計的有意性", H2))
    P(metrics_table())
    P(Paragraph(f"相対差＝(あり−なし)/なし。95%区間＝ブートストラップ({res['B']:,}回)。p値＝並べ替え検定（両側）。"
                f"有意?＝区間が0を外れるか。欠場{res['n_off']}試合の小標本のため、区間は広い。", SMALL))

    P(PageBreak())
    P(Paragraph("1. 効果と不確実性", H2))
    P(img(os.path.join(FIG, "fig1_effects_ci.png"), 168))
    P(Paragraph("図1：各指標の相対差（点）とブートストラップ95%信頼区間（線）。0をまたげば有意でない。", CAP))
    P(Paragraph(
        "点推定はすべて『あり』側に有利だが、信頼区間は例外なく0をまたぐ。"
        "これは『効果が無い』ことの証明ではなく、『12試合では効果の有無を判別できない』という"
        "サンプル不足のサインである ―― データ分析で最も誤解されやすい点だ。", BODY))
    P(Paragraph("2. これは偶然か、実力か（並べ替え検定）", H2))
    P(img(os.path.join(FIG, "fig2_permutation.png"), 172))
    P(Paragraph("図2：出場ラベルを無作為に入れ替えた『帰無分布』。観測値（赤線）が裾にあるほど偶然では説明しにくい。", CAP))
    P(Paragraph(
        "観測された得点差(+0.67)は帰無分布の右の裾に位置するが、"
        "偶然でこれ以上の差が出る確率(p)は約19%あり、慣例の5%基準には届かない。"
        "『効果はありそう、だが証明には試合数が足りない』という淡いシグナルだ。", BODY))

    P(PageBreak())
    P(Paragraph("3. 効果はどこに？ 創出 vs フィニッシュ", H2))
    P(img(os.path.join(FIG, "fig3_decomposition.png"), 165))
    P(Paragraph("図3：得点＝シュート数×決定率 の分解。シュート数は不変、差は決定率に集中。", CAP))
    P(Paragraph(
        "チームはオシムヘン不在でもシュート数を維持し（支配率はむしろ上昇）、落ちるのは決定率だけ。"
        "これは『点取り屋の不在＝フィニッシュの喪失』という直感と整合し、"
        "効果の方向とメカニズムに一貫性を与える（ただし統計的有意性とは別問題）。", BODY))
    P(Paragraph("4. ホーム補正モデル（ポアソン回帰）", H2))
    P(img(os.path.join(FIG, "fig4_poisson_irr.png"), 165))
    P(Paragraph("図4：得点 ~ オシムヘン出場 + ホーム のポアソン回帰。発生率比(IRR)×1が『効果なし』。", CAP))
    P(Paragraph(
        f"あり試合はホーム比率がやや高い（{bal['home_share_on']*100:.0f}% vs {bal['home_share_off']*100:.0f}%）ため、"
        "ホーム要因を補正。それでもオシムヘン効果はプラス方向のまま（ただし区間は×1を含む）。", BODY))

    P(PageBreak())
    P(Paragraph("5. 結論と実務的示唆", H2))
    P(Paragraph(
        f"● <b>直感は方向として支持されるが、証明されてはいない：</b>あり試合は得点{M['gf_pg']['rel_pct']:+.0f}%・"
        "勝点も上だが、12試合の欠場では統計的有意には届かない。過大評価も過小評価もすべきでない。", BULLET))
    P(Paragraph(
        "● <b>効果の性質はフィニッシュ：</b>チャンスは作れている。欠けるのは決定力。"
        "→ 代替案は『創出型』ではなく『仕留められるストライカー』が理にかなう。", BULLET))
    P(Paragraph(
        "● <b>意思決定への含意：</b>移籍・年俸交渉で『12試合の落ち込み』を根拠に大きく動くのは危険。"
        "シグナルは弱く、追加データ（次シーズン、CL含む）で更新すべき。"
        "『分からないことを分からないと示す』ことこそ、分析の価値である。", BULLET))
    P(Spacer(1, 4))
    P(Paragraph("補足：オシムヘン個人の貢献（あり試合内）", H2))
    P(Paragraph(
        f"あり{res['n_on']}試合でチーム総得点{o['team_gf_on']}点のうち、オシムヘンは{o['g']}ゴール＋{o['a']}アシスト"
        f"（得点関与率 {o['involve']*100:.0f}%）。個人の生産性は高く、上記の『効果はありそう』という方向性とは矛盾しない。", SMALL))
    P(Paragraph("限界とデータ出典", H2))
    P(Paragraph(
        f"● <b>因果の限界：</b>試合レベルのon/offは疑似実験であり、真のランダム化ではない。"
        "対戦相手の質・けがの文脈・戦術変更を完全には統制していない（ホームのみ補正）。"
        f"欠場{res['n_off']}試合の小標本が最大の制約。分単位の出場/退場データは無く試合単位。<br/>"
        "● データ：FBref（ガラタサライ 2025-26 スュペル・リグ、ユーザーCSV export：日程・シュート(自/相手)・"
        "オシムヘン試合ログ）。手法：ブートストラップCI＋並べ替え検定＋ポアソンGLM（statsmodels）。"
        "生成：01_analyze → 02_report。", SMALL))
    doc.build(st); return out


def main():
    with open(os.path.join(DATA, "results_impact.json"), encoding="utf-8") as f:
        res = json.load(f)
    sans, serif = register_pdf_fonts()
    print("PDF:", build(res, sans, serif))


if __name__ == "__main__":
    main()
