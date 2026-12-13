# 02 · Kiểm toán dữ liệu (Data Audit)

Các con số trong tài liệu này do notebook `03_eda_missingness.ipynb` và các script trong `notebooks/src/` tính ra. File bằng chứng được ghi ở từng mục.

## 1. Danh mục dữ liệu (Dataset Inventory)

### 1.1. Dữ liệu gốc (`data/raw/`)

| Tệp | Định dạng | Dung lượng | N (dòng) | p (cột) | Nội dung |
|---|---|---|---|---|---|
| `archive.zip` | ZIP chứa CSV | 16,4 MB | 32 bảng | — | MIMIC-IV Clinical Database Demo 2.2, nguyên bản PhysioNet |
| `mimic_demo_tien_xu_ly.zip` | ZIP chứa CSV + script | 0,95 MB | 17 tệp | — | Bộ tiền xử lý MIMIC của nhóm (tuần 8–10): sinh hiệu, xét nghiệm, nước tiểu đã làm sạch, cờ sự kiện cần rà soát |
| `01_cohort_va_trang_thai_nhan.csv` | CSV | 0,01 MB | 85 | 23 | Cohort MIMIC sau sàng lọc và trạng thái nhãn |
| `03_tap_phan_tich_scr_64.csv` | CSV | 0,01 MB | 64 | 25 | Tập phân tích MIMIC (bản FINAL tuần 12) |
| `04_table1.csv`, `05_hospital_creatinine_id_audit.csv`, `00_kiem_tra_chat_luong.json` | CSV/JSON | < 0,01 MB | 7; 1; — | 6; 5; — | Bảng 1 và kiểm tra chất lượng bản tuần 12 |
| `eicu_demo_2.0.1/patient.csv.gz` | CSV (gzip) | 0,14 MB | 2 520 | 29 | eICU-CRD Demo 2.0.1: lượt ICU, tuổi, giới, dân tộc |
| `eicu_demo_2.0.1/lab.csv.gz` | CSV (gzip) | 5,73 MB | 434 660 | 10 | Xét nghiệm (SCr, BUN, lactate) |
| `eicu_demo_2.0.1/vitalPeriodic.csv.gz` | CSV (gzip) | 19,4 MB | 1 634 960 | 19 | Sinh hiệu mỗi 5 phút |
| `eicu_demo_2.0.1/vitalAperiodic.csv.gz` | CSV (gzip) | 2,62 MB | 274 088 | 13 | Huyết áp không xâm lấn |
| `eicu_demo_2.0.1/infusiondrug.csv.gz` | CSV (gzip) | 0,40 MB | 38 256 | 9 | Thuốc truyền (vận mạch) |
| `eicu_demo_2.0.1/treatment.csv.gz` | CSV (gzip) | 0,46 MB | 38 290 | 5 | Điều trị (lọc máu, vận mạch) |
| `eicu_demo_2.0.1/diagnosis.csv.gz` | CSV (gzip) | 0,36 MB | 24 978 | 7 | Chẩn đoán (ESRD) |
| `eicu_demo_2.0.1/pastHistory.csv.gz` | CSV (gzip) | 0,14 MB | 12 109 | 8 | Tiền sử (lọc máu mạn) |
| `eicu_demo_2.0.1/hospital.csv.gz` | CSV (gzip) | < 0,01 MB | 186 | 4 | Mã bệnh viện |

Các bảng MIMIC-IV Demo được dùng (số dòng, `reports/ket_qua/17_du_lieu_goc_so_ban_ghi.csv`): `patients` 100, `admissions` 275, `icustays` 140, `labevents` 107 727, `chartevents` 668 862, `inputevents` 20 404, `outputevents` 9 362, `procedureevents` 1 468, `diagnoses_icd` 4 506.

### 1.2. Dữ liệu đã xử lý (`data/processed/`)

| Tệp | N | p | Ghi chú |
|---|---|---|---|
| `tap_phan_tich_gop_903.csv` | 903 bệnh nhân | 21 cột (9 đầu vào, 1 kết cục, 2 biến độ nhạy, 5 biến chất lượng, 4 định danh/phân nhóm) | Từ điển: `data/DATA_DICTIONARY.md`. Không trùng `subject_id` hay `stay_id`. |

### 1.3. Dòng chảy bệnh nhân

| Bước | MIMIC-IV Demo | eICU-CRD Demo |
|---|---|---|
| Lượt ICU gốc / bệnh nhân | 140 / 100 | 2 520 / 1 841 (186 mã bệnh viện) |
| Lượt ICU đầu tiên, ≥ 18 tuổi, nằm ICU ≥ 24 h | 85 | 1 232 |
| Loại: tăng SCr trước giờ 24 | −19 | −182 |
| Loại: không có SCr giờ 24–72 | −2 | −211 |
| **Tập phân tích** | **64** (13 lớp 1; 20,3%) | **839** (90 lớp 1; 10,7%; 181 bệnh viện) |

Gộp: **903 bệnh nhân, 103 lớp 1 (11,4%)**, tỷ số lớp 0 : lớp 1 khoảng 8 : 1. Nguồn: `reports/ket_qua/01_tom_tat_lam_sach_cohort.csv`, `reports/ket_qua/eicu/tom_tat_eicu.json`.

## 2. Nguồn gốc và cấp phép (Provenance & Licensing)

| | MIMIC-IV Clinical Database Demo | eICU Collaborative Research Database Demo |
|---|---|---|
| Phiên bản | 2.2 (31/1/2023) | 2.0.1 (6/5/2021) |
| Đơn vị phát hành | PhysioNet, MIT Laboratory for Computational Physiology | PhysioNet, MIT LCP và Philips eICU Research Institute |
| Nguồn lâm sàng | Beth Israel Deaconess Medical Center, Boston | Hơn 200 bệnh viện Hoa Kỳ dùng chương trình eICU, 2014–2015 |
| DOI | [10.13026/dp1f-ex47](https://doi.org/10.13026/dp1f-ex47) | [10.13026/4mxk-na84](https://doi.org/10.13026/4mxk-na84) |
| Giấy phép | Open Data Commons Open Database License (ODbL) 1.0 | ODbL 1.0 (`data/raw/eicu_demo_2.0.1/LICENSE.txt`) |
| Truy cập | Mở, không cần chứng chỉ CITI hay ký DUA (khác bản đầy đủ) | như trên |
| Ẩn danh | HIPAA Safe Harbor: bỏ 18 nhóm định danh, dịch ngày tháng ngẫu nhiên theo bệnh nhân, tuổi > 89 được gộp | như trên; tuổi > 89 ghi "> 89" |

ODbL cho phép sao chép, phân phối lại và tạo sản phẩm phái sinh nếu ghi nguồn và giữ cùng giấy phép cho cơ sở dữ liệu phái sinh. Vì vậy repo được phép chứa nguyên bản dữ liệu trong `data/raw/`, và `data/processed/` cũng mang giấy phép ODbL. Mã nguồn của nhóm là sản phẩm riêng.

**Kiểm tra toàn vẹn.** `xay_dung_eicu.py` so SHA-256 của 9 tệp eICU với `SHA256SUMS.txt` của PhysioNet: 9/9 khớp (`tom_tat_eicu.json`, khóa `sha256_khop_PhysioNet`).

## 3. Đánh giá chuẩn FAIR

| Nguyên tắc | Dữ liệu gốc (PhysioNet) | Sản phẩm của nhóm |
|---|---|---|
| **Findable** | DOI cố định cho từng phiên bản; có trang mô tả, được đánh chỉ mục | Repo GitHub có tên rõ, README, bản phát hành gắn tag `v1.0.0` |
| **Accessible** | Tải qua HTTPS, giấy phép mở, không cần đăng nhập với bản demo | Repo công khai (hoặc cấp quyền cho giảng viên); dữ liệu nằm sẵn trong repo |
| **Interoperable** | CSV (gzip), từ vựng chuẩn: mã ICD-9/10 (MIMIC), tên xét nghiệm chuẩn hoá (eICU) | CSV UTF-8; tên biến ghi đơn vị (`_mmhg`, `_mg_dl`, `_bpm`); từ điển dữ liệu dạng Markdown |
| **Reusable** | Giấy phép ODbL rõ ràng, tài liệu bảng và cột trên PhysioNet | `data/DATA_DICTIONARY.md` sinh tự động; mã nguồn và môi trường được ghim phiên bản; manifest SHA-256 |

**Hạn chế FAIR:** bản demo là mẫu nhỏ (100 và khoảng 1 800 bệnh nhân) của cơ sở dữ liệu đầy đủ; dữ liệu phái sinh chưa có DOI riêng (có thể gửi lên Zenodo khi phát hành).

## 4. Chất lượng và dữ liệu khuyết

### 4.1. Tỷ lệ khuyết theo biến

Nguồn: `reports/ket_qua/bo_sung/01_ty_le_khuyet_theo_nguon_lop.csv`, hình `reports/hinh/h26_khuyet_theo_nguon_lop.png`.

| Biến | Gộp (n = 903) | MIMIC (n = 64) | eICU (n = 839) |
|---|---|---|---|
| Tuổi, thuốc vận mạch | 0% | 0% | 0% |
| MAP, nhịp tim, SD MAP, SD nhịp tim, ΔMAP | 1,6–2,0% | 0% | 1,7–2,1% |
| BUN | 7,1% | 0% | 7,6% |
| **Lactate** | **71,8%** | 39,1% | 74,3% |

Ở eICU, lactate khuyết ở 63% bệnh nhân lớp 1 và 76% bệnh nhân lớp 0. Ở MIMIC, các tỷ lệ tương ứng là 23% và 43%. Như vậy bệnh nhân có biến cố được đo lactate nhiều hơn.

### 4.2. Cơ chế khuyết (MCAR, MAR, MNAR)

| Kiểm tra | Kết quả | Bằng chứng |
|---|---|---|
| Kiểm định MCAR của Little (Little, 1988), 9 biến đầu vào, tập gộp | d² = 181,0; df = 64; p < 0,001, **bác bỏ MCAR** | `bo_sung/02_kiem_dinh_little_mcar.csv` |
| Như trên, chỉ eICU | d² = 156,9; df = 64; p < 0,001 | như trên |
| Như trên, chỉ MIMIC (chỉ lactate khuyết) | d² = 21,7; df = 8; p = 0,005 | như trên |
| Khuyết lactate theo nguồn (Fisher) | 39% (MIMIC) so với 74% (eICU), p < 0,001 | `bo_sung/03_chi_bao_khuyet_va_ket_cuc.csv` |
| Khuyết lactate theo kết cục (hiệu chỉnh nguồn) | OR 0,54 (KTC 95% 0,35–0,83), p = 0,005: nhóm khuyết lactate ít biến cố hơn | như trên |
| Khuyết lactate theo biến quan sát đầy đủ trong eICU (tuổi, vận mạch; LR test) | p < 0,001 | như trên |
| Khuyết BUN theo nguồn | p = 0,019; theo biến quan sát trong eICU p = 0,006 | như trên |

**Kết luận về cơ chế.**

- *Không phải MCAR.* Lactate được xét nghiệm có chủ đích: bác sĩ đo khi nghi giảm tưới máu (sốc, dùng vận mạch). Vì vậy việc khuyết phụ thuộc biến quan sát được (vận mạch, nguồn bệnh viện), phù hợp với **MAR**.
- *Không loại trừ được MNAR.* Có thể bác sĩ bỏ đo lactate chính vì đánh giá lâm sàng (không ghi trong dữ liệu) là bệnh nhân ổn. Dữ liệu quan sát không kiểm định được điều này.
- *Hệ quả cho phân tích:*
  1. Không dùng phân tích ca đầy đủ. Ở MIMIC chỉ còn 39/64 ca, và tập còn lại bị lệch.
  2. Mô hình yếu tố nguy cơ dùng nội suy đa lần m = 20 có đưa y vào mô hình nội suy (hợp lệ dưới MAR).
  3. Mô hình dự báo so nội suy trung vị (M0/M2) với IterativeImputer (M1/M3), mọi bước nội suy học trong fold huấn luyện.
  4. Hệ số của lactate phải diễn giải thận trọng (docs/05, docs/08).

### 4.3. Ngoại lai và lỗi thiết bị

| Kiểm tra | Kết quả |
|---|---|
| Lọc khi trích xuất (giới hạn sinh lý) | eICU: loại 70 giá trị xét nghiệm và 285 giá trị sinh hiệu ngoài ngưỡng; MIMIC: loại 11 xét nghiệm, 82 sinh hiệu, 63 bản ghi nước tiểu. SCr giữ trong khoảng 0,1–20 mg/dL. |
| Khoảng hợp lệ trên tập cuối (`DATA_DICTIONARY.md`) | 0 giá trị ngoài khoảng hợp lệ ở 9 biến đầu vào |
| Giá trị cực trị (ngoài Q1 − 3·IQR, Q3 + 3·IQR) | BUN 14 (tối đa 198 mg/dL, phù hợp suy thận nặng), lactate 4 (tối đa 8,7 mmol/L), SD MAP 5, SD nhịp tim 4, ΔMAP 4 (−54 đến +51,5 mmHg). Đều nằm trong giới hạn sinh lý nên **được giữ lại**. Mô hình dự báo dùng chuẩn hoá z-score và phạt L2; điểm ảnh hưởng được đánh giá riêng (Cook's distance, docs/05). |
| SD nhịp tim = 0 | Có (tối thiểu 0,00): bệnh nhân có ít bản ghi nhịp tim trùng giá trị. Giữ lại và ghi nhận. |
| Tuổi | eICU mã hoá "> 89" thành 90 (tối đa quan sát 92 ở MIMIC theo `anchor_age`) |
| Bệnh nhân có 1 giá trị SCr | 1 bệnh nhân eICU chỉ có đúng 1 giá trị SCr (nằm trong giờ 24–72), nên không thể có tăng SCr và mặc nhiên thuộc lớp 0. Ảnh hưởng tối đa 1/839; giữ nguyên để khớp với tiêu chí đã định trước và ghi ở đây. |
| Trùng lặp | Không trùng `subject_id` hay `stay_id`; bỏ bản ghi SCr trùng (thời điểm, giá trị) |
| Khác biệt thiết bị/tần suất ghi | eICU ghi sinh hiệu mỗi 5 phút, gộp thành trung vị mỗi giờ để gần MIMIC. Số bản ghi sinh hiệu giờ 0–24 vẫn khác: trung vị 70 (eICU) so với 172,5 (MIMIC). Độ lệch chuẩn MAP và nhịp tim vì thế không hoàn toàn so sánh được giữa hai nguồn. |
| MIMIC `hadm_id` | Trong bản demo, `hadm_id` của SCr ngoài ICU bị làm tròn, nên được nối theo `subject_id` và thời gian; 881/881 giá trị SCr trong ICU đã được đối chiếu chéo thành công. |

## 5. Kết luận kiểm toán

Hai bộ dữ liệu đều mở, có DOI, giấy phép rõ và đã ẩn danh, nên đủ điều kiện dùng và phân phối lại trong repo. Chất lượng các biến sinh hiệu và tuổi tốt (khuyết ≤ 2%). Điểm yếu chính là lactate khuyết nhiều và không MCAR, cộng với khác biệt tần suất ghi giữa hai nguồn. Cả hai được xử lý và ghi nhận ở docs/05 (SAP) và docs/06 (giới hạn).
