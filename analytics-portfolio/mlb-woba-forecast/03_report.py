# -*- coding: utf-8 -*-
"""03_report.py — Japanese PDF for the wOBA forecasting SIGNATURE project."""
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
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, PageBreak, HRFlowable, Table, TableStyle
    out = os.path.join(REPORT, "mlb_woba_forecast_report.pdf")
    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=17*mm, rightMargin=17*mm, topMargin=15*mm, bottomMargin=15*mm,
                            title="MLB wOBA Forecast (Signature)", author="Utku Özdemir")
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

    def model_table():
        header = ["モデル", "RMSE (×1000)", "MAE (×1000)", "R²"]
        rows = [header]
        for k, v in res["model_scores"].items():
            rows.append([k, f"{v['rmse']*1000:.1f}", f"{v['mae']*1000:.1f}", f"{v['r2']:.2f}"])
        t = Table(rows, colWidths=[170, 110, 100, 70], repeatRows=1)
        style = [
            ("FONTNAME", (0, 0), (-1, -1), sans), ("FONTSIZE", (0, 0), (-1, -1), 9.5),
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(NAVY)), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("ALIGN", (1, 0), (-1, -1), "CENTER"), ("ALIGN", (0, 0), (0, -1), "LEFT"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#eef2f6")]),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#ccc")),
            ("TOPPADDING", (0, 0), (-1, -1), 3.4), ("BOTTOMPADDING", (0, 0), (-1, -1), 3.4)]
        keys = list(res["model_scores"].keys())
        if res["best_model"] in keys:
            r = keys.index(res["best_model"]) + 1
            style.append(("BACKGROUND", (0, r), (-1, r), colors.HexColor("#d7ede9")))
            style.append(("FONTNAME", (0, r), (-1, r), sans))
        t.setStyle(TableStyle(style)); return t

    ms = res["model_scores"]; best = res["best_model"]; st_ = res["stickiness"]
    P = [].append
    story = []; P = story.append
    P(Paragraph("MLB 打者wOBA予測モデル ―― 誰が来季『上がる/下がる』か", H1))
    P(Paragraph("【シグネチャー分析】平均回帰を予測する：xwOBAと打球の質で来季を当てる", H2))
    P(Paragraph(f"データ：Baseball Savant / Statcast（2021-2026, {res['n_pairs']}のシーズン・ペア） &nbsp;|&nbsp; "
                f"検証：{res['test_pair']} 時系列ホールドアウト &nbsp;|&nbsp; 作成：Utku Özdemir", SUB))
    P(HRFlowable(width="100%", thickness=1, color=colors.HexColor(NAVY), spaceBefore=6, spaceAfter=9))
    P(Paragraph("問い（ビジネス上の意思決定）", H2))
    P(Paragraph(
        "『今季の成績は来季も続くのか？』は、補強・トレード・契約の中心的な問いだ。"
        "打者の成績(wOBA)には<b>実力と運</b>が混ざる。本分析は Statcast の実力シグナル"
        "（xwOBA・打球速度・バレル率など）から<b>来季のwOBAを予測するモデル</b>を構築し、"
        "『今季をそのまま当てはめる』素朴な予測を上回れるかを、時系列ホールドアウトで検証した。", BODY))
    P(Paragraph("主な発見：", BODY))
    P(Paragraph(
        f"● <b>モデルは素朴予測を上回る：</b>ベストモデル（{best}）は検証セットで RMSE "
        f"{ms[best]['rmse']*1000:.1f}（×1000）、ナイーブ予測より<b>誤差{res['improve_pct']:.0f}%削減</b>。", BULLET))
    P(Paragraph(
        f"● <b>なぜ効くか＝再現性：</b>翌年との相関は 打球の質（バレル率 {st_['バレル%']}、ハードヒット率 {st_['ハードヒット%']}）"
        f"と xwOBA（{st_['xwOBA(実力)']}）が高く、結果指標のwOBA（{st_['wOBA(結果)']}）は低い。"
        "→ 運を含むwOBAより、実力シグナルの方が来季を予測する。", BULLET))
    P(Paragraph(
        "● <b>買い時/売り時：</b>モデルはジャッジやカーツら『幸運な高wOBA』の下落を、"
        "ペラーザやピーダーソンら『不運な低wOBA』の反発を予測 ―― 平均回帰の実務的活用。", BULLET))
    P(Paragraph(
        f"● <b>正直な限界：</b>個人・単年予測は本質的にノイズが大きく R²≈{ms[best]['r2']:.2f}。"
        "それでも系統的なエッジ（対ナイーブ）は明確で、複数選手・複数年で価値が出る。", BULLET))
    P(Spacer(1, 5))
    P(Paragraph(f"表1：モデル比較（{res['test_pair']} ホールドアウト検証）", H2))
    P(model_table())
    P(Paragraph("RMSE/MAE は小さいほど良い（wOBAポイント×1000）。R²は大きいほど良い。"
                "ナイーブ＝今季wOBAをそのまま来季予測。緑＝採用モデル。", SMALL))

    P(PageBreak())
    P(Paragraph("1. モデルはナイーブ予測を上回るか", H2))
    P(img(os.path.join(FIG, "fig1_model_compare.png"), 172))
    P(Paragraph("図1：検証セットのRMSE（左, 低いほど良い）とR²（右, 高いほど良い）。", CAP))
    P(Paragraph(
        "『今季wOBAをそのまま来季と仮定する』のは驚くほど手強いベースラインだが、"
        "実力シグナルを使うモデルはそれを一貫して上回った。これは『実力と運の分離』が"
        "予測に効くことの直接的な証拠である。", BODY))
    P(Paragraph("2. 予測 vs 実際（ホールドアウト）", H2))
    P(img(os.path.join(FIG, "fig2_pred_vs_actual.png"), 150))
    P(Paragraph(f"図2：検証セットの予測 vs 実際。帯は80%予測区間(±{res['pi80']})。対角線に近いほど正確。", CAP))

    P(PageBreak())
    P(Paragraph("3. なぜ xwOBA で予測するのか（再現性）", H2))
    P(img(os.path.join(FIG, "fig3_stickiness.png"), 165))
    P(Paragraph("図3：各指標の翌年との相関（再現性）。打球の質とxwOBAは安定、結果のwOBAは運を含み不安定。", CAP))
    P(Paragraph(
        "予測の鍵は『来年も繰り返されるシグナル』を使うこと。打球速度・バレル率は打者の"
        "スキルを直接測るため年々安定し、結果指標のwOBAは巡り合わせ（安打が野手の正面か否か等）"
        "に左右されて不安定。ゆえにxwOBAベースのモデルが有効になる。", BODY))
    P(Paragraph("4. 2026 の買い時・売り時（モデルの実務応用）", H2))
    P(img(os.path.join(FIG, "fig4_buy_sell.png"), 160))
    P(Paragraph("図4：モデル予測−2025実績。緑=上昇予想（2025は不運/過小評価）、赤=下落予想（2025は幸運/過大評価）。", CAP))
    P(Paragraph(
        "高wOBAが必ずしも維持されるわけではなく、低wOBAが必ずしも続くわけでもない。"
        "モデルは『実力に対して結果が乖離した選手』を検出し、補強市場での買い時・売り時を示唆する。"
        "（2026は進行中のため、これは予測であり結果ではない点に注意。）", BODY))
    P(Paragraph("5. 結論", H2))
    P(Paragraph(
        f"● <b>実力シグナルは運を出し抜く：</b>xwOBA＋打球の質のモデルは、ナイーブ予測より"
        f"誤差を{res['improve_pct']:.0f}%削減。平均回帰を体系的に捉えられる。", BULLET))
    P(Paragraph(
        "● <b>不確実性を伴う予測：</b>単年・個人はノイズが大きい。点予測でなく"
        "予測区間と『買い/売り』の相対順位として使うのが実務的。", BULLET))
    P(Spacer(1, 4))
    P(Paragraph("限界とデータ出典", H2))
    P(Paragraph(
        f"● 両シーズンとも{res['min_pa']}打席以上の打者ペアのみ（生存バイアス：不調で出場を失った選手は脱落）。"
        "年齢・守備位置・球場・負傷は未使用（拡張余地）。R²は個人単年予測として現実的な水準で、"
        "誤差自体は残る。検証は単一の時系列ホールドアウト。<br/>"
        "● データ：Baseball Savant（statcast_batter_expected_stats, exitvelo_barrels, 2021-2026, "
        "pybaseball）。手法：時系列 train/test＋Ridge/勾配ブースティング（scikit-learn）。"
        "生成：01_fetch → 02_analyze → 03_report。", SMALL))
    doc.build(story); return out


def main():
    with open(os.path.join(DATA, "results_forecast.json"), encoding="utf-8") as f:
        res = json.load(f)
    sans, serif = register_pdf_fonts()
    print("PDF:", build(res, sans, serif))


if __name__ == "__main__":
    main()
