"""
phan_tich_bo_sung.py — Bốn phân tích bổ sung theo sổ tay học phần (giai đoạn cuối, sau phan_tich_hai_nguon.py).

Chạy:  python notebooks/src/phan_tich_bo_sung.py [--phan khuyet gia_dinh co_mau cong_bang]   (mặc định: cả bốn)
Đầu vào: reports/ket_qua/hai_nguon/01_du_lieu_gop_hai_nguon.csv, 04_eicu_du_doan_trung_binh.csv, 08_gop_hai_nguon_hieu_nang.csv,
         data/raw/eicu_demo_2.0.1/patient.csv.gz (dân tộc)
Đầu ra:  reports/ket_qua/bo_sung/01–10 *.csv, so_lieu_bo_sung.json; reports/hinh/h26, h27; 

  A. Dữ liệu khuyết (docs/02): tỷ lệ khuyết theo biến × nguồn × lớp; kiểm định MCAR của Little (EM tự cài);
     chỉ báo khuyết có liên quan kết cục / nguồn / biến quan sát được không (bằng chứng MAR so với MCAR).
  B. Giả định hồi quy logistic đa biến (docs/05): Box–Tidwell (tuyến tính logit), VIF, Cook's distance + fit lại
     khi bỏ điểm ảnh hưởng, Hosmer–Lemeshow. Cùng mô hình như bảng aOR: 9 biến + nguồn, MI m = 20, quy tắc Rubin.
  C. Cỡ mẫu và lực (docs/05): tiêu chí Riley 2020 (BMJ 368:m441) cho mô hình dự báo nhị phân;
     OR nhỏ nhất phát hiện được (xấp xỉ Hsieh 1998), α = 0,05, lực 0,80, có hiệu chỉnh VIF.
  D. Công bằng theo phân nhóm (docs/07): AUROC, Recall, FPR, Precision, O/E theo giới, nhóm tuổi, dân tộc (eICU, dự đoán
     ngoài fold của M2) và theo nguồn (CV gộp); KTC 95% bootstrap 1.000 lần.
"""
import argparse, json, warnings
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy.stats import chi2, fisher_exact, norm
from sklearn.experimental import enable_iterative_imputer  # noqa: F401
from sklearn.impute import IterativeImputer, SimpleImputer
from sklearn.linear_model import BayesianRidge, LogisticRegression
from sklearn.metrics import brier_score_loss, roc_auc_score
from sklearn.model_selection import RepeatedStratifiedKFold
from sklearn.preprocessing import StandardScaler
from statsmodels.stats.outliers_influence import variance_inflation_factor

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[2]
HN = ROOT / "reports" / "ket_qua" / "hai_nguon"
OUT = ROOT / "reports" / "ket_qua" / "bo_sung"; OUT.mkdir(parents=True, exist_ok=True)
FIG = ROOT / "reports" / "hinh"
SEED, C, B_BOOT, M_IMP = 20261121, 0.25, 1000, 20
BASE = ["age_per10", "map_mmhg_median_first24h", "heart_rate_bpm_median_first24h", "bun_mg_dl_median_first24h",
        "lactate_mmol_l_median_first24h", "vasopressor_recorded_first24h"]
DYN = ["map_std_24h", "hr_std_24h", "map_change_second_vs_first"]
FEAT = BASE + DYN
TEN = {"age_per10": "Tuổi", "map_mmhg_median_first24h": "MAP", "heart_rate_bpm_median_first24h": "Nhịp tim",
       "bun_mg_dl_median_first24h": "BUN", "lactate_mmol_l_median_first24h": "Lactate",
       "vasopressor_recorded_first24h": "Thuốc vận mạch", "map_std_24h": "SD MAP", "hr_std_24h": "SD nhịp tim",
       "map_change_second_vs_first": "ΔMAP", "nguon_eICU": "Nguồn eICU"}
UNIT = {"age_per10": (1, "mỗi 10 năm"), "map_mmhg_median_first24h": (10, "mỗi 10 mmHg"),
        "heart_rate_bpm_median_first24h": (10, "mỗi 10 lần/phút"), "bun_mg_dl_median_first24h": (10, "mỗi 10 mg/dL"),
        "lactate_mmol_l_median_first24h": (1, "mỗi 1 mmol/L"), "vasopressor_recorded_first24h": (1, "có so với không"),
        "map_std_24h": (5, "mỗi 5 mmHg"), "hr_std_24h": (5, "mỗi 5 lần/phút"), "map_change_second_vs_first": (10, "mỗi 10 mmHg"),
        "nguon_eICU": (1, "eICU so với MIMIC")}
J = {}
log = lambda *a: print(*a, flush=True)

ap = argparse.ArgumentParser(); ap.add_argument("--phan", nargs="+", default=["khuyet", "gia_dinh", "co_mau", "cong_bang"],
                                                 choices=["khuyet", "gia_dinh", "co_mau", "cong_bang"])
PHAN = set(ap.parse_args().phan)
JF = OUT / "so_lieu_bo_sung.json"
if JF.exists() and PHAN != {"khuyet", "gia_dinh", "co_mau", "cong_bang"}:
    J = json.load(open(JF, encoding="utf-8"))  # chạy từng phần: giữ số liệu của các phần khác
pool = pd.read_csv(HN / "01_du_lieu_gop_hai_nguon.csv", dtype={"subject_id": str})
n_all, ev_all = len(pool), int(pool.y.sum())
log(f"Tập gộp: n = {n_all}, sự kiện = {ev_all}")

# =========================================================== HÌNH
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 12, "axes.spines.top": False, "axes.spines.right": False,
                     "savefig.bbox": "tight", "legend.frameon": False})
NAVY, RED, GREY = "#1F3864", "#C0392B", "#9AA5B1"


if "khuyet" in PHAN:
    # =========================================================== A. DỮ LIỆU KHUYẾT
    log("A. dữ liệu khuyết ...")
    rows = []
    for c in FEAT:
        r = {"bien": c, "ten": TEN[c], "khuyet_gop_n": int(pool[c].isna().sum()), "khuyet_gop_pct": 100 * pool[c].isna().mean()}
        for src, g in pool.groupby("nguon"):
            r[f"khuyet_{src}_pct"] = 100 * g[c].isna().mean()
            for yy in (0, 1):
                r[f"khuyet_{src}_y{yy}_pct"] = 100 * g[g.y == yy][c].isna().mean()
        rows.append(r)
    miss = pd.DataFrame(rows); miss.to_csv(OUT / "01_ty_le_khuyet_theo_nguon_lop.csv", index=False, encoding="utf-8-sig")
    log(miss[["ten", "khuyet_gop_pct", "khuyet_MIMIC_pct", "khuyet_eICU_pct"]].round(1).to_string(index=False))
    J["khuyet"] = miss.set_index("bien").to_dict(orient="index")


    def em_mvn(X, max_iter=500, tol=1e-8):
        """Ước lượng trung bình và hiệp phương sai MVN khi có dữ liệu khuyết (thuật toán EM)."""
        n, p = X.shape
        mu = np.nanmean(X, 0); S = np.diag(np.nanvar(X, 0))
        M = np.isnan(X)
        for _ in range(max_iter):
            sx = np.zeros(p); sxx = np.zeros((p, p))
            for i in range(n):
                o, m = ~M[i], M[i]; x = X[i].copy(); Ci = np.zeros((p, p))
                if m.any():
                    Soo_inv = np.linalg.inv(S[np.ix_(o, o)]); Smo = S[np.ix_(m, o)]
                    x[m] = mu[m] + Smo @ Soo_inv @ (X[i, o] - mu[o])
                    Ci[np.ix_(m, m)] = S[np.ix_(m, m)] - Smo @ Soo_inv @ Smo.T
                sx += x; sxx += np.outer(x, x) + Ci
            mu_n = sx / n; S_n = sxx / n - np.outer(mu_n, mu_n)
            done = np.max(np.abs(mu_n - mu)) < tol and np.max(np.abs(S_n - S)) < tol
            mu, S = mu_n, S_n
            if done: break
        return mu, S


    def little_mcar(df):
        """Kiểm định MCAR của Little (1988). Biến được chuẩn hoá trước (thống kê bất biến với phép biến đổi affine)."""
        X = df.astype(float).to_numpy()
        X = (X - np.nanmean(X, 0)) / np.nanstd(X, 0)
        mu, S = em_mvn(X)
        M = np.isnan(X); pats = pd.Series([tuple(r) for r in M])
        d2, df_ = 0.0, 0
        for pat, idx in pats.groupby(pats).groups.items():
            o = ~np.array(pat)
            if not o.any(): continue
            xb = X[np.ix_(list(idx), o)].mean(0) - mu[o]
            d2 += len(idx) * xb @ np.linalg.inv(S[np.ix_(o, o)]) @ xb
            df_ += int(o.sum())
        df_ -= X.shape[1]
        return {"d2": float(d2), "df": int(df_), "p": float(chi2.sf(d2, df_)), "so_kieu_khuyet": int(pats.nunique()), "n": len(X)}


    mc = []
    for scope, g in [("Gộp", pool), ("eICU", pool[pool.nguon == "eICU"]), ("MIMIC", pool[pool.nguon == "MIMIC"])]:
        for label, cols in [("9 biến đầu vào", FEAT), ("9 biến + kết cục y", FEAT + ["y"])]:
            cols_use = [c for c in cols if g[c].std() > 0]
            r = little_mcar(g[cols_use]); mc.append({"pham_vi": scope, "bien_dua_vao": label, **r})
    mc = pd.DataFrame(mc); mc.to_csv(OUT / "02_kiem_dinh_little_mcar.csv", index=False, encoding="utf-8-sig")
    log(mc.round(4).to_string(index=False))
    J["little_mcar"] = mc.to_dict(orient="records")

    # chỉ báo khuyết: liên quan nguồn, kết cục, và các biến quan sát đầy đủ
    full_obs = [c for c in ["age_per10", "map_mmhg_median_first24h", "heart_rate_bpm_median_first24h", "vasopressor_recorded_first24h"]
                if pool[c].notna().all()]
    ri = []
    for c in FEAT:
        R = pool[c].isna().astype(int)
        if R.sum() < 10: continue
        r = {"bien": c, "ten": TEN[c], "so_khuyet": int(R.sum())}
        # (1) khuyết theo nguồn
        tab = pd.crosstab(R, pool.nguon)
        r["pct_khuyet_MIMIC"], r["pct_khuyet_eICU"] = 100 * tab.loc[1, "MIMIC"] / tab["MIMIC"].sum(), 100 * tab.loc[1, "eICU"] / tab["eICU"].sum()
        # (2) kết cục theo trạng thái khuyết: tỷ lệ y, Fisher; OR hiệu chỉnh nguồn chỉ khi nhóm khuyết có sự kiện
        yk, yc = pool.y[R == 1], pool.y[R == 0]
        r["su_kien_o_nhom_khuyet"], r["ty_le_y_khuyet"], r["ty_le_y_co_do"] = int(yk.sum()), yk.mean(), yc.mean()
        r["p_fisher_y_theo_khuyet"] = fisher_exact(pd.crosstab(R, pool.y).to_numpy())[1]
        if yk.sum() > 0:
            Xr = sm.add_constant(pd.DataFrame({"R": R, "eicu": (pool.nguon == "eICU").astype(int)}))
            f = sm.Logit(pool.y.astype(int), Xr).fit(disp=0)
            r["OR_y_theo_khuyet_hc_nguon"], r["OR_lo"], r["OR_hi"], r["p_OR"] = (np.exp(f.params["R"]), *np.exp(f.conf_int().loc["R"]), f.pvalues["R"])
        r["p_fisher_khuyet_theo_nguon"] = fisher_exact(tab.to_numpy())[1]
        # (3) trong eICU: R ~ các biến quan sát đầy đủ (kiểm định tỷ số hợp lý so với mô hình chỉ có hệ số chặn).
        #     Làm riêng eICU vì ở MIMIC hầu hết biến không khuyết (gộp sẽ tách hoàn toàn theo nguồn).
        ge = pool[pool.nguon == "eICU"]; Re = ge[c].isna().astype(int)
        f1 = sm.Logit(Re, sm.add_constant(ge[full_obs].astype(float))).fit(disp=0)
        lr = 2 * (f1.llf - f1.llnull)
        r["LR_eICU_khuyet_theo_bien_quan_sat"], r["df_LR"], r["p_eICU_khuyet_theo_bien_quan_sat"] = lr, len(full_obs), chi2.sf(lr, len(full_obs))
        ri.append(r)
    ri = pd.DataFrame(ri); ri.to_csv(OUT / "03_chi_bao_khuyet_va_ket_cuc.csv", index=False, encoding="utf-8-sig")
    log(ri[["ten", "so_khuyet", "pct_khuyet_MIMIC", "pct_khuyet_eICU", "su_kien_o_nhom_khuyet", "p_fisher_y_theo_khuyet", "OR_y_theo_khuyet_hc_nguon", "p_OR", "p_fisher_khuyet_theo_nguon", "p_eICU_khuyet_theo_bien_quan_sat"]].round(3).to_string(index=False))
    J["chi_bao_khuyet"] = ri.set_index("bien").to_dict(orient="index"); J["bien_quan_sat_day_du"] = full_obs

    # h26: tỷ lệ khuyết theo biến × nguồn × lớp
    mm = miss[miss.khuyet_gop_n > 0].sort_values("khuyet_gop_pct")
    fig, axs = plt.subplots(1, 2, figsize=(11, 0.55 * len(mm) + 1.8), dpi=200, sharey=True)
    yy = np.arange(len(mm)); h = 0.38
    for ax, src in zip(axs, ["MIMIC", "eICU"]):
        n0, n1 = int(((pool.nguon == src) & (pool.y == 0)).sum()), int(((pool.nguon == src) & (pool.y == 1)).sum())
        ax.barh(yy + h / 2, mm[f"khuyet_{src}_y1_pct"], h, color=RED, label=f"Lớp 1 (n = {n1})")
        ax.barh(yy - h / 2, mm[f"khuyet_{src}_y0_pct"], h, color=GREY, label=f"Lớp 0 (n = {n0})")
        for yi, v0, v1 in zip(yy, mm[f"khuyet_{src}_y0_pct"], mm[f"khuyet_{src}_y1_pct"]):
            ax.text(v0 + 1, yi - h / 2, f"{v0:.0f}%", va="center", fontsize=9); ax.text(v1 + 1, yi + h / 2, f"{v1:.0f}%", va="center", fontsize=9)
        ax.set_title(src, loc="left"); ax.set_xlim(0, 110); ax.set_xlabel("Tỷ lệ khuyết (%)")
        ax.legend(loc="lower right", fontsize=10)
    axs[0].set_yticks(yy, mm.ten)
    fig.tight_layout(); fig.savefig(FIG / "h26_khuyet_theo_nguon_lop.png"); plt.close(fig)


# =========================================================== B. GIẢ ĐỊNH LOGISTIC
X0 = pool[FEAT].astype(float).copy(); X0["nguon_eICU"] = (pool.nguon == "eICU").astype(float)
COLS = list(X0.columns); Xy = X0.assign(y=pool.y.astype(float)); yv = pool.y.astype(int).to_numpy()
IMPS = []
if PHAN & {"gia_dinh", "co_mau"}:
    for k in range(M_IMP):  # cùng cấu hình nội suy với bảng aOR (phan_tich_hai_nguon.py, mi_logit)
        imp = IterativeImputer(estimator=BayesianRidge(), max_iter=10, sample_posterior=True, random_state=SEED + k)
        IMPS.append(pd.DataFrame(imp.fit_transform(Xy), columns=Xy.columns)[COLS])


def design(Z):
    D = Z.copy()
    for c in COLS: D[c] = D[c] / UNIT[c][0]
    return sm.add_constant(D)


def rubin(est, var):
    est, var = np.asarray(est), np.asarray(var); m = len(est)
    q = est.mean(0); T = var.mean(0) + (1 + 1 / m) * est.var(0, ddof=1); se = np.sqrt(T)
    return q, se, 2 * norm.sf(np.abs(q / se))


if "gia_dinh" in PHAN:
    log("B. giả định logistic (MI m = 20) ...")
    # B1. Box–Tidwell: thêm x·ln(x) cho từng biến liên tục (x dịch về dương nếu cần), gộp bằng Rubin
    CONT = [c for c in FEAT if c != "vasopressor_recorded_first24h"]
    bt = []
    for c in CONT:
        est, var = [], []
        for Z in IMPS:
            D = design(Z); x = Z[c].to_numpy()
            xs = x - x.min() + 1 if x.min() <= 0 else x
            D["bt"] = xs * np.log(xs)
            f = sm.Logit(yv, D).fit(disp=0, maxiter=200); est.append(f.params["bt"]); var.append(f.bse["bt"] ** 2)
        q, se, p = rubin(est, var)
        bt.append({"bien": c, "ten": TEN[c], "beta_xlnx": float(q), "se": float(se), "p": float(p),
                   "dich_ve_duong": bool(pool[c].min() <= 0 or c == "map_change_second_vs_first")})
    bt = pd.DataFrame(bt); bt["p_Holm"] = np.minimum(1, np.maximum.accumulate((len(bt) - np.arange(len(bt))) * bt.p.sort_values().to_numpy()))[np.argsort(np.argsort(bt.p.to_numpy()))]
    bt.to_csv(OUT / "04_box_tidwell.csv", index=False, encoding="utf-8-sig")
    log(bt[["ten", "beta_xlnx", "p", "p_Holm"]].round(4).to_string(index=False))

    # B2. VIF (trung bình qua 20 bộ nội suy)
    vifs = []
    for Z in IMPS:
        D = design(Z).to_numpy(); vifs.append([variance_inflation_factor(D, j) for j in range(1, D.shape[1])])
    vif = pd.DataFrame({"bien": COLS, "ten": [TEN[c] for c in COLS], "VIF_trung_binh": np.mean(vifs, 0), "VIF_max_qua_20_bo": np.max(vifs, 0)})
    vif.to_csv(OUT / "05_vif.csv", index=False, encoding="utf-8-sig")
    log(vif.round(2).to_string(index=False))

    # B3. Cook's distance (bộ nội suy 1) và fit lại MI khi bỏ 1% điểm ảnh hưởng nhất; B4. Hosmer–Lemeshow mỗi bộ


    def hosmer_lemeshow(y, p, g=10):
        q = pd.qcut(p, g, labels=False, duplicates="drop"); d = pd.DataFrame({"y": y, "p": p, "g": q}).groupby("g")
        o, e, nn = d.y.sum(), d.p.sum(), d.size()
        stat = float((((o - e) ** 2) / (e * (1 - e / nn))).sum()); df_ = int(len(nn) - 2)
        return stat, df_, float(chi2.sf(stat, df_))


    g0 = sm.GLM(yv, design(IMPS[0]), family=sm.families.Binomial()).fit()
    cook = g0.get_influence().cooks_distance[0]
    # Ngưỡng 4/n đánh dấu gần hết sự kiện khi kết cục hiếm (sự kiện vốn có đòn bẩy cao), nên chỉ báo số lượng;
    # phân tích độ nhạy bỏ 1% điểm ảnh hưởng nhất (9 điểm) và đếm điểm vượt ngưỡng cổ điển D > 0,5.
    thr_cook = 4 / n_all; n_4n = int((cook > thr_cook).sum()); ev_4n = int(yv[cook > thr_cook].sum())
    n_05 = int((cook > 0.5).sum()); K_DROP = int(round(0.01 * n_all)); infl = np.argsort(-cook)[:K_DROP]
    top = pool.iloc[np.argsort(-cook)[:10]][["nguon", "subject_id", "y"] + FEAT].assign(cook=np.sort(cook)[::-1][:10])
    top.to_csv(OUT / "06_diem_anh_huong_top10.csv", index=False, encoding="utf-8-sig")
    hl = [hosmer_lemeshow(yv, sm.Logit(yv, design(Z)).fit(disp=0).predict()) for Z in IMPS]


    def mi_or(Zs, keep):
        est, var = [], []
        for Z in Zs:
            f = sm.Logit(yv[keep], design(Z).iloc[keep]).fit(disp=0); est.append(f.params.values); var.append(f.bse.values ** 2)
        q, se, p = rubin(est, var)
        return pd.DataFrame({"bien": ["const"] + COLS, "OR": np.exp(q), "lo": np.exp(q - 1.96 * se), "hi": np.exp(q + 1.96 * se), "p": p})


    all_idx = np.arange(n_all); keep = np.setdiff1d(all_idx, infl)
    o_full, o_red = mi_or(IMPS, all_idx), mi_or(IMPS, keep)
    sens = o_full.merge(o_red, on="bien", suffixes=("_day_du", "_bo_anh_huong"))
    sens = sens[sens.bien != "const"]; sens.insert(1, "ten", [TEN[c] for c in sens.bien])
    sens.to_csv(OUT / "07_OR_khi_bo_diem_anh_huong.csv", index=False, encoding="utf-8-sig")
    log(f"Cook > 4/n: {n_4n} điểm ({ev_4n} sự kiện); > 0,5: {n_05}; bỏ {K_DROP} điểm lớn nhất ({int(yv[infl].sum())} sự kiện); HL p trung vị = {np.median([h[2] for h in hl]):.3f}")
    log(sens[["ten", "OR_day_du", "lo_day_du", "hi_day_du", "p_day_du", "OR_bo_anh_huong", "lo_bo_anh_huong", "hi_bo_anh_huong", "p_bo_anh_huong"]].round(3).to_string(index=False))
    J["gia_dinh"] = {
        "box_tidwell": bt.set_index("bien").to_dict(orient="index"), "vif": vif.set_index("bien").to_dict(orient="index"),
        "cook": {"nguong_4_n": thr_cook, "so_diem_vuot_4_n": n_4n, "su_kien_vuot_4_n": ev_4n, "so_diem_vuot_0.5": n_05,
                 "so_diem_bo": K_DROP, "su_kien_trong_diem_bo": int(yv[infl].sum()), "cook_max": float(cook.max())},
        "hosmer_lemeshow": {"chi2_trung_vi": float(np.median([h[0] for h in hl])), "df": hl[0][1], "p_trung_vi": float(np.median([h[2] for h in hl])),
                            "p_min": float(min(h[2] for h in hl)), "p_max": float(max(h[2] for h in hl))},
        "or_bo_anh_huong": sens.set_index("bien").to_dict(orient="index")}


if "co_mau" in PHAN:
    # =========================================================== C. CỠ MẪU VÀ LỰC
    log("C. cỡ mẫu ...")
    za, zb = norm.ppf(0.975), norm.ppf(0.80)


    def riley(P, phi, r2cs, S=0.9, delta=0.05, moe=0.05):
        lnLnull = phi * np.log(phi) + (1 - phi) * np.log(1 - phi)
        maxr2 = 1 - np.exp(2 * lnLnull)
        n1 = P / ((S - 1) * np.log(1 - r2cs / S))
        S2 = r2cs / (r2cs + delta * maxr2)
        n2 = P / ((S2 - 1) * np.log(1 - r2cs - delta * maxr2))
        n3 = (1.96 / moe) ** 2 * phi * (1 - phi)
        nreq = int(np.ceil(max(n1, n2, n3)))
        return {"P_tham_so": P, "phi": phi, "max_R2cs": maxr2, "R2cs_du_kien": r2cs, "R2_Nagelkerke_du_kien": r2cs / maxr2,
                "n_tieu_chi_1_shrinkage_0.9": int(np.ceil(n1)), "n_tieu_chi_2_optimism_0.05": int(np.ceil(n2)),
                "n_tieu_chi_3_intercept_0.05": int(np.ceil(n3)), "n_can": nreq, "su_kien_can": int(np.ceil(nreq * phi)),
                "EPP_can": nreq * phi / P}


    phi = ev_all / n_all
    maxr2_all = 1 - (phi ** phi * (1 - phi) ** (1 - phi)) ** 2
    # R²CS quan sát (biểu kiến, trung bình qua 20 bộ nội suy) của mô hình 9 biến
    lnull = sm.Logit(yv, np.ones((n_all, 1))).fit(disp=0).llf
    r2obs = float(np.mean([1 - np.exp(2 / n_all * (lnull - sm.Logit(yv, design(Z).drop(columns="nguon_eICU")).fit(disp=0).llf)) for Z in IMPS]))
    rl = []
    for lab, r2 in [("Khuyến nghị Riley: R²Nagelkerke = 0,15", 0.15 * maxr2_all), ("R²CS biểu kiến của mô hình 9 biến trên dữ liệu", r2obs)]:
        rl.append({"kich_ban": lab, **riley(9, phi, r2), "n_hien_co": n_all, "su_kien_hien_co": ev_all, "du_co_mau": n_all >= riley(9, phi, r2)["n_can"]})
    rl = pd.DataFrame(rl); rl.to_csv(OUT / "08_co_mau_riley_2020.csv", index=False, encoding="utf-8-sig")
    log(rl[["kich_ban", "R2cs_du_kien", "n_tieu_chi_1_shrinkage_0.9", "n_tieu_chi_2_optimism_0.05", "n_tieu_chi_3_intercept_0.05", "n_can", "su_kien_can"]].round(4).to_string(index=False))

    vif_map = dict(zip(*pd.read_csv(OUT / "05_vif.csv")[["bien", "VIF_trung_binh"]].to_numpy().T))
    det = []
    for scope, g in [("MIMIC", pool[pool.nguon == "MIMIC"]), ("eICU", pool[pool.nguon == "eICU"]), ("Gộp", pool)]:
        n, ph = len(g), g.y.mean()
        for c in FEAT:
            sd = g[c].std() / UNIT[c][0]; nobs = int(g[c].notna().sum())
            b = (za + zb) * np.sqrt(vif_map[c]) / (np.sqrt(n * ph * (1 - ph)) * sd)
            det.append({"pham_vi": scope, "n": n, "su_kien": int(g.y.sum()), "bien": c, "ten": TEN[c], "don_vi": UNIT[c][1],
                        "n_quan_sat_bien": nobs, "VIF": vif_map[c], "OR_nho_nhat_phat_hien_duoc": float(np.exp(b)),
                        "OR_nho_nhat_chieu_giam": float(np.exp(-b))})
    det = pd.DataFrame(det); det.to_csv(OUT / "09_OR_phat_hien_duoc_alpha005_luc080.csv", index=False, encoding="utf-8-sig")
    log(det[det.bien.isin(["age_per10", "map_change_second_vs_first", "vasopressor_recorded_first24h"])][["pham_vi", "ten", "don_vi", "OR_nho_nhat_phat_hien_duoc", "OR_nho_nhat_chieu_giam"]].round(2).to_string(index=False))
    J["co_mau"] = {"riley": rl.to_dict(orient="records"), "R2cs_bieu_kien": r2obs, "max_R2cs": maxr2_all, "phi": phi,
                   "OR_phat_hien": {f"{r.pham_vi}|{r.bien}": {"OR": r.OR_nho_nhat_phat_hien_duoc, "OR_giam": r.OR_nho_nhat_chieu_giam} for r in det.itertuples()}}


if "cong_bang" in PHAN:
    # =========================================================== D. CÔNG BẰNG
    log("D. công bằng theo phân nhóm ...")
    E = pool[pool.nguon == "eICU"].reset_index(drop=True)
    avE = pd.read_csv(HN / "04_eicu_du_doan_trung_binh.csv")
    m2 = avE[avE.model == "M2"].sort_values("idx").reset_index(drop=True)
    assert (m2.idx.to_numpy() == np.arange(len(E))).all() and (m2.y.to_numpy() == E.y.to_numpy()).all(), "idx không khớp thứ tự eICU"
    E["p"], E["thr"] = m2.p.to_numpy(), m2.thr.to_numpy()
    pat = pd.read_csv(ROOT / "data" / "raw" / "eicu_demo_2.0.1" / "patient.csv.gz", usecols=["patientunitstayid", "ethnicity"])
    E = E.merge(pat.rename(columns={"patientunitstayid": "stay_id"}), on="stay_id", how="left")
    E["dan_toc"] = E.ethnicity.map({"Caucasian": "Da trắng", "African American": "Người Mỹ gốc Phi"}).fillna("Khác/không rõ")
    yhat = (E.p >= E.thr).astype(int)
    tp_all = int(((yhat == 1) & (E.y == 1)).sum())
    assert tp_all == 55, f"TP eICU M2 = {tp_all}, khác báo cáo (55)"

    # CV gộp, M2: tái lập đúng thiết kế phan_tich_hai_nguon.py (mục 3) để có dự đoán theo bệnh nhân
    G = pool.reset_index(drop=True)
    sk = G.y.astype(str) + G.nguon.astype(str)
    acc_p, acc_t, cnt = np.zeros(len(G)), np.zeros(len(G)), np.zeros(len(G))
    for tr, te in RepeatedStratifiedKFold(n_splits=5, n_repeats=10, random_state=SEED).split(G, sk):
        xt = G.iloc[tr][FEAT].astype(float).to_numpy(); xv = G.iloc[te][FEAT].astype(float).to_numpy()
        imp = SimpleImputer(strategy="median", keep_empty_features=True); a = imp.fit_transform(xt); b = imp.transform(xv)
        neg = [j for j, c in enumerate(FEAT) if c != "map_change_second_vs_first"]
        a[:, neg] = np.maximum(a[:, neg], 0); b[:, neg] = np.maximum(b[:, neg], 0)
        sc = StandardScaler().fit(a)
        lr = LogisticRegression(C=C, solver="lbfgs", max_iter=2000).fit(sc.transform(a), G.iloc[tr].y.to_numpy(int))
        acc_p[te] += lr.predict_proba(sc.transform(b))[:, 1]; acc_t[te] += G.iloc[tr].y.mean(); cnt[te] += 1
    G["p"], G["thr"] = acc_p / cnt, acc_t / cnt
    ref = pd.read_csv(HN / "08_gop_hai_nguon_hieu_nang.csv").query("pham_vi == 'Gộp' and model == 'M2'").auroc.iloc[0]
    assert abs(roc_auc_score(G.y, G.p) - ref) < 1e-9, "CV gộp không tái lập được AUROC đã báo cáo"
    log(f"  CV gộp M2 tái lập: AUROC = {roc_auc_score(G.y, G.p):.4f} (báo cáo {ref:.4f})")


    def grp_metrics(d):
        y, p, h = d.y.to_numpy(int), d.p.to_numpy(), (d.p >= d.thr).to_numpy().astype(int)
        tp, fn = int(((h == 1) & (y == 1)).sum()), int(((h == 0) & (y == 1)).sum())
        fp, tn = int(((h == 1) & (y == 0)).sum()), int(((h == 0) & (y == 0)).sum())
        return {"n": len(y), "su_kien": int(y.sum()), "ty_le_mac": y.mean(),
                "auroc": roc_auc_score(y, p) if 0 < y.sum() < len(y) else np.nan,
                "recall": tp / (tp + fn) if tp + fn else np.nan, "fpr": fp / (fp + tn) if fp + tn else np.nan,
                "precision": tp / (tp + fp) if tp + fp else np.nan, "du_doan_tb": p.mean(),
                "O_tren_E": y.mean() / p.mean(), "brier": brier_score_loss(y, p)}


    def fair_table(D, groupers, scope, rng):
        out = []
        for gname, col in groupers:
            levels = [l for l in D[col].dropna().unique()]
            for lev in sorted(levels, key=str):
                d = D[D[col] == lev]
                r = {"tap": scope, "phan_nhom": gname, "muc": lev, **grp_metrics(d)}
                bs = []
                for _ in range(B_BOOT):
                    i = rng.integers(0, len(d), len(d)); bs.append(grp_metrics(d.iloc[i]))
                bs = pd.DataFrame(bs)
                for k in ["auroc", "recall", "fpr", "precision", "O_tren_E"]:
                    r[f"{k}_lo"], r[f"{k}_hi"] = bs[k].quantile([.025, .975])
                out.append(r)
            # chênh lệch AUROC giữa 2 mức (hoặc mức đầu so với phần còn lại), bootstrap ghép theo nhóm
            lv = sorted(levels, key=str)
            if len(lv) >= 2:
                a, b = D[D[col] == lv[0]], D[D[col] != lv[0]]
                diffs = []
                for _ in range(B_BOOT):
                    ia, ib = rng.integers(0, len(a), len(a)), rng.integers(0, len(b), len(b))
                    ya, yb = a.y.to_numpy()[ia], b.y.to_numpy()[ib]
                    if 0 < ya.sum() < len(ya) and 0 < yb.sum() < len(yb):
                        diffs.append(roc_auc_score(ya, a.p.to_numpy()[ia]) - roc_auc_score(yb, b.p.to_numpy()[ib]))
                out.append({"tap": scope, "phan_nhom": gname, "muc": f"Chênh AUROC: {lv[0]} − còn lại",
                            "auroc": roc_auc_score(a.y, a.p) - roc_auc_score(b.y, b.p),
                            "auroc_lo": np.quantile(diffs, .025), "auroc_hi": np.quantile(diffs, .975)})
        return out


    rng = np.random.default_rng(SEED)
    for D in (E, G):
        D["nhom_tuoi"] = np.where(D.age_per10 * 10 >= 65, "≥65", "<65")
        D["gioi"] = D.sex.map({"F": "Nữ", "M": "Nam", "Female": "Nữ", "Male": "Nam"})
    fair = pd.DataFrame(fair_table(E, [("Giới", "gioi"), ("Nhóm tuổi", "nhom_tuoi"), ("Dân tộc", "dan_toc")], "eICU, CV 5×10, M2", rng)
                        + fair_table(G, [("Nguồn", "nguon")], "Gộp, CV 5×10, M2", rng))
    fair.to_csv(OUT / "10_cong_bang_phan_nhom.csv", index=False, encoding="utf-8-sig")
    log(fair[["tap", "phan_nhom", "muc", "n", "su_kien", "auroc", "auroc_lo", "auroc_hi", "recall", "fpr", "O_tren_E"]].round(3).to_string(index=False))
    J["cong_bang"] = fair.to_dict(orient="records")
    J["cong_bang_kiem_tra"] = {"eicu_TP": tp_all, "gop_auroc_tai_lap": float(roc_auc_score(G.y, G.p))}

    # h27: công bằng — AUROC và Recall theo phân nhóm
    fp_ = fair[~fair.muc.astype(str).str.startswith("Chênh")].reset_index(drop=True)
    lab = [f"{r.phan_nhom}: {r.muc}  (n = {int(r.n)}, {int(r.su_kien)} ca)" for r in fp_.itertuples()]
    fig, axs = plt.subplots(1, 2, figsize=(12, 0.5 * len(fp_) + 1.6), dpi=200, sharey=True)
    yy = np.arange(len(fp_))[::-1]
    for ax, k, ttl, ref_ in [(axs[0], "auroc", "AUROC (KTC 95%)", 0.5), (axs[1], "recall", "Recall tại ngưỡng = tỷ lệ mắc (KTC 95%)", None)]:
        col = [NAVY if t.startswith("eICU") else RED for t in fp_.tap]
        ax.errorbar(fp_[k], yy, xerr=[fp_[k] - fp_[f"{k}_lo"], fp_[f"{k}_hi"] - fp_[k]], fmt="none", ecolor=GREY, elinewidth=1.6, capsize=0)
        ax.scatter(fp_[k], yy, c=col, s=40, zorder=3)
        if ref_: ax.axvline(ref_, color=GREY, ls="--", lw=1)
        ax.set_title(ttl, loc="left", fontsize=12); ax.set_xlim(0, 1.02)
    axs[0].set_yticks(yy, lab, fontsize=10)
    axs[0].scatter([], [], c=NAVY, label="eICU, dự đoán ngoài fold"); axs[0].scatter([], [], c=RED, label="Gộp, dự đoán ngoài fold")
    axs[0].legend(loc="upper left", fontsize=9)
    fig.tight_layout(); fig.savefig(FIG / "h27_cong_bang_phan_nhom.png"); plt.close(fig)


json.dump(J, open(OUT / "so_lieu_bo_sung.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=float)
log("Xong các phần:", ", ".join(sorted(PHAN)))
