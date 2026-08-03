# -*- coding: utf-8 -*-
"""03_report.py — Japanese PDF for the NBA shot-clock usage analysis."""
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
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, PageBreak, HRFlowable
    out = os.path.join(REPORT, "nba_shot_clock_report.pdf")
    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=17*mm, rightMargin=17*mm, topMargin=15*mm, bottomMargin=15*mm,
                            title="NBA Shot-Clock Usage", author="Utku Özdemir")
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

    def last(n): return str(n).split(" ")[-1]
    ft = res["fastest_teams"]; sl = res["slowest_teams"]; ls = res["latest_stars"]; fg = res["league_fgpct_by_range"]
    st = []; P = st.append
    P(Paragraph("NBA ショットクロック使用分析 ―― いつ撃つか", H1))
    P(Paragraph("チーム・スター別に『撃つ早さ』を指数化する（2024-25）", H2))
    P(Paragraph("データ：stats.nba.com（nba_api, トラッキング：ショットクロック帯別FGA） &nbsp;|&nbsp; 作成：Utku Özdemir", SUB))
    P(HRFlowable(width="100%", thickness=1, color=colors.HexColor(NAVY), spaceBefore=6, spaceAfter=9))
    P(Paragraph("概要", H2))
    P(Paragraph(
        "24秒のショットクロックを<b>いつ使うか</b>は、チーム・選手のスタイルを映す。本分析は"
        "各シュートを6つのショットクロック帯に分け、帯の中央秒数で加重した"
        "<b>ショットクロック指数（シュート時の平均残り秒数）</b>を定義。"
        "高いほど早撃ち（速攻・キャッチ&シュート）、低いほど終盤までボールを持つ（アイソ型）。", BODY))
    P(Paragraph("主な発見：", BODY))
    P(Paragraph(
        f"● <b>早い攻めのチーム：</b>{last(ft[0]['name'])}（{ft[0]['sc_index']:.1f}秒）・"
        f"{last(ft[1]['name'])}・{last(ft[2]['name'])}。速いテンポで早撃ちする。", BULLET))
    P(Paragraph(
        f"● <b>持たされるチーム：</b>{last(sl[-1]['name'])}（{sl[-1]['sc_index']:.1f}秒）ら。"
        "終盤までボールを回し、遅い時間帯で撃つ（1対1やハーフコート依存）。", BULLET))
    P(Paragraph(
        f"● <b>『終盤まで持つ』スター：</b>{last(ls[0]['name'])}・{last(ls[1]['name'])}・"
        f"{last(ls[4]['name'])} らは遅撃ち比率が高い ―― ボールを支配するクリエイター/最終手段。", BULLET))
    P(Paragraph(
        f"● <b>遅いほど効率が落ちる：</b>FG成功率は早い帯（24-22秒）の {fg['24-22']*100:.0f}% から"
        f"超終盤（4-0秒）の {fg['4-0 Very Late']*100:.0f}% まで単調に低下。"
        "『クロックを使い切る＝急いで難しい球を撃つ』ことのコストが可視化される。", BULLET))
    P(Spacer(1, 6))
    P(Paragraph("1. チーム別 ショットクロック指数", H2))
    P(img(os.path.join(FIG, "fig1_team_index.png"), 150))
    P(Paragraph("図1：シュート時の平均残り秒数。高い=早撃ち、低い=終盤まで持つ。破線=リーグ平均。", CAP))
    P(Paragraph(
        "指数はチームのテンポ哲学を要約する。速攻・アーリーオフェンス志向のチームは高く、"
        "ハーフコートで作り込むチームは低い。ペースや3P量とも関連するが、"
        "『時間の使い方』を1つの数字で捉えられる点が実務的だ。", BODY))
    P(Paragraph("2. ショットクロック別 FG成功率", H2))
    P(img(os.path.join(FIG, "fig2_fgpct_by_clock.png"), 165))
    P(Paragraph("図2：帯別FG成功率（括弧内=その帯の試投割合）。終盤ほど低い。", CAP))

    P(PageBreak())
    P(Paragraph("3. スター選手：早撃ち型 vs 終盤まで持つ型", H2))
    P(img(os.path.join(FIG, "fig3_star_index.png"), 160))
    P(Paragraph("図3：高頻度シューター（≥700本）の指数。赤=平均より遅い（アイソ/最終手段）、緑=早い。", CAP))
    P(Paragraph(
        "ハーデンやアデバヨ、シェングンら『ボールを持つハブ』は遅撃ち比率が高く、"
        "終盤の局面を託される。一方、トランジションやキャッチ&シュートで生きる選手は早撃ち。"
        "同じ得点でも『いつ撃つか』が役割を物語る。", BODY))
    P(Paragraph("4. チーム使用プロファイル（最速 vs 最遅）", H2))
    P(img(os.path.join(FIG, "fig4_team_profiles.png"), 170))
    P(Paragraph("図4：最速4チーム(上)と最遅4チーム(下)の帯別試投割合。", CAP))

    P(PageBreak())
    P(Paragraph("5. 結論と用途", H2))
    P(Paragraph(
        "● <b>時間の使い方＝スタイル：</b>ショットクロック指数は、テンポ・オフェンス設計・"
        "選手の役割を1指標で要約する。", BULLET))
    P(Paragraph(
        "● <b>効率とのトレードオフ：</b>終盤の shot は成功率が低い。遅撃ちが多いチーム/選手は、"
        "『作り込む価値 vs 急ぐコスト』のバランスを問われる。", BULLET))
    P(Paragraph(
        "● <b>実務用途：</b>対戦準備（相手が遅撃ちなら終盤の守備を締める）、"
        "選手の役割適性評価、テンポ改革の効果測定などに使える。", BULLET))
    P(Spacer(1, 4))
    P(Paragraph("限界とデータ出典", H2))
    P(Paragraph(
        "● 指数は帯の中央秒数による近似（帯内分布は無視）。FGAのみで、被ファウル（and-1誘発）や"
        "パスは含まない。速攻の易しい得点が早帯のFG%を押し上げる（＝早撃ちが常に良いわけではない）。単季。<br/>"
        "● データ：stats.nba.com（nba_api: leaguedashteamptshot / leaguedashplayerptshot, "
        "shot_clock_range別）。生成：01_fetch → 02_analyze → 03_report。", SMALL))
    doc.build(st); return out


def main():
    with open(os.path.join(DATA, "results_clock.json"), encoding="utf-8") as f:
        res = json.load(f)
    sans, serif = register_pdf_fonts()
    print("PDF:", build(res, sans, serif))


if __name__ == "__main__":
    main()
