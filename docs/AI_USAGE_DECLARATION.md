# Khai báo sử dụng AI (AI Usage Declaration)

Bản khai ghi lại các quyết định nghiên cứu của Nhóm 6, phần việc có hỗ trợ từ AI và các bước kiểm chứng. Các yêu cầu đã gửi cho công cụ được lưu trong [nhật ký prompt](../prompts/PROMPT_LOG.md).

## 1. Công việc của nhóm và phần hỗ trợ theo giai đoạn

Nhóm trực tiếp thực hiện và hoàn thiện phần phân tích trong [`notebooks/`](../notebooks/) và phần trình bày kết quả trong [`reports/`](../reports/). Trong quá trình làm notebook, nhóm dùng AI để hỗ trợ viết và rà soát một số phần mã, chạy các bước đối chiếu kết quả và đề xuất cách sửa. Khi viết báo cáo, nhóm dùng AI để gợi ý bố cục, hỗ trợ soạn bản nháp, góp ý cách diễn giải và hỗ trợ đối chiếu số liệu với các bảng kết quả.

Đối với các phần khác của hồ sơ, AI hỗ trợ soạn tài liệu, tra cứu tài liệu tham khảo và kiểm tra sự nhất quán giữa mã, bảng kết quả và minh chứng. Mục 3.2 ghi riêng các bước kiểm chứng cần thành viên xác nhận.

| Giai đoạn | Công việc và quyết định của nhóm | Phần có hỗ trợ từ AI |
|---|---|---|
| **Thiết kế nghiên cứu trên MIMIC, tuần 8–10** | Nhóm chọn câu hỏi dự báo tín hiệu tăng creatinine huyết thanh, lấy dữ liệu đầu vào trong 24 giờ đầu và xác định kết cục ở giờ 24–72. Bản phân tích của nhóm đã có tiêu chí loại trừ, 9 đặc trưng, các mô hình P0 và M0–M3, mức phạt L2 và seed. [Tiến độ phân tích](05_STATISTICAL_ANALYSIS_PLAN.md#0-lịch-sử-phiên-bản-của-sap-minh-bạch-về-thời-điểm) | Các quyết định này đã có trong báo cáo tuần 8–10. Nhóm gửi báo cáo tuần 8–12 cho Claude rà soát ở giai đoạn sau. [Nhật ký rà soát](../prompts/PROMPT_LOG.md#p01--rà-soát-báo-cáo-tuần-812-tóm-tắt-không-nguyên-văn) |
| **Hoàn thiện phân tích MIMIC, tuần 11–12** | Nhóm gửi các bản đã sửa để rà lại và giữ bộ kết quả FINAL làm mốc đối chiếu. Mốc này gồm kết quả so sánh mô hình, độ nhạy theo seed và bootstrap. [Bảng FINAL](../data/reference/ban_FINAL_tuan12/) | Claude phát hiện vấn đề với solver `liblinear`, góp ý về ngưỡng phân loại và viết mã đối chiếu kết quả chạy lại với bản FINAL. [Bảng hiệu chỉnh](../claims/BANG_HIEU_CHINH.csv) · [Kết quả đối chiếu](../reports/ket_qua/05_doi_chieu_tai_lap_voi_FINAL.csv) |
| **Mở rộng sang eICU ở giai đoạn cuối** | Nhóm yêu cầu bổ sung dữ liệu vì tập MIMIC nhỏ, cung cấp bộ eICU Demo và giữ nguyên định nghĩa nhãn, đặc trưng, mô hình và ngưỡng khi chuyển nguồn. [Nhật ký bổ sung dữ liệu](../prompts/PROMPT_LOG.md) · [Kế hoạch phân tích](05_STATISTICAL_ANALYSIS_PLAN.md) | Claude đề xuất eICU và viết, chạy phần lớn mã bổ sung trong `notebooks/src/`, gồm dựng đoàn hệ eICU, kiểm định chéo, bootstrap, hồi quy đa biến có nội suy nhiều lần và các bước xuất kết quả. Các kiểm tra dữ liệu khuyết, giả định, cỡ mẫu và công bằng được bổ sung sau khi đã có kết quả chính. |
| **Báo cáo và tổng quan tài liệu** | Nhóm đặt yêu cầu về bố cục slide, luồng trình bày từ đầu vào đến kết quả, cách dùng bảng và hình, và minh chứng cho các con số. Phần duyệt bản thảo và đối chiếu toàn văn do thành viên xác nhận ở mục 3.2. [Yêu cầu trong nhật ký](../prompts/PROMPT_LOG.md#p05--yêu-cầu-bố-cục-slide) | Claude soạn bản nháp slide, bài báo, kịch bản, poster, câu hỏi bảo vệ, các tài liệu `docs/01–08` và README. Công cụ cũng gợi ý y văn, tra cứu PubMed, kiểm tra hồ sơ của 22 tài liệu tham khảo và soạn ma trận bằng chứng. |
| **Đóng gói hồ sơ nộp** | Nhóm chỉ định kho GitHub, nhánh `main` và tài khoản dùng để nộp. | Claude hỗ trợ tổ chức kho, viết notebook, script chạy lại, từ điển dữ liệu và sổ đăng ký tuyên bố. Codex hỗ trợ rà soát tệp, thực hiện commit, push và phát hành theo yêu cầu của nhóm, rồi biên tập bản khai này. |

## 2. Công cụ đã dùng

- **Claude (Anthropic)** được dùng từ lúc rà soát báo cáo tuần 8–12 đến khi đóng gói bản cuối kỳ. Công cụ hỗ trợ tra cứu, viết và chạy mã Python/Node.js trong môi trường riêng, và soạn tài liệu.
- **Codex (OpenAI)** được dùng khi chuyển hồ sơ sang kho nộp, kiểm tra tệp và biên tập tài liệu trong kho.

## 3. Kiểm tra tự động và xác nhận của thành viên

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

Thành viên ghi người thực hiện, cách kiểm tra, ngày và kết quả cho từng mục. Các ô trống là những mục chưa có xác nhận trong hồ sơ.

| Nội dung | Người kiểm chứng | Cách kiểm chứng | Ngày | Kết quả |
|---|---|---|---|---|
| Chạy lại `python notebooks/run_all.py` trên máy của nhóm | | | | ☐ |
| Đọc toàn văn và đối chiếu 12 dòng ma trận bằng chứng (docs/03) | | | | ☐ |
| Kiểm tra định nghĩa nhãn và tiêu chí loại trừ trong `xay_dung_eicu.py` so với bản MIMIC | | | | ☐ |
| Đọc và hiểu được từng bước trong notebook 01–07 (sẵn sàng trả lời hội đồng) | | | | ☐ |
| Đối chiếu ngẫu nhiên ít nhất 10 con số trên slide với file trong `reports/ket_qua/` | | | | ☐ |
| Duyệt nội dung docs/01–08 và chỉnh theo ý kiến của nhóm | | | | ☐ |

## 4. Sai sót và giới hạn ghi nhận khi rà soát đầu ra AI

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

Xem đủ 13 điểm trong [bảng hiệu chỉnh](../claims/BANG_HIEU_CHINH.csv).

Kết quả chạy tự động cần được đối chiếu với thiết kế nghiên cứu. Ví dụ, Claude phát hiện lỗi solver trong mã tuần 11 của nhóm, còn ngưỡng Cook do Claude đề xuất ban đầu cần điều chỉnh sau khi mô hình gặp hiện tượng tách hoàn toàn.

## 5. Cam kết

Nhóm cam kết đối chiếu trích dẫn và số liệu với nguồn, gắn kết luận với minh chứng trong kho và giải thích được phương pháp khi bảo vệ.

| Thành viên | Ký xác nhận | Ngày |
|---|---|---|
| Phạm Văn Bình (202414475) | | |
| Nguyễn Đình Đạo (202414478) | | |
