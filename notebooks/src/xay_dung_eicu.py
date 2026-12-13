"""
xay_dung_eicu.py — Dựng cohort, nhãn và 9 đặc trưng từ eICU Collaborative Research Database Demo v2.0.1,
theo ĐÚNG tiêu chí và cách gán nhãn đã dùng cho MIMIC-IV Demo (phan_tich_aki_scr.py của nhóm).

Chạy:  python notebooks/src/xay_dung_eicu.py
Đầu vào: data/raw/eicu_demo_2.0.1/*.csv.gz (bản gốc PhysioNet, kiểm tra SHA256 trước khi dùng)
Đầu ra : reports/ket_qua/eicu/*.csv, reports/ket_qua/eicu/tom_tat_eicu.json

Quy ước tương đương với MIMIC:
  • Lấy lượt ICU đầu tiên của mỗi bệnh nhân (uniquepid), rồi giữ người ≥18 tuổi, nằm ICU ≥24 giờ.
  • Chuỗi SCr toàn viện: gộp xét nghiệm của mọi lượt ICU trong cùng lần nhập viện, quy về giờ so với lúc vào ICU chỉ mục,
    cửa sổ −168h → 72h, lọc 0,1–20 mg/dL, bỏ trùng (thời điểm, giá trị).
  • Cờ SCr tại mỗi lần đo: tăng ≥0,3 so với min 48h trước HOẶC ≥1,5 lần min 7 ngày trước.
  • Loại tăng SCr trước giờ 24 và ca không có SCr giờ 24–72; y = có cờ trong giờ 24–72.
  • Đặc trưng 0–24h: tuổi, MAP (ưu tiên động mạch, nếu không có dùng không xâm lấn), nhịp tim, BUN, lactate, vận mạch
    (norepinephrine, phenylephrine, vasopressin, epinephrine, dopamine), SD MAP, SD nhịp tim, ΔMAP 12h sau − 12h đầu.
  • Khác biệt cần lưu ý: vitalPeriodic của eICU ghi mỗi 5 phút → gộp thành trung vị mỗi giờ để gần với tần suất ghi của MIMIC.
"""
import hashlib, json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "data" / "raw" / "eicu_demo_2.0.1"
OUT = ROOT / "reports" / "ket_qua" / "eicu"; OUT.mkdir(parents=True, exist_ok=True)
J = {}

# ------------------------------------------------------------ 0. Kiểm tra toàn vẹn file gốc
sums = dict(l.split()[::-1] for l in open(SRC / "SHA256SUMS.txt") if l.strip())
chk = {}
for f in sorted(SRC.glob("*.csv.gz")):
    chk[f.name] = hashlib.sha256(f.read_bytes()).hexdigest() == sums.get(f.name)
assert all(chk.values()), chk
J["sha256_khop_PhysioNet"] = chk
rd = lambda n, **k: pd.read_csv(SRC / f"{n}.csv.gz", **k)
J["so_dong_bang_goc"] = {n: int(sum(1 for _ in __import__("gzip").open(SRC / f"{n}.csv.gz", "rt")) - 1)
                         for n in ["patient", "lab", "vitalPeriodic", "vitalAperiodic", "infusiondrug", "treatment", "diagnosis", "pastHistory", "hospital"]}

# ------------------------------------------------------------ 1. Bệnh nhân, lượt ICU đầu tiên, tiêu chí
pt = rd("patient")
J["goc"] = {"luot_ICU": len(pt), "benh_nhan": int(pt.uniquepid.nunique()), "lan_nhap_vien": int(pt.patienthealthsystemstayid.nunique()),
            "benh_vien": int(pt.hospitalid.nunique())}
pt["age_num"] = pd.to_numeric(pt.age.replace({"> 89": "90"}), errors="coerce")
first = pt.sort_values(["uniquepid", "hospitaldischargeyear", "patienthealthsystemstayid", "unitvisitnumber", "patientunitstayid"]) \
          .drop_duplicates("uniquepid").copy()
J["goc"]["luot_ICU_dau_tien"] = len(first)
adult = first[first.age_num >= 18]
coh = adult[adult.unitdischargeoffset >= 1440].copy()
J["loc"] = {"sau_tuoi_18": len(adult), "sau_ICU_24h": len(coh)}

# ------------------------------------------------------------ 2. Xét nghiệm
lab_all = rd("lab", usecols=["patientunitstayid", "labresultoffset", "labname", "labresult"])
# Cùng danh mục 19 xét nghiệm mà bản tiền xử lý MIMIC dùng (LAB_LIMITS) — chỉ để đếm số bản ghi/bệnh nhân
SAME_AS_MIMIC = ["creatinine", "BUN", "sodium", "potassium", "lactate", "glucose", "bicarbonate", "albumin", "Hct", "Hgb",
                 "WBC x 1000", "platelets x 1000", "total bilirubin", "chloride", "pH", "calcium", "PT - INR", "ALT (SGPT)", "AST (SGOT)"]
lab = lab_all[lab_all.labname.isin(["creatinine", "BUN", "lactate"])].copy()
lab["labresult"] = pd.to_numeric(lab.labresult, errors="coerce")
LIM = {"creatinine": (0.1, 20), "BUN": (0.1, 250), "lactate": (0, 35)}
n_lab_raw = len(lab)
lab["ok"] = [pd.notna(v) and LIM[n][0] <= v <= LIM[n][1] for n, v in zip(lab.labname, lab.labresult)]
J["lam_sach"] = {"xet_nghiem_3_chi_so": n_lab_raw, "xet_nghiem_loai_ngoai_nguong": int((~lab.ok).sum())}
lab = lab[lab.ok]

# Chuỗi SCr toàn viện: gộp mọi lượt ICU trong cùng lần nhập viện, quy về giờ so với lượt ICU chỉ mục
stays = pt[["patientunitstayid", "patienthealthsystemstayid", "hospitaladmitoffset"]]
scr = lab[lab.labname == "creatinine"].merge(stays, on="patientunitstayid")
scr["phut_tu_nhap_vien"] = scr.labresultoffset - scr.hospitaladmitoffset
idx = coh[["uniquepid", "patientunitstayid", "patienthealthsystemstayid", "hospitaladmitoffset"]].rename(
    columns={"patientunitstayid": "stay_id", "hospitaladmitoffset": "hadm_off_idx"})
tl = scr.merge(idx, on="patienthealthsystemstayid")
tl["hours"] = (tl.phut_tu_nhap_vien + tl.hadm_off_idx) / 60
tl = tl[(tl.hours >= -168) & (tl.hours < 72)].sort_values(["stay_id", "hours", "labresult"]) \
       .drop_duplicates(["stay_id", "hours", "labresult"])
J["lam_sach"]["scr_trong_cua_so"] = len(tl)
J["lam_sach"]["scr_tu_luot_ICU_khac_cung_lan_nhap_vien"] = int((tl.patientunitstayid != tl.stay_id).sum())

rows, detail = [], []
for st, q in tl.groupby("stay_id"):
    h, v = q.hours.to_numpy(), q.labresult.to_numpy()
    flags = []
    for i in range(len(h)):
        prev = (h < h[i]) & (h >= h[i] - 168)
        p48 = prev & (h >= h[i] - 48)
        cr48 = v[p48].min() if p48.any() else np.nan
        cr7 = v[prev].min() if prev.any() else np.nan
        f = (pd.notna(cr48) and v[i] - cr48 >= 0.3 - 1e-9) or (pd.notna(cr7) and cr7 > 0 and v[i] / cr7 >= 1.5 - 1e-9)
        flags.append(bool(f))
        detail.append({"stay_id": st, "hours": h[i], "scr": v[i], "flag": int(f)})
    flags = np.array(flags)
    early, post = h < 24, (h >= 24) & (h < 72)
    rows.append({"stay_id": st, "n_cr_preicu_7d": int(((h >= -168) & (h < 0)).sum()), "n_cr_0_24h": int(((h >= 0) & (h < 24)).sum()),
                 "n_cr_24_72h": int(post.sum()), "early_scr_signal": int(flags[early].any()), "post_scr_signal": int(flags[post].any())})
lab_stat = pd.DataFrame(rows)
pd.DataFrame(detail).to_csv(OUT / "eicu_02_chuoi_scr_va_co_kdigo.csv", index=False)
coh = coh.rename(columns={"patientunitstayid": "stay_id"}).merge(lab_stat, on="stay_id", how="left")
for c in ["n_cr_preicu_7d", "n_cr_0_24h", "n_cr_24_72h", "early_scr_signal", "post_scr_signal"]:
    coh[c] = coh[c].fillna(0).astype(int)
coh["eligible"] = ((coh.n_cr_24_72h > 0) & (coh.early_scr_signal == 0)).astype(int)
J["loc"].update({"tang_som_truoc_24h": int(coh.early_scr_signal.sum()),
                 "thieu_SCr_24_72h": int(((coh.early_scr_signal == 0) & (coh.n_cr_24_72h == 0)).sum()),
                 "phan_tich": int(coh.eligible.sum())})

# ------------------------------------------------------------ 3. Đặc trưng 0–24h
ids = set(coh.stay_id)
w = lambda d, col: d[d.patientunitstayid.isin(ids) & d[col].ge(0) & d[col].lt(1440)]
l24 = w(lab.rename(columns={"labresultoffset": "off"}), "off")
labf = l24.pivot_table(index="patientunitstayid", columns="labname", values="labresult", aggfunc="median") \
          .rename(columns={"BUN": "bun_mg_dl_median_first24h", "lactate": "lactate_mmol_l_median_first24h"})
labn = w(lab_all[lab_all.labname.isin(SAME_AS_MIMIC)].rename(columns={"labresultoffset": "off"}), "off").groupby("patientunitstayid").size().rename("xet_nghiem_0_24h")

vp = rd("vitalPeriodic", usecols=["patientunitstayid", "observationoffset", "heartrate", "systemicmean"])
vp = w(vp, "observationoffset").copy()
va = rd("vitalAperiodic", usecols=["patientunitstayid", "observationoffset", "noninvasivemean"])
va = w(va, "observationoffset").copy()
n_vit_raw = int(vp.heartrate.notna().sum() + vp.systemicmean.notna().sum() + va.noninvasivemean.notna().sum())
vp.loc[~vp.heartrate.between(20, 260), "heartrate"] = np.nan
vp.loc[~vp.systemicmean.between(20, 220), "systemicmean"] = np.nan
va.loc[~va.noninvasivemean.between(20, 220), "noninvasivemean"] = np.nan
n_vit_ok = int(vp.heartrate.notna().sum() + vp.systemicmean.notna().sum() + va.noninvasivemean.notna().sum())
J["lam_sach"].update({"sinh_hieu_0_24h_goc": n_vit_raw, "sinh_hieu_loai_ngoai_nguong": n_vit_raw - n_vit_ok})
# Gộp 5 phút → trung vị mỗi giờ (chuẩn hoá tần suất với MIMIC)
vp["gio"] = vp.observationoffset // 60
hourly = vp.groupby(["patientunitstayid", "gio"])[["heartrate", "systemicmean"]].median().reset_index()
hourly["h"] = hourly.gio + 0.5
va["h"] = va.observationoffset / 60
hr = hourly.dropna(subset=["heartrate"])[["patientunitstayid", "h", "heartrate"]].rename(columns={"heartrate": "v"})
art = hourly.dropna(subset=["systemicmean"])[["patientunitstayid", "h", "systemicmean"]].rename(columns={"systemicmean": "v"})
nib = va.dropna(subset=["noninvasivemean"])[["patientunitstayid", "h", "noninvasivemean"]].rename(columns={"noninvasivemean": "v"})
mp_all = pd.concat([art, nib])
feat = pd.DataFrame({"stay_id": sorted(ids)}).set_index("stay_id")
feat["heart_rate_bpm_median_first24h"] = hr.groupby("patientunitstayid").v.median()
feat["map_mmhg_median_first24h"] = art.groupby("patientunitstayid").v.median().combine_first(nib.groupby("patientunitstayid").v.median())
feat["map_std_24h"] = mp_all.groupby("patientunitstayid").v.apply(lambda s: s.std(ddof=0) if len(s) > 1 else np.nan)
feat["hr_std_24h"] = hr.groupby("patientunitstayid").v.apply(lambda s: s.std(ddof=0) if len(s) > 1 else np.nan)
m0 = mp_all[mp_all.h < 12].groupby("patientunitstayid").v.median(); m1 = mp_all[mp_all.h >= 12].groupby("patientunitstayid").v.median()
feat["map_change_second_vs_first"] = m1 - m0
feat = feat.join(labf[["bun_mg_dl_median_first24h", "lactate_mmol_l_median_first24h"]])
inf = rd("infusiondrug", usecols=["patientunitstayid", "infusionoffset", "drugname", "drugrate"])
inf = w(inf, "infusionoffset")
vaso = inf[inf.drugname.str.contains("norepinephrine|levophed|phenylephrine|neo-synephrine|vasopressin|epinephrine|dopamine", case=False, na=False)
           & ~inf.drugname.str.contains("dobutamine", case=False, na=False)]
vaso = vaso[pd.to_numeric(vaso.drugrate, errors="coerce").fillna(1) > 0]
feat["vasopressor_recorded_first24h"] = feat.index.isin(vaso.patientunitstayid).astype(int)
# số bản ghi mỗi bệnh nhân
feat["sinh_hieu_0_24h"] = pd.concat([art, hr, nib]).groupby("patientunitstayid").size()
feat["MAP_0_24h"] = mp_all.groupby("patientunitstayid").size()
feat["nhip_tim_0_24h"] = hr.groupby("patientunitstayid").size()
feat["xet_nghiem_0_24h"] = labn
feat = feat.reset_index()

# ------------------------------------------------------------ 4. Nhãn phụ: RRT 24–72h, ESRD/lọc máu mạn
tr = rd("treatment")
rrt = tr[tr.treatmentstring.str.contains(r"dialysis\|(?:hemodialysis|C V V)", case=False, na=False)]
rrt = rrt[rrt.patientunitstayid.isin(ids) & rrt.treatmentoffset.between(24 * 60, 72 * 60 - 1)]
dx = rd("diagnosis"); ph = rd("pastHistory")
esrd_ids = set(dx[dx.diagnosisstring.str.contains("ESRD", na=False) | dx.icd9code.fillna("").str.contains(r"585\.6|N18\.6|V45\.11|Z99\.2")].patientunitstayid) \
           | set(ph[ph.pasthistorypath.str.contains("renal failure - hemodialysis|renal failure - peritoneal dialysis", case=False, na=False)].patientunitstayid)

# ------------------------------------------------------------ 5. Ghép, xuất
coh = coh.merge(feat, on="stay_id", how="left")
coh["subject_id"] = coh.uniquepid; coh["hadm_id"] = coh.patienthealthsystemstayid
coh["age_estimated"] = coh.age_num; coh["age_per10"] = coh.age_num / 10
coh["sex"] = coh.gender.map({"Female": "F", "Male": "M"})
coh["rrt_24_72h"] = coh.stay_id.isin(rrt.patientunitstayid).astype(int)
coh["esrd_hoac_loc_mau_man"] = coh.stay_id.isin(esrd_ids).astype(int)
coh["SCr_tong_7d_truoc_den_72h"] = coh.n_cr_preicu_7d + coh.n_cr_0_24h + coh.n_cr_24_72h
coh["nguon"] = "eICU"
coh.to_csv(OUT / "eicu_01_cohort_sang_loc.csv", index=False)
s = coh[coh.eligible == 1].copy(); s["y"] = s.post_scr_signal.astype(int)
keep = ["nguon", "subject_id", "hadm_id", "stay_id", "hospitalid", "age_estimated", "age_per10", "sex", "map_mmhg_median_first24h",
        "heart_rate_bpm_median_first24h", "bun_mg_dl_median_first24h", "lactate_mmol_l_median_first24h", "vasopressor_recorded_first24h",
        "map_std_24h", "hr_std_24h", "map_change_second_vs_first", "n_cr_preicu_7d", "n_cr_0_24h", "n_cr_24_72h", "SCr_tong_7d_truoc_den_72h",
        "sinh_hieu_0_24h", "MAP_0_24h", "nhip_tim_0_24h", "xet_nghiem_0_24h", "rrt_24_72h", "esrd_hoac_loc_mau_man", "y"]
s[keep].to_csv(OUT / "eicu_03_tap_phan_tich.csv", index=False)
FE = ["age_per10", "map_mmhg_median_first24h", "heart_rate_bpm_median_first24h", "bun_mg_dl_median_first24h",
      "lactate_mmol_l_median_first24h", "vasopressor_recorded_first24h", "map_std_24h", "hr_std_24h", "map_change_second_vs_first"]
J["phan_tich"] = {"n": len(s), "su_kien": int(s.y.sum()), "khong_su_kien": int((s.y == 0).sum()), "ty_le": float(s.y.mean()),
                  "benh_vien": int(s.hospitalid.nunique()), "thieu": {c: int(s[c].isna().sum()) for c in FE},
                  "rrt_24_72h": int(s.rrt_24_72h.sum()), "rrt_24_72h_ma_y0": int(((s.rrt_24_72h == 1) & (s.y == 0)).sum()),
                  "esrd": int(s.esrd_hoac_loc_mau_man.sum()), "esrd_y1": int(((s.esrd_hoac_loc_mau_man == 1) & (s.y == 1)).sum())}
J["ban_ghi_trung_vi"] = {c: float(s[c].median()) for c in ["sinh_hieu_0_24h", "MAP_0_24h", "nhip_tim_0_24h", "xet_nghiem_0_24h", "SCr_tong_7d_truoc_den_72h"]}
json.dump(J, open(OUT / "tom_tat_eicu.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=float)
print(json.dumps({k: J[k] for k in ["goc", "loc", "phan_tich", "ban_ghi_trung_vi", "lam_sach"]}, ensure_ascii=False, indent=1, default=float))
