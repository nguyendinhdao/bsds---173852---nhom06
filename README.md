# AKI–ICU: yếu tố nguy cơ tổn thương thận cấp ở bệnh nhân ICU, hồi quy đa biến và kiểm chuẩn mô hình

Học phần **Phương pháp Thống kê và Nền tảng Khoa học Dữ liệu Y sinh** · Đại học Bách khoa Hà Nội · Nhóm 6
Sinh viên: Phạm Văn Bình (202414475), Nguyễn Đình Đạo (202414478) · GVHD: TS. Trần Anh Vũ, ThS. Hoàng Quang Huy
Phiên bản: **v1.0.0**

---

## 1. Mục tiêu dự án (Objectives)

Tổn thương thận cấp (AKI) thường gặp ở bệnh nhân hồi sức tích cực (ICU), và creatinine huyết thanh (SCr) thường tăng muộn so với tổn thương thật. Dự án trả lời hai câu hỏi:

1. **Dự báo và kiểm chuẩn:** tại giờ 24 sau khi vào ICU, dữ liệu 24 giờ đầu dự báo được đến mức nào việc SCr tăng trong giờ 24–72? Mức dự báo đó có giữ được khi chuyển sang một bệnh viện khác không?
2. **Yếu tố nguy cơ:** yếu tố nào liên quan độc lập với tăng SCr? Trả lời bằng tỷ số odds hiệu chỉnh (aOR) từ hồi quy logistic đa biến.

Câu hỏi lâm sàng, khung PICO và giả thuyết H0/Ha: [`docs/01_CLINICAL_QUESTION_TEMPLATE.md`](docs/01_CLINICAL_QUESTION_TEMPLATE.md).

## 2. Mô tả dữ liệu (Dataset Description)

| Nguồn | Phiên bản | Dữ liệu gốc | Sau làm sạch | Lớp 1 | Giấy phép |
|---|---|---|---|---|---|
| [MIMIC-IV Clinical Database Demo](https://doi.org/10.13026/dp1f-ex47) | 2.2 | 100 bệnh nhân, 140 lượt ICU, 1 bệnh viện (Boston) | 64 | 13 (20.3%) | ODbL 1.0 |
| [eICU Collaborative Research Database Demo](https://doi.org/10.13026/4mxk-na84) | 2.0.1 | 1 841 bệnh nhân, 2 520 lượt ICU, 186 mã bệnh viện (Hoa Kỳ) | 839 | 90 (10.7%) | ODbL 1.0 |
| **Gộp** | | | **903** | **103 (11.4%)** | |

- **Đơn vị phân tích:** một bệnh nhân, lấy lượt ICU đầu tiên.
- **Kết cục Y (nhị phân):** trong giờ 24–72, SCr tăng ≥ 0.3 mg/dL so với giá trị nhỏ nhất 48 giờ trước, hoặc ≥ 1.5 lần giá trị nhỏ nhất 7 ngày trước. Đây là thành phần creatinine của KDIGO 2012.
- **Đầu vào X:** 9 biến đo trong giờ 0–24.
  - 6 biến tĩnh: tuổi, MAP trung vị, nhịp tim trung vị, BUN, lactate, thuốc vận mạch.
  - 3 biến động: độ lệch chuẩn MAP, độ lệch chuẩn nhịp tim, ΔMAP.
- **Từ điển dữ liệu:** [`data/DATA_DICTIONARY.md`](data/DATA_DICTIONARY.md).
- **Kiểm toán dữ liệu (FAIR, dữ liệu khuyết):** [`docs/02_DATA_AUDIT_TEMPLATE.md`](docs/02_DATA_AUDIT_TEMPLATE.md).
- **Ẩn danh:** cả hai bộ đã được PhysioNet ẩn danh hoá theo HIPAA Safe Harbor. Repo không chứa thông tin định danh. Cả hai bản demo mở, không cần chứng chỉ CITI.

## 3. Quy trình làm việc (Workflow)

```mermaid
flowchart LR
  A[data/raw<br>MIMIC-IV Demo + eICU Demo] --> B[01, 02<br>cohort + nhãn<br>903 BN, 103 ca]
  B --> C[03<br>EDA + dữ liệu khuyết<br>data/processed]
  C --> D[04<br>mô hình P0, M0–M3<br>CV, kiểm định ngoài]
  D --> E[05<br>yếu tố nguy cơ<br>aOR, MI m=20]
  E --> F[06<br>giả định, cỡ mẫu,<br>công bằng]
  F --> G[07<br>hình, slide, bài báo]
```

| Notebook | Việc làm | Đầu ra chính |
|---|---|---|
| `01_cohort_mimic.ipynb` | Cohort, nhãn và pipeline trên MIMIC; tái lập bản báo cáo tuần 12 | `reports/ket_qua/01–20`, `reports/hinh/h1–h14` |
| `02_cohort_eicu.ipynb` | Dựng cohort eICU theo cùng định nghĩa; kiểm tra SHA256 | `reports/ket_qua/eicu/` |
| `03_eda_missingness.ipynb` | Đặc điểm theo lớp, tỷ lệ khuyết, kiểm định MCAR; xuất dữ liệu sạch | `data/processed/`, `reports/ket_qua/bo_sung/01–03` |
| `04_model_evaluation.ipynb` | P0, M0–M3; CV 5×10; gộp hai nguồn; kiểm định ngoài 2 chiều; bootstrap | `reports/ket_qua/hai_nguon/01–17` |
| `05_risk_factors.ipynb` | Hồi quy logistic đa biến, MI m = 20 (quy tắc Rubin), biểu đồ rừng | `reports/ket_qua/hai_nguon/15`, `16` |
| `06_assumptions_power_fairness.ipynb` | Box–Tidwell, VIF, điểm ảnh hưởng; cỡ mẫu Riley 2020; công bằng theo phân nhóm | `reports/ket_qua/bo_sung/04–09` |
| `07_figures_reports.ipynb` | Bảng 1, hình bài báo, số liệu bài báo, slide, bài báo .docx, sổ đăng ký tuyên bố | `reports/`, `claims/` |

- Mã của từng bước nằm trong `notebooks/src/`; notebook gọi và trình bày kết quả.
- Mọi tham số (nội suy, chuẩn hoá, hệ số, ngưỡng) chỉ học trên phần huấn luyện.
- Seed cố định là `20261121` (xem [`docs/04_REPRODUCIBILITY_PLAN_TEMPLATE.md`](docs/04_REPRODUCIBILITY_PLAN_TEMPLATE.md)).

## 4. Cài đặt và thực thi (Setup Instructions)

Chạy notebook và script trên máy cục bộ. Dùng [script dựng poster](notebooks/src/tao_poster.py) để xuất PDF khổ A4 từ số liệu và hình đã lưu trong kho.

**Yêu cầu:** Python 3.13; Node.js ≥ 18 (chỉ để dựng file bài báo .docx); LibreOffice (tuỳ chọn, để xuất PDF).

```bash
git clone https://github.com/nguyendinhdao/AKI_ICU_Research_Nhom6.git
cd AKI_ICU_Research_Nhom6
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
npm ci                                                  # cài theo package-lock.json

# chạy lần lượt 7 notebook
python notebooks/run_all.py
```

`run_all.py` thực thi lần lượt 7 notebook và ghi kết quả vào chính notebook đó. Muốn chạy từng bước thì mở `notebooks/01_…` đến `07_…` trong Jupyter và chạy theo thứ tự.

**Kiểm tra tái lập:** `python notebooks/run_all.py --check` so mã băm mọi file CSV/JSON trong `reports/ket_qua/` với `releases/v1.0.0/MANIFEST_SHA256.csv`.

Chạy `python releases/kiem_tra_truoc_khi_nop.py` để đối chiếu hồ sơ nộp với danh mục của học phần.

**Xuất PDF bài báo (tuỳ chọn):** `soffice --headless --convert-to pdf --outdir reports/bai_bao reports/bai_bao/Bai_bao_AKI_ICU_Nhom6.docx`.

**Cấu trúc thư mục**

| Thư mục | Nội dung |
|---|---|
| `docs/` | 8 biểu mẫu 01–08, `AI_USAGE_DECLARATION.md` |
| `data/` | `raw/` (bản gốc PhysioNet, dữ liệu chuyển tiếp từ bản tuần 12), `processed/` (tập phân tích đã làm sạch), `reference/` (bản tuần 12 để đối chiếu, danh sách nghiên cứu), `DATA_DICTIONARY.md` |
| `notebooks/` | Notebook 01–07, `src/` (mã), `run_all.py` |
| `prompts/` | Nhật ký prompt đã dùng với AI, kèm lý do |
| `claims/` | `CLAIM_REGISTER.csv`, minh chứng từng con số trên slide và bài báo, bảng các điểm đã hiệu chỉnh |
| `reports/` | `ket_qua/` (bảng) và `hinh/` (hình). Các script tạo lại tệp trong `slide/`, `bai_bao/` và `poster/`. Bài báo và slide đã xuất có trong bản [v1.0.0](https://github.com/nguyendinhdao/AKI_ICU_Research_Nhom6/tree/v1.0.0/reports). |
| `releases/` | `v1.0.0/`: ghi chú phát hành, manifest SHA-256; `ISSUES_VA_MILESTONES.md`: lệnh `gh` cho quy trình nhóm; `kiem_tra_truoc_khi_nop.py` |

## 5. Giới hạn của nghiên cứu (Limitations)

- **Cỡ mẫu nhỏ:** 903 bệnh nhân, 103 ca. Khoảng tin cậy còn rộng, nhất là kiểm định ngoài trên MIMIC (13 ca). Đường cong học cho thấy AUROC vẫn tăng theo cỡ mẫu.
- **Nhãn chưa đầy đủ:** nhãn chỉ dựa trên creatinine, chưa dùng lượng nước tiểu. Kết cục là "tín hiệu tăng SCr", chưa phải AKI KDIGO đầy đủ.
- **Dữ liệu khuyết và khác biệt nguồn:**
  - Lactate thiếu khoảng 74% ở eICU.
  - Sinh hiệu eICU (gộp theo giờ) không hoàn toàn tương đương MIMIC.
  - Tỷ lệ mắc khác nhau giữa hai nguồn (10.7% so với 20.3%), nên xác suất phải hiệu chỉnh lại khi chuyển nguồn.
- **Hiệu năng khiêm tốn:** AUROC khoảng 0.62. Brier chỉ tốt hơn mô hình đoán theo tỷ lệ mắc khoảng 0.8%.
- **Phạm vi:** kết quả mang tính thăm dò, không dùng cho quyết định lâm sàng. aOR là liên quan thống kê, không phải nhân quả.
- **Thứ tự phân tích:** dữ liệu eICU, phân tích công bằng và kiểm tra giả định được bổ sung ở giai đoạn cuối, sau các báo cáo tuần 8–12 chỉ dùng MIMIC. [`docs/05_STATISTICAL_ANALYSIS_PLAN.md`](docs/05_STATISTICAL_ANALYSIS_PLAN.md) ghi rõ phân tích nào đã có từ đầu, phân tích nào được thêm sau.

---

**Trích dẫn dữ liệu**
- Johnson A. et al. MIMIC-IV Clinical Database Demo (v2.2). PhysioNet, 2023. doi:10.13026/dp1f-ex47
- Johnson A., Pollard T., Badawi O., Raffa J. eICU Collaborative Research Database Demo (v2.0.1). PhysioNet, 2021. doi:10.13026/4mxk-na84
- Pollard T.J. et al. The eICU Collaborative Research Database. *Sci Data* 2018;5:180178.

**Hồ sơ sử dụng AI trong quá trình phát triển:** [bản khai](docs/AI_USAGE_DECLARATION.md) và [nhật ký prompt](prompts/).
