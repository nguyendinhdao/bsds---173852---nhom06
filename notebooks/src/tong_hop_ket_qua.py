"""
tong_hop_ket_qua.py — Script tổng hợp cho bộ slide "Báo cáo tổng hợp AKI–ICU".

Chạy:  python notebooks/src/tong_hop_ket_qua.py            (từ thư mục gốc repo)
Đầu vào: data/raw/   (dữ liệu đã có trong hồ sơ FINAL tuần 12)
Đầu ra : reports/ket_qua/*.csv, reports/ket_qua/so_lieu_slide.json, reports/hinh/*.png

Các bước:
  A. Tóm tắt làm sạch dữ liệu và cohort
  B. Pipeline dự báo đã sửa (P0, M0–M3; lbfgs, C=0,25; 3-fold × 2; seed 20261121)
     -> đối chiếu với kết quả FINAL (data/reference/ban_FINAL_tuan12/03_comparison_corrected_FINAL.csv)
  C. "Làm sạch mô hình": so sánh trước (liblinear) và sau (lbfgs) khi sửa solver
  D. Đầu ra: xác suất -> ngưỡng -> nhãn; confusion matrix + Se/Sp/PPV/NPV (KTC Wilson 95%)
     Ngưỡng chính = tỷ lệ mắc của fold huấn luyện (chỉ dùng dữ liệu train, định trước)
  E. Độ ổn định 100 seed có huấn luyện lại (P0/M0/M2): Brier, AUROC, Se, Sp
  F. Độ nhạy nhãn: ca 10004235 có CRRT ở giờ 31,9 + mã ICD 584.5, không có mã ESRD
  G. Hồi quy logistic hai biến (aOR) – đối chiếu với FINAL
  H. Vẽ hình

Giới hạn: kết cục là TÍN HIỆU TĂNG SCr quan sát được, không phải AKI KDIGO đầy đủ;
MIMIC-IV Demo, n=64, 13 sự kiện; chỉ kiểm định chéo nội bộ.
"""
import io, json, os, platform, sys, warnings, zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import scipy, sklearn, statsmodels
import statsmodels.api as sm
from scipy.special import logit
from scipy.stats import norm
from sklearn.experimental import enable_iterative_imputer  # noqa: F401
from sklearn.impute import IterativeImputer, SimpleImputer
from sklearn.linear_model import BayesianRidge, LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score
from sklearn.model_selection import RepeatedStratifiedKFold
from sklearn.preprocessing import StandardScaler

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[2]
IN, OUT, FIG, REF = ROOT / "data" / "raw", ROOT / "reports" / "ket_qua", ROOT / "reports" / "hinh", ROOT / "data" / "reference" / "ban_FINAL_tuan12"
OUT.mkdir(exist_ok=True); FIG.mkdir(exist_ok=True)

SEED, C, M_IMP, N_SEEDS = 20261121, 0.25, 5, 100
BASE = ["age_per10", "map_mmhg_median_first24h", "heart_rate_bpm_median_first24h",
        "bun_mg_dl_median_first24h", "lactate_mmol_l_median_first24h", "vasopressor_recorded_first24h"]
DYN = ["map_std_24h", "hr_std_24h", "map_change_second_vs_first"]
CONFIGS = {"P0": (None, None), "M0": (BASE, "median"), "M1": (BASE, "iterative"),
           "M2": (BASE + DYN, "median"), "M3": (BASE + DYN, "iterative")}
J = {}  # mọi số liệu dùng trên slide


def log(*a):
    print(*a, flush=True)


# ---------------------------------------------------------------- A. Làm sạch & cohort
z = zipfile.ZipFile(IN / "mimic_demo_tien_xu_ly.zip")
run = json.loads(z.read("AKI_ICU_Preprocessed_Demo/RUN_SUMMARY.json"))
qc = json.load(open(IN / "00_kiem_tra_chat_luong.json", encoding="utf-8"))
hadm = pd.read_csv(IN / "05_hospital_creatinine_id_audit.csv", encoding="utf-8-sig").iloc[0]  # kiểm toán tuần 8
coh = pd.read_csv(IN / "01_cohort_va_trang_thai_nhan.csv")
s = pd.read_csv(IN / "03_tap_phan_tich_scr_64.csv")
y = s.y.to_numpy(int)
assert len(s) == 64 and y.sum() == 13

n_missing_follow = int(((coh.early_scr_signal == 0) & (coh.eligible_observed_scr_analysis == 0)).sum())
lac_missing = int(s.lactate_mmol_l_median_first24h.isna().sum())
J["lam_sach"] = {
    "n_icu_stays": run["n_icu_stays"], "n_patients": run["n_patients"],
    "n_adult_icu24h_stays": run["n_eligible_adult_24h_screening"],
    "n_screened_first_icu": qc["n_screened"], "n_early_scr_signal": qc["n_early_scr_signal"],
    "n_missing_followup": n_missing_follow, "n_analysis": qc["n_eligible_scr_analysis"],
    "n_events": qc["n_scr_events"], "n_non_events": qc["n_no_scr_events_observed"],
    "prevalence": float(y.mean()),
    "n_clean_lab": run["n_clean_lab_events"], "n_clean_vital": run["n_clean_vital_events"],
    "n_clean_urine": run["n_clean_urine_events"], "n_reject_lab": run["n_qa_reject_lab"],
    "n_reject_vital": run["n_qa_reject_vital"], "n_reject_urine": run["n_qa_reject_urine"],
    "n_icu_scr_crosschecked": qc["n_icu_scr_crosschecked"],
    "n_icu_scr_crosschecked_ok": qc["n_icu_scr_crosschecked_success"],
    "n_hadm_rounded_rows": int(hadm.n_hadm_id_scientific_notation), "n_hosp_scr_rows": int(hadm.n_hospital_creatinine_rows), "n_preicu_scr_7d": qc["n_preicu_sCr_7d"],
    "lactate_missing": lac_missing,
    "complete_case_n": int(s.dropna(subset=BASE + DYN).shape[0]),
    "complete_case_events": int(s.dropna(subset=BASE + DYN).y.sum()),
}
assert qc["n_screened"] == qc["n_early_scr_signal"] + n_missing_follow + qc["n_eligible_scr_analysis"]
pd.DataFrame([J["lam_sach"]]).T.rename(columns={0: "gia_tri"}).to_csv(OUT / "01_tom_tat_lam_sach_cohort.csv", encoding="utf-8-sig")
log("A. cohort", J["lam_sach"]["n_screened_first_icu"], "->", J["lam_sach"]["n_analysis"], "events", J["lam_sach"]["n_events"])


# ---------------------------------------------------------------- B. Pipeline dự báo
def fit_predict(train, test, feat, kind, solver="lbfgs", seed_imp=0, class_weight=None):
    """Toàn bộ tiền xử lý fit trên TRAIN của fold: nội suy -> chặn âm -> chuẩn hoá -> logistic L2."""
    xt = train[feat].apply(pd.to_numeric, errors="coerce").to_numpy(float)
    xv = test[feat].apply(pd.to_numeric, errors="coerce").to_numpy(float)
    ytr = train.y.to_numpy(int)
    probs = []
    for k in range(1 if kind == "median" else M_IMP):
        if kind == "median":
            imp = SimpleImputer(strategy="median", keep_empty_features=True)
        else:
            imp = IterativeImputer(estimator=BayesianRidge(), max_iter=5, sample_posterior=True,
                                   random_state=seed_imp + k * 137, initial_strategy="median",
                                   keep_empty_features=True)
        a, b = imp.fit_transform(xt), imp.transform(xv)
        for j, col in enumerate(feat):
            if col != "map_change_second_vs_first":
                a[:, j] = np.maximum(a[:, j], 0); b[:, j] = np.maximum(b[:, j], 0)
        sc = StandardScaler().fit(a)
        kw = dict(solver="liblinear") if solver == "liblinear" else dict(solver="lbfgs", max_iter=2000)
        if class_weight: kw["class_weight"] = class_weight
        lr = LogisticRegression(C=C, **kw).fit(sc.transform(a), ytr)
        probs.append(lr.predict_proba(sc.transform(b))[:, 1])
    return np.mean(probs, axis=0)


def run_cv(data, seed, models, solver="lbfgs", n_splits=3, n_repeats=2, class_weight=None):
    """Trả về bảng dự đoán theo lượt (mỗi bệnh nhân xuất hiện 1 lần / lần lặp) kèm ngưỡng của fold."""
    rows = []
    cv = RepeatedStratifiedKFold(n_splits=n_splits, n_repeats=n_repeats, random_state=seed)
    for sid, (tr, te) in enumerate(cv.split(data, data.y)):
        train, test = data.iloc[tr], data.iloc[te]
        thr = float(train.y.mean())  # ngưỡng định trước = tỷ lệ mắc của fold huấn luyện
        for m in models:
            feat, kind = CONFIGS[m]
            p = np.repeat(thr, len(test)) if m == "P0" else fit_predict(
                train, test, feat, kind, solver, seed_imp=seed + sid * 37, class_weight=class_weight)
            rows += [{"subject_id": int(i), "y": int(t), "model": m, "repeat": sid // n_splits + 1,
                      "fold": sid % n_splits + 1, "probability": float(q), "threshold_train_prev": thr}
                     for i, t, q in zip(test.subject_id, test.y, p)]
    return pd.DataFrame(rows)


def calib(yv, p):
    lp = logit(np.clip(p, 1e-5, 1 - 1e-5))
    try:
        f = sm.GLM(yv, sm.add_constant(lp), family=sm.families.Binomial()).fit()
        slope, se = float(f.params[1]), float(f.bse[1])
    except Exception:
        slope, se = np.nan, np.nan
    f2 = sm.GLM(yv, np.ones((len(yv), 1)), family=sm.families.Binomial(), offset=lp).fit()
    return slope, se, float(f2.params[0])


def perf(pred):
    g = pred.groupby(["subject_id", "y", "model"], as_index=False).agg(
        probability=("probability", "mean"), threshold=("threshold_train_prev", "mean"))
    rows = []
    for m, t in g.groupby("model", sort=False):
        yv, p = t.y.to_numpy(int), t.probability.to_numpy(float)
        sl, se, ci = calib(yv, p)
        rows.append({"model": m, "n": len(t), "events": int(yv.sum()), "auroc": roc_auc_score(yv, p),
                     "auprc": average_precision_score(yv, p), "brier": brier_score_loss(yv, p),
                     "mean_pred": p.mean(), "calibration_slope": sl, "calibration_slope_se": se,
                     "calibration_intercept": ci})
    df = pd.DataFrame(rows)
    df["scaled_brier_vs_p0"] = 1 - df.brier / float(df.loc[df.model == "P0", "brier"].iloc[0])
    return g, df


log("B. pipeline chính (P0, M0–M3) ...")
pred = run_cv(s, SEED, ["P0", "M0", "M1", "M2", "M3"])
pred.to_csv(OUT / "02_du_doan_theo_luot.csv", index=False)
gavg, comp = perf(pred)
comp.to_csv(OUT / "03_hieu_nang_P0_M0_M3.csv", index=False)
gavg.to_csv(OUT / "04_du_doan_trung_binh_theo_benh_nhan.csv", index=False)
log(comp.round(4).to_string(index=False))

ref = pd.read_csv(REF / "03_comparison_corrected_FINAL.csv").set_index("model")
chk = []
for m in comp.model:
    for k in ["auroc", "auprc", "brier"]:
        a, b = float(comp.set_index("model").loc[m, k]), float(ref.loc[m, k])
        chk.append({"model": m, "chi_so": k, "tai_lap": a, "FINAL": b, "chenh": a - b,
                    "khop_1e-9": abs(a - b) < 1e-9})
chk = pd.DataFrame(chk); chk.to_csv(OUT / "05_doi_chieu_tai_lap_voi_FINAL.csv", index=False)
J["tai_lap"] = {m: bool(chk[chk.model == m]["khop_1e-9"].all()) for m in comp.model}
log("   khớp FINAL:", J["tai_lap"])
J["hieu_nang"] = comp.set_index("model").to_dict(orient="index")


# ---------------------------------------------------------------- C. Trước / sau sửa solver
log("C. trước/sau sửa solver ...")
before = run_cv(s, SEED, ["P0", "M0", "M2"], solver="liblinear")
_, cb = perf(before)
ba = pd.concat([cb.assign(phien_ban="Trước: liblinear (phạt cả intercept)"),
                comp[comp.model.isin(["P0", "M0", "M2"])].assign(phien_ban="Sau: lbfgs (intercept không phạt)")])
ba.to_csv(OUT / "06_truoc_sau_sua_solver.csv", index=False)
J["truoc_sau"] = {f"{r.phien_ban.split(':')[0]}_{r.model}": {k: float(getattr(r, k)) for k in
                  ["auroc", "brier", "mean_pred", "calibration_intercept", "scaled_brier_vs_p0"]}
                  for r in ba.itertuples()}


# ---------------------------------------------------------------- D. Đầu ra & confusion matrix
def wilson(k, n, z=1.959964):
    if n == 0:
        return (np.nan, np.nan, np.nan)
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d; h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (p, max(0, c - h), min(1, c + h))


def cls_metrics(yv, yhat):
    tp = int(((yhat == 1) & (yv == 1)).sum()); fn = int(((yhat == 0) & (yv == 1)).sum())
    fp = int(((yhat == 1) & (yv == 0)).sum()); tn = int(((yhat == 0) & (yv == 0)).sum())
    out = {"TP": tp, "FN": fn, "FP": fp, "TN": tn}
    for name, k, n in [("sensitivity", tp, tp + fn), ("specificity", tn, tn + fp), ("PPV", tp, tp + fp),
                       ("NPV", tn, tn + fn), ("accuracy", tp + tn, tp + tn + fp + fn)]:
        p, lo, hi = wilson(k, n); out[name], out[name + "_lo"], out[name + "_hi"] = p, lo, hi
    se, sp = out["sensitivity"], out["specificity"]
    ppv = out["PPV"]
    out["balanced_accuracy"] = np.nanmean([se, sp])
    out["F1"] = 0.0 if (tp == 0) else 2 * ppv * se / (ppv + se)
    out["youden_J"] = se + sp - 1
    return out


TH_KEY = "Ngưỡng = tỷ lệ mắc fold train (~0,20)"
log("D. confusion matrix ...")
cm_rows, out_rows = [], []
for m in ["M0", "M1", "M2", "M3"]:
    t = gavg[gavg.model == m].sort_values("subject_id")
    yv, p, thr = t.y.to_numpy(int), t.probability.to_numpy(float), t.threshold.to_numpy(float)
    for rule, tt in [("Ngưỡng = tỷ lệ mắc fold train (~0,20)", thr), ("Ngưỡng mặc định 0,5", np.full(len(p), 0.5))]:
        yhat = (p >= tt).astype(int)
        cm_rows.append({"model": m, "nguong": rule, **cls_metrics(yv, yhat)})
        if m == "M2" and rule.startswith("Ngưỡng ="):
            for sid_, yy, pp, th, yh in zip(t.subject_id, yv, p, tt, yhat):
                out_rows.append({"subject_id": sid_, "y_quan_sat": yy, "xac_suat_M2": round(pp, 4),
                                 "nguong": round(th, 4), "du_doan": yh,
                                 "nhan_dau_ra": "Nguy cơ cao" if yh else "Nguy cơ thấp",
                                 "o_confusion": {(1, 1): "TP", (1, 0): "FN", (0, 1): "FP", (0, 0): "TN"}[(yy, yh)]})
# Quy tắc tầm thường: luôn dự đoán "không tăng" (đối chứng cho accuracy)
cm_rows.append({"model": "Luôn dự đoán âm", "nguong": "-", **cls_metrics(y, np.zeros(64, int))})
cm = pd.DataFrame(cm_rows); cm.to_csv(OUT / "07_confusion_matrix_va_chi_so.csv", index=False)
pd.DataFrame(out_rows).sort_values("xac_suat_M2", ascending=False).to_csv(
    OUT / "08_dau_ra_M2_theo_benh_nhan.csv", index=False, encoding="utf-8-sig")
J["confusion"] = {f"{r['model']}|{r['nguong']}": {k: (float(v) if isinstance(v, (float, np.floating)) else v)
                  for k, v in r.items() if k not in ("model", "nguong")} for r in cm_rows}
J["nguong_trung_binh"] = float(gavg[gavg.model == "M2"].threshold.mean())
log(cm[["model", "nguong", "TP", "FN", "FP", "TN", "sensitivity", "specificity", "PPV", "NPV", "accuracy"]].round(3).to_string(index=False))


# ---------------------------------------------------------------- E. 100 seed
log(f"E. {N_SEEDS} seed có huấn luyện lại (P0/M0/M2) ...")
seed_rows = []
for k in range(N_SEEDS):
    sd = SEED + k
    pr = run_cv(s, sd, ["P0", "M0", "M2"])
    g = pr.groupby(["subject_id", "y", "model"], as_index=False).agg(
        p=("probability", "mean"), thr=("threshold_train_prev", "mean"))
    for m, t in g.groupby("model"):
        yv, p = t.y.to_numpy(int), t.p.to_numpy(float)
        r = {"seed": sd, "model": m, "brier": brier_score_loss(yv, p),
             "auroc": roc_auc_score(yv, p) if m != "P0" else np.nan}
        if m != "P0":
            c_ = cls_metrics(yv, (p >= t.thr.to_numpy()).astype(int))
            r.update(sensitivity=c_["sensitivity"], specificity=c_["specificity"])
        seed_rows.append(r)
sr = pd.DataFrame(seed_rows); sr.to_csv(OUT / "09_100_seed_chi_tiet.csv", index=False)
wide = sr.pivot(index="seed", columns="model", values="brier")
summ = []
for m in ["M0", "M2"]:
    t = sr[sr.model == m]
    summ.append({"model": m, "brier_median": t.brier.median(), "brier_p05": t.brier.quantile(.05),
                 "brier_p95": t.brier.quantile(.95), "ty_le_seed_tot_hon_P0": float((wide[m] < wide["P0"]).mean()),
                 "auroc_median": t.auroc.median(), "auroc_p05": t.auroc.quantile(.05), "auroc_p95": t.auroc.quantile(.95),
                 "se_median": t.sensitivity.median(), "se_p05": t.sensitivity.quantile(.05), "se_p95": t.sensitivity.quantile(.95),
                 "sp_median": t.specificity.median(), "sp_p05": t.specificity.quantile(.05), "sp_p95": t.specificity.quantile(.95)})
summ.append({"model": "P0", "brier_median": sr[sr.model == "P0"].brier.median()})
summ = pd.DataFrame(summ); summ.to_csv(OUT / "10_100_seed_tom_tat.csv", index=False)
J["seed100"] = summ.set_index("model").to_dict(orient="index")
log(summ.round(3).to_string(index=False))


# ---------------------------------------------------------------- F. Độ nhạy nhãn RRT
log("F. độ nhạy nhãn RRT ...")
za = zipfile.ZipFile(IN / "archive.zip")
pick = lambda end: next(n for n in za.namelist() if n.endswith(end))
dx = pd.read_csv(io.BytesIO(za.read(pick("hosp/diagnoses_icd.csv"))), dtype=str)
dd = pd.read_csv(io.BytesIO(za.read(pick("hosp/d_icd_diagnoses.csv"))), dtype=str)
rrt = pd.read_csv(io.BytesIO(z.read("AKI_ICU_Preprocessed_Demo/07_clean_rrt_events_FOR_OUTCOME_REVIEW.csv")))
icu = pd.read_csv(io.BytesIO(z.read("AKI_ICU_Preprocessed_Demo/01_icu_first24h_CLEAN_NO_AKI_LABEL.csv")))
rrt = rrt.merge(icu[["stay_id", "icu_intime_shifted"]], on="stay_id")
rrt["gio_tu_nhap_ICU"] = (pd.to_datetime(rrt.starttime_shifted) - pd.to_datetime(rrt.icu_intime_shifted)).dt.total_seconds() / 3600
cand = rrt[rrt.stay_id.isin(s.stay_id) & rrt.gio_tu_nhap_ICU.between(24, 72, inclusive="left")]
cand = cand.merge(s[["stay_id", "subject_id", "hadm_id", "y"]], on=["stay_id"], suffixes=("_rrt", ""))
ev = []
for r in cand.itertuples():
    d = dx[(dx.subject_id == str(r.subject_id)) & (dx.hadm_id == str(r.hadm_id))].merge(dd, on=["icd_code", "icd_version"])
    kid = d[d.icd_code.str.match(r"^(584|585|586|N17|N18|N19|Z99|V451|403|I12)")]
    esrd = bool(d.icd_code.isin(["5856", "N186", "Z992", "V4511", "40391", "40311", "40301"]).any())
    for k in kid.itertuples():
        ev.append({"subject_id": r.subject_id, "stay_id": r.stay_id, "rrt": r.procedure if hasattr(r, "procedure") else "RRT",
                   "gio_bat_dau_RRT": round(r.gio_tu_nhap_ICU, 1), "nhan_SCr_goc": r.y, "icd_code": k.icd_code,
                   "icd_version": k.icd_version, "mo_ta": k.long_title, "co_ma_ESRD_loc_mau_man": esrd})
ev = pd.DataFrame(ev).drop_duplicates(); ev.to_csv(OUT / "11_minh_chung_ICD_ca_RRT.csv", index=False, encoding="utf-8-sig")
flip = sorted(set(cand[(cand.y == 0)].subject_id) - set(ev[ev.co_ma_ESRD_loc_mau_man].subject_id)) if len(ev) else []
s2 = s.copy(); s2.loc[s2.subject_id.isin(flip), "y"] = 1
pr2 = run_cv(s2, SEED, ["P0", "M0", "M2"])
_, c2 = perf(pr2)
c2.insert(0, "kich_ban", f"SCr hoặc RRT 24–72h (n=64, {int(s2.y.sum())} sự kiện)")
c1 = comp[comp.model.isin(["P0", "M0", "M2"])].copy(); c1.insert(0, "kich_ban", "Chính: chỉ SCr (n=64, 13 sự kiện)")
sens = pd.concat([c1, c2]); sens.to_csv(OUT / "12_do_nhay_nhan_RRT.csv", index=False)
J["rrt"] = {"subjects_flipped": [int(x) for x in flip], "events_after": int(s2.y.sum()),
            "icd": ev.to_dict(orient="records"),
            "metrics": {f"{r.kich_ban[:5]}_{r.model}": {"auroc": r.auroc, "brier": r.brier} for r in sens.itertuples()}}
log(sens[["kich_ban", "model", "auroc", "auprc", "brier"]].round(4).to_string(index=False))


# ---------------------------------------------------------------- F2. Loại CKD5/ESRD theo mã ICD (như FINAL)
ESRD = {"5855": "CKD giai đoạn 5 (ICD-9)", "5856": "ESRD (ICD-9)", "N185": "CKD giai đoạn 5 (ICD-10)",
        "N186": "ESRD (ICD-10)", "Z992": "Phụ thuộc lọc máu (ICD-10)", "V4511": "Tình trạng lọc máu (ICD-9)"}
dx["clean_code"] = dx.icd_code.str.replace(".", "", regex=False).str.upper()
ss = s.astype({"subject_id": str, "hadm_id": str})
flags = dx[dx.clean_code.isin(ESRD)].merge(ss[["subject_id", "hadm_id", "y"]], on=["subject_id", "hadm_id"])
flags = flags.assign(mo_ta=flags.clean_code.map(ESRD))
flags[["subject_id", "hadm_id", "y", "icd_code", "icd_version", "mo_ta"]].to_csv(OUT / "14_co_CKD5_ESRD_theo_ICD.csv", index=False, encoding="utf-8-sig")
s3 = s[~s.subject_id.astype(str).isin(set(flags.subject_id))].reset_index(drop=True)
_, c3 = perf(run_cv(s3, SEED, ["P0", "M0", "M2"]))
c3.insert(0, "kich_ban", f"Loại CKD5/ESRD theo ICD (n={len(s3)}, {int(s3.y.sum())} sự kiện)")
sens = pd.concat([sens, c3]); sens.to_csv(OUT / "12_do_nhay_nhan_RRT.csv", index=False)
r7 = pd.read_csv(REF / "07_ICD_exclusion_sensitivity_FINAL.csv")
r7 = r7[r7.cohort.str.startswith("sensitivity")].set_index("model")
J["esrd"] = {"n": len(s3), "events": int(s3.y.sum()), "flags": flags[["subject_id", "icd_code", "mo_ta", "y"]].to_dict(orient="records"),
             "metrics": c3.set_index("model")[["auroc", "auprc", "brier"]].to_dict(orient="index"),
             "khop_FINAL": bool(np.allclose(c3.set_index("model").loc[r7.index, "brier"], r7.brier, atol=1e-9))}
log("F2. loại CKD5/ESRD:", len(s3), "BN; khớp FINAL:", J["esrd"]["khop_FINAL"])

# ---------------------------------------------------------------- E2. Bootstrap ghép cặp trên dự đoán đã lưu (như FINAL)
wide_p = gavg.pivot(index="subject_id", columns="model", values="probability")
yb = gavg.drop_duplicates("subject_id").set_index("subject_id").loc[wide_p.index, "y"].to_numpy(int)
rng_b = np.random.default_rng(SEED); brec = []
for m in ["M0", "M1", "M2", "M3"]:
    pm, pz, p0m = wide_p[m].to_numpy(float), wide_p["P0"].to_numpy(float), wide_p["M0"].to_numpy(float)
    for i in range(1000):
        idx = rng_b.integers(0, len(yb), len(yb)); yy = yb[idx]
        if len(set(yy)) < 2: continue
        brec.append({"model": m, "draw": i, "delta_auroc_vs_m0": roc_auc_score(yy, pm[idx]) - roc_auc_score(yy, p0m[idx]),
                     "brier_improvement_vs_p0": brier_score_loss(yy, pz[idx]) - brier_score_loss(yy, pm[idx])})
brec = pd.DataFrame(brec); brec.to_csv(OUT / "15_bootstrap_ghep_cap_1000.csv", index=False)
bs = brec.groupby("model").agg(dauroc_lo=("delta_auroc_vs_m0", lambda v: v.quantile(.025)), dauroc_hi=("delta_auroc_vs_m0", lambda v: v.quantile(.975)),
                               dbrier_lo=("brier_improvement_vs_p0", lambda v: v.quantile(.025)), dbrier_hi=("brier_improvement_vs_p0", lambda v: v.quantile(.975)),
                               p_tot_hon_P0=("brier_improvement_vs_p0", lambda v: (v > 0).mean()))
bs.to_csv(OUT / "16_bootstrap_tom_tat_KTC.csv")
J["bootstrap"] = bs.to_dict(orient="index")
rb = pd.read_csv(REF / "04_bootstrap_FINAL.csv")
J["bootstrap_khop_FINAL"] = bool(len(rb) == len(brec) and np.allclose(rb.brier_improvement_vs_p0, brec.brier_improvement_vs_p0, atol=1e-12))
log("E2. bootstrap KTC:\n", bs.round(3))

# ---------------------------------------------------------------- G. aOR hai biến
X = sm.add_constant(s[["age_per10", "vasopressor_recorded_first24h"]].astype(float))
fit = sm.Logit(y, X).fit(disp=0)
ci = fit.conf_int()
aor = pd.DataFrame({"bien": ["Tuổi (mỗi 10 năm)", "Thuốc vận mạch 0–24h"],
                    "aOR": np.exp(fit.params.values[1:]), "ci_lo": np.exp(ci.values[1:, 0]),
                    "ci_hi": np.exp(ci.values[1:, 1]), "p": fit.pvalues.values[1:]})
aor.to_csv(OUT / "13_aOR_hai_bien.csv", index=False, encoding="utf-8-sig")
reff = pd.read_csv(REF / "05_hoi_quy_da_bien_FINAL.csv")
J["aor"] = aor.to_dict(orient="records")
J["aor_khop_FINAL"] = bool(np.allclose(aor.aOR.values, reff.or_hieu_chinh.values, rtol=1e-6))
log("G. aOR", aor.round(3).to_dict(orient="records"), "khớp FINAL:", J["aor_khop_FINAL"])

# ---------------------------------------------------------------- H. Hình
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 12, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.edgecolor": "#5b6577", "axes.labelcolor": "#1c2b45",
                     "xtick.color": "#3b4558", "ytick.color": "#3b4558"})
RED, TEAL, NAVY, GREY, LIGHT = "#B7202E", "#157982", "#1C2B45", "#8A94A6", "#F5F7FA"
COL = {"P0": GREY, "M0": NAVY, "M1": "#4A5C80", "M2": TEAL, "M3": RED}

# H1. Trước/sau sửa solver
fig, ax = plt.subplots(1, 2, figsize=(10, 4.2), dpi=200)
lab = ["M0", "M2"]
bv = [J["truoc_sau"][f"Trước_{m}"]["mean_pred"] for m in lab]; av = [J["truoc_sau"][f"Sau_{m}"]["mean_pred"] for m in lab]
xx = np.arange(2)
ax[0].bar(xx - .18, bv, .34, color=GREY, label="Trước (liblinear)"); ax[0].bar(xx + .18, av, .34, color=TEAL, label="Sau (lbfgs)")
ax[0].axhline(y.mean(), ls="--", color=RED, lw=1.5, label=f"Tỷ lệ thực tế {y.mean():.3f}")
for i, (b_, a_) in enumerate(zip(bv, av)):
    ax[0].text(i - .18, b_ + .005, f"{b_:.3f}", ha="center", fontsize=11); ax[0].text(i + .18, a_ + .005, f"{a_:.3f}", ha="center", fontsize=11)
ax[0].set_xticks(xx, lab); ax[0].set_ylim(0, .42); ax[0].set_title("Xác suất dự đoán trung bình", fontsize=13, color=NAVY)
ax[0].legend(frameon=False, fontsize=10, loc="upper left")
bb = [J["truoc_sau"][f"Trước_{m}"]["brier"] for m in lab]; ab = [J["truoc_sau"][f"Sau_{m}"]["brier"] for m in lab]
ax[1].bar(xx - .18, bb, .34, color=GREY); ax[1].bar(xx + .18, ab, .34, color=TEAL)
p0b = J["hieu_nang"]["P0"]["brier"]
ax[1].axhline(p0b, ls="--", color=RED, lw=1.5, label=f"P0 = {p0b:.4f}"); ax[1].legend(frameon=False, fontsize=10, loc="upper right")
for i, (b_, a_) in enumerate(zip(bb, ab)):
    ax[1].text(i - .18, b_ + .003, f"{b_:.3f}", ha="center", fontsize=11); ax[1].text(i + .18, a_ + .003, f"{a_:.3f}", ha="center", fontsize=11)
ax[1].set_xticks(xx, lab); ax[1].set_ylim(.10, .205); ax[1].set_title("Brier (thấp hơn = tốt hơn)", fontsize=13, color=NAVY)
fig.tight_layout(); fig.savefig(FIG / "h1_truoc_sau_sua_solver.png"); plt.close(fig)

# H2. Phân bố xác suất M2 và ngưỡng
t = gavg[gavg.model == "M2"]
fig, ax = plt.subplots(figsize=(7.2, 4.4), dpi=200)
rng = np.random.default_rng(1)
for k, (lbl, c) in enumerate([(0, NAVY), (1, RED)]):
    v = t[t.y == lbl].probability.to_numpy()
    ax.scatter(v, k + rng.uniform(-.17, .17, len(v)), s=46, color=c, alpha=.85, edgecolor="white", lw=.6)
ax.axvline(J["nguong_trung_binh"], color=TEAL, lw=2.2, ls="--")
ax.text(J["nguong_trung_binh"] + .006, 1.42, f"Ngưỡng ≈ {J['nguong_trung_binh']:.2f}\n(tỷ lệ mắc fold train)", color=TEAL, fontsize=11, va="top")
ax.axvline(.5, color=GREY, lw=1.2, ls=":"); ax.text(.505, -.45, "ngưỡng mặc định 0.5", color=GREY, fontsize=10)
ax.set_yticks([0, 1], ["Không tăng SCr\n(n=51)", "Tăng SCr\n(n=13)"]); ax.set_ylim(-.55, 1.55)
ax.set_xlabel("Xác suất dự đoán của M2 (ngoài fold)"); ax.set_xlim(0, .65)
ax.set_title("Đầu ra: mỗi bệnh nhân một xác suất → so với ngưỡng → nhãn", fontsize=12.5, color=NAVY)
fig.tight_layout(); fig.savefig(FIG / "h2_phan_bo_xac_suat_M2.png"); plt.close(fig)

# H3. Confusion matrix M0, M2
fig, axs = plt.subplots(1, 2, figsize=(9.6, 4.3), dpi=200)
for ax, m in zip(axs, ["M0", "M2"]):
    r = J["confusion"][f"{m}|Ngưỡng = tỷ lệ mắc fold train (~0,20)"]
    mat = np.array([[r["TP"], r["FN"]], [r["FP"], r["TN"]]])
    colors = np.array([[TEAL, "#E8B4B8"], ["#E8B4B8", "#D5E6E8"]])
    for i in range(2):
        for j_ in range(2):
            ax.add_patch(plt.Rectangle((j_, 1 - i), 1, 1, color=colors[i, j_], ec="white", lw=3))
            nm = [["TP", "FN"], ["FP", "TN"]][i][j_]
            ax.text(j_ + .5, 1 - i + .58, str(mat[i, j_]), ha="center", va="center", fontsize=26, fontweight="bold",
                    color="white" if (i, j_) == (0, 0) else NAVY)
            ax.text(j_ + .5, 1 - i + .25, nm, ha="center", va="center", fontsize=12, color="white" if (i, j_) == (0, 0) else NAVY)
    ax.set_xlim(0, 2); ax.set_ylim(0, 2); ax.set_aspect("equal")
    ax.set_xticks([.5, 1.5], ["Dự đoán\nNguy cơ cao", "Dự đoán\nNguy cơ thấp"]); ax.set_yticks([1.5, .5], ["Thực tế\nTăng SCr", "Thực tế\nKhông tăng"])
    ax.tick_params(length=0); [sp.set_visible(False) for sp in ax.spines.values()]
    ax.set_title(f"{m}: Se {r['sensitivity']*100:.0f}% · Sp {r['specificity']*100:.0f}%", fontsize=13, color=NAVY)
fig.tight_layout(); fig.savefig(FIG / "h3_confusion_M0_M2.png"); plt.close(fig)

# H4. Hiệu năng P0, M0–M3
fig, axs = plt.subplots(1, 3, figsize=(11, 3.9), dpi=200)
ms = ["P0", "M0", "M1", "M2", "M3"]
for ax, k, ttl in zip(axs, ["auroc", "auprc", "brier"], ["AUROC ↑", "AUPRC ↑", "Brier ↓"]):
    v = [J["hieu_nang"][m][k] for m in ms]
    ax.bar(ms, v, color=[COL[m] for m in ms])
    for i, vv in enumerate(v):
        ax.text(i, vv + (0.012 if k != "brier" else 0.003), f"{vv:.3f}", ha="center", fontsize=10.5)
    if k == "auroc": ax.axhline(.5, color=RED, ls=":", lw=1); ax.set_ylim(0, .75)
    if k == "auprc": ax.axhline(y.mean(), color=RED, ls=":", lw=1); ax.set_ylim(0, .5)
    if k == "brier": ax.set_ylim(.12, .185)
    ax.set_title(ttl, fontsize=13, color=NAVY)
fig.tight_layout(); fig.savefig(FIG / "h4_hieu_nang_P0_M0_M3.png"); plt.close(fig)

# H5. 100 seed: Brier & Se/Sp
fig, axs = plt.subplots(1, 2, figsize=(10, 4.0), dpi=200)
d0, d2, dp = sr[sr.model == "M0"], sr[sr.model == "M2"], sr[sr.model == "P0"]
parts = axs[0].violinplot([dp.brier, d0.brier, d2.brier], showmedians=True)
for pc, c in zip(parts["bodies"], [GREY, NAVY, TEAL]): pc.set_facecolor(c); pc.set_alpha(.55)
for k_ in ["cmedians", "cmins", "cmaxes", "cbars"]: parts[k_].set_color(NAVY); parts[k_].set_linewidth(1.2)
axs[0].axhline(dp.brier.median(), color=RED, ls="--", lw=1.2); axs[0].text(3.45, dp.brier.median() + .0007, "P0", color=RED, fontsize=11, ha="right")
axs[0].set_xticks([1, 2, 3], ["P0", "M0", "M2"]); axs[0].set_title("Brier qua 100 seed", fontsize=13, color=NAVY)
jit = np.random.default_rng(2)
axs[1].scatter(1 - d0.specificity + jit.uniform(-.006, .006, len(d0)), d0.sensitivity + jit.uniform(-.012, .012, len(d0)), s=20, color=NAVY, alpha=.5, label="M0")
axs[1].scatter(1 - d2.specificity + jit.uniform(-.006, .006, len(d2)), d2.sensitivity + jit.uniform(-.012, .012, len(d2)), s=20, color=TEAL, alpha=.6, label="M2")
axs[1].plot([0, 1], [0, 1], ls=":", color=GREY); axs[1].set_xlim(0, 1); axs[1].set_ylim(0, 1)
axs[1].set_xlabel("1 − Specificity"); axs[1].set_ylabel("Sensitivity"); axs[1].legend(frameon=False)
axs[1].set_title("Se/Sp tại ngưỡng tỷ lệ mắc, 100 seed", fontsize=13, color=NAVY)
fig.tight_layout(); fig.savefig(FIG / "h5_on_dinh_100_seed.png"); plt.close(fig)

# H6. Forest aOR
fig, ax = plt.subplots(figsize=(8.6, 3.0), dpi=200)
for i, r in enumerate(aor.itertuples()):
    yy = 1 - i
    ax.plot([r.ci_lo, r.ci_hi], [yy, yy], color=[TEAL, RED][i], lw=2.4); ax.scatter(r.aOR, yy, s=70, color=[TEAL, RED][i], zorder=3)
    ax.text(1.02, yy, f"aOR {r.aOR:.2f} [{r.ci_lo:.2f}; {r.ci_hi:.2f}]\np = {r.p:.2f}", va="center", fontsize=11, transform=ax.get_yaxis_transform())
ax.axvline(1, ls="--", color=GREY); ax.set_xscale("log"); ax.set_xticks([.5, 1, 2, 4, 8], ["0.5", "1", "2", "4", "8"]); ax.minorticks_off()
ax.set_yticks([1, 0], aor.bien); ax.set_ylim(-.6, 1.6); ax.set_xlim(.4, 10); ax.set_xlabel("aOR (thang log)")
fig.subplots_adjust(left=.27, right=.70, bottom=.2, top=.95); fig.savefig(FIG / "h6_forest_aOR.png"); plt.close(fig)

# ---------------------------------------------------------------- I. Dữ liệu gốc: số bản ghi các bảng MIMIC-IV Demo
raw = []
for tbl in ["hosp/patients", "hosp/admissions", "icu/icustays", "hosp/labevents", "icu/chartevents", "icu/inputevents",
            "icu/outputevents", "icu/procedureevents", "hosp/diagnoses_icd"]:
    with za.open(pick(tbl + ".csv")) as fh:
        n = sum(1 for _ in fh) - 1
    raw.append({"bang": tbl, "so_dong": n})
raw = pd.DataFrame(raw); raw.to_csv(OUT / "17_du_lieu_goc_so_ban_ghi.csv", index=False)
J["du_lieu_goc"] = dict(zip(raw.bang, raw.so_dong))
log("I. dữ liệu gốc:", J["du_lieu_goc"])

# ---------------------------------------------------------------- J. Bản ghi mỗi bệnh nhân (64 BN, 0–24h) + tái tạo đặc trưng động
labs = pd.read_csv(io.BytesIO(z.read("AKI_ICU_Preprocessed_Demo/02_clean_labs_icu_long.csv")))
vit = pd.read_csv(io.BytesIO(z.read("AKI_ICU_Preprocessed_Demo/04_clean_vitals_icu_long.csv")))
ids = set(s.stay_id)
w24 = lambda d: d[d.stay_id.isin(ids) & (d.clean_flag == "ok") & d.hours_from_icu_admit.ge(0) & d.hours_from_icu_admit.lt(24)]
v24, l24 = w24(vit), w24(labs)
v24 = v24.assign(kind=np.select([v24.feature.isin(["arterial_map_mmhg", "noninvasive_map_mmhg"]), v24.feature.eq("heart_rate_bpm")], ["map", "hr"], "other"))
per = pd.DataFrame({"stay_id": sorted(ids)})
per = per.merge(v24.groupby("stay_id").size().rename("sinh_hieu_0_24h").reset_index(), how="left")
per = per.merge(v24[v24.kind == "map"].groupby("stay_id").size().rename("MAP_0_24h").reset_index(), how="left")
per = per.merge(v24[v24.kind == "hr"].groupby("stay_id").size().rename("nhip_tim_0_24h").reset_index(), how="left")
per = per.merge(l24.groupby("stay_id").size().rename("xet_nghiem_0_24h").reset_index(), how="left")
per = per.merge(s[["stay_id", "subject_id", "y", "n_cr_preicu_7d", "n_cr_0_24h", "n_cr_24_72h"]], on="stay_id")
per["SCr_tong_7d_truoc_den_72h"] = per.n_cr_preicu_7d + per.n_cr_0_24h + per.n_cr_24_72h
per = per.fillna(0); per.to_csv(OUT / "18_ban_ghi_moi_benh_nhan.csv", index=False)
cols_rec = ["sinh_hieu_0_24h", "MAP_0_24h", "nhip_tim_0_24h", "xet_nghiem_0_24h", "SCr_tong_7d_truoc_den_72h"]
J["ban_ghi"] = {c: {"median": float(per[c].median()), "q1": float(per[c].quantile(.25)), "q3": float(per[c].quantile(.75)),
                    "tong": int(per[c].sum())} for c in cols_rec}
# tái tạo 3 đặc trưng động từ chuỗi thô và so với file phân tích
dyn = []
for st, g in v24[v24.kind != "other"].groupby("stay_id"):
    mp, hr = g[g.kind == "map"], g[g.kind == "hr"]
    m0 = mp[mp.hours_from_icu_admit < 12].value_clean.median(); m1 = mp[mp.hours_from_icu_admit >= 12].value_clean.median()
    dyn.append({"stay_id": st, "map_std_24h": mp.value_clean.std(ddof=0) if len(mp) > 1 else np.nan,
                "hr_std_24h": hr.value_clean.std(ddof=0) if len(hr) > 1 else np.nan,
                "map_change_second_vs_first": m1 - m0 if pd.notna(m0) and pd.notna(m1) else np.nan})
dyn = pd.DataFrame(dyn).merge(s[["stay_id"] + DYN], on="stay_id", suffixes=("_tai_tao", ""))
J["dac_trung_dong_khop"] = bool(all(np.allclose(dyn[c + "_tai_tao"], dyn[c], equal_nan=True) for c in DYN))
dyn.to_csv(OUT / "19_tai_tao_dac_trung_dong.csv", index=False)
log("J. bản ghi/BN:", {k: v["median"] for k, v in J["ban_ghi"].items()}, "| đặc trưng động khớp:", J["dac_trung_dong_khop"])

# ---------------------------------------------------------------- K. Mất cân bằng lớp: 3 chiến lược
log("K. xử lý mất cân bằng ...")
predw = run_cv(s, SEED, ["M0", "M2"], class_weight="balanced")
gw = predw.groupby(["subject_id", "y", "model"], as_index=False).agg(probability=("probability", "mean"))
imb = []
for m in ["M0", "M2"]:
    t = gavg[gavg.model == m]; tw = gw[gw.model == m]
    yv = t.y.to_numpy(int)
    for name, p, thr in [("Không xử lý, ngưỡng 0,5", t.probability.to_numpy(), .5),
                         ("Dời ngưỡng = tỷ lệ mắc fold train (nhóm chọn)", t.probability.to_numpy(), t.threshold.to_numpy()),
                         ("Trọng số lớp 'balanced', ngưỡng 0,5", tw.probability.to_numpy(), .5)]:
        c_ = cls_metrics(yv, (p >= thr).astype(int))
        imb.append({"model": m, "chien_luoc": name, "recall": c_["sensitivity"], "specificity": c_["specificity"],
                    "precision": c_["PPV"], "F1": c_["F1"], "auroc": roc_auc_score(yv, p),
                    "brier": brier_score_loss(yv, p), "xac_suat_TB": float(np.mean(p))})
imb = pd.DataFrame(imb); imb.to_csv(OUT / "20_xu_ly_mat_can_bang.csv", index=False)
J["mat_can_bang"] = imb.to_dict(orient="records")
log(imb.round(3).to_string(index=False))

# ---------------------------------------------------------------- L–Q. Hình bổ sung
from sklearn.metrics import roc_curve, precision_recall_curve
fig, ax = plt.subplots(1, 2, figsize=(11, 4.6), dpi=200)
for m in ["M0", "M2", "M3"]:
    t = gavg[gavg.model == m]
    fpr, tpr, _ = roc_curve(t.y, t.probability); pr, rc, _ = precision_recall_curve(t.y, t.probability)
    ax[0].plot(fpr, tpr, color=COL[m], lw=2.2, label=f"{m}  AUROC {J['hieu_nang'][m]['auroc']:.2f}")
    ax[1].step(rc, pr, where="post", color=COL[m], lw=2.2, label=f"{m}  AUPRC {J['hieu_nang'][m]['auprc']:.2f}")
ax[0].plot([0, 1], [0, 1], ls=":", color=GREY, label="Ngẫu nhiên 0.50")
ax[1].axhline(y.mean(), ls=":", color=GREY, label=f"Ngẫu nhiên {y.mean():.2f}")
ax[0].set_xlabel("1 − Specificity (tỷ lệ báo nhầm)"); ax[0].set_ylabel("Recall / Sensitivity"); ax[0].set_title("Đường ROC", fontsize=13, color=NAVY)
ax[1].set_xlabel("Recall"); ax[1].set_ylabel("Precision"); ax[1].set_title("Đường Precision–Recall", fontsize=13, color=NAVY)
for a_ in ax: a_.legend(frameon=False, fontsize=10.5, loc="lower right" if a_ is ax[0] else "upper right"); a_.set_xlim(0, 1); a_.set_ylim(0, 1.02)
fig.tight_layout(); fig.savefig(FIG / "h7_roc_pr.png"); plt.close(fig)

fig, ax = plt.subplots(figsize=(5.6, 4.8), dpi=200)
for m in ["M0", "M2", "M3"]:
    t = gavg[gavg.model == m].copy(); t["bin"] = pd.qcut(t.probability, 4, labels=False, duplicates="drop")
    b = t.groupby("bin").agg(p=("probability", "mean"), o=("y", "mean"))
    ax.plot(b.p, b.o, "o-", color=COL[m], lw=2, label=f"{m}  Brier {J['hieu_nang'][m]['brier']:.3f}")
ax.plot([0, .6], [0, .6], ls="--", color=GREY, label="Hiệu chuẩn hoàn hảo")
ax.axhline(y.mean(), ls=":", color=RED, lw=1.2, label=f"P0  Brier {J['hieu_nang']['P0']['brier']:.3f}")
ax.set_xlim(0, .6); ax.set_ylim(0, .6); ax.set_xlabel("Xác suất dự đoán trung bình (4 nhóm)"); ax.set_ylabel("Tỷ lệ thực tế")
ax.set_title("Đường calibration", fontsize=13, color=NAVY); ax.legend(frameon=False, fontsize=9.5, loc="upper left")
fig.tight_layout(); fig.savefig(FIG / "h8_calibration.png"); plt.close(fig)

fig, ax = plt.subplots(figsize=(9, 6.2), dpi=200)
mets = [("accuracy", "Accuracy"), ("PPV", "Precision"), ("sensitivity", "Recall"), ("specificity", "Specificity"), ("F1", "F1")]
groups = [("M0", f"M0|{TH_KEY}"), ("M1", f"M1|{TH_KEY}"), ("M2", f"M2|{TH_KEY}"), ("M3", f"M3|{TH_KEY}"), ("Luôn đoán 0", "Luôn dự đoán âm|-")]
gc = [COL["M0"], COL["M1"], COL["M2"], COL["M3"], "#C9CED8"]
wd = .16
for gi, ((gname, key), c) in enumerate(zip(groups, gc)):
    vals = [J["confusion"][key][k] if J["confusion"][key][k] is not None else 0 for k, _ in mets]
    xs = np.arange(len(mets)) + (gi - 2) * wd
    ax.bar(xs, vals, wd, color=c, label=gname, edgecolor="white")
    for xx_, vv in zip(xs, vals): ax.text(xx_, vv + .015, f"{vv*100:.0f}", ha="center", fontsize=8.5, color=NAVY)
ax.set_xticks(np.arange(len(mets)), [b for _, b in mets], fontsize=12); ax.set_ylim(0, 1.12); ax.set_ylabel("%")
ax.set_yticks([0, .25, .5, .75, 1], ["0", "25", "50", "75", "100"])
ax.legend(frameon=False, ncol=5, loc="upper center", bbox_to_anchor=(.5, 1.13), fontsize=11)
fig.tight_layout(); fig.savefig(FIG / "h9_chi_so_phan_loai.png"); plt.close(fig)

# Đặc trưng theo lớp (thay Table 1 dạng chữ)
feat_lab = [("age_per10", "Tuổi (×10 năm)"), ("map_mmhg_median_first24h", "MAP (mmHg)"), ("heart_rate_bpm_median_first24h", "Nhịp tim"),
            ("bun_mg_dl_median_first24h", "BUN (mg/dL)"), ("lactate_mmol_l_median_first24h", "Lactate (mmol/L)"),
            ("map_std_24h", "SD MAP"), ("hr_std_24h", "SD nhịp tim"), ("map_change_second_vs_first", "ΔMAP 12h")]
fig, axs = plt.subplots(2, 5, figsize=(13, 5.2), dpi=200)
for a_, (c, lab) in zip(axs.flat, feat_lab):
    d0_, d1_ = s.loc[s.y == 0, c].dropna(), s.loc[s.y == 1, c].dropna()
    bp = a_.boxplot([d0_, d1_], widths=.55, patch_artist=True, showfliers=False, medianprops=dict(color="white", lw=2))
    for patch, cc in zip(bp["boxes"], [NAVY, RED]): patch.set_facecolor(cc); patch.set_alpha(.85)
    for k_, d_ in enumerate([d0_, d1_]):
        a_.scatter(np.full(len(d_), k_ + 1) + np.random.default_rng(k_).uniform(-.16, .16, len(d_)), d_, s=9, color="#333", alpha=.45, zorder=3)
    a_.set_xticks([1, 2], ["Lớp 0", "Lớp 1"]); a_.set_title(lab, fontsize=11.5, color=NAVY)
for a_, (c, lab) in zip(axs.flat[8:], [("vasopressor_recorded_first24h", "Có vận mạch (%)"), ("sex", "Nữ (%)")]):
    v0 = (s.loc[s.y == 0, c] == ("F" if c == "sex" else 1)).mean() * 100; v1 = (s.loc[s.y == 1, c] == ("F" if c == "sex" else 1)).mean() * 100
    a_.bar([1, 2], [v0, v1], color=[NAVY, RED], width=.55); a_.set_ylim(0, 70)
    for xx_, vv in zip([1, 2], [v0, v1]): a_.text(xx_, vv + 2, f"{vv:.0f}%", ha="center", fontsize=10.5)
    a_.set_xticks([1, 2], ["Lớp 0", "Lớp 1"]); a_.set_title(lab, fontsize=11.5, color=NAVY)
fig.tight_layout(); fig.savefig(FIG / "h10_dac_trung_theo_lop.png"); plt.close(fig)

# Minh hoạ trích xuất đặc trưng từ chuỗi MAP của 1 bệnh nhân
cand_ex = []
for st, g in v24[v24.kind == "map"].groupby("stay_id"):
    h_ = g.hours_from_icu_admit; vv_ = g.value_clean
    dm = vv_[h_ >= 12].median() - vv_[h_ < 12].median()
    if 20 <= len(g) <= 40 and vv_.max() - vv_.min() < 45 and 5 <= abs(dm) <= 15: cand_ex.append((st, len(g)))
ex_stay = int(sorted(cand_ex, key=lambda t: -t[1])[0][0])
mp = v24[(v24.stay_id == ex_stay) & (v24.kind == "map")].sort_values("hours_from_icu_admit")
med, sd = mp.value_clean.median(), mp.value_clean.std(ddof=0)
m0_ = mp[mp.hours_from_icu_admit < 12].value_clean.median(); m1_ = mp[mp.hours_from_icu_admit >= 12].value_clean.median()
fig, ax = plt.subplots(figsize=(8, 3.9), dpi=200)
ax.fill_between([0, 24], med - sd, med + sd, color=TEAL, alpha=.12, label=f"± SD = {sd:.1f}  → map_std_24h")
ax.plot(mp.hours_from_icu_admit, mp.value_clean, "o-", color=NAVY, ms=4, lw=1.2, label=f"MAP đo được ({len(mp)} lần)")
ax.axhline(med, color=TEAL, lw=2, label=f"Trung vị = {med:.0f}  → map_median")
ax.plot([0, 12], [m0_, m0_], color=RED, lw=2.5, ls="--"); ax.plot([12, 24], [m1_, m1_], color=RED, lw=2.5, ls="--",
        label=f"Trung vị 12h sau − 12h đầu = {m1_ - m0_:+.1f}  → ΔMAP")
ax.axvline(12, color=GREY, ls=":", lw=1); ax.set_xlim(0, 24); ax.set_xticks([0, 6, 12, 18, 24])
ax.set_xlabel("Giờ kể từ khi nhập ICU"); ax.set_ylabel("MAP (mmHg)")
ax.legend(frameon=False, fontsize=9.5, loc="upper center", bbox_to_anchor=(.5, -.2), ncol=2)
fig.tight_layout(); fig.savefig(FIG / "h11_trich_xuat_dac_trung.png"); plt.close(fig)
J["vi_du_trich_xuat"] = {"stay_id": ex_stay, "n_map": int(len(mp))}

# Phân bố lớp
fig, ax = plt.subplots(figsize=(4.2, 4.2), dpi=200)
n1 = int(y.sum()); n0 = len(y) - n1
ax.pie([n0, n1], colors=[NAVY, RED], startangle=90, counterclock=False, wedgeprops=dict(width=.36, edgecolor="white"))
ax.text(0, .08, f"{n0}:{n1}", ha="center", fontsize=22, fontweight="bold", color=NAVY)
ax.text(0, -.2, f"≈ {n0/n1:.1f} : 1", ha="center", fontsize=13, color=GREY)
ax.legend([f"Lớp 0 – không tăng SCr: {n0} ({n0/64*100:.0f}%)", f"Lớp 1 – tăng SCr: {n1} ({n1/64*100:.0f}%)"],
          frameon=False, loc="upper center", bbox_to_anchor=(.5, .02), fontsize=10.5)
fig.tight_layout(); fig.savefig(FIG / "h12_phan_bo_lop.png"); plt.close(fig)

# Bản ghi mỗi bệnh nhân
fig, ax = plt.subplots(figsize=(7, 3.8), dpi=200)
lab_rec = ["Sinh hiệu\n(0–24h)", "MAP\n(0–24h)", "Nhịp tim\n(0–24h)", "Xét nghiệm\n(0–24h)", "SCr\n(−7 ngày→72h)"]
bp = ax.boxplot([per[c] for c in cols_rec], widths=.55, patch_artist=True, showfliers=False, medianprops=dict(color="white", lw=2))
for patch, cc in zip(bp["boxes"], [NAVY, TEAL, TEAL, NAVY, RED]): patch.set_facecolor(cc); patch.set_alpha(.85)
for k_, c in enumerate(cols_rec):
    ax.text(k_ + 1, per[c].quantile(.75) * 1.25 + 3, f"{per[c].median():.0f}", ha="center", fontsize=12, fontweight="bold", color=NAVY)
ax.set_yscale("log"); ax.set_xticks(range(1, 6), lab_rec, fontsize=10.5); ax.set_ylabel("Số bản ghi / bệnh nhân (log)")
ax.set_title("Số bản ghi trên mỗi bệnh nhân (số in đậm = trung vị)", fontsize=12, color=NAVY)
fig.tight_layout(); fig.savefig(FIG / "h13_ban_ghi_moi_benh_nhan.png"); plt.close(fig)

# So sánh với nghiên cứu khác
lit = pd.read_csv(ROOT / "data" / "reference" / "nghien_cuu_doi_chieu.csv", encoding="utf-8-sig")
fig, ax = plt.subplots(figsize=(7.2, 4.2), dpi=200)
OFF = {"Qian": (-10, 10, "right"), "Koyner": (8, 8, "left"), "Zimmerman": (-10, 9, "right"), "Mohamadlou": (0, -18, "center")}
for r in lit.itertuples():
    ax.scatter(r.n_benh_nhan, r.auroc, s=90, color=NAVY, zorder=3)
    dx_, dy_, ha_ = next(v for k, v in OFF.items() if r.nhan_bieu_do.startswith(k))
    ax.annotate(r.nhan_bieu_do, (r.n_benh_nhan, r.auroc), xytext=(dx_, dy_), textcoords="offset points", fontsize=9.5, color=NAVY, ha=ha_)
    if pd.notna(r.auroc_logistic) and str(r.auroc_logistic) != "":
        ax.scatter(r.n_benh_nhan, float(r.auroc_logistic), s=70, facecolor="white", edgecolor=NAVY, lw=1.6, zorder=3)
ax.scatter([], [], s=70, facecolor="white", edgecolor=NAVY, lw=1.6, label="Logistic trong cùng nghiên cứu")
ax.scatter([], [], s=90, color=NAVY, label="Mô hình tốt nhất của nghiên cứu")
ax.legend(frameon=False, fontsize=9, loc="lower right")
for m, c in [("M2", TEAL), ("M0", GREY)]:
    ax.scatter(64, J["hieu_nang"][m]["auroc"], s=130, color=c, marker="D", zorder=4)
    ax.annotate(f"Nhóm 6 – {m} (n=64)", (64, J["hieu_nang"][m]["auroc"]), xytext=(10, -4), textcoords="offset points", fontsize=10, color=c, fontweight="bold")
ax.axhline(.5, ls=":", color=GREY); ax.set_xscale("log"); ax.set_xlim(30, 2e6); ax.set_ylim(.45, 1.0)
ax.set_xlabel("Số bệnh nhân / lượt (thang log)"); ax.set_ylabel("AUROC")
fig.tight_layout(); fig.savefig(FIG / "h14_so_sanh_nghien_cuu.png"); plt.close(fig)

# ---------------------------------------------------------------- Lưu
J["moi_truong"] = {"python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__,
                   "scikit_learn": sklearn.__version__, "scipy": scipy.__version__, "statsmodels": statsmodels.__version__,
                   "seed": SEED, "C": C, "solver": "lbfgs", "cv": "RepeatedStratifiedKFold(3, 2)", "n_seeds": N_SEEDS}


def clean(o):
    if isinstance(o, dict): return {str(k): clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)): return [clean(v) for v in o]
    if isinstance(o, (np.integer,)): return int(o)
    if isinstance(o, (np.floating, float)): return None if np.isnan(o) else float(o)
    if isinstance(o, np.bool_): return bool(o)
    return o


json.dump(clean(J), open(OUT / "so_lieu_slide.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
log("XONG. Kết quả ở", OUT.relative_to(ROOT))
