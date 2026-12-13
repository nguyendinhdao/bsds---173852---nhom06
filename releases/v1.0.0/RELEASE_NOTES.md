# v1.0.0 · Bản nộp cuối kỳ

**Đề tài:** Phân tích các yếu tố nguy cơ dẫn đến tổn thương thận cấp tính ở bệnh nhân ICU bằng hồi quy đa biến và kiểm chuẩn mô hình
**Nhóm 6:** Phạm Văn Bình, Nguyễn Đình Đạo · GVHD: TS. Trần Anh Vũ, ThS. Hoàng Quang Huy

## Nội dung

- Repo theo đúng 7 thư mục chuẩn của sổ tay; README đủ 5 mục.
- 7 notebook đã chạy sẵn kết quả; một lệnh `python notebooks/run_all.py` chạy lại toàn bộ (khoảng 2–5 phút).
- Biểu mẫu `docs/01–08`, `docs/AI_USAGE_DECLARATION.md`, `prompts/PROMPT_LOG.md`.
- `claims/CLAIM_REGISTER.csv` (35 tuyên bố) cùng bảng minh chứng của slide (66 dòng) và bài báo (74 khóa).
- Sản phẩm: slide 15 trang + 1 trang phụ lục dự phòng, bài báo IEEE 6 trang (.docx, .pdf), kịch bản thuyết trình 10 phút; poster (liên kết trong `reports/poster/`).

## Kết quả chính

| | Giá trị | Bằng chứng |
|---|---|---|
| Tập phân tích | 903 BN (64 MIMIC + 839 eICU), 103 ca lớp 1 | `data/processed/tap_phan_tich_gop_903.csv` |
| AUROC M2, eICU (CV 5×10) | 0,615 (KTC 95% 0,56–0,68) | `reports/ket_qua/hai_nguon/06` |
| AUROC eICU → MIMIC | 0,618 (0,45–0,79) | `reports/ket_qua/hai_nguon/09` |
| Yếu tố nguy cơ | Tuổi aOR 1,28 / 10 năm; ΔMAP aOR 0,77 / 10 mmHg | `reports/ket_qua/hai_nguon/15` |

## So với bản báo cáo tuần 12

- Bổ sung eICU-CRD Demo 2.0.1, phân tích hai nguồn và kiểm định ngoài.
- Sửa lỗi solver, thống nhất số lần lặp (13 điểm hiệu chỉnh: `claims/BANG_HIEU_CHINH.csv`).
- **Mới ở v1.0.0** (bổ sung theo sổ tay, sau khi có kết quả chính): kiểm định MCAR, kiểm tra giả định logistic, cỡ mẫu Riley 2020, OR phát hiện được, công bằng theo phân nhóm; mục IV.G và tài liệu [18]–[22] trong bài báo; slide phụ lục 16.

## Kiểm tra trước khi phát hành (`python releases/kiem_tra_truoc_khi_nop.py`, ngày 12/12/2026)

| # | Hạng mục (sổ tay mục 6) | Kết quả |
|---|---|---|
| 1 | 7 thư mục chuẩn; repo công khai/cấp quyền cho giảng viên | Đủ 7 thư mục. **Nhóm tự làm:** công khai repo hoặc cấp quyền |
| 2 | README đủ 5 mục, chạy thử trên máy sạch | Đạt. Bản sao sạch (git clone + venv mới + `pip install -r requirements.txt` + `npm install`) chạy hết 7 notebook; kết quả trùng manifest (xem dưới) |
| 3 | 8 biểu mẫu docs/01–08 có nội dung | Đạt. Còn 4 ô phân công cá nhân trong docs/08 §2.3 để nhóm điền |
| 4 | Từ điển dữ liệu khớp 100% tên cột | Đạt: 21/21 cột, đúng thứ tự |
| 5 | Trích dẫn trong docs/03 đã kiểm chứng | Đạt: 22/22 tồn tại và khớp mô tả, không bài nào bị rút. Nội dung từng dòng ma trận bằng chứng chờ nhóm đối chiếu toàn văn |
| 6 | Kiểm định có kiểm tra giả định và KTC / cỡ ảnh hưởng | Đạt: Box–Tidwell, VIF, Cook, Hosmer–Lemeshow, Little; KTC 95% ở mọi kết quả chính |
| 7 | Khai báo AI và lịch sử prompt | Đạt: 15 prompt. **Nhóm tự làm:** điền bảng kiểm chứng §3.2 và ký §5 |
| 8 | Claim Register liên kết bằng chứng | Đạt: 35 tuyên bố, mọi file bằng chứng tồn tại, đều có KTC/p hoặc mức bằng chứng |
| 9 | Ẩn danh, không lộ khóa API | Đạt: không có khóa, `.env` hay e-mail ngoài địa chỉ @hust.edu.vn của tác giả/GVHD trên bài báo; dữ liệu chỉ là bản demo PhysioNet đã ẩn danh |
| 10 | Release v1.0.0 | Tag git `v1.0.0` đã có. **Nhóm tự làm:** đẩy lên GitHub và tạo Release (`releases/ISSUES_VA_MILESTONES.md`) |

## Tái lập

`MANIFEST_SHA256.csv` ghi mã băm của 61 tệp CSV/JSON trong `reports/ket_qua/`, `data/processed/`, `claims/`. Môi trường: Python 3.13 và đúng các phiên bản trong `requirements.txt`. Ảnh PNG và tệp .pptx/.docx có thể khác ở mức byte giữa các máy (font, dấu thời gian), nhưng số liệu thì không.
