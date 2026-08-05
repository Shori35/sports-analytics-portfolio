# -*- coding: utf-8 -*-
"""02_report.py — Japanese PDF for the EURO 2024 goalkeeper shot-stopping analysis."""
import os, json
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data")
FIG = os.path.join(HERE, "fig"); REPORT = os.path.join(HERE, "report"); os.makedirs(REPORT, exist_ok=True)
NAVY = "#1b3a5b"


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
    out = os.path.join(REPORT, "euro2024_goalkeeper_report.pdf")
    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=17*mm, rightMargin=17*mm, topMargin=15*mm, bottomMargin=15*mm,
                            title="EURO 2024 Goalkeeper Shot-Stopping", author="Utku Özdemir")
    H1 = ParagraphStyle("H1", fontName=sans, fontSize=16, leading=20, textColor=colors.HexColor(NAVY), spaceAfter=4)
    H2 = ParagraphStyle("H2", fontName=sans, fontSize=13, leading=18, textColor=colors.HexColor(NAVY), spaceBefore=8, spaceAfter=5)
    SUB = ParagraphStyle("SUB", fontName=serif, fontSize=10.5, leading=15, textColor=colors.HexColor("#444"))
    BODY = ParagraphStyle("BODY", fontName=serif, fontSize=10.2, leading=16.3, wordWrap="CJK", spaceAfter=6, alignment=4)
    BULLET = ParagraphStyle("B", fontName=serif, fontSize=10.2, leading=15.8, wordWrap="CJK", leftIndent=12, spaceAfter=3)
    SMALL = ParagraphStyle("S", fontName=serif, fontSize=8.5, leading=12.3, wordWrap="CJK", textColor=colors.HexColor("#666"))
    CAP = ParagraphStyle("C", fontName=serif, fontSize=8.5, leading=12, textColor=colors.HexColor("#666"), alignment=1, spaceBefore=2, spaceAfter=8)

    def img(p, wmm, hmm=228):
        ir = Image(str(p)); iw, ih = ir.drawWidth, ir.drawHeight
        w = wmm*mm; h = ih*(w/iw)
        if h > hmm*mm:
            h = hmm*mm; w = iw*(h/ih)
        ir.drawWidth, ir.drawHeight = w, h; return ir

    def gk_table():
        header = ["#", "GK", "代表", "被枠内", "期待失点", "実失点", "防いだ失点", "セーブ率"]
        rows = [header]
        for i, r in enumerate(res["leaders"], 1):
            rows.append([str(i), r["short"], r["team"], str(int(r["faced"])),
                         f"{r['exp_goals']:.1f}", str(int(r["goals"])), f"{r['prevented']:+.1f}", f"{r['save_pct']:.0f}%"])
        t = Table(rows, colWidths=[22, 108, 96, 54, 60, 48, 66, 56], repeatRows=1)
        t.setStyle(TableStyle([
            ("FONTNAME", (0, 0), (-1, -1), sans), ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(NAVY)), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("ALIGN", (2, 0), (-1, -1), "CENTER"), ("ALIGN", (0, 0), (0, -1), "CENTER"), ("ALIGN", (1, 0), (1, -1), "LEFT"),
            ("BACKGROUND", (0, 1), (-1, 1), colors.HexColor("#d6e0ea")),
            ("ROWBACKGROUNDS", (0, 2), (-1, -1), [colors.white, colors.HexColor("#f2f2f2")]),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#ccc")),
            ("TOPPADDING", (0, 0), (-1, -1), 3.2), ("BOTTOMPADDING", (0, 0), (-1, -1), 3.2)]))
        return t

    L = res["leaders"]
    st = []; P = st.append
    P(Paragraph("EURO 2024 ゴールキーパー分析 ―― シュートストップの価値", H1))
    P(Paragraph("『防いだ失点』で守護神を測る ―― 失点数は守備全体、キーパーの実力だけを抜き出す", H2))
    P(Paragraph(f"データ：StatsBomb Open Data（EURO 2024, {res['n_on_target']}本の枠内シュート） &nbsp;|&nbsp; "
                f"対象：被枠内≥{res['min_faced']}本の{res['n_keepers']}名 &nbsp;|&nbsp; 作成：Utku Özdemir", SUB))
    P(HRFlowable(width="100%", thickness=1, color=colors.HexColor(NAVY), spaceBefore=6, spaceAfter=9))
    P(Paragraph("概要（エグゼクティブ・サマリー）", H2))
    P(Paragraph(
        "失点数はチーム守備全体の結果であり、キーパー個人の技術を測らない。本分析は各GKが"
        "<b>直面した枠内シュートの難易度（xG）</b>と<b>実失点</b>を比べ、"
        "『平均的なGKなら何点失ったか』に対する<b>防いだ失点（shot-stopping）</b>を推定した。", BODY))
    P(Paragraph("主な発見：", BODY))
    P(Paragraph(
        f"● <b>大会ベストの守護神：{L[0]['short']}（{L[0]['team']}）</b>。被枠内{int(L[0]['faced'])}本"
        f"（大会最多級）を浴びながら防いだ失点 <b>{L[0]['prevented']:+.1f}</b>。"
        "グループ突破の裏に、彼のシュートストップがあった。", BULLET))
    P(Paragraph(
        f"● <b>強豪の堅守も裏づけ：</b>{L[1]['short']}（{L[1]['team']}, {L[1]['prevented']:+.1f}）、"
        f"{L[2]['short']}（{L[2]['team']}, {L[2]['prevented']:+.1f}）が続く。"
        "少ない被弾を確実に止め、チームの結果を支えた。", BULLET))
    P(Paragraph(
        "● <b>『量』と『質』を分離：</b>多くのシュートを浴びたGKと、難しい球を止めたGKは別。"
        "セーブ率だけでは前者を過大評価しがちだが、xGで難易度を補正すると実像が見える。", BULLET))
    P(Paragraph(
        "● <b>マイナスのGK：</b>被xGのわりに多く失点したGKは、シュートストップが課題"
        "（ただし守備陣の被弾の質・サンプルの小ささに注意）。", BULLET))
    P(Paragraph(
        f"● <b>【有意性を検定】</b>各GKの被弾をxGでコイン投げするモンテカルロ検定では、"
        f"防いだ失点が偶然を超えて有意なのは<b>{res.get('n_sig', 0)}/{res['n_keepers']}名のみ</b>。"
        "ママルダシビリらの好守も、被弾数が少ないため<b>大半は偶然の範囲</b> ―― "
        "単一大会のGK評価は方向を示すが、断定はできない。", BULLET))
    P(Spacer(1, 5))
    P(Paragraph("表1：防いだ失点 上位8（EURO 2024）", H2))
    P(gk_table())
    P(Paragraph(f"期待失点＝被xG（枠内・非PK）を大会の枠内決定率で較正した値（平均的GK基準）。"
                f"防いだ失点＝期待失点−実失点（＋が好守）。セーブ率＝1−失点/被枠内。", SMALL))

    P(PageBreak())
    P(Paragraph("1. シュートストップ・ランキング（防いだ失点）", H2))
    P(img(os.path.join(FIG, "fig1_goals_prevented.png"), 160))
    P(Paragraph("図1：平均的GK比の防いだ失点。緑=期待以上に守った、赤=期待ほど守れず。括弧内=被枠内数・セーブ率。", CAP))
    P(Paragraph(
        "上位は、被弾の多寡にかかわらず『期待より少なく失点した』GK。"
        "セーブ率が同じでも、難しい球を浴びたGKほど防いだ失点は大きく評価される。", BODY))
    P(Paragraph("2. 期待失点 vs 実失点", H2))
    P(img(os.path.join(FIG, "fig2_xg_vs_goals.png"), 150))
    P(Paragraph("図2：横=期待失点（較正済み）、縦=実失点。円の大きさ=被枠内数。対角線より下＝好守。", CAP))

    P(PageBreak())
    P(Paragraph("3. 難易度 × セーブ率", H2))
    P(img(os.path.join(FIG, "fig3_difficulty_savepct.png"), 160))
    P(Paragraph("図3：横=被弾1本あたり平均xG（難易度）、縦=セーブ率。右上＝難しい球を止めた真の好守。", CAP))
    P(Paragraph(
        "同じセーブ率90%でも、易しいシュート中心（左上）と難しいシュートを浴びての90%（右上）では"
        "価値が違う。xGで難易度を補正することで、『楽をした』GKと『実力で止めた』GKを切り分けられる。", BODY))

    P(PageBreak())
    P(Paragraph("4. その好守は『偶然』を超えたか（モンテカルロ有意性検定）", H2))
    P(img(os.path.join(FIG, "fig4_significance.png"), 168))
    P(Paragraph("図4：各GKの防いだ失点（点）と、偶然で起こりうる範囲（灰帯90%）。点が帯の外＝有意（✓）。", CAP))
    P(Paragraph(
        "GKが浴びた被枠内シュートは1人あたり数本〜十数本と少ない。そこで各GKの被弾を"
        f"その事前xG（較正済み）でコイン投げし、{20000:,}回シミュレーションして、防いだ失点が"
        f"『偶然』でどれだけ起こりうるかを検定した。結果：偶然を超えたのは<b>{res.get('n_sig', 0)}名だけ</b>"
        f"（{res['n_keepers']}名中）で、しかも上位の好守GKではなく<b>大きく下振れした側</b>。"
        "ママルダシビリ(+2.5)やマイニャン(+2.2)の好守も、被弾数が少ないため統計的には"
        "<b>偶然の範囲にとどまる</b> ―― 単一大会のGSAAランキングは参考値であり実力の確証ではない。", BODY))

    P(PageBreak())
    P(Paragraph("5. 結論", H2))
    P(Paragraph(
        "● <b>失点数はGKの実力ではない：</b>被弾の質（xG）で補正した『防いだ失点』が、"
        "シュートストップ能力のより公平な指標になる。", BULLET))
    P(Paragraph(
        "● <b>ランキングは作れるが、確証は別：</b>ママルダシビリらは防いだ失点で最上位だが、"
        "モンテカルロ検定では有意でない（被弾が少ない）。方向は示せても『実力の証明』には"
        "より多くのサンプルが要る ―― フィニッシュ分析と同じ、小標本の教訓。", BULLET))
    P(Spacer(1, 4))
    P(Paragraph("限界とデータ出典", H2))
    P(Paragraph(
        f"● <b>重要：</b>オープンデータには<b>ポストショットxG（PSxG）が無い</b>ため、事前xGを"
        f"大会の枠内決定率（較正係数 k={res['calibration_k']}）でスケールして『枠内シュートの期待失点』を"
        "近似した。真のシュートストップ指標（PSxG−失点）の代理であり、被弾の質・配置は完全には反映しない。"
        "PK戦（第5ピリオド）・インプレーのPKは除外。サンプルは小さく（1GK最大7試合）、変動が大きい"
        "（第4章のモンテカルロで有意性を明示）。<br/>"
        "● 有意性：各GKの被弾を較正xGの独立ベルヌーイ試行として20,000回シミュレーション"
        "（両側p、90%『偶然帯』）。<br/>"
        "● データ：StatsBomb Open Data（EURO 2024, shot xG＋outcome, 守備側GKを紐付け）。"
        "生成：（共有）../euro2024-xt/01_fetch → 01_analyze → 02_report。", SMALL))
    doc.build(st); return out


def main():
    with open(os.path.join(DATA, "results_gk.json"), encoding="utf-8") as f:
        res = json.load(f)
    sans, serif = register_pdf_fonts()
    print("PDF:", build(res, sans, serif))


if __name__ == "__main__":
    main()
