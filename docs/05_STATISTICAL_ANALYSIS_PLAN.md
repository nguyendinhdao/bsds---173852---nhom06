# 05 · Kế hoạch phân tích thống kê (Statistical Analysis Plan, SAP)

## 0. Lịch sử phiên bản của SAP (minh bạch về thời điểm)

Bảng dưới ghi thời điểm xác định từng phân tích để phân biệt các quyết định có trước kết quả với các kiểm tra bổ sung.

| Giai đoạn | Nội dung được định trước | Ghi chú |
|---|---|---|
| Tuần 8–10 (MIMIC) | Định nghĩa nhãn tăng SCr giờ 24–72; tiêu chí loại trừ; 9 đặc trưng giờ 0–24; mô hình P0, M0–M3; logistic L2 với C = 0,25; ngưỡng phân loại = tỷ lệ mắc của fold huấn luyện; seed 20261121 | Ghi trong báo cáo tuần 8–10 |
| Tuần 11–12 (MIMIC) | Sửa solver liblinear → lbfgs (lỗi lập trình, xác suất trung bình 0,29 → 0,20); 100 seed; bootstrap; mô hình hai biến (tuổi, vận mạch) | `claims/BANG_HIEU_CHINH.csv` ghi từng sửa đổi |
| Giai đoạn cuối, trước khi chạy eICU | Áp dụng **nguyên** định nghĩa nhãn, đặc trưng, mô hình và ngưỡng cho eICU; thêm CV 5 × 10, gộp hai nguồn, kiểm định ngoài hai chiều; hồi quy đa biến 9 biến + nguồn, MI m = 20 | Không đổi định nghĩa hay siêu tham số sau khi thấy kết quả eICU |
| Giai đoạn cuối, sau khi có kết quả chính | Kiểm định MCAR, kiểm tra giả định logistic, tính cỡ mẫu Riley, OR phát hiện được, công bằng theo phân nhóm | Bổ sung theo sổ tay học phần. Đây là **phân tích kiểm tra**, không dùng để chọn lại mô hình hay đổi kết luận chính. |

## 1. Định nghĩa biến số

| Vai trò | Biến | Đo lường |
|---|---|---|
| **Biến phụ thuộc (outcome)** | `y`: tín hiệu tăng SCr giờ 24–72 (≥ 0,3 mg/dL so với min 48 h, hoặc ≥ 1,5 lần min 7 ngày) | Nhị phân |
| **Biến độc lập (predictors)**, tĩnh | Tuổi (mỗi 10 năm), MAP trung vị (mỗi 10 mmHg), nhịp tim trung vị (mỗi 10 lần/phút), BUN (mỗi 10 mg/dL), lactate (mỗi 1 mmol/L), thuốc vận mạch (có/không) | Giờ 0–24 |
| **Biến độc lập**, động | SD MAP (mỗi 5 mmHg), SD nhịp tim (mỗi 5 lần/phút), ΔMAP = trung vị 12–24 h − trung vị 0–12 h (mỗi 10 mmHg) | Giờ 0–24 |
| **Biến gây nhiễu / hiệu chỉnh** | Nguồn dữ liệu (eICU so với MIMIC): khác tỷ lệ mắc, tần suất ghi, quần thể. Trong mô hình đa biến, 9 biến được hiệu chỉnh lẫn nhau. | Nhị phân |
| **Biến phân nhóm** (không vào mô hình) | Giới, nhóm tuổi (< 65 / ≥ 65), dân tộc (eICU) | Dùng cho đánh giá công bằng |
| **Biến cho phân tích độ nhạy** | ESRD hoặc lọc máu mạn; điều trị thay thế thận giờ 24–72 | Nhị phân |

**Không đưa vào mô hình** vì dễ gây rò rỉ thông tin hoặc nằm trên đường nhân quả: SCr giờ 0–24, lượng nước tiểu, thuốc dùng sau giờ 24.

## 2. Phương pháp và giả định

| Câu hỏi | Phương pháp | Giả định | Kiểm tra giả định | Kết quả kiểm tra |
|---|---|---|---|---|
| Mô tả hai lớp (Bảng 1) | Trung vị [IQR], n (%); Mann–Whitney U cho biến liên tục, χ² cho biến phân loại | Quan sát độc lập | Mỗi bệnh nhân chỉ một lượt ICU | Đạt |
| Q1 · Dự báo (H1–H3) | Logistic L2 (C = 0,25, lbfgs), chuẩn hoá z-score, nội suy trung vị hoặc IterativeImputer × 5, mọi bước học trong fold; RepeatedStratifiedKFold 5 × 10 (eICU, gộp), 3 × 2 và 100 seed (MIMIC) | Quan sát độc lập; dự đoán ngoài fold không rò rỉ thông tin | Pipeline fit trong fold; `assert` thứ tự `idx` | Đạt |
| KTC hiệu năng | Bootstrap ghép cặp 1.000 lần trên dự đoán ngoài fold (phân vị 2,5–97,5%) | Mẫu đại diện quần thể nguồn | — | — |
| Hiệu chuẩn | Hồi quy logistic của y theo logit(p): độ dốc hiệu chuẩn, hệ số chặn với offset; Brier; Hosmer–Lemeshow (mô hình giải thích) | — | — | — |
| H5 · Kiểm định ngoài | Huấn luyện một nguồn, đánh giá nguồn kia; cập nhật hệ số chặn để tham khảo | Định nghĩa biến giống nhau giữa nguồn | Cùng script trích xuất, cùng luật nhãn | Khác tần suất ghi sinh hiệu (docs/02) |
| Q2 · Yếu tố nguy cơ (H4) | Logistic **không phạt**, 9 biến + nguồn, tập gộp; MI m = 20 (IterativeImputer BayesianRidge, có y); quy tắc Rubin; Wald hai phía α = 0,05 | (a) tuyến tính giữa biến liên tục và logit; (b) không đa cộng tuyến nặng; (c) không có điểm ảnh hưởng chi phối; (d) quan sát độc lập; (e) đủ sự kiện trên mỗi tham số | (a) Box–Tidwell, gộp Rubin, hiệu chỉnh Holm; (b) VIF; (c) Cook's distance, fit lại khi bỏ 1% điểm ảnh hưởng nhất; (d) một lượt/BN; (e) EPV | Bảng dưới |

**Kết quả kiểm tra giả định của mô hình aOR** (`reports/ket_qua/bo_sung/04–07`, notebook 06):

| Giả định | Tiêu chí | Kết quả | Đánh giá |
|---|---|---|---|
| Tuyến tính logit (Box–Tidwell, 8 biến liên tục) | p của x·ln(x) ≥ 0,05 | p thô 0,19–0,92; p Holm = 1,00 cho cả 8 biến | Đạt |
| Đa cộng tuyến | VIF < 5 | VIF 1,01–1,17 (lớn nhất qua 20 bộ: 1,18) | Đạt |
| Điểm ảnh hưởng | Cook's D < 0,5; kết luận không đổi khi bỏ điểm ảnh hưởng | Cook's D lớn nhất 0,065; 0 điểm > 0,5. 81 điểm vượt 4/n, gồm 80 sự kiện; điều này bình thường khi kết cục hiếm. Bỏ 9 điểm lớn nhất (1%): tuổi aOR 1,35 (1,15–1,58), ΔMAP 0,71 (0,56–0,90), cùng chiều và vẫn có ý nghĩa. | Đạt; kết luận ổn định |
| Phù hợp (Hosmer–Lemeshow, 10 nhóm) | p ≥ 0,05 | χ² trung vị 3,53 (df 8), p trung vị 0,90 (0,59–0,99 qua 20 bộ) | Đạt |
| EPV | ≥ 10 (Peduzzi 1996) | 103 sự kiện / 10 tham số = 10,3 | Vừa đạt, sát ngưỡng |

## 3. Cỡ mẫu và lực kiểm định

**Tham số chung:** α = 0,05 (hai phía), lực 1 − β = 0,80, tỷ lệ mắc φ = 103/903 = 0,114.

### 3.1. Mô hình dự báo: tiêu chí Riley và cs. (2020)

Số tham số P = 9. R²CS lớn nhất có thể là 1 − (φ^φ (1−φ)^(1−φ))² = 0,508. Nguồn: `bo_sung/08_co_mau_riley_2020.csv`.

| Kịch bản R² kỳ vọng | Tiêu chí 1: shrinkage ≥ 0,9 | Tiêu chí 2: lạc quan R² ≤ 0,05 | Tiêu chí 3: hệ số chặn ± 0,05 | **Cần** | Hiện có |
|---|---|---|---|---|---|
| Khuyến nghị: R²Nagelkerke = 0,15 (R²CS = 0,076) | 1 017 | 336 | 156 | **1 017 BN (117 sự kiện)** | 903 BN (103 sự kiện) |
| R²CS biểu kiến của dữ liệu (0,033) | 2 417 | 344 | 156 | **2 417 BN (276 sự kiện)** | như trên |

**Kết luận.** Tập gộp **chưa đủ** cho mô hình 9 biến không phạt. Ước tính shrinkage cần khoảng 0,9 mà dữ liệu chưa đạt. Biện pháp đã định trước: (1) phạt L2 (C = 0,25); (2) đánh giá bằng CV lặp, không báo hiệu năng biểu kiến; (3) báo độ dốc hiệu chuẩn, M2 eICU = 0,70, < 1 đúng như dự đoán khi quá khớp. MIMIC đơn lẻ (64 BN, 13 sự kiện) thấp hơn yêu cầu hơn 10 lần. Đây là lý do bổ sung eICU.

### 3.2. Yếu tố nguy cơ: OR nhỏ nhất phát hiện được (xấp xỉ Hsieh 1998)

Công thức: β* = (z₀,₉₇₅ + z₀,₈₀) · √VIF / (√(n·φ·(1−φ)) · SD(x)), OR = exp(β* × đơn vị). Nguồn: `bo_sung/09_OR_phat_hien_duoc_alpha005_luc080.csv`.

| Biến (đơn vị) | MIMIC (n = 64) | eICU (n = 839) | Gộp (n = 903) | aOR quan sát (gộp) |
|---|---|---|---|---|
| Tuổi (mỗi 10 năm) | ≥ 1,70 | ≥ 1,22 | ≥ 1,20 | 1,28 |
| ΔMAP (mỗi 10 mmHg) | ≤ 0,33 hoặc ≥ 3,06 | ≤ 0,72 | ≤ 0,73 | 0,77 |
| Thuốc vận mạch (có/không) | ≥ 6,99 | ≥ 2,98 | ≥ 2,62 | 1,38 |

**Diễn giải.** Với tập gộp, nghiên cứu có lực 80% để phát hiện OR từ khoảng 1,20 mỗi 10 năm tuổi; aOR quan sát 1,28 nằm trên ngưỡng này. Với thuốc vận mạch, chỉ phát hiện được OR ≥ 2,6, nên **không có ý nghĩa thống kê không có nghĩa là không có liên quan**: aOR 1,38 (0,76–2,53) chỉ cho thấy nghiên cứu thiếu lực cho biến này. Lactate khuyết 72%, nên lực thực tế cho lactate thấp hơn bảng. Nhóm **không báo "lực hậu nghiệm"** (post-hoc power) vì đó chỉ là biến đổi của p-value.

## 4. Phân tích thay thế và độ nhạy

| Tình huống / vi phạm | Phương án | Đã thực hiện | Kết quả |
|---|---|---|---|
| Biến liên tục lệch phân phối | Mô tả bằng trung vị [IQR], kiểm định Mann–Whitney U thay t-test | Có (Bảng 1) | — |
| Vi phạm tuyến tính logit | Biến đổi log hoặc spline bậc ba hạn chế | Không cần (Box–Tidwell đạt) | — |
| Dữ liệu khuyết không MCAR | MI m = 20 có y; so với nội suy trung vị và IterativeImputer trong mô hình dự báo | Có | IterativeImputer gần như không đổi kết quả: AUROC M3 0,615 so với M2 0,615; Brier 0,0948 so với 0,0950 |
| Mất cân bằng lớp | Dời ngưỡng = tỷ lệ mắc (chọn); so với ngưỡng 0,5 và trọng số lớp `balanced` | Có (`hai_nguon/12`) | Trọng số lớp làm xác suất quá cao, Brier xấu hơn |
| Nhãn có thể sai do lọc máu | Loại ESRD/lọc máu mạn; tính RRT giờ 24–72 là sự kiện | Có (`hai_nguon/17`) | AUROC 0,624 và 0,614, gần mô hình chính 0,615 |
| Phụ thuộc cách chia | 100 seed (MIMIC), CV 5 × 10 (eICU) | Có | MIMIC: trung vị AUROC 0,58 [0,48–0,67] |
| Khác biệt nguồn | Biến nguồn trong mô hình aOR; kiểm định ngoài hai chiều; cập nhật hệ số chặn | Có | aOR eICU so với MIMIC 0,46 |
| Điểm ảnh hưởng | Bỏ 1% điểm Cook's D lớn nhất | Có (`bo_sung/07`) | Kết luận không đổi |
| Hiệu năng khác nhau giữa phân nhóm | AUROC, Recall, FPR, O/E theo giới, tuổi, dân tộc, nguồn | Có (`bo_sung/10`, docs/07) | Recall < 65 tuổi thấp |

## 5. Quy ước báo cáo

- Mọi ước lượng đi kèm KTC 95%; p-value ghi 3 chữ số, "< 0,001" khi nhỏ hơn.
- Không hiệu chỉnh đa so sánh cho 10 hệ số aOR (nghiên cứu thăm dò), nhưng diễn giải theo KTC và ghi rõ trong giới hạn. Box–Tidwell có hiệu chỉnh Holm.
- Báo cáo theo TRIPOD (Collins và cs., 2015) cho phần mô hình dự báo.
