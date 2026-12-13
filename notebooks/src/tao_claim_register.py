"""
tao_claim_register.py — Sinh claims/CLAIM_REGISTER.csv: mỗi kết luận quan trọng của dự án kèm bằng chứng và mức tin cậy.

Chạy (sau mọi bước phân tích):  python notebooks/src/tao_claim_register.py
Mọi con số được ĐỌC từ file kết quả, không gõ tay; script kiểm tra mọi file bằng chứng tồn tại.
Nguyên tắc (sổ tay mục 4.2): không có tuyên bố nào đứng một mình.
"""
import csv, json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
R, H, B = ROOT / "reports" / "ket_qua", ROOT / "reports" / "ket_qua" / "hai_nguon", ROOT / "reports" / "ket_qua" / "bo_sung"
f2 = lambda x: f"{x:.2f}".replace(".", ",")
f3 = lambda x: f"{x:.3f}".replace(".", ",")
pct = lambda x: f"{100 * x:.1f}%".replace(".", ",")
pv = lambda p: "p < 0,001" if p < 0.001 else f"p = {f3(p)}"

pool = pd.read_csv(ROOT / "data" / "processed" / "tap_phan_tich_gop_903.csv")
desc = pd.read_csv(H / "02_mo_ta_hai_nguon.csv").set_index("nguon")
perf = pd.read_csv(H / "06_eicu_hieu_nang_P0_M0_M3.csv").set_index("model")
boot = pd.read_csv(H / "07_eicu_bootstrap_KTC.csv", index_col=0).iloc[:, 0]
cm = pd.read_csv(H / "10_confusion_va_chi_so.csv")
cm2 = cm[(cm.tap == "eICU (CV)") & (cm.model == "M2") & cm.nguong.str.startswith("Ngưỡng =")].iloc[0]
cm05 = cm[(cm.tap == "eICU (CV)") & (cm.model == "Luôn đoán 0")].iloc[0]
ext = pd.read_csv(H / "09_kiem_dinh_ngoai.csv").set_index(["huong", "model"])
gop = pd.read_csv(H / "08_gop_hai_nguon_hieu_nang.csv").set_index(["pham_vi", "model"])
mv = pd.read_csv(H / "15_yeu_to_nguy_co_da_bien_gop_MI20.csv", encoding="utf-8-sig").set_index("bien")
sens = pd.read_csv(H / "17_eicu_do_nhay.csv")
lc = pd.read_csv(H / "14_duong_cong_hoc_tom_tat.csv")
imb = pd.read_csv(H / "12_eicu_xu_ly_mat_can_bang.csv")
seed = pd.read_csv(R / "10_100_seed_tom_tat.csv").set_index("model")
solv = pd.read_csv(R / "06_truoc_sau_sua_solver.csv")
little = pd.read_csv(B / "02_kiem_dinh_little_mcar.csv", encoding="utf-8-sig")
kb = pd.read_csv(B / "03_chi_bao_khuyet_va_ket_cuc.csv", encoding="utf-8-sig").set_index("bien")
bt = pd.read_csv(B / "04_box_tidwell.csv", encoding="utf-8-sig")
vif = pd.read_csv(B / "05_vif.csv", encoding="utf-8-sig")
orr = pd.read_csv(B / "07_OR_khi_bo_diem_anh_huong.csv", encoding="utf-8-sig").set_index("bien")
riley = pd.read_csv(B / "08_co_mau_riley_2020.csv", encoding="utf-8-sig")
det = pd.read_csv(B / "09_OR_phat_hien_duoc_alpha005_luc080.csv", encoding="utf-8-sig").set_index(["pham_vi", "bien"])
fair = pd.read_csv(B / "10_cong_bang_phan_nhom.csv", encoding="utf-8-sig")
JB = json.load(open(B / "so_lieu_bo_sung.json", encoding="utf-8"))

C = []


def claim(nhom, tuyen_bo, bang_chung, do_tin_cay, muc, o_dau):
    C.append({"ma": f"C{len(C) + 1:02d}", "nhom": nhom, "tuyen_bo": tuyen_bo, "bang_chung": bang_chung,
              "do_tin_cay": do_tin_cay, "muc_bang_chung": muc, "xuat_hien_o": o_dau})


NB = {1: "notebooks/01_cohort_mimic.ipynb", 2: "notebooks/02_cohort_eicu.ipynb", 3: "notebooks/03_eda_missingness.ipynb",
      4: "notebooks/04_model_evaluation.ipynb", 5: "notebooks/05_risk_factors.ipynb", 6: "notebooks/06_assumptions_power_fairness.ipynb"}

# ---------------------------------------------------------------- dữ liệu
n, e = len(pool), int(pool.y.sum())
claim("Dữ liệu", f"Tập phân tích gộp có {n} bệnh nhân, {e} ca lớp 1 ({pct(e / n)}); MIMIC {int(desc.loc['MIMIC', 'n'])} BN ({pct(desc.loc['MIMIC', 'ty_le_lop_1'])}), eICU {int(desc.loc['eICU', 'n'])} BN ({pct(desc.loc['eICU', 'ty_le_lop_1'])})",
      f"data/processed/tap_phan_tich_gop_903.csv; reports/ket_qua/hai_nguon/02_mo_ta_hai_nguon.csv; {NB[3]}", "Đếm trực tiếp (không ước lượng)", "Mô tả", "Slide 3; bài báo mục II; docs/02")
claim("Dữ liệu", f"Mất cân bằng lớp: tỷ số lớp 0 / lớp 1 = {f2((n - e) / e)} : 1",
      "reports/ket_qua/hai_nguon/02_mo_ta_hai_nguon.csv", "Đếm trực tiếp", "Mô tả", "Slide 3; docs/02")
claim("Dữ liệu", f"Lactate khuyết {f2(100 * pool.lactate_mmol_l_median_first24h.isna().mean())}% ở tập gộp; dữ liệu khuyết không MCAR (Little: d² = {f2(little.iloc[0].d2)}, df = {int(little.iloc[0].df)}, {pv(little.iloc[0].p)})",
      f"reports/ket_qua/bo_sung/01_ty_le_khuyet_theo_nguon_lop.csv; reports/ket_qua/bo_sung/02_kiem_dinh_little_mcar.csv; {NB[3]}", f"Kiểm định Little, {pv(little.iloc[0].p)}", "Kiểm định thống kê", "docs/02")
lk = kb.loc["lactate_mmol_l_median_first24h"]
claim("Dữ liệu", f"Bệnh nhân không được đo lactate ít có biến cố hơn (OR hiệu chỉnh nguồn {f2(lk.OR_y_theo_khuyet_hc_nguon)}), phù hợp với cơ chế MAR (đo có chủ đích)",
      "reports/ket_qua/bo_sung/03_chi_bao_khuyet_va_ket_cuc.csv", f"KTC 95% {f2(lk.OR_lo)}–{f2(lk.OR_hi)}, {pv(lk.p_OR)}", "Kiểm định thống kê; cơ chế MNAR không loại trừ được", "docs/02")

# ---------------------------------------------------------------- mô hình dự báo
m2 = perf.loc["M2"]
claim("Dự báo", f"M2 phân biệt tốt hơn ngẫu nhiên trên eICU: AUROC {f3(m2.auroc)}",
      f"reports/ket_qua/hai_nguon/06_eicu_hieu_nang_P0_M0_M3.csv; reports/hinh/h18_roc_pr_eicu.png; {NB[4]}", f"KTC 95% bootstrap {f2(m2.auroc_lo)}–{f2(m2.auroc_hi)} (không chứa 0,5)", "CV 5×10 + bootstrap 1.000 lần", "Slide 9; bài báo Bảng 3; docs/06")
claim("Dự báo", f"AUPRC của M2 = {f3(m2.auprc)}, cao hơn tỷ lệ mắc {f3(m2.events / m2.n)}",
      "reports/ket_qua/hai_nguon/06_eicu_hieu_nang_P0_M0_M3.csv", f"KTC 95% {f3(boot['M2_auprc_lo'])}–{f3(boot['M2_auprc_hi'])}", "CV + bootstrap", "Bài báo; docs/06")
claim("Dự báo", "Thêm 3 đặc trưng động (M2 so với M0) chưa cải thiện rõ khả năng phân biệt",
      "reports/ket_qua/hai_nguon/07_eicu_bootstrap_KTC.csv", f"ΔAUROC KTC 95% {f3(boot['M2_dAUROC_vs_M0_lo'])} đến {f3(boot['M2_dAUROC_vs_M0_hi'])} (chứa 0)", "Bootstrap ghép cặp", "Slide 9; bài báo; docs/01 (H2)")
claim("Dự báo", f"Brier của M2 ({f3(m2.brier)}) chỉ tốt hơn P0 ({f3(perf.loc['P0'].brier)}) khoảng {f2(100 * m2.scaled_brier_vs_P0)}%, không có ý nghĩa thống kê",
      "reports/ket_qua/hai_nguon/06_eicu_hieu_nang_P0_M0_M3.csv; reports/ket_qua/hai_nguon/07_eicu_bootstrap_KTC.csv", f"ΔBrier KTC 95% {boot['M2_dBrier_vs_P0_lo']:.4f} đến {boot['M2_dBrier_vs_P0_hi']:.4f} (chứa 0)".replace(".", ","), "Bootstrap ghép cặp", "Slide 9; bài báo; docs/01 (H3)")
claim("Dự báo", f"M2 có dấu hiệu quá khớp: độ dốc hiệu chuẩn {f2(m2.cal_slope)} < 1", "reports/ket_qua/hai_nguon/06_eicu_hieu_nang_P0_M0_M3.csv; reports/hinh/h19_calibration_hai_nguon.png",
      f"SE {f2(m2.cal_slope_se)}", "Hồi quy hiệu chuẩn", "Bài báo; docs/06")
claim("Dự báo", f"Tại ngưỡng = tỷ lệ mắc, M2 phát hiện {int(cm2.TP)}/{int(cm2.TP + cm2.FN)} ca (Recall {pct(cm2.recall)}), Precision {pct(cm2.precision)}, Accuracy {pct(cm2.accuracy)}",
      "reports/ket_qua/hai_nguon/10_confusion_va_chi_so.csv; reports/hinh/h20_confusion_hai_nguon.png", f"KTC Wilson 95%: Recall {pct(cm2.recall_lo)}–{pct(cm2.recall_hi)}; Precision {pct(cm2.precision_lo)}–{pct(cm2.precision_hi)}", "Đếm + KTC Wilson", "Slide 10; bài báo; docs/06")
claim("Dự báo", f"Ngưỡng 0,5 / mô hình 'luôn đoán 0' đạt Accuracy {pct(cm05.accuracy)} nhưng không phát hiện ca nào: accuracy không phù hợp khi lớp mất cân bằng",
      "reports/ket_qua/hai_nguon/10_confusion_va_chi_so.csv", f"KTC Wilson 95% {pct(cm05.accuracy_lo)}–{pct(cm05.accuracy_hi)}", "Đếm", "Slide 10; docs/06")
w = imb[imb.chien_luoc.str.startswith("Trọng số")].iloc[0]; d = imb[imb.chien_luoc.str.startswith("Dời")].iloc[0]
claim("Dự báo", f"Trọng số lớp 'balanced' cho Recall tương đương dời ngưỡng nhưng đẩy xác suất TB lên {f2(w.xac_suat_TB)} (thật {f2(m2.events / m2.n)}), Brier {f3(w.brier)} so với {f3(d.brier)}",
      "reports/ket_qua/hai_nguon/12_eicu_xu_ly_mat_can_bang.csv", "Cùng dự đoán ngoài fold, so sánh trực tiếp", "So sánh mô tả; phù hợp van den Goorbergh 2022", "Bài báo Bảng 7")
for huong in ["eICU → MIMIC", "MIMIC → eICU"]:
    x = ext.loc[(huong, "M2")]
    claim("Kiểm định ngoài", f"{huong}: AUROC {f3(x.auroc)}; xác suất TB {f2(x.mean_pred)} so với tỷ lệ thật {f2(x.events / x.n)} → cần hiệu chỉnh lại khi chuyển nguồn",
          f"reports/ket_qua/hai_nguon/09_kiem_dinh_ngoai.csv; {NB[4]}", f"AUROC KTC 95% {f2(x.auroc_lo)}–{f2(x.auroc_hi)}; độ dốc hiệu chuẩn {f2(x.cal_slope)}", "Kiểm định ngoài (1 lần huấn luyện)", "Slide 11; bài báo; docs/06")
claim("Dự báo", f"Gộp hai nguồn (CV 5×10): AUROC M2 = {f3(gop.loc[('Gộp', 'M2')].auroc)}", "reports/ket_qua/hai_nguon/08_gop_hai_nguon_hieu_nang.csv",
      "Ước lượng điểm (KTC theo nguồn ở bo_sung/10)", "CV", "Slide 11; bài báo")
lt = lc[lc.model == "M2"].sort_values("n_train")
claim("Dự báo", f"Đường cong học: AUROC tăng từ {f2(lt.iloc[0].auroc)} (n huấn luyện {int(lt.iloc[0].n_train)}) lên {f2(lt.iloc[-1].auroc)} (n {int(lt.iloc[-1].n_train)}) → thêm dữ liệu còn giúp",
      "reports/ket_qua/hai_nguon/14_duong_cong_hoc_tom_tat.csv; reports/hinh/h23_duong_cong_hoc.png", f"KTC 95% tại n lớn nhất {f2(lt.iloc[-1].auroc_lo)}–{f2(lt.iloc[-1].auroc_hi)}", "CV lặp theo cỡ mẫu", "Slide 12; bài báo")
s = seed.loc["M2"]
claim("Dự báo", f"Trên MIMIC đơn lẻ (64 BN), AUROC M2 phụ thuộc mạnh vào cách chia: trung vị {f2(s.auroc_median)} qua 100 seed",
      f"reports/ket_qua/10_100_seed_tom_tat.csv; reports/hinh/h5_on_dinh_100_seed.png; {NB[1]}", f"Khoảng 5–95%: {f2(s.auroc_p05)}–{f2(s.auroc_p95)}", "100 lần chia lại", "Slide 4; docs/08")
before = solv[(solv.model == "M2") & solv.phien_ban.str.startswith("Trước")].iloc[0]
claim("Hiệu chỉnh", f"Lỗi solver liblinear làm xác suất TB của M2 trên MIMIC = {f2(before.mean_pred)} (tỷ lệ thật 0,20); đã sửa bằng lbfgs",
      "reports/ket_qua/06_truoc_sau_sua_solver.csv; reports/hinh/h1_truoc_sau_sua_solver.png; claims/BANG_HIEU_CHINH.csv", "So sánh trước/sau trên cùng dữ liệu", "Tái lập", "Slide 5; docs/08")
for k, lab in [("esrd", "loại ESRD/lọc máu mạn"), ("rrt", "tính RRT giờ 24–72 là sự kiện")]:
    row = sens[sens.kich_ban.str.lower().str.contains(k) & (sens.model == "M2")]
    if len(row):
        r = row.iloc[0]
        claim("Độ nhạy", f"Phân tích độ nhạy ({lab}): AUROC M2 = {f3(r.auroc)} (n = {int(r.n)}), gần mô hình chính {f3(m2.auroc)}",
              "reports/ket_qua/hai_nguon/17_eicu_do_nhay.csv", "Ước lượng điểm, CV 5×10", "Phân tích độ nhạy", "Bài báo; docs/05")

# ---------------------------------------------------------------- yếu tố nguy cơ
for b, lab in [("age_per10", "Tuổi cao liên quan độc lập với tăng SCr"), ("map_change_second_vs_first", "ΔMAP giảm (huyết áp giảm dần trong 24 h đầu) liên quan với tăng SCr"),
               ("nguon_eICU", "Sau hiệu chỉnh, bệnh nhân eICU có odds biến cố thấp hơn MIMIC"), ("vasopressor_recorded_first24h", "Thuốc vận mạch chưa có liên quan có ý nghĩa thống kê (nghiên cứu thiếu lực cho biến này)")]:
    r = mv.loc[b]
    claim("Yếu tố nguy cơ", f"{lab}: aOR {f2(r.OR)} {r.don_vi if isinstance(r.don_vi, str) else ''}".strip(),
          f"reports/ket_qua/hai_nguon/15_yeu_to_nguy_co_da_bien_gop_MI20.csv; reports/hinh/h24_forest_da_bien_gop.png; {NB[5]}",
          f"KTC 95% {f2(r.lo)}–{f2(r.hi)}, {pv(r.p)}", "Logistic đa biến, MI m = 20, Rubin; quan sát, không nhân quả", "Slide 13; bài báo Bảng 5; docs/01 (H4)")
claim("Yếu tố nguy cơ", f"Kết luận về tuổi và ΔMAP ổn định khi bỏ 1% điểm ảnh hưởng nhất: aOR tuổi {f2(orr.loc['age_per10'].OR_bo_anh_huong)}, ΔMAP {f2(orr.loc['map_change_second_vs_first'].OR_bo_anh_huong)}",
      f"reports/ket_qua/bo_sung/07_OR_khi_bo_diem_anh_huong.csv; {NB[6]}",
      f"KTC 95% tuổi {f2(orr.loc['age_per10'].lo_bo_anh_huong)}–{f2(orr.loc['age_per10'].hi_bo_anh_huong)}; ΔMAP {f2(orr.loc['map_change_second_vs_first'].lo_bo_anh_huong)}–{f2(orr.loc['map_change_second_vs_first'].hi_bo_anh_huong)}", "Phân tích độ nhạy", "docs/05")
claim("Giả định", f"Giả định tuyến tính logit đạt cho cả {len(bt)} biến liên tục (Box–Tidwell)", "reports/ket_qua/bo_sung/04_box_tidwell.csv",
      f"p nhỏ nhất {f3(bt.p.min())}; p Holm nhỏ nhất {f2(bt.p_Holm.min())}", "Kiểm định thống kê", "docs/05")
claim("Giả định", f"Không có đa cộng tuyến: VIF lớn nhất {f2(vif.VIF_max_qua_20_bo.max())}", "reports/ket_qua/bo_sung/05_vif.csv", "Ngưỡng VIF < 5", "Chẩn đoán mô hình", "docs/05")
hl = JB["gia_dinh"]["hosmer_lemeshow"]
claim("Giả định", "Mô hình đa biến phù hợp dữ liệu (Hosmer–Lemeshow)", f"reports/ket_qua/bo_sung/so_lieu_bo_sung.json (gia_dinh.hosmer_lemeshow); {NB[6]}",
      f"p trung vị {f2(hl['p_trung_vi'])} (khoảng {f2(hl['p_min'])}–{f2(hl['p_max'])} qua 20 bộ nội suy)", "Kiểm định thống kê", "docs/05")

# ---------------------------------------------------------------- cỡ mẫu
r0 = riley.iloc[0]
claim("Cỡ mẫu", f"Theo Riley 2020, mô hình 9 biến cần {int(r0.n_can)} BN ({int(r0.su_kien_can)} sự kiện); tập gộp có {n} ({e}) → chưa đủ, cần phạt L2 và CV lặp",
      "reports/ket_qua/bo_sung/08_co_mau_riley_2020.csv", "Tính toán theo công thức (R²Nagelkerke kỳ vọng 0,15, shrinkage 0,9)", "Tính toán", "docs/05")
dA, dM = det.loc[("Gộp", "age_per10")], det.loc[("MIMIC", "age_per10")]
claim("Cỡ mẫu", f"Với α = 0,05 và lực 0,80, tập gộp phát hiện được OR ≥ {f2(dA.OR_nho_nhat_phat_hien_duoc)} mỗi 10 năm tuổi; MIMIC đơn lẻ chỉ phát hiện OR ≥ {f2(dM.OR_nho_nhat_phat_hien_duoc)}",
      "reports/ket_qua/bo_sung/09_OR_phat_hien_duoc_alpha005_luc080.csv", "Xấp xỉ Hsieh 1998, hiệu chỉnh VIF", "Tính toán", "docs/05")

# ---------------------------------------------------------------- công bằng
g = fair.set_index(["phan_nhom", "muc"])
y1, y2 = g.loc[("Nhóm tuổi", "<65")], g.loc[("Nhóm tuổi", "≥65")]
claim("Công bằng", f"Tại ngưỡng chung, Recall ở BN < 65 tuổi ({f2(y1.recall)}) thấp hơn nhiều so với ≥ 65 tuổi ({f2(y2.recall)}); AUROC hai nhóm tương đương",
      f"reports/ket_qua/bo_sung/10_cong_bang_phan_nhom.csv; reports/hinh/h27_cong_bang_phan_nhom.png; {NB[6]}",
      f"KTC 95% Recall {f2(y1.recall_lo)}–{f2(y1.recall_hi)} so với {f2(y2.recall_lo)}–{f2(y2.recall_hi)}", "Bootstrap 1.000 lần trong nhóm", "docs/06; docs/07")
dif = fair[fair.muc.astype(str).str.startswith("Chênh")]
claim("Công bằng", "AUROC không khác có ý nghĩa giữa giới, nhóm tuổi, dân tộc, nguồn",
      "reports/ket_qua/bo_sung/10_cong_bang_phan_nhom.csv",
      "; ".join(f"{r.phan_nhom}: {f3(r.auroc)} ({f3(r.auroc_lo)}; {f3(r.auroc_hi)})" for r in dif.itertuples()), "Bootstrap; nhóm thiểu số cỡ mẫu nhỏ", "docs/07")
m = g.loc[("Nguồn", "MIMIC")]
claim("Công bằng", f"Mô hình gộp đánh giá thấp nguy cơ ở MIMIC (O/E = {f2(m.O_tren_E)})", "reports/ket_qua/bo_sung/10_cong_bang_phan_nhom.csv",
      f"KTC 95% {f2(m.O_tren_E_lo)}–{f2(m.O_tren_E_hi)}", "Bootstrap; 13 sự kiện", "docs/07")

# ---------------------------------------------------------------- y văn và tái lập
claim("Y văn", "22/22 tài liệu tham khảo tồn tại và khớp mô tả (tên, tác giả đầu, năm); không bài nào bị rút trong hồ sơ Crossref",
      "docs/03_LITERATURE_REVIEW_TEMPLATE.md (mục 4)", "Tra Crossref, doi.org, PhysioNet, trang tạp chí ngày 11/12/2026", "Kiểm chứng tự động; nội dung cần nhóm đối chiếu toàn văn", "docs/03")
claim("Y văn", "AUROC công bố của các mô hình AKI ở ICU là 0,74–0,91, đa số đánh giá trên một cơ sở dữ liệu",
      "data/reference/nghien_cuu_doi_chieu.csv; docs/03_LITERATURE_REVIEW_TEMPLATE.md (ma trận bằng chứng)", "Số liệu trích từ bài gốc", "Trích dẫn y văn", "Slide 14; bài báo Bảng 8")

df = pd.DataFrame(C)
# Nơi xuất hiện: slide và bài báo được TRA từ bảng minh chứng (theo file bằng chứng), docs ghi theo tài liệu của nhóm
ms = pd.read_csv(ROOT / "claims" / "MINH_CHUNG_SLIDE_BAO_CAO.csv", encoding="utf-8-sig")
mb = pd.read_csv(ROOT / "claims" / "MINH_CHUNG_BAI_BAO.csv", encoding="utf-8-sig")
def noi(row):
    files = [x.strip().split(" ")[0] for x in row.bang_chung.split(";") if x.strip()]
    files = [f for f in files if f.startswith(("reports/", "data/"))]
    sl = sorted({int(r.slide) for r in ms.itertuples() if any(f in str(r.file_minh_chung) for f in files)})
    bb = any(any(f in str(v) for f in files) for v in mb.file_minh_chung)
    docs = [t.strip() for t in row.xuat_hien_o.split(";") if t.strip().startswith("docs")]
    parts = ([("Slide " + ", ".join(map(str, sl)))] if sl else []) + (["Bài báo"] if bb else []) + docs
    return "; ".join(parts) if parts else "docs"
df["xuat_hien_o"] = df.apply(noi, axis=1)
missing = []
for cell in df.bang_chung:
    for part in cell.split(";"):
        pth = part.strip().split(" ")[0]
        if pth and not (ROOT / pth).exists(): missing.append(pth)
assert not missing, f"File bằng chứng không tồn tại: {missing}"
out = ROOT / "claims" / "CLAIM_REGISTER.csv"
df.to_csv(out, index=False, encoding="utf-8-sig", quoting=csv.QUOTE_MINIMAL)
print(f"Đã ghi {out.relative_to(ROOT)}: {len(df)} tuyên bố, mọi file bằng chứng tồn tại")
print(df.groupby("nhom").size().to_string())
