# Từ điển dữ liệu (Data Dictionary)

Sinh tự động bởi `notebooks/src/tu_dien_du_lieu.py` từ `data/processed/tap_phan_tich_gop_903.csv` (903 bệnh nhân × 21 cột). Không sửa tay: sửa bảng `MO_TA` trong script rồi chạy lại.

Một dòng là một bệnh nhân (lượt ICU đầu tiên). Mốc dự báo là giờ 24 sau khi vào ICU; mọi biến đầu vào chỉ dùng dữ liệu giờ 0–24.

| Tên biến | Vai trò | Kiểu dữ liệu | Đơn vị | Mô tả ý nghĩa y sinh | Khoảng hợp lệ | Khoảng quan sát | Ngoài khoảng hợp lệ | Khuyết (%) | Nguồn gốc (MIMIC · eICU) |
|---|---|---|---|---|---|---|---|---|---|
| `nguon` | định danh nhóm | Nominal | — | Nguồn dữ liệu: MIMIC (MIMIC-IV Demo 2.2) hoặc eICU (eICU-CRD Demo 2.0.1) | — | MIMIC, eICU | — | 0.0 | gán khi gộp |
| `subject_id` | định danh | Nominal | — | Mã bệnh nhân đã ẩn danh của PhysioNet | — | 903 giá trị khác nhau | — | 0.0 | MIMIC: patients.subject_id · eICU: patient.uniquepid |
| `stay_id` | định danh | Discrete (đếm) | — | Mã lượt ICU đầu tiên của bệnh nhân | — | 1.418e+05 – 3.988e+07 | — | 0.0 | MIMIC: icustays.stay_id · eICU: patient.patientunitstayid |
| `sex` | biến mô tả (phân nhóm công bằng) | Nominal | F/M | Giới tính ghi trong hồ sơ | — | F, M | — | 0.0 | MIMIC: patients.gender · eICU: patient.gender |
| `y` | KẾT CỤC | Nominal (nhị phân) | 0/1 | 1 nếu trong giờ 24–72 SCr tăng ≥ 0,3 mg/dL so với giá trị nhỏ nhất 48 giờ trước, hoặc ≥ 1,5 lần giá trị nhỏ nhất 7 ngày trước (thành phần creatinine của KDIGO 2012) | 0 – 1 | 0 – 1 | 0 | 0.0 | labevents / lab (creatinine) |
| `esrd_hoac_loc_mau_man` | biến phân tích độ nhạy | Nominal (nhị phân) | 0/1 | Có bệnh thận giai đoạn cuối hoặc lọc máu mạn (loại ra ở phân tích độ nhạy) | 0 – 1 | 0 – 1 | 0 | 0.0 | MIMIC: ICD N18.6/Z99.2 · eICU: diagnosis, pastHistory |
| `rrt_24_72h` | biến phân tích độ nhạy | Nominal (nhị phân) | 0/1 | Có điều trị thay thế thận trong giờ 24–72 (tính là sự kiện ở phân tích độ nhạy) | 0 – 1 | 0 – 1 | 0 | 0.0 | MIMIC: procedureevents · eICU: treatment |
| `sinh_hieu_0_24h` | mô tả chất lượng | Discrete (đếm) | số bản ghi | Số bản ghi sinh hiệu trong giờ 0–24 | ≥ 0 | 4 – 348 | 0 | 1.3 | chartevents / vitalPeriodic + vitalAperiodic |
| `MAP_0_24h` | mô tả chất lượng | Discrete (đếm) | số bản ghi | Số bản ghi huyết áp động mạch trung bình trong giờ 0–24 | ≥ 0 | 1 – 287 | 0 | 1.6 | như trên |
| `nhip_tim_0_24h` | mô tả chất lượng | Discrete (đếm) | số bản ghi | Số bản ghi nhịp tim trong giờ 0–24 | ≥ 0 | 3 – 55 | 0 | 1.9 | như trên |
| `xet_nghiem_0_24h` | mô tả chất lượng | Discrete (đếm) | số bản ghi | Số kết quả xét nghiệm trong giờ 0–24 | ≥ 0 | 1 – 101 | 0 | 3.2 | labevents / lab |
| `SCr_tong_7d_truoc_den_72h` | mô tả chất lượng | Discrete (đếm) | số bản ghi | Tổng số giá trị creatinine từ 7 ngày trước ICU đến giờ 72 | ≥ 2 | 1 – 17 | 1 | 0.0 | labevents / lab |
| `age_per10` | ĐẦU VÀO tĩnh | Continuous | 10 năm | Tuổi khi vào ICU chia 10 (eICU ghi '> 89' được mã hoá 90) | 1.8 – 10.5 | 1.8 – 9.2 | 0 | 0.0 | MIMIC: anchor_age · eICU: patient.age |
| `map_mmhg_median_first24h` | ĐẦU VÀO tĩnh | Continuous | mmHg | Trung vị huyết áp động mạch trung bình giờ 0–24 | 20 – 200 | 53 – 137 | 0 | 1.6 | chartevents / vitalPeriodic, vitalAperiodic |
| `heart_rate_bpm_median_first24h` | ĐẦU VÀO tĩnh | Continuous | lần/phút | Trung vị nhịp tim giờ 0–24 | 20 – 250 | 38 – 137 | 0 | 1.9 | chartevents / vitalPeriodic |
| `bun_mg_dl_median_first24h` | ĐẦU VÀO tĩnh | Continuous | mg/dL | Trung vị ure máu (BUN) giờ 0–24 | 1 – 300 | 2 – 198 | 0 | 7.1 | labevents / lab |
| `lactate_mmol_l_median_first24h` | ĐẦU VÀO tĩnh | Continuous | mmol/L | Trung vị lactate giờ 0–24 (khuyết nhiều, xem docs/02) | 0.1 – 30 | 0.4 – 8.695 | 0 | 71.8 | labevents / lab |
| `vasopressor_recorded_first24h` | ĐẦU VÀO tĩnh | Nominal (nhị phân) | 0/1 | Có ghi nhận thuốc vận mạch trong giờ 0–24 | 0 – 1 | 0 – 1 | 0 | 0.0 | inputevents / infusiondrug, treatment |
| `map_std_24h` | ĐẦU VÀO động | Continuous | mmHg | Độ lệch chuẩn MAP giờ 0–24 | 0 – 60 | 2.535 – 40.07 | 0 | 1.7 | như MAP |
| `hr_std_24h` | ĐẦU VÀO động | Continuous | lần/phút | Độ lệch chuẩn nhịp tim giờ 0–24 | 0 – 60 | 0 – 29.71 | 0 | 1.9 | như nhịp tim |
| `map_change_second_vs_first` | ĐẦU VÀO động | Continuous | mmHg | ΔMAP = trung vị MAP giờ 12–24 trừ trung vị MAP giờ 0–12 (có thể âm) | -100 – 100 | -54 – 51.5 | 0 | 2.0 | như MAP |

Cột *Ngoài khoảng hợp lệ* đếm giá trị nằm ngoài khoảng sinh lý ghi ở cột trước; giá trị này được giữ nguyên trong phân tích và được bàn ở docs/02 (mục ngoại lai).

**Tiền xử lý trong mô hình dự báo** (học trên phần huấn luyện của từng fold): nội suy trung vị (M0, M2) hoặc IterativeImputer × 5 (M1, M3); cắt giá trị âm về 0 cho mọi biến trừ ΔMAP; chuẩn hoá z-score.

**Mô hình yếu tố nguy cơ:** nội suy đa lần m = 20 (IterativeImputer, có y), hệ số gộp bằng quy tắc Rubin; đơn vị OR theo cột `don_vi` của `reports/ket_qua/hai_nguon/15_yeu_to_nguy_co_da_bien_gop_MI20.csv`.
