// tao_bai_bao.js — Dựng bài báo (khuôn IEEE hội nghị, A4, hai cột, tiếng Việt) theo form hai bài mẫu của bộ môn.
// Chạy sau notebooks/src/so_lieu_bai_bao.py:   node notebooks/src/tao_bai_bao.js
// Mọi con số đọc từ reports/ket_qua/so_lieu_bai_bao.json (minh chứng: MINH_CHUNG_BAI_BAO.csv). Hình: reports/hinh/bai_bao/.
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, ImageRun, Table, TableRow, TableCell, AlignmentType, WidthType, BorderStyle,
  SectionType, LevelFormat, Math: OMath, MathRun, MathFraction, MathSuperScript, MathSubScript, MathSum, VerticalAlign, ExternalHyperlink,
} = require("docx");

const ROOT = path.resolve(__dirname, "..", "..");
const O = JSON.parse(fs.readFileSync(path.join(ROOT, "reports", "ket_qua", "so_lieu_bai_bao.json"), "utf8"));
const IMG = (f) => fs.readFileSync(path.join(ROOT, "reports", "hinh", "bai_bao", f));
const nb = (n) => String(n).replace(/\B(?=(\d{3})+(?!\d))/g, " "); // 1 841
const FONT = "Times New Roman";
const COLW = 5040; // độ rộng một cột (88.9 mm)

// ---------------------------------------------------------------- văn bản có định dạng **đậm**, __nghiêng__
function runs(s, base = {}) {
  const out = [];
  const re = /(\*\*[^*]+\*\*|__[^_]+__)/g;
  let last = 0, m;
  while ((m = re.exec(s)) !== null) {
    if (m.index > last) out.push(new TextRun({ text: s.slice(last, m.index), font: FONT, ...base }));
    const t = m[0];
    if (t.startsWith("**")) out.push(new TextRun({ text: t.slice(2, -2), font: FONT, bold: true, ...base }));
    else out.push(new TextRun({ text: t.slice(2, -2), font: FONT, italics: true, ...base }));
    last = m.index + t.length;
  }
  if (last < s.length) out.push(new TextRun({ text: s.slice(last), font: FONT, ...base }));
  return out;
}
const P = (s, o = {}) => new Paragraph({ children: runs(s, { size: 20 }), alignment: AlignmentType.JUSTIFIED,
  indent: { firstLine: o.noIndent ? 0 : 288 }, spacing: { after: 60, line: 240 }, ...o.p });
const H1 = (s) => new Paragraph({ children: [new TextRun({ text: s, font: FONT, size: 20 })], alignment: AlignmentType.CENTER,
  spacing: { before: 200, after: 100 }, keepNext: true });
const H2 = (s) => new Paragraph({ children: [new TextRun({ text: s, font: FONT, size: 20, italics: true })], alignment: AlignmentType.LEFT,
  spacing: { before: 120, after: 60 }, keepNext: true });
const BUL = (s) => new Paragraph({ children: runs(s, { size: 20 }), alignment: AlignmentType.JUSTIFIED, numbering: { reference: "bul", level: 0 }, spacing: { after: 40 } });
const NUM = (s) => new Paragraph({ children: runs(s, { size: 20 }), alignment: AlignmentType.JUSTIFIED, numbering: { reference: "num", level: 0 }, spacing: { after: 40 } });
const CAP = (s) => new Paragraph({ children: runs(s, { size: 16 }), alignment: AlignmentType.CENTER, spacing: { before: 40, after: 160 } });
const TCAP = (s) => new Paragraph({ children: runs(s, { size: 16 }), alignment: AlignmentType.CENTER, spacing: { before: 120, after: 60 }, keepNext: true });
function FIG(file, wpx, hpx, cap) {
  return [new Paragraph({ children: [new ImageRun({ type: "png", data: IMG(file), transformation: { width: wpx, height: hpx } })],
    alignment: AlignmentType.CENTER, spacing: { before: 120, after: 0 }, keepNext: true }), CAP(cap)];
}
function EQ(children, label) {
  return new Paragraph({ children: [new OMath({ children }), new TextRun({ text: label ? `\t(${label})` : "", font: FONT, size: 20 })],
    alignment: AlignmentType.CENTER, spacing: { before: 60, after: 80 }, tabStops: [{ type: "right", position: COLW }] });
}
const MR = (t) => new MathRun(t);
const FR = (a, b) => new MathFraction({ numerator: [MR(a)], denominator: [MR(b)] });

// ---------------------------------------------------------------- bảng kiểu IEEE (kẻ ngang)
const LINE = { style: BorderStyle.SINGLE, size: 6, color: "000000" };
const NONE = { style: BorderStyle.NONE, size: 0, color: "FFFFFF" };
function TBL(cap, head, rows, widths, opt = {}) {
  const tot = widths.reduce((a, b) => a + b, 0);
  const W = widths.map((w) => Math.round((w * COLW) / tot));
  W[W.length - 1] += COLW - W.reduce((a, b) => a + b, 0);
  const mk = (cells, i, isHead) => new TableRow({ cantSplit: true, tableHeader: isHead, children: cells.map((c, j) => new TableCell({
    width: { size: W[j], type: WidthType.DXA }, margins: { top: 20, bottom: 20, left: 50, right: 50 },
    verticalAlign: VerticalAlign.CENTER,
    borders: { top: isHead ? LINE : NONE, bottom: isHead || i === rows.length - 1 ? LINE : NONE, left: NONE, right: NONE },
    children: [new Paragraph({ alignment: j === 0 ? AlignmentType.LEFT : AlignmentType.CENTER,
      children: runs(String(c), { size: 16, bold: isHead || (opt.boldRows || []).includes(i) }) })] })) });
  return [TCAP(cap), new Table({ width: { size: COLW, type: WidthType.DXA }, columnWidths: W,
    rows: [mk(head, -1, true), ...rows.map((r, i) => mk(r, i, false))] }),
    new Paragraph({ children: opt.note ? runs(opt.note, { size: 14, italics: true }) : [], spacing: { before: 30, after: 140 }, alignment: AlignmentType.LEFT })];
}

// ---------------------------------------------------------------- số liệu
const EC = O.EC, CM = O.CM, NG = O.NG, GP = O.GP, LC = O.LC, DN = O.DN, A = O.AOR;
const g1 = NG["eICU → MIMIC|M2"], g2 = NG["MIMIC → eICU|M2"];
const lit = O.LIT;
const litBy = (s) => lit.find((r) => r.nc.startsWith(s));
const Z = litBy("Zimmerman"), Q = litBy("Qian"), K = litBy("Koyner"), Mo = litBy("Mohamadlou");

// ---------------------------------------------------------------- tiêu đề + tác giả (một cột)
const title = new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 240 },
  children: [new TextRun({ text: "Phân tích các yếu tố nguy cơ dẫn đến tổn thương thận cấp tính ở bệnh nhân ICU bằng hồi quy đa biến và kiểm chuẩn mô hình", font: FONT, size: 44 })] });
const AUTH = [
  ["Trần Anh Vũ", "vu.trananh@hust.edu.vn"],
  ["Hoàng Quang Huy", "huy.hoangquang@hust.edu.vn"],
  ["Phạm Văn Bình", "binh.pv2414475@sis.hust.edu.vn"],
  ["Nguyễn Đình Đạo", "dao.nd2414478@sis.hust.edu.vn"],
];
const PAGEW = 10280;
const authTable = new Table({ width: { size: PAGEW, type: WidthType.DXA }, columnWidths: [2570, 2570, 2570, 2570],
  borders: { top: NONE, bottom: NONE, left: NONE, right: NONE, insideHorizontal: NONE, insideVertical: NONE },
  rows: [new TableRow({ children: AUTH.map(([n, e]) => new TableCell({ width: { size: 2570, type: WidthType.DXA },
    borders: { top: NONE, bottom: NONE, left: NONE, right: NONE },
    children: [
      new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ text: n, font: FONT, size: 22 })] }),
      new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ text: "Trường Điện – Điện tử", font: FONT, size: 18, italics: true })] }),
      new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ text: "Đại học Bách khoa Hà Nội", font: FONT, size: 18, italics: true })] }),
      new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ text: "Hà Nội, Việt Nam", font: FONT, size: 18 })] }),
      new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ text: e, font: FONT, size: 17 })] }),
    ] })) })] });

// ---------------------------------------------------------------- nội dung hai cột
const body = [];
const add = (...x) => x.flat().forEach((e) => body.push(e));

add(new Paragraph({ alignment: AlignmentType.JUSTIFIED, spacing: { after: 80 }, children: [
  new TextRun({ text: "Tóm tắt—", font: FONT, size: 18, bold: true, italics: true }),
  new TextRun({ font: FONT, size: 18, bold: true, text:
    `Tổn thương thận cấp (AKI) xảy ra ở hơn một nửa số bệnh nhân hồi sức tích cực (ICU) và liên quan đến tăng tử vong. Nghiên cứu này dự báo tín hiệu tăng creatinine huyết thanh (SCr) trong giờ 24–72 từ dữ liệu 24 giờ đầu nằm ICU, kiểm chuẩn mô hình và xác định các yếu tố nguy cơ độc lập bằng hồi quy logistic đa biến. Dữ liệu gồm ${O.nG} bệnh nhân từ hai cơ sở dữ liệu mở độc lập: MIMIC-IV Demo (${O.nM} bệnh nhân, một bệnh viện) và eICU-CRD Demo (${O.nE} bệnh nhân, ${O.E_benh_vien_phan_tich} bệnh viện); ${O.eG} ca (${O.prevG}) thuộc lớp dương tính, tỷ lệ mất cân bằng khoảng ${Math.round(+O.ratioG)}:1. Chín đặc trưng (sáu tĩnh và ba động mô tả dao động, xu hướng huyết động) được đưa vào bốn mô hình hồi quy logistic có phạt L2 và so sánh với mô hình đối chứng chỉ dự đoán tỷ lệ mắc. Mọi bước tiền xử lý chỉ học trên phần huấn luyện của kiểm định chéo phân tầng lặp lại; mất cân bằng lớp được xử lý bằng dời ngưỡng thay vì lấy mẫu lại. Trên eICU, mô hình tốt nhất đạt AUROC ${EC.M2.auroc} (KTC 95% ${EC.M2.lo}–${EC.M2.hi}), Recall ${CM.M2.rec} và Precision ${CM.M2.prec}; kiểm định ngoài sang MIMIC đạt AUROC ${g1.auroc} nhưng xác suất bị đánh giá thấp. Tuổi (aOR ${A.age_per10.or} mỗi 10 năm) và huyết áp trung bình giảm dần trong 24 giờ đầu (aOR ${A.map_change_second_vs_first.or} mỗi 10 mmHg tăng) là các yếu tố liên quan độc lập. Đường cong học cho thấy hiệu năng còn tăng theo cỡ mẫu.` }),
] }));
add(new Paragraph({ alignment: AlignmentType.JUSTIFIED, spacing: { after: 120 }, children: [
  new TextRun({ text: "Keywords—", font: FONT, size: 18, bold: true, italics: true }),
  new TextRun({ text: "Tổn thương thận cấp, ICU, hồi quy logistic, kiểm định ngoài, hiệu chuẩn, mất cân bằng lớp, MIMIC-IV, eICU.", font: FONT, size: 18, bold: true, italics: true }),
] }));

// ================================================================ I
add(H1("I. GIỚI THIỆU"));
add(P(`Tổn thương thận cấp (acute kidney injury, AKI) là biến chứng thường gặp ở bệnh nhân nằm hồi sức tích cực (ICU). Nghiên cứu đa quốc gia AKI-EPI trên 1 802 bệnh nhân ICU ghi nhận AKI theo tiêu chuẩn KDIGO ở 57.3% số bệnh nhân trong tuần đầu nằm ICU [1]. KDIGO định nghĩa AKI dựa trên tăng creatinine huyết thanh (SCr), giảm lượng nước tiểu hoặc cần lọc máu [2]. Vì tăng SCr thường xuất hiện muộn so với tổn thương thật, một mô hình cảnh báo sớm từ dữ liệu sẵn có trong ngày đầu có thể giúp bác sĩ chú ý hơn đến nhóm nguy cơ cao.`));
add(P(`Nhiều nghiên cứu học máy đã báo cáo AUROC từ 0.80 đến trên 0.90 cho bài toán dự báo AKI [3]–[6]. Tuy nhiên, tổng quan hệ thống của Christodoulou và cộng sự cho thấy học máy không vượt trội hồi quy logistic khi so sánh ở nguy cơ sai lệch thấp, và 79% nghiên cứu không đánh giá hiệu chuẩn (calibration) [7]. Hiệu chuẩn kém có thể làm xác suất dự đoán gây hiểu lầm khi dùng cho quyết định lâm sàng [8]. Các kỹ thuật cân bằng lớp như lấy mẫu dưới (undersampling) hay SMOTE làm xác suất của lớp thiểu số bị ước lượng quá cao mà không cải thiện AUROC [9]. Ngoài ra, nhiều nghiên cứu chỉ chia tập huấn luyện/kiểm tra một lần trong cùng một nguồn dữ liệu.`));
add(P(`Bài báo này xây dựng và kiểm chuẩn mô hình dự báo tín hiệu tăng SCr trên hai cơ sở dữ liệu ICU mở, độc lập với nhau. Các đóng góp chính gồm:`));
add(BUL(`Một quy trình xây dựng cohort và nhãn dùng chung cho MIMIC-IV Demo và eICU-CRD Demo, thu được ${O.nG} bệnh nhân với ${O.eG} ca dương tính.`));
add(BUL(`Một quy trình đánh giá không rò rỉ dữ liệu, có mô hình đối chứng P0, xử lý mất cân bằng bằng dời ngưỡng và báo cáo đủ các chỉ số phân biệt, phân loại và hiệu chuẩn.`));
add(BUL(`Kiểm định ngoài hai chiều giữa hai nguồn và phân tích đường cong học để giải thích ảnh hưởng của cỡ mẫu.`));
add(BUL(`Ước lượng tỷ số odds hiệu chỉnh (aOR) của các yếu tố nguy cơ bằng hồi quy logistic đa biến với nội suy đa lần.`));

// ================================================================ II
add(H1("II. CÔNG VIỆC LIÊN QUAN"));
add(P(`Zimmerman và cộng sự [3] dùng dữ liệu ngày đầu ICU của ${nb(Z.n)} bệnh nhân MIMIC-III để dự báo AKI ở ngày thứ 2–3, thiết kế gần nhất với đề tài này. Hồi quy logistic đạt AUROC ${Z.auc_lr}, mạng nơ-ron nhiều lớp đạt ${Z.auc}, đánh giá bằng kiểm định chéo 5 phần lặp 10 lần và nội suy MICE. Qian và cộng sự [4] so sánh sáu mô hình trên ${nb(Q.n)} bệnh nhân MIMIC-III; LightGBM đạt AUROC ${Q.auc} trong khi logistic đạt ${Q.auc_lr}, nhưng dữ liệu được chia 80/20 một lần và lấy mẫu dưới về tỷ lệ 1:1.`));
add(P(`Koyner và cộng sự [5] phát triển mô hình gradient boosting trên ${nb(K.n)} bệnh nhân nội trú tại Đại học Chicago, đạt AUROC ${K.auc} cho AKI KDIGO giai đoạn 2 trong 24 giờ. Mohamadlou và cộng sự [6] dùng cây tăng cường trên dữ liệu bệnh án điện tử của hai trung tâm (khoảng ${nb(Mo.n)} bệnh nhân), AUROC ${Mo.auc}. Các nghiên cứu này có cỡ mẫu lớn hơn nhiều so với dữ liệu demo mở, nhưng phần lớn không báo cáo hiệu chuẩn và không kiểm định trên một nguồn độc lập. Nghiên cứu này không nhằm vượt các con số trên mà tập trung vào cách đánh giá trung thực khi dữ liệu hạn chế.`));

// ================================================================ III
add(H1("III. DỮ LIỆU VÀ PHƯƠNG PHÁP"));
add(P(`Quy trình gồm năm bước (Hình 1): (1) xây dựng cohort và nhãn, (2) trích xuất đặc trưng, (3) huấn luyện mô hình, (4) đánh giá và kiểm chuẩn, (5) diễn giải yếu tố nguy cơ.`));
add(FIG("hinh1_quy_trinh_phuong_phap.png", 300, 409, "Hình 1. Sơ đồ quy trình của phương pháp đề xuất."));

add(H2("A. Nguồn dữ liệu"));
add(P(`Hai nguồn đều là bản demo mở trên PhysioNet, giấy phép ODbL. **MIMIC-IV Clinical Database Demo v2.2** [10] gồm ${O.M_n_patients} bệnh nhân với ${O.M_n_icu_stays} lượt nằm ICU tại một bệnh viện ở Boston. **eICU Collaborative Research Database Demo v2.0.1** [11], [12] gồm ${nb(O.E_goc_benh_nhan)} bệnh nhân với ${nb(O.E_goc_luot_ICU)} lượt nằm ICU từ ${O.E_goc_benh_vien} mã bệnh viện tại Hoa Kỳ trong giai đoạn 2014–2015. Mã băm SHA256 của các bảng eICU được đối chiếu với danh sách do PhysioNet công bố trước khi dùng. Hai nguồn thuộc hai hệ thống bệnh viện khác nhau (bệnh viện của MIMIC không nằm trong eICU), do đó có thể dùng để kiểm định ngoài.`));
add(TBL("Bảng 1. Hai nguồn dữ liệu trước và sau làm sạch",
  ["Nguồn", "Dữ liệu gốc", "Sau làm sạch", "Lớp 1"],
  [["MIMIC-IV Demo", `${O.M_n_patients} BN, ${O.M_n_icu_stays} lượt ICU, 1 BV`, `${O.nM} BN`, `${O.eM} (${O.prevM})`],
   ["eICU-CRD Demo", `${nb(O.E_goc_benh_nhan)} BN, ${nb(O.E_goc_luot_ICU)} lượt ICU, ${O.E_goc_benh_vien} BV`, `${O.nE} BN`, `${O.eE} (${O.prevE})`],
   ["Gộp", "", `${O.nG} BN`, `${O.eG} (${O.prevG})`]],
  [1.15, 2.1, 0.95, 0.9], { boldRows: [2], note: "BN: bệnh nhân; BV: bệnh viện." }));

add(H2("B. Xây dựng cohort và nhãn"));
add(P(`Tiêu chí chọn giống nhau ở hai nguồn: bệnh nhân từ 18 tuổi, nằm ICU ít nhất 24 giờ, chỉ lấy lượt ICU đầu tiên. Mốc dự báo đặt tại giờ 24 sau khi vào ICU. Đặc trưng X chỉ lấy trong giờ 0–24; nhãn Y xác định trong giờ 24–72. Một bệnh nhân thuộc **lớp 1** nếu trong giờ 24–72 có SCr tăng ≥ 0.3 mg/dL so với giá trị nhỏ nhất trong 48 giờ trước đó, hoặc ≥ 1.5 lần giá trị nhỏ nhất trong 7 ngày trước đó (thành phần creatinine của KDIGO [2]); ngược lại thuộc **lớp 0**. Bệnh nhân đã có tín hiệu tăng SCr trước giờ 24 bị loại vì đã mắc, bệnh nhân không có xét nghiệm SCr trong giờ 24–72 bị loại vì không xác định được nhãn.`));
add(P(`Ở MIMIC, từ ${O.M_n_icu_stays} lượt ICU còn ${O.M_n_adult_icu24h_stays} lượt đủ tuổi và thời gian, ${O.M_n_screened_first_icu} bệnh nhân sau khi lấy lượt đầu; loại ${O.M_n_early_scr_signal} ca tăng SCr sớm và ${O.M_n_missing_followup} ca thiếu SCr, còn ${O.nM} bệnh nhân. Ở eICU, ${nb(O.E_loc_sau_tuoi_18)} bệnh nhân đủ tuổi, ${nb(O.E_loc_sau_ICU_24h)} bệnh nhân nằm ICU ≥ 24 giờ; loại ${O.E_loc_tang_som_truoc_24h} ca tăng SCr sớm và ${O.E_loc_thieu_SCr_24_72h} ca thiếu SCr, còn ${O.nE} bệnh nhân từ ${O.E_benh_vien_phan_tich} bệnh viện.`));
add(P(`Các bước làm sạch chính: loại ${O.E_lam_sach_sinh_hieu_loai_ngoai_nguong} giá trị sinh hiệu và ${O.E_lam_sach_xet_nghiem_loai_ngoai_nguong} giá trị xét nghiệm ngoài ngưỡng sinh lý ở eICU (ví dụ creatinine 0.1–20 mg/dL, MAP 20–220 mmHg); ghép chuỗi SCr toàn viện cho eICU bằng cách gộp các lượt ICU cùng lần nhập viện (bổ sung ${O.E_lam_sach_scr_tu_luot_ICU_khac_cung_lan_nhap_vien} giá trị); khôi phục ${nb(O.M_n_hadm_rounded_rows)} dòng có mã nhập viện bị làm tròn ở MIMIC; gộp sinh hiệu 5 phút của eICU thành trung vị mỗi giờ để tần suất đo tương đương hai nguồn.`));

add(H2("C. Trích xuất đặc trưng"));
add(P(`Mỗi bệnh nhân được mô tả bằng chín đặc trưng tính trong giờ 0–24 (Bảng 2). Sáu đặc trưng tĩnh mô tả mức nền; ba đặc trưng động mô tả dao động và xu hướng huyết động, là phần bổ sung so với cách dùng giá trị tĩnh. Ở MIMIC, các đặc trưng động được tính lại từ chuỗi đo thô và khớp hoàn toàn với tập dữ liệu đã xử lý.`));
add(TBL("Bảng 2. Chín đặc trưng đầu vào",
  ["Nhóm", "Đặc trưng", "Cách tính (giờ 0–24)"],
  [["Tĩnh", "Tuổi", "Tuổi lúc vào ICU, đơn vị 10 năm"], ["Tĩnh", "MAP, nhịp tim", "Trung vị các lần đo"], ["Tĩnh", "BUN, lactate", "Trung vị xét nghiệm"],
   ["Tĩnh", "Thuốc vận mạch", "Có/không (norepinephrine, epinephrine, phenylephrine, vasopressin, dopamine)"],
   ["Động", "SD MAP, SD nhịp tim", "Độ lệch chuẩn các lần đo"], ["Động", "ΔMAP", "Trung vị giờ 12–24 trừ trung vị giờ 0–12"]],
  [0.7, 1.4, 2.6]));

add(H2("D. Mô hình dự báo"));
add(P(`Mô hình chính là hồi quy logistic, ước lượng xác suất bệnh nhân thuộc lớp 1:`));
add(EQ([MR("p=σ"), MR("("), new MathSubScript({ children: [MR("β")], subScript: [MR("0")] }), MR("+"), new MathSum({ children: [new MathSubScript({ children: [MR("β")], subScript: [MR("j")] }), new MathSubScript({ children: [MR("x")], subScript: [MR("j")] })], subScript: [MR("j=1")], superScript: [MR("k")] }), MR(")"), MR(",  σ(z)="), FR("1", "1+e⁻ᶻ")], "1"));
add(P(`Hệ số được ước lượng với phạt L2 (C = 0.25, solver lbfgs, hệ số chặn không bị phạt). Bản trước dùng solver liblinear, vốn phạt cả hệ số chặn, làm xác suất dự đoán trung bình của M2 trên MIMIC lệch lên ${O.solver_truoc_mp} so với tỷ lệ thật 0.20; sau khi sửa, giá trị này là ${O.solver_sau_mp}. Năm mô hình được so sánh (Bảng 3). P0 chỉ dự đoán tỷ lệ mắc của phần huấn luyện cho mọi bệnh nhân, dùng làm mốc để biết mô hình có hơn “đoán theo tỷ lệ” hay không. MICE là nội suy lặp có điều kiện (IterativeImputer, 5 bộ, lấy trung bình dự đoán).`));
add(TBL("Bảng 3. Các mô hình so sánh",
  ["Mô hình", "Đặc trưng", "Xử lý giá trị thiếu"],
  [["P0", "Không dùng (tỷ lệ mắc)", "–"], ["M0", "6 tĩnh", "Trung vị"], ["M1", "6 tĩnh", "MICE ×5"], ["M2", "6 tĩnh + 3 động", "Trung vị"], ["M3", "6 tĩnh + 3 động", "MICE ×5"]],
  [0.8, 1.7, 1.6]));
add(P(`Trong mỗi lần chia, các bước được học trên phần huấn luyện theo thứ tự: nội suy giá trị thiếu, chặn giá trị âm (trừ ΔMAP), chuẩn hoá z-score, ước lượng hệ số logistic và ngưỡng phân loại. Phần kiểm tra chỉ được áp dụng các tham số đã học, nhờ đó tránh rò rỉ thông tin từ dữ liệu kiểm tra vào mô hình.`));

add(H2("E. Thiết kế đánh giá"));
add(P(`Bốn thiết kế được dùng: (i) kiểm định chéo phân tầng 5 phần lặp 10 lần trên eICU (phân tích chính), mỗi bệnh nhân nhận xác suất trung bình của 10 lần nằm ở phần kiểm tra; (ii) kiểm định chéo 3 phần lặp 2 lần trên MIMIC, lặp với 100 seed để đo độ dao động, nhằm đối chiếu với bản báo cáo trước; (iii) gộp hai nguồn, 5 phần lặp 10 lần, phân tầng theo lớp và nguồn; (iv) kiểm định ngoài hai chiều: huấn luyện trên toàn bộ eICU rồi kiểm tra trên MIMIC, và ngược lại. Khoảng tin cậy 95% được ước lượng bằng bootstrap 1 000 lần trên dự đoán ngoài fold.`));

add(H2("F. Xử lý mất cân bằng lớp"));
add(P(`Lớp 1 chỉ chiếm ${O.prevE} ở eICU (tỷ số ${O.ratioE}:1). Nghiên cứu giữ nguyên tỷ lệ lớp khi huấn luyện, không dùng SMOTE hay lấy mẫu dưới, vì các kỹ thuật này làm xác suất bị ước lượng quá cao [9]. Thay vào đó, ngưỡng phân loại được đặt bằng tỷ lệ mắc của phần huấn luyện. Để minh hoạ, ba chiến lược được so sánh trên M2: giữ ngưỡng 0.5, dời ngưỡng, và gán trọng số lớp “balanced” với ngưỡng 0.5.`));

add(H2("G. Chỉ số đánh giá"));
add(P(`Khả năng phân biệt được đo bằng AUROC và AUPRC. Tại ngưỡng đã chọn, từ ma trận nhầm lẫn (TP, FP, TN, FN) tính:`));
add(EQ([MR("Accuracy="), FR("TP+TN", "TP+TN+FP+FN")], "2"));
add(EQ([MR("Precision="), FR("TP", "TP+FP"), MR(",  Recall="), FR("TP", "TP+FN")], "3"));
add(EQ([MR("F1=2·"), FR("Precision·Recall", "Precision+Recall")], "4"));
add(P(`Độ chính xác của xác suất được đo bằng điểm Brier và đường hiệu chuẩn (slope, intercept):`));
add(EQ([MR("Brier="), FR("1", "N"), new MathSum({ children: [MR("("), new MathSubScript({ children: [MR("p")], subScript: [MR("i")] }), MR("−"), new MathSubScript({ children: [MR("y")], subScript: [MR("i")] }), new MathSuperScript({ children: [MR(")")], superScript: [MR("2")] })], subScript: [MR("i=1")], superScript: [MR("N")] })], "5"));
add(P(`Brier của mỗi mô hình được so với Brier của P0; mức cải thiện tương đối (scaled Brier) dương nghĩa là mô hình tốt hơn việc chỉ đoán theo tỷ lệ mắc.`));

add(H2("H. Phân tích yếu tố nguy cơ"));
add(P(`Để ước lượng liên quan độc lập, một mô hình hồi quy logistic đa biến không phạt được ước lượng trên ${O.nG} bệnh nhân gộp, gồm 9 đặc trưng và một biến chỉ báo nguồn eICU. Giá trị thiếu được nội suy đa lần với m = 20 bộ dữ liệu [17], hệ số được gộp theo quy tắc Rubin [15]. Với ${O.eG} sự kiện và ${O.EPV_k} hệ số, số sự kiện trên mỗi biến là ${O.EPV}, đạt mức tối thiểu khoảng 10 thường được khuyến nghị [14]. Kết quả báo cáo dưới dạng aOR kèm KTC 95%.`));
add(P(`Giả định của mô hình đa biến được kiểm tra trên cả 20 bộ nội suy: tuyến tính giữa biến liên tục và logit bằng kiểm định Box–Tidwell [21], đa cộng tuyến bằng VIF, điểm ảnh hưởng bằng khoảng cách Cook (fit lại khi bỏ 1% điểm ảnh hưởng nhất) và độ phù hợp bằng kiểm định Hosmer–Lemeshow [22]. Cơ chế dữ liệu thiếu được đánh giá bằng kiểm định MCAR của Little [20]. Cỡ mẫu cần cho mô hình dự báo được tính theo tiêu chí của Riley và cộng sự [18] với R² Nagelkerke kỳ vọng 0.15; OR nhỏ nhất phát hiện được ở α = 0.05, lực 0.80 tính theo xấp xỉ của Hsieh [19]. Cuối cùng, hiệu năng của M2 được so giữa các phân nhóm giới, tuổi (< 65 / ≥ 65), dân tộc và nguồn, KTC bootstrap 1 000 lần.`));
add(P(`Toàn bộ phân tích chạy bằng Python 3.13 với scikit-learn 1.8.0 [16] và statsmodels 0.14.6, seed cố định. Cách báo cáo tham khảo hướng dẫn TRIPOD [13]; mã nguồn, dữ liệu đầu vào và bảng minh chứng số liệu được đóng gói để chạy lại.`));

// ================================================================ IV
add(H1("IV. KẾT QUẢ VÀ THẢO LUẬN"));
add(H2("A. Đặc điểm dữ liệu"));
add(P(`Bảng 4 so sánh hai lớp trên ${O.nG} bệnh nhân gộp. Lớp 1 lớn tuổi hơn, BUN cao hơn, MAP dao động nhiều hơn và có xu hướng giảm trong 24 giờ đầu (p < 0.05). Tuy vậy, khoảng tứ phân vị của hai lớp chồng lấn nhiều, nên có thể dự đoán trước rằng khả năng phân biệt chỉ ở mức vừa phải. Lactate thiếu ${O.T1_lactate_thieu}, chủ yếu ở eICU (${O.E_lactate_thieu}).`));
const T1 = O.T1;
add(TBL(`Bảng 4. Đặc điểm theo lớp (${O.nG} bệnh nhân gộp)`,
  ["Biến (giờ 0–24)", `Lớp 0 (n=${O.nG - O.eG})`, `Lớp 1 (n=${O.eG})`, "p"],
  T1.map((r) => [r.ten, r.lop0, r.lop1, r.p]),
  [1.85, 1.25, 1.25, 0.55], { note: "Trung vị [IQR] hoặc n (%); p theo Mann–Whitney U hoặc χ²." }));

add(H2("B. Khả năng phân biệt"));
add(P(`Trên eICU (Bảng 5, Hình 2), cả bốn mô hình đều có KTC 95% của AUROC nằm hoàn toàn trên 0.5. M2 và M3 đạt AUROC ${EC.M2.auroc}, AUPRC ${EC.M2.auprc}–${EC.M3.auprc} so với mức ngẫu nhiên ${(O.eE / O.nE).toFixed(3)}. Thêm ba đặc trưng động làm AUROC tăng so với M0, nhưng KTC của chênh lệch (${O.dAUC_lo} đến ${O.dAUC_hi}) vẫn chứa 0. Nội suy MICE không tốt hơn trung vị. Trên MIMIC, M2 đạt AUROC ${O.MIMIC_M2_auroc}; qua 100 seed, trung vị là ${O.seed_M2} và M2 chỉ có Brier tốt hơn P0 ở ${O.seed_M2_hon_P0} số seed, cho thấy 64 bệnh nhân không đủ để kết luận ổn định.`));
add(TBL("Bảng 5. Hiệu năng trên eICU (kiểm định chéo 5×10)",
  ["Mô hình", "AUROC [KTC 95%]", "AUPRC", "Brier", "So với P0"],
  ["P0", "M0", "M1", "M2", "M3"].map((k) => [k, k === "P0" ? "0.50" : `${EC[k].auroc} [${EC[k].lo}–${EC[k].hi}]`, EC[k].auprc, EC[k].brier, k === "P0" ? "–" : `+${EC[k].sb}`]),
  [0.8, 1.6, 0.75, 0.8, 0.85], { note: "P0 cho cùng một xác suất mọi bệnh nhân trong mỗi fold nên AUROC = 0.5 theo định nghĩa." }));
add(FIG("hinh2_roc_pr_eicu.png", 320, 209, "Hình 2. (a) Đường ROC và (b) đường Precision–Recall trên eICU; đường chấm là mô hình ngẫu nhiên."));

add(H2("C. Phân loại tại ngưỡng và mất cân bằng lớp"));
add(P(`Với ngưỡng bằng tỷ lệ mắc, M2 nhận đúng ${CM.M2.TP}/${O.eE} ca lớp 1 trên eICU, Recall ${CM.M2.rec} (KTC ${CM.M2.rec_ci}), Precision ${CM.M2.prec}, Accuracy ${CM.M2.acc} (Hình 3, Bảng 6). Khi áp nguyên mô hình học từ eICU sang MIMIC, Recall đạt ${CM.MIMIC_M2.rec} và Precision ${CM.MIMIC_M2.prec}. Một bộ phân loại luôn đoán lớp 0 đạt Accuracy ${CM["Luôn đoán 0"].acc} nhưng Recall 0%; do đó Accuracy không phù hợp làm chỉ số chính khi dữ liệu mất cân bằng.`));
add(FIG("hinh3_confusion_M2.png", 320, 168, "Hình 3. Ma trận nhầm lẫn của M2: (a) eICU, kiểm định chéo; (b) MIMIC, kiểm định ngoài."));
add(TBL("Bảng 6. Chỉ số phân loại trên eICU tại ngưỡng = tỷ lệ mắc",
  ["Chỉ số", "M0", "M2", "M3", "Luôn đoán 0"],
  [["Accuracy", CM.M0.acc, CM.M2.acc, CM.M3.acc, CM["Luôn đoán 0"].acc], ["Precision", CM.M0.prec, CM.M2.prec, CM.M3.prec, "–"],
   ["Recall", CM.M0.rec, CM.M2.rec, CM.M3.rec, CM["Luôn đoán 0"].rec], ["Specificity", CM.M0.spec, CM.M2.spec, CM.M3.spec, CM["Luôn đoán 0"].spec],
   ["F1", CM.M0.f1, CM.M2.f1, CM.M3.f1, CM["Luôn đoán 0"].f1]],
  [1.0, 0.8, 0.8, 0.8, 1.1]));
const IMB = O.IMB;
add(P(`Bảng 7 so sánh ba chiến lược xử lý mất cân bằng. Giữ ngưỡng 0.5 khiến mô hình không gắn nhãn lớp 1 cho bệnh nhân nào. Trọng số lớp cho Recall tương đương dời ngưỡng, nhưng xác suất trung bình tăng lên ${IMB[2].xs} trong khi tỷ lệ thật chỉ ${(O.eE / O.nE).toFixed(2)}, và Brier tăng từ ${IMB[1].brier} lên ${IMB[2].brier}. Kết quả này phù hợp với nhận định của van den Goorbergh và cộng sự [9].`));
add(TBL("Bảng 7. Ba chiến lược xử lý mất cân bằng (eICU, M2)",
  ["Chiến lược", "Recall", "Precision", "Brier", "XS TB"],
  [["Ngưỡng 0.5", IMB[0].rec, IMB[0].prec, IMB[0].brier, IMB[0].xs], ["Dời ngưỡng (chọn)", IMB[1].rec, IMB[1].prec, IMB[1].brier, IMB[1].xs],
   ["Trọng số lớp, ngưỡng 0.5", IMB[2].rec, IMB[2].prec, IMB[2].brier, IMB[2].xs]],
  [1.7, 0.7, 0.8, 0.8, 0.7], { boldRows: [1], note: "XS TB: xác suất dự đoán trung bình." }));

add(H2("D. Hiệu chuẩn và kiểm định ngoài"));
add(P(`Trên eICU, đường hiệu chuẩn của M0 và M2 bám sát đường chéo (Hình 4a), intercept ${EC.M2.cint} và slope ${EC.M2.slope}. Tuy nhiên, Brier của M2 (${EC.M2.brier}) chỉ thấp hơn P0 (${EC.P0.brier}) khoảng ${EC.M2.sb}, và KTC bootstrap của chênh lệch (${O.dBrier_lo} đến ${O.dBrier_hi}) vẫn chứa 0. Như vậy mô hình xếp hạng nguy cơ tốt hơn ngẫu nhiên nhưng giá trị gia tăng về độ chính xác xác suất còn rất nhỏ.`));
add(P(`Khi huấn luyện trên eICU và kiểm tra trên MIMIC (Bảng 8, Hình 4b), AUROC của M2 là ${g1.auroc} (KTC ${g1.lo}–${g1.hi}), tương đương kết quả nội bộ; KTC rộng do MIMIC chỉ có ${O.eM} ca. Xác suất dự đoán trung bình là ${g1.mp} trong khi tỷ lệ thật ở MIMIC là 0.20 (intercept ${g1.cint}); chỉ cập nhật hệ số chặn đã giảm Brier từ ${g1.brier} xuống ${g1.b_upd}. Theo chiều ngược lại, mô hình học từ ${O.nM} bệnh nhân MIMIC đạt AUROC ${g2.auroc} trên eICU nhưng slope chỉ ${g2.slope}, dấu hiệu quá khớp, và Brier kém hơn P0. Gộp hai nguồn cho AUROC ${GP["Gộp|M2"].auroc}.`));
add(TBL("Bảng 8. Kiểm định ngoài hai chiều",
  ["Hướng", "Mô hình", "AUROC [KTC 95%]", "Brier", "XS TB"],
  [["eICU → MIMIC", "P0", "0.50", NG["eICU → MIMIC|P0"].brier, NG["eICU → MIMIC|P0"].mp], ["", "M2", `${g1.auroc} [${g1.lo}–${g1.hi}]`, g1.brier, g1.mp],
   ["MIMIC → eICU", "P0", "0.50", NG["MIMIC → eICU|P0"].brier, NG["MIMIC → eICU|P0"].mp], ["", "M2", `${g2.auroc} [${g2.lo}–${g2.hi}]`, g2.brier, g2.mp]],
  [1.25, 0.7, 1.45, 0.75, 0.6], { note: `Tỷ lệ thật: MIMIC ${O.prevM}, eICU ${O.prevE}.` }));
add(FIG("hinh4_calibration_va_auroc_thiet_ke.png", 320, 213, "Hình 4. (a) Đường hiệu chuẩn trên eICU (10 nhóm thập phân vị); (b) AUROC của M2 theo thiết kế đánh giá, thanh ngang là KTC 95% bootstrap."));

add(H2("E. Yếu tố nguy cơ"));
add(P(`Hình 5 trình bày aOR từ mô hình đa biến. Hai yếu tố có ý nghĩa thống kê: **tuổi**, mỗi 10 năm odds tăng ${A.age_per10.or} lần (KTC ${A.age_per10.lo}–${A.age_per10.hi}, p = ${A.age_per10.p}); và **xu hướng MAP**, mỗi 10 mmHg ΔMAP tăng thì odds giảm còn ${A.map_change_second_vs_first.or} lần (KTC ${A.map_change_second_vs_first.lo}–${A.map_change_second_vs_first.hi}, p = ${A.map_change_second_vs_first.p}), nghĩa là MAP giảm dần trong 24 giờ đầu đi kèm nguy cơ cao hơn. Dao động MAP (aOR ${A.map_std_24h.or}, p = ${A.map_std_24h.p}) và nhịp tim trung vị (aOR ${A.heart_rate_bpm_median_first24h.or}, p = ${A.heart_rate_bpm_median_first24h.p}) ở mức gần ý nghĩa. Thuốc vận mạch, BUN và lactate không còn ý nghĩa sau hiệu chỉnh. Biến nguồn eICU có aOR ${A.nguon_eICU.or}, phản ánh tỷ lệ mắc khác nhau giữa hai nguồn. Đây là các liên quan thống kê, không phải quan hệ nhân quả.`));
add(FIG("hinh5_forest_aOR.png", 300, 208, "Hình 5. Tỷ số odds hiệu chỉnh (aOR) và KTC 95% từ hồi quy logistic đa biến; màu đỏ: KTC không chứa 1."));

add(H2("F. Ảnh hưởng của cỡ mẫu và phân tích độ nhạy"));
add(P(`Khi lấy ngẫu nhiên 64, 128, 256, 512 bệnh nhân eICU làm tập huấn luyện (Hình 6), AUROC trung bình của M2 tăng từ ${LC["64"].auroc} lên ${LC["512"].auroc} và đạt ${LC["671"].auroc} với 671 bệnh nhân. Với 64 bệnh nhân, đúng bằng cỡ MIMIC, AUROC chỉ ${LC["64"].auroc} và dải dao động rộng (${LC["64"].lo}–${LC["64"].hi}). Điều này giải thích vì sao bản phân tích chỉ dùng MIMIC cho kết quả không ổn định. Trong phân tích độ nhạy, loại bệnh nhân bệnh thận giai đoạn cuối hoặc lọc máu mạn (n = ${DN["Loại ESRD/lọc máu mạn|M2"].n}) cho AUROC ${DN["Loại ESRD/lọc máu mạn|M2"].auroc}; tính lọc máu trong giờ 24–72 là sự kiện cho AUROC ${DN["Tính RRT 24–72h là sự kiện|M2"].auroc}. Kết quả chính vì vậy ổn định.`));
add(FIG("hinh6_duong_cong_hoc.png", 320, 210, "Hình 6. AUROC trên eICU theo số bệnh nhân huấn luyện; dải mờ là khoảng 10–90% giữa 50 lần chia."));

add(H2("G. Giả định, cỡ mẫu và công bằng"));
const BS = O.BS_fair;
add(P(`Dữ liệu thiếu không hoàn toàn ngẫu nhiên (kiểm định Little: d² = ${O.BS_little.d2}, df = ${O.BS_little.df}, p ${O.BS_little.p}); bệnh nhân không được đo lactate có odds biến cố thấp hơn (OR ${O.BS_lact.or}, KTC ${O.BS_lact.lo}–${O.BS_lact.hi}), phù hợp với việc lactate được chỉ định có chủ đích. Do đó phân tích ca đầy đủ không được dùng. Các giả định của mô hình aOR đều đạt: Box–Tidwell không có biến nào vi phạm (p nhỏ nhất ${O.BS_bt_pmin}), VIF tối đa ${O.BS_vif_max}, khoảng cách Cook tối đa ${O.BS_cook.max}, Hosmer–Lemeshow p = ${O.BS_hl_p}; bỏ ${O.BS_cook.n_drop} điểm ảnh hưởng nhất, aOR của tuổi là ${O.BS_or_drop.age_per10.or} (${O.BS_or_drop.age_per10.lo}–${O.BS_or_drop.age_per10.hi}) và của ΔMAP là ${O.BS_or_drop.map_change_second_vs_first.or} (${O.BS_or_drop.map_change_second_vs_first.lo}–${O.BS_or_drop.map_change_second_vs_first.hi}).`));
add(P(`Theo tiêu chí Riley, mô hình 9 biến cần khoảng ${nb(O.BS_riley.n)} bệnh nhân (${O.BS_riley.ev} sự kiện), nhiều hơn tập gộp hiện có (${O.nG}; ${O.eG}). Điều này phù hợp với slope hiệu chuẩn ${EC.M2.slope} < 1 và đường cong học còn đi lên. Với α = 0.05 và lực 0.80, tập gộp phát hiện được OR từ ${O.BS_det.age_gop} mỗi 10 năm tuổi, trong khi MIMIC đơn lẻ chỉ phát hiện được OR từ ${O.BS_det.age_mimic}; với thuốc vận mạch, ngưỡng này là ${O.BS_det.vaso_gop}, nên kết quả không có ý nghĩa của biến này cần được hiểu là thiếu lực.`));
add(P(`AUROC không khác biệt có ý nghĩa giữa các phân nhóm (chênh lệch theo giới ${O.BS_fair_diff["Giới"].d}, KTC ${O.BS_fair_diff["Giới"].lo} đến ${O.BS_fair_diff["Giới"].hi}; theo nhóm tuổi ${O.BS_fair_diff["Nhóm tuổi"].d}, KTC ${O.BS_fair_diff["Nhóm tuổi"].lo} đến ${O.BS_fair_diff["Nhóm tuổi"].hi}). Tuy nhiên, tại ngưỡng chung, Recall ở bệnh nhân dưới 65 tuổi chỉ ${BS.lt65.rec} (KTC ${BS.lt65.rlo}–${BS.lt65.rhi}) so với ${BS.ge65.rec} ở nhóm từ 65 tuổi, vì tuổi là yếu tố dự báo mạnh nhất. Mô hình gộp cũng dự đoán thấp nguy cơ ở MIMIC (O/E ${BS.mimic.oe}). Nếu dùng làm công cụ sàng lọc, cần cân nhắc ngưỡng theo nhóm tuổi và hiệu chỉnh lại theo từng cơ sở.`));

add(H2("H. So sánh với các nghiên cứu khác"));
add(P(`Bảng 9 đặt kết quả cạnh các nghiên cứu đã công bố. AUROC của nghiên cứu này thấp hơn, với ba nguyên nhân chính: cỡ mẫu nhỏ hơn khoảng 18–330 lần, nhãn chỉ dựa trên SCr, và thiết kế đánh giá chặt hơn (không lấy mẫu lại, không chia một lần). So với Zimmerman [3], nghiên cứu cùng thiết kế, logistic của họ đạt ${Z.auc_lr} trên ${nb(Z.n)} bệnh nhân; đường cong học ở Hình 6 cho thấy AUROC của nhóm vẫn đang tăng theo cỡ mẫu. Điểm mạnh của nghiên cứu nằm ở phương pháp đánh giá: có đối chứng P0, kiểm định ngoài hai chiều trên hai nguồn độc lập, báo cáo hiệu chuẩn, và mọi con số có thể truy ngược về file kết quả.`));
add(TBL("Bảng 9. So sánh với các nghiên cứu đã công bố",
  ["Nghiên cứu", "Dữ liệu (n)", "Mô hình", "AUROC"],
  [["Zimmerman 2019 [3]", `MIMIC-III (${nb(Z.n)})`, "MLP / Logistic", `${Z.auc} / ${Z.auc_lr}`], ["Qian 2021 [4]", `MIMIC-III (${nb(Q.n)})`, "LightGBM / Logistic", `${Q.auc} / ${Q.auc_lr}`],
   ["Koyner 2018 [5]", `ĐH Chicago (${nb(K.n)})`, "GBM", K.auc], ["Mohamadlou 2018 [6]", `Hai trung tâm (~${nb(Mo.n)})`, "Boosted trees", Mo.auc],
   ["Nghiên cứu này", `MIMIC + eICU Demo (${O.nG})`, "Logistic L2 (M2)", GP["Gộp|M2"].auroc]],
  [1.35, 1.55, 1.15, 0.85], { boldRows: [4] }));

add(H2("I. Hạn chế"));
add(P(`Thứ nhất, dữ liệu là bản demo với ${O.nG} bệnh nhân và ${O.eG} ca, nên khoảng tin cậy còn rộng, đặc biệt ở MIMIC. Thứ hai, nhãn chỉ dùng tiêu chí creatinine, chưa dùng lượng nước tiểu, nên kết cục là tín hiệu tăng SCr chứ chưa phải AKI KDIGO đầy đủ. Thứ ba, lactate thiếu nhiều ở eICU, không theo cơ chế MCAR, và sinh hiệu eICU (gộp theo giờ) không hoàn toàn tương đương với MIMIC. Thứ tư, cỡ mẫu chưa đạt tiêu chí Riley và mô hình bỏ sót phần lớn ca ở bệnh nhân dưới 65 tuổi. Các phân tích giả định, cỡ mẫu và công bằng được bổ sung sau khi có kết quả chính. Cuối cùng, mô hình mới cải thiện Brier rất ít so với P0, nên chưa thể dùng cho quyết định lâm sàng.`));

// ================================================================ V
add(H1("V. KẾT LUẬN"));
add(P(`Nghiên cứu đã xây dựng một quy trình dự báo và phân tích yếu tố nguy cơ tổn thương thận cấp ở bệnh nhân ICU trên hai cơ sở dữ liệu mở độc lập, với cách đánh giá chặt chẽ: không rò rỉ dữ liệu, có đối chứng P0, xử lý mất cân bằng bằng dời ngưỡng, kiểm định ngoài hai chiều và báo cáo hiệu chuẩn. Mô hình hồi quy logistic có thêm đặc trưng động đạt AUROC khoảng 0.62 cả trong nguồn và khi chuyển sang nguồn khác, với Recall ${CM.M2.rec}. Tuổi cao và MAP giảm dần trong 24 giờ đầu là hai yếu tố liên quan độc lập với tăng SCr. Hướng phát triển gồm: dùng MIMIC-IV và eICU bản đầy đủ, bổ sung tiêu chí nước tiểu và lọc máu để có nhãn KDIGO đầy đủ, và thử các mô hình phi tuyến khi cỡ mẫu cho phép.`));

// ================================================================ References
add(H1("TÀI LIỆU THAM KHẢO"));
const REFS = [
  "E. A. J. Hoste et al., “Epidemiology of acute kidney injury in critically ill patients: the multinational AKI-EPI study,” Intensive Care Med., vol. 41, no. 8, pp. 1411–1423, 2015, doi:10.1007/s00134-015-3934-7.",
  "KDIGO AKI Work Group, “KDIGO clinical practice guideline for acute kidney injury,” Kidney Int. Suppl., vol. 2, no. 1, pp. 1–138, 2012.",
  "L. P. Zimmerman et al., “Early prediction of acute kidney injury following ICU admission using a multivariate panel of physiological measurements,” BMC Med. Inform. Decis. Mak., vol. 19, suppl. 1, p. 16, 2019.",
  "Q. Qian et al., “Prediction models for AKI in ICU: a comparative study,” Int. J. Gen. Med., vol. 14, pp. 623–632, 2021.",
  "J. L. Koyner et al., “The development of a machine learning inpatient acute kidney injury prediction model,” Crit. Care Med., vol. 46, no. 7, pp. 1070–1077, 2018.",
  "H. Mohamadlou et al., “Prediction of acute kidney injury with a machine learning algorithm using electronic health record data,” Can. J. Kidney Health Dis., vol. 5, 2018.",
  "E. Christodoulou et al., “A systematic review shows no performance benefit of machine learning over logistic regression for clinical prediction models,” J. Clin. Epidemiol., vol. 110, pp. 12–22, 2019, doi:10.1016/j.jclinepi.2019.02.004.",
  "B. Van Calster et al., “Calibration: the Achilles heel of predictive analytics,” BMC Med., vol. 17, art. 230, 2019, doi:10.1186/s12916-019-1466-7.",
  "R. van den Goorbergh, M. van Smeden, D. Timmerman, and B. Van Calster, “The harm of class imbalance corrections for risk prediction models: illustration and simulation using logistic regression,” J. Am. Med. Inform. Assoc., vol. 29, no. 9, pp. 1525–1534, 2022, doi:10.1093/jamia/ocac093.",
  "A. Johnson et al., “MIMIC-IV Clinical Database Demo (version 2.2),” PhysioNet, 2023, doi:10.13026/dp1f-ex47.",
  "A. Johnson, T. Pollard, O. Badawi, and J. Raffa, “eICU Collaborative Research Database Demo (version 2.0.1),” PhysioNet, 2021, doi:10.13026/4mxk-na84.",
  "T. J. Pollard et al., “The eICU Collaborative Research Database, a freely available multi-center database for critical care research,” Sci. Data, vol. 5, art. 180178, 2018.",
  "G. S. Collins, J. B. Reitsma, D. G. Altman, and K. G. M. Moons, “Transparent reporting of a multivariable prediction model for individual prognosis or diagnosis (TRIPOD),” BMJ, vol. 350, g7594, 2015.",
  "P. Peduzzi, J. Concato, E. Kemper, T. R. Holford, and A. R. Feinstein, “A simulation study of the number of events per variable in logistic regression analysis,” J. Clin. Epidemiol., vol. 49, no. 12, pp. 1373–1379, 1996.",
  "D. B. Rubin, Multiple Imputation for Nonresponse in Surveys. New York: Wiley, 1987.",
  "F. Pedregosa et al., “Scikit-learn: machine learning in Python,” J. Mach. Learn. Res., vol. 12, pp. 2825–2830, 2011.",
  "S. van Buuren and K. Groothuis-Oudshoorn, “mice: multivariate imputation by chained equations in R,” J. Stat. Softw., vol. 45, no. 3, pp. 1–67, 2011.",
  "R. D. Riley et al., “Calculating the sample size required for developing a clinical prediction model,” BMJ, vol. 368, m441, 2020, doi:10.1136/bmj.m441.",
  "F. Y. Hsieh, D. A. Bloch, and M. D. Larsen, “A simple method of sample size calculation for linear and logistic regression,” Stat. Med., vol. 17, no. 14, pp. 1623–1634, 1998.",
  "R. J. A. Little, “A test of missing completely at random for multivariate data with missing values,” J. Am. Stat. Assoc., vol. 83, no. 404, pp. 1198–1202, 1988.",
  "G. E. P. Box and P. W. Tidwell, “Transformation of the independent variables,” Technometrics, vol. 4, no. 4, pp. 531–550, 1962.",
  "D. W. Hosmer and S. Lemeshow, “Goodness of fit tests for the multiple logistic regression model,” Commun. Stat. Theory Methods, vol. 9, no. 10, pp. 1043–1069, 1980.",
];
REFS.forEach((r, i) => add(new Paragraph({ alignment: AlignmentType.JUSTIFIED, spacing: { after: 30 }, indent: { left: 360, hanging: 360 },
  children: [new TextRun({ text: `[${i + 1}]\t`, font: FONT, size: 16 }), new TextRun({ text: r, font: FONT, size: 16 })], tabStops: [{ type: "left", position: 360 }] })));

// ---------------------------------------------------------------- tài liệu
const page = { size: { width: 11906, height: 16838 }, margin: { top: 1077, bottom: 1300, left: 813, right: 813, header: 500, footer: 600 } };
const doc = new Document({
  creator: "Nhóm 6 – HUST", title: "Phân tích các yếu tố nguy cơ dẫn đến tổn thương thận cấp tính ở bệnh nhân ICU",
  styles: { default: { document: { run: { font: FONT, size: 20 } } } },
  numbering: { config: [
    { reference: "bul", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 288, hanging: 200 } } } }] },
    { reference: "num", levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1)", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 288, hanging: 288 } } } }] },
  ] },
  sections: [
    { properties: { page }, children: [title, authTable, new Paragraph({ children: [], spacing: { after: 200 } })] },
    { properties: { page, type: SectionType.CONTINUOUS, column: { count: 2, space: 240, equalWidth: true } }, children: body },
  ],
});
Packer.toBuffer(doc).then((buf) => {
  const out = path.join(ROOT, "reports", "bai_bao", "Bai_bao_AKI_ICU_Nhom6.docx");
  fs.mkdirSync(path.dirname(out), { recursive: true });
  fs.writeFileSync(out, buf);
  console.log("Đã ghi", path.relative(ROOT, out));
});
