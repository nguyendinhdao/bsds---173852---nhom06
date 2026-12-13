# 06 · Đánh giá mô hình (Model Evaluation)

Mô hình chính: **M2** (logistic L2, 6 biến tĩnh + 3 biến động, nội suy trung vị). So sánh với **P0** (mọi bệnh nhân nhận xác suất bằng tỷ lệ mắc của tập huấn luyện) và **M0** (chỉ 6 biến tĩnh). Đánh giá chính: eICU, RepeatedStratifiedKFold 5 × 10, dự đoán ngoài fold trung bình theo bệnh nhân (n = 839, 90 lớp 1). Nguồn số liệu: `reports/ket_qua/hai_nguon/06, 07, 09, 10` và notebook `04_model_evaluation.ipynb`.

## 1. Chỉ số hiệu năng và lý do chọn

| Nhóm chỉ số | Chỉ số | Vì sao dùng trong bài toán này |
|---|---|---|
| Phân biệt (không phụ thuộc ngưỡng) | AUROC | Xác suất mô hình xếp một ca có biến cố cao hơn một ca không có |
| Phân biệt khi lớp hiếm | AUPRC, so với tỷ lệ mắc 0,107 | AUROC có thể trông khá khi lớp dương hiếm; AUPRC phản ánh độ chính xác ở nhóm được cảnh báo |
| Hiệu năng tổng thể / hiệu chuẩn | Brier, Brier so với P0 (scaled Brier), độ dốc và hệ số chặn hiệu chuẩn | Bác sĩ đọc xác suất, không chỉ thứ hạng; Van Calster và cs. (2019) |
| Phân loại tại ngưỡng | Sensitivity (Recall), Specificity, PPV (Precision), NPV, Accuracy, F1, kèm KTC Wilson 95% | Quyết định cảnh báo / không cảnh báo |

**Ngưỡng quyết định.** Ngưỡng bằng tỷ lệ mắc trong fold huấn luyện (khoảng 0,107). Ở ngưỡng 0,5, mô hình dự đoán mọi ca là âm tính, với recall 0% và accuracy 89%.

## 2. Kết quả và độ bất định (KTC 95%)

### 2.1. Phân biệt và hiệu chuẩn (eICU, CV 5 × 10, bootstrap 1.000 lần)

| Chỉ số | P0 | M0 | **M2** |
|---|---|---|---|
| AUROC | 0,50 | 0,596 | **0,615 (0,559–0,676)** |
| AUPRC (tỷ lệ mắc 0,107) | 0,108 | — | **0,150 (0,115–0,212)** |
| Brier | 0,0958 | 0,0952 | **0,0950 (0,078–0,112)** |
| Brier tốt hơn P0 | — | — | 0,8%; KTC của chênh lệch (−0,0014; +0,0033) chứa 0; tốt hơn P0 ở 72,5% mẫu bootstrap |
| ΔAUROC so với M0 | — | — | +0,019 (KTC −0,008; +0,051) |
| Độ dốc hiệu chuẩn (lý tưởng 1) | — | — | 0,70 (SE 0,20) |
| Hệ số chặn hiệu chuẩn (lý tưởng 0) | — | — | −0,002 |

**Đọc kết quả.** M2 phân biệt tốt hơn ngẫu nhiên (KTC của AUROC không chứa 0,5) nhưng ở mức khiêm tốn. Thêm 3 biến động chưa cải thiện rõ so với M0. Xác suất trung bình đúng (hệ số chặn ≈ 0), nhưng độ dốc 0,70 < 1 cho thấy dự đoán ở hai đầu quá cực đoan, dấu hiệu quá khớp đúng như phân tích cỡ mẫu dự đoán (docs/05 mục 3.1). Hình: `reports/hinh/h18_roc_pr_eicu.png`, `h19_calibration_hai_nguon.png`.

### 2.2. Phân loại tại ngưỡng = tỷ lệ mắc (eICU, M2)

|  | Thực tế lớp 1 | Thực tế lớp 0 |
|---|---|---|
| Dự đoán lớp 1 (cảnh báo) | **TP = 55** | FP = 309 |
| Dự đoán lớp 0 | FN = 35 | TN = 440 |

| Chỉ số | Giá trị (KTC Wilson 95%) |
|---|---|
| Sensitivity (Recall) | 61,1% (50,8–70,5) |
| Specificity | 58,7% (55,2–62,2) |
| PPV (Precision) | 15,1% (11,8–19,1) |
| NPV | 92,6% (89,9–94,7) |
| Accuracy | 59,0% (55,6–62,3) |
| F1 | 0,24 |

### 2.3. Kiểm định ngoài

| Hướng | n (sự kiện) | AUROC (KTC 95%) | Xác suất TB / tỷ lệ thật | Brier M2 / P0 | Độ dốc hiệu chuẩn |
|---|---|---|---|---|---|
| eICU → MIMIC | 64 (13) | 0,618 (0,447–0,791) | 0,11 / 0,20 | 0,166 / 0,171; sau cập nhật hệ số chặn 0,157 | 0,89 |
| MIMIC → eICU | 839 (90) | 0,586 (0,528–0,644) | 0,23 / 0,11 | 0,127 / 0,105 (kém hơn P0); sau cập nhật 0,103 | 0,28 |

Thứ hạng rủi ro chuyển được sang nguồn mới ở mức tương đương. Xác suất thì không: tỷ lệ mắc hai nơi khác nhau (11% so với 20%), nên trước khi dùng ở bệnh viện mới **bắt buộc hiệu chỉnh lại** (ít nhất là hệ số chặn). Mô hình học từ 64 bệnh nhân MIMIC quá khớp nặng (độ dốc 0,28) và kém hơn cả P0 về Brier.

### 2.4. Theo phân nhóm

Xem docs/07 mục 2 (công bằng). Tóm tắt: AUROC không khác có ý nghĩa giữa giới, nhóm tuổi, dân tộc, nguồn. Tuy nhiên Recall ở bệnh nhân < 65 tuổi chỉ 18,5% so với 79,4% ở nhóm ≥ 65.

## 3. Đánh giá rủi ro lâm sàng

### 3.1. Âm tính giả (FN: bỏ sót, 35/90 ca ở eICU)

- **Hậu quả:** bệnh nhân sắp tăng SCr không được cảnh báo. Nếu bác sĩ dựa vào công cụ, họ có thể chậm rà soát thuốc độc thận (aminoglycoside, vancomycin, thuốc cản quang, NSAID), chậm điều chỉnh dịch và huyết áp, chậm hiệu chỉnh liều thuốc thải qua thận. AKI có thể tiến triển nặng hơn, đến mức cần lọc máu.
- **Mức độ:** 39% ca bị bỏ sót, và tỷ lệ này tập trung ở người < 65 tuổi (Recall 18,5%).
- **Giảm thiểu:** công cụ chỉ **bổ sung**, không thay thế quy trình theo dõi SCr và nước tiểu thường quy. Không dùng kết quả "nguy cơ thấp" để bớt xét nghiệm. NPV 92,6% nghe cao nhưng gần bằng tỷ lệ không mắc nền (89,3%), nên một kết quả âm tính hầu như không thêm thông tin.

### 3.2. Dương tính giả (FP: báo động nhầm, 309 ca)

- **Hậu quả:** cứ khoảng 6–7 cảnh báo thì chỉ 1 đúng (PPV 15%). Hệ quả là xét nghiệm thêm, có thể bớt thuốc cần thiết (ví dụ tránh kháng sinh hay thuốc cản quang khi chẩn đoán cần), truyền dịch thừa (nguy cơ quá tải dịch), và **mệt mỏi vì báo động** (alert fatigue) khiến bác sĩ bỏ qua cả cảnh báo đúng.
- **Giảm thiểu:** cảnh báo nên dẫn đến hành động rẻ, ít hại (rà soát danh sách thuốc, đặt xét nghiệm SCr ngày hôm sau), không dẫn đến can thiệp mạnh. Nếu triển khai, ngưỡng nên được chọn cùng bác sĩ dựa trên phân tích lợi ích ròng (decision curve), không chỉ theo tỷ lệ mắc.

### 3.3. Đánh đổi giữa FN và FP

Hạ ngưỡng thì Recall tăng nhưng FP tăng mạnh vì lớp 0 đông gấp 8 lần lớp 1. Với AUROC 0,615, không có ngưỡng nào đạt cùng lúc Recall và PPV chấp nhận được về lâm sàng. Đây là giới hạn của thông tin đầu vào, không phải của cách chọn ngưỡng.

## 4. Giới hạn của đánh giá

1. **Cỡ mẫu** dưới yêu cầu Riley (903 so với khoảng 1.017), nên quá khớp (độ dốc 0,70); KTC kiểm định ngoài trên MIMIC rất rộng (13 sự kiện).
2. **Nhãn** chỉ theo SCr (không có nước tiểu): bỏ sót AKI thể thiểu niệu, và một số tăng SCr do pha loãng/cô đặc máu có thể bị tính nhầm.
3. **Dữ liệu demo** là mẫu con của MIMIC-IV và eICU; kết quả cần kiểm chứng trên bộ đầy đủ.
4. **Không đánh giá tác động lâm sàng**: chưa có phân tích lợi ích ròng hay thử nghiệm tiến cứu; chưa đo thời gian cảnh báo trước khi SCr tăng.
5. **Đặc trưng động** phụ thuộc tần suất ghi sinh hiệu, khác giữa hai hệ thống bệnh án (docs/02).
6. **AUROC chính tính trên dự đoán ngoài fold đã lấy trung bình qua 10 lần lặp**, nên có thể khác AUROC của một mô hình đơn lẻ. AUROC và Brier của từng lần lặp được lưu trong `hai_nguon/05_eicu_chi_so_theo_lan_lap.csv` để đối chiếu.
