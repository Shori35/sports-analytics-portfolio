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
        t = Table(rows, colWidths=[180, 110, 100, 60], repeatRows=1)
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

    ms = res["model_scores"]; best = res["best_model"]; st_ = res["stickiness"]; sv = res["survivorship"]
    story = []; P = story.append
    P(Paragraph("MLB 打者wOBA予測モデル ―― 誰が来季『上がる/下がる』か", H1))
    P(Paragraph("【シグネチャー分析 v2】平均回帰を予測する：xwOBAと打球の質で来季を当てる", H2))
    P(Paragraph(f"データ：Baseball Savant / Statcast（2021-2026, {res['n_pairs']}のシーズン・ペア, 年齢付き） &nbsp;|&nbsp; "
                f"検証：walk-forward CV（対象 2023/2024/2025 の3年） &nbsp;|&nbsp; 作成：Utku Özdemir", SUB))
    P(HRFlowable(width="100%", thickness=1, color=colors.HexColor(NAVY), spaceBefore=6, spaceAfter=9))
    P(Paragraph("問い（ビジネス上の意思決定）", H2))
    P(Paragraph(
        "『今季の成績は来季も続くのか？』は、補強・トレード・契約の中心的な問いだ。"
        "打者の成績(wOBA)には<b>実力と運</b>が混ざる。本分析は Statcast の実力シグナル"
        "（xwOBA・打球速度・バレル率など）から<b>来季のwOBAを予測するモデル</b>を構築し、"
        "『今季をそのまま当てはめる』素朴な予測を上回れるかを、<b>walk-forward（前向き）検証</b>で確かめた。", BODY))
    P(Paragraph("主な発見：", BODY))
    P(Paragraph(
        f"● <b>モデルは素朴予測を上回る（前向き3年平均）：</b>ベストモデル（{best}）は RMSE "
        f"{ms[best]['rmse']*1000:.1f}（×1000）、ナイーブ予測より<b>誤差{res['improve_pct']:.0f}%削減</b>。"
        "単一ホールドアウトでなく3年の前向き検証で頑健性を確認。", BULLET))
    P(Paragraph(
        f"● <b>なぜ効くか＝再現性：</b>翌年との相関は 打球の質（バレル率 {st_['バレル%']}、ハードヒット率 {st_['ハードヒット%']}）"
        f"と xwOBA（{st_['xwOBA(実力)']}）が高く、結果指標のwOBA（{st_['wOBA(結果)']}）は低い。"
        "→ 運を含むwOBAより、実力シグナルの方が来季を予測する。", BULLET))
    P(Paragraph(
        f"● <b>年齢は『検証したが冗長』：</b>エイジングカーブは母集団で明確（若手↑・ベテラン↓）だが、"
        f"特徴に加えても誤差はほぼ不変（{res['age_gain_pct']:+.1f}%）。打球の質/xwOBA が既に年齢効果を内包していた"
        "―― 特徴を足す前に『既存シグナルとの重複』を確かめる好例。", BULLET))
    P(Paragraph(
        f"● <b>買い/売りは予測区間で選別：</b>ジャッジ/カーツら『幸運な高wOBA』の下落、ペラーザ/ピーダーソンら"
        f"『不運な低wOBA』の反発を予測。ただし各予想が80%予測区間(±{res['pi80']*1000:.0f}pt)を超えるかで"
        "『確信度』を明示（ノイズ級の予想を過信しない）。", BULLET))
    P(Spacer(1, 5))
    P(Paragraph("表1：モデル比較（walk-forward CV, 3年平均）", H2))
    P(model_table())
    P(Paragraph("RMSE/MAE は小さいほど良い（wOBAポイント×1000）。R²は大きいほど良い。"
                "ナイーブ＝今季wOBAをそのまま来季予測。各値は対象年 2023/2024/2025 の平均。緑＝採用モデル。", SMALL))

    P(PageBreak())
    P(Paragraph("1. モデルはナイーブ予測を上回るか（walk-forward 検証）", H2))
    P(img(os.path.join(FIG, "fig1_model_compare.png"), 172))
    P(Paragraph("図1：3年の前向き検証のRMSE（左, ひげ＝年ごとのばらつき）とR²（右）。低RMSE・高R²ほど良い。", CAP))
    P(Paragraph(
        "『今季wOBAをそのまま来季と仮定する』のは驚くほど手強いベースラインだが、"
        "実力シグナルを使うモデルは<b>3年すべてで</b>それを上回った。単一年の偶然ではなく、"
        "『実力と運の分離』が予測に効くことの頑健な証拠である。", BODY))
    P(Paragraph("2. 予測 vs 実際（ホールドアウト 2024→2025）", H2))
    P(img(os.path.join(FIG, "fig2_pred_vs_actual.png"), 148))
    P(Paragraph(f"図2：前向き検証の一例（2024→2025）。帯は80%予測区間(±{res['pi80']})。対角線に近いほど正確。", CAP))

    P(PageBreak())
    P(Paragraph("3. なぜ xwOBA で予測するのか（再現性）", H2))
    P(img(os.path.join(FIG, "fig3_stickiness.png"), 160))
    P(Paragraph("図3：各指標の翌年との相関（再現性）。打球の質とxwOBAは安定、結果のwOBAは運を含み不安定。", CAP))
    P(Paragraph(
        "予測の鍵は『来年も繰り返されるシグナル』を使うこと。打球速度・バレル率は打者の"
        "スキルを直接測るため年々安定し、結果指標のwOBAは巡り合わせに左右されて不安定。"
        "ゆえにxwOBAベースのモデルが有効になる。", BODY))
    P(Paragraph("4. 年齢（エイジングカーブ）― 特徴として有効か？", H2))
    P(img(os.path.join(FIG, "fig5_aging.png"), 160))
    P(Paragraph("図5：年齢帯ごとの翌年wOBA変化の平均。母集団では若手↑・ベテラン↓が明確。", CAP))
    P(Paragraph(
        f"年齢は来季変化の代表的な予測因子とされ、母集団では明確な下降カーブが出る（30代で年 -10pt 前後）。"
        f"だがモデルに加えても誤差は {res['age_gain_pct']:+.1f}% と<b>ほぼ変わらない</b>。理由は、打球の質や xwOBA が"
        "すでに年齢由来の変化を吸収しているため。<b>『効きそうな特徴』でも既存シグナルと重複すれば冗長</b>"
        "という、特徴設計の実務的教訓である（解釈のため年齢は残置）。", BODY))

    P(PageBreak())
    P(Paragraph("5. 2026 の買い時・売り時（予測区間で選別）", H2))
    P(img(os.path.join(FIG, "fig4_buy_sell.png"), 158))
    P(Paragraph("図4：モデル予測−2025実績。濃色＝80%予測区間(灰帯)を超える確信度の高い予想／薄色(斜線)＝区間内(ノイズ級)。", CAP))
    P(Paragraph(
        "高wOBAが必ず維持されるわけでも、低wOBAが必ず続くわけでもない。モデルは『実力に対し結果が乖離した選手』を"
        "検出する。重要なのは<b>すべての予想を等価に扱わない</b>こと：予測区間を超える乖離だけを『確信度の高い』"
        "買い/売りとして示す。（2026は進行中のため、これは予測であり結果ではない。）", BODY))
    P(Paragraph("6. 結論", H2))
    P(Paragraph(
        f"● <b>実力シグナルは運を出し抜く：</b>xwOBA＋打球の質のモデルは、前向き3年平均でナイーブ予測より"
        f"誤差を{res['improve_pct']:.0f}%削減。平均回帰を体系的に捉えられる。", BULLET))
    P(Paragraph(
        "● <b>特徴設計の規律：</b>『年齢』は効きそうだが既存シグナルと重複し冗長だった。"
        "足す前に検証する姿勢が、過剰なモデルを防ぐ。", BULLET))
    P(Paragraph(
        "● <b>不確実性を伴う予測：</b>単年・個人はノイズが大きい。点予測でなく"
        "予測区間と『買い/売り』の相対順位として使うのが実務的。", BULLET))
    P(Spacer(1, 4))
    P(Paragraph("限界とデータ出典", H2))
    P(Paragraph(
        f"● <b>生存バイアス（定量化）：</b>両シーズンとも{res['min_pa']}打席以上の打者ペアのみ。2024年に条件を満たした"
        f"打者の<b>{sv['drop_rate']*100:.0f}%（{sv['n_dropped']}/{sv['n_eligible']}名）</b>は翌年に条件を満たさず脱落し、"
        f"その平均wOBAは残留組より低い（{sv['woba_dropped']} vs {sv['woba_retained']}）→ 不調で脱落する構造。"
        "誤差はやや楽観方向に偏り得る。<br/>"
        "● 守備位置・球場・負傷は未使用（拡張余地）。R²は個人単年予測として現実的な水準。<br/>"
        "● データ：Baseball Savant（statcast_batter_expected_stats, exitvelo_barrels, 2021-2026, pybaseball）"
        "＋年齢（MLB Stats API 生年月日）。手法：walk-forward CV＋PA重み付き Ridge/勾配ブースティング"
        "＋残差ベース予測区間（scikit-learn）。生成：01_fetch → 02_analyze → 03_report。", SMALL))
    doc.build(story); return out


def main():
    with open(os.path.join(DATA, "results_forecast.json"), encoding="utf-8") as f:
        res = json.load(f)
    sans, serif = register_pdf_fonts()
    print("PDF:", build(res, sans, serif))


if __name__ == "__main__":
    main()
