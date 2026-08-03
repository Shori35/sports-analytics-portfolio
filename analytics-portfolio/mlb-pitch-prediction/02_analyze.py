# -*- coding: utf-8 -*-
"""
02_analyze.py — Predicting the next pitch type from game situation (classification).
Group pitches into Fastball / Breaking / Offspeed; engineer pre-pitch features (count, base/out
state, handedness, within-AB sequence, pitcher fastball tendency); train a Random Forest with a
temporal train/test split; compare to a majority-class baseline; inspect what drives predictability.
Outputs fig/*.png + data/results_pitch.json.
"""
import os, json
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, confusion_matrix, classification_report
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data")
FIG = os.path.join(HERE, "fig"); os.makedirs(FIG, exist_ok=True)
for fp in [r"C:\Windows\Fonts\meiryo.ttc", r"C:\Windows\Fonts\YuGothM.ttc"]:
    if os.path.exists(fp):
        font_manager.fontManager.addfont(fp)
        matplotlib.rcParams["font.family"] = font_manager.FontProperties(fname=fp).get_name(); break
matplotlib.rcParams["axes.unicode_minus"] = False
NAVY = "#0a2342"; RED = "#c8102e"; GREEN = "#2a9d8f"; GOLD = "#c8a415"; GREY = "#9aa5b1"

FB = {"FF", "SI", "FC", "FA"}
BR = {"SL", "CU", "ST", "KC", "SV", "KN", "CS", "SC"}
OFF = {"CH", "FS", "FO", "EP"}
CLASSES = ["Fastball", "Breaking", "Offspeed"]
JP = {"Fastball": "速球", "Breaking": "変化球(横)", "Offspeed": "オフスピード"}


def group(pt):
    return "Fastball" if pt in FB else "Breaking" if pt in BR else "Offspeed" if pt in OFF else None


d = pd.read_csv(os.path.join(DATA, "pitches.csv"))
d["grp"] = d["pitch_type"].map(group)
d = d.dropna(subset=["grp"]).copy()
d = d.sort_values(["game_pk", "at_bat_number", "pitch_number"]).reset_index(drop=True)

# within-AB previous pitch group
d["prev"] = d.groupby(["game_pk", "at_bat_number"])["grp"].shift(1).fillna("None")
prev_map = {"None": 0, "Fastball": 1, "Breaking": 2, "Offspeed": 3}
d["prev_code"] = d["prev"].map(prev_map)
d["stand_R"] = (d["stand"] == "R").astype(int)
d["throws_R"] = (d["p_throws"] == "R").astype(int)
d["r1"] = d["on_1b"].notna().astype(int)
d["r2"] = d["on_2b"].notna().astype(int)
d["r3"] = d["on_3b"].notna().astype(int)
d["score_diff"] = (d["home_score"] - d["away_score"]).fillna(0)
d["ahead_in_count"] = (d["strikes"] > d["balls"]).astype(int)

# temporal split
d["game_date"] = pd.to_datetime(d["game_date"])
cut = d["game_date"].quantile(0.7)
train = d[d["game_date"] <= cut].copy(); test = d[d["game_date"] > cut].copy()

# pitcher fastball tendency learned on TRAIN only (leakage-safe); unseen -> league rate
lg_fb = (train["grp"] == "Fastball").mean()
fb_rate = train.assign(is_fb=(train["grp"] == "Fastball")).groupby("pitcher")["is_fb"].mean()
for part in (train, test):
    part["pitcher_fb_rate"] = part["pitcher"].map(fb_rate).fillna(lg_fb)

FEATS = ["balls", "strikes", "outs_when_up", "inning", "stand_R", "throws_R",
         "r1", "r2", "r3", "score_diff", "pitch_number", "prev_code", "ahead_in_count", "pitcher_fb_rate"]
FEAT_JP = {"balls": "ボール数", "strikes": "ストライク数", "outs_when_up": "アウト", "inning": "イニング",
           "stand_R": "打者右", "throws_R": "投手右", "r1": "一塁走者", "r2": "二塁走者", "r3": "三塁走者",
           "score_diff": "点差", "pitch_number": "打席内球数", "prev_code": "前の球種", "ahead_in_count": "追込み",
           "pitcher_fb_rate": "投手の速球傾向"}
Xtr, ytr = train[FEATS].values, train["grp"].values
Xte, yte = test[FEATS].values, test["grp"].values

clf = RandomForestClassifier(n_estimators=300, max_depth=16, min_samples_leaf=20,
                             n_jobs=-1, random_state=42).fit(Xtr, ytr)
pred = clf.predict(Xte)
acc = accuracy_score(yte, pred)
baseline = (yte == pd.Series(ytr).value_counts().index[0]).mean()   # predict majority class
cm = confusion_matrix(yte, pred, labels=CLASSES)
cmn = cm / cm.sum(axis=1, keepdims=True)
rep = classification_report(yte, pred, labels=CLASSES, output_dict=True, zero_division=0)
imp = sorted(zip(FEATS, clf.feature_importances_), key=lambda x: -x[1])

# fastball% by count (all data) — the intuitive driver
fbcount = d.assign(is_fb=(d["grp"] == "Fastball")).pivot_table(
    index="balls", columns="strikes", values="is_fb", aggfunc="mean")

res = {
    "window": "2025-06-01..21", "n_pitches": int(len(d)), "n_train": int(len(train)), "n_test": int(len(test)),
    "class_share": {JP[c]: round(float((d["grp"] == c).mean()), 3) for c in CLASSES},
    "accuracy": round(float(acc), 3), "baseline": round(float(baseline), 3),
    "lift_pct": round(100 * (acc - baseline) / baseline, 1),
    "per_class": {JP[c]: {"precision": round(rep[c]["precision"], 2), "recall": round(rep[c]["recall"], 2)} for c in CLASSES},
    "importance": [{"feat": FEAT_JP[f], "imp": round(float(i), 3)} for f, i in imp],
}
with open(os.path.join(DATA, "results_pitch.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2, default=str)

# ---- fig1: confusion matrix (row-normalized) ----
fig, ax = plt.subplots(figsize=(6.6, 5.8))
im = ax.imshow(cmn, cmap="Blues", vmin=0, vmax=1)
ax.set_xticks(range(3)); ax.set_xticklabels([JP[c] for c in CLASSES], fontsize=10)
ax.set_yticks(range(3)); ax.set_yticklabels([JP[c] for c in CLASSES], fontsize=10)
for i in range(3):
    for j in range(3):
        ax.text(j, i, f"{cmn[i,j]*100:.0f}%", ha="center", va="center",
                color="white" if cmn[i, j] > 0.5 else "black", fontsize=11, fontweight="bold")
ax.set_xlabel("予測"); ax.set_ylabel("実際")
ax.set_title(f"① 混同行列（行=実際の球種, 正規化）\n正解率 {acc*100:.0f}%（ベースライン {baseline*100:.0f}%）", fontsize=12)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig1_confusion.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig2: feature importance ----
top = imp[:10][::-1]
fig, ax = plt.subplots(figsize=(8.8, 5.6))
ax.barh(range(len(top)), [i for _, i in top], color=NAVY)
for k, (f, i) in enumerate(top):
    ax.text(i + 0.003, k, f"{i:.3f}", va="center", fontsize=8.5)
ax.set_yticks(range(len(top))); ax.set_yticklabels([FEAT_JP[f] for f, _ in top], fontsize=9.5)
ax.set_xlabel("重要度（Random Forest）")
ax.set_title("② 何が球種を予測するか（特徴量重要度）\n投手の球種傾向・カウント・前の球が効く", fontsize=12)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig2_importance.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig3: fastball% by count heatmap ----
fig, ax = plt.subplots(figsize=(7.4, 5.4))
g = fbcount.reindex(index=[0, 1, 2, 3], columns=[0, 1, 2])
im = ax.imshow(g.values, cmap="RdYlGn_r", vmin=0.25, vmax=0.75)
ax.set_xticks(range(3)); ax.set_xticklabels([0, 1, 2])
ax.set_yticks(range(4)); ax.set_yticklabels([0, 1, 2, 3])
for i in range(4):
    for j in range(3):
        v = g.values[i, j]
        if not np.isnan(v):
            ax.text(j, i, f"{v*100:.0f}%", ha="center", va="center", fontsize=11, fontweight="bold",
                    color="white" if (v > 0.65 or v < 0.35) else "black")
ax.set_xlabel("ストライク数"); ax.set_ylabel("ボール数")
fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04, label="速球の割合")
ax.set_title("③ カウント別 速球率 ―― 予測可能性の源\n"
             "3-0/3-1 は速球ばかり、0-2/1-2 は変化球が増える", fontsize=11.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig3_fastball_by_count.png"), dpi=150, bbox_inches="tight"); plt.close()

# ---- fig4: model vs baseline + per-class recall ----
fig, ax = plt.subplots(1, 2, figsize=(11, 4.4))
ax[0].bar(["ベースライン\n(最多クラス)", "モデル\n(Random Forest)"], [baseline, acc], color=[GREY, GREEN])
for i, v in enumerate([baseline, acc]):
    ax[0].text(i, v + 0.01, f"{v*100:.0f}%", ha="center", fontsize=11, fontweight="bold")
ax[0].set_ylim(0, max(acc, baseline) * 1.25); ax[0].set_ylabel("正解率")
ax[0].set_title(f"予測精度（+{res['lift_pct']:.0f}% 改善）", fontsize=11)
recs = [rep[c]["recall"] for c in CLASSES]
ax[1].bar([JP[c] for c in CLASSES], recs, color=[RED, NAVY, GOLD])
for i, v in enumerate(recs):
    ax[1].text(i, v + 0.01, f"{v*100:.0f}%", ha="center", fontsize=10, fontweight="bold")
ax[1].set_ylim(0, 1); ax[1].set_ylabel("再現率 (recall)")
ax[1].set_title("球種別の当てやすさ（速球が最も予測しやすい）", fontsize=11)
fig.suptitle("④ モデルはベースラインを上回る／球種で難易度が違う", fontsize=12.5, y=1.03)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig4_accuracy.png"), dpi=150, bbox_inches="tight"); plt.close()

print(f"pitches {len(d):,} | train {len(train):,} test {len(test):,}")
print(f"accuracy {acc*100:.1f}% | baseline {baseline*100:.1f}% | lift +{res['lift_pct']:.0f}%")
print("class share:", res["class_share"])
print("top importance:", [(FEAT_JP[f], round(i, 3)) for f, i in imp[:5]])
print("Charts + results_pitch.json written.")
