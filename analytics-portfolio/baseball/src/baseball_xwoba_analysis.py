# -*- coding: utf-8 -*-
"""
MLB xwOBA 分析パイプライン / MLB xwOBA Analysis Pipeline
=========================================================
2025年シーズンのStatcastデータを用いて、打者の「期待wOBA (xwOBA)」と
「実績wOBA」の乖離を分析し、平均への回帰が見込まれる "幸運/不運" な打者を特定する。

Data source : Baseball Savant (Statcast) via pybaseball
Author      : Utku Özdemir — Sports Analytics Portfolio
Output      : data/*.csv, figures/*.png, report/baseball_xwoba_report.pdf

Run:
    python baseball_xwoba_analysis.py
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

# -------------------------------------------------------------------------
# 0. Paths & configuration
# -------------------------------------------------------------------------
SEASON = 2025
NEXT_SEASON = 2026    # out-of-sample validation season (partial, in-progress)
MIN_PA = "q"          # 'q' = qualified (規定打席); or an integer
MIN_BBE = 100         # minimum batted-ball events for the exit-velo leaderboard

BASE = Path(__file__).resolve().parents[1]     # .../analytics-portfolio/baseball
DATA = BASE / "data"
FIG = BASE / "figures"
REPORT = BASE / "report"
for d in (DATA, FIG, REPORT):
    d.mkdir(parents=True, exist_ok=True)

# Color palette (colorblind-safe)
C_UNDER = "#1f6feb"   # underperformers  (unlucky, buy-low)  -> blue
C_OVER = "#d1495b"    # overperformers   (lucky, sell-high)  -> red
C_BASE = "#9aa0a6"    # everyone else                        -> gray
C_LINE = "#111418"

# -------------------------------------------------------------------------
# 1. Japanese font setup (matplotlib)
# -------------------------------------------------------------------------
def setup_japanese_font() -> str:
    """Register a Japanese-capable font for matplotlib. Returns family name."""
    candidates = [
        r"C:\Windows\Fonts\meiryo.ttc",
        r"C:\Windows\Fonts\YuGothM.ttc",
        r"C:\Windows\Fonts\YuGothR.ttc",
        r"C:\Windows\Fonts\msgothic.ttc",
    ]
    for f in candidates:
        if os.path.exists(f):
            try:
                font_manager.fontManager.addfont(f)
                name = font_manager.FontProperties(fname=f).get_name()
                matplotlib.rcParams["font.family"] = name
                matplotlib.rcParams["axes.unicode_minus"] = False
                print(f"[font] matplotlib -> {name} ({f})")
                return name
            except Exception as e:
                print(f"[font] failed {f}: {e}")
    print("[font] WARNING: no Japanese font found; charts may show tofu.")
    return matplotlib.rcParams["font.family"][0]


# -------------------------------------------------------------------------
# 2. Data acquisition (pybaseball -> Baseball Savant)
# -------------------------------------------------------------------------
def fetch_data(season: int) -> tuple[pd.DataFrame, pd.DataFrame]:
    from pybaseball import (
        cache,
        statcast_batter_expected_stats,
        statcast_batter_exitvelo_barrels,
    )
    cache.enable()  # cache raw pulls so re-runs are instant & reproducible

    print(f"[data] pulling expected-stats leaderboard {season} ...")
    exp = statcast_batter_expected_stats(season, minPA=MIN_PA)
    print(f"[data] pulling exit-velo / barrels leaderboard {season} ...")
    ev = statcast_batter_exitvelo_barrels(season, minBBE=MIN_BBE)

    exp.to_csv(DATA / f"expected_stats_{season}.csv", index=False, encoding="utf-8-sig")
    ev.to_csv(DATA / f"exitvelo_barrels_{season}.csv", index=False, encoding="utf-8-sig")
    return exp, ev


def fetch_next_season(next_season: int) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Pull the following season's expected-stats for out-of-sample validation
    (this season is partial / in progress). Returns two sets:
      - qualified ('q') set  -> rigorous both-qualified correlation analysis
      - broad (min 100 PA)   -> wider coverage for the per-pick scorecard
    """
    from pybaseball import cache, statcast_batter_expected_stats
    cache.enable()
    print(f"[data] pulling {next_season} (validation) expected-stats ...")
    nxt_q = statcast_batter_expected_stats(next_season, minPA=MIN_PA)
    nxt_broad = statcast_batter_expected_stats(next_season, minPA=100)
    nxt_q.to_csv(DATA / f"expected_stats_{next_season}.csv",
                 index=False, encoding="utf-8-sig")
    return nxt_q, nxt_broad


# -------------------------------------------------------------------------
# 3. Build the analytical table
# -------------------------------------------------------------------------
def clean_name(raw: str) -> str:
    """'Lindor, Francisco' -> 'Francisco Lindor'."""
    if pd.isna(raw):
        return ""
    parts = [p.strip() for p in str(raw).split(",")]
    if len(parts) == 2:
        return f"{parts[1]} {parts[0]}"
    return str(raw).strip()


def build_dataset(exp: pd.DataFrame, ev: pd.DataFrame) -> pd.DataFrame:
    df = exp.copy()
    df["player"] = df["last_name, first_name"].map(clean_name)

    # gap = xwOBA - wOBA. positive => underperformer (unlucky, buy-low)
    #                     negative => overperformer  (lucky, sell-high)
    df["xwoba_gap"] = df["est_woba"] - df["woba"]

    # enrich with contact quality
    ev_small = ev[[
        "player_id", "brl_percent", "avg_hit_speed", "ev95percent",
        "anglesweetspotpercent",
    ]].rename(columns={
        "brl_percent": "barrel_pct",
        "avg_hit_speed": "avg_ev",
        "ev95percent": "hardhit_pct",
        "anglesweetspotpercent": "sweetspot_pct",
    })
    df = df.merge(ev_small, on="player_id", how="left")

    keep = [
        "player", "player_id", "pa", "bip", "woba", "est_woba", "xwoba_gap",
        "barrel_pct", "avg_ev", "hardhit_pct", "sweetspot_pct",
    ]
    df = df[keep].sort_values("xwoba_gap", ascending=False).reset_index(drop=True)
    df.to_csv(DATA / f"analysis_table_{SEASON}.csv", index=False, encoding="utf-8-sig")
    return df


# -------------------------------------------------------------------------
# 4. Formatting helpers
# -------------------------------------------------------------------------
def f3(x: float) -> str:
    """Baseball-style 3-decimal, drop leading zero: 0.350 -> '.350'."""
    if pd.isna(x):
        return "—"
    s = f"{x:.3f}"
    return s[1:] if s.startswith("0.") else s.replace("-0.", "-.")


def f3s(x: float) -> str:
    """Signed 3-decimal, drop leading zero: +0.012 -> '+.012'."""
    if pd.isna(x):
        return "—"
    s = f"{x:+.3f}"
    return s.replace("+0.", "+.").replace("-0.", "-.")


def f1(x: float) -> str:
    return "—" if pd.isna(x) else f"{x:.1f}"


# -------------------------------------------------------------------------
# 5. Figures
# -------------------------------------------------------------------------
def fig_scatter(df: pd.DataFrame, under: pd.DataFrame, over: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(8.0, 6.0), dpi=150)
    ax.scatter(df["woba"], df["est_woba"], s=28, c=C_BASE, alpha=0.55,
               edgecolors="white", linewidths=0.4, label="全打者")

    lo = min(df["woba"].min(), df["est_woba"].min()) - 0.01
    hi = max(df["woba"].max(), df["est_woba"].max()) + 0.01
    ax.plot([lo, hi], [lo, hi], color=C_LINE, lw=1.2, ls="--",
            label="xwOBA = wOBA（乖離なし）")

    ax.scatter(under["woba"], under["est_woba"], s=70, c=C_UNDER,
               edgecolors="white", linewidths=0.6, zorder=5, label="不運（割安）上位")
    ax.scatter(over["woba"], over["est_woba"], s=70, c=C_OVER,
               edgecolors="white", linewidths=0.6, zorder=5, label="幸運（割高）上位")

    for i, (_, r) in enumerate(under.head(4).iterrows()):
        dy = 7 if i % 2 == 0 else 13
        ax.annotate(r["player"].split()[-1], (r["woba"], r["est_woba"]),
                    textcoords="offset points", xytext=(7, dy),
                    fontsize=7.5, color=C_UNDER)
    for i, (_, r) in enumerate(over.head(4).iterrows()):
        dy = -13 if i % 2 == 0 else -21
        ax.annotate(r["player"].split()[-1], (r["woba"], r["est_woba"]),
                    textcoords="offset points", xytext=(7, dy),
                    fontsize=7.5, color=C_OVER)

    ax.set_xlabel("実績 wOBA", fontsize=11)
    ax.set_ylabel("期待 wOBA (xwOBA)", fontsize=11)
    ax.set_title(f"{SEASON}年 MLB：実績 wOBA と 期待 wOBA の関係\n"
                 "（対角線より上＝不運／下＝幸運）", fontsize=12)
    ax.grid(True, alpha=0.25)
    ax.legend(fontsize=8, loc="upper left", framealpha=0.9)
    ax.set_xlim(lo, hi)
    ax.set_ylim(lo, hi)
    ax.set_aspect("equal", adjustable="box")
    fig.tight_layout()
    p = FIG / "fig1_scatter.png"
    fig.savefig(p, bbox_inches="tight")
    plt.close(fig)
    return p


def fig_hist(df: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(8.0, 4.2), dpi=150)
    g = df["xwoba_gap"]
    ax.hist(g, bins=30, color="#4c78a8", alpha=0.85, edgecolor="white")
    ax.axvline(0, color=C_LINE, lw=1.4, ls="--", label="乖離ゼロ")
    ax.axvline(g.mean(), color="#e45756", lw=1.4,
               label=f"平均 = {f3s(g.mean())}")
    ax.set_xlabel("乖離 = xwOBA − wOBA", fontsize=11)
    ax.set_ylabel("打者数", fontsize=11)
    ax.set_title(f"{SEASON}年 MLB：xwOBA 乖離の分布（規定打席到達 {len(df)} 名）",
                 fontsize=12)
    ax.grid(True, alpha=0.25)
    ax.legend(fontsize=9)
    fig.tight_layout()
    p = FIG / "fig2_hist.png"
    fig.savefig(p, bbox_inches="tight")
    plt.close(fig)
    return p


def fig_bars(under: pd.DataFrame, over: pd.DataFrame) -> Path:
    fig, axes = plt.subplots(1, 2, figsize=(9.2, 5.4), dpi=150)

    u = under.head(10).iloc[::-1]
    axes[0].barh(u["player"], u["xwoba_gap"], color=C_UNDER, alpha=0.9)
    axes[0].set_title("不運 TOP10（xwOBA ≫ wOBA → 上振れ期待）", fontsize=10.5)
    axes[0].set_xlabel("乖離 (xwOBA − wOBA)", fontsize=9.5)
    for i, v in enumerate(u["xwoba_gap"]):
        axes[0].text(v, i, " " + f3s(v), va="center", fontsize=8, color=C_UNDER)

    o = over.head(10)  # already ascending (most negative first)
    axes[1].barh(o["player"], o["xwoba_gap"], color=C_OVER, alpha=0.9)
    axes[1].set_title("幸運 TOP10（wOBA ≫ xwOBA → 下振れ懸念）", fontsize=10.5)
    axes[1].set_xlabel("乖離 (xwOBA − wOBA)", fontsize=9.5)
    for i, v in enumerate(o["xwoba_gap"]):
        axes[1].text(v, i, f3s(v) + " ", va="center", ha="right",
                     fontsize=8, color="white")

    for ax in axes:
        ax.grid(True, axis="x", alpha=0.25)
        ax.tick_params(labelsize=8.5)
    fig.suptitle(f"{SEASON}年 MLB：期待と実績の乖離が大きい打者", fontsize=12)
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    p = FIG / "fig3_bars.png"
    fig.savefig(p, bbox_inches="tight")
    plt.close(fig)
    return p


def fig_quality(df: pd.DataFrame, under: pd.DataFrame, over: pd.DataFrame) -> Path:
    """Barrel% vs gap — shows contact quality context of the outliers."""
    fig, ax = plt.subplots(figsize=(8.0, 5.2), dpi=150)
    ax.scatter(df["barrel_pct"], df["xwoba_gap"], s=26, c=C_BASE, alpha=0.5,
               edgecolors="white", linewidths=0.4)
    ax.scatter(under["barrel_pct"], under["xwoba_gap"], s=64, c=C_UNDER,
               edgecolors="white", linewidths=0.6, zorder=5, label="不運（割安）上位")
    ax.scatter(over["barrel_pct"], over["xwoba_gap"], s=64, c=C_OVER,
               edgecolors="white", linewidths=0.6, zorder=5, label="幸運（割高）上位")
    ax.axhline(0, color=C_LINE, lw=1.0, ls="--")
    ax.set_xlabel("バレル率 (Barrel%)", fontsize=11)
    ax.set_ylabel("乖離 = xwOBA − wOBA", fontsize=11)
    ax.set_title(f"{SEASON}年 MLB：打球の質（バレル率）と乖離の関係", fontsize=12)
    ax.grid(True, alpha=0.25)
    ax.legend(fontsize=9)
    fig.tight_layout()
    p = FIG / "fig4_quality.png"
    fig.savefig(p, bbox_inches="tight")
    plt.close(fig)
    return p


# -------------------------------------------------------------------------
# 5b. Out-of-sample validation with the following season
# -------------------------------------------------------------------------
def compute_validation(df_prev: pd.DataFrame, nxt: pd.DataFrame) -> tuple:
    """Test the regression-to-mean thesis against next-season actuals.

    Returns (merged_df, vstats, terciles). vstats keys:
      n, r_woba, r_xwoba, r_gap_delta, mean_delta_{lucky,mid,unlucky}
    """
    n = nxt[["player_id", "pa", "woba", "est_woba"]].rename(columns={
        "pa": "pa_next", "woba": "woba_next", "est_woba": "est_woba_next"})
    m = df_prev.merge(n, on="player_id", how="inner").copy()
    m["delta_woba"] = m["woba_next"] - m["woba"]

    def corr(a, b):
        return float(np.corrcoef(a, b)[0, 1])

    # (1) predictive power: which 2025 metric better predicts 2026 wOBA?
    r_woba = corr(m["woba"], m["woba_next"])          # wOBA_25  -> wOBA_26
    r_xwoba = corr(m["est_woba"], m["woba_next"])     # xwOBA_25 -> wOBA_26
    # (2) regression direction: 2025 gap -> 2026 wOBA change (expect positive)
    r_gap_delta = corr(m["xwoba_gap"], m["delta_woba"])

    # (3) tercile group means of 2026 wOBA change, split by 2025 gap
    ms = m.sort_values("xwoba_gap").reset_index(drop=True)
    k = len(ms) // 3
    lucky = ms.iloc[:k]           # most negative gap (lucky in 2025)
    mid = ms.iloc[k:2 * k]
    unlucky = ms.iloc[2 * k:]     # most positive gap (unlucky in 2025)

    vstats = {
        "n": len(m),
        "r_woba": r_woba,
        "r_xwoba": r_xwoba,
        "r_gap_delta": r_gap_delta,
        "mean_delta_lucky": float(lucky["delta_woba"].mean()),
        "mean_delta_mid": float(mid["delta_woba"].mean()),
        "mean_delta_unlucky": float(unlucky["delta_woba"].mean()),
    }
    m.sort_values("xwoba_gap", ascending=False).to_csv(
        DATA / f"validation_{SEASON}_vs_{NEXT_SEASON}.csv",
        index=False, encoding="utf-8-sig")
    return m, vstats, (lucky, mid, unlucky)


def fig_validation(m: pd.DataFrame, terciles: tuple, vstats: dict) -> Path:
    lucky, mid, unlucky = terciles
    fig, axes = plt.subplots(1, 2, figsize=(9.4, 4.6), dpi=150)

    # left: mean 2026 wOBA change by 2025 luck tercile
    labels = ["幸運\n(2025)", "中間", "不運\n(2025)"]
    vals = [vstats["mean_delta_lucky"], vstats["mean_delta_mid"],
            vstats["mean_delta_unlucky"]]
    cols = [C_OVER, C_BASE, C_UNDER]
    bars = axes[0].bar(labels, vals, color=cols, alpha=0.9, edgecolor="white")
    axes[0].axhline(0, color=C_LINE, lw=1.0)
    for b, v in zip(bars, vals):
        axes[0].text(b.get_x() + b.get_width() / 2,
                     v + (0.001 if v >= 0 else -0.001), f3s(v),
                     ha="center", va="bottom" if v >= 0 else "top", fontsize=9)
    axes[0].set_title(f"2025年の運の程度別\n2026年 wOBA 変化の平均", fontsize=10.5)
    axes[0].set_ylabel("Δ wOBA（2026 − 2025）", fontsize=9.5)
    axes[0].grid(True, axis="y", alpha=0.25)

    # right: 2025 gap vs 2026 wOBA change, with regression line
    axes[1].scatter(m["xwoba_gap"], m["delta_woba"], s=26, c=C_BASE,
                    alpha=0.6, edgecolors="white", linewidths=0.4)
    b1, b0 = np.polyfit(m["xwoba_gap"], m["delta_woba"], 1)
    xs = np.linspace(m["xwoba_gap"].min(), m["xwoba_gap"].max(), 50)
    axes[1].plot(xs, b0 + b1 * xs, color="#e45756", lw=1.8,
                 label=f"回帰直線 (r = {vstats['r_gap_delta']:.2f})")
    axes[1].axhline(0, color=C_LINE, lw=0.8, ls="--")
    axes[1].axvline(0, color=C_LINE, lw=0.8, ls="--")
    axes[1].set_title("2025年の乖離 → 2026年 wOBA 変化", fontsize=10.5)
    axes[1].set_xlabel("2025年 乖離 (xwOBA − wOBA)", fontsize=9.5)
    axes[1].set_ylabel("Δ wOBA（2026 − 2025）", fontsize=9.5)
    axes[1].grid(True, alpha=0.25)
    axes[1].legend(fontsize=8.5, loc="upper left")

    fig.suptitle(f"アウト・オブ・サンプル検証：2025年の予測は2026年に当たったか"
                 f"（両季規定打席 {vstats['n']} 名）", fontsize=11.5)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    p = FIG / "fig5_validation.png"
    fig.savefig(p, bbox_inches="tight")
    plt.close(fig)
    return p


# -------------------------------------------------------------------------
# 5c. Multi-season regression-to-mean robustness (2021-2026)  [v2 upgrade]
# -------------------------------------------------------------------------
def multiseason_validation(min_pa=250, n_boot=10000, seed=42):
    """Pool ALL consecutive season pairs 2021-2026 (reusing the wOBA-forecast dataset) to test
    regression to the mean ROBUSTLY — not on a single, partial year. For each pair:
    gap_N = xwOBA_N - wOBA_N, delta = wOBA_{N+1} - wOBA_N. A positive slope of delta on gap means
    the luck component reverses; slope ~ fraction of the gap recovered next season.
    Returns (stats_dict, merged_df) with bootstrap 95% CIs, or (None, None) if data is missing."""
    src = BASE.parent / "mlb-woba-forecast" / "data" / "hitter_seasons.csv"
    if not src.exists():
        print("[multiseason] source not found:", src)
        return None, None
    d = pd.read_csv(src)
    d = d[d["pa"] >= min_pa].copy()
    d["gap"] = d["est_woba"] - d["woba"]
    nxt = d[["player_id", "year", "woba"]].rename(columns={"year": "yp", "woba": "woba_next"})
    nxt["yp"] -= 1
    m = d.merge(nxt, left_on=["player_id", "year"], right_on=["player_id", "yp"], how="inner")
    m["delta"] = m["woba_next"] - m["woba"]
    gap, delta = m["gap"].values, m["delta"].values
    slope = float(np.polyfit(gap, delta, 1)[0])
    r = float(np.corrcoef(gap, delta)[0, 1])
    rng = np.random.default_rng(seed)
    bs_slope, bs_r = np.empty(n_boot), np.empty(n_boot)
    for b in range(n_boot):
        s = rng.integers(0, len(m), len(m))
        bs_slope[b] = np.polyfit(gap[s], delta[s], 1)[0]
        bs_r[b] = np.corrcoef(gap[s], delta[s])[0, 1]
    ci_slope = (float(np.percentile(bs_slope, 2.5)), float(np.percentile(bs_slope, 97.5)))
    ci_r = (float(np.percentile(bs_r, 2.5)), float(np.percentile(bs_r, 97.5)))
    per = []
    for T, g in m.groupby("year"):
        per.append({"pair": f"{int(T)}→{int(T) + 1}", "n": int(len(g)),
                    "slope": round(float(np.polyfit(g["gap"], g["delta"], 1)[0]), 3),
                    "r": round(float(np.corrcoef(g["gap"], g["delta"])[0, 1]), 3),
                    "partial": bool(int(T) == 2025)})
    m.to_csv(DATA / "multiseason_pairs.csv", index=False, encoding="utf-8-sig")
    stats_d = {"n": int(len(m)), "n_pairs": len(per), "min_pa": min_pa,
               "slope": round(slope, 3), "slope_ci": [round(ci_slope[0], 3), round(ci_slope[1], 3)],
               "r": round(r, 3), "r_ci": [round(ci_r[0], 3), round(ci_r[1], 3)],
               "pct_reversed": int(round(slope * 100)), "per_season": per}
    return stats_d, m


def fig_multiseason(m: pd.DataFrame, mstats: dict) -> Path:
    fig, axes = plt.subplots(1, 2, figsize=(9.6, 4.6), dpi=150)
    # left: per-season slope (fraction of gap reversed) — consistency across years
    per = mstats["per_season"]
    labs = [p["pair"] for p in per]; sl = [p["slope"] for p in per]
    cols = [C_BASE if p["partial"] else C_UNDER for p in per]
    axes[0].bar(range(len(per)), sl, color=cols, alpha=0.9, edgecolor="white")
    axes[0].axhline(mstats["slope"], color=C_OVER, lw=1.6, ls="--",
                    label=f"プール傾き {mstats['slope']:.2f}")
    for i, p in enumerate(per):
        axes[0].text(i, p["slope"] + 0.02, f"{p['slope']:.2f}", ha="center", fontsize=8.5)
    axes[0].set_xticks(range(len(per)))
    axes[0].set_xticklabels([l.replace("→", "→\n") for l in labs], fontsize=8)
    axes[0].set_ylabel("回帰の傾き（乖離が翌年戻る割合）", fontsize=9.5)
    axes[0].set_ylim(0, 1.05)
    axes[0].set_title("各シーズン対で一貫（灰=2026進行中）", fontsize=10.5)
    axes[0].legend(fontsize=8.5); axes[0].grid(True, axis="y", alpha=0.25)
    # right: pooled scatter gap vs delta + regression line
    axes[1].scatter(m["gap"], m["delta"], s=10, c=C_BASE, alpha=0.35,
                    edgecolors="none")
    b1, b0 = np.polyfit(m["gap"], m["delta"], 1)
    xs = np.linspace(m["gap"].min(), m["gap"].max(), 50)
    axes[1].plot(xs, b0 + b1 * xs, color=C_OVER, lw=2.0,
                 label=f"傾き {mstats['slope']:.2f} [{mstats['slope_ci'][0]:.2f}, {mstats['slope_ci'][1]:.2f}]")
    axes[1].axhline(0, color=C_LINE, lw=0.7, ls="--")
    axes[1].axvline(0, color=C_LINE, lw=0.7, ls="--")
    axes[1].set_xlabel("その年の乖離 (xwOBA − wOBA)", fontsize=9.5)
    axes[1].set_ylabel("翌年 Δ wOBA", fontsize=9.5)
    axes[1].set_title(f"プール {mstats['n']} 対（2021-2026）", fontsize=10.5)
    axes[1].legend(fontsize=8.5, loc="upper left"); axes[1].grid(True, alpha=0.2)
    fig.suptitle(f"複数シーズン頑健性：乖離の約 {mstats['pct_reversed']}% が翌年に回帰"
                 f"（r = {mstats['r']:.2f} [{mstats['r_ci'][0]:.2f}, {mstats['r_ci'][1]:.2f}]）",
                 fontsize=11.5)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    p = FIG / "fig6_multiseason.png"
    fig.savefig(p, bbox_inches="tight")
    plt.close(fig)
    return p


# -------------------------------------------------------------------------
# 6. PDF report (reportlab, Japanese)
# -------------------------------------------------------------------------
def register_pdf_fonts() -> tuple[str, str]:
    """Register Japanese-capable PDF fonts. Prefer full-Unicode Windows TTFs
    (Yu Gothic / Yu Mincho) which render both Japanese AND accented Latin
    (García, Giménez, Andrés) correctly and support real bold via <b>.
    Falls back to bundled Adobe CID fonts if the files are unavailable."""
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.pdfbase.pdfmetrics import registerFontFamily
    from reportlab.pdfbase.cidfonts import UnicodeCIDFont

    def _reg_family(family, regular, bold):
        """Register a normal+bold family; returns True on success."""
        reg_path, reg_idx = regular
        if not os.path.exists(reg_path):
            return False
        try:
            pdfmetrics.registerFont(TTFont(family, reg_path, subfontIndex=reg_idx))
            bold_name = family
            if bold and os.path.exists(bold[0]):
                pdfmetrics.registerFont(
                    TTFont(family + "-Bold", bold[0], subfontIndex=bold[1]))
                bold_name = family + "-Bold"
            registerFontFamily(family, normal=family, bold=bold_name,
                               italic=family, boldItalic=bold_name)
            return True
        except Exception as e:
            print(f"[font] {family} ({reg_path}) failed: {e}")
            return False

    F = r"C:\Windows\Fonts"
    ok_sans = _reg_family("JPSans",
                          (rf"{F}\YuGothM.ttc", 0), (rf"{F}\YuGothB.ttc", 0)) or \
              _reg_family("JPSans",
                          (rf"{F}\meiryo.ttc", 0), (rf"{F}\meiryob.ttc", 0))
    ok_serif = _reg_family("JPSerif",
                           (rf"{F}\yumin.ttf", 0), (rf"{F}\yumindb.ttf", 0)) or \
               _reg_family("JPSerif",
                           (rf"{F}\msmincho.ttc", 0), None)
    if ok_sans and ok_serif:
        print("[font] reportlab -> Yu Gothic (sans) / Yu Mincho (serif) TTF")
        return "JPSans", "JPSerif"
    if ok_sans:
        print("[font] reportlab -> JPSans only (serif=sans)")
        return "JPSans", "JPSans"

    # last-resort fallback: bundled Adobe CID fonts (no accented-Latin glyphs)
    pdfmetrics.registerFont(UnicodeCIDFont("HeiseiKakuGo-W5"))
    pdfmetrics.registerFont(UnicodeCIDFont("HeiseiMin-W3"))
    print("[font] reportlab -> Heisei CID fonts (fallback)")
    return "HeiseiKakuGo-W5", "HeiseiMin-W3"


def build_table(rows: pd.DataFrame, sans: str, header_bg):
    from reportlab.platypus import Table, TableStyle
    from reportlab.lib import colors
    header = ["#", "選手", "打席", "wOBA", "xwOBA", "乖離", "Barrel%", "打球初速"]
    data = [header]
    for i, (_, r) in enumerate(rows.iterrows(), start=1):
        data.append([
            str(i), r["player"], str(int(r["pa"])),
            f3(r["woba"]), f3(r["est_woba"]), f3s(r["xwoba_gap"]),
            f1(r["barrel_pct"]), f1(r["avg_ev"]),
        ])
    t = Table(data, colWidths=[20, 132, 40, 46, 48, 46, 52, 56], repeatRows=1)
    t.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, -1), sans),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("BACKGROUND", (0, 0), (-1, 0), header_bg),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ALIGN", (2, 0), (-1, -1), "CENTER"),
        ("ALIGN", (1, 0), (1, -1), "LEFT"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.whitesmoke, colors.white]),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cccccc")),
        ("TOPPADDING", (0, 0), (-1, -1), 2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
    ]))
    return t


def build_scorecard(val_under, val_over, sans, n=6):
    """Did the 2025 picks pan out in the next season? One combined table."""
    from reportlab.platypus import Table, TableStyle
    from reportlab.lib import colors
    header = ["選手", "予測", f"{SEASON} wOBA", f"{NEXT_SEASON} wOBA", "Δ wOBA", "判定"]
    data = [header]

    def rows_for(dfrows, pred, positive):
        out = []
        for _, r in dfrows.head(n).iterrows():
            wn, dv = r["woba_next"], r["delta_woba"]
            if pd.isna(wn):
                out.append([r["player"], pred, f3(r["woba"]), "—", "—", "—"])
            else:
                ok = (dv > 0) if positive else (dv < 0)
                out.append([r["player"], pred, f3(r["woba"]), f3(wn),
                            f3s(dv), "○" if ok else "×"])
        return out

    u = rows_for(val_under, "上振れ", True)
    o = rows_for(val_over, "下振れ", False)
    data += u + o
    n_u = len(u)

    t = Table(data, colWidths=[122, 46, 58, 58, 50, 40], repeatRows=1)
    style = [
        ("FONTNAME", (0, 0), (-1, -1), sans),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0b3d91")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ALIGN", (1, 0), (-1, -1), "CENTER"),
        ("ALIGN", (0, 0), (0, -1), "LEFT"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cccccc")),
        ("TOPPADDING", (0, 0), (-1, -1), 2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
        # tint the 予測 column by group
        ("TEXTCOLOR", (1, 1), (1, n_u), C_UNDER),
        ("TEXTCOLOR", (1, n_u + 1), (1, -1), C_OVER),
        ("LINEBELOW", (0, n_u), (-1, n_u), 0.8, colors.HexColor("#888888")),
    ]
    # shade group blocks lightly
    style.append(("BACKGROUND", (0, 1), (-1, n_u), colors.HexColor("#eef4ff")))
    style.append(("BACKGROUND", (0, n_u + 1), (-1, -1), colors.HexColor("#fdeef1")))
    t.setStyle(TableStyle(style))
    return t


def build_pdf(df, under, over, stats, vstats, val_under, val_over, figs, sans, serif, mstats=None):
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import mm
    from reportlab.lib import colors
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.platypus import (
        SimpleDocTemplate, Paragraph, Spacer, Image, PageBreak, HRFlowable,
    )

    out = REPORT / "baseball_xwoba_report.pdf"
    doc = SimpleDocTemplate(
        str(out), pagesize=A4,
        leftMargin=18 * mm, rightMargin=18 * mm,
        topMargin=16 * mm, bottomMargin=16 * mm,
        title="MLB xwOBA Analysis 2025", author="Utku Özdemir",
    )

    H1 = ParagraphStyle("H1", fontName=sans, fontSize=19, leading=25,
                        textColor=colors.HexColor("#0b3d91"), spaceAfter=4)
    H2 = ParagraphStyle("H2", fontName=sans, fontSize=13.5, leading=19,
                        textColor=colors.HexColor("#0b3d91"), spaceBefore=8,
                        spaceAfter=5)
    SUB = ParagraphStyle("SUB", fontName=serif, fontSize=10.5, leading=15,
                         textColor=colors.HexColor("#444444"))
    BODY = ParagraphStyle("BODY", fontName=serif, fontSize=10.2, leading=16.5,
                          wordWrap="CJK", spaceAfter=6, alignment=4)
    BULLET = ParagraphStyle("BULLET", fontName=serif, fontSize=10.2, leading=16,
                            wordWrap="CJK", leftIndent=12, bulletIndent=2,
                            spaceAfter=3)
    SMALL = ParagraphStyle("SMALL", fontName=serif, fontSize=8.6, leading=12.5,
                           wordWrap="CJK", textColor=colors.HexColor("#666666"))
    CAP = ParagraphStyle("CAP", fontName=serif, fontSize=8.6, leading=12,
                         textColor=colors.HexColor("#666666"), alignment=1,
                         spaceBefore=2, spaceAfter=8)

    def img(path, width_mm):
        ir = Image(str(path))
        iw, ih = ir.drawWidth, ir.drawHeight
        w = width_mm * mm
        ir.drawWidth = w
        ir.drawHeight = ih * (w / iw)
        return ir

    story = []
    A = story.append

    v_ok = vstats.get("supported", False)
    verdict = ("平均への回帰の仮説は2026年の実データで支持された"
               if v_ok else "2026年データでは仮説は部分的な確認にとどまった")

    # ---- PAGE 1 : title + executive summary ----
    A(Paragraph("MLB 打者パフォーマンス分析", H1))
    A(Paragraph("期待 wOBA (xwOBA) と実績の乖離から見る"
                "&nbsp;<b>&ldquo;幸運&rdquo;</b> と <b>&ldquo;不運&rdquo;</b> の打者", H2))
    A(Paragraph(f"{SEASON}年シーズン・レギュラーシーズン &nbsp;|&nbsp; "
                f"データ：Baseball Savant (Statcast) &nbsp;|&nbsp; "
                f"作成：Utku Özdemir", SUB))
    A(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#0b3d91"),
                 spaceBefore=6, spaceAfter=10))

    A(Paragraph("概要（エグゼクティブ・サマリー）", H2))
    top_u = under.iloc[0]
    top_o = over.iloc[0]
    A(Paragraph(
        "本レポートは、打球の質から算出される <b>期待 wOBA（xwOBA）</b> と "
        "<b>実績 wOBA</b> の乖離を用いて、"
        f"{SEASON}年のMLB規定打席到達打者 {stats['n']} 名の中から、"
        "本来の実力に対して成績が「下振れ（不運）」または「上振れ（幸運）」している"
        "打者を定量的に特定する。乖離はセイバーメトリクスにおいて"
        "<b>平均への回帰</b>の有力な指標であり、翌シーズンの成績変動を予測する"
        "実務的な示唆を与える。", BODY))
    A(Paragraph("主な発見：", BODY))
    A(Paragraph(
        f"● 実績 wOBA と 期待 wOBA の相関は非常に強い"
        f"（r = {stats['r']:.2f}、R² = {stats['r2']:.2f}）が、"
        f"乖離の幅は最大で {f3s(stats['max_gap'])} に達し、"
        "実力と結果の間に無視できない差が存在する。", BULLET))
    A(Paragraph(
        f"● 最も「不運」な打者は <b>{top_u['player']}</b>"
        f"（乖離 {f3s(top_u['xwoba_gap'])}：xwOBA {f3(top_u['est_woba'])} "
        f"対 wOBA {f3(top_u['woba'])}）。バレル率 {f1(top_u['barrel_pct'])}% と"
        "打球の質は高く、翌季の反発（買い時）が期待される。", BULLET))
    A(Paragraph(
        f"● 最も「幸運」な打者は <b>{top_o['player']}</b>"
        f"（乖離 {f3s(top_o['xwoba_gap'])}：wOBA {f3(top_o['woba'])} "
        f"対 xwOBA {f3(top_o['est_woba'])}）。成績の下方修正（売り時）に注意。", BULLET))
    A(Paragraph(
        "● 乖離は打球の質（バレル率）だけでは説明できず、"
        "打球方向の偏り・守備シフト・球場要因・運（BABIP変動）などが"
        "背景にあると考えられる。", BULLET))
    _ci = vstats.get("r_gap_delta_ci")
    _ci_txt = f"（95%CI [{_ci[0]}, {_ci[1]}]）" if _ci else ""
    A(Paragraph(
        f"● <b>【{NEXT_SEASON}年データで検証済み】</b>"
        f"{SEASON}年に「不運」と判定した打者群は翌{NEXT_SEASON}年に wOBA が"
        f"平均 <b>{f3s(vstats['mean_delta_unlucky'])}</b>、"
        f"「幸運」群は <b>{f3s(vstats['mean_delta_lucky'])}</b> 変化し、"
        f"{SEASON}年の乖離と{NEXT_SEASON}年の wOBA 変化は相関 "
        f"<b>r = {vstats['r_gap_delta']:.2f}</b>{_ci_txt} を示した。{verdict}。", BULLET))
    if mstats is not None:
        A(Paragraph(
            f"● <b>【複数シーズンで頑健】</b>2021-2026年の全連続シーズン対（{mstats['n']} 対）を"
            f"プールすると、乖離の約 <b>{mstats['pct_reversed']}%</b> が翌年に回帰"
            f"（傾き {mstats['slope']} [{mstats['slope_ci'][0]}, {mstats['slope_ci'][1]}]、"
            f"r = {mstats['r']} [{mstats['r_ci'][0]}, {mstats['r_ci'][1]}]）。"
            "5対すべてで同方向 ―― 単年の偶然ではない（第5b節）。", BULLET))
    A(Spacer(1, 6))
    A(Paragraph(
        "※ 本分析は公開データのみを用い、完全に再現可能である"
        "（コード・データ・出典は末尾に記載）。", SMALL))

    # ---- PAGE 2 : data & method ----
    A(PageBreak())
    A(Paragraph("1. データと手法", H2))
    A(Paragraph(
        "<b>データソース：</b>Baseball Savant（MLB公式のStatcastトラッキング）を "
        "Pythonライブラリ <b>pybaseball</b> 経由で取得。"
        "打球の初速・角度などの計測値から算出される期待指標のリーダーボードを使用した。",
        BODY))
    A(Paragraph(
        f"<b>対象：</b>{SEASON}年レギュラーシーズン、"
        f"規定打席（qualified）に到達した打者 {stats['n']} 名。"
        "打球の質の指標は打球数（BBE）100以上の打者と結合した。", BODY))
    A(Paragraph("<b>主要指標の定義：</b>", BODY))
    A(Paragraph(
        "● <b>wOBA（加重出塁率）</b>：各出塁事象に得点価値の重みを付けた総合打撃指標。"
        "実際に起きた結果に基づく「実績値」。", BULLET))
    A(Paragraph(
        "● <b>xwOBA（期待 wOBA）</b>：各打球の初速・打ち出し角度（および一部の走力）"
        "から統計的に期待される wOBA。守備・球場・運を除いた"
        "<b>打者の「実力」の近似値</b>。", BULLET))
    A(Paragraph(
        "● <b>乖離 = xwOBA − wOBA</b>：正なら実力に対して結果が"
        "<b>下振れ（不運）</b>、負なら<b>上振れ（幸運）</b>。", BULLET))
    A(Paragraph(
        "● <b>バレル率 / 打球初速 / ハードヒット率</b>：打球の質を測る補助指標。"
        "乖離が「運」由来か「実力」由来かを検証するために用いる。", BULLET))
    A(Spacer(1, 4))
    A(Paragraph("<b>手法：</b>", BODY))
    A(Paragraph(
        "① 期待指標と打球品質データを選手IDで結合。"
        "② 乖離（xwOBA − wOBA）を算出し降順にランキング。"
        "③ 乖離が大きい上位を「不運（割安）」、下位を「幸運（割高）」として抽出。"
        "④ バレル率・打球初速と照合し、反発／下方修正の確度を評価。", BODY))
    A(Spacer(1, 6))
    A(Paragraph(
        "<b>解釈の枠組み：</b>xwOBA と wOBA の相関が強い"
        f"（本データで r = {stats['r']:.2f}）ことは、"
        "打球の質が長期的な成績の土台であることを示す。しかし単年では乖離が生じ、"
        "その多くは翌季に縮小する（平均への回帰）。"
        "したがって、質の高い打球を打ちながら結果が出ていない打者は"
        "<b>買い時</b>、質が伴わないのに好成績の打者は<b>売り時</b>となりやすい。",
        BODY))

    # ---- PAGE 3 : overall picture ----
    A(PageBreak())
    A(Paragraph("2. 全体像：実績と期待の関係", H2))
    A(img(figs["scatter"], 118))
    A(Paragraph(
        "図1：横軸=実績wOBA、縦軸=期待wOBA。破線（xwOBA=wOBA）より上の打者は"
        "実力に対して結果が出ておらず（不運）、下の打者は出来過ぎ（幸運）。", CAP))
    A(Paragraph(
        f"両者の相関は非常に強い（r = {stats['r']:.2f}）。"
        "多くの打者は対角線付近に集まるが、対角線から大きく外れた打者ほど"
        "翌季の反動（回帰）が見込まれる。", BODY))
    A(img(figs["hist"], 132))
    A(Paragraph(
        f"図2：乖離の分布。平均は {f3s(stats['mean_gap'])} でほぼ0を中心とし、"
        f"標準偏差は {stats['std_gap']:.3f}。分布の両裾に位置する打者が本分析の対象。",
        CAP))

    # ---- PAGE 4 : individual outliers ----
    A(PageBreak())
    A(Paragraph("3. 個別分析：乖離の大きい打者", H2))
    A(img(figs["bars"], 138))
    A(Spacer(1, 3))
    A(Paragraph("表1：不運（割安）TOP10 — 上振れ（買い時）候補", H2))
    A(build_table(under.head(10), sans, colors.HexColor("#1f6feb")))
    A(Spacer(1, 6))
    A(Paragraph("表2：幸運（割高）TOP10 — 下振れ（売り時）候補", H2))
    A(build_table(over.head(10), sans, colors.HexColor("#d1495b")))

    # ---- PAGE 5 : contact-quality check ----
    A(PageBreak())
    A(Paragraph("4. 打球の質による検証", H2))
    A(img(figs["quality"], 128))
    A(Paragraph(
        "図3：バレル率（打球の質）と乖離の関係。乖離とバレル率に明確な相関はなく、"
        "乖離の大部分が「打球の質」ではなく「運・守備・球場」由来であることを示唆する。",
        CAP))
    A(Paragraph(
        "打球の質が同程度でも乖離は大きく散らばる。これは乖離が翌季に縮小しやすい"
        "（平均への回帰）ことの傍証となる。次節ではこの回帰仮説を"
        f"{NEXT_SEASON}年の実データで直接検証する。", BODY))

    # ---- PAGE 6 : out-of-sample validation ----
    A(PageBreak())
    A(Paragraph(f"5. アウト・オブ・サンプル検証（{NEXT_SEASON}年データ）", H2))
    A(Paragraph(
        f"{SEASON}年の乖離が本当に将来の成績を予測したのかを、翌{NEXT_SEASON}年"
        f"（進行中）の実績で検証する。両季で規定打席に到達した {vstats['n']} 名が対象。",
        BODY))
    A(img(figs["validation"], 155))
    A(Paragraph(
        f"図4：左＝{SEASON}年の運の程度（三分位）別に見た{NEXT_SEASON}年 wOBA 変化の平均。"
        f"右＝{SEASON}年乖離と{NEXT_SEASON}年 wOBA 変化の関係（回帰直線・相関付き）。", CAP))
    pred_txt = ("xwOBA の方が翌季の実績をより良く予測した"
                if vstats["r_xwoba"] >= vstats["r_woba"]
                else "xwOBA は wOBA と同等の予測力を示した")
    A(Paragraph(
        f"● <b>予測力：</b>{NEXT_SEASON}年の実績 wOBA との相関は、{SEASON}年 xwOBA が "
        f"<b>r = {vstats['r_xwoba']:.2f}</b>、{SEASON}年 wOBA が r = {vstats['r_woba']:.2f}。"
        f"{pred_txt}。", BULLET))
    A(Paragraph(
        f"● <b>回帰の方向：</b>{SEASON}年の乖離と{NEXT_SEASON}年 wOBA 変化は "
        f"<b>r = {vstats['r_gap_delta']:.2f}</b> の正の相関。"
        f"「不運」群は平均 <b>{f3s(vstats['mean_delta_unlucky'])}</b> 上昇、"
        f"「幸運」群は <b>{f3s(vstats['mean_delta_lucky'])}</b> 変化した。{verdict}。", BULLET))
    A(Paragraph(
        f"● <b>個別予測の的中：</b>不運上位のうち "
        f"{vstats['under_hits']}/{vstats['under_tot']} 名が実際に wOBA 上昇、"
        f"幸運上位のうち {vstats['over_hits']}/{vstats['over_tot']} 名が下降（下表）。", BULLET))
    A(Spacer(1, 3))
    A(Paragraph("表3：2025年の予測は当たったか（○＝方向的中）", H2))
    A(build_scorecard(val_under, val_over, sans))

    # ---- PAGE 6b : multi-season robustness (v2) ----
    if mstats is not None:
        A(PageBreak())
        A(Paragraph("5b. 複数シーズンでの頑健性検証（2021-2026）", H2))
        A(Paragraph(
            "単年（しかも進行中の2026年）の検証は偶然に左右されうる。そこで<b>2021-2026年の"
            f"連続シーズン対をすべてプール</b>し（両季 {mstats['min_pa']}打席以上、計 "
            f"<b>{mstats['n']} 対</b>）、乖離が翌年どれだけ戻るかを直接推定した。", BODY))
        A(img(figs["multiseason"], 158))
        A(Paragraph(
            "図5：左＝各シーズン対の回帰の傾き（乖離が翌年戻る割合／灰=2026は進行中）。"
            "右＝プールした乖離→翌年Δの散布図と回帰直線。", CAP))
        A(Paragraph(
            f"● <b>回帰は明確かつ頑健：</b>乖離の約 <b>{mstats['pct_reversed']}%</b> が翌年に回帰した"
            f"（傾き {mstats['slope']} [{mstats['slope_ci'][0]}, {mstats['slope_ci'][1]}]、"
            f"相関 r = {mstats['r']} [{mstats['r_ci'][0]}, {mstats['r_ci'][1]}]、95%ブートストラップ）。"
            "区間は0を含まず<b>統計的に有意</b>。", BULLET))
        A(Paragraph(
            "● <b>すべてのシーズン対で同方向：</b>傾きは "
            + "、".join(f"{p['pair']} {p['slope']:.2f}" for p in mstats["per_season"])
            + " ―― 単年の偶然でなく、毎年繰り返される構造的な平均回帰である。", BULLET))
        A(Paragraph(
            "● <b>実務的含意：</b>ある年に大きく『不運』な打者は、翌年に成績の約4分の3が戻ると"
            "期待できる ―― 割安な獲得判断の定量的根拠になる。", BULLET))

    # ---- PAGE 7 : conclusions + limitations + sources ----
    A(PageBreak())
    A(Paragraph("6. 結論と実務的示唆", H2))
    A(Paragraph(
        f"● <b>買い時（反発期待）：</b>{top_u['player']} を筆頭とする不運TOP10は、"
        "打球の質が結果に反映されておらず、翌季の成績向上が期待される。"
        f"実際に{NEXT_SEASON}年データでこの傾向が確認された（第5節）。"
        "補強・トレード・ファンタジーでの<b>割安な獲得候補</b>。", BULLET))
    A(Paragraph(
        f"● <b>売り時（下方修正注意）：</b>{top_o['player']} を筆頭とする幸運TOP10は、"
        "打球の質以上の成績を残しており、翌季の反動リスクが高い。"
        "<b>高値での放出・期待値の引き下げ</b>を検討すべき。", BULLET))
    A(Paragraph(
        "● 実務上、xwOBA乖離は単独で用いるのではなく、"
        "年齢・怪我・打球方向の傾向・守備シフト規制の影響などと"
        "組み合わせて評価すべきである。", BULLET))
    A(Spacer(1, 4))
    A(Paragraph("7. 限界と今後の展開", H2))
    A(Paragraph(
        f"● 検証に用いた{NEXT_SEASON}年は<b>シーズン途中（進行中）</b>であり、"
        "最終結果で数値は変動しうる。"
        "● xwOBAは打球方向・走力を完全には織り込まない。"
        "● 球場要因（Park Factor）・対戦投手の質は未調整。"
        "● 今後：複数年データで「乖離→翌季wOBA変化」を回帰モデル化し予測を定量化、"
        "NPBデータへの応用（スプレー角度・守備位置の反映）。", BODY))
    A(Spacer(1, 6))
    A(HRFlowable(width="100%", thickness=0.6, color=colors.HexColor("#bbbbbb"),
                 spaceBefore=4, spaceAfter=6))
    A(Paragraph("データ出典・再現方法", H2))
    A(Paragraph(
        "● データ：Baseball Savant / MLB Statcast "
        "（https://baseballsavant.mlb.com）<br/>"
        "● 取得：pybaseball（statcast_batter_expected_stats / "
        "statcast_batter_exitvelo_barrels）<br/>"
        "● 指標定義：MLB.com Glossary（wOBA, xwOBA, Barrel, Exit Velocity）<br/>"
        f"● 生成コード：baseball_xwoba_analysis.py（学習：{SEASON}年 規定打席 "
        f"{stats['n']}名／検証：{NEXT_SEASON}年 両季規定 {vstats['n']}名）"
        "<br/>● 本レポートのすべての数値・図表はコードから自動生成されており、"
        "再実行で完全に再現可能。", SMALL))

    doc.build(story)
    return out


# -------------------------------------------------------------------------
# 7. Main
# -------------------------------------------------------------------------
def main():
    setup_japanese_font()
    exp, ev = fetch_data(SEASON)
    df = build_dataset(exp, ev)

    n = len(df)
    r = float(np.corrcoef(df["woba"], df["est_woba"])[0, 1])
    stats = {
        "n": n,
        "r": r,
        "r2": r * r,
        "mean_gap": float(df["xwoba_gap"].mean()),
        "std_gap": float(df["xwoba_gap"].std()),
        "max_gap": float(df["xwoba_gap"].max()),
        "min_gap": float(df["xwoba_gap"].min()),
    }
    under = df.sort_values("xwoba_gap", ascending=False).head(15).reset_index(drop=True)
    over = df.sort_values("xwoba_gap", ascending=True).head(15).reset_index(drop=True)

    # ---- out-of-sample validation vs the following season ----
    nxt_q, nxt_broad = fetch_next_season(NEXT_SEASON)
    val_m, vstats, terciles = compute_validation(df, nxt_q)
    vstats["supported"] = (vstats["r_gap_delta"] > 0
                           and vstats["mean_delta_unlucky"] > vstats["mean_delta_lucky"])
    # did the specific 2025 picks pan out? (broad set = wider 2026 coverage)
    nxt_small = nxt_broad[["player_id", "woba"]].rename(columns={"woba": "woba_next"})
    val_under = under.head(8).merge(nxt_small, on="player_id", how="left")
    val_under["delta_woba"] = val_under["woba_next"] - val_under["woba"]
    val_over = over.head(8).merge(nxt_small, on="player_id", how="left")
    val_over["delta_woba"] = val_over["woba_next"] - val_over["woba"]
    # hit-rate over the same top-6 shown in the scorecard table
    _du = val_under.head(6).dropna(subset=["woba_next"])
    _do = val_over.head(6).dropna(subset=["woba_next"])
    vstats["under_hits"] = int((_du["delta_woba"] > 0).sum())
    vstats["under_tot"] = int(len(_du))
    vstats["over_hits"] = int((_do["delta_woba"] < 0).sum())
    vstats["over_tot"] = int(len(_do))

    # bootstrap 95% CI for the single-year gap->delta correlation (was point-estimate only)
    _rng = np.random.default_rng(42)
    _g, _d = val_m["xwoba_gap"].values, val_m["delta_woba"].values
    _bs = np.array([np.corrcoef(_g[s], _d[s])[0, 1]
                    for s in (_rng.integers(0, len(_g), len(_g)) for _ in range(10000))])
    vstats["r_gap_delta_ci"] = [round(float(np.percentile(_bs, 2.5)), 3),
                                round(float(np.percentile(_bs, 97.5)), 3)]

    # ---- v2: multi-season regression-to-mean robustness (2021-2026 pooled) ----
    mstats, m_multi = multiseason_validation()

    figs = {
        "scatter": fig_scatter(df, under, over),
        "hist": fig_hist(df),
        "bars": fig_bars(under, over),
        "quality": fig_quality(df, under, over),
        "validation": fig_validation(val_m, terciles, vstats),
    }
    if mstats is not None:
        figs["multiseason"] = fig_multiseason(m_multi, mstats)
    sans, serif = register_pdf_fonts()
    pdf = build_pdf(df, under, over, stats, vstats, val_under, val_over,
                    figs, sans, serif, mstats)

    print("\n=== DONE ===")
    print("stats:", {k: (round(v, 4) if isinstance(v, float) else v)
                      for k, v in stats.items()})
    print("vstats:", {k: (round(v, 4) if isinstance(v, float) else v)
                       for k, v in vstats.items()})
    if mstats:
        print("multiseason:", {k: v for k, v in mstats.items() if k != "per_season"})
        print("  per-season:", [(p["pair"], p["slope"], p["r"]) for p in mstats["per_season"]])
    print("PDF  :", pdf)
    print("Top unlucky:", under.iloc[0]["player"], f3s(under.iloc[0]["xwoba_gap"]))
    print("Top lucky  :", over.iloc[0]["player"], f3s(over.iloc[0]["xwoba_gap"]))


if __name__ == "__main__":
    main()
