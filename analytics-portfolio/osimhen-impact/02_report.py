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
        header = ["指標", "あり", "なし", "相対差", "95%信頼区間", "p値", "FDR", "有意?"]
        rows = [header]
        for m in ["gf_pg", "sh_pg", "conv", "ppg", "poss", "oppsh_pg"]:
            d = res["metrics"][m]
            rows.append([d["label"], f"{d['on']}", f"{d['off']}", f"{d['rel_pct']:+.0f}%",
                         f"[{d['rel_ci'][0]:+.0f}%, {d['rel_ci'][1]:+.0f}%]", f"{d['p_perm']:.3f}",
                         f"{d.get('p_fdr', float('nan')):.3f}", "◯" if d["sig"] else "×"])
        t = Table(rows, colWidths=[104, 40, 40, 50, 108, 42, 42, 36], repeatRows=1)
        t.setStyle(TableStyle([
            ("FONTNAME", (0, 0), (-1, -1), sans), ("FONTSIZE", (0, 0), (-1, -1), 8.6),
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(DRED)), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("ALIGN", (1, 0), (-1, -1), "CENTER"), ("ALIGN", (0, 0), (0, -1), "LEFT"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f4eef0")]),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#ccc")),
            ("TOPPADDING", (0, 0), (-1, -1), 3.2), ("BOTTOMPADDING", (0, 0), (-1, -1), 3.2)]))
        return t

    M = res["metrics"]; P_ = res["poisson"]; o = res["osimhen"]; bal = res["balance"]
    ML = res["minute_level"]; OD = res["overdispersion"]
    st = []; P = st.append
    P(Paragraph("ビクター・オシムヘンの因果的インパクト ―― 統計的に検証する", H1))
    P(Paragraph("【シグネチャー分析 v2】『ガラタサライはオシムヘン頼み』は本当か、それとも小標本の錯覚か", H2))
    P(Paragraph(f"データ：FBref（ガラタサライ 2025-26 スュペル・リグ 34試合＋ゴールログ, ユーザーCSV export）＋最終順位表 &nbsp;|&nbsp; "
                f"手法：分レベルon/off（露出オフセット）・ブートストラップ・並べ替え検定・相手補正ポアソン回帰（{res['B']:,}反復） &nbsp;|&nbsp; 作成：Utku Özdemir", SUB))
    P(HRFlowable(width="100%", thickness=1, color=colors.HexColor(DRED), spaceBefore=6, spaceAfter=9))
    P(Paragraph("問い（ビジネス上の意思決定）", H2))
    P(Paragraph(
        "『スター選手を欠くとチームはどれだけ落ちるか』は、移籍・年俸・ローテーション判断に直結する。"
        f"オシムヘンは{res['n_on']}試合に出場、{res['n_off']}試合を欠場した。素朴に平均を比べれば"
        "『いると強い』と見える ―― だが<b>わずか12試合</b>の差を、実力と断定してよいのか？"
        "本分析は点推定に留まらず、<b>不確実性まで定量化</b>し、さらに<b>分レベル・相手の強さ・多重検定・過分散</b>まで踏み込んで答える。", BODY))
    P(Paragraph("主な発見：", BODY))
    P(Paragraph(
        f"● <b>方向は一貫してプラス：</b>あり試合は 1試合 {M['gf_pg']['on']}点 vs なし {M['gf_pg']['off']}点"
        f"（<b>{M['gf_pg']['rel_pct']:+.0f}%</b>）。<b>分レベル</b>でも、ピッチ上の得点率は不在時の <b>×{ML['rr']}</b> 倍"
        f"（{ML['rate_on']} vs {ML['rate_off']} 得点/90分）。", BULLET))
    P(Paragraph(
        f"● <b>効果は『攻撃』に限定（プラセボ検証）：</b>失点率は分レベルで ×{ML['crr']}（p={ML['cp_binom']:.2f}）とほぼ不変。"
        "ストライカーなら守備は動かないはず ―― その予測通り。効果の在り処は攻撃だと裏づく。", BULLET))
    P(Paragraph(
        f"● <b>相手補正で効果はむしろ拡大：</b>オシムヘンは<b>より強い相手</b>と対戦していた（平均勝点 {bal['opp_pts_on']:.0f} vs "
        f"{bal['opp_pts_off']:.0f}）。相手の強さを補正すると得点効果は ×{P_['irr_on']}（p={P_['p_on']:.2f}）へ上昇 ―― "
        "素朴な比較は彼を<b>過小評価</b>していた。相手の強さ自体も有意（+1SDで ×{:.2f}, p={:.3f}）。".format(P_['irr_opp'], P_['p_opp']), BULLET))
    P(Paragraph(
        f"● <b>それでも『有意』の一歩手前：</b>全ての95%区間は依然として境界（×1／0）を含み、多重検定(FDR)補正後も有意なし。"
        f"過分散はなく（分散比 {OD['pearson_disp']}）、過分散補正モデルでも p={OD['quasi_p_on']:.3f} と<b>境界域</b>。"
        "<b>12試合の欠場では確証に届かない</b>という結論は堅牢。", BULLET))
    P(Spacer(1, 5))
    P(Paragraph("表1：オシムヘンあり vs なし ―― 効果と統計的有意性（試合レベル）", H2))
    P(metrics_table())
    P(Paragraph(f"相対差＝(あり−なし)/なし。95%区間＝ブートストラップ({res['B']:,}回)。p値＝並べ替え検定（両側）。"
                f"FDR＝Benjamini-Hochberg多重検定補正。有意?＝区間が0を外れるか。欠場{res['n_off']}試合の小標本のため区間は広い。", SMALL))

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
    P(Paragraph("3. 分レベル on/off ―― 試合平均より強力な検証（v2の目玉）", H2))
    P(img(os.path.join(FIG, "fig5_minute_level.png"), 172))
    P(Paragraph("図5：出場を『分』に分解。左＝得点（攻撃）率、右＝失点（守備）率。露出＝ピッチ上の90分換算。", CAP))
    P(Paragraph(
        f"22対12の試合平均は情報を捨てている。そこで全ての試合分を『オシムヘンがピッチ上（{ML['exp_on_90']:.0f}試合分）』と"
        f"『不在（{ML['exp_off_90']:.0f}試合分：交代前後＋全欠場）』に分割し、"
        f"露出オフセット付きで得点率を比較した ―― 標本は得点イベント<b>{ML['total_goals']}件</b>に増える。"
        f"結果：ピッチ上の得点率は <b>×{ML['rr']}</b> [{ML['rr_ci'][0]}–{ML['rr_ci'][1]}]（{ML['rate_on']} vs {ML['rate_off']}/90, p={ML['p_binom']:.2f}）。"
        f"一方<b>失点率は ×{ML['crr']}</b>（p={ML['cp_binom']:.2f}）とほぼ不変 ―― これは強力な<b>プラセボ検証</b>だ："
        "ストライカーの効果が守備に出ないことは、攻撃側の差が偶然のアーティファクトでない傍証になる。", BODY))
    P(Paragraph("4. 効果はどこに？ 創出 vs フィニッシュ", H2))
    P(img(os.path.join(FIG, "fig3_decomposition.png"), 158))
    P(Paragraph("図3：得点＝シュート数×決定率 の分解。シュート数は不変、差は決定率に集中。", CAP))
    P(Paragraph(
        "チームはオシムヘン不在でもシュート数を維持し（支配率はむしろ上昇）、落ちるのは決定率だけ。"
        "これは『点取り屋の不在＝フィニッシュの喪失』という直感と整合し、効果の方向とメカニズムに一貫性を与える。", BODY))

    P(PageBreak())
    P(Paragraph("5. 相手の強さ＋ホーム補正モデル（ポアソン回帰）", H2))
    P(img(os.path.join(FIG, "fig4_poisson_irr.png"), 165))
    P(Paragraph("図4：得点 ~ オシムヘン出場 + ホーム + 相手の強さ のポアソン回帰。発生率比(IRR)×1が『効果なし』。", CAP))
    P(Paragraph(
        f"重要な交絡の発見：オシムヘンの出場試合は<b>相手が強かった</b>（相手の最終勝点 平均 {bal['opp_pts_on']:.0f} vs 不在時 {bal['opp_pts_off']:.0f}）。"
        f"つまり素朴な比較は彼に<b>不利</b>だった。相手の強さとホーム（{bal['home_share_on']*100:.0f}% vs {bal['home_share_off']*100:.0f}%）を"
        f"補正すると、オシムヘン効果は ×{P_['irr_on']} [{P_['irr_on_ci'][0]}–{P_['irr_on_ci'][1]}]（p={P_['p_on']:.2f}）へ<b>上昇</b>。"
        f"相手の強さ自体も有意（+1SDで得点 ×{P_['irr_opp']}, p={P_['p_opp']:.3f}）でモデルの妥当性を裏づける。"
        f"過分散はなく（Pearson分散比 {OD['pearson_disp']}）、過分散補正（準ポアソン）でも p={OD['quasi_p_on']:.3f} と結論は変わらない。", BODY))

    P(PageBreak())
    P(Paragraph("6. 結論と実務的示唆", H2))
    P(Paragraph(
        f"● <b>方向は堅牢、だが確証には一歩届かない：</b>試合平均・分レベル・相手補正のいずれでも効果はプラス"
        f"（相手補正後 ×{P_['irr_on']}、分レベル ×{ML['rr']}）。しかし12試合の欠場では95%区間が境界を含み、"
        "多重検定補正後も有意には至らない。過大評価も過小評価もすべきでない。", BULLET))
    P(Paragraph(
        "● <b>効果の性質は攻撃・フィニッシュ：</b>失点率は動かず（プラセボ）、チャンスは作れており、落ちるのは決定力。"
        "→ 代替案は『創出型』ではなく『仕留められるストライカー』が理にかなう。", BULLET))
    P(Paragraph(
        "● <b>分析設計の教訓：</b>素朴なon/off平均は、彼が強い相手と対戦していたことで<b>効果を過小評価</b>していた。"
        "相手補正・分レベル露出・プラセボ検証を重ねて初めて、効果の『大きさ・在り処・頑健性』が見える。", BULLET))
    P(Paragraph(
        "● <b>意思決定への含意：</b>移籍・年俸交渉で『12試合の落ち込み』を根拠に大きく動くのは依然リスキー。"
        "シグナルは方向として強まったが確証は追加データ（次シーズン、CL含む）で更新すべき。"
        "『分からないことを分からないと示す』ことこそ、分析の価値である。", BULLET))
    P(Spacer(1, 4))
    P(Paragraph("補足：オシムヘン個人の貢献（あり試合内）", H2))
    P(Paragraph(
        f"あり{res['n_on']}試合でチーム総得点{o['team_gf_on']}点のうち、オシムヘンは{o['g']}ゴール＋{o['a']}アシスト"
        f"（得点関与率 {o['involve']*100:.0f}%）。個人の生産性は高く、上記の『効果はありそう』という方向性とは矛盾しない。", SMALL))
    P(Paragraph("限界とデータ出典", H2))
    P(Paragraph(
        f"● <b>因果の限界：</b>on/offは疑似実験であり真のランダム化ではない。相手の強さ（最終勝点）とホームは補正したが、"
        "けがの文脈・戦術変更・チームメイトの入替は完全には統制していない。<br/>"
        "● <b>分レベルの近似：</b>ピッチ上の区間は各試合の『先発/途中出場＋出場分数』から推定（正確な交代分ではない）。"
        "ロスタイムは前後半末に丸めた。失点ログは分付きで得られたため守備プラセボに使用（得点77・失点30はGF/GAと一致）。<br/>"
        f"● <b>最大の制約は依然、欠場{res['n_off']}試合の小標本</b>。分レベルで検出力は上がったが確証には不足。<br/>"
        "● データ：FBref（ガラタサライ 2025-26 スュペル・リグ、ユーザーCSV export：日程・シュート(自/相手)・"
        "ゴールログ(得点/失点・分)・オシムヘン試合ログ）＋Wikipedia最終順位表（相手の強さ, 自動取得・データと整合を確認）。"
        "手法：分レベル率比（露出オフセット・条件付き二項検定）＋ブートストラップCI＋並べ替え検定(FDR補正)＋"
        "相手補正ポアソンGLM＋過分散診断（statsmodels）。生成：00_fetch_opponents → 01_analyze → 02_report。", SMALL))
    doc.build(st); return out


def main():
    with open(os.path.join(DATA, "results_impact.json"), encoding="utf-8") as f:
        res = json.load(f)
    sans, serif = register_pdf_fonts()
    print("PDF:", build(res, sans, serif))


if __name__ == "__main__":
    main()
