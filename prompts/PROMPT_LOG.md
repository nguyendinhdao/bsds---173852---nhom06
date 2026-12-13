# Nhật ký prompt (Prompt Log)

Các prompt được ghi theo thứ tự trong hội thoại. Tên công cụ và phạm vi hỗ trợ được ghi trong [bản khai](../docs/AI_USAGE_DECLARATION.md).

- **Nguyên văn**: văn bản trong khung trích dẫn là đúng chữ nhóm đã gõ, kể cả lỗi chính tả. Tên tệp đính kèm được ghi trong ngoặc vuông; `...` trong tên tệp là phần đường dẫn đã rút gọn.
- **Tóm tắt**: P01 được ghi dưới dạng tóm tắt. Có thể bổ sung nguyên văn từ bản ghi hội thoại gốc.
- Cột "Kiểm chứng" ghi đầu ra đã được đối chiếu ở đâu. Phần xác nhận của từng thành viên nằm ở `docs/AI_USAGE_DECLARATION.md` mục 3.2.

---

### P01 · Rà soát báo cáo tuần 8–12 *(tóm tắt, không nguyên văn)*

> [Đính kèm báo cáo tuần 08–12] Xem lại các báo cáo, mô tả vấn đề, nhận xét và đề xuất cách sửa.

- **Lý do (justification):** cần một người đọc thứ ba rà soát phương pháp trước khi làm bản cuối kỳ; nhóm muốn tìm lỗi trước hội đồng.
- **Đầu ra AI:** danh sách vấn đề và đề xuất sửa (trong đó có lỗi solver liblinear, cách chọn ngưỡng).
- **Kiểm chứng:** `claims/BANG_HIEU_CHINH.csv`; tái lập bản FINAL ở `reports/ket_qua/05_doi_chieu_tai_lap_voi_FINAL.csv`.

### P02 · Rà soát bản sửa lần 2

> @...LAN_2.zip (5 files) xem lại giúp tôi sau khi sửa lại

- **Lý do:** kiểm tra các điểm đã sửa theo P01.
- **Đầu ra AI:** nhận xét từng điểm đã sửa hoặc chưa sửa.

### P03 · Rà soát bản FINAL

> @...FINAL.zip (5 files) xem lại giúp tôi sau khi sửa lại

- **Lý do:** rà soát lần cuối bản tuần 12 trước khi làm báo cáo tổng hợp.
- **Kiểm chứng:** các bảng `data/reference/ban_FINAL_tuan12/` được giữ nguyên để đối chiếu.

### P04 · Slide tổng hợp

> làm 1 slide tổng hợp full / để present cho người nghe hiểu đầu vào, mô hình, clean mô hình thì ra gì, đổi mới so phương pháp (ưu và nhược với các phương pháp khác) và đầu ra như nào, kqua đầu ra (confusion metric.....) (đưa ra 1 flow) / sẵn script và minh chứng sẵn các file

- **Lý do:** cần bộ slide trình bày luồng xử lý và có file minh chứng cho mọi con số.
- **Đầu ra AI:** script `tong_hop_ket_qua.py`, `tao_slide_bao_cao.py`; bảng minh chứng slide.
- **Kiểm chứng:** `claims/MINH_CHUNG_SLIDE_BAO_CAO.csv`.

### P05 · Yêu cầu bố cục slide

> đầu vào (bnhieu biến số, class, có mất cân bằng trong class 0) / Giới hạn số lượng slide … 15 – 20 slide… / Hạn chế liệt kê con số chi tiết… bảng biểu hoặc biểu đồ… / Trình bày mạch lạc theo luồng xử lý (Pipeline / Framework)…

- **Lý do:** áp dụng yêu cầu trình bày của giảng viên.

### P06 · Bổ sung dữ liệu

> data đang hơi hạn chế, bổ sung thêm (gồm data + nguồn)

- **Lý do:** MIMIC demo chỉ có 64 bệnh nhân và 13 sự kiện, kết quả không ổn định.
- **Đầu ra AI:** đề xuất eICU-CRD Demo 2.0.1 (cùng nhà phát hành PhysioNet, giấy phép mở).
- **Kiểm chứng:** docs/02 mục 2 (nguồn gốc, giấy phép); SHA-256 khớp PhysioNet.

### P07 · Hỏi thêm

> còn thêm gì ko

- **Lý do:** tìm các điểm còn thiếu trước khi chốt phạm vi.

### P08 · Dựng lại với eICU

> [Đính kèm eICU demo zip] với bộ dữ liệu như này, sửa lại giúp tôi

- **Lý do:** áp dụng nguyên định nghĩa nhãn và đặc trưng cho eICU, phân tích hai nguồn.
- **Đầu ra AI:** `xay_dung_eicu.py`, `phan_tich_hai_nguon.py`.
- **Kiểm chứng:** notebook 02, 04; `reports/ket_qua/eicu/tom_tat_eicu.json`.

### P09 · Bộ báo cáo cuối kỳ

> [Đính kèm 2 bài báo mẫu PDF] hãy đưa cho tôi các file để báo cáo cuối kì bao gồm * slide báo cáo tổng kết gồm 10 - 15 trang với các yêu cầu trên * viết cho tôi bài báo dựa thro form 2 cái này nhưng content nhóm tôi * các file cần show minh chứng và đã hiệu chỉnh / thuyết trình trong 10 phút thôi, nên tất cả phải được tận dụng tối đa. ko cần quá gấp, làm rõ flow phương pháp làm

- **Lý do:** chuẩn bị sản phẩm nộp cuối kỳ.
- **Đầu ra AI:** slide 15 trang, bài báo IEEE 2 cột, kịch bản thuyết trình, gói minh chứng.
- **Kiểm chứng:** `claims/MINH_CHUNG_BAI_BAO.csv`; chạy lại sạch, các file CSV/JSON khớp từng byte.

### P10 · Poster

> làm cho tôi cả poster nữa

- **Lý do:** sản phẩm trình bày bổ sung.
- **Đầu ra:** bản nháp poster A4. [Poster hiện hành](../reports/poster/) được dựng cục bộ từ kết quả phân tích.

### P11 · Câu hỏi bảo vệ

> lên list bộ câu hỏi có thể bị hỏi và câu trả lời

- **Lý do:** chuẩn bị bảo vệ trước hội đồng.

### P12

> kèm câu trả lời luôn

- **Lý do:** hiển thị câu trả lời ngay, không ẩn.

### P13 · Kịch bản trình bày quá trình

> hãy nói lại cho tôi từng bước từ bước đầu khi nhận đề tài để nao tôi present với thầy cô / nói lại flow hoàn thiện

- **Lý do:** chuẩn bị phần trình bày quá trình làm đề tài.

### P14 · Cách trình bày hai nguồn dữ liệu

> dồn chỗ eICU lên MIMIC đi / đừng tách ra, hãy coi đó là tổng dữ liệu ban đầu đưa vào

- **Lý do:** muốn trình bày hai nguồn như một tập dữ liệu chung cho mạch lạc.
- Các báo cáo tuần 8–12 chỉ dùng MIMIC. eICU được bổ sung ở giai đoạn cuối. [Tiến độ phân tích](../docs/05_STATISTICAL_ANALYSIS_PLAN.md)

### P15 · Hoàn thiện theo sổ tay học phần

> [Đính kèm sổ tay hướng dẫn dự án học phần] đọc yêu cầu và hoàn thiện sửa theo các yêu cầu này

- **Lý do:** đưa toàn bộ dự án về chuẩn repo 7 thư mục, 8 biểu mẫu, khai báo AI và sổ đăng ký tuyên bố của học phần.
- **Đầu ra AI:** kế hoạch 9 bước (nhóm duyệt không sửa); repo hiện tại; 4 phân tích bổ sung; docs/01–08; `CLAIM_REGISTER.csv`; tài liệu này.
- **Kiểm chứng:** `python notebooks/run_all.py --check`; danh mục 10 mục trong `releases/v1.0.0/RELEASE_NOTES.md`.
- **Quyết định nhóm giữ theo mặc định của kế hoạch:** giữ seed 20261121; đưa dữ liệu thô vào `data/raw`; kết quả mới chỉ vào docs, claims, bài báo và phụ lục slide; không làm Case Study.
