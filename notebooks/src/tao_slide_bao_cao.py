"""
tao_slide_bao_cao.py — Bộ slide báo cáo cuối kỳ (15 trang, trình bày 10 phút) theo luồng 5 bước:
Dữ liệu → Đặc trưng → Mô hình → Đánh giá → Diễn giải.

Chạy sau: tong_hop_ket_qua.py, xay_dung_eicu.py, phan_tich_hai_nguon.py, bang1_va_hinh_bai_bao.py
Đầu ra: Slide_bao_cao_cuoi_ky_AKI_ICU.pptx + MINH_CHUNG_SLIDE_BAO_CAO.csv (mỗi con số ↔ file + trường dữ liệu).
Ghi chú thuyết trình (Notes) có mốc thời gian từng slide.
"""
import csv, json
from pathlib import Path

import pandas as pd
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Inches, Pt

ROOT = Path(__file__).resolve().parents[2]
R, H = ROOT / "reports" / "ket_qua", ROOT / "reports" / "hinh"
J = json.load(open(R / "so_lieu_slide.json", encoding="utf-8"))
LOGO = ROOT / "reports" / "tai_nguyen" / "logo_HUST.png"

RED, TEAL, NAVY, GREY, LIGHT, LINE, ORANGE, WHITE = (RGBColor.from_string(c) for c in
    ["B7202E", "157982", "1C2B45", "5B6577", "F5F7FA", "DAE0E8", "D9822B", "FFFFFF"])
PALE_RED, PALE_TEAL = RGBColor.from_string("FBEDEE"), RGBColor.from_string("E6F2F3")
FONT = "Aptos"
EVID = []  # (slide, nội dung, giá trị, file, trường)


def ev(slide, what, value, file, field):
    EVID.append({"slide": slide, "noi_dung": what, "gia_tri_tren_slide": value, "file_minh_chung": file, "truong_du_lieu": field})
    return value


def f3(x): return f"{x:.3f}"
def f4(x): return f"{x:.4f}"
def pc(x): return f"{x*100:.0f}%"
def ci(lo, hi): return f"[{lo*100:.0f}–{hi*100:.0f}%]"


prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]
PAGE = [0]
SECTION = [None]


# ------------------------------------------------------------------ primitives
def rect(sl, x, y, w, h, fill, shape=MSO_SHAPE.RECTANGLE, line=None):
    s = sl.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    s.fill.solid(); s.fill.fore_color.rgb = fill
    if line is None: s.line.fill.background()
    else: s.line.color.rgb = line; s.line.width = Pt(1)
    s.shadow.inherit = False
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE: s.adjustments[0] = 0.08
    return s


def text(sl, x, y, w, h, content, size=14, color=NAVY, bold=False, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
         italic=False, spacing=1.1):
    """content: str hoặc list các đoạn; mỗi đoạn là str hoặc list run (text, {bold,color,size})."""
    tb = sl.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True; tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.04); tf.margin_top = tf.margin_bottom = Inches(0.02)
    paras = content if isinstance(content, list) else [content]
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align; p.line_spacing = spacing
        runs = para if isinstance(para, list) else [(para, {})]
        for t, st in runs:
            r = p.add_run(); r.text = t
            r.font.name = FONT; r.font.size = Pt(st.get("size", size)); r.font.bold = st.get("bold", bold)
            r.font.italic = st.get("italic", italic); r.font.color.rgb = st.get("color", color)
    return tb


def base(title, sub=None, notes=None):
    PAGE[0] += 1
    sl = prs.slides.add_slide(BLANK)
    rect(sl, 0, 0, 13.333, 0.13, RED)
    text(sl, 0.48, 0.2, 9, 0.3, "ĐẠI HỌC BÁCH KHOA HÀ NỘI  /  AKI–ICU  /  BÁO CÁO CUỐI KỲ", 10, GREY, bold=True)
    if SECTION[0]:
        lab, col = SECTION[0]
        rect(sl, 9.35, 0.2, 3.5, 0.32, col, MSO_SHAPE.ROUNDED_RECTANGLE)
        text(sl, 9.35, 0.2, 3.5, 0.32, lab, 11, WHITE, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    rect(sl, 0.49, 0.62, 0.07, 0.6, RED)
    text(sl, 0.75, 0.55, 12.0, 0.65, title, 26, NAVY, bold=True)
    if sub: text(sl, 0.77, 1.17, 12.0, 0.4, sub, 14, GREY)
    rect(sl, 0.49, 7.06, 12.36, 0.012, LINE)
    text(sl, 0.49, 7.1, 11, 0.28, "MIMIC-IV Demo + eICU Demo  •  nghiên cứu hồi cứu  •  kết quả thăm dò, không dùng cho quyết định lâm sàng", 10, GREY)
    text(sl, 12.2, 7.08, 0.65, 0.3, str(PAGE[0]), 12, RED, bold=True, align=PP_ALIGN.RIGHT)
    if notes: sl.notes_slide.notes_text_frame.text = notes
    return sl


def card(sl, x, y, w, h, head, body, accent=TEAL, size=14, head_size=16, fill=LIGHT):
    rect(sl, x, y, w, h, fill, MSO_SHAPE.ROUNDED_RECTANGLE)
    rect(sl, x, y + 0.08, 0.08, h - 0.16, accent)
    text(sl, x + 0.22, y + 0.12, w - 0.35, 0.42, head, head_size, accent, bold=True)
    if isinstance(body, list) and len(body) > 1: body = ["• " + b for b in body]
    text(sl, x + 0.22, y + 0.55, w - 0.35, h - 0.62, body, size, NAVY, spacing=1.15)


def banner(sl, y, msg, color=RED, size=16, h=0.55, x=0.49, w=12.36):
    rect(sl, x, y, w, h, color, MSO_SHAPE.ROUNDED_RECTANGLE)
    text(sl, x + 0.2, y, w - 0.4, h, msg, size, WHITE, bold=True, anchor=MSO_ANCHOR.MIDDLE)


def table(sl, x, y, w, rows, colw, size=13, head_fill=NAVY, row_h=0.42, bold_first_col=False, highlight=None):
    nr, nc = len(rows), len(rows[0])
    gt = sl.shapes.add_table(nr, nc, Inches(x), Inches(y), Inches(w), Inches(row_h * nr))
    t = gt.table
    tot = sum(colw)
    for j, cw in enumerate(colw): t.columns[j].width = Emu(int(Inches(w) * cw / tot))
    for i in range(nr):
        t.rows[i].height = Inches(row_h)
        for j in range(nc):
            c = t.cell(i, j); c.margin_left = c.margin_right = Inches(0.08); c.margin_top = c.margin_bottom = Inches(0.03)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            c.fill.solid()
            if i == 0: c.fill.fore_color.rgb = head_fill
            elif highlight and i in highlight: c.fill.fore_color.rgb = highlight[i]
            else: c.fill.fore_color.rgb = WHITE if i % 2 else LIGHT
            tf = c.text_frame; tf.word_wrap = True
            p = tf.paragraphs[0]; p.text = ""
            r = p.add_run(); r.text = str(rows[i][j]); r.font.name = FONT
            r.font.size = Pt(size if i else size - 0.5); r.font.bold = (i == 0) or (bold_first_col and j == 0)
            r.font.color.rgb = WHITE if i == 0 else NAVY
    return gt


def pic(sl, path, x, y, w=None, h=None):
    return sl.shapes.add_picture(str(path), Inches(x), Inches(y), Inches(w) if w else None, Inches(h) if h else None)


def arrow(sl, x, y, w, h, color=GREY, kind=MSO_SHAPE.RIGHT_ARROW):
    return rect(sl, x, y, w, h, color, kind)


L, HN, CF, SD, BT = J["lam_sach"], J["hieu_nang"], J["confusion"], J["seed100"], J["bootstrap"]
TH = "Ngưỡng = tỷ lệ mắc fold train (~0,20)"
F_LS, F_HN, F_CM = "reports/ket_qua/01_tom_tat_lam_sach_cohort.csv (nguồn: mimic_demo_tien_xu_ly.zip › RUN_SUMMARY.json; data/raw/00_kiem_tra_chat_luong.json)", "reports/ket_qua/03_hieu_nang_P0_M0_M3.csv", "reports/ket_qua/07_confusion_matrix_va_chi_so.csv"
# ------------------------------------------------------------------ dữ liệu hai nguồn
H2 = ROOT / "reports" / "ket_qua" / "hai_nguon"
J2 = json.load(open(H2 / "so_lieu_hai_nguon.json", encoding="utf-8"))
EJ = json.load(open(ROOT / "reports" / "ket_qua" / "eicu" / "tom_tat_eicu.json", encoding="utf-8"))
MT, EC, GP, NG, CF2 = J2["mo_ta"], J2["eicu_cv"], J2["gop"], J2["ngoai"], J2["confusion"]
F_MT, F_EC, F_EJ = "reports/ket_qua/hai_nguon/02_mo_ta_hai_nguon.csv", "reports/ket_qua/hai_nguon/06_eicu_hieu_nang_P0_M0_M3.csv", "reports/ket_qua/eicu/tom_tat_eicu.json"
F_CM2, F_NG = "reports/ket_qua/hai_nguon/10_confusion_va_chi_so.csv", "reports/ket_qua/hai_nguon/09_kiem_dinh_ngoai.csv"
KE = "eICU (CV)|{}|Ngưỡng = tỷ lệ mắc fold train"


def tile(sl, x, y, w, h, num, label, col=NAVY, num_size=30, lab_size=12.5):
    rect(sl, x, y, w, h, LIGHT, MSO_SHAPE.ROUNDED_RECTANGLE)
    rect(sl, x, y + h - 0.08, w, 0.08, col)
    text(sl, x + 0.1, y + 0.08, w - 0.2, h * 0.52, num, num_size, col, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    text(sl, x + 0.1, y + h * 0.56, w - 0.2, h * 0.4, label.split("\n"), lab_size, GREY, align=PP_ALIGN.CENTER, spacing=1.0)


fmt = lambda n: f"{int(n):,}".replace(",", " ")
P1, P2, P3, P4, P5 = (("PHẦN 1 · DỮ LIỆU & TIỀN XỬ LÝ", NAVY), ("PHẦN 2 · ĐẶC TRƯNG", TEAL), ("PHẦN 3 · MÔ HÌNH", ORANGE),
                      ("PHẦN 4 · KẾT QUẢ & CHỈ SỐ", RED), ("PHẦN 5 · SO SÁNH", GREY))
RAW = J["du_lieu_goc"]; ER = EJ["so_dong_bang_goc"]
nE, eE = MT["eICU"]["n"], MT["eICU"]["lop_1"]; nM, eM = MT["MIMIC"]["n"], MT["MIMIC"]["lop_1"]; nG, eG = MT["Gộp"]["n"], MT["Gộp"]["lop_1"]

# ==================================================================================================
#                       BỘ SLIDE BÁO CÁO CUỐI KỲ — 10 PHÚT, 15 TRANG
# ==================================================================================================
T1 = pd.read_csv(ROOT / "reports" / "ket_qua" / "hai_nguon" / "18_bang1_dac_diem_theo_lop.csv", encoding="utf-8-sig")
F_T1 = "reports/ket_qua/hai_nguon/18_bang1_dac_diem_theo_lop.csv"
c2 = CF2[KE.format("M2")]; cx = CF2["MIMIC (ngoài)|M2|Ngưỡng = tỷ lệ mắc eICU"]; c0 = CF2["eICU (CV)|Luôn đoán 0|-"]
ng1, ng2 = NG["eICU → MIMIC|M2"], NG["MIMIC → eICU|M2"]
AO = pd.DataFrame(J2["aor_da_bien"]); EPV = J2["epv"]
age = AO[AO.bien == "age_per10"].iloc[0]; dm = AO[AO.bien == "map_change_second_vs_first"].iloc[0]
LC = pd.DataFrame(J2["duong_cong_hoc"]); t2 = LC[LC.model == "M2"].sort_values("n_train")
lit = pd.read_csv(ROOT / "data" / "reference" / "nghien_cuu_doi_chieu.csv", encoding="utf-8-sig")
IMB2 = J2["mat_can_bang"]
PALE_OR = RGBColor.from_string("FBF1E6")


def tag(sl, x, y, label, col):
    rect(sl, x, y, 0.62, 0.26, col, MSO_SHAPE.ROUNDED_RECTANGLE)
    text(sl, x, y, 0.62, 0.26, label, 10, WHITE, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)


def flowbox(sl, x, y, w, h, head, body, col, fill=LIGHT, size=12, head_size=13):
    rect(sl, x, y, w, h, fill, MSO_SHAPE.ROUNDED_RECTANGLE, line=col)
    text(sl, x + 0.06, y + 0.05, w - 0.12, 0.34, head, head_size, col, bold=True, align=PP_ALIGN.CENTER)
    if body:
        text(sl, x + 0.08, y + 0.4, w - 0.16, h - 0.45, body, size, NAVY, align=PP_ALIGN.CENTER, spacing=1.05)


def notes(sl, t): sl.notes_slide.notes_text_frame.text = t


# ================================================================== 1. Bìa
PAGE[0] += 1
sl = prs.slides.add_slide(BLANK)
rect(sl, 0, 0, 0.22, 7.5, RED)
if LOGO.exists(): pic(sl, LOGO, 0.75, 0.45, h=0.95)
rect(sl, 0.78, 1.75, 4.0, 0.1, RED)
text(sl, 0.75, 2.0, 11.8, 1.7, "PHÂN TÍCH CÁC YẾU TỐ NGUY CƠ DẪN ĐẾN TỔN THƯƠNG THẬN CẤP TÍNH Ở BỆNH NHÂN ICU "
     "BẰNG HỒI QUY ĐA BIẾN VÀ KIỂM CHUẨN MÔ HÌNH", 28, NAVY, bold=True, spacing=1.0)
text(sl, 0.77, 3.75, 11.5, 0.5, "BÁO CÁO CUỐI KỲ  ·  Dữ liệu → Đặc trưng → Mô hình → Đánh giá → Diễn giải", 20, RED, bold=True)
text(sl, 0.78, 4.3, 11.5, 0.45, ev(1, "Nguồn và cỡ mẫu", f"{nG} bệnh nhân ICU từ hai cơ sở dữ liệu mở: MIMIC-IV Demo (Boston) + eICU-CRD Demo (nhiều bệnh viện Hoa Kỳ)", F_MT, "n (Gộp)"), 15, GREY)
rect(sl, 0.8, 5.05, 11.7, 0.015, LINE)
text(sl, 0.8, 5.2, 6.0, 1.4, [[("Nhóm sinh viên 6", {"bold": True, "color": RED})],
                              "Phạm Văn Bình – 202414475", "Nguyễn Đình Đạo – 202414478"], 16, NAVY)
text(sl, 6.9, 5.2, 5.6, 1.4, [[("Giảng viên hướng dẫn", {"bold": True, "color": RED})],
                              "TS. Trần Anh Vũ", "ThS. Hoàng Quang Huy"], 16, NAVY)
notes(sl, "[0:00–0:20 · 20 giây] Kính chào thầy và các bạn. Nhóm 6 trình bày đề tài phân tích yếu tố nguy cơ tổn thương thận cấp ở bệnh nhân ICU "
      "bằng hồi quy đa biến và kiểm chuẩn mô hình. Bài đi theo đúng quy trình: dữ liệu, đặc trưng, mô hình, đánh giá, rồi diễn giải.")

# ================================================================== 2. Bài toán
sl = base("Bài toán: tại giờ 24, ai sẽ tăng creatinine trong giờ 24–72?",
          "Phân loại nhị phân · chỉ dùng thông tin có trước mốc dự báo")
x0, x1, yT = 0.9, 12.4, 2.75
rect(sl, x0, yT, x1 - x0, 0.08, GREY)
for a, b, lab, fill, col in [(0.9, 3.3, "≤ 7 ngày trước ICU\nSCr nền", LINE, NAVY), (3.3, 6.6, "Giờ 0–24: thu thập X\n(9 đặc trưng)", PALE_TEAL, TEAL),
                             (6.6, 12.4, "Giờ 24–72: xác định Y (nhãn 0/1)", PALE_RED, RED)]:
    rect(sl, a, yT - 0.95, b - a - 0.05, 0.85, fill, MSO_SHAPE.ROUNDED_RECTANGLE)
    text(sl, a, yT - 0.95, b - a - 0.05, 0.85, lab.split("\n"), 15, col, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, spacing=1.0)
for xx, lab in [(3.3, "Nhập ICU"), (6.6, "MỐC DỰ BÁO (giờ 24)"), (12.35, "Giờ 72")]:
    rect(sl, xx - 0.07, yT - 0.08, 0.14, 0.24, RED if "MỐC" in lab else NAVY, MSO_SHAPE.OVAL)
    text(sl, xx - 1.3, yT + 0.2, 2.6, 0.35, lab, 13, RED if "MỐC" in lab else NAVY, bold=True, align=PP_ALIGN.CENTER)
card(sl, 0.49, 3.6, 3.95, 2.0, "Lớp 1 – tăng SCr", ["≥ 0.3 mg/dL so với mức thấp nhất 48h trước", "hoặc ≥ 1.5 lần mức thấp nhất 7 ngày trước"], RED, size=13.5)
card(sl, 4.69, 3.6, 3.95, 2.0, "Lớp 0 – không tăng", ["Không có tín hiệu tăng SCr trong giờ 24–72", "Loại: ca đã tăng trước giờ 24, ca thiếu SCr"], NAVY, size=13.5)
card(sl, 8.89, 3.6, 3.96, 2.0, "Hai câu hỏi nghiên cứu", ["Dự báo được đến mức nào? (kiểm chuẩn)", "Yếu tố nào liên quan độc lập? (aOR)"], TEAL, size=13.5)
banner(sl, 5.85, "Đầu ra mỗi bệnh nhân: xác suất p → so với ngưỡng → nhãn dự đoán 0/1  ·  kèm danh sách yếu tố nguy cơ (aOR)", NAVY, 14.5, h=0.6)
text(sl, 0.49, 6.55, 12.3, 0.4, "Nhãn dựa trên thành phần creatinine của tiêu chuẩn KDIGO 2012; chưa dùng nước tiểu → gọi là “tín hiệu tăng SCr”, không phải AKI KDIGO đầy đủ.", 12, GREY, italic=True)
notes(sl, "[0:20–1:00 · 40 giây] Bài toán: tại giờ thứ 24 sau khi vào ICU, dùng dữ liệu 24 giờ đầu để dự báo bệnh nhân có tăng creatinine trong giờ 24 đến 72 hay không. "
      "Lớp 1 là tăng creatinine theo thành phần creatinine của KDIGO. Ai đã tăng trước giờ 24 bị loại vì đã mắc. "
      "Nhóm trả lời hai câu hỏi: mô hình dự báo được đến đâu, và yếu tố nào liên quan độc lập với nguy cơ.")

# ================================================================== 3. FLOW PHƯƠNG PHÁP
sl = base("Quy trình phương pháp: 5 bước, mỗi bước VÀO → XỬ LÝ → RA")
cols = [("1", "Dữ liệu &\ntiền xử lý", NAVY,
         ["MIMIC-IV + eICU Demo", f"{fmt(EJ['goc']['luot_ICU'] + L['n_icu_stays'])} lượt ICU gốc"],
         ["Lọc cohort (≥18 tuổi, ICU ≥24h)", "Lọc ngưỡng, gộp chuỗi SCr", "Gán nhãn 0/1"],
         [f"{nG} BN · {eG} ca lớp 1"]),
        ("2", "Trích xuất\nđặc trưng", TEAL,
         ["Chuỗi sinh hiệu, xét nghiệm,", "thuốc vận mạch giờ 0–24"],
         ["Mức: trung vị", "Dao động: độ lệch chuẩn", "Xu hướng: ΔMAP 12h"],
         [f"Ma trận {nG} × 9"]),
        ("3", "Mô hình\ndự báo", ORANGE,
         ["Ma trận 903 × 9", "+ nhãn 0/1"],
         ["Nội suy → chuẩn hoá →", "logistic L2 (P0, M0–M3)", "chỉ học trên phần train"],
         ["Xác suất p mỗi BN"]),
        ("4", "Đánh giá &\nkiểm chuẩn", RED,
         ["Xác suất p", "+ nhãn thật"],
         ["Ngưỡng = tỷ lệ mắc", "CV lặp · kiểm định ngoài", "2 chiều · bootstrap"],
         ["AUROC, confusion,", "calibration"]),
        ("5", "Diễn giải\nyếu tố nguy cơ", GREY,
         [f"{nG} BN, 9 biến", "+ biến nguồn"],
         ["Logistic đa biến", "nội suy đa lần m = 20", "so sánh nghiên cứu khác"],
         ["aOR + KTC 95%"])]
W, G = 2.3, 0.215
for i, (num, head, vin, proc, vout, col) in enumerate([(a, b, d, e, f, c) for a, b, c, d, e, f in cols]):
    x = 0.49 + i * (W + G)
    rect(sl, x, 1.45, W, 0.85, col, MSO_SHAPE.ROUNDED_RECTANGLE)
    text(sl, x + 0.05, 1.45, 0.45, 0.85, num, 26, WHITE, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    text(sl, x + 0.45, 1.45, W - 0.5, 0.85, head.split("\n"), 14.5, WHITE, bold=True, anchor=MSO_ANCHOR.MIDDLE, spacing=0.95)
    for yy, hh, lab, body, fill in [(2.45, 1.05, "VÀO", vin, LIGHT), (3.62, 1.4, "XỬ LÝ", proc, LIGHT), (5.14, 0.92, "RA", vout, PALE_TEAL if i < 4 else PALE_OR)]:
        rect(sl, x, yy, W, hh, fill, MSO_SHAPE.ROUNDED_RECTANGLE, line=LINE)
        tag(sl, x + 0.08, yy + 0.08, lab, col)
        text(sl, x + 0.08, yy + 0.36, W - 0.16, hh - 0.4, body, 12, NAVY, bold=(lab == "RA"), align=PP_ALIGN.CENTER, spacing=1.0)
    for yy in (3.47, 4.99):
        arrow(sl, x + W / 2 - 0.1, yy - 0.02, 0.2, 0.17, col, MSO_SHAPE.DOWN_ARROW)
    if i < 4: arrow(sl, x + W + 0.015, 1.72, 0.185, 0.3, col)
ev(3, "Lượt ICU gốc hai nguồn", f"{EJ['goc']['luot_ICU']} + {L['n_icu_stays']}", F_EJ + " ; " + F_LS, "goc.luot_ICU ; n_icu_stays")
ev(3, "Sau làm sạch", f"{nG} BN, {eG} ca lớp 1", F_MT, "n, lop_1 (Gộp)")
banner(sl, 6.25, "Chống rò rỉ: mọi tham số (nội suy, chuẩn hoá, hệ số, ngưỡng) chỉ học trên phần huấn luyện rồi mới áp dụng cho phần kiểm tra", RED, 14, h=0.62)
notes(sl, "[1:00–2:00 · 60 giây — slide quan trọng nhất] Đây là toàn bộ quy trình. Bước 1: từ hai cơ sở dữ liệu ICU mở, lọc ra 903 bệnh nhân và gán nhãn. "
      "Bước 2: nén hàng trăm lần đo trong 24 giờ đầu thành 9 con số mỗi người. Bước 3: huấn luyện năm mô hình logistic, gồm cả mô hình đối chứng P0. "
      "Bước 4: đánh giá bằng kiểm định chéo lặp lại, kiểm định ngoài giữa hai nguồn, và bootstrap để lấy khoảng tin cậy. "
      "Bước 5: hồi quy đa biến để ra tỷ số odds hiệu chỉnh của từng yếu tố. Nguyên tắc xuyên suốt: mọi tham số chỉ học trên phần huấn luyện.")

# ================================================================== 4. Bước 1: dữ liệu & làm sạch
SECTION[0] = ("BƯỚC 1 · DỮ LIỆU & TIỀN XỬ LÝ", NAVY)
sl = base("Bước 1 – Hai nguồn độc lập, cùng một quy tắc làm sạch")
FUN = [("MIMIC-IV Demo v2.2 · 1 bệnh viện (Boston)", NAVY, [(f"{L['n_icu_stays']} lượt ICU · {L['n_patients']} BN", ""),
                                (f"{L['n_adult_icu24h_stays']} lượt ≥18 tuổi, ICU ≥24h", ""),
                                (f"{L['n_screened_first_icu']} BN (lượt ICU đầu)", ""),
                                (f"{nM} BN · {eM} ca lớp 1", f"−{L['n_early_scr_signal']} đã tăng SCr trước giờ 24, −{L['n_missing_followup']} thiếu SCr 24–72h")], F_LS),
       (f"eICU-CRD Demo v2.0.1 · {EJ['goc']['benh_vien']} mã bệnh viện", TEAL, [(f"{fmt(EJ['goc']['luot_ICU'])} lượt ICU · {fmt(EJ['goc']['benh_nhan'])} BN", ""),
                            (f"{fmt(EJ['loc']['sau_tuoi_18'])} BN (lượt đầu, ≥18 tuổi)", ""),
                            (f"{fmt(EJ['loc']['sau_ICU_24h'])} BN nằm ICU ≥24h", ""),
                            (f"{nE} BN · {eE} ca lớp 1", f"−{EJ['loc']['tang_som_truoc_24h']} đã tăng SCr trước giờ 24, −{EJ['loc']['thieu_SCr_24_72h']} thiếu SCr 24–72h")], F_EJ)]
for ci_, (ttl, col, steps, fsrc) in enumerate(FUN):
    x0 = 0.49 + ci_ * 6.28
    rect(sl, x0, 1.45, 6.08, 0.45, col, MSO_SHAPE.ROUNDED_RECTANGLE)
    text(sl, x0, 1.45, 6.08, 0.45, ttl, 14.5, WHITE, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    for i, (lab, side) in enumerate(steps):
        w = 5.8 - i * 0.55; xx = x0 + (6.08 - w) / 2; yy = 2.05 + i * 0.82
        rect(sl, xx, yy, w, 0.56, (col if i < 3 else RED), MSO_SHAPE.ROUNDED_RECTANGLE)
        text(sl, xx, yy, w, 0.56, lab, 14, WHITE, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        if side: text(sl, x0, yy + 0.57, 6.08, 0.3, side, 11.5, GREY, italic=True, align=PP_ALIGN.CENTER)
    ev(4, f"Phễu {ttl}", " → ".join(s_[0] for s_ in steps), fsrc, "loc / n_*")
chips = [("Lọc ngưỡng sinh lý", ev(4, "Loại ngoài ngưỡng eICU", f"Loại {EJ['lam_sach']['sinh_hieu_loai_ngoai_nguong']} sinh hiệu, {EJ['lam_sach']['xet_nghiem_loai_ngoai_nguong']} xét nghiệm vô lý (eICU)", F_EJ, "lam_sach")),
         ("Chuỗi SCr toàn viện", ev(4, "SCr từ lượt ICU khác", f"Gộp {EJ['lam_sach']['scr_tu_luot_ICU_khac_cung_lan_nhap_vien']} giá trị SCr từ lượt ICU khác cùng lần nhập viện", F_EJ, "scr_tu_luot_ICU_khac_cung_lan_nhap_vien")),
         ("Sửa khoá nối (MIMIC)", ev(4, "Khoá hadm_id làm tròn", f"{fmt(L['n_hadm_rounded_rows'])} dòng mã nhập viện bị làm tròn → khôi phục", F_LS, "n_hadm_rounded_rows")),
         ("Đồng bộ tần suất", "eICU đo sinh hiệu 5 phút/lần → gộp trung vị mỗi giờ")]
for i, (h_, b_) in enumerate(chips):
    x = 0.49 + i * 3.1
    rect(sl, x, 5.4, 2.95, 1.0, LIGHT, MSO_SHAPE.ROUNDED_RECTANGLE); rect(sl, x, 5.4, 0.07, 1.0, ORANGE)
    text(sl, x + 0.15, 5.43, 2.75, 0.3, h_, 12.5, ORANGE, bold=True)
    text(sl, x + 0.15, 5.74, 2.75, 0.64, b_, 11.5, NAVY, spacing=1.0)
banner(sl, 6.5, f"Kết quả bước 1: {nM} + {nE} = {nG} bệnh nhân, {eG} ca lớp 1 · hai nguồn khác bệnh viện → dùng được cho kiểm định ngoài", NAVY, 14, h=0.5)
notes(sl, "[2:00–2:45 · 45 giây] Hai nguồn: MIMIC-IV Demo của một bệnh viện ở Boston và eICU Demo từ nhiều bệnh viện Hoa Kỳ. "
      "Cả hai đi qua cùng một phễu: người lớn, nằm ICU ít nhất 24 giờ, lượt ICU đầu, loại ca đã tăng creatinine trước giờ 24 và ca thiếu creatinine ở giờ 24–72. "
      "Bên dưới là bốn thao tác làm sạch quan trọng. Kết quả: 64 cộng 839 bằng 903 bệnh nhân.")

# ================================================================== 5. Đầu vào sau làm sạch
sl = base("Đầu vào của mô hình: 9 biến, 2 lớp, mất cân bằng khoảng 8 : 1",
          ev(5, "Tỷ lệ lớp gộp", f"{nG} BN · lớp 0: {nG - eG} · lớp 1: {eG} ({MT['Gộp']['ty_le_lop_1']*100:.1f}%) · trung vị [IQR] hoặc n (%), kiểm định Mann–Whitney / χ²", F_MT, "lop_1, ty_le_lop_1 (Gộp)"))
rows = [["Biến (giờ 0–24)", f"Lớp 0 (n={int(T1.n_lop0[0])})", f"Lớp 1 (n={int(T1.n_lop1[0])})", "Thiếu", "p"]]
hl = {}
for i, r in enumerate(T1.itertuples(), start=1):
    p = "<0.001" if r.p < 0.001 else f"{r.p:.3f}"
    rows.append([r.ten, r.lop0, r.lop1, f"{r.thieu_pct:.0f}%" if r.thieu_pct else "0", p])
    if r.p < 0.05: hl[i] = PALE_RED
    ev(5, f"Bảng 1 – {r.ten}", f"{r.lop0} vs {r.lop1}, p={p}", F_T1, f"bien={r.bien}")
table(sl, 0.49, 1.6, 7.9, rows, [3.0, 1.75, 1.75, 0.65, 0.75], size=11.5, row_h=0.4, bold_first_col=False, highlight=hl)
pic(sl, H / "h15_phan_bo_lop_hai_nguon.png", 8.55, 1.5, w=4.3)
ev(5, "Tỷ số lớp eICU", f"{MT['eICU']['ty_so_0_tren_1']:.1f} : 1", F_MT, "ty_so_0_tren_1 (eICU)")
card(sl, 8.55, 3.8, 4.3, 2.3, "Đầu vào tóm tắt", [f"9 biến: 6 tĩnh + 3 động", "2 lớp: 0 / 1 (nhị phân)", f"Mất cân bằng: ~{MT['Gộp']['ty_so_0_tren_1']:.0f} : 1",
     f"Lactate thiếu nhiều nhất ({T1.loc[T1.bien == 'lactate_mmol_l_median_first24h', 'thieu_pct'].iloc[0]:.0f}%)"], TEAL, size=13, head_size=14)
banner(sl, 6.25, "Hàng tô đỏ: khác biệt có ý nghĩa (p < 0.05) — lớp 1 lớn tuổi hơn, BUN cao hơn, MAP dao động hơn và giảm dần; nhưng hai lớp chồng lấn nhiều", NAVY, 13.5, h=0.62)
notes(sl, "[2:45–3:30 · 45 giây] Đây là đầu vào thực tế của mô hình: 903 bệnh nhân, 9 biến, 2 lớp. Lớp 1 chỉ 103 ca, khoảng 11 phần trăm, tức mất cân bằng khoảng 8 trên 1. "
      "Bảng so sánh hai lớp: tuổi, BUN, dao động MAP và xu hướng MAP khác biệt có ý nghĩa. Nhưng các khoảng tứ phân vị chồng lên nhau nhiều, "
      "nên ta đã có thể đoán trước là mô hình sẽ chỉ phân biệt ở mức vừa phải. Lactate thiếu khoảng 72 phần trăm, chủ yếu ở eICU.")

# ================================================================== 6. Bước 2: đặc trưng
SECTION[0] = ("BƯỚC 2 · ĐẶC TRƯNG", TEAL)
sl = base("Bước 2 – Nén chuỗi đo 24 giờ thành 9 con số mỗi bệnh nhân", "Ví dụ: chuỗi MAP 24 giờ đầu của một bệnh nhân MIMIC")
pic(sl, H / "h11_trich_xuat_dac_trung.png", 0.45, 1.6, w=7.3)
rows = [["Nhóm", "Đặc trưng", "Cách tính trong giờ 0–24"],
        ["Tĩnh", "Tuổi", "Tuổi lúc nhập ICU (/10 năm)"], ["Tĩnh", "MAP, nhịp tim", "Trung vị các lần đo"], ["Tĩnh", "BUN, lactate", "Trung vị xét nghiệm"],
        ["Tĩnh", "Thuốc vận mạch", "Có / không (5 loại)"], ["Động", "SD MAP, SD nhịp tim", "Độ lệch chuẩn (dao động)"], ["Động", "ΔMAP", "Trung vị 12–24h − 0–12h"]]
table(sl, 7.95, 1.6, 4.9, rows, [0.8, 1.85, 2.25], size=12, row_h=0.47, highlight={5: PALE_TEAL, 6: PALE_TEAL})
ev(6, "Tái tạo đặc trưng động MIMIC", "Khớp" if J["dac_trung_dong_khop"] else "Lệch", "reports/ket_qua/19_tai_tao_dac_trung_dong.csv", "so sánh *_tai_tao")
card(sl, 7.95, 5.05, 4.9, 1.15, "Kiểm chứng", ["Tính lại từ chuỗi thô MIMIC: khớp 100%", "eICU dùng cùng hàm sau khi gộp theo giờ"], NAVY, size=12, head_size=13)
banner(sl, 6.4, "Điểm mới so với dùng giá trị tĩnh: thêm 3 đặc trưng động mô tả dao động và xu hướng huyết động", TEAL, 14.5)
notes(sl, "[3:30–4:05 · 35 giây] Bước 2. Mỗi bệnh nhân có vài chục đến vài trăm lần đo. Nhóm nén thành 9 con số: 6 đặc trưng tĩnh như tuổi, trung vị MAP, BUN, "
      "và 3 đặc trưng động: độ lệch chuẩn của MAP và nhịp tim, và ΔMAP là trung vị 12 giờ sau trừ 12 giờ đầu. Nhóm đã tính lại từ dữ liệu thô và khớp 100 phần trăm.")

# ================================================================== 7. Bước 3: mô hình & luồng trong 1 fold
SECTION[0] = ("BƯỚC 3 · MÔ HÌNH", ORANGE)
sl = base("Bước 3 – Mô hình và luồng huấn luyện trong một lần chia (fold)", "Hồi quy logistic có phạt L2 (C = 0.25, solver lbfgs) · 5 mô hình so sánh")
tr = [("Phần train\n(4/5 dữ liệu)", "dữ liệu"), ("Nội suy thiếu", "học trung vị\nhoặc MICE"), ("Chuẩn hoá", "học mean, SD"),
      ("Logistic L2", "học hệ số β"), ("Ngưỡng t", "= tỷ lệ mắc\ncủa train")]
te = [("Phần test\n(1/5 dữ liệu)", ""), ("Áp dụng\nnội suy", ""), ("Áp dụng\nchuẩn hoá", ""), ("p = σ(β·x)", ""), ("ŷ = 1 nếu p ≥ t", "")]
BW, BG = 2.2, 0.34
text(sl, 0.49, 1.55, 3, 0.3, "HỌC THAM SỐ (FIT)", 12, ORANGE, bold=True)
text(sl, 0.49, 3.6, 3, 0.3, "ÁP DỤNG (TRANSFORM / PREDICT)", 12, TEAL, bold=True)
for i in range(5):
    x = 0.49 + i * (BW + BG)
    h_, b_ = tr[i]
    rect(sl, x, 1.88, BW, 1.15, PALE_OR if i else LINE, MSO_SHAPE.ROUNDED_RECTANGLE, line=ORANGE)
    text(sl, x + 0.05, 1.92, BW - 0.1, 0.55, h_.split("\n"), 13.5, ORANGE if i else NAVY, bold=True, align=PP_ALIGN.CENTER, spacing=0.95)
    if b_ and i: text(sl, x + 0.05, 2.45, BW - 0.1, 0.55, b_.split("\n"), 12, NAVY, align=PP_ALIGN.CENTER, spacing=0.95)
    h2, _ = te[i]
    rect(sl, x, 3.92, BW, 0.85, PALE_TEAL if i else LINE, MSO_SHAPE.ROUNDED_RECTANGLE, line=TEAL)
    text(sl, x + 0.05, 3.92, BW - 0.1, 0.85, h2.split("\n"), 13.5, TEAL if i else NAVY, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, spacing=0.95)
    if i: arrow(sl, x + BW / 2 - 0.12, 3.12, 0.24, 0.7, GREY, MSO_SHAPE.DOWN_ARROW)
    if i < 4:
        arrow(sl, x + BW + 0.04, 2.3, 0.26, 0.3, ORANGE)
        arrow(sl, x + BW + 0.04, 4.2, 0.26, 0.3, TEAL)
text(sl, 4.4, 3.15, 2.1, 0.6, ["chỉ truyền tham số,", "không truyền dữ liệu"], 10.5, GREY, italic=True, spacing=1.0)
rows = [["Mô hình", "P0", "M0", "M1", "M2", "M3"],
        ["Đặc trưng", "không dùng", "6 tĩnh", "6 tĩnh", "6 tĩnh + 3 động", "6 tĩnh + 3 động"],
        ["Xử lý thiếu", "–", "trung vị", "MICE ×5", "trung vị", "MICE ×5"]]
table(sl, 0.49, 5.0, 9.0, rows, [1.35, 1.35, 1.2, 1.2, 1.95, 1.95], size=12.5, row_h=0.4, bold_first_col=True)
card(sl, 9.7, 5.0, 3.15, 1.25, "Vai trò P0", ["Luôn đoán tỷ lệ mắc", "Mốc để biết mô hình có hơn “đoán mò” không"], GREY, size=11.5, head_size=12.5)
banner(sl, 6.42, "Lặp 5 fold × 10 lần = 50 lần huấn luyện; mỗi bệnh nhân nhận xác suất trung bình từ 10 lần nằm ở phần test", ORANGE, 14, h=0.5)
notes(sl, "[4:05–5:00 · 55 giây] Bước 3 là chỗ dễ sai nhất nên nhóm vẽ rõ luồng trong một fold. Hàng trên: chỉ trên phần huấn luyện, mô hình học giá trị nội suy, "
      "trung bình và độ lệch chuẩn để chuẩn hoá, hệ số β của hồi quy logistic, và ngưỡng t bằng tỷ lệ mắc. Hàng dưới: phần kiểm tra chỉ được áp dụng các tham số đó. "
      "Nhờ vậy không có rò rỉ thông tin. Năm mô hình: P0 là đối chứng chỉ đoán tỷ lệ mắc; M0, M1 dùng 6 biến tĩnh; M2, M3 thêm 3 biến động. "
      "Nhóm cũng đã sửa lỗi của bản trước: solver liblinear phạt cả hệ số chặn làm xác suất lệch, nay dùng lbfgs.")

# ================================================================== 8. Bước 4: thiết kế đánh giá
SECTION[0] = ("BƯỚC 4 · ĐÁNH GIÁ", RED)
sl = base("Bước 4 – Đánh giá: 4 thiết kế, xử lý mất cân bằng bằng dời ngưỡng")
designs = [("Kiểm định chéo trong eICU (chính)", f"5 fold × 10 lần, n = {nE} · KTC 95% bootstrap 1 000 lần", TEAL),
           ("Kiểm định chéo trong MIMIC", f"3 fold × 2 lần + 100 seed, n = {nM} (đối chiếu bản FINAL)", GREY),
           ("Gộp hai nguồn", f"5 fold × 10 lần, n = {nG}, phân tầng theo lớp × nguồn", NAVY),
           ("Kiểm định ngoài hai chiều", "Học eICU → thử MIMIC  ·  học MIMIC → thử eICU", RED)]
for i, (h_, b_, c_) in enumerate(designs):
    yy = 1.5 + i * 0.95
    rect(sl, 0.49, yy, 6.0, 0.83, LIGHT, MSO_SHAPE.ROUNDED_RECTANGLE); rect(sl, 0.49, yy, 0.09, 0.83, c_)
    text(sl, 0.7, yy + 0.04, 5.7, 0.36, h_, 14, c_, bold=True)
    text(sl, 0.7, yy + 0.42, 5.7, 0.36, b_, 12.5, NAVY)
rows = [["Xử lý mất cân bằng (eICU, M2)", "Recall", "Precision", "XS TB"]]
for r in IMB2:
    rows.append([r["chien_luoc"].replace(" (nhóm chọn)", " ✔"), pc(r["recall"]), pc(r["precision"]) if r["precision"] is not None else "–", f"{r['xac_suat_TB']:.2f}"])
    ev(8, f"Mất cân bằng – {r['chien_luoc']}", f"Recall {pc(r['recall'])}, XS TB {r['xac_suat_TB']:.2f}", "reports/ket_qua/hai_nguon/12_eicu_xu_ly_mat_can_bang.csv", f"chien_luoc='{r['chien_luoc']}'")
table(sl, 6.75, 1.5, 6.1, rows, [3.35, 0.85, 1.0, 0.9], size=12, row_h=0.52, highlight={2: PALE_TEAL})
ev(8, "Tỷ lệ thực eICU", f"{MT['eICU']['ty_le_lop_1']:.2f}", F_MT, "ty_le_lop_1 (eICU)")
text(sl, 6.75, 3.65, 6.1, 0.55, f"Trọng số lớp cho Recall như dời ngưỡng nhưng xác suất TB {IMB2[2]['xac_suat_TB']:.2f} so với tỷ lệ thật {MT['eICU']['ty_le_lop_1']:.2f} → xác suất mất ý nghĩa.", 12, GREY, italic=True)
mets = [("Phân biệt", "AUROC, AUPRC"), ("Phân loại", "Accuracy, Precision,\nRecall, F1"), ("Xác suất", "Calibration, Brier\n(so với P0)")]
for i, (h_, b_) in enumerate(mets):
    x = 6.75 + i * 2.07
    rect(sl, x, 4.35, 1.95, 1.2, PALE_RED, MSO_SHAPE.ROUNDED_RECTANGLE)
    text(sl, x, 4.4, 1.95, 0.35, h_, 13.5, RED, bold=True, align=PP_ALIGN.CENTER)
    text(sl, x, 4.75, 1.95, 0.75, b_.split("\n"), 12, NAVY, align=PP_ALIGN.CENTER, spacing=1.0)
banner(sl, 5.85, "Không SMOTE / undersampling: giữ nguyên tỷ lệ thật để xác suất dự đoán còn đúng mức; chỉ dời ngưỡng phân loại", RED, 14, h=0.55)
text(sl, 0.49, 6.5, 12.3, 0.4, "Chỉ số đánh giá đều tính trên dự đoán ngoài fold (bệnh nhân chưa từng dùng để huấn luyện).", 12, GREY, italic=True)
notes(sl, "[5:00–5:45 · 45 giây] Bước 4 có bốn thiết kế: kiểm định chéo trong eICU là phân tích chính; trong MIMIC để đối chiếu bản cũ; gộp hai nguồn; và kiểm định ngoài hai chiều. "
      "Về mất cân bằng: nếu giữ ngưỡng 0,5 mô hình không bắt được ca nào. Gán trọng số lớp cho Recall tương đương dời ngưỡng, nhưng đẩy xác suất trung bình lên 0,47 "
      "trong khi tỷ lệ thật chỉ 0,11. Vì vậy nhóm giữ nguyên dữ liệu và chỉ dời ngưỡng về tỷ lệ mắc. Đánh giá bằng ba nhóm chỉ số: phân biệt, phân loại và xác suất.")

# ================================================================== 9. KQ1 ROC/PR
SECTION[0] = ("KẾT QUẢ", RED)
sl = base(f"Kết quả 1 – ROC và Precision–Recall (eICU, n = {nE})", "Dự đoán ngoài fold · KTC 95% bootstrap 1 000 lần")
pic(sl, H / "h18_roc_pr_eicu.png", 0.45, 1.55, w=8.9)
rows = [["", "AUROC [KTC 95%]", "AUPRC"]]
for k in ["P0", "M0", "M1", "M2", "M3"]:
    r = EC[k]
    rows.append([k, "0.500" if k == "P0" else f"{r['auroc']:.3f} [{r['auroc_lo']:.2f}–{r['auroc_hi']:.2f}]", f"{r['auprc']:.3f}"])
    ev(9, f"eICU {k}", f"AUROC {r['auroc']:.3f}, AUPRC {r['auprc']:.3f}", F_EC, f"model={k}")
table(sl, 9.6, 1.65, 3.25, rows, [0.6, 1.75, 0.9], size=12, row_h=0.5, bold_first_col=True, highlight={4: PALE_TEAL, 5: PALE_TEAL})
b = J2["eicu_boot"]
ev(9, "ΔAUROC M2 vs M0", f"[{b['M2_dAUROC_vs_M0_lo']:+.3f}; {b['M2_dAUROC_vs_M0_hi']:+.3f}]", "reports/ket_qua/hai_nguon/07_eicu_bootstrap_KTC.csv", "M2_dAUROC_vs_M0_lo/hi")
card(sl, 9.6, 4.8, 3.25, 1.4, "Thêm đặc trưng động", [f"M2 − M0: ΔAUROC [{b['M2_dAUROC_vs_M0_lo']:+.3f}; {b['M2_dAUROC_vs_M0_hi']:+.3f}]", "có xu hướng tốt hơn, chưa chắc chắn"], TEAL, size=11.5, head_size=12.5)
banner(sl, 6.4, f"KTC của AUROC nằm hẳn trên 0.5 → mô hình phân biệt được thật, ở mức khiêm tốn ({EC['M2']['auroc']:.3f}); AUPRC {EC['M2']['auprc']:.2f} so với mức ngẫu nhiên {MT['eICU']['ty_le_lop_1']:.2f}", RED, 13.5)
notes(sl, "[5:45–6:20 · 35 giây] Kết quả trên 839 bệnh nhân eICU. M2 đạt AUROC 0,615, khoảng tin cậy 0,56 đến 0,68, nằm hẳn trên 0,5. "
      "AUPRC 0,15 so với mức ngẫu nhiên 0,11. Thêm đặc trưng động giúp M2 nhỉnh hơn M0, nhưng khoảng tin cậy của chênh lệch vẫn chứa 0.")

# ================================================================== 10. KQ2 confusion
sl = base("Kết quả 2 – Confusion matrix: Accuracy, Precision, Recall",
          f"Ngưỡng = tỷ lệ mắc của dữ liệu huấn luyện (eICU ≈ {MT['eICU']['ty_le_lop_1']:.2f}) · thanh xám = luôn đoán lớp 0")
pic(sl, H / "h20_confusion_hai_nguon.png", 0.45, 1.6, w=5.9)
pic(sl, H / "h21_chi_so_phan_loai_eicu.png", 6.5, 1.55, w=6.35)
for k in ["M0", "M1", "M2", "M3"]:
    c = CF2[KE.format(k)]
    ev(10, f"eICU {k}", f"Acc {pc(c['accuracy'])}, Prec {pc(c['precision'])}, Rec {pc(c['recall'])}, Spec {pc(c['specificity'])}, F1 {c['F1']:.2f}", F_CM2, f"tap=eICU (CV), model={k}")
ev(10, "MIMIC ngoài M2", f"TP {cx['TP']}, FN {cx['FN']}, FP {cx['FP']}, TN {cx['TN']}", F_CM2, "tap=MIMIC (ngoài), model=M2")
ev(10, "Luôn đoán 0 eICU", f"Accuracy {pc(c0['accuracy'])}", F_CM2, "tap=eICU (CV), model=Luôn đoán 0")
text(sl, 0.55, 4.45, 5.8, 1.7, [[("eICU: ", {"bold": True, "color": TEAL}), (f"M2 bắt {c2['TP']}/{eE} ca lớp 1 (Recall {pc(c2['recall'])}), Precision {pc(c2['precision'])}, Accuracy {pc(c2['accuracy'])}", {})],
                                [("MIMIC (ngoài): ", {"bold": True, "color": RED}), (f"Recall {pc(cx['recall'])}, Precision {pc(cx['precision'])}", {})]], 13.5, NAVY, spacing=1.25)
banner(sl, 6.35, f"“Luôn đoán 0” đạt Accuracy {pc(c0['accuracy'])} nhưng Recall 0% → với dữ liệu mất cân bằng phải đọc Recall, Precision, F1", RED, 14, h=0.6)
notes(sl, "[6:20–7:00 · 40 giây] Tại ngưỡng bằng tỷ lệ mắc, M2 bắt được 55 trên 90 ca, Recall 61 phần trăm, Precision 15 phần trăm. "
      "Áp sang MIMIC chưa từng thấy, Recall 54 phần trăm. Đáng chú ý: mô hình luôn đoán lớp 0 có Accuracy 89 phần trăm nhưng không bắt được ca nào — "
      "đó là lý do nhóm không dùng Accuracy làm chỉ số chính.")

# ================================================================== 11. KQ3 calibration + kiểm định ngoài
sl = base("Kết quả 3 – Xác suất có đáng tin? Mô hình có dùng được ở nơi khác?")
pic(sl, H / "h19_calibration_hai_nguon.png", 0.45, 1.45, w=6.75)
pic(sl, H / "h22_auroc_theo_thiet_ke.png", 7.35, 1.45, w=5.5)
for k in ["P0", "M2"]: ev(11, f"Brier eICU {k}", f"{EC[k]['brier']:.4f}", F_EC, f"model={k}: brier")
ev(11, "Ngoài eICU→MIMIC M2", f"AUROC {ng1['auroc']:.2f} [{ng1['auroc_lo']:.2f}–{ng1['auroc_hi']:.2f}], XS TB {ng1['mean_pred']:.2f}", F_NG, "eICU → MIMIC, M2")
ev(11, "Ngoài MIMIC→eICU M2", f"AUROC {ng2['auroc']:.2f} [{ng2['auroc_lo']:.2f}–{ng2['auroc_hi']:.2f}]", F_NG, "MIMIC → eICU, M2")
ev(11, "Gộp M2", f"AUROC {GP['Gộp|M2']['auroc']:.3f}", "reports/ket_qua/hai_nguon/08_gop_hai_nguon_hieu_nang.csv", "pham_vi=Gộp, model=M2")
tiles = [(f"{EC['M2']['brier']:.4f}", f"Brier M2 (eICU)\nP0: {EC['P0']['brier']:.4f} · tốt hơn {EC['M2']['scaled_brier_vs_P0']*100:.1f}%", NAVY),
         (f"{ng1['auroc']:.2f}", f"AUROC eICU → MIMIC\n[{ng1['auroc_lo']:.2f}–{ng1['auroc_hi']:.2f}]", RED),
         (f"{ng1['mean_pred']:.2f} / {MT['MIMIC']['ty_le_lop_1']:.2f}", "XS dự đoán TB / tỷ lệ thật\nkhi sang MIMIC", ORANGE),
         (f"{GP['Gộp|M2']['auroc']:.2f}", f"AUROC gộp\n{nG} BN", TEAL)]
for i, (num, lab, col) in enumerate(tiles):
    tile(sl, 0.49 + i * 3.1, 4.85, 2.95, 1.35, num, lab, col, 24, 11.5)
banner(sl, 6.38, "Trong cùng nguồn: xác suất đúng mức · Sang bệnh viện khác: giữ được khả năng phân biệt, nhưng cần hiệu chỉnh lại xác suất", NAVY, 13.5, h=0.6)
notes(sl, "[7:00–7:45 · 45 giây] Bên trái: trong eICU, đường hiệu chuẩn bám đường chéo, tức xác suất đúng mức; nhưng Brier chỉ tốt hơn P0 chưa tới 1 phần trăm — "
      "nhóm nói thẳng điều này. Bên phải: học từ 839 bệnh nhân eICU rồi thử trên 64 bệnh nhân MIMIC, AUROC vẫn 0,62. Chiều ngược lại, học từ 64 người thì kém hơn. "
      "Khi chuyển nguồn, mô hình dự đoán trung bình 0,11 trong khi tỷ lệ thật ở MIMIC là 0,20, nên cần hiệu chỉnh lại xác suất.")

# ================================================================== 12. KQ4 yếu tố nguy cơ
SECTION[0] = ("BƯỚC 5 · DIỄN GIẢI", GREY)
sl = base("Kết quả 4 – Yếu tố nguy cơ: hồi quy logistic đa biến",
          ev(12, "EPV", f"{nG} BN gộp, {EPV['su_kien']} ca lớp 1 · {EPV['tham_so']} biến (~{EPV['EPV']:.0f} ca/biến) · nội suy đa lần m = 20, gộp theo quy tắc Rubin", "reports/ket_qua/hai_nguon/so_lieu_hai_nguon.json", "epv"))
pic(sl, H / "h24_forest_da_bien_gop.png", 0.45, 1.6, w=8.3)
for r in AO.itertuples():
    ev(12, f"aOR {r.ten}", f"{r.OR:.2f} [{r.lo:.2f}; {r.hi:.2f}], p={r.p:.3f}", "reports/ket_qua/hai_nguon/15_yeu_to_nguy_co_da_bien_gop_MI20.csv", f"bien={r.bien}")
card(sl, 8.95, 1.6, 3.9, 4.6, "Đọc kết quả", [f"Tuổi: mỗi 10 năm, odds ×{age.OR:.2f} (p = {age.p:.3f})",
     f"ΔMAP: MAP 12h sau cao hơn 10 mmHg → odds ×{dm.OR:.2f} (p = {dm.p:.3f}); MAP giảm dần là dấu hiệu nguy cơ",
     "Dao động MAP, nhịp tim: gần ý nghĩa (p ≈ 0.07)", "Vận mạch, lactate, BUN: chưa có ý nghĩa sau hiệu chỉnh", "Liên quan thống kê, không phải nhân quả"], TEAL, size=12.5)
banner(sl, 6.4, "Tuổi cao và MAP giảm dần trong 24 giờ đầu là hai yếu tố liên quan độc lập với tăng SCr", RED, 15)
notes(sl, "[7:45–8:30 · 45 giây] Đây là câu trả lời cho tên đề tài. Với 103 ca, nhóm đủ dữ liệu đưa cả 9 biến cùng biến nguồn vào một mô hình đa biến, "
      "xử lý thiếu bằng nội suy đa lần 20 bộ. Hai yếu tố có ý nghĩa: tuổi, mỗi 10 năm tăng odds khoảng 28 phần trăm; và xu hướng MAP — "
      "MAP ở 12 giờ sau thấp hơn 12 giờ đầu thì nguy cơ cao hơn. Đây là liên quan thống kê, không phải quan hệ nhân quả.")

# ================================================================== 13. So sánh + cỡ mẫu
SECTION[0] = ("SO SÁNH", GREY)
sl = base("So sánh với nghiên cứu đã công bố: khoảng cách đến từ đâu?")
pic(sl, H / "h25_so_sanh_nghien_cuu_hai_nguon.png", 0.45, 1.45, w=6.2)
pic(sl, H / "h23_duong_cong_hoc.png", 6.75, 1.45, w=6.1)
for r in lit.itertuples():
    ev(13, f"Đối chiếu {r.nghien_cuu}", f"n={r.n_benh_nhan}, AUROC {r.auroc}", "data/reference/nghien_cuu_doi_chieu.csv", r.nguon)
ev(13, "Đường cong học M2", ", ".join(f"{int(a)}:{b:.3f}" for a, b in zip(t2.n_train, t2.auroc)), "reports/ket_qua/hai_nguon/14_duong_cong_hoc_tom_tat.csv", "model=M2: n_train, auroc")
z = lit.iloc[0]
text(sl, 0.55, 5.2, 6.0, 1.0, [[("Gần nhất: ", {"bold": True, "color": NAVY}), (f"Zimmerman 2019, cùng thiết kế, {fmt(z.n_benh_nhan)} BN MIMIC-III, logistic AUROC {z.auroc_logistic:.2f}", {})],
                               [("Nhóm: ", {"bold": True, "color": TEAL}), (f"{nG} BN, ít hơn khoảng 18–330 lần, AUROC {GP['Gộp|M2']['auroc']:.2f}", {})]], 12.5, NAVY, spacing=1.15)
text(sl, 6.85, 5.2, 6.0, 1.0, [[("Đường cong học: ", {"bold": True, "color": TEAL}), (f"64 BN → AUROC {t2.auroc.iloc[0]:.2f}; {int(t2.n_train.iloc[-1])} BN → {t2.auroc.iloc[-1]:.2f}, vẫn đang tăng", {})],
                               [("→ ", {"bold": True, "color": RED}), ("thiếu dữ liệu là nguyên nhân chính, không phải lỗi phương pháp", {})]], 12.5, NAVY, spacing=1.15)
banner(sl, 6.38, "AUROC thấp hơn nghiên cứu lớn do cỡ mẫu và nhãn chỉ dựa trên SCr; hiệu năng còn tăng khi thêm dữ liệu", GREY, 14, h=0.58)
notes(sl, "[8:30–9:10 · 40 giây] So với các nghiên cứu đã công bố, AUROC của nhóm thấp hơn. Nghiên cứu gần nhất là Zimmerman 2019, cùng thiết kế, gần 24 nghìn bệnh nhân, "
      "logistic đạt 0,78. Biểu đồ bên phải giải thích khoảng cách: với 64 bệnh nhân AUROC chỉ 0,56, với 671 bệnh nhân lên 0,62 và vẫn đang tăng. "
      "Nghĩa là nguyên nhân chính là cỡ mẫu, không phải phương pháp.")

# ================================================================== 14. Ưu/nhược + kết luận
SECTION[0] = None
sl = base("Ưu điểm, hạn chế và kết luận")
rows = [["Khía cạnh", "Cách làm phổ biến", "Nhóm 6", "Lợi ích"],
        ["Kiểm định", "Chia train/test 1 lần", "CV lặp + kiểm định ngoài 2 chiều", "Biết mô hình dùng được nơi khác"],
        ["Mất cân bằng", "SMOTE / undersampling 1:1", "Giữ tỷ lệ, dời ngưỡng", "Xác suất đúng mức thực tế"],
        ["Mốc so sánh", "So các mô hình với nhau", "Thêm đối chứng P0", "Biết có hơn “đoán mò” không"],
        ["Rò rỉ dữ liệu", "Tiền xử lý trên toàn bộ dữ liệu", "Mọi bước fit trong fold train", "Không lạc quan giả"],
        ["Chỉ số", "AUROC, Accuracy", "+ AUPRC, calibration, Brier", "Hợp dữ liệu mất cân bằng"]]
table(sl, 0.49, 1.45, 12.36, rows, [1.8, 3.2, 3.7, 3.66], size=12.5, row_h=0.44, bold_first_col=True)
ev(14, "Ưu/nhược", "định tính", "docs/05_STATISTICAL_ANALYSIS_PLAN.md", "quy ước phân tích")
card(sl, 0.49, 4.25, 4.0, 2.0, "Kết luận", [f"{nG} BN, 2 nguồn độc lập", f"M2: AUROC {EC['M2']['auroc']:.3f} (eICU), {ng1['auroc']:.2f} (ngoài)", "Yếu tố: tuổi, MAP giảm dần"], TEAL, size=12.5, head_size=14)
card(sl, 4.67, 4.25, 4.0, 2.0, "Hạn chế", [f"Chỉ {eG} ca lớp 1", "Nhãn chỉ dựa trên SCr", "Lactate thiếu nhiều (eICU)", "Brier chỉ hơn P0 < 1%"], RED, size=12.5, head_size=14)
card(sl, 8.85, 4.25, 4.0, 2.0, "Hướng phát triển", ["MIMIC-IV, eICU đầy đủ", "Nhãn KDIGO đủ: SCr + nước tiểu + RRT", "Thử XGBoost khi đủ dữ liệu"], NAVY, size=12.5, head_size=14)
banner(sl, 6.42, "Đóng góp chính: một quy trình đánh giá trung thực, kiểm định trên hai nguồn độc lập và chạy lại được hoàn toàn", NAVY, 14, h=0.5)
notes(sl, "[9:10–10:00 · 50 giây] Tóm lại, điểm mạnh của nhóm nằm ở cách đánh giá: kiểm định ngoài hai chiều, có đối chứng P0, giữ nguyên tỷ lệ lớp, chống rò rỉ, "
      "và báo đủ chỉ số. Kết quả: AUROC khoảng 0,62 cả trong và ngoài nguồn; tuổi và MAP giảm dần là yếu tố liên quan. "
      "Hạn chế lớn nhất là cỡ mẫu và nhãn chỉ dựa trên creatinine. Hướng tiếp theo là dữ liệu đầy đủ và nhãn KDIGO đủ ba tiêu chí. Nhóm xin cảm ơn thầy và các bạn đã lắng nghe.")

# ================================================================== 15. Tài liệu tham khảo (dự phòng)
sl = base("Tài liệu tham khảo và minh chứng")
refs = ["[1] Johnson A. et al. MIMIC-IV Clinical Database Demo (v2.2). PhysioNet, 2023. doi:10.13026/dp1f-ex47",
        "[2] Johnson A., Pollard T., Badawi O., Raffa J. eICU Collaborative Research Database Demo (v2.0.1). PhysioNet, 2021. doi:10.13026/4mxk-na84",
        "[3] Pollard T.J. et al. The eICU Collaborative Research Database, a freely available multi-center database for critical care research. Sci Data. 2018;5:180178.",
        "[4] KDIGO AKI Work Group. KDIGO Clinical Practice Guideline for Acute Kidney Injury. Kidney Int Suppl. 2012;2(1):1–138.",
        "[5] Zimmerman L.P. et al. Early prediction of acute kidney injury following ICU admission using a multivariate panel of physiological measurements. BMC Med Inform Decis Mak. 2019;19(Suppl 1):16.",
        "[6] Qian Q. et al. Prediction Models for AKI in ICU: A Comparative Study. Int J Gen Med. 2021;14:623–632.",
        "[7] Koyner J.L. et al. The Development of a Machine Learning Inpatient AKI Prediction Model. Crit Care Med. 2018;46(7):1070–1077.",
        "[8] Mohamadlou H. et al. Prediction of AKI With a Machine Learning Algorithm Using EHR Data. Can J Kidney Health Dis. 2018;5.",
        "[9] Collins G.S. et al. TRIPOD Statement. BMJ 2015;350:g7594.   [10] Rubin D.B. Multiple Imputation for Nonresponse in Surveys. Wiley, 1987."]
text(sl, 0.6, 1.45, 12.2, 4.4, refs, 12.5, NAVY, spacing=1.15)
rect(sl, 0.49, 5.85, 12.36, 1.05, LIGHT, MSO_SHAPE.ROUNDED_RECTANGLE)
text(sl, 0.7, 5.9, 12.0, 0.95, [[("Minh chứng: ", {"bold": True, "color": RED}), ("mọi con số trên slide ↔ file nguồn trong claims/MINH_CHUNG_SLIDE_BAO_CAO.csv", {})],
     [("Chạy lại: ", {"bold": True, "color": RED}), ("notebooks/01 → 07 theo README (repo GitHub của nhóm)", {})]], 12.5, NAVY, spacing=1.2)
notes(sl, "Slide dự phòng, không trình bày; dùng khi hội đồng hỏi về nguồn.")

# ================================================================== 16. Phụ lục (dự phòng): giả định, cỡ mẫu, công bằng
BS = ROOT / "reports" / "ket_qua" / "bo_sung"
JB = json.load(open(BS / "so_lieu_bo_sung.json", encoding="utf-8"))
lm = pd.read_csv(BS / "02_kiem_dinh_little_mcar.csv", encoding="utf-8-sig").iloc[0]
btp = pd.read_csv(BS / "04_box_tidwell.csv", encoding="utf-8-sig").p.min()
vmax = pd.read_csv(BS / "05_vif.csv", encoding="utf-8-sig").VIF_max_qua_20_bo.max()
rl = pd.read_csv(BS / "08_co_mau_riley_2020.csv", encoding="utf-8-sig").iloc[0]
dtt = pd.read_csv(BS / "09_OR_phat_hien_duoc_alpha005_luc080.csv", encoding="utf-8-sig").set_index(["pham_vi", "bien"])
fa = pd.read_csv(BS / "10_cong_bang_phan_nhom.csv", encoding="utf-8-sig").set_index(["phan_nhom", "muc"])
lt, ge = fa.loc[("Nhóm tuổi", "<65")], fa.loc[("Nhóm tuổi", "≥65")]
hl = JB["gia_dinh"]["hosmer_lemeshow"]
F_BS = "reports/ket_qua/bo_sung/"
sl = base("Phụ lục – Giả định, cỡ mẫu và công bằng (bổ sung theo sổ tay học phần)")
pic(sl, H / "h27_cong_bang_phan_nhom.png", 0.45, 1.45, w=7.2)
ev(16, "Little MCAR (gộp)", f"d²={lm.d2:.1f}, df={int(lm.df)}, p<0.001", F_BS + "02_kiem_dinh_little_mcar.csv", "pham_vi=Gộp, 9 biến")
ev(16, "Box–Tidwell p nhỏ nhất", f"{btp:.2f}", F_BS + "04_box_tidwell.csv", "min(p)")
ev(16, "VIF lớn nhất", f"{vmax:.2f}", F_BS + "05_vif.csv", "max(VIF_max_qua_20_bo)")
ev(16, "Hosmer–Lemeshow p", f"{hl['p_trung_vi']:.2f}", F_BS + "so_lieu_bo_sung.json", "gia_dinh.hosmer_lemeshow.p_trung_vi")
ev(16, "Riley n cần", f"{int(rl.n_can)} BN ({int(rl.su_kien_can)} ca)", F_BS + "08_co_mau_riley_2020.csv", "dòng 1: n_can, su_kien_can")
ev(16, "OR phát hiện được (tuổi, gộp)", f"{dtt.loc[('Gộp', 'age_per10')].OR_nho_nhat_phat_hien_duoc:.2f}", F_BS + "09_OR_phat_hien_duoc_alpha005_luc080.csv", "Gộp, age_per10")
ev(16, "Recall <65 / ≥65", f"{lt.recall:.2f} / {ge.recall:.2f}", F_BS + "10_cong_bang_phan_nhom.csv", "Nhóm tuổi: recall")
card(sl, 7.85, 1.45, 5.0, 1.55, "Dữ liệu khuyết", [f"Little: p < 0.001 → không MCAR", "Lactate đo có chủ đích (MAR) → nội suy đa lần, không dùng ca đầy đủ"], TEAL, size=12, head_size=13.5)
card(sl, 7.85, 3.1, 5.0, 1.55, "Giả định logistic (aOR)", [f"Box–Tidwell: p ≥ {btp:.2f} · VIF ≤ {vmax:.2f}", f"Hosmer–Lemeshow p = {hl['p_trung_vi']:.2f} · bỏ 1% điểm ảnh hưởng: kết luận giữ nguyên"], NAVY, size=12, head_size=13.5)
card(sl, 7.85, 4.75, 5.0, 1.5, "Cỡ mẫu (Riley 2020; α 0.05, lực 0.80)", [f"Cần ~{int(rl.n_can)} BN ({int(rl.su_kien_can)} ca); có {nG} ({eG})",
     f"Phát hiện được OR ≥ {dtt.loc[('Gộp', 'age_per10')].OR_nho_nhat_phat_hien_duoc:.2f}/10 năm tuổi; vận mạch chỉ ≥ {dtt.loc[('Gộp', 'vasopressor_recorded_first24h')].OR_nho_nhat_phat_hien_duoc:.2f}"], ORANGE, size=12, head_size=13.5)
banner(sl, 6.38, f"AUROC như nhau giữa các nhóm, nhưng ở ngưỡng chung Recall < 65 tuổi chỉ {lt.recall:.2f} so với {ge.recall:.2f} ở nhóm ≥ 65", RED, 13.5, h=0.6)
notes(sl, "Slide dự phòng, dùng khi hội đồng hỏi về giả định, cỡ mẫu hoặc công bằng. Chi tiết: docs/02, docs/05, docs/07 và notebook 06.")

slide_dir = ROOT / "reports" / "slide"
slide_dir.mkdir(parents=True, exist_ok=True)
prs.save(slide_dir / "Slide_bao_cao_cuoi_ky_AKI_ICU.pptx")
with open(ROOT / "claims" / "MINH_CHUNG_SLIDE_BAO_CAO.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=list(EVID[0].keys())); w.writeheader(); w.writerows(EVID)
print("Đã tạo", len(prs.slides._sldIdLst), "slide;", len(EVID), "dòng minh chứng")
