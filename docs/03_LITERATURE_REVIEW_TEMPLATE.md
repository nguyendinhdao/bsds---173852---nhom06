# 03 · Tổng quan y văn (Literature Review)

## 1. Chiến lược tìm kiếm (Search Strategy)

**Cơ sở dữ liệu:** PubMed (chính), Google Scholar (tìm bản toàn văn, theo dõi trích dẫn xuôi/ngược), PhysioNet (mô tả bộ dữ liệu), trang tạp chí của từng bài.

**Từ khóa và toán tử Boolean.** Hai truy vấn PubMed được chạy lại và ghi số kết quả ngày 11/12/2026 (giới hạn Title/Abstract, không giới hạn năm bắt đầu):

| # | Truy vấn | Số kết quả |
|---|---|---|
| Q1 | `("acute kidney injury"[tiab]) AND ("intensive care unit"[tiab] OR ICU[tiab]) AND (prediction[tiab] OR "risk factors"[tiab]) AND (MIMIC[tiab] OR eICU[tiab])` | 201 |
| Q2 | `("acute kidney injury"[tiab]) AND (ICU[tiab] OR "critically ill"[tiab]) AND ("logistic regression"[tiab]) AND (calibration[tiab] OR "external validation"[tiab])` | 145 |

Bổ sung tìm theo chủ đề phương pháp, không giới hạn bệnh: `"sample size" AND "prediction model"`, `"class imbalance" AND "logistic regression"`, `calibration AND "prediction models"`, `"missing completely at random" AND test`.

**Tiêu chí chọn bài.**
- Chọn: (1) nghiên cứu dự báo hoặc yếu tố nguy cơ AKI ở người lớn nằm ICU, ưu tiên bài dùng MIMIC/eICU hoặc có cửa sổ dự báo tương tự (dữ liệu ngày đầu → AKI ngày 2–3); (2) bài phương pháp được dùng trực tiếp trong phân tích (hiệu chuẩn, mất cân bằng lớp, cỡ mẫu, dữ liệu khuyết, báo cáo TRIPOD); (3) mô tả gốc của bộ dữ liệu và tiêu chuẩn chẩn đoán.
- Loại: bài trên trẻ em, bệnh nhân ghép thận, AKI do thuốc cản quang hay sau phẫu thuật tim (quần thể quá hẹp); bài không báo AUROC hoặc không mô tả cách đánh giá.

**Theo dõi trích dẫn.** Từ Zimmerman 2019 và Qian 2021, nhóm tra ngược danh mục tham khảo và tra xuôi "cited by" để tìm Koyner 2018 và Mohamadlou 2018.

## 2. Kiểm chứng tài liệu tham khảo

- Ngày 11/12/2026, thông tin của 22 tài liệu được đối chiếu với hồ sơ Crossref, doi.org, PhysioNet hoặc trang tạp chí. Cả 22 tài liệu khớp tên, tác giả đầu và năm công bố. Mục 4 ghi nguồn đối chiếu và giới hạn của việc kiểm tra thông báo rút bài hoặc đính chính.
- Cỡ mẫu, thiết kế và kết quả trong ma trận ở mục 3 cần được đối chiếu với toàn văn từng bài. Thành viên đánh dấu cột cuối sau khi hoàn tất.
- Bảng hiệu chỉnh ghi lại quy mô hai bộ đầy đủ (khoảng 73 000 lượt ICU ở MIMIC-IV và 200 000 ở eICU) và khoảng chênh lệch cỡ mẫu với các nghiên cứu đối chiếu (18–330 lần). [Bảng hiệu chỉnh](../claims/BANG_HIEU_CHINH.csv)

## 3. Ma trận bằng chứng (Evidence Matrix)

Các số liệu cỡ mẫu và AUROC của nghiên cứu dự báo lấy từ `data/reference/nghien_cuu_doi_chieu.csv`, được dùng trong bảng so sánh của slide và bài báo.

| Tác giả / Năm | Thiết kế nghiên cứu | Cỡ mẫu | Phương pháp thống kê / Mô hình | Kết quả chính | Hạn chế | Nhóm đối chiếu toàn văn |
|---|---|---|---|---|---|---|
| Hoste và cs., 2015 [1] | Đoàn hệ tiến cứu đa quốc gia (AKI-EPI), 97 ICU | 1 802 BN | Tỷ lệ AKI theo KDIGO, hồi quy logistic cho tử vong | AKI ở 57,3% BN ICU trong tuần đầu; AKI nặng hơn đi kèm tử vong cao hơn | Thời gian theo dõi ngắn (1 tuần); cách đo nước tiểu khác nhau giữa các trung tâm | ☐ |
| KDIGO, 2012 [2] | Hướng dẫn thực hành lâm sàng | — | Đồng thuận chuyên gia, phân loại bằng chứng GRADE | Định nghĩa AKI: SCr tăng ≥ 0,3 mg/dL trong 48 h hoặc ≥ 1,5 lần nền trong 7 ngày, hoặc nước tiểu < 0,5 mL/kg/h trong 6 h | Định nghĩa dựa SCr tăng muộn; "giá trị nền" không được chuẩn hoá | ☐ |
| Zimmerman và cs., 2019 [3] | Hồi cứu, MIMIC-III | 23 950 | Logistic, Random Forest, MLP; CV 5-fold × 10, nội suy MICE | Dữ liệu ngày 1 ICU → AKI ngày 2–3: AUROC 0,78 (logistic), 0,80 (MLP) | Một cơ sở dữ liệu, không kiểm định ngoài | ☐ |
| Qian và cs., 2021 [4] | Hồi cứu, MIMIC-III | 16 013 | LR, RF, SVM, XGBoost, LightGBM, CNN; chia 80/20 một lần, undersampling 1:1 | LightGBM AUROC 0,91; LR 0,74 | Chia tập một lần; undersampling làm lệch xác suất; có dùng SCr làm đặc trưng | ☐ |
| Koyner và cs., 2018 [5] | Hồi cứu, bệnh án điện tử ĐH Chicago (nội trú) | 121 158 | Gradient Boosting Machine | Dự báo AKI KDIGO giai đoạn 2 trong 24 h: AUROC 0,90 | Một hệ thống bệnh viện; nội trú chung, không riêng ICU | ☐ |
| Mohamadlou và cs., 2018 [6] | Hồi cứu, hai trung tâm (Stanford, BIDMC) | khoảng 300 000 | Boosted trees | Dự báo AKI trước 24 h: AUROC khoảng 0,80 | Định nghĩa AKI chỉ theo SCr; kiểm định nội bộ | ☐ |
| Christodoulou và cs., 2019 [7] | Tổng quan hệ thống | 71 nghiên cứu | So sánh học máy với hồi quy logistic | Không thấy lợi ích hiệu năng của học máy so với logistic khi so sánh có nguy cơ sai lệch thấp | Báo cáo của các nghiên cứu gốc không đồng đều | ☐ |
| Van Calster và cs., 2019 [8] | Bài phương pháp | — | Các mức hiệu chuẩn (mean, weak, moderate) | Hiệu chuẩn kém có thể gây quyết định sai dù AUROC cao; cần báo cáo hiệu chuẩn | Không phải nghiên cứu thực nghiệm | ☐ |
| van den Goorbergh và cs., 2022 [9] | Minh hoạ và mô phỏng | Mô phỏng và dữ liệu ung thư buồng trứng | Logistic có/không hiệu chỉnh mất cân bằng (oversampling, undersampling, SMOTE) | Hiệu chỉnh mất cân bằng làm xác suất quá cao, không cải thiện AUROC; nên dời ngưỡng thay vì cân bằng lại dữ liệu | Giới hạn ở hồi quy logistic | ☐ |
| Pollard và cs., 2018 [12] | Mô tả cơ sở dữ liệu | > 200 000 lượt ICU, 208 bệnh viện | — | Mô tả cấu trúc và cách ẩn danh của eICU-CRD | Dữ liệu 2014–2015; sinh hiệu ghi theo 5 phút | ☐ |
| Riley và cs., 2020 [18] | Bài phương pháp | — | Bốn tiêu chí cỡ mẫu cho mô hình dự báo | Cỡ mẫu tối thiểu theo số tham số, tỷ lệ mắc và R² kỳ vọng (dùng ở docs/05) | Cần giả định R² kỳ vọng | ☐ |
| Hsieh và cs., 1998 [19] | Bài phương pháp | — | Công thức cỡ mẫu cho hồi quy logistic | Cỡ mẫu/OR phát hiện được, hiệu chỉnh theo VIF (dùng ở docs/05) | Xấp xỉ cho hiệu ứng nhỏ | ☐ |

**Tổng hợp.** (1) AUROC công bố dao động 0,74–0,91, nhưng các nghiên cứu cao nhất thường chia tập một lần, có cân bằng lại dữ liệu hoặc dùng chính SCr làm đặc trưng, và hầu như không báo hiệu chuẩn. (2) Logistic thường ngang học máy trên dữ liệu bảng [7], nên nhóm chọn logistic có phạt L2. (3) Báo cáo hiệu chuẩn [8] và không cân bằng lại dữ liệu [9] là hai điểm khác biệt chính trong cách đánh giá của nhóm. (4) Chưa có nghiên cứu trong bảng kiểm định ngoài giữa MIMIC và eICU với cùng định nghĩa nhãn. Đây là khoảng trống đề tài nhắm tới.

## 4. Kết quả kiểm chứng trích dẫn

Ngày kiểm tra 11/12/2026. Hồ sơ đọc tại: Crossref (dấu rút bài, đính chính, cảnh báo); doi.org; PhysioNet; trang tạp chí và PubMed Central cho bài không có trong Crossref. Thông báo rút bài chỉ có ở cơ quan khác sẽ không hiện trong kiểm tra này.

| # | Tài liệu | Kết quả | Hồ sơ đăng ký (tên, tác giả đầu, năm) |
|---|---|---|---|
| 1 | Hoste 2015, Intensive Care Med 41:1411–1423 | khớp | *Epidemiology of acute kidney injury in critically ill patients: the multinational AKI-EPI study*, Hoste, 2015 · [10.1007/s00134-015-3934-7](https://doi.org/10.1007/s00134-015-3934-7) |
| 2 | KDIGO 2012, Kidney Int Suppl 2(1):1–138 | khớp (Crossref đăng ký theo từng phần; phần định nghĩa AKI) | *Section 2: AKI Definition*, Kidney Int Suppl 2:19–36, 2012 · [10.1038/kisup.2011.32](https://doi.org/10.1038/kisup.2011.32) |
| 3 | Zimmerman 2019, BMC Med Inform Decis Mak 19(S1):16 | khớp | *Early prediction of acute kidney injury following ICU admission using a multivariate panel of physiological measurements*, Zimmerman, 2019 · [10.1186/s12911-019-0733-z](https://doi.org/10.1186/s12911-019-0733-z) |
| 4 | Qian 2021, Int J Gen Med 14:623–632 | khớp; Crossref không trả hồ sơ, xác nhận trên trang nhà xuất bản (Dove Medical Press) và PubMed Central (PMC7921629); chưa kiểm tra rút bài | *Prediction Models for AKI in ICU: A Comparative Study*, Qian, 2021 · [10.2147/IJGM.S289671](https://doi.org/10.2147/IJGM.S289671) |
| 5 | Koyner 2018, Crit Care Med 46(7):1070–1077 | khớp | *The Development of a Machine Learning Inpatient Acute Kidney Injury Prediction Model*, Koyner, 2018 · [10.1097/CCM.0000000000003123](https://doi.org/10.1097/CCM.0000000000003123) |
| 6 | Mohamadlou 2018, Can J Kidney Health Dis 5 | khớp (bản preprint bioRxiv 2017 cũng có; trích bản tạp chí) | *Prediction of Acute Kidney Injury With a Machine Learning Algorithm Using Electronic Health Record Data*, Mohamadlou, 2018 · [10.1177/2054358118776326](https://doi.org/10.1177/2054358118776326) |
| 7 | Christodoulou 2019, J Clin Epidemiol 110:12–22 | khớp | [10.1016/j.jclinepi.2019.02.004](https://doi.org/10.1016/j.jclinepi.2019.02.004) |
| 8 | Van Calster 2019, BMC Med 17:230 | khớp | [10.1186/s12916-019-1466-7](https://doi.org/10.1186/s12916-019-1466-7) |
| 9 | van den Goorbergh 2022, JAMIA 29(9):1525–1534 | khớp | [10.1093/jamia/ocac093](https://doi.org/10.1093/jamia/ocac093) |
| 10 | Johnson 2023, MIMIC-IV Clinical Database Demo v2.2 | khớp (DataCite; PhysioNet: Johnson, Bulgarelli, Pollard, Horng, Celi, Mark; 31/1/2023; ODbL 1.0); chưa kiểm tra rút bài | [10.13026/dp1f-ex47](https://doi.org/10.13026/dp1f-ex47) |
| 11 | Johnson 2021, eICU-CRD Demo v2.0.1 | khớp (DataCite; PhysioNet: Johnson, Pollard, Badawi, Raffa; 6/5/2021; ODbL 1.0); chưa kiểm tra rút bài | [10.13026/4mxk-na84](https://doi.org/10.13026/4mxk-na84) |
| 12 | Pollard 2018, Sci Data 5:180178 | khớp | [10.1038/sdata.2018.178](https://doi.org/10.1038/sdata.2018.178) |
| 13 | Collins 2015 (TRIPOD), BMJ 350:g7594 | khớp | [10.1136/bmj.g7594](https://doi.org/10.1136/bmj.g7594) |
| 14 | Peduzzi 1996, J Clin Epidemiol 49:1373–1379 | khớp | [10.1016/S0895-4356(96)00236-3](https://doi.org/10.1016/S0895-4356%2896%2900236-3) |
| 15 | Rubin 1987, Multiple Imputation for Nonresponse in Surveys, Wiley | khớp | [10.1002/9780470316696](https://doi.org/10.1002/9780470316696) |
| 16 | Pedregosa 2011, JMLR 12:2825–2830 | khớp; tạp chí không cấp DOI, xác nhận trên trang JMLR (12(85):2825–2830, 2011) | [jmlr.org/papers/v12/pedregosa11a](https://jmlr.org/papers/v12/pedregosa11a.html) |
| 17 | van Buuren 2011, J Stat Softw 45(3) | khớp | [10.18637/jss.v045.i03](https://doi.org/10.18637/jss.v045.i03) |
| 18 | Riley 2020, BMJ 368:m441 | khớp | *Calculating the sample size required for developing a clinical prediction model*, Riley, 2020 · [10.1136/bmj.m441](https://doi.org/10.1136/bmj.m441) |
| 19 | Hsieh 1998, Stat Med 17:1623–1634 | khớp | *A simple method of sample size calculation for linear and logistic regression* · [10.1002/(SICI)1097-0258(19980730)17:14<1623::AID-SIM871>3.0.CO;2-S](https://doi.org/10.1002/%28SICI%291097-0258%2819980730%2917:14%3C1623::AID-SIM871%3E3.0.CO;2-S) |
| 20 | Little 1988, JASA 83:1198–1202 | khớp | *A Test of Missing Completely at Random for Multivariate Data with Missing Values* · [10.1080/01621459.1988.10478722](https://doi.org/10.1080/01621459.1988.10478722) |
| 21 | Box & Tidwell 1962, Technometrics 4:531–550 | khớp | *Transformation of the Independent Variables* · [10.1080/00401706.1962.10490038](https://doi.org/10.1080/00401706.1962.10490038) |
| 22 | Hosmer & Lemeshow 1980, Commun Stat Theory Methods 9:1043–1069 | khớp | *Goodness of fit tests for the multiple logistic regression model* · [10.1080/03610928008827941](https://doi.org/10.1080/03610928008827941) |

Tài liệu 1–17 là danh mục tham khảo của bài báo (`reports/bai_bao/`). Tài liệu 18–22 được thêm cho các phân tích bổ sung giai đoạn cuối (docs/02, docs/05).
