# Khai báo sử dụng AI (AI Usage Declaration)

Nhóm 6 khai báo trung thực việc dùng công cụ trí tuệ nhân tạo trong dự án, theo mục 4.1 của sổ tay học phần. Lịch sử prompt kèm lý do sử dụng được lưu trong [`prompts/`](../prompts/).

## 1. Công cụ đã dùng

| Công cụ | Nhà cung cấp | Hình thức | Giai đoạn |
|---|---|---|---|
| Claude (giao diện claude.ai, có công cụ chạy code, tìm kiếm web, PubMed, tạo tài liệu) | Anthropic | Hội thoại; AI viết và chạy code Python/Node.js trong môi trường riêng, trả file cho nhóm | Từ rà soát báo cáo tuần 8–12 đến đóng gói bản cuối kỳ |
| *(nhóm bổ sung nếu đã dùng công cụ khác: ChatGPT, Gemini, Copilot, Elicit…)* | | | |

## 2. Mục đích sử dụng

Ghi theo mức độ đóng góp của AI, từ nhiều đến ít:

| Hạng mục | AI đã làm | Con người làm / quyết định |
|---|---|---|
| **Mã nguồn phân tích** | Viết phần lớn mã trong `notebooks/src/`: dựng cohort eICU, pipeline CV và bootstrap, hồi quy đa biến với MI, 4 phân tích bổ sung, sinh hình, slide, bài báo; chạy code và báo kết quả | Đề tài, định nghĩa nhãn, chọn 9 đặc trưng, thiết kế mô hình P0, M0–M3 và seed có từ báo cáo tuần 8–12 của nhóm |
| **Rà soát và sửa lỗi** | Rà soát báo cáo tuần 8–12; phát hiện lỗi solver liblinear, đề xuất dời ngưỡng thay cho cân bằng lại lớp; đề xuất bổ sung eICU-CRD Demo | Chấp nhận hoặc từ chối từng đề xuất |
| **Viết văn bản** | Soạn bản nháp slide (15 trang), bài báo dạng IEEE, kịch bản thuyết trình, poster, bộ câu hỏi bảo vệ, các tài liệu `docs/01–08`, README | Biên tập, chỉnh văn phong, xác nhận nội dung |
| **Tổng quan y văn** | Gợi ý tài liệu; chạy truy vấn PubMed; kiểm tra tự động sự tồn tại của 22 tài liệu tham khảo qua Crossref/doi.org; soạn ma trận bằng chứng | Đọc toàn văn và đối chiếu nội dung (cột "Nhóm đối chiếu toàn văn" trong docs/03) |
| **Tổ chức repo** | Chuyển sang cấu trúc 7 thư mục, viết notebook 01–07, `run_all.py`, từ điển dữ liệu tự sinh, sổ đăng ký tuyên bố tự sinh | Đưa lên GitHub, tạo Issues/PR/Release (thao tác thật của nhóm) |

**Thời điểm quan trọng cần nêu rõ:** dữ liệu **eICU-CRD Demo được bổ sung ở giai đoạn cuối** theo đề xuất của AI, sau các báo cáo tuần 8–12 vốn chỉ dùng MIMIC-IV Demo. Các phân tích dữ liệu khuyết, giả định, cỡ mẫu và công bằng cũng được thêm sau khi đã có kết quả chính (xem docs/05 mục 0).

## 3. Phương pháp con người kiểm chứng (Human Verification)

### 3.1. Kiểm chứng đã cài sẵn trong quy trình (tự động, chạy lại được)

| Cơ chế | Kiểm tra gì |
|---|---|
| Mọi con số trên slide và bài báo sinh từ code, kèm bảng minh chứng | `claims/MINH_CHUNG_SLIDE_BAO_CAO.csv` (66 dòng), `claims/MINH_CHUNG_BAI_BAO.csv` (74 khóa) trỏ tới file và trường dữ liệu nguồn |
| Sổ đăng ký tuyên bố | `claims/CLAIM_REGISTER.csv`: 35 kết luận, số liệu đọc thẳng từ file kết quả, script dừng nếu file bằng chứng không tồn tại |
| Tái lập bản tuần 12 | `reports/ket_qua/05_doi_chieu_tai_lap_voi_FINAL.csv` so kết quả mới với kết quả nhóm đã nộp |
| Lệnh `assert` trong code | Thứ tự bệnh nhân khớp với dự đoán; CV gộp tái lập đúng AUROC đã báo cáo; từ điển dữ liệu khớp 100% tên cột |
| Mã băm SHA-256 | Dữ liệu eICU khớp bản PhysioNet; kết quả chạy lại khớp manifest phát hành |
| Kiểm tra trích dẫn | 22/22 tài liệu tra trên Crossref/doi.org/PhysioNet/trang tạp chí (docs/03 mục 4) |

### 3.2. Kiểm chứng do thành viên thực hiện

*Phần này nhóm tự điền và ký xác nhận; AI không điền thay.*

| Nội dung | Người kiểm chứng | Cách kiểm chứng | Ngày | Kết quả |
|---|---|---|---|---|
| Chạy lại `python notebooks/run_all.py` trên máy của nhóm | | | | ☐ |
| Đọc toàn văn và đối chiếu 12 dòng ma trận bằng chứng (docs/03) | | | | ☐ |
| Kiểm tra định nghĩa nhãn và tiêu chí loại trừ trong `xay_dung_eicu.py` so với bản MIMIC | | | | ☐ |
| Đọc và hiểu được từng bước trong notebook 01–07 (sẵn sàng trả lời hội đồng) | | | | ☐ |
| Đối chiếu ngẫu nhiên ít nhất 10 con số trên slide với file trong `reports/ket_qua/` | | | | ☐ |
| Duyệt nội dung docs/01–08 và chỉnh theo ý kiến của nhóm | | | | ☐ |

## 4. Hạn chế và sai sót của AI mà nhóm đã phát hiện

| # | Sai sót | Phát hiện bằng cách nào | Đã xử lý |
|---|---|---|---|
| 1 | Ghi "khoảng 200 000 lượt ICU mỗi bộ" cho cả MIMIC-IV và eICU | Đối chiếu trang PhysioNet | Sửa: MIMIC-IV khoảng 73 000, eICU khoảng 200 000 |
| 2 | Ghi khoảng cỡ mẫu các nghiên cứu là "20–350 lần" so với nhóm | Tính lại từ bảng nghiên cứu | Sửa thành 18–330 lần |
| 3 | Ghi "khác giai đoạn" khi so sánh hai nguồn dữ liệu, không có căn cứ | Rà soát lời văn | Bỏ |
| 4 | Phân tích độ nhạy dùng 5 lần lặp trong khi phân tích chính dùng 10 | Đối chiếu tham số | Thống nhất 10 lần lặp |
| 5 | Một giá trị trong bài báo hiển thị "undefined" do thiếu khóa dữ liệu | Đọc bản PDF | Bổ sung khóa trong `so_lieu_bai_bao.py` |
| 6 | Khi tái cấu trúc repo, sót một đường dẫn cũ (`nghien_cuu_doi_chieu.csv`) | Notebook 01 báo lỗi khi chạy lại | Sửa đường dẫn |
| 7 | Dùng ngưỡng Cook's distance 4/n, đánh dấu 81 điểm (80 là sự kiện), khiến mô hình fit lại bị tách hoàn toàn (separation) | Kết quả OR vô lý (vô cực) | Đổi sang báo ngưỡng 4/n và D > 0,5, độ nhạy bỏ 1% điểm ảnh hưởng nhất |
| 8 | Ghi vị trí slide/bài báo cho từng tuyên bố theo phỏng đoán | Tự rà soát trước khi phát hành | Đổi sang tra tự động từ bảng minh chứng |
| 9 | Một DOI gợi ý từ trí nhớ (Qian 2021) không có trong Crossref | Kiểm tra trích dẫn | Xác nhận lại trên trang nhà xuất bản và PubMed Central trước khi dùng |
| 10 | Nội dung ma trận bằng chứng (thiết kế, hạn chế của từng nghiên cứu) một phần dựa trên tóm tắt và hiểu biết chung của AI, chưa đối chiếu toàn văn | Ghi nhận giới hạn | Thêm cột để nhóm đánh dấu sau khi đọc toàn văn |

Toàn bộ 13 điểm hiệu chỉnh nội dung khoa học có trong `claims/BANG_HIEU_CHINH.csv`.

**Hạn chế chung:** code chạy được chưa chắc đúng ý đồ phân tích. Lỗi có thể đến từ cả hai phía: lỗi solver trong code tuần 11 của nhóm được AI phát hiện, ngược lại ngưỡng Cook do AI chọn ban đầu lại không phù hợp. Vì vậy nhóm coi mọi đầu ra của AI là **bản nháp cần kiểm chứng**, không phải kết quả cuối.

## 5. Cam kết

Nhóm cam kết: (1) không dùng AI để bịa trích dẫn hay số liệu; (2) mọi kết luận trong báo cáo có bằng chứng truy được trong repo; (3) hiểu và giải thích được toàn bộ phương pháp khi bảo vệ.

| Thành viên | Ký xác nhận | Ngày |
|---|---|---|
| Phạm Văn Bình (202414475) | | |
| Nguyễn Đình Đạo (202414478) | | |
