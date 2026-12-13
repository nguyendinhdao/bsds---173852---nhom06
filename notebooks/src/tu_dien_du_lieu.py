"""
tu_dien_du_lieu.py — Sinh data/DATA_DICTIONARY.md từ tên cột THẬT của tập phân tích đã làm sạch.

Chạy (sau phan_tich_bo_sung.py):  python notebooks/src/tu_dien_du_lieu.py
Mỗi cột trong data/processed/tap_phan_tich_gop_903.csv phải có mô tả ở bảng MO_TA bên dưới; thiếu hoặc thừa sẽ báo lỗi.
Kiểu, đơn vị, khoảng giá trị và tỷ lệ khuyết được đọc trực tiếp từ dữ liệu.
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "data" / "processed" / "tap_phan_tich_gop_903.csv"

# cột: (vai trò, đơn vị, mô tả, nguồn gốc MIMIC-IV / eICU)
MO_TA = {
    "nguon": ("định danh nhóm", "—", "Nguồn dữ liệu: MIMIC (MIMIC-IV Demo 2.2) hoặc eICU (eICU-CRD Demo 2.0.1)", "gán khi gộp"),
    "subject_id": ("định danh", "—", "Mã bệnh nhân đã ẩn danh của PhysioNet", "MIMIC: patients.subject_id · eICU: patient.uniquepid"),
    "stay_id": ("định danh", "—", "Mã lượt ICU đầu tiên của bệnh nhân", "MIMIC: icustays.stay_id · eICU: patient.patientunitstayid"),
    "sex": ("biến mô tả (phân nhóm công bằng)", "F/M", "Giới tính ghi trong hồ sơ", "MIMIC: patients.gender · eICU: patient.gender"),
    "y": ("KẾT CỤC", "0/1", "1 nếu trong giờ 24–72 SCr tăng ≥ 0,3 mg/dL so với giá trị nhỏ nhất 48 giờ trước, hoặc ≥ 1,5 lần giá trị nhỏ nhất 7 ngày trước (thành phần creatinine của KDIGO 2012)", "labevents / lab (creatinine)"),
    "esrd_hoac_loc_mau_man": ("biến phân tích độ nhạy", "0/1", "Có bệnh thận giai đoạn cuối hoặc lọc máu mạn (loại ra ở phân tích độ nhạy)", "MIMIC: ICD N18.6/Z99.2 · eICU: diagnosis, pastHistory"),
    "rrt_24_72h": ("biến phân tích độ nhạy", "0/1", "Có điều trị thay thế thận trong giờ 24–72 (tính là sự kiện ở phân tích độ nhạy)", "MIMIC: procedureevents · eICU: treatment"),
    "sinh_hieu_0_24h": ("mô tả chất lượng", "số bản ghi", "Số bản ghi sinh hiệu trong giờ 0–24", "chartevents / vitalPeriodic + vitalAperiodic"),
    "MAP_0_24h": ("mô tả chất lượng", "số bản ghi", "Số bản ghi huyết áp động mạch trung bình trong giờ 0–24", "như trên"),
    "nhip_tim_0_24h": ("mô tả chất lượng", "số bản ghi", "Số bản ghi nhịp tim trong giờ 0–24", "như trên"),
    "xet_nghiem_0_24h": ("mô tả chất lượng", "số bản ghi", "Số kết quả xét nghiệm trong giờ 0–24", "labevents / lab"),
    "SCr_tong_7d_truoc_den_72h": ("mô tả chất lượng", "số bản ghi", "Tổng số giá trị creatinine từ 7 ngày trước ICU đến giờ 72", "labevents / lab"),
    "age_per10": ("ĐẦU VÀO tĩnh", "10 năm", "Tuổi khi vào ICU chia 10 (eICU ghi '> 89' được mã hoá 90)", "MIMIC: anchor_age · eICU: patient.age"),
    "map_mmhg_median_first24h": ("ĐẦU VÀO tĩnh", "mmHg", "Trung vị huyết áp động mạch trung bình giờ 0–24", "chartevents / vitalPeriodic, vitalAperiodic"),
    "heart_rate_bpm_median_first24h": ("ĐẦU VÀO tĩnh", "lần/phút", "Trung vị nhịp tim giờ 0–24", "chartevents / vitalPeriodic"),
    "bun_mg_dl_median_first24h": ("ĐẦU VÀO tĩnh", "mg/dL", "Trung vị ure máu (BUN) giờ 0–24", "labevents / lab"),
    "lactate_mmol_l_median_first24h": ("ĐẦU VÀO tĩnh", "mmol/L", "Trung vị lactate giờ 0–24 (khuyết nhiều, xem docs/02)", "labevents / lab"),
    "vasopressor_recorded_first24h": ("ĐẦU VÀO tĩnh", "0/1", "Có ghi nhận thuốc vận mạch trong giờ 0–24", "inputevents / infusiondrug, treatment"),
    "map_std_24h": ("ĐẦU VÀO động", "mmHg", "Độ lệch chuẩn MAP giờ 0–24", "như MAP"),
    "hr_std_24h": ("ĐẦU VÀO động", "lần/phút", "Độ lệch chuẩn nhịp tim giờ 0–24", "như nhịp tim"),
    "map_change_second_vs_first": ("ĐẦU VÀO động", "mmHg", "ΔMAP = trung vị MAP giờ 12–24 trừ trung vị MAP giờ 0–12 (có thể âm)", "như MAP"),
}

# khoảng giá trị hợp lệ về sinh lý / định nghĩa (dùng để soát ngoại lai; None = không áp dụng)
HOP_LE = {"y": (0, 1), "esrd_hoac_loc_mau_man": (0, 1), "rrt_24_72h": (0, 1), "vasopressor_recorded_first24h": (0, 1),
          "sinh_hieu_0_24h": (0, None), "MAP_0_24h": (0, None), "nhip_tim_0_24h": (0, None), "xet_nghiem_0_24h": (0, None),
          "SCr_tong_7d_truoc_den_72h": (2, None), "age_per10": (1.8, 10.5), "map_mmhg_median_first24h": (20, 200),
          "heart_rate_bpm_median_first24h": (20, 250), "bun_mg_dl_median_first24h": (1, 300),
          "lactate_mmol_l_median_first24h": (0.1, 30), "map_std_24h": (0, 60), "hr_std_24h": (0, 60),
          "map_change_second_vs_first": (-100, 100)}
THANG_DO = {"chuỗi": "Nominal", "nhị phân": "Nominal (nhị phân)", "số nguyên": "Discrete (đếm)", "số thực": "Continuous"}

df = pd.read_csv(SRC, dtype={"subject_id": str})
thieu, thua = set(df.columns) - set(MO_TA), set(MO_TA) - set(df.columns)
assert not thieu and not thua, f"Từ điển không khớp dữ liệu. Cột chưa mô tả: {thieu}; mô tả thừa: {thua}"

lines = ["# Từ điển dữ liệu (Data Dictionary)", "",
         f"Sinh tự động bởi `notebooks/src/tu_dien_du_lieu.py` từ `{SRC.relative_to(ROOT)}` "
         f"({len(df)} bệnh nhân × {df.shape[1]} cột). Không sửa tay: sửa bảng `MO_TA` trong script rồi chạy lại.", "",
         "Một dòng là một bệnh nhân (lượt ICU đầu tiên). Mốc dự báo là giờ 24 sau khi vào ICU; mọi biến đầu vào chỉ dùng dữ liệu giờ 0–24.", "",
         "| Tên biến | Vai trò | Kiểu dữ liệu | Đơn vị | Mô tả ý nghĩa y sinh | Khoảng hợp lệ | Khoảng quan sát | Ngoài khoảng hợp lệ | Khuyết (%) | Nguồn gốc (MIMIC · eICU) |",
         "|---|---|---|---|---|---|---|---|---|---|"]
ngoai = {}
for c in df.columns:
    vai, dv, mt, ng = MO_TA[c]; s = df[c]
    if pd.api.types.is_numeric_dtype(s):
        kieu = "nhị phân" if set(s.dropna().unique()) <= {0, 1} else ("số nguyên" if (s.dropna() % 1 == 0).all() else "số thực")
        kh = f"{s.min():.4g} – {s.max():.4g}" if s.notna().any() else "—"
    else:
        kieu = "chuỗi"; u = s.dropna().unique()
        kh = ", ".join(sorted(map(str, u))) if len(u) <= 4 else f"{len(u)} giá trị khác nhau"
    lo, hi = HOP_LE.get(c, (None, None))
    if c in HOP_LE:
        bad = int(((s < lo) | ((s > hi) if hi is not None else False)).sum()); ngoai[c] = bad
        hl = f"{lo} – {hi}" if hi is not None else f"≥ {lo}"
    else:
        bad, hl = "—", "—"
    lines.append(f"| `{c}` | {vai} | {THANG_DO[kieu]} | {dv} | {mt} | {hl} | {kh} | {bad} | {100 * s.isna().mean():.1f} | {ng} |")
lines += ["", "Cột *Ngoài khoảng hợp lệ* đếm giá trị nằm ngoài khoảng sinh lý ghi ở cột trước; giá trị này được giữ nguyên "
          "trong phân tích và được bàn ở docs/02 (mục ngoại lai).", "", "**Tiền xử lý trong mô hình dự báo** (học trên phần huấn luyện của từng fold): nội suy trung vị (M0, M2) hoặc "
          "IterativeImputer × 5 (M1, M3); cắt giá trị âm về 0 cho mọi biến trừ ΔMAP; chuẩn hoá z-score.",
          "", "**Mô hình yếu tố nguy cơ:** nội suy đa lần m = 20 (IterativeImputer, có y), hệ số gộp bằng quy tắc Rubin; "
          "đơn vị OR theo cột `don_vi` của `reports/ket_qua/hai_nguon/15_yeu_to_nguy_co_da_bien_gop_MI20.csv`."]
(ROOT / "data" / "DATA_DICTIONARY.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print(f"Đã ghi data/DATA_DICTIONARY.md: {df.shape[1]} cột, khớp 100% với dữ liệu")
print("Giá trị ngoài khoảng hợp lệ:", {k: v for k, v in ngoai.items() if v} or "không có")
