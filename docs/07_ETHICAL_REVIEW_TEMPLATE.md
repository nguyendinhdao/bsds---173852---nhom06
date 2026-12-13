# 07 · Đánh giá đạo đức nghiên cứu (Ethical Review)

## 1. Quyền riêng tư và bảo mật (Privacy)

| Nội dung | Thực hiện |
|---|---|
| Nguồn dữ liệu | Chỉ dùng hai bộ **demo công khai** trên PhysioNet (MIMIC-IV Demo 2.2, eICU-CRD Demo 2.0.1), giấy phép ODbL 1.0, không cần ký DUA. Nhóm không thu thập dữ liệu bệnh nhân mới và không truy cập dữ liệu bệnh viện. |
| Ẩn danh theo HIPAA | PhysioNet đã ẩn danh theo HIPAA Safe Harbor: bỏ tên, địa chỉ, số hồ sơ, ngày sinh, số điện thoại…; ngày tháng dịch ngẫu nhiên theo từng bệnh nhân; tuổi > 89 được gộp. Mã `subject_id`, `stay_id`, `uniquepid` là mã ngẫu nhiên, không liên kết được với người thật. |
| GDPR | Dữ liệu đã ẩn danh không còn là "dữ liệu cá nhân" theo GDPR (Điều 4(1), Recital 26), với điều kiện không tái định danh. Nhóm cam kết **không cố tái định danh** bệnh nhân, không ghép với nguồn dữ liệu ngoài. |
| Thông tin trong repo | Chỉ chứa dữ liệu demo đã ẩn danh và dữ liệu phái sinh từ đó. Không có tệp PHI nào khác. Kết quả công bố ở mức tổng hợp (bảng, hình); không có hình hay bảng nào nêu một bệnh nhân với chi tiết có thể nhận dạng. Mã bệnh nhân xuất hiện trong bảng minh chứng (ví dụ ca thay đổi nhãn do lọc máu) là mã ẩn danh của PhysioNet. |
| Bí mật kỹ thuật | Không có khóa API, mật khẩu hay token trong mã nguồn hoặc lịch sử commit (`.gitignore` chặn `.env`, `*.key`, `credentials*.json`; đã quét trước khi phát hành, xem `releases/v1.0.0/RELEASE_NOTES.md`). |
| Chia sẻ dữ liệu với dịch vụ bên ngoài | Phạm vi chia sẻ giới hạn ở các bản demo công khai đã được PhysioNet ẩn danh. |

## 2. Công bằng và thiên kiến (Fairness & Bias)

### 2.1. Phương pháp

Hiệu năng của M2 được so giữa các phân nhóm nhạy cảm, dùng dự đoán ngoài fold (eICU, CV 5 × 10) và ngưỡng chung = tỷ lệ mắc của fold huấn luyện. Riêng phân nhóm theo nguồn dùng CV gộp 903 bệnh nhân. KTC 95% bằng bootstrap 1.000 lần trong từng nhóm. Nguồn: `reports/ket_qua/bo_sung/10_cong_bang_phan_nhom.csv`, hình `reports/hinh/h27_cong_bang_phan_nhom.png`, notebook 06.

### 2.2. Kết quả

| Phân nhóm | n (sự kiện) | AUROC (KTC 95%) | Recall (KTC 95%) | FPR | Precision | O/E (KTC 95%) |
|---|---|---|---|---|---|---|
| Nam | 491 (51) | 0,636 (0,556–0,709) | 0,61 (0,47–0,75) | 0,38 | 0,16 | 1,00 (0,76–1,27) |
| Nữ | 348 (39) | 0,590 (0,492–0,684) | 0,62 (0,46–0,77) | 0,46 | 0,15 | 1,00 (0,71–1,29) |
| *Chênh AUROC Nam − Nữ* | | *+0,046 (−0,089; +0,162)* | | | | |
| < 65 tuổi | 372 (27) | 0,580 (0,476–0,688) | **0,19 (0,05–0,33)** | 0,11 | 0,12 | 0,99 (0,65–1,34) |
| ≥ 65 tuổi | 467 (63) | 0,577 (0,498–0,652) | **0,79 (0,69–0,90)** | 0,67 | 0,16 | 1,00 (0,79–1,23) |
| *Chênh AUROC < 65 − ≥ 65* | | *+0,003 (−0,121; +0,132)* | | | | |
| Da trắng | 668 (66) | 0,616 (0,549–0,683) | 0,62 (0,50–0,74) | 0,44 | 0,13 | 0,89 (0,70–1,09) |
| Người Mỹ gốc Phi | 72 (11) | 0,566 (0,368–0,765) | 0,55 (0,25–0,85) | 0,36 | 0,21 | 1,54 (0,81–2,43) |
| Khác / không rõ | 99 (13) | 0,710 (0,512–0,860) | 0,62 (0,33–0,86) | 0,27 | 0,26 | 1,42 (0,79–2,14) |
| *Chênh AUROC Da trắng − còn lại* | | *−0,025 (−0,173; +0,127)* | | | | |
| Nguồn MIMIC (CV gộp) | 64 (13) | 0,640 (0,467–0,804) | 0,69 (0,43–0,93) | 0,47 | 0,27 | **1,72 (1,00–2,56)** |
| Nguồn eICU (CV gộp) | 839 (90) | 0,614 (0,555–0,673) | 0,56 (0,46–0,66) | 0,40 | 0,14 | 0,94 (0,76–1,12) |

O/E = tỷ lệ biến cố quan sát / xác suất dự đoán trung bình; O/E > 1 nghĩa là mô hình đánh giá thấp nguy cơ.

### 2.3. Diễn giải

1. **Khả năng xếp hạng (AUROC) không khác có ý nghĩa** giữa giới, nhóm tuổi, dân tộc, nguồn: mọi KTC của chênh lệch chứa 0.
2. **Bất bình đẳng theo tuổi tại ngưỡng chung là phát hiện quan trọng nhất.** Mô hình bỏ sót khoảng 4/5 ca ở bệnh nhân < 65 tuổi (Recall 0,19), trong khi báo động nhầm ở 2/3 bệnh nhân ≥ 65 tuổi không mắc (FPR 0,67). Nguyên nhân: tuổi là yếu tố dự báo mạnh nhất (aOR 1,28 mỗi 10 năm), nên điểm nguy cơ của người trẻ hiếm khi vượt ngưỡng. Đây là đánh đổi điển hình giữa "hiệu chuẩn tốt trong từng nhóm" (O/E ≈ 1 ở cả hai nhóm tuổi) và "tỷ lệ phát hiện ngang nhau" (equal opportunity). Hai tiêu chí này không thể đạt cùng lúc khi tỷ lệ mắc khác nhau (7,3% so với 13,5%).
3. **Dân tộc thiểu số**: cỡ mẫu nhỏ (72 và 99), KTC rất rộng, nên **không đủ bằng chứng để kết luận mô hình công bằng hay không**. O/E 1,4–1,5 gợi ý có thể đánh giá thấp nguy cơ ở các nhóm này, cần kiểm tra trên dữ liệu lớn hơn. Biến dân tộc chỉ có ở eICU và ghi theo phân loại của bệnh viện Hoa Kỳ.
4. **Theo nguồn**: mô hình gộp đánh giá thấp nguy cơ ở MIMIC (O/E 1,72), vì eICU chiếm 93% dữ liệu huấn luyện và có tỷ lệ mắc thấp hơn. Áp dụng ở bệnh viện có tỷ lệ mắc khác phải hiệu chỉnh lại.
5. **Thiên kiến từ dữ liệu**: (a) chỉ có dữ liệu Hoa Kỳ, chưa đại diện bệnh nhân Việt Nam (khác cơ cấu bệnh, chỉ số khối cơ thể, cách xét nghiệm); (b) lactate được đo có chọn lọc (MAR/MNAR, docs/02); (c) creatinine phụ thuộc khối cơ, nên cùng mức tổn thương thận, người ít cơ (nữ, cao tuổi gầy) có thể tăng SCr ít hơn. Nhãn có thể thiên lệch theo giới và tuổi.
6. **Không dùng biến nhạy cảm làm đầu vào.** Giới và dân tộc không có trong mô hình; tuổi có vì là yếu tố sinh lý đã biết của AKI.

### 2.4. Khuyến nghị giảm thiểu

- Nếu triển khai: báo cáo hiệu năng theo nhóm tuổi; cân nhắc ngưỡng riêng theo nhóm tuổi **chỉ khi** bác sĩ đồng ý với đánh đổi (tăng FP ở người trẻ).
- Kiểm tra lại công bằng trên MIMIC-IV và eICU đầy đủ (đủ cỡ mẫu cho nhóm thiểu số), và trên dữ liệu Việt Nam trước khi dùng tại chỗ.

## 3. An toàn triển khai (Safety & Deployment Risks)

| Nguyên tắc | Cam kết của nhóm |
|---|---|
| Vai trò | Mô hình là **công cụ hỗ trợ ra quyết định lâm sàng (CDSS)** ở mức nghiên cứu. **Không** chẩn đoán AKI và **không** thay thế đánh giá của bác sĩ hay theo dõi SCr/nước tiểu theo KDIGO. |
| Có con người giám sát (human-in-the-loop) | Mọi cảnh báo phải được bác sĩ xem xét; hệ thống không tự động đổi thuốc, dịch hay y lệnh. Bác sĩ có quyền và trách nhiệm bỏ qua cảnh báo. |
| Không dùng "nguy cơ thấp" để giảm chăm sóc | Do Recall 61% (19% ở người < 65 tuổi), kết quả âm tính không được dùng để giảm xét nghiệm hay theo dõi. |
| Hiện trạng | **Chưa sẵn sàng triển khai**: AUROC khiêm tốn (0,615), Brier gần P0, chưa đủ cỡ mẫu theo Riley 2020, chưa kiểm định tiến cứu, chưa đánh giá trên dữ liệu Việt Nam, chưa phân tích lợi ích ròng. |
| Điều kiện trước khi thử nghiệm lâm sàng | (1) Kiểm định ngoài trên dữ liệu đủ lớn và tại cơ sở áp dụng; (2) hiệu chỉnh lại theo tỷ lệ mắc địa phương; (3) phân tích decision curve cùng bác sĩ; (4) phê duyệt của Hội đồng đạo đức trong nghiên cứu y sinh học; (5) theo dõi trôi dữ liệu (data drift) và hiệu năng sau triển khai. |
| Minh bạch | Hệ số mô hình, mã nguồn, giới hạn và kết quả công bằng được công bố đầy đủ trong repo. Báo cáo theo TRIPOD. |

## 4. Phê duyệt đạo đức

Nghiên cứu dùng dữ liệu thứ cấp, công khai và đã ẩn danh, không can thiệp và không tiếp xúc bệnh nhân. Bản demo được PhysioNet phát hành mở theo ODbL, không đòi chứng chỉ đào tạo hay thoả thuận sử dụng dữ liệu. Nhóm đánh giá rằng phạm vi bài tập học phần không cần xin phê duyệt của hội đồng đạo đức (IRB); **GVHD cần xác nhận điểm này** (☐ đã xác nhận). Mọi nghiên cứu tiếp theo trên dữ liệu bệnh viện thật, hoặc trên bản MIMIC-IV/eICU đầy đủ (cần chứng chỉ CITI và ký DUA), phải làm thủ tục tương ứng trước.
