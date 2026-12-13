# 01 · Câu hỏi lâm sàng (Clinical Question)

**Đề tài:** Phân tích các yếu tố nguy cơ dẫn đến tổn thương thận cấp tính ở bệnh nhân ICU bằng hồi quy đa biến và kiểm chuẩn mô hình
**Nhóm 6:** Phạm Văn Bình (202414475), Nguyễn Đình Đạo (202414478) · GVHD: TS. Trần Anh Vũ, ThS. Hoàng Quang Huy

## 1. Bối cảnh (Background)

**Thực trạng.** Tổn thương thận cấp (AKI) gặp ở khoảng một nửa số bệnh nhân hồi sức tích cực và làm tăng tử vong, thời gian nằm viện và nguy cơ bệnh thận mạn về sau (Hoste và cs., 2015). Tiêu chuẩn KDIGO 2012 chẩn đoán AKI dựa trên creatinine huyết thanh (SCr) và lượng nước tiểu. Vấn đề là SCr thường tăng muộn 24–48 giờ so với tổn thương thật. Khi SCr đã tăng, cơ hội phòng ngừa (tránh thuốc độc thận, tối ưu huyết động, theo dõi sát) phần lớn đã qua.

**Khoảng trống tri thức.**

1. Nhiều mô hình dự báo AKI ở ICU báo AUROC 0,74–0,91, nhưng đa số được phát triển và kiểm định trên một cơ sở dữ liệu (thường là MIMIC-III), chia tập một lần và ít báo hiệu chuẩn. Chưa rõ thông tin trong 24 giờ đầu dự báo được đến đâu khi đánh giá nghiêm ngặt (kiểm định chéo lặp, hiệu chuẩn, kiểm định ngoài sang bệnh viện khác).
2. Các yếu tố đơn giản, sẵn có ở mọi ICU (tuổi, huyết áp, nhịp tim, BUN, lactate, thuốc vận mạch) và *diễn biến* huyết áp trong 24 giờ đầu (dao động, xu hướng tăng/giảm) đóng góp độc lập bao nhiêu thì chưa được định lượng trên dữ liệu mở có thể tái lập.

## 2. Các bên liên quan (Stakeholders)

| Bên liên quan | Lợi ích / tác động |
|---|---|
| Bác sĩ hồi sức | Nhận cảnh báo sớm tại giờ 24 để rà soát thuốc độc thận, dịch truyền, huyết áp mục tiêu. Gánh chịu báo động giả nếu ngưỡng quá thấp. |
| Điều dưỡng ICU | Tần suất xét nghiệm SCr, theo dõi nước tiểu có thể tăng ở nhóm được cảnh báo. |
| Bệnh nhân và gia đình | Hưởng lợi nếu phát hiện sớm giảm được AKI nặng hoặc lọc máu. Chịu rủi ro nếu bị bỏ sót (âm tính giả) hoặc can thiệp thừa (dương tính giả). |
| Dược sĩ lâm sàng | Dùng danh sách nguy cơ để ưu tiên hiệu chỉnh liều thuốc thải qua thận. |
| Quản lý bệnh viện, kỹ sư CNTT y tế | Quyết định có tích hợp công cụ vào hệ thống bệnh án điện tử không; cần biết mô hình có giữ hiệu năng khi chuyển bệnh viện. |
| Nhóm nghiên cứu, giảng viên | Đánh giá tính tái lập và trung thực của quy trình phân tích. |

## 3. Câu hỏi theo khung PECO

Đây là nghiên cứu quan sát hồi cứu (không có can thiệp), nên dùng khung PECO.

| Thành phần | Nội dung |
|---|---|
| **P – Population** | Người lớn (≥ 18 tuổi), lượt ICU đầu tiên, nằm ICU ≥ 24 giờ, chưa có tín hiệu tăng SCr trước giờ 24 và có ít nhất một giá trị SCr trong giờ 24–72. Nguồn: MIMIC-IV Clinical Database Demo 2.2 (1 bệnh viện, Boston) và eICU-CRD Demo 2.0.1 (186 mã bệnh viện, Hoa Kỳ). Tập phân tích: 903 bệnh nhân (64 MIMIC + 839 eICU). |
| **E – Exposures** | 9 đặc trưng đo trong giờ 0–24. **6 biến tĩnh:** tuổi, MAP trung vị, nhịp tim trung vị, BUN, lactate, có dùng thuốc vận mạch. **3 biến động:** độ lệch chuẩn MAP, độ lệch chuẩn nhịp tim, ΔMAP (trung vị 12–24 h trừ trung vị 0–12 h). |
| **C – Comparator** | So sánh trong nội bộ phơi nhiễm (mỗi 10 năm tuổi, mỗi 10 mmHg ΔMAP…). Với mô hình dự báo: so với P0 (chỉ dự đoán bằng tỷ lệ mắc) và M0 (chỉ 6 biến tĩnh). |
| **O – Outcome** | Tín hiệu tăng SCr trong giờ 24–72: tăng ≥ 0,3 mg/dL so với giá trị nhỏ nhất 48 giờ trước, hoặc ≥ 1,5 lần giá trị nhỏ nhất 7 ngày trước (thành phần creatinine của KDIGO 2012). Biến nhị phân y ∈ {0, 1}. |

**Câu hỏi nghiên cứu.**

- **Q1 (dự báo):** Ở bệnh nhân ICU người lớn, 9 đặc trưng đo trong 24 giờ đầu có dự báo tín hiệu tăng SCr giờ 24–72 tốt hơn việc chỉ dùng tỷ lệ mắc (P0) không? Thêm 3 đặc trưng động có cải thiện so với 6 đặc trưng tĩnh (M2 so với M0) không? Mô hình có giữ hiệu năng khi áp dụng sang cơ sở dữ liệu khác không?
- **Q2 (yếu tố nguy cơ):** Sau khi hiệu chỉnh lẫn nhau và hiệu chỉnh khác biệt nguồn dữ liệu, yếu tố nào liên quan độc lập với tín hiệu tăng SCr?

## 4. Giả thuyết (Hypothesis)

| | H0 (giả thuyết không) | Ha (giả thuyết đối) | Kiểm định / ước lượng |
|---|---|---|---|
| H1 · Phân biệt | AUROC của M2 = 0,5 | AUROC của M2 > 0,5 | KTC 95% bootstrap của AUROC không chứa 0,5 |
| H2 · Giá trị gia tăng | AUROC(M2) − AUROC(M0) = 0 | AUROC(M2) − AUROC(M0) > 0 | KTC 95% bootstrap ghép cặp của chênh lệch |
| H3 · Hiệu năng tổng thể | Brier(M2) = Brier(P0) | Brier(M2) < Brier(P0) | KTC 95% bootstrap ghép cặp của chênh lệch Brier |
| H4 · Yếu tố nguy cơ | Với từng biến j: βⱼ = 0 (aOR = 1) trong mô hình logistic đa biến | βⱼ ≠ 0 | Kiểm định Wald hai phía, α = 0,05, KTC 95% (quy tắc Rubin trên 20 bộ nội suy) |
| H5 · Khả năng chuyển giao | AUROC khi kiểm định ngoài = 0,5 | AUROC > 0,5 | KTC 95% bootstrap, hai chiều eICU ↔ MIMIC |

H1–H3 và H5 đánh giá mô hình dự báo, H4 đánh giá yếu tố nguy cơ. Đây là nghiên cứu thăm dò; các p-value ở H4 không hiệu chỉnh đa so sánh và được diễn giải cùng KTC.

## 5. Tác động kỳ vọng (Expected Impact)

- **Quy trình lâm sàng:** nếu mô hình đạt, nó có thể đóng vai trò công cụ hỗ trợ quyết định (CDSS) ở giờ 24: đánh dấu bệnh nhân nguy cơ cao để bác sĩ rà soát. Công cụ không tự động thay đổi điều trị (xem docs/07).
- **Tri thức:** định lượng trung thực mức dự báo đạt được với dữ liệu tối thiểu. Kết quả âm tính (AUROC khiêm tốn, Brier gần P0) cũng là thông tin hữu ích: nó cho thấy cần thêm dữ liệu (nước tiểu, thuốc độc thận, bệnh nền) trước khi triển khai.
- **Phương pháp:** đưa ra một quy trình mở, tái lập được trên dữ liệu PhysioNet, có kiểm định ngoài và đánh giá hiệu chuẩn, để các nhóm sau dùng làm khung so sánh.

## 6. Kết quả trả lời câu hỏi (cập nhật sau phân tích)

| Giả thuyết | Kết quả | Bằng chứng |
|---|---|---|
| H1 | Bác bỏ H0: AUROC M2 trong eICU 0,615 (KTC 95% 0,56–0,68) | `reports/ket_qua/hai_nguon/06_eicu_hieu_nang_P0_M0_M3.csv` |
| H2 | Không bác bỏ H0: ΔAUROC M2 − M0, KTC 95% −0,008 đến +0,051 | `reports/ket_qua/hai_nguon/07_eicu_bootstrap_KTC.csv` |
| H3 | Không bác bỏ H0: Brier M2 0,0950 so với P0 0,0958; KTC của chênh lệch chứa 0 | như trên |
| H4 | Tuổi (aOR 1,28 mỗi 10 năm, 1,10–1,48, p = 0,001) và ΔMAP (aOR 0,77 mỗi 10 mmHg, 0,62–0,96, p = 0,017) có liên quan; các biến khác KTC chứa 1 | `reports/ket_qua/hai_nguon/15_yeu_to_nguy_co_da_bien_gop_MI20.csv` |
| H5 | eICU → MIMIC: AUROC 0,618 (0,45–0,79), KTC chứa 0,5 nên chưa bác bỏ được H0; MIMIC → eICU: AUROC 0,586 | `reports/ket_qua/hai_nguon/09_kiem_dinh_ngoai.csv` |

Toàn bộ tuyên bố được liệt kê kèm bằng chứng trong `claims/CLAIM_REGISTER.csv`.
