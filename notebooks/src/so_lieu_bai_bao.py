"""
so_lieu_bai_bao.py — Gom mọi con số dùng trong bài báo từ reports/ket_qua/ vào một file JSON, kèm bảng minh chứng.

Chạy sau: tong_hop_ket_qua.py, xay_dung_eicu.py, phan_tich_hai_nguon.py, bang1_va_hinh_bai_bao.py
Đầu ra: reports/ket_qua/so_lieu_bai_bao.json  (đọc bởi code/tao_bai_bao.js)
        MINH_CHUNG_BAI_BAO.csv        (khóa ↔ giá trị ↔ file ↔ trường dữ liệu)
Không tính toán lại gì: chỉ đọc kết quả đã có và định dạng.
"""
import csv, json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
R, H2 = ROOT / "reports" / "ket_qua", ROOT / "reports" / "ket_qua" / "hai_nguon"
J = json.load(open(R / "so_lieu_slide.json", encoding="utf-8"))
J2 = json.load(open(H2 / "so_lieu_hai_nguon.json", encoding="utf-8"))
EJ = json.load(open(R / "eicu" / "tom_tat_eicu.json", encoding="utf-8"))
OUT, EV = {}, []


def put(key, value, file, field):
    OUT[key] = value
    EV.append({"khoa": key, "gia_tri": value if not isinstance(value, (list, dict)) else json.dumps(value, ensure_ascii=False), "file_minh_chung": file, "truong_du_lieu": field})


f2 = lambda x: f"{x:.2f}"
f3 = lambda x: f"{x:.3f}"
f4 = lambda x: f"{x:.4f}"
pc = lambda x: f"{x*100:.0f}%"
pc1 = lambda x: f"{x*100:.1f}%"
vn = lambda s: s  # giữ dấu chấm thập phân như trên slide và hình

# ---------------------------------------------------------------- cohort
F_MT, F_EJ, F_LS = "reports/ket_qua/hai_nguon/02_mo_ta_hai_nguon.csv", "reports/ket_qua/eicu/tom_tat_eicu.json", "reports/ket_qua/01_tom_tat_lam_sach_cohort.csv"
MT = J2["mo_ta"]
for src, k in [("MIMIC", "M"), ("eICU", "E"), ("Gộp", "G")]:
    put(f"n{k}", MT[src]["n"], F_MT, f"nguon={src}: n")
    put(f"e{k}", MT[src]["lop_1"], F_MT, f"nguon={src}: lop_1")
    put(f"prev{k}", pc1(MT[src]["ty_le_lop_1"]), F_MT, f"nguon={src}: ty_le_lop_1")
    put(f"ratio{k}", f"{MT[src]['ty_so_0_tren_1']:.1f}", F_MT, f"nguon={src}: ty_so_0_tren_1")
L = J["lam_sach"]
for k in ["n_icu_stays", "n_patients", "n_adult_icu24h_stays", "n_screened_first_icu", "n_early_scr_signal", "n_missing_followup", "n_hadm_rounded_rows"]:
    put("M_" + k, int(L[k]), F_LS, k)
for grp in ["goc", "loc", "lam_sach"]:
    for k, v in EJ[grp].items():
        put(f"E_{grp}_{k}", v, F_EJ, f"{grp}.{k}")
put("E_benh_vien_phan_tich", EJ["phan_tich"]["benh_vien"], F_EJ, "phan_tich.benh_vien")
put("E_lactate_thieu", f"{EJ['phan_tich']['thieu']['lactate_mmol_l_median_first24h']/MT['eICU']['n']*100:.0f}%", F_EJ, "phan_tich.thieu.lactate / n")
put("E_vital_tb", f"{EJ['ban_ghi_trung_vi']['sinh_hieu_0_24h']:.0f}", F_EJ, "ban_ghi_trung_vi.sinh_hieu_0_24h")

# ---------------------------------------------------------------- Bảng 1
T1 = pd.read_csv(H2 / "18_bang1_dac_diem_theo_lop.csv", encoding="utf-8-sig")
put("T1", [{"ten": r.ten, "lop0": r.lop0, "lop1": r.lop1, "thieu": f"{r.thieu_pct:.1f}", "p": "<0.001" if r.p < 0.001 else f"{r.p:.3f}"} for r in T1.itertuples()],
    "reports/ket_qua/hai_nguon/18_bang1_dac_diem_theo_lop.csv", "tất cả các dòng")
put("T1_lactate_thieu", f"{T1.loc[T1.bien == 'lactate_mmol_l_median_first24h', 'thieu_pct'].iloc[0]:.0f}%", "reports/ket_qua/hai_nguon/18_bang1_dac_diem_theo_lop.csv", "bien=lactate: thieu_pct")

# ---------------------------------------------------------------- hiệu năng eICU
F_EC = "reports/ket_qua/hai_nguon/06_eicu_hieu_nang_P0_M0_M3.csv"
EC = J2["eicu_cv"]
put("EC", {k: {"auroc": f3(v["auroc"]), "lo": f2(v["auroc_lo"]), "hi": f2(v["auroc_hi"]), "auprc": f3(v["auprc"]), "brier": f4(v["brier"]),
               "sb": f"{v['scaled_brier_vs_P0']*100:.1f}%", "slope": "–" if v.get("cal_slope") is None or pd.isna(v.get("cal_slope")) else f2(v["cal_slope"]),
               "cint": "–" if v.get("cal_intercept") is None or pd.isna(v.get("cal_intercept")) else f"{v['cal_intercept']:.3f}",
               "lan_lap": "–" if v.get("ty_le_lan_lap_tot_hon_P0") is None or pd.isna(v.get("ty_le_lan_lap_tot_hon_P0")) else pc(v["ty_le_lan_lap_tot_hon_P0"])}
               for k, v in EC.items()}, F_EC, "model, auroc, auroc_lo/hi, auprc, brier, scaled_brier_vs_P0, cal_slope, cal_intercept")
B = J2["eicu_boot"]
F_B = "reports/ket_qua/hai_nguon/07_eicu_bootstrap_KTC.csv"
put("dAUC_lo", f"{B['M2_dAUROC_vs_M0_lo']:+.3f}", F_B, "M2_dAUROC_vs_M0_lo")
put("dAUC_hi", f"{B['M2_dAUROC_vs_M0_hi']:+.3f}", F_B, "M2_dAUROC_vs_M0_hi")
put("M2_P_hon_P0", pc(B["M2_P_tot_hon_P0"]), F_B, "M2_P_tot_hon_P0")
put("dBrier_lo", f"{B['M2_dBrier_vs_P0_lo']:+.4f}", F_B, "M2_dBrier_vs_P0_lo")
put("dBrier_hi", f"{B['M2_dBrier_vs_P0_hi']:+.4f}", F_B, "M2_dBrier_vs_P0_hi")

# ---------------------------------------------------------------- confusion
F_CM = "reports/ket_qua/hai_nguon/10_confusion_va_chi_so.csv"
CF = J2["confusion"]
def cm(key):
    c = CF[key]
    g = lambda x: "–" if x is None or pd.isna(x) else pc(x)
    return {"TP": c["TP"], "FN": c["FN"], "FP": c["FP"], "TN": c["TN"], "acc": g(c["accuracy"]), "prec": g(c["precision"]), "rec": g(c["recall"]),
            "spec": g(c["specificity"]), "npv": g(c["NPV"]), "f1": f2(c["F1"]), "rec_ci": f"{c['recall_lo']*100:.0f}–{c['recall_hi']*100:.0f}%"}
CMX = {k: cm(f"eICU (CV)|{k}|Ngưỡng = tỷ lệ mắc fold train") for k in ["M0", "M1", "M2", "M3"]}
CMX["Luôn đoán 0"] = cm("eICU (CV)|Luôn đoán 0|-")
CMX["M2_05"] = cm("eICU (CV)|M2|Ngưỡng mặc định 0.5")
CMX["MIMIC_M2"] = cm("MIMIC (ngoài)|M2|Ngưỡng = tỷ lệ mắc eICU")
CMX["MIMIC_0"] = cm("MIMIC (ngoài)|Luôn đoán 0|-")
put("CM", CMX, F_CM, "tap, model, nguong")

# ---------------------------------------------------------------- mất cân bằng
put("IMB", [{"cl": r["chien_luoc"], "rec": pc(r["recall"]), "prec": "–" if r["precision"] is None else pc(r["precision"]), "f1": f2(r["F1"]),
             "auroc": f3(r["auroc"]), "brier": f4(r["brier"]), "xs": f2(r["xac_suat_TB"])} for r in J2["mat_can_bang"]],
    "reports/ket_qua/hai_nguon/12_eicu_xu_ly_mat_can_bang.csv", "chien_luoc")

# ---------------------------------------------------------------- gộp, ngoài
F_GP, F_NG = "reports/ket_qua/hai_nguon/08_gop_hai_nguon_hieu_nang.csv", "reports/ket_qua/hai_nguon/09_kiem_dinh_ngoai.csv"
GP = J2["gop"]
put("GP", {k: {"auroc": f3(v["auroc"]), "auprc": f3(v["auprc"]), "brier": f4(v["brier"])} for k, v in GP.items()}, F_GP, "pham_vi|model")
NG = J2["ngoai"]
def ngf(v):
    o = {"auroc": f3(v["auroc"]), "auprc": f3(v["auprc"]), "brier": f4(v["brier"]), "mp": f2(v["mean_pred"])}
    if v.get("auroc_lo") is not None and not pd.isna(v.get("auroc_lo")): o.update(lo=f2(v["auroc_lo"]), hi=f2(v["auroc_hi"]))
    if v.get("cal_intercept") is not None and not pd.isna(v.get("cal_intercept")): o.update(cint=f2(v["cal_intercept"]), slope=f2(v["cal_slope"]))
    if v.get("brier_sau_cap_nhat_intercept") is not None and not pd.isna(v.get("brier_sau_cap_nhat_intercept")): o.update(b_upd=f4(v["brier_sau_cap_nhat_intercept"]))
    return o
NGD = {k: ngf(v) for k, v in NG.items()}
_ng = pd.read_csv(ROOT / F_NG)
for r in _ng.itertuples():
    if not pd.isna(r.brier_sau_cap_nhat_intercept): NGD[f"{r.huong}|{r.model}"]["b_upd"] = f4(r.brier_sau_cap_nhat_intercept)
put("NG", NGD, F_NG, "huong|model (+ brier_sau_cap_nhat_intercept)")

# ---------------------------------------------------------------- MIMIC (bản FINAL đã sửa)
HN = J["hieu_nang"]
put("MIMIC_M2_auroc", f3(HN["M2"]["auroc"]), "reports/ket_qua/03_hieu_nang_P0_M0_M3.csv", "model=M2: auroc")
S = J["seed100"]["M2"]
F_S = "reports/ket_qua/10_100_seed_tom_tat.csv"
put("seed_M2", f"{S['auroc_median']:.2f} [{S['auroc_p05']:.2f}–{S['auroc_p95']:.2f}]", F_S, "M2: auroc_median, p05, p95")
put("seed_M2_hon_P0", pc(S["ty_le_seed_tot_hon_P0"]), F_S, "M2: ty_le_seed_tot_hon_P0")
TS = J["truoc_sau"]
F_TS = "reports/ket_qua/06_truoc_sau_sua_solver.csv"
put("solver_truoc_mp", f2(TS["Trước_M2"]["mean_pred"]), F_TS, "Trước liblinear, M2: mean_pred")
put("solver_sau_mp", f2(TS["Sau_M2"]["mean_pred"]), F_TS, "Sau lbfgs, M2: mean_pred")
put("solver_truoc_sb", f"{TS['Trước_M2']['scaled_brier_vs_p0']*100:+.1f}%", F_TS, "Trước liblinear, M2: scaled_brier_vs_p0")
put("solver_sau_sb", f"{TS['Sau_M2']['scaled_brier_vs_p0']*100:+.1f}%", F_TS, "Sau lbfgs, M2: scaled_brier_vs_p0")

# ---------------------------------------------------------------- đường cong học, độ nhạy
LC = pd.DataFrame(J2["duong_cong_hoc"])
put("LC", {str(int(r.n_train)): {"auroc": f2(r.auroc), "lo": f2(r.auroc_lo), "hi": f2(r.auroc_hi), "ev": f"{r.su_kien:.0f}"} for r in LC[LC.model == "M2"].itertuples()},
    "reports/ket_qua/hai_nguon/14_duong_cong_hoc_tom_tat.csv", "model=M2")
put("DN", {k: {"n": v["n"], "ev": v["events"], "auroc": f3(v["auroc"]), "brier": f4(v["brier"])} for k, v in J2["do_nhay"].items()},
    "reports/ket_qua/hai_nguon/17_eicu_do_nhay.csv", "kich_ban|model")

# ---------------------------------------------------------------- aOR
AO = pd.DataFrame(J2["aor_da_bien"])
put("AOR", {r.bien: {"ten": r.ten, "dv": r.don_vi if isinstance(r.don_vi, str) else "", "or": f2(r.OR), "lo": f2(r.lo), "hi": f2(r.hi),
                     "p": "<0.001" if r.p < 0.001 else f"{r.p:.3f}"} for r in AO.itertuples()},
    "reports/ket_qua/hai_nguon/15_yeu_to_nguy_co_da_bien_gop_MI20.csv", "bien, OR, lo, hi, p")
put("EPV", f"{J2['epv']['EPV']:.1f}", "reports/ket_qua/hai_nguon/so_lieu_hai_nguon.json", "epv.EPV")
put("EPV_k", J2["epv"]["tham_so"], "reports/ket_qua/hai_nguon/so_lieu_hai_nguon.json", "epv.tham_so")

# ---------------------------------------------------------------- phân tích bổ sung (giả định, cỡ mẫu, công bằng, dữ liệu khuyết)
B = R / "bo_sung"
JB = json.load(open(B / "so_lieu_bo_sung.json", encoding="utf-8"))
F_LM, F_KB = "reports/ket_qua/bo_sung/02_kiem_dinh_little_mcar.csv", "reports/ket_qua/bo_sung/03_chi_bao_khuyet_va_ket_cuc.csv"
lm = pd.read_csv(ROOT / F_LM, encoding="utf-8-sig").iloc[0]
put("BS_little", {"d2": f"{lm.d2:.1f}", "df": int(lm.df), "p": "<0.001" if lm.p < 0.001 else f"{lm.p:.3f}"}, F_LM, "pham_vi=Gộp, 9 biến: d2, df, p")
kb = pd.read_csv(ROOT / F_KB, encoding="utf-8-sig").set_index("bien").loc["lactate_mmol_l_median_first24h"]
put("BS_lact", {"or": f2(kb.OR_y_theo_khuyet_hc_nguon), "lo": f2(kb.OR_lo), "hi": f2(kb.OR_hi), "p": f"{kb.p_OR:.3f}"}, F_KB, "bien=lactate: OR_y_theo_khuyet_hc_nguon, OR_lo, OR_hi, p_OR")
F_BT, F_VIF, F_OR, F_RL, F_DET, F_FA = [f"reports/ket_qua/bo_sung/{x}" for x in ["04_box_tidwell.csv", "05_vif.csv", "07_OR_khi_bo_diem_anh_huong.csv", "08_co_mau_riley_2020.csv", "09_OR_phat_hien_duoc_alpha005_luc080.csv", "10_cong_bang_phan_nhom.csv"]]
bt = pd.read_csv(ROOT / F_BT, encoding="utf-8-sig")
put("BS_bt_pmin", f"{bt.p.min():.2f}", F_BT, "min(p)")
put("BS_vif_max", f"{pd.read_csv(ROOT / F_VIF, encoding='utf-8-sig').VIF_max_qua_20_bo.max():.2f}", F_VIF, "max(VIF_max_qua_20_bo)")
ck, hl = JB["gia_dinh"]["cook"], JB["gia_dinh"]["hosmer_lemeshow"]
put("BS_cook", {"max": f"{ck['cook_max']:.3f}", "n_drop": ck["so_diem_bo"]}, "reports/ket_qua/bo_sung/so_lieu_bo_sung.json", "gia_dinh.cook")
put("BS_hl_p", f2(hl["p_trung_vi"]), "reports/ket_qua/bo_sung/so_lieu_bo_sung.json", "gia_dinh.hosmer_lemeshow.p_trung_vi")
od = pd.read_csv(ROOT / F_OR, encoding="utf-8-sig").set_index("bien")
put("BS_or_drop", {b: {"or": f2(od.loc[b].OR_bo_anh_huong), "lo": f2(od.loc[b].lo_bo_anh_huong), "hi": f2(od.loc[b].hi_bo_anh_huong)} for b in ["age_per10", "map_change_second_vs_first"]}, F_OR, "OR_bo_anh_huong, lo, hi")
rl = pd.read_csv(ROOT / F_RL, encoding="utf-8-sig").iloc[0]
put("BS_riley", {"n": int(rl.n_can), "ev": int(rl.su_kien_can)}, F_RL, "dòng 1 (R²Nagelkerke 0.15): n_can, su_kien_can")
dt = pd.read_csv(ROOT / F_DET, encoding="utf-8-sig").set_index(["pham_vi", "bien"])
put("BS_det", {"age_gop": f2(dt.loc[("Gộp", "age_per10")].OR_nho_nhat_phat_hien_duoc), "age_mimic": f2(dt.loc[("MIMIC", "age_per10")].OR_nho_nhat_phat_hien_duoc),
               "vaso_gop": f2(dt.loc[("Gộp", "vasopressor_recorded_first24h")].OR_nho_nhat_phat_hien_duoc)}, F_DET, "OR_nho_nhat_phat_hien_duoc")
fa = pd.read_csv(ROOT / F_FA, encoding="utf-8-sig").set_index(["phan_nhom", "muc"])
fx = lambda k: {"rec": f2(fa.loc[k].recall), "rlo": f2(fa.loc[k].recall_lo), "rhi": f2(fa.loc[k].recall_hi), "auc": f3(fa.loc[k].auroc), "fpr": f2(fa.loc[k].fpr), "oe": f2(fa.loc[k].O_tren_E)}
put("BS_fair", {"lt65": fx(("Nhóm tuổi", "<65")), "ge65": fx(("Nhóm tuổi", "≥65")), "mimic": fx(("Nguồn", "MIMIC"))}, F_FA, "Nhóm tuổi <65, ≥65; Nguồn MIMIC")
dd = fa[fa.index.get_level_values(1).astype(str).str.startswith("Chênh")]
put("BS_fair_diff", {i[0]: {"d": f3(r.auroc), "lo": f3(r.auroc_lo), "hi": f3(r.auroc_hi)} for i, r in dd.iterrows()}, F_FA, "các dòng 'Chênh AUROC'")

# ---------------------------------------------------------------- nghiên cứu đối chiếu
lit = pd.read_csv(ROOT / "data" / "reference" / "nghien_cuu_doi_chieu.csv", encoding="utf-8-sig")
put("LIT", [{"nc": r.nghien_cuu, "dl": r.du_lieu, "n": int(r.n_benh_nhan), "tl": r.ty_le_AKI, "bt": r.bai_toan, "mh": r.mo_hinh,
             "auc_lr": "" if pd.isna(r.auroc_logistic) else f2(r.auroc_logistic), "auc": f2(r.auroc), "kd": r.kiem_dinh, "url": r.nguon} for r in lit.itertuples()],
    "data/reference/nghien_cuu_doi_chieu.csv", "tất cả các dòng")

json.dump(OUT, open(R / "so_lieu_bai_bao.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
with open(ROOT / "claims" / "MINH_CHUNG_BAI_BAO.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=list(EV[0].keys())); w.writeheader(); w.writerows(EV)
print("Đã ghi", len(OUT), "khóa số liệu; minh chứng", len(EV), "dòng")
