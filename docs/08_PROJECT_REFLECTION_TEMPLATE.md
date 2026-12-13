# 08 · Tổng kết và bài học kinh nghiệm (Project Reflection)

## 1. Kết quả chính

- Dựng cùng một định nghĩa nhãn (tín hiệu tăng SCr giờ 24–72) và 9 đặc trưng giờ 0–24 trên **hai cơ sở dữ liệu độc lập**: MIMIC-IV Demo và eICU-CRD Demo, tổng 903 bệnh nhân, 103 ca lớp 1.
- Đánh giá mô hình bằng kiểm định chéo lặp, khoảng tin cậy bootstrap, kiểm tra hiệu chuẩn, kiểm định ngoài hai chiều, đường cong học và phân tích theo nhóm.
- Xác định hai yếu tố liên quan độc lập: **tuổi** (aOR 1,28 mỗi 10 năm) và **ΔMAP** (aOR 0,77 mỗi 10 mmHg, tức huyết áp giảm dần trong 24 giờ đầu đi kèm nguy cơ cao hơn). Giả định logistic đều được kiểm tra và đạt.
- Dữ liệu 24 giờ đầu cho AUROC 0,615 khi kiểm định chéo trên eICU. Kết quả chưa đủ để triển khai lâm sàng.
- Đóng gói thành repo tái lập được bằng một lệnh, mọi con số trên slide và bài báo đều truy được về file bằng chứng.

## 2. Bài học kinh nghiệm (Lessons Learned)

### 2.1. Kỹ thuật và thống kê

| Thách thức | Điều đã xảy ra | Bài học |
|---|---|---|
| **Lỗi solver ẩn** | Bản tuần 11 dùng `liblinear`, phạt cả hệ số chặn nên xác suất trung bình 0,29 trong khi tỷ lệ mắc thật 0,20. AUROC không thay đổi nên lỗi không lộ ra. | Luôn kiểm tra hiệu chuẩn (ít nhất là xác suất trung bình so với tỷ lệ thật), không chỉ nhìn AUROC. |
| **Ảnh hưởng của mất cân bằng lớp** | Ngưỡng 0,5 cho accuracy 89% nhưng không phát hiện ca nào. | Với lớp hiếm phải báo Recall, PPV, AUPRC và so với mô hình "luôn đoán 0". |
| **Ảnh hưởng của trọng số lớp đến hiệu chuẩn** | Trọng số lớp `balanced` cho Recall tương đương dời ngưỡng nhưng đẩy xác suất trung bình lên gấp đôi, Brier xấu đi. | Giữ dữ liệu nguyên và dời ngưỡng (van den Goorbergh 2022). |
| **Cỡ mẫu quá nhỏ** | MIMIC demo có 64 BN, 13 sự kiện; AUROC dao động 0,48–0,67 chỉ do cách chia (100 seed). | Tính cỡ mẫu (Riley 2020) **trước** khi chọn số biến. Khi thiếu, bổ sung nguồn dữ liệu thay vì tinh chỉnh mô hình. |
| **Rò rỉ thông tin** | Phải loại ca tăng SCr trước giờ 24 và không dùng SCr giờ 0–24 làm đặc trưng; nội suy và chuẩn hoá phải học trong fold. | Vẽ trục thời gian (mốc dự báo, cửa sổ đặc trưng, cửa sổ kết cục) trước khi viết code. |
| **Dữ liệu khuyết không ngẫu nhiên** | Lactate khuyết 72%, không MCAR, và nhóm khuyết ít biến cố hơn. | Kiểm định cơ chế khuyết trước khi chọn cách nội suy; đưa y vào mô hình nội suy cho phân tích suy luận. |
| **Khác biệt giữa hai hệ thống bệnh án** | eICU ghi sinh hiệu mỗi 5 phút, MIMIC thưa hơn; tỷ lệ mắc 11% so với 20%. | Kiểm định ngoài cho thấy thứ hạng chuyển được, còn xác suất cần hiệu chỉnh lại. Phải ghi rõ khác biệt đo lường. |
| **Công bằng bị che khuất bởi chỉ số tổng** | AUROC theo nhóm tuổi như nhau, nhưng Recall < 65 tuổi chỉ 0,19. | Đánh giá công bằng cả ở mức ngưỡng, không chỉ AUROC. |
| **SAP viết muộn** | Các phân tích giả định, cỡ mẫu và công bằng được thêm sau khi có kết quả chính. | Lần sau viết SAP (docs/05) ngay tuần đầu và khóa phiên bản bằng commit có tag trước khi chạy phân tích. |

### 2.2. Quy trình và tái lập

- **Đường dẫn cứng và nhiều bản sao file** từng làm kết quả lệch giữa các tuần. Chuyển sang cấu trúc 7 thư mục, script là nguồn duy nhất, notebook chỉ gọi script; kiểm tra bằng mã băm SHA-256 (45/45 file kết quả trùng từng byte sau khi tái cấu trúc).
- **Mọi con số trên slide/bài báo được sinh từ code** kèm bảng minh chứng. Nhờ đó phát hiện và sửa 13 điểm sai (`claims/BANG_HIEU_CHINH.csv`).
- Hai sai lệch về quy mô cơ sở dữ liệu và khoảng so sánh cỡ mẫu được sửa sau khi đối chiếu với PhysioNet và bảng số liệu nguồn. [Bảng hiệu chỉnh](../claims/BANG_HIEU_CHINH.csv)

### 2.3. Làm việc nhóm

*Phần này do nhóm tự viết và xác nhận.*

| Thành viên | Phụ trách chính | Bài học cá nhân |
|---|---|---|
| Phạm Văn Bình (202414475) | ☐ nhóm điền | ☐ nhóm điền |
| Nguyễn Đình Đạo (202414478) | ☐ nhóm điền | ☐ nhóm điền |

Quy trình nhóm từ v1.0.0 trở đi: Issue → nhánh `feat/`/`fix/` → Pull Request có ít nhất một người review → merge vào `main` (docs/04).

## 3. Hướng phát triển tiếp theo

| Hướng | Cụ thể | Lý do |
|---|---|---|
| **Thêm dữ liệu** | Chạy lại toàn bộ pipeline trên MIMIC-IV đầy đủ (khoảng 73 000 lượt ICU) và eICU-CRD đầy đủ (khoảng 200 000 lượt ICU), sau khi hoàn thành chứng chỉ CITI và ký DUA | Đạt yêu cầu cỡ mẫu Riley; đủ cỡ mẫu cho nhóm thiểu số |
| **Nhãn đầy đủ hơn** | Thêm tiêu chí nước tiểu KDIGO, phân giai đoạn AKI 1–3 | Nhãn hiện tại bỏ sót AKI thể thiểu niệu |
| **Thêm đặc trưng** | Thuốc độc thận, dịch truyền, cân bằng dịch, bệnh nền (đái tháo đường, CKD), điểm SOFA/APACHE, SCr nền | Có thể tăng khả năng phân biệt |
| **Mô hình** | Spline cho biến liên tục; so sánh gradient boosting với logistic khi đủ dữ liệu; dự báo động (cập nhật mỗi 6 giờ) | Khai thác diễn biến theo thời gian |
| **Đánh giá** | Decision curve analysis cùng bác sĩ; hiệu chỉnh lại theo từng bệnh viện; theo dõi trôi dữ liệu | Đánh giá lợi ích lâm sàng thật |
| **Chuyển giao** | Thu thập dữ liệu hồi cứu tại một ICU ở Việt Nam (có phê duyệt đạo đức) để kiểm định ngoài | Kiểm tra khả năng áp dụng tại chỗ |
| **Giáo dục** | Biên tập thành case study cho khóa sau (mục 4.3 sổ tay), dùng dữ liệu demo công khai | Dữ liệu mở, quy trình tái lập được |
