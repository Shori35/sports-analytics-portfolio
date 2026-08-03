# -*- coding: utf-8 -*-
"""
02_analyze.py — EURO 2024 chance creation (xA). Who created the most (xA), how it compares
to actual assists (were the chances finished?), and key-pass volume. From player_xa.csv.
Outputs fig/*.png + data/results_xa.json.
"""
import os, json, warnings
warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data"); FIG = os.path.join(HERE, "fig"); os.makedirs(FIG, exist_ok=True)
for fp in [r"C:\Windows\Fonts\meiryo.ttc", r"C:\Windows\Fonts\YuGothM.ttc"]:
    if os.path.exists(fp):
        font_manager.fontManager.addfont(fp)
        matplotlib.rcParams["font.family"] = font_manager.FontProperties(fname=fp).get_name(); break
matplotlib.rcParams["axes.unicode_minus"] = False
NAVY = "#1f3b57"; TEAL = "#2a9d8f"; ORANGE = "#e07a3f"; GREY = "#9aa5b1"; RED = "#c0453b"

FIX = {"Fabián Ruiz Peña": "Fabián Ruiz", "Nico Williams Arthuer": "N. Williams",
       "Lamine Yamal Nasraoui Ebana": "Lamine Yamal", "Kylian Mbappé Lottin": "Mbappé",
       "Toni Kroos": "Kroos", "Cristiano Ronaldo dos Santos Aveiro": "Ronaldo",
       "Rodrigo Hernández Cascante": "Rodri", "Dani Olmo Carvajal": "Dani Olmo",
       "Bukayo Saka": "Saka", "Jude Bellingham": "Bellingham", "Kevin De Bruyne": "De Bruyne",
       "Cole Palmer": "Palmer", "Florian Wirtz": "Wirtz", "Jamal Musiala": "Musiala",
       "Georgios Masouras": "Masouras"}


SUBFIX = [("Lamine Yamal", "Lamine Yamal"), ("Williams Arthuer", "N. Williams"),
          ("Fabián Ruiz", "Fabián Ruiz"), ("Cristiano Ronaldo", "Ronaldo"),
          ("Rodrigo Hernández", "Rodri"), ("Daniel Olmo", "Dani Olmo"),
          ("Pedro González", "Pedri"), ("Cucurella", "Cucurella"),
          ("Conceição", "Conceição"), ("De Bruyne", "De Bruyne"),
          ("Toni Kroos", "Kroos"), ("Christian Eriksen", "Eriksen"),
          ("Joshua Kimmich", "Kimmich"), ("Ousmane Dembélé", "Dembélé"),
          ("Theo Hernández", "T. Hernández"), ("Lucas Hernández", "L. Hernández"),
          ("N'Golo Kanté", "Kanté"), ("Jules Koundé", "Koundé")]


def disp(n):
    n = str(n)
    if n in FIX:
        return FIX[n]
    for sub, short in SUBFIX:
        if sub in n:
            return short
    return n.split()[-1]


df = pd.read_csv(os.path.join(DATA, "player_xa.csv"))
df["name"] = df["player"].map(disp)
df["xa_minus_ast"] = (df["xA"] - df["assists"]).round(2)

res = {
    "n_players": int(len(df)),
    "top_xa": df.nlargest(12, "xA")[["name", "team", "xA", "assists", "key_passes"]].to_dict("records"),
    "top_keypass": df.nlargest(10, "key_passes")[["name", "team", "key_passes", "xA"]].to_dict("records"),
    # created a lot but not finished (xA >> assists) = unlucky creators
    "unlucky": df[df["xA"] >= 0.8].nlargest(6, "xa_minus_ast")[["name", "team", "xA", "assists"]].round(2).to_dict("records"),
}
with open(os.path.join(DATA, "results_xa.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2, default=str)

# fig1: top xA
t = df.nlargest(12, "xA").sort_values("xA")
fig, ax = plt.subplots(figsize=(8.8, 5.8))
ax.barh(range(len(t)), t["xA"], color=TEAL)
ax.set_yticks(range(len(t))); ax.set_yticklabels([f"{r['name']} ({r['team']})" for _, r in t.iterrows()], fontsize=8.6)
for i, (_, r) in enumerate(t.iterrows()):
    ax.text(r["xA"] + 0.02, i, f"{r['xA']:.2f}", va="center", fontsize=8)
ax.set_xlabel("xA（期待アシスト＝作った決定機のxG合計）")
ax.set_title("① EURO2024 チャンスメーカー：xA トップ12", fontsize=12.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig1_top_xa.png"), dpi=150, bbox_inches="tight"); plt.close()

# fig2: xA vs actual assists
fig, ax = plt.subplots(figsize=(8.4, 6.2))
big = df[df["xA"] >= 0.5]
ax.scatter(big["xA"], big["assists"], s=60, color=NAVY, alpha=0.65, edgecolor="w")
lim = max(big["xA"].max(), big["assists"].max()) + 0.5
ax.plot([0, lim], [0, lim], ls="--", color=GREY, lw=1, label="アシスト = xA")
for _, r in big.nlargest(10, "xA").iterrows():
    ax.annotate(r["name"], (r["xA"], r["assists"]), fontsize=8, xytext=(4, 2), textcoords="offset points")
ax.set_xlabel("xA（作った決定機の質）"); ax.set_ylabel("実際のアシスト数")
ax.set_title("② 作った vs 決まった：対角線の下＝味方が決め切れず（不運な創出）", fontsize=11.5)
ax.legend(fontsize=9)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig2_xa_vs_ast.png"), dpi=150, bbox_inches="tight"); plt.close()

# fig3: key passes (chance volume)
k = df.nlargest(12, "key_passes").sort_values("key_passes")
fig, ax = plt.subplots(figsize=(8.8, 5.8))
ax.barh(range(len(k)), k["key_passes"], color=ORANGE)
ax.set_yticks(range(len(k))); ax.set_yticklabels([f"{r['name']} ({r['team']})" for _, r in k.iterrows()], fontsize=8.6)
for i, (_, r) in enumerate(k.iterrows()):
    ax.text(r["key_passes"] + 0.2, i, f"{int(r['key_passes'])}", va="center", fontsize=8)
ax.set_xlabel("キーパス数（シュートに繋がったパス）")
ax.set_title("③ チャンス量：キーパス トップ12", fontsize=12.5)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig3_keypass.png"), dpi=150, bbox_inches="tight"); plt.close()

print("top xA:", [(r["name"], r["team"], r["xA"]) for r in res["top_xa"][:6]])
print("top keypass:", [(r["name"], r["key_passes"]) for r in res["top_keypass"][:5]])
print("unlucky creators:", [(r["name"], r["xA"], r["assists"]) for r in res["unlucky"][:5]])
print("Charts + results_xa.json written.")
