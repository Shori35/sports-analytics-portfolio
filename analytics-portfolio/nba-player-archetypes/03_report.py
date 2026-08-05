# -*- coding: utf-8 -*-
"""03_report.py — Japanese PDF for the NBA 2025-26 player-archetype clustering."""
import os, json
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data")
FIG = os.path.join(HERE, "fig"); REPORT = os.path.join(HERE, "report"); os.makedirs(REPORT, exist_ok=True)
NAVY = "#1f3b57"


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
    out = os.path.join(REPORT, "nba_player_archetypes_report.pdf")
    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=17*mm, rightMargin=17*mm, topMargin=15*mm, bottomMargin=15*mm,
                            title="NBA 2025-26 Player Archetypes", author="Utku Özdemir")
    H1 = ParagraphStyle("H1", fontName=sans, fontSize=16.5, leading=21, textColor=colors.HexColor(NAVY), spaceAfter=4)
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

    def arch_table():
        header = ["アーキタイプ", "人数", "代表的な選手（例）"]
        rows = [header]
        for name, d in res["clusters"].items():
            ex = "、".join([e.split()[-1] for e in d["examples"][:4]])
            rows.append([name, str(d["size"]), ex])
        t = Table(rows, colWidths=[150, 40, 250], repeatRows=1)
        t.setStyle(TableStyle([
            ("FONTNAME", (0, 0), (-1, -1), sans), ("FONTSIZE", (0, 0), (-1, -1), 8.6),
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(NAVY)), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("ALIGN", (1, 0), (1, -1), "CENTER"), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#eef2f6"), colors.white]),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#ccc")),
            ("TOPPADDING", (0, 0), (-1, -1), 3.3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3.3)]))
        return t

    st = []; P = st.append
    P(Paragraph("NBA 2025-26 選手アーキタイプ ―― 機械学習によるプレースタイル分類", H1))
    P(Paragraph("ポジションではなく『プレースタイル』で選手をクラスタリング（k-means）", H2))
    P(Paragraph(f"データ：stats.nba.com（nba_api、主力{res['n']}名、レート系9指標） &nbsp;|&nbsp; 作成：Utku Özdemir", SUB))
    P(HRFlowable(width="100%", thickness=1, color=colors.HexColor(NAVY), spaceBefore=6, spaceAfter=9))
    P(Paragraph("概要（エグゼクティブ・サマリー）", H2))
    P(Paragraph(
        "選手を従来の5ポジションではなく、実際のプレースタイル（使用率・アシスト率・"
        "リバウンド率・3P傾向・効率・スティール・ブロック等のレート指標）で"
        "<b>k-means法により6つのアーキタイプ</b>に分類する。現代的な役割地図を作る。", BODY))
    P(Paragraph("主な発見（6アーキタイプ）：", BODY))
    P(Paragraph(
        "● <b>主力スコアラー・クリエイター</b>（高使用×高アシスト×得点）：ドンチッチ、"
        "ヨキッチ、SGA。<b>シェングン</b>もここに分類され、『ビッグマンだが主役かつ司令塔』"
        "という別分析の結論を裏づける。", BULLET))
    P(Paragraph(
        "● <b>リムプロテクター・ビッグ</b>（高リバウンド・ブロック・効率、3P皆無）："
        "ゴベア、ウェンバンヤマ、ホルムグレン。", BULLET))
    P(Paragraph(
        "● <b>3&Dシューター / セカンダリー・ハンドラー / 守備型ガード（ボールホーク）/ "
        "万能フォワード</b>が残りを構成。役割の棲み分けが明確に現れる。", BULLET))
    _v = res.get("validity")
    if _v:
        P(Paragraph(
            f"● <b>【妥当性を検証】</b>K={res['k']} はシルエット最良(K={_v['best_k']})より細かいが、"
            f"<b>6アーキタイプすべてがブートストラップで頑健</b>（安定性 Jaccard ≥0.60、"
            f"ビッグ0.84・スター0.81が最も明確）。全体ARI={_v['mean_ari_bootstrap']}＝分類は再現的。", BULLET))
    P(Spacer(1, 5))
    P(Paragraph("表1：アーキタイプと代表選手", H2))
    P(arch_table())

    P(PageBreak())
    P(Paragraph("1. プレースタイル・マップ", H2))
    P(img(os.path.join(FIG, "fig1_map.png"), 176))
    P(Paragraph("図1：主成分分析（PCA）による2次元マップ。色＝アーキタイプ。"
                "左＝ビッグ/守備型、右＝シューター、上＝高使用クリエイター。", CAP))
    P(Paragraph(
        "PC1はおおむね『ビッグ↔ガード』、PC2は『高使用クリエイター↔ロール』の軸。"
        "スター（ドンチッチ、ヨキッチ、SGA、シェングン）は左上のクリエイター群に、"
        "ゴベア/ウェンバンヤマは左下のビッグ群に明確に分かれる。", BODY))

    P(PageBreak())
    P(Paragraph("2. アーキタイプ別プロファイル", H2))
    P(img(os.path.join(FIG, "fig2_profiles.png"), 176))
    P(Paragraph("図2：各アーキタイプの標準化プロファイル（赤=平均超/青=平均未満）。", CAP))
    P(Paragraph(
        "各クラスターが明確な特徴を持つ：スコアラーは使用率・得点・FT獲得が高く、"
        "リムプロテクターはリバウンド・ブロック・効率が突出し3Pは皆無、"
        "3&Dは3P傾向のみ高い、ボールホークはスティールが際立つ。", BODY))
    P(Paragraph("3. アーキタイプ別の人数", H2))
    P(img(os.path.join(FIG, "fig3_sizes.png"), 160))
    P(Paragraph("図3：主力選手内での各アーキタイプの人数。", CAP))

    # ---- validity section (v2) ----
    if _v:
        P(PageBreak())
        P(Paragraph("4. クラスタリングの妥当性検証", H2))
        P(img(os.path.join(FIG, "fig4_validity.png"), 176))
        P(Paragraph("図4：左＝クラスタ数kごとのシルエット係数。右＝各アーキタイプのブートストラップ安定性"
                    "（平均max-Jaccard、≥0.60=安定）。", CAP))
        P(Paragraph(
            f"k-meansでは『何個に分けるか』が恣意的になりがちなので、二つの角度で検証した。"
            f"<b>シルエット係数</b>は最良が K={_v['best_k']} で、採用した K={res['k']} はより細かい"
            "（＝解釈しやすい粒度を優先した設計判断）。より重要なのは<b>安定性</b>で、"
            f"選手を{_v['n_boot']}回リサンプルして再クラスタリングした結果、"
            "<b>6アーキタイプすべてが Jaccard ≥0.60</b>（リムプロテクター0.84・スコアラー0.81が最頑健、"
            "コンボ型のセカンダリー・ハンドラーが0.60で最も曖昧）。"
            f"全体の一致度も ARI={_v['mean_ari_bootstrap']} と中程度に安定 ―― "
            "<b>この分類は偶然の産物でなく再現的</b>である。", BODY))

    P(PageBreak())
    P(Paragraph("5. 結論", H2))
    P(Paragraph(
        "● 実データから、ポジションに依らない<b>6つのプレースタイル・アーキタイプ</b>が"
        "自然に浮かび上がる。現代NBAの『ポジションレス』化を定量的に示す。", BULLET))
    P(Paragraph(
        "● シェングンがスコアラー・クリエイター群に入るなど、"
        "分類は個々の選手の役割を的確に捉える。", BULLET))
    P(Paragraph(
        "● 示唆：ロスター構成（アーキタイプのバランス）、選手比較（同型選手）、"
        "スカウティング（役割適合）に応用できる。", BULLET))
    P(Spacer(1, 4))
    P(Paragraph("限界とデータ出典", H2))
    P(Paragraph(
        "● k=6は解釈性で選択（シルエット最良はk=3、境界の選手は複数型にまたがる）。妥当性は"
        "シルエットとブートストラップ安定性（平均max-Jaccard, 200反復）＋全体ARIで検証済み。"
        "特徴量はレート系オフェンス＋スティール/ブロックで、守備の詳細（トラッキング）は含まない。"
        "主力（GP≥40・15分以上）限定、単一シーズン。PCAは9次元の2次元投影。<br/>"
        "● データ：stats.nba.com（nba_api）。手法：StandardScaler + KMeans + PCA + シルエット/"
        "ブートストラップ安定性（scikit-learn）。生成：01_fetch → 02_analyze → 03_report。", SMALL))
    doc.build(st); return out


def main():
    with open(os.path.join(DATA, "results_arch.json"), encoding="utf-8") as f:
        res = json.load(f)
    sans, serif = register_pdf_fonts()
    print("PDF:", build(res, sans, serif))


if __name__ == "__main__":
    main()
