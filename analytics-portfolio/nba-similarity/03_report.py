# -*- coding: utf-8 -*-
"""03_report.py — Japanese PDF for the NBA player similarity engine."""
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
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, PageBreak, HRFlowable, Table, TableStyle
    out = os.path.join(REPORT, "nba_similarity_report.pdf")
    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=17*mm, rightMargin=17*mm, topMargin=15*mm, bottomMargin=15*mm,
                            title="NBA Player Similarity Engine", author="Utku Özdemir")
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

    def comps_table(entry):
        header = ["#", "類似選手", "チーム", "類似度"]
        rows = [header]
        for i, c in enumerate(entry["comps"][:8], 1):
            rows.append([str(i), c["player"], c["team"], f"{c['sim']:.3f}"])
        t = Table(rows, colWidths=[22, 150, 56, 60], repeatRows=1)
        t.setStyle(TableStyle([
            ("FONTNAME", (0, 0), (-1, -1), sans), ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(NAVY)), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("ALIGN", (2, 0), (-1, -1), "CENTER"), ("ALIGN", (0, 0), (0, -1), "CENTER"), ("ALIGN", (1, 0), (1, -1), "LEFT"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#eef2f6")]),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#ccc")),
            ("TOPPADDING", (0, 0), (-1, -1), 2.6), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.6)]))
        return t

    sim = res["similarity"]
    def short(n): return n.split(" ")[-1] if " " in n else n
    st = []; P = st.append
    P(Paragraph("NBA 類似選手エンジン ―― 『この選手に似た10人』", H1))
    P(Paragraph("プレースタイルの指紋で選手を探す（kNN + PCA）", H2))
    P(Paragraph(f"データ：stats.nba.com（nba_api, 2024-25, ローテ{res['n_players']}名） &nbsp;|&nbsp; "
                "手法：標準化 → 最近傍探索・PCA &nbsp;|&nbsp; 作成：Utku Özdemir", SUB))
    P(HRFlowable(width="100%", thickness=1, color=colors.HexColor(NAVY), spaceBefore=6, spaceAfter=9))
    P(Paragraph("概要", H2))
    P(Paragraph(
        "スカウティングでよくある問いは『この選手に似たタイプは誰か』だ。本ツールは各選手を"
        "<b>100possあたりの生産量＋アドバンス指標</b>（得点・アシスト・リバウンド・守備・3P/FT頻度・"
        "TS%・USG%・AST%）の12次元ベクトルで表現し、標準化した上で<b>最近傍探索(kNN)</b>で"
        "似た選手を、<b>PCA</b>で全体像を可視化する。", BODY))
    P(Paragraph("主な発見（例）：", BODY))
    if "Jokić" in sim:
        P(Paragraph("● <b>" + short(sim["Jokić"]["player"]) + "：</b>" +
                    "、".join(short(c["player"]) for c in sim["Jokić"]["comps"][:4]) +
                    " ―― 高USGの司令塔型（ガード級の創出をするビッグ/フォワード）。", BULLET))
    if "Şengün" in sim:
        P(Paragraph("● <b>" + short(sim["Şengün"]["player"]) + "：</b>" +
                    "、".join(short(c["player"]) for c in sim["Şengün"]["comps"][:4]) +
                    " ―― パスを捌くビッグ。アデバヨが最類似で、彼の役割像を裏づける。", BULLET))
    if "Gilgeous-Alexander" in sim:
        P(Paragraph("● <b>" + short(sim["Gilgeous-Alexander"]["player"]) + "：</b>" +
                    "、".join(short(c["player"]) for c in sim["Gilgeous-Alexander"]["comps"][:4]) +
                    " ―― 高USGの得点型ガード。", BULLET))
    P(Paragraph(
        "● <b>スタイル・マップ：</b>PCAの2軸は概ね『使用量・創出（PC1）』と『ビッグ⇔ガード（PC2）』に"
        "対応し、司令塔ビッグ・スコアラーガード・シューター・リムプロテクターが自然に分かれる。", BULLET))
    P(Spacer(1, 5))
    P(Paragraph("1. プレースタイル・マップ（PCA）", H2))
    P(img(os.path.join(FIG, "fig1_pca_map.png"), 172))
    P(Paragraph("図1：12次元プロフィールをPCAで2Dに。近い＝似たスタイル。色=6つのスタイル群(k-means)。", CAP))
    P(Paragraph(
        "右上には司令塔型ビッグ（ヨキッチ、シェングン、サボニス）、右側にスコアラーガード"
        "（SGA、ドンチッチ、ブランソン）、左下にシューター、左上にリムプロテクター（ゴベア）が布置する。", BODY))

    P(PageBreak())
    P(Paragraph("2. 『似た選手』トップ（類似度エンジン）", H2))
    P(img(os.path.join(FIG, "fig2_comps.png"), 172))
    P(Paragraph("図2：3選手それぞれの最類似選手（コサイン近傍でなくユークリッド距離を0-1化した類似度）。", CAP))
    if "Şengün" in sim:
        P(Paragraph("表：" + short(sim["Şengün"]["player"]) + " に似た選手 トップ8", H2))
        P(comps_table(sim["Şengün"]))

    P(PageBreak())
    P(Paragraph("3. プロフィール比較（レーダー）", H2))
    P(img(os.path.join(FIG, "fig3_radar.png"), 135))
    P(Paragraph("図3：クエリ選手と最類似選手の標準化プロフィール（中心=リーグ平均）。", CAP))
    P(Paragraph(
        "レーダーは、なぜ2人が『似ている』のかを軸ごとに示す。数値の近さだけでなく、"
        "どの能力で一致し、どこで違うかが一目で分かる ―― スカウティングやトレード評価に直結する。", BODY))
    P(Paragraph("4. 結論と用途", H2))
    P(Paragraph(
        "● <b>役割の言語化：</b>ポジション（PG/SG…）ではなく実際のプレー内容で選手を並べられる。", BULLET))
    P(Paragraph(
        "● <b>実務用途：</b>『退団選手の代替探し』『若手のロールモデル特定』『トレード相手の"
        "スタイル適合』など、意思決定の出発点になる。", BULLET))
    P(Spacer(1, 4))
    P(Paragraph("限界とデータ出典", H2))
    P(Paragraph(
        "● 類似は<b>スタイル（産出プロフィール）</b>の近さで、選手の『質』や勝利貢献ではない"
        "（似ていても優劣は別）。ショット位置・守備の質・文脈は未反映。単季・ローテ選手のみ。"
        "特徴量の選び方で結果は変わる（設計依存）。<br/>"
        "● データ：stats.nba.com（nba_api: leaguedashplayerstats, Per100 + Advanced）。"
        "手法：scikit-learn（StandardScaler, NearestNeighbors, PCA, KMeans）。生成：01_fetch → 02_analyze → 03_report。", SMALL))
    doc.build(st); return out


def main():
    with open(os.path.join(DATA, "results_sim.json"), encoding="utf-8") as f:
        res = json.load(f)
    sans, serif = register_pdf_fonts()
    print("PDF:", build(res, sans, serif))


if __name__ == "__main__":
    main()
