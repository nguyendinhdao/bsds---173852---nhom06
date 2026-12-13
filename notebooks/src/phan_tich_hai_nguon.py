"""
phan_tich_hai_nguon.py — Phân tích với HAI nguồn dữ liệu: MIMIC-IV Demo (n=64) và eICU-CRD Demo (n=839).

Chạy (sau tong_hop_ket_qua.py và xay_dung_eicu.py):  python notebooks/src/phan_tich_hai_nguon.py
Đầu ra: reports/ket_qua/hai_nguon/*.csv, reports/ket_qua/hai_nguon/so_lieu_hai_nguon.json, reports/hinh/h15…h26

Các phân tích:
  1. Mô tả hai nguồn: cỡ mẫu, tỷ lệ lớp, dữ liệu thiếu, số bản ghi/bệnh nhân
  2. Kiểm định chéo trong eICU: P0, M0–M3; 5-fold × 10 lần lặp; KTC 95% bằng bootstrap 1.000 lần
  3. Gộp hai nguồn (n=903): kiểm định chéo P0/M0/M2, báo theo từng nguồn
  4. Kiểm định ngoài hai chiều: eICU → MIMIC và MIMIC → eICU
  5. Ngưỡng, confusion matrix, Accuracy/Precision/Recall/F1; 3 cách xử lý mất cân bằng
  6. Đường cong học: AUROC theo cỡ mẫu huấn luyện (eICU)
  7. Yếu tố nguy cơ: logistic đa biến không phạt trên dữ liệu gộp, nội suy đa lần m=20 + quy tắc Rubin
  8. Độ nhạy: loại ESRD/lọc máu mạn; tính RRT 24–72h là sự kiện
Mô hình dự báo giữ nguyên như bản MIMIC: Logistic L2, C=0,25, lbfgs; mọi tiền xử lý fit trong fold train.
"""
import json, warnings
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy.special import logit
from sklearn.experimental import enable_iterative_imputer  # noqa: F401
from sklearn.impute import IterativeImputer, SimpleImputer
from sklearn.linear_model import BayesianRidge, LogisticRegression
from sklearn.metrics import (average_precision_score, brier_score_loss, precision_recall_curve, roc_auc_score, roc_curve)
from sklearn.model_selection import RepeatedStratifiedKFold
from sklearn.preprocessing import StandardScaler

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "reports" / "ket_qua" / "hai_nguon"; OUT.mkdir(parents=True, exist_ok=True)
FIG = ROOT / "reports" / "hinh"
SEED, C, M_IMP = 20261121, 0.25, 5
BASE = ["age_per10", "map_mmhg_median_first24h", "heart_rate_bpm_median_first24h", "bun_mg_dl_median_first24h",
        "lactate_mmol_l_median_first24h", "vasopressor_recorded_first24h"]
DYN = ["map_std_24h", "hr_std_24h", "map_change_second_vs_first"]
CONF = {"P0": (None, None), "M0": (BASE, "median"), "M1": (BASE, "iterative"), "M2": (BASE + DYN, "median"), "M3": (BASE + DYN, "iterative")}
J = {}
log = lambda *a: print(*a, flush=True)

# ------------------------------------------------------------------ dữ liệu (dùng chung với gop_hai_nguon.py)
import sys; sys.path.insert(0, str(Path(__file__).resolve().parent))
from gop_hai_nguon import build_pool, write_pool
pool, jm, ej = build_pool(ROOT)
write_pool(ROOT, pool)

# ------------------------------------------------------------------ 1. mô tả
desc = []
for src, g in pool.groupby("nguon", sort=False):
    r = {"nguon": src, "n": len(g), "lop_1": int(g.y.sum()), "lop_0": int((g.y == 0).sum()), "ty_le_lop_1": g.y.mean(),
         "ty_so_0_tren_1": (g.y == 0).sum() / g.y.sum()}
    r.update({f"thieu_{c}": int(g[c].isna().sum()) for c in BASE + DYN})
    r.update({f"trung_vi_{c}": float(g[c].median()) for c in ["sinh_hieu_0_24h", "MAP_0_24h", "nhip_tim_0_24h", "xet_nghiem_0_24h", "SCr_tong_7d_truoc_den_72h"]})
    desc.append(r)
desc.append({"nguon": "Gộp", "n": len(pool), "lop_1": int(pool.y.sum()), "lop_0": int((pool.y == 0).sum()), "ty_le_lop_1": pool.y.mean(),
             "ty_so_0_tren_1": (pool.y == 0).sum() / pool.y.sum()})
desc = pd.DataFrame(desc); desc.to_csv(OUT / "02_mo_ta_hai_nguon.csv", index=False)
J["mo_ta"] = desc.set_index("nguon").to_dict(orient="index")
log(desc[["nguon", "n", "lop_1", "lop_0", "ty_le_lop_1", "ty_so_0_tren_1"]].round(3).to_string(index=False))


# ------------------------------------------------------------------ hàm chung
def fit_model(train, feat, kind, seed=0, class_weight=None):
    """Trả về hàm dự đoán; toàn bộ tiền xử lý fit trên train."""
    xt = train[feat].astype(float).to_numpy(); ytr = train.y.to_numpy(int)
    parts = []
    for k in range(1 if kind == "median" else M_IMP):
        imp = SimpleImputer(strategy="median", keep_empty_features=True) if kind == "median" else IterativeImputer(
            estimator=BayesianRidge(), max_iter=5, sample_posterior=True, random_state=seed + 137 * k,
            initial_strategy="median", keep_empty_features=True)
        a = imp.fit_transform(xt)
        neg = [j for j, c in enumerate(feat) if c != "map_change_second_vs_first"]
        a[:, neg] = np.maximum(a[:, neg], 0)
        sc = StandardScaler().fit(a)
        kw = {"class_weight": class_weight} if class_weight else {}
        lr = LogisticRegression(C=C, solver="lbfgs", max_iter=2000, **kw).fit(sc.transform(a), ytr)
        parts.append((imp, sc, lr, neg))

    def predict(test):
        xv = test[feat].astype(float).to_numpy(); out = []
        for imp, sc, lr, neg in parts:
            b = imp.transform(xv); b[:, neg] = np.maximum(b[:, neg], 0)
            out.append(lr.predict_proba(sc.transform(b))[:, 1])
        return np.mean(out, axis=0)
    return predict


def predict_model(train, test, name, seed=0, class_weight=None):
    feat, kind = CONF[name]
    if feat is None: return np.full(len(test), train.y.mean())
    return fit_model(train, feat, kind, seed, class_weight)(test)


def cv(data, models, n_splits=5, n_rep=10, seed=SEED, strat=None, class_weight=None):
    rows = []
    sk = data.y.astype(str) + (data[strat].astype(str) if strat else "")
    for sid, (tr, te) in enumerate(RepeatedStratifiedKFold(n_splits=n_splits, n_repeats=n_rep, random_state=seed).split(data, sk)):
        train, test = data.iloc[tr], data.iloc[te]
        for mname in models:
            p = predict_model(train, test, mname, seed + sid * 37, class_weight)
            rows.append(pd.DataFrame({"idx": test.index, "y": test.y.values, "model": mname, "rep": sid // n_splits,
                                      "p": p, "thr": train.y.mean()}))
    pr = pd.concat(rows)
    avg = pr.groupby(["idx", "y", "model"], as_index=False).agg(p=("p", "mean"), thr=("thr", "mean"))
    return pr, avg


def calib(y, p):
    lp = logit(np.clip(p, 1e-5, 1 - 1e-5))
    f = sm.GLM(y, sm.add_constant(lp), family=sm.families.Binomial()).fit()
    f2 = sm.GLM(y, np.ones((len(y), 1)), family=sm.families.Binomial(), offset=lp).fit()
    return float(f.params[1]), float(f.bse[1]), float(f2.params[0])


def metrics(y, p, p0brier=None):
    sl, se, ci = calib(y, p) if np.std(p) > 0.01 else (np.nan, np.nan, np.nan)
    r = {"n": len(y), "events": int(y.sum()), "auroc": roc_auc_score(y, p) if np.std(p) > 1e-9 else 0.5,
         "auprc": average_precision_score(y, p), "brier": brier_score_loss(y, p), "mean_pred": float(np.mean(p)),
         "cal_slope": sl, "cal_slope_se": se, "cal_intercept": ci}
    if p0brier: r["scaled_brier_vs_P0"] = 1 - r["brier"] / p0brier
    return r


def boot_ci(y, preds, ref="M0", base="P0", B=1000, seed=SEED):
    """Bootstrap ghép cặp trên dự đoán ngoài fold: KTC cho AUROC/AUPRC/Brier và chênh lệch."""
    rng = np.random.default_rng(seed); rec = []
    n = len(y)
    for b in range(B):
        i = rng.integers(0, n, n); yy = y[i]
        if yy.min() == yy.max(): continue
        r = {"b": b}
        for k, p in preds.items():
            pp = p[i]
            r[f"{k}_auroc"] = roc_auc_score(yy, pp) if k != "P0" else 0.5
            r[f"{k}_auprc"] = average_precision_score(yy, pp); r[f"{k}_brier"] = brier_score_loss(yy, pp)
        rec.append(r)
    d = pd.DataFrame(rec); out = {}
    for k in preds:
        for s_ in ["auroc", "auprc", "brier"]:
            out[f"{k}_{s_}_lo"], out[f"{k}_{s_}_hi"] = d[f"{k}_{s_}"].quantile([.025, .975])
        if k not in (ref, base):
            dd = d[f"{k}_auroc"] - d[f"{ref}_auroc"]; out[f"{k}_dAUROC_vs_{ref}_lo"], out[f"{k}_dAUROC_vs_{ref}_hi"] = dd.quantile([.025, .975])
        if k != base:
            db = d[f"{base}_brier"] - d[f"{k}_brier"]; out[f"{k}_dBrier_vs_{base}_lo"], out[f"{k}_dBrier_vs_{base}_hi"] = db.quantile([.025, .975])
            out[f"{k}_P_tot_hon_{base}"] = float((db > 0).mean())
    return out


def wilson(k, n, z=1.959964):
    if n == 0: return (np.nan, np.nan, np.nan)
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return p, max(0, c - h), min(1, c + h)


def cls(y, yhat):
    tp = int(((yhat == 1) & (y == 1)).sum()); fn = int(((yhat == 0) & (y == 1)).sum())
    fp = int(((yhat == 1) & (y == 0)).sum()); tn = int(((yhat == 0) & (y == 0)).sum())
    o = {"TP": tp, "FN": fn, "FP": fp, "TN": tn}
    for nm, k, n in [("recall", tp, tp + fn), ("specificity", tn, tn + fp), ("precision", tp, tp + fp), ("NPV", tn, tn + fn), ("accuracy", tp + tn, len(y))]:
        o[nm], o[nm + "_lo"], o[nm + "_hi"] = wilson(k, n)
    o["F1"] = 0 if tp == 0 else 2 * o["precision"] * o["recall"] / (o["precision"] + o["recall"])
    return o


MODELS = ["P0", "M0", "M1", "M2", "M3"]
# ------------------------------------------------------------------ 2. CV trong eICU
log("2. CV eICU 5-fold × 10 ...")
E = pool[pool.nguon == "eICU"].reset_index(drop=True)
prE, avE = cv(E, MODELS)
prE.to_csv(OUT / "03_eicu_du_doan_theo_luot.csv", index=False); avE.to_csv(OUT / "04_eicu_du_doan_trung_binh.csv", index=False)
yE = E.y.to_numpy(int)
P = {k: avE[avE.model == k].sort_values("idx").p.to_numpy() for k in MODELS}
TH_E = {k: avE[avE.model == k].sort_values("idx").thr.to_numpy() for k in MODELS}
p0b = brier_score_loss(yE, P["P0"])
perfE = pd.DataFrame([{"model": k, **metrics(yE, P[k], p0b)} for k in MODELS])
ciE = boot_ci(yE, P)
for k in MODELS:
    for s_ in ["auroc", "auprc", "brier"]:
        perfE.loc[perfE.model == k, f"{s_}_lo"] = ciE[f"{k}_{s_}_lo"]; perfE.loc[perfE.model == k, f"{s_}_hi"] = ciE[f"{k}_{s_}_hi"]
# phân bố theo lần lặp
reps = prE.groupby(["rep", "model"]).apply(lambda g: pd.Series({"auroc": roc_auc_score(g.y, g.p) if g.model.iloc[0] != "P0" else .5,
                                                               "brier": brier_score_loss(g.y, g.p)})).reset_index()
reps.to_csv(OUT / "05_eicu_chi_so_theo_lan_lap.csv", index=False)
wideb = reps.pivot(index="rep", columns="model", values="brier")
for k in MODELS[1:]:
    perfE.loc[perfE.model == k, "ty_le_lan_lap_tot_hon_P0"] = float((wideb[k] < wideb["P0"]).mean())
perfE.to_csv(OUT / "06_eicu_hieu_nang_P0_M0_M3.csv", index=False)
pd.DataFrame([ciE]).T.rename(columns={0: "gia_tri"}).to_csv(OUT / "07_eicu_bootstrap_KTC.csv")
J["eicu_cv"] = perfE.set_index("model").to_dict(orient="index"); J["eicu_boot"] = ciE
log(perfE[["model", "auroc", "auroc_lo", "auroc_hi", "auprc", "brier", "scaled_brier_vs_P0", "cal_slope", "cal_intercept"]].round(3).to_string(index=False))

# ------------------------------------------------------------------ 3. gộp hai nguồn
log("3. CV gộp ...")
pool_r = pool.reset_index(drop=True)
prG, avG = cv(pool_r, ["P0", "M0", "M2"], strat="nguon")
avG = avG.merge(pool_r[["nguon"]], left_on="idx", right_index=True)
gp = []
for scope, g in [("Gộp", avG)] + list(avG.groupby("nguon")):
    b0 = brier_score_loss(g[g.model == "P0"].y, g[g.model == "P0"].p)
    for k in ["P0", "M0", "M2"]:
        t = g[g.model == k]; gp.append({"pham_vi": scope, "model": k, **metrics(t.y.to_numpy(int), t.p.to_numpy(), b0)})
gp = pd.DataFrame(gp); gp.to_csv(OUT / "08_gop_hai_nguon_hieu_nang.csv", index=False)
J["gop"] = {f"{r.pham_vi}|{r.model}": {"auroc": r.auroc, "auprc": r.auprc, "brier": r.brier, "n": r.n, "events": r.events} for r in gp.itertuples()}
log(gp[["pham_vi", "model", "n", "events", "auroc", "auprc", "brier"]].round(3).to_string(index=False))

# ------------------------------------------------------------------ 4. kiểm định ngoài
log("4. kiểm định ngoài ...")
M = pool[pool.nguon == "MIMIC"].reset_index(drop=True)
ext, ext_pred = [], {}
for name, tr, te in [("eICU → MIMIC", E, M), ("MIMIC → eICU", M, E)]:
    b0 = brier_score_loss(te.y, np.full(len(te), tr.y.mean()))
    pp = {}
    for k in ["P0", "M0", "M2"]:
        p = predict_model(tr, te, k, SEED); pp[k] = p
        r = {"huong": name, "model": k, "thr": tr.y.mean(), **metrics(te.y.to_numpy(int), p, b0)}
        if k != "P0":
            # cập nhật hệ số chặn theo tỷ lệ mắc nơi áp dụng (hiệu chỉnh lại đơn giản, chỉ để tham khảo)
            off = r["cal_intercept"]; p2 = 1 / (1 + np.exp(-(logit(np.clip(p, 1e-5, 1 - 1e-5)) + off)))
            r["brier_sau_cap_nhat_intercept"] = brier_score_loss(te.y, p2)
        ext.append(r)
    ci = boot_ci(te.y.to_numpy(int), pp, seed=SEED + 1)
    for k in ["M0", "M2"]:
        ext[-3 + ["P0", "M0", "M2"].index(k)].update({"auroc_lo": ci[f"{k}_auroc_lo"], "auroc_hi": ci[f"{k}_auroc_hi"]})
    ext_pred[name] = (te.y.to_numpy(int), pp, tr.y.mean())
ext = pd.DataFrame(ext); ext.to_csv(OUT / "09_kiem_dinh_ngoai.csv", index=False)
J["ngoai"] = {f"{r.huong}|{r.model}": {k: getattr(r, k) for k in ["n", "events", "auroc", "auprc", "brier", "mean_pred", "cal_slope", "cal_intercept"]}
              | ({"auroc_lo": r.auroc_lo, "auroc_hi": r.auroc_hi} if r.model != "P0" else {}) for r in ext.itertuples()}
log(ext[["huong", "model", "n", "events", "auroc", "auroc_lo", "auroc_hi", "brier", "mean_pred", "cal_slope", "cal_intercept"]].round(3).to_string(index=False))

# ------------------------------------------------------------------ 5. ngưỡng & confusion
log("5. confusion ...")
cm = []
for k in ["M0", "M1", "M2", "M3"]:
    for rule, t in [("Ngưỡng = tỷ lệ mắc fold train", TH_E[k]), ("Ngưỡng mặc định 0.5", np.full(len(yE), .5))]:
        cm.append({"tap": "eICU (CV)", "model": k, "nguong": rule, **cls(yE, (P[k] >= t).astype(int))})
cm.append({"tap": "eICU (CV)", "model": "Luôn đoán 0", "nguong": "-", **cls(yE, np.zeros(len(yE), int))})
ym, ppm, thr = ext_pred["eICU → MIMIC"]
for k in ["M0", "M2"]:
    cm.append({"tap": "MIMIC (ngoài)", "model": k, "nguong": "Ngưỡng = tỷ lệ mắc eICU", **cls(ym, (ppm[k] >= thr).astype(int))})
cm.append({"tap": "MIMIC (ngoài)", "model": "Luôn đoán 0", "nguong": "-", **cls(ym, np.zeros(len(ym), int))})
cm = pd.DataFrame(cm); cm.to_csv(OUT / "10_confusion_va_chi_so.csv", index=False)
J["confusion"] = {f"{r['tap']}|{r['model']}|{r['nguong']}": {k: v for k, v in r.items() if k not in ("tap", "model", "nguong")} for r in cm.to_dict(orient="records")}
log(cm[["tap", "model", "nguong", "TP", "FN", "FP", "TN", "accuracy", "precision", "recall", "specificity", "F1"]].round(3).to_string(index=False))
outE = E[["subject_id", "stay_id", "y"]].copy(); outE["xac_suat_M2"] = P["M2"]; outE["nguong"] = TH_E["M2"]
outE["du_doan"] = (outE.xac_suat_M2 >= outE.nguong).astype(int)
outE.sort_values("xac_suat_M2", ascending=False).to_csv(OUT / "11_eicu_dau_ra_M2_theo_benh_nhan.csv", index=False)

# mất cân bằng lớp (eICU, M2)
log("   mất cân bằng ...")
_, avW = cv(E, ["M2"], class_weight="balanced")
pw = avW.sort_values("idx").p.to_numpy()
imb = []
for nm, p, t in [("Không xử lý, ngưỡng 0.5", P["M2"], .5), ("Dời ngưỡng = tỷ lệ mắc fold train (nhóm chọn)", P["M2"], TH_E["M2"]),
                 ("Trọng số lớp 'balanced', ngưỡng 0.5", pw, .5)]:
    c_ = cls(yE, (p >= t).astype(int))
    imb.append({"chien_luoc": nm, "recall": c_["recall"], "precision": c_["precision"], "F1": c_["F1"], "specificity": c_["specificity"],
                "auroc": roc_auc_score(yE, p), "brier": brier_score_loss(yE, p), "xac_suat_TB": float(p.mean())})
imb = pd.DataFrame(imb); imb.to_csv(OUT / "12_eicu_xu_ly_mat_can_bang.csv", index=False)
J["mat_can_bang"] = imb.to_dict(orient="records")
log(imb.round(3).to_string(index=False))

# ------------------------------------------------------------------ 6. đường cong học
log("6. đường cong học ...")
SIZES = [64, 128, 256, 512, None]
lc = []
for sid, (tr, te) in enumerate(RepeatedStratifiedKFold(n_splits=5, n_repeats=10, random_state=SEED + 7).split(E, E.y)):
    train_full, test = E.iloc[tr], E.iloc[te]
    rng = np.random.default_rng(SEED + sid)
    for n_ in SIZES:
        if n_ is None: train = train_full
        else:
            pos = train_full[train_full.y == 1]; neg = train_full[train_full.y == 0]
            k1 = max(2, int(round(n_ * train_full.y.mean())))
            train = pd.concat([pos.iloc[rng.choice(len(pos), k1, replace=False)], neg.iloc[rng.choice(len(neg), n_ - k1, replace=False)]])
        for k in ["M0", "M2"]:
            p = predict_model(train, test, k, SEED)
            lc.append({"split": sid, "co_mau": n_ if n_ else 0, "n_train": len(train), "su_kien_train": int(train.y.sum()), "model": k,
                       "auroc": roc_auc_score(test.y, p), "brier": brier_score_loss(test.y, p),
                       "brier_P0": brier_score_loss(test.y, np.full(len(test), train.y.mean()))})
lc = pd.DataFrame(lc); lc.to_csv(OUT / "13_duong_cong_hoc_chi_tiet.csv", index=False)
lcs = lc.groupby(["model", "co_mau"]).agg(n_train=("n_train", "mean"), auroc=("auroc", "mean"), auroc_lo=("auroc", lambda v: v.quantile(.1)), auroc_hi=("auroc", lambda v: v.quantile(.9)),
                                          su_kien=("su_kien_train", "mean"), brier=("brier", "mean"), brier_P0=("brier_P0", "mean")).reset_index()
lcs["n_train"] = lcs.n_train.round().astype(int)
lcs.to_csv(OUT / "14_duong_cong_hoc_tom_tat.csv", index=False)
J["duong_cong_hoc"] = lcs.to_dict(orient="records")
log(lcs.round(3).to_string(index=False))

# ------------------------------------------------------------------ 7. yếu tố nguy cơ (đa biến, gộp, MI m=20)
log("7. hồi quy đa biến + MI ...")
UNIT = {"age_per10": ("Tuổi", 1, "mỗi 10 năm"), "map_mmhg_median_first24h": ("MAP", 10, "mỗi 10 mmHg"),
        "heart_rate_bpm_median_first24h": ("Nhịp tim", 10, "mỗi 10 lần/phút"), "bun_mg_dl_median_first24h": ("BUN", 10, "mỗi 10 mg/dL"),
        "lactate_mmol_l_median_first24h": ("Lactate", 1, "mỗi 1 mmol/L"), "vasopressor_recorded_first24h": ("Thuốc vận mạch", 1, "có so với không"),
        "map_std_24h": ("Dao động MAP (SD)", 5, "mỗi 5 mmHg"), "hr_std_24h": ("Dao động nhịp tim (SD)", 5, "mỗi 5 lần/phút"),
        "map_change_second_vs_first": ("ΔMAP 12h sau − 12h đầu", 10, "mỗi 10 mmHg")}


def mi_logit(data, feats, m_imp=20, seed=SEED):
    X = data[feats].astype(float).copy(); X["nguon_eICU"] = (data.nguon == "eICU").astype(float)
    cols = list(X.columns); Xy = X.assign(y=data.y.astype(float))
    est, var = [], []
    for k in range(m_imp):
        imp = IterativeImputer(estimator=BayesianRidge(), max_iter=10, sample_posterior=True, random_state=seed + k)
        Z = pd.DataFrame(imp.fit_transform(Xy), columns=Xy.columns)
        Xd = Z[cols].copy()
        for c in feats: Xd[c] = Xd[c] / UNIT[c][1]
        f = sm.Logit(data.y.astype(int).to_numpy(), sm.add_constant(Xd)).fit(disp=0)
        est.append(f.params.values); var.append(np.diag(f.cov_params().values))
    est, var = np.array(est), np.array(var)
    qbar = est.mean(0); W = var.mean(0); Bv = est.var(0, ddof=1); T = W + (1 + 1 / m_imp) * Bv
    se = np.sqrt(T); z = qbar / se
    from scipy.stats import norm
    names = ["const"] + cols
    return pd.DataFrame({"bien": names, "beta": qbar, "se": se, "OR": np.exp(qbar), "lo": np.exp(qbar - 1.96 * se),
                         "hi": np.exp(qbar + 1.96 * se), "p": 2 * (1 - norm.cdf(np.abs(z)))})


mv = mi_logit(pool, BASE + DYN)
mv["ten"] = [UNIT[c][0] if c in UNIT else ("Nguồn eICU (so với MIMIC)" if c == "nguon_eICU" else c) for c in mv.bien]
mv["don_vi"] = [UNIT[c][2] if c in UNIT else "" for c in mv.bien]
mv.to_csv(OUT / "15_yeu_to_nguy_co_da_bien_gop_MI20.csv", index=False, encoding="utf-8-sig")
two = mi_logit(pool, ["age_per10", "vasopressor_recorded_first24h"], m_imp=1)
two.to_csv(OUT / "16_hai_bien_gop.csv", index=False)
J["aor_da_bien"] = mv[mv.bien != "const"].to_dict(orient="records"); J["aor_hai_bien_gop"] = two[two.bien != "const"].to_dict(orient="records")
J["epv"] = {"su_kien": int(pool.y.sum()), "tham_so": len(BASE + DYN) + 1, "EPV": pool.y.sum() / (len(BASE + DYN) + 1)}
log(mv[["ten", "OR", "lo", "hi", "p"]].round(3).to_string(index=False))

# ------------------------------------------------------------------ 8. độ nhạy
log("8. độ nhạy ...")
sens = []
for nm, d in [("Chính", E), ("Loại ESRD/lọc máu mạn", E[E.esrd_hoac_loc_mau_man == 0]), ("Tính RRT 24–72h là sự kiện", E.assign(y=np.maximum(E.y, E.rrt_24_72h)))]:
    d = d.reset_index(drop=True)
    _, av = cv(d, ["P0", "M0", "M2"])
    yy = d.y.to_numpy(int); b0 = brier_score_loss(yy, av[av.model == "P0"].sort_values("idx").p)
    for k in ["P0", "M0", "M2"]:
        sens.append({"kich_ban": nm, "model": k, **metrics(yy, av[av.model == k].sort_values("idx").p.to_numpy(), b0)})
sens = pd.DataFrame(sens); sens.to_csv(OUT / "17_eicu_do_nhay.csv", index=False)
J["do_nhay"] = {f"{r.kich_ban}|{r.model}": {"n": r.n, "events": r.events, "auroc": r.auroc, "brier": r.brier} for r in sens.itertuples()}
log(sens[["kich_ban", "model", "n", "events", "auroc", "brier"]].round(3).to_string(index=False))

# ------------------------------------------------------------------ 9. hình
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 12, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#5b6577", "axes.labelcolor": "#1c2b45", "xtick.color": "#3b4558", "ytick.color": "#3b4558"})
RED, TEAL, NAVY, GREY, ORANGE = "#B7202E", "#157982", "#1C2B45", "#8A94A6", "#D9822B"
COL = {"P0": GREY, "M0": NAVY, "M1": "#4A5C80", "M2": TEAL, "M3": RED}

# h15 phân bố lớp hai nguồn
fig, axs = plt.subplots(1, 2, figsize=(8.4, 4.2), dpi=200)
for ax, src in zip(axs, ["MIMIC", "eICU"]):
    g = pool[pool.nguon == src]; n1 = int(g.y.sum()); n0 = len(g) - n1
    ax.pie([n0, n1], colors=[NAVY, RED], startangle=90, counterclock=False, wedgeprops=dict(width=.36, edgecolor="white"))
    ax.text(0, .08, f"{n0}:{n1}", ha="center", fontsize=19, fontweight="bold", color=NAVY)
    ax.text(0, -.2, f"≈ {n0/n1:.1f} : 1", ha="center", fontsize=12, color=GREY)
    ax.set_title(f"{'MIMIC-IV Demo' if src == 'MIMIC' else 'eICU Demo'} (n={len(g)})", fontsize=13, color=NAVY)
    ax.text(0, -1.32, f"Lớp 1: {n1/len(g)*100:.1f}%", ha="center", fontsize=11.5, color=RED)
fig.tight_layout(); fig.savefig(FIG / "h15_phan_bo_lop_hai_nguon.png"); plt.close(fig)

# h16 số bản ghi mỗi bệnh nhân
fig, ax = plt.subplots(figsize=(8.2, 4.0), dpi=200)
cols = ["sinh_hieu_0_24h", "xet_nghiem_0_24h", "SCr_tong_7d_truoc_den_72h"]; labs_ = ["Sinh hiệu (0–24h)", "Xét nghiệm (0–24h)", "Creatinine (−7 ngày → 72h)"]
pos = np.arange(3)
for j, (src, c_) in enumerate([("MIMIC", NAVY), ("eICU", TEAL)]):
    g = pool[pool.nguon == src]
    bp = ax.boxplot([g[c].dropna() for c in cols], positions=pos + (j - .5) * .34, widths=.3, patch_artist=True, showfliers=False,
                    medianprops=dict(color="white", lw=2))
    for b in bp["boxes"]: b.set_facecolor(c_); b.set_alpha(.88)
    for k, c in enumerate(cols):
        ax.text(pos[k] + (j - .5) * .34, g[c].quantile(.75) * 1.75 + 1, f"{g[c].median():.0f}", ha="center", fontsize=10.5, fontweight="bold", color=c_)
ax.set_yscale("log"); ax.set_ylim(.8, 2000); ax.set_xticks(pos, labs_); ax.set_ylabel("Số bản ghi / bệnh nhân (log)")
ax.legend([plt.Rectangle((0, 0), 1, 1, color=NAVY), plt.Rectangle((0, 0), 1, 1, color=TEAL)], ["MIMIC-IV Demo", "eICU Demo (MAP, nhịp tim gộp theo giờ)"],
          frameon=False, loc="upper right", fontsize=10)
fig.tight_layout(); fig.savefig(FIG / "h16_ban_ghi_hai_nguon.png"); plt.close(fig)

# h17 đặc trưng theo lớp (gộp)
lab_f = [("age_per10", "Tuổi (×10 năm)"), ("map_mmhg_median_first24h", "MAP (mmHg)"), ("heart_rate_bpm_median_first24h", "Nhịp tim"),
         ("bun_mg_dl_median_first24h", "BUN (mg/dL)"), ("lactate_mmol_l_median_first24h", "Lactate (mmol/L)"),
         ("map_std_24h", "SD MAP"), ("hr_std_24h", "SD nhịp tim"), ("map_change_second_vs_first", "ΔMAP 12h")]
fig, axs = plt.subplots(2, 5, figsize=(13, 5.2), dpi=200)
for a_, (c, lab) in zip(axs.flat, lab_f):
    d0, d1 = pool.loc[pool.y == 0, c].dropna(), pool.loc[pool.y == 1, c].dropna()
    bp = a_.boxplot([d0, d1], widths=.55, patch_artist=True, showfliers=False, medianprops=dict(color="white", lw=2))
    for b, cc in zip(bp["boxes"], [NAVY, RED]): b.set_facecolor(cc); b.set_alpha(.85)
    a_.set_xticks([1, 2], ["Lớp 0", "Lớp 1"]); a_.set_title(lab, fontsize=11.5, color=NAVY)
for a_, (c, lab) in zip(axs.flat[8:], [("vasopressor_recorded_first24h", "Có vận mạch (%)"), ("sex", "Nữ (%)")]):
    v = [(pool.loc[pool.y == k, c] == ("F" if c == "sex" else 1)).mean() * 100 for k in [0, 1]]
    a_.bar([1, 2], v, color=[NAVY, RED], width=.55); a_.set_ylim(0, max(v) * 1.35)
    for x_, vv in zip([1, 2], v): a_.text(x_, vv + 1, f"{vv:.0f}%", ha="center", fontsize=10.5)
    a_.set_xticks([1, 2], ["Lớp 0", "Lớp 1"]); a_.set_title(lab, fontsize=11.5, color=NAVY)
fig.tight_layout(); fig.savefig(FIG / "h17_dac_trung_theo_lop_gop.png"); plt.close(fig)

# h18 ROC + PR (eICU CV)
fig, ax = plt.subplots(1, 2, figsize=(11, 4.6), dpi=200)
for k in ["M0", "M2", "M3"]:
    f_, t_, _ = roc_curve(yE, P[k]); pr_, rc_, _ = precision_recall_curve(yE, P[k])
    ax[0].plot(f_, t_, color=COL[k], lw=2.2, label=f"{k}  AUROC {J['eicu_cv'][k]['auroc']:.2f}")
    ax[1].step(rc_, pr_, where="post", color=COL[k], lw=2.2, label=f"{k}  AUPRC {J['eicu_cv'][k]['auprc']:.2f}")
ax[0].plot([0, 1], [0, 1], ls=":", color=GREY, label="Ngẫu nhiên 0.50"); ax[1].axhline(yE.mean(), ls=":", color=GREY, label=f"Ngẫu nhiên {yE.mean():.2f}")
ax[0].set_xlabel("1 − Specificity"); ax[0].set_ylabel("Recall"); ax[0].set_title("Đường ROC – eICU (n=839)", fontsize=13, color=NAVY)
ax[1].set_xlabel("Recall"); ax[1].set_ylabel("Precision"); ax[1].set_title("Đường Precision–Recall – eICU", fontsize=13, color=NAVY)
for a_ in ax: a_.set_xlim(0, 1); a_.set_ylim(0, 1.02)
ax[0].legend(frameon=False, fontsize=10.5, loc="lower right"); ax[1].legend(frameon=False, fontsize=10.5, loc="upper right")
fig.tight_layout(); fig.savefig(FIG / "h18_roc_pr_eicu.png"); plt.close(fig)

# h19 calibration: eICU CV và eICU→MIMIC
fig, axs = plt.subplots(1, 2, figsize=(10, 4.6), dpi=200)
for k in ["M0", "M2"]:
    t = pd.DataFrame({"p": P[k], "y": yE}); t["bin"] = pd.qcut(t.p, 10, labels=False, duplicates="drop")
    b = t.groupby("bin").agg(p=("p", "mean"), o=("y", "mean"))
    axs[0].plot(b.p, b.o, "o-", color=COL[k], lw=2, ms=5, label=f"{k}  Brier {J['eicu_cv'][k]['brier']:.3f}")
    t = pd.DataFrame({"p": ppm[k], "y": ym}); t["bin"] = pd.qcut(t.p, 4, labels=False, duplicates="drop")
    b = t.groupby("bin").agg(p=("p", "mean"), o=("y", "mean"))
    axs[1].plot(b.p, b.o, "o-", color=COL[k], lw=2, ms=6, label=f"{k}  Brier {J['ngoai'][f'eICU → MIMIC|{k}']['brier']:.3f}")
axs[0].axhline(yE.mean(), ls=":", color=RED, label=f"P0  Brier {J['eicu_cv']['P0']['brier']:.3f}")
axs[1].axhline(ym.mean(), ls=":", color=RED, label=f"Tỷ lệ MIMIC {ym.mean():.2f}")
for a_, ttl, mx in zip(axs, ["Kiểm định chéo eICU (10 nhóm)", "Kiểm định ngoài eICU → MIMIC (4 nhóm)"], [.6, .6]):
    a_.plot([0, mx], [0, mx], ls="--", color=GREY, label="Hoàn hảo"); a_.set_xlim(0, mx); a_.set_ylim(0, mx)
    a_.set_xlabel("Xác suất dự đoán TB"); a_.set_ylabel("Tỷ lệ thực tế"); a_.set_title(ttl, fontsize=12.5, color=NAVY); a_.legend(frameon=False, fontsize=9.5, loc="upper left")
fig.tight_layout(); fig.savefig(FIG / "h19_calibration_hai_nguon.png"); plt.close(fig)

# h20 confusion eICU M2 + MIMIC ngoài M2
fig, axs = plt.subplots(1, 2, figsize=(9.6, 4.3), dpi=200)
for ax, key, ttl in zip(axs, ["eICU (CV)|M2|Ngưỡng = tỷ lệ mắc fold train", "MIMIC (ngoài)|M2|Ngưỡng = tỷ lệ mắc eICU"],
                        ["eICU – kiểm định chéo", "MIMIC – kiểm định ngoài"]):
    r = J["confusion"][key]; mat = np.array([[r["TP"], r["FN"]], [r["FP"], r["TN"]]])
    colors = [[TEAL, "#E8B4B8"], ["#E8B4B8", "#D5E6E8"]]
    for i in range(2):
        for j_ in range(2):
            ax.add_patch(plt.Rectangle((j_, 1 - i), 1, 1, color=colors[i][j_], ec="white", lw=3))
            ax.text(j_ + .5, 1 - i + .58, str(mat[i, j_]), ha="center", va="center", fontsize=24, fontweight="bold", color="white" if (i, j_) == (0, 0) else NAVY)
            ax.text(j_ + .5, 1 - i + .25, [["TP", "FN"], ["FP", "TN"]][i][j_], ha="center", fontsize=11.5, color="white" if (i, j_) == (0, 0) else NAVY)
    ax.set_xlim(0, 2); ax.set_ylim(0, 2); ax.set_aspect("equal")
    ax.set_xticks([.5, 1.5], ["Dự đoán\nLớp 1", "Dự đoán\nLớp 0"]); ax.set_yticks([1.5, .5], ["Thực tế\nLớp 1", "Thực tế\nLớp 0"])
    ax.tick_params(length=0); [s_.set_visible(False) for s_ in ax.spines.values()]
    ax.set_title(f"M2 · {ttl}", fontsize=12.5, color=NAVY)
fig.tight_layout(); fig.savefig(FIG / "h20_confusion_hai_nguon.png"); plt.close(fig)

# h21 chỉ số phân loại eICU
fig, ax = plt.subplots(figsize=(9, 6.2), dpi=200)
mets = [("accuracy", "Accuracy"), ("precision", "Precision"), ("recall", "Recall"), ("specificity", "Specificity"), ("F1", "F1")]
groups = [(k, f"eICU (CV)|{k}|Ngưỡng = tỷ lệ mắc fold train", COL[k]) for k in ["M0", "M1", "M2", "M3"]] + [("Luôn đoán 0", "eICU (CV)|Luôn đoán 0|-", "#C9CED8")]
wd = .16
for gi, (gname, key, c_) in enumerate(groups):
    vals = [J["confusion"][key][k] if pd.notna(J["confusion"][key][k]) else 0 for k, _ in mets]
    xs = np.arange(5) + (gi - 2) * wd; ax.bar(xs, vals, wd, color=c_, label=gname, edgecolor="white")
    for x_, v in zip(xs, vals): ax.text(x_, v + .012, f"{v*100:.0f}", ha="center", fontsize=8.5, color=NAVY)
ax.set_xticks(np.arange(5), [b for _, b in mets], fontsize=12); ax.set_ylim(0, 1.12); ax.set_yticks([0, .25, .5, .75, 1], ["0", "25", "50", "75", "100"]); ax.set_ylabel("%")
ax.legend(frameon=False, ncol=5, loc="upper center", bbox_to_anchor=(.5, 1.1), fontsize=11)
fig.tight_layout(); fig.savefig(FIG / "h21_chi_so_phan_loai_eicu.png"); plt.close(fig)

# h22 AUROC theo thiết kế đánh giá
rows = [("MIMIC – CV nội bộ\n(n=64)", jm["hieu_nang"]["M2"]["auroc"], None, None, GREY),
        ("eICU – CV nội bộ\n(n=839)", J["eicu_cv"]["M2"]["auroc"], J["eicu_cv"]["M2"]["auroc_lo"], J["eicu_cv"]["M2"]["auroc_hi"], TEAL),
        ("Gộp – CV\n(n=903)", J["gop"]["Gộp|M2"]["auroc"], None, None, NAVY),
        ("Ngoài: eICU → MIMIC", J["ngoai"]["eICU → MIMIC|M2"]["auroc"], J["ngoai"]["eICU → MIMIC|M2"]["auroc_lo"], J["ngoai"]["eICU → MIMIC|M2"]["auroc_hi"], RED),
        ("Ngoài: MIMIC → eICU", J["ngoai"]["MIMIC → eICU|M2"]["auroc"], J["ngoai"]["MIMIC → eICU|M2"]["auroc_lo"], J["ngoai"]["MIMIC → eICU|M2"]["auroc_hi"], ORANGE)]
fig, ax = plt.subplots(figsize=(7.6, 4.6), dpi=200)
for i, (lab, v, lo, hi, c_) in enumerate(rows[::-1]):
    ax.barh(i, v - .5, left=.5, color=c_, height=.58, alpha=.9)
    if lo is not None: ax.plot([lo, hi], [i, i], color="black", lw=1.6); ax.plot([lo, lo], [i - .12, i + .12], color="black", lw=1.6); ax.plot([hi, hi], [i - .12, i + .12], color="black", lw=1.6)
    ax.text(max(v, hi or v) + .012, i, f"{v:.2f}" + (f"  [{lo:.2f}–{hi:.2f}]" if lo is not None else ""), va="center", fontsize=11)
ax.set_yticks(range(5), [r[0] for r in rows[::-1]], fontsize=10.5); ax.set_xlim(.4, 1.0); ax.axvline(.5, color=GREY, ls=":")
ax.set_xlabel("AUROC của M2 (KTC 95% bootstrap)")
fig.tight_layout(); fig.savefig(FIG / "h22_auroc_theo_thiet_ke.png"); plt.close(fig)

# h23 đường cong học
fig, ax = plt.subplots(figsize=(7.4, 4.4), dpi=200)
for k in ["M0", "M2"]:
    t = lcs[lcs.model == k].sort_values("n_train")
    ax.plot(t.n_train, t.auroc, "o-", color=COL[k], lw=2.3, ms=7, label=k)
    if k == "M2": ax.fill_between(t.n_train, t.auroc_lo, t.auroc_hi, color=COL[k], alpha=.10, label="M2: khoảng 10–90% giữa các lần chia")
    for x_, v, ev in zip(t.n_train, t.auroc, t.su_kien):
        if k == "M2": ax.text(x_, v + .025, f"{v:.2f}\n({ev:.0f} ca)", ha="center", fontsize=9.5, color=TEAL)
ax.axhline(.5, ls=":", color=GREY); ax.set_xscale("log"); ax.set_xticks(sorted(lcs.n_train.unique()), [str(v) for v in sorted(lcs.n_train.unique())])
ax.set_xlabel("Số bệnh nhân dùng để huấn luyện (eICU)"); ax.set_ylabel("AUROC trên fold test"); ax.set_ylim(.4, .85)
ax.legend(frameon=False, loc="lower right"); ax.set_title("AUROC theo số bệnh nhân huấn luyện", fontsize=12.5, color=NAVY)
fig.tight_layout(); fig.savefig(FIG / "h23_duong_cong_hoc.png"); plt.close(fig)

# h24 forest đa biến
f_ = mv[mv.bien != "const"].iloc[::-1].reset_index(drop=True)
fig, ax = plt.subplots(figsize=(8.6, 5.0), dpi=200)
for i, r in f_.iterrows():
    sig = r.lo > 1 or r.hi < 1; c_ = RED if sig else NAVY
    ax.plot([r.lo, r.hi], [i, i], color=c_, lw=2.2); ax.scatter(r.OR, i, s=55, color=c_, zorder=3)
    ax.text(1.02, i, f"{r.OR:.2f} [{r.lo:.2f}; {r.hi:.2f}]  p={r.p:.3f}" if r.p < .01 else f"{r.OR:.2f} [{r.lo:.2f}; {r.hi:.2f}]  p={r.p:.2f}",
            va="center", fontsize=10, transform=ax.get_yaxis_transform(), color=c_)
ax.axvline(1, ls="--", color=GREY); ax.set_xscale("log"); ax.set_yticks(range(len(f_)), [f"{a} ({b})" if b else a for a, b in zip(f_.ten, f_.don_vi)], fontsize=10)
ax.set_xticks([.25, .5, 1, 2, 4], ["0.25", "0.5", "1", "2", "4"]); ax.minorticks_off(); ax.set_xlim(.2, 6); ax.set_xlabel("aOR (thang log)")
fig.subplots_adjust(left=.36, right=.68, top=.97, bottom=.12); fig.savefig(FIG / "h24_forest_da_bien_gop.png"); plt.close(fig)

# h25 so sánh nghiên cứu (cập nhật)
lit = pd.read_csv(ROOT / "data" / "reference" / "nghien_cuu_doi_chieu.csv", encoding="utf-8-sig")
fig, ax = plt.subplots(figsize=(7.4, 4.4), dpi=200)
OFF = {"Qian": (-10, 10, "right"), "Koyner": (8, 8, "left"), "Zimmerman": (-10, 9, "right"), "Mohamadlou": (0, -18, "center")}
for r in lit.itertuples():
    ax.scatter(r.n_benh_nhan, r.auroc, s=90, color=NAVY, zorder=3)
    dx_, dy_, ha_ = next(v for kk, v in OFF.items() if r.nhan_bieu_do.startswith(kk))
    ax.annotate(r.nhan_bieu_do, (r.n_benh_nhan, r.auroc), xytext=(dx_, dy_), textcoords="offset points", fontsize=9.5, color=NAVY, ha=ha_)
    if pd.notna(r.auroc_logistic) and str(r.auroc_logistic) != "":
        ax.scatter(r.n_benh_nhan, float(r.auroc_logistic), s=70, facecolor="white", edgecolor=NAVY, lw=1.6, zorder=3)
for n_, v, lab, c_, dx, dy, ha in [(64, jm["hieu_nang"]["M2"]["auroc"], "Nhóm 6 – MIMIC (n=64)", GREY, -6, -20, "left"),
                                   (839, J["eicu_cv"]["M2"]["auroc"], "Nhóm 6 – eICU (n=839)", TEAL, 0, 16, "center"),
                                   (903, J["gop"]["Gộp|M2"]["auroc"], "Nhóm 6 – gộp (n=903)", RED, 10, -16, "left")]:
    ax.scatter(n_, v, s=120, color=c_, marker="D", zorder=4)
    ax.annotate(lab, (n_, v), xytext=(dx, dy), textcoords="offset points", fontsize=9.5, color=c_, fontweight="bold", ha=ha)
ax.scatter([], [], s=70, facecolor="white", edgecolor=NAVY, lw=1.6, label="Logistic trong cùng nghiên cứu")
ax.scatter([], [], s=90, color=NAVY, label="Mô hình tốt nhất của nghiên cứu")
ax.legend(frameon=False, fontsize=9, loc="lower right")
ax.axhline(.5, ls=":", color=GREY); ax.set_xscale("log"); ax.set_xlim(30, 2e6); ax.set_ylim(.45, 1.0)
ax.set_xlabel("Số bệnh nhân / lượt (thang log)"); ax.set_ylabel("AUROC")
fig.tight_layout(); fig.savefig(FIG / "h25_so_sanh_nghien_cuu_hai_nguon.png"); plt.close(fig)


def clean(o):
    if isinstance(o, dict): return {str(k): clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)): return [clean(v) for v in o]
    if isinstance(o, np.integer): return int(o)
    if isinstance(o, (np.floating, float)): return None if np.isnan(o) else float(o)
    if isinstance(o, np.bool_): return bool(o)
    return o


J["eicu_xay_dung"] = ej
json.dump(clean(J), open(OUT / "so_lieu_hai_nguon.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
log("XONG.")
