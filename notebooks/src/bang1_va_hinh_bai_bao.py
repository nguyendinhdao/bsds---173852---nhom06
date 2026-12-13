"""
bang1_va_hinh_bai_bao.py — Bảng 1 (đặc điểm theo lớp) và 6 hình khổ một cột IEEE cho bài báo.

Chạy sau: tong_hop_ket_qua.py, xay_dung_eicu.py, phan_tich_hai_nguon.py
Đầu ra:  reports/ket_qua/hai_nguon/18_bang1_dac_diem_theo_lop.csv
         reports/hinh/bai_bao/hinh1_quy_trinh_phuong_phap.png … hinh6_duong_cong_hoc.png
Chỉ đọc kết quả đã có trong reports/ket_qua/ (dự đoán ngoài fold, bảng hiệu năng, aOR); Bảng 1 tính từ tập gộp 903 bệnh nhân.
Font: Liberation Serif (tương đương Times New Roman), chữ nhỏ nhất 7 pt ở độ rộng 3.5 in.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import FancyBboxPatch
from scipy import stats
from sklearn.metrics import precision_recall_curve, roc_curve

ROOT = Path(__file__).resolve().parents[2]
R, H = ROOT / "reports" / "ket_qua", ROOT / "reports" / "ket_qua" / "hai_nguon"
FIG = ROOT / "reports" / "hinh" / "bai_bao"; FIG.mkdir(parents=True, exist_ok=True)
NAVY, TEAL, RED, GREY, ORANGE = "#1C2B45", "#157982", "#B7202E", "#5B6577", "#D9822B"
COL = {"P0": "#8A94A6", "M0": NAVY, "M2": TEAL, "M3": RED}
plt.rcParams.update({"font.family": "Liberation Serif", "font.size": 8, "axes.labelsize": 8, "axes.titlesize": 8, "legend.fontsize": 7.5,
                     "xtick.labelsize": 7, "ytick.labelsize": 7, "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False,
                     "xtick.direction": "out", "ytick.direction": "out", "savefig.dpi": 400, "savefig.bbox": "tight", "savefig.pad_inches": 0.1})


def letter(ax, s, dx):
    ax.text(dx, 1.02, s, transform=ax.transAxes, fontsize=9, fontweight="bold", va="bottom")


# ------------------------------------------------------------------ Bảng 1
d = pd.read_csv(H / "01_du_lieu_gop_hai_nguon.csv")
d["age"] = d.age_per10 * 10
V = [("age", "Tuổi (năm)"), ("map_mmhg_median_first24h", "MAP trung vị (mmHg)"), ("heart_rate_bpm_median_first24h", "Nhịp tim trung vị (lần/phút)"),
     ("bun_mg_dl_median_first24h", "BUN (mg/dL)"), ("lactate_mmol_l_median_first24h", "Lactate (mmol/L)"),
     ("map_std_24h", "SD MAP 24h (mmHg)"), ("hr_std_24h", "SD nhịp tim 24h (lần/phút)"), ("map_change_second_vs_first", "ΔMAP 12h sau − 12h đầu (mmHg)")]
fmt = lambda x: (lambda q: f"{q[1]:.1f} [{q[0]:.1f}–{q[2]:.1f}]")(np.nanpercentile(x, [25, 50, 75]))
rows = []
for c, lab in V:
    a, b = d.loc[d.y == 0, c].dropna(), d.loc[d.y == 1, c].dropna()
    rows.append({"bien": c, "ten": lab, "lop0": fmt(a), "lop1": fmt(b), "thieu_pct": round(d[c].isna().mean() * 100, 1), "p": stats.mannwhitneyu(a, b).pvalue})
v0, v1 = d.loc[d.y == 0, "vasopressor_recorded_first24h"], d.loc[d.y == 1, "vasopressor_recorded_first24h"]
rows.insert(5, {"bien": "vasopressor_recorded_first24h", "ten": "Thuốc vận mạch 0–24h, n (%)", "lop0": f"{int(v0.sum())} ({v0.mean()*100:.1f}%)",
                "lop1": f"{int(v1.sum())} ({v1.mean()*100:.1f}%)", "thieu_pct": round(d.vasopressor_recorded_first24h.isna().mean() * 100, 1),
                "p": stats.chi2_contingency(pd.crosstab(d.y, d.vasopressor_recorded_first24h))[1]})
s0, s1 = d.loc[d.y == 0, "sex"] == "M", d.loc[d.y == 1, "sex"] == "M"
rows.insert(1, {"bien": "sex", "ten": "Nam, n (%)", "lop0": f"{int(s0.sum())} ({s0.mean()*100:.1f}%)", "lop1": f"{int(s1.sum())} ({s1.mean()*100:.1f}%)",
                "thieu_pct": round(d.sex.isna().mean() * 100, 1), "p": stats.chi2_contingency(pd.crosstab(d.y, d.sex))[1]})
T = pd.DataFrame(rows); T.insert(0, "n_lop0", int((d.y == 0).sum())); T.insert(1, "n_lop1", int((d.y == 1).sum()))
T.to_csv(H / "18_bang1_dac_diem_theo_lop.csv", index=False, encoding="utf-8-sig")

# ------------------------------------------------------------------ Hình 1: sơ đồ quy trình
fig, ax = plt.subplots(figsize=(3.5, 4.9)); ax.set_xlim(0, 100); ax.set_ylim(0, 140); ax.axis("off")


def box(x, y, w, h, title, body, col):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.6,rounding_size=2", fc=col + "14", ec=col, lw=0.9))
    ax.text(x + w / 2, y + h - 2.6, title, ha="center", va="top", fontsize=8, fontweight="bold", color=col)
    ax.text(x + w / 2, y + h - 8.3, body, ha="center", va="top", fontsize=7, color="#222222", linespacing=1.25)


def arrow(x0, y0, x1, y1):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle="-|>", color=GREY, lw=0.9, mutation_scale=8))


box(2, 118, 46, 20, "MIMIC-IV Demo 2.2", "100 BN · 140 lượt ICU\n1 bệnh viện (Boston)", NAVY)
box(52, 118, 46, 20, "eICU-CRD Demo 2.0.1", "1 841 BN · 2 520 lượt ICU\n186 mã bệnh viện (Hoa Kỳ)", TEAL)
arrow(25, 117, 43, 108.5); arrow(75, 117, 57, 108.5)
box(2, 85, 96, 22, "(1) Xây dựng cohort và nhãn",
    "≥ 18 tuổi, nằm ICU ≥ 24 h, lượt ICU đầu tiên\nloại: SCr đã tăng trước giờ 24; thiếu SCr giờ 24–72\n→ 903 BN (64 + 839), 103 ca lớp 1 (11,4 %)", RED)
arrow(50, 84, 50, 79.5)
box(2, 59, 96, 19.5, "(2) Trích xuất đặc trưng (giờ 0–24)",
    "6 tĩnh: tuổi, MAP, nhịp tim, BUN, lactate, vận mạch\n3 động: SD MAP, SD nhịp tim, ΔMAP (12 h sau − 12 h đầu)", NAVY)
arrow(50, 58, 50, 53.5)
box(2, 33, 96, 19.5, "(3) Mô hình", "P0: chỉ dự đoán tỷ lệ mắc (đối chứng)\nM0–M3: hồi quy logistic L2 · nội suy trung vị / MICE", NAVY)
arrow(50, 32, 50, 27.5)
box(2, 1, 96, 25.5, "(4) Đánh giá và đầu ra",
    "Kiểm định chéo phân tầng lặp · bootstrap KTC 95 %\nKiểm định ngoài eICU ↔ MIMIC · ngưỡng = tỷ lệ mắc\nAUROC, AUPRC, confusion matrix, calibration, Brier\nYếu tố nguy cơ: logistic đa biến, MI m = 20 (aOR)", TEAL)
fig.savefig(FIG / "hinh1_quy_trinh_phuong_phap.png"); plt.close(fig)

# ------------------------------------------------------------------ Hình 2: ROC + PR
av = pd.read_csv(H / "04_eicu_du_doan_trung_binh.csv")
cv = pd.read_csv(H / "06_eicu_hieu_nang_P0_M0_M3.csv").set_index("model")
fig, axs = plt.subplots(1, 2, figsize=(3.5, 1.95))
for k in ["M0", "M2", "M3"]:
    t = av[av.model == k].sort_values("idx"); y, p = t.y.values, t.p.values
    f_, tp_, _ = roc_curve(y, p); pr_, rc_, _ = precision_recall_curve(y, p)
    axs[0].plot(f_, tp_, color=COL[k], lw=1.1, label=f"{k} {cv.loc[k, 'auroc']:.3f}")
    axs[1].step(rc_, pr_, where="post", color=COL[k], lw=1.1, label=f"{k} {cv.loc[k, 'auprc']:.3f}")
prev = y.mean()
axs[0].plot([0, 1], [0, 1], ls=":", color=GREY, lw=.8); axs[1].axhline(prev, ls=":", color=GREY, lw=.8)
axs[0].set_xlabel("1 − Specificity"); axs[0].set_ylabel("Recall"); axs[1].set_xlabel("Recall"); axs[1].set_ylabel("Precision")
for a in axs: a.set_xlim(0, 1); a.set_ylim(0, 1.02); a.set_xticks([0, .5, 1]); a.set_yticks([0, .5, 1])
axs[0].legend(loc="lower right", bbox_to_anchor=(1.08, .04), handlelength=1.0, borderaxespad=0, title="AUROC", title_fontsize=7, labelspacing=.25)
axs[1].legend(loc="upper right", handlelength=1.0, borderaxespad=.1, title="AUPRC", title_fontsize=7, labelspacing=.25)
letter(axs[0], "a", -.32); letter(axs[1], "b", -.32); fig.subplots_adjust(wspace=.45)
fig.savefig(FIG / "hinh2_roc_pr_eicu.png"); plt.close(fig)

# ------------------------------------------------------------------ Hình 3: confusion
cm = pd.read_csv(H / "10_confusion_va_chi_so.csv")
fig, axs = plt.subplots(1, 2, figsize=(3.5, 1.85))
for ax, (tap, ttl) in zip(axs, [("eICU (CV)", "eICU – kiểm định chéo"), ("MIMIC (ngoài)", "MIMIC – kiểm định ngoài")]):
    r = cm[(cm.tap == tap) & (cm.model == "M2") & cm.nguong.str.startswith("Ngưỡng = tỷ lệ")].iloc[0]
    mat, lab = [[r.TP, r.FN], [r.FP, r.TN]], [["TP", "FN"], ["FP", "TN"]]
    fc = [[TEAL, "#F1D3D6"], ["#F1D3D6", "#E3EEF0"]]
    for i in range(2):
        for j in range(2):
            ax.add_patch(plt.Rectangle((j, 1 - i), 1, 1, fc=fc[i][j], ec="white", lw=2))
            c = "white" if (i, j) == (0, 0) else NAVY
            ax.text(j + .5, 1 - i + .56, f"{int(mat[i][j])}", ha="center", va="center", fontsize=8, fontweight="bold", color=c)
            ax.text(j + .5, 1 - i + .25, lab[i][j], ha="center", va="center", fontsize=7, color=c)
    ax.set_xlim(0, 2); ax.set_ylim(0, 2); ax.set_aspect("equal")
    ax.set_xticks([.5, 1.5], ["Đoán 1", "Đoán 0"]); ax.set_yticks([1.5, .5], ["Thật 1", "Thật 0"])
    ax.tick_params(length=0); [s.set_visible(False) for s in ax.spines.values()]
    ax.set_title(ttl, fontsize=7.5, loc="center")
    ax.text(1, -.42, f"Recall {r.recall*100:.0f}% · Precision {r.precision*100:.0f}%", ha="center", fontsize=7)
fig.subplots_adjust(wspace=.5, bottom=.2)
fig.savefig(FIG / "hinh3_confusion_M2.png"); plt.close(fig)

# ------------------------------------------------------------------ Hình 4: calibration + AUROC theo thiết kế
m03 = pd.read_csv(R / "03_hieu_nang_P0_M0_M3.csv").set_index("model")
g08, e09 = pd.read_csv(H / "08_gop_hai_nguon_hieu_nang.csv"), pd.read_csv(H / "09_kiem_dinh_ngoai.csv")
gx = g08[(g08.pham_vi == "Gộp") & (g08.model == "M2")].iloc[0]
e1 = e09[(e09.huong == "eICU → MIMIC") & (e09.model == "M2")].iloc[0]; e2 = e09[(e09.huong == "MIMIC → eICU") & (e09.model == "M2")].iloc[0]
fig, axs = plt.subplots(1, 2, figsize=(3.5, 1.95), gridspec_kw=dict(width_ratios=[1, 1.15]))
for k in ["M0", "M2"]:
    t = av[av.model == k].copy(); t["bin"] = pd.qcut(t.p, 10, labels=False, duplicates="drop")
    b = t.groupby("bin").agg(p=("p", "mean"), o=("y", "mean"))
    axs[0].plot(b.p, b.o, "o-", color=COL[k], lw=1, ms=2.5, label=k)
axs[0].plot([0, .3], [0, .3], ls="--", color=GREY, lw=.8); axs[0].axhline(prev, ls=":", color=RED, lw=.8, label="P0")
axs[0].set_xlim(0, .3); axs[0].set_ylim(0, .3); axs[0].set_xticks([0, .1, .2, .3]); axs[0].set_yticks([0, .1, .2, .3])
axs[0].set_xlabel("Xác suất dự đoán"); axs[0].set_ylabel("Tỷ lệ thực tế"); axs[0].legend(loc="upper left", handlelength=1.2, borderaxespad=.1, labelspacing=.25)
rows = [("MIMIC CV", m03.loc["M2", "auroc"], None, None, GREY), ("eICU CV", cv.loc["M2", "auroc"], cv.loc["M2", "auroc_lo"], cv.loc["M2", "auroc_hi"], TEAL),
        ("Gộp CV", gx.auroc, None, None, NAVY), ("eICU → MIMIC", e1.auroc, e1.auroc_lo, e1.auroc_hi, RED),
        ("MIMIC → eICU", e2.auroc, e2.auroc_lo, e2.auroc_hi, ORANGE)][::-1]
for i, (lab_, v, lo, hi, c) in enumerate(rows):
    axs[1].plot(v, i, "o", color=c, ms=3.5, zorder=3)
    if lo is not None: axs[1].plot([lo, hi], [i, i], color=c, lw=1.1)
axs[1].axvline(.5, ls=":", color=GREY, lw=.8)
axs[1].set_yticks(range(5), [r[0] for r in rows]); axs[1].set_xlim(.4, .85); axs[1].set_xticks([.4, .6, .8]); axs[1].set_xticklabels(["0.4", "0.6", "0.8"])
axs[1].set_xlabel("AUROC của M2"); axs[1].set_ylim(-.6, 4.6)
letter(axs[0], "a", -.36); letter(axs[1], "b", -.78); fig.subplots_adjust(wspace=.95)
fig.savefig(FIG / "hinh4_calibration_va_auroc_thiet_ke.png"); plt.close(fig)

# ------------------------------------------------------------------ Hình 5: forest aOR
mv = pd.read_csv(H / "15_yeu_to_nguy_co_da_bien_gop_MI20.csv", encoding="utf-8-sig")
F = mv[mv.bien != "const"].iloc[::-1].reset_index(drop=True)
short = {"age_per10": "Tuổi (/10 năm)", "map_mmhg_median_first24h": "MAP (/10 mmHg)", "heart_rate_bpm_median_first24h": "Nhịp tim (/10 l/ph)",
         "bun_mg_dl_median_first24h": "BUN (/10 mg/dL)", "lactate_mmol_l_median_first24h": "Lactate (/1 mmol/L)", "vasopressor_recorded_first24h": "Vận mạch (có)",
         "map_std_24h": "SD MAP (/5 mmHg)", "hr_std_24h": "SD nhịp tim (/5 l/ph)", "map_change_second_vs_first": "ΔMAP (/10 mmHg)", "nguon_eICU": "Nguồn eICU"}
fig, ax = plt.subplots(figsize=(3.15, 2.5))
for i, r in F.iterrows():
    c = RED if (r.lo > 1 or r.hi < 1) else NAVY
    ax.plot([r.lo, r.hi], [i, i], color=c, lw=1.1); ax.plot(r.OR, i, "o", color=c, ms=3)
ax.axvline(1, ls="--", color=GREY, lw=.8); ax.set_xscale("log")
ax.set_xticks([.25, .5, 1, 2], ["0.25", "0.5", "1", "2"]); ax.minorticks_off(); ax.set_xlim(.2, 3)
ax.set_yticks(range(len(F)), [short[b] for b in F.bien]); ax.set_xlabel("aOR (thang log)"); ax.set_ylim(-.6, len(F) - .4)
fig.savefig(FIG / "hinh5_forest_aOR.png"); plt.close(fig)

# ------------------------------------------------------------------ Hình 6: đường cong học
lc = pd.read_csv(H / "14_duong_cong_hoc_tom_tat.csv"); ns = sorted(lc.n_train.unique())
fig, ax = plt.subplots(figsize=(3.5, 2.1))
for k in ["M0", "M2"]:
    t = lc[lc.model == k].sort_values("n_train")
    ax.plot(t.n_train, t.auroc, "o-", color=COL[k], lw=1.1, ms=3, label=k)
    if k == "M2": ax.fill_between(t.n_train, t.auroc_lo, t.auroc_hi, color=TEAL, alpha=.12, lw=0, label="M2: 10–90 %")
ax.axhline(.5, ls=":", color=GREY, lw=.8); ax.set_xscale("log")
ax.set_xticks(ns, [str(int(v)) for v in ns]); ax.minorticks_off()
ax.set_ylim(.4, .75); ax.set_xlabel("Số BN eICU dùng để huấn luyện"); ax.set_ylabel("AUROC")
ax.legend(loc="lower right", handlelength=1.2, borderaxespad=.1, labelspacing=.25, ncol=3)
fig.savefig(FIG / "hinh6_duong_cong_hoc.png"); plt.close(fig)
print("Đã ghi Bảng 1 và 6 hình vào", FIG.relative_to(ROOT))
