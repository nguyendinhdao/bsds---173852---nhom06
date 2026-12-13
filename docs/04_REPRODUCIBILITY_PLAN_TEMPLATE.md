# 04 · Kế hoạch đảm bảo tính tái lập (Reproducibility Plan)

## 1. Quản lý kho lưu trữ và phiên bản

**Cấu trúc.** Repo dùng đúng 7 thư mục chuẩn của sổ tay: `docs/`, `data/`, `notebooks/`, `prompts/`, `claims/`, `reports/`, `releases/`. README.md mô tả vai trò từng thư mục.

**Nhánh (branch).**

| Nhánh | Dùng cho |
|---|---|
| `main` | Bản ổn định. Chỉ nhận thay đổi qua Pull Request đã được ít nhất 1 thành viên review. Không push trực tiếp. |
| `feat/<mô-tả-ngắn>` | Thêm phân tích hoặc tính năng, ví dụ `feat/fairness-subgroups` |
| `fix/<mô-tả-ngắn>` | Sửa lỗi, ví dụ `fix/solver-lbfgs` |
| `docs/<mô-tả-ngắn>` | Chỉ sửa tài liệu, ví dụ `docs/sap-power` |

**Quy tắc commit.** Theo dạng Conventional Commits, viết tiếng Việt có dấu, một commit cho một thay đổi logic:

```
<loại>(<phạm vi>): <mô tả ngắn, thì hiện tại>

feat(eicu): dựng cohort eICU theo cùng định nghĩa nhãn MIMIC
fix(model): đổi solver liblinear → lbfgs, sửa xác suất trung bình 0,29 → 0,20
docs(sap): bổ sung tính cỡ mẫu theo Riley 2020
```

Loại: `feat`, `fix`, `docs`, `data`, `refactor`, `test`, `chore`. Mỗi Pull Request gắn với một Issue (`Closes #12`), và Issue gắn với một Milestone (xem `releases/ISSUES_VA_MILESTONES.md`).

**Phiên bản phát hành.** Theo Semantic Versioning. `v1.0.0` là bản nộp cuối kỳ. Mỗi bản phát hành có `releases/vX.Y.Z/` gồm ghi chú phát hành và `MANIFEST_SHA256.csv` (mã băm SHA-256 của mọi file kết quả).

**Không đưa vào repo:** khóa API, mật khẩu, `.env`, file tạm, môi trường ảo (`.venv/`, `node_modules/`). Xem `.gitignore`.

## 2. Môi trường

| Thành phần | Phiên bản cố định | File |
|---|---|---|
| Python | 3.13 | — |
| numpy, pandas, scipy, scikit-learn, statsmodels, matplotlib, Pillow, python-pptx | ghim chính xác | `requirements.txt` |
| Jupyter (ipykernel, nbclient, nbformat, nbconvert) | ghim chính xác | `requirements.txt` |
| Node.js ≥ 18, gói `docx` 9.8.1 | ghim chính xác | `package.json` (chỉ để dựng file bài báo .docx) |

Môi trường ảo dùng `venv` (xem README mục 4). Khi đổi phiên bản thư viện, phải chạy lại toàn bộ và so manifest. Ghi chú: scikit-learn đổi cách xử lý cột hằng và solver qua các phiên bản, nên kết quả chỉ được đảm bảo trùng khớp từng byte với đúng phiên bản trong `requirements.txt`. Ảnh PNG có thể khác vài điểm ảnh giữa các bản matplotlib hoặc font, nhưng số liệu thì không đổi.

## 3. Siêu dữ liệu và từ điển dữ liệu

`data/DATA_DICTIONARY.md` được **sinh tự động** từ tên cột thật của `data/processed/tap_phan_tich_gop_903.csv` bằng `notebooks/src/tu_dien_du_lieu.py`. Mỗi biến có: tên, vai trò, kiểu dữ liệu (Nominal / Discrete / Continuous), đơn vị, mô tả ý nghĩa y sinh, khoảng giá trị hợp lệ, khoảng quan sát, số giá trị ngoài khoảng hợp lệ, tỷ lệ khuyết và nguồn gốc trong MIMIC/eICU. Script dừng với lỗi nếu có cột chưa được mô tả hoặc mô tả thừa, nên từ điển luôn khớp 100% với dữ liệu.

Siêu dữ liệu của dữ liệu gốc: `data/raw/eicu_demo_2.0.1/LICENSE.txt`, `SHA256SUMS.txt` (do PhysioNet cung cấp); script `xay_dung_eicu.py` kiểm tra SHA-256 của từng file trước khi đọc.

## 4. Quy trình thực thi (Execution Pipeline)

Một lệnh chạy lại toàn bộ:

```bash
python notebooks/run_all.py          # chạy notebook 01 → 07, khoảng 5 phút
python notebooks/run_all.py --check  # so mã băm kết quả với releases/v1.0.0/MANIFEST_SHA256.csv
```

| Thứ tự | Notebook | Script trong `notebooks/src/` | Phụ thuộc |
|---|---|---|---|
| 1 | `01_cohort_mimic.ipynb` | `tong_hop_ket_qua.py` | `data/raw/` |
| 2 | `02_cohort_eicu.ipynb` | `xay_dung_eicu.py` | `data/raw/eicu_demo_2.0.1/` |
| 3 | `03_eda_missingness.ipynb` | `gop_hai_nguon.py`, `phan_tich_bo_sung.py --phan khuyet`, `tu_dien_du_lieu.py` | 1, 2 |
| 4 | `04_model_evaluation.ipynb` | `phan_tich_hai_nguon.py` | 1, 2 |
| 5 | `05_risk_factors.ipynb` | (trình bày kết quả của bước 4) | 4 |
| 6 | `06_assumptions_power_fairness.ipynb` | `phan_tich_bo_sung.py --phan gia_dinh co_mau cong_bang` | 3, 4 |
| 7 | `07_figures_reports.ipynb` | `bang1_va_hinh_bai_bao.py`, `so_lieu_bai_bao.py`, `tao_slide_bao_cao.py`, `tao_bai_bao.js`, `tao_claim_register.py` | 1–6 |

Mã phân tích nằm trong script (một nguồn duy nhất); notebook gọi script, hiển thị bảng và hình, và ghi diễn giải. Nhờ vậy chạy bằng notebook hay chạy script trực tiếp đều cho cùng kết quả.

## 5. Hạt giống ngẫu nhiên

Các script dùng `SEED = 20261121` để tái lập phép chia fold, bootstrap và nội suy đa lần từ báo cáo tuần 8–12. Mức độ dao động theo seed được đánh giá riêng với 100 lần chạy trên MIMIC. [Kết quả kiểm tra độ nhạy](../reports/ket_qua/10_100_seed_tom_tat.csv)

Các seed con được suy ra cố định từ SEED: `SEED + k` cho bộ nội suy thứ k, `SEED + 37·fold` cho từng fold, `SEED + 1` cho bootstrap kiểm định ngoài.

## 6. Kiểm tra tái lập đã làm

| Kiểm tra | Kết quả |
|---|---|
| Chạy lại toàn bộ trên bản sao sạch từ README | Mọi CSV/JSON trong `reports/ket_qua/` trùng từng byte với manifest (xem `releases/v1.0.0/RELEASE_NOTES.md`) |
| Tái lập bản FINAL tuần 12 (MIMIC) | `reports/ket_qua/05_doi_chieu_tai_lap_voi_FINAL.csv` |
| CV gộp tái lập trong `phan_tich_bo_sung.py` | Lệnh `assert` so AUROC với `08_gop_hai_nguon_hieu_nang.csv` (sai lệch < 10⁻⁹) |
| Thứ tự dự đoán eICU khớp thứ tự bệnh nhân | Lệnh `assert` trên `idx` và `y`; TP = 55 khớp báo cáo |
| Từ điển dữ liệu khớp tên cột | Lệnh `assert` trong `tu_dien_du_lieu.py` |
