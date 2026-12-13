"""Dựng poster A4 từ số liệu và hình bài báo đã lưu trong repo."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.image as mpimg
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

ROOT = Path(__file__).resolve().parents[2]
REPORTS = ROOT / "reports"
OUTPUT = REPORTS / "poster" / "Poster_AKI_ICU_Nhom6.pdf"
NAVY = "#172B44"
TEAL = "#157982"


def main():
    data = json.loads((REPORTS / "ket_qua" / "so_lieu_bai_bao.json").read_text(encoding="utf-8"))
    external = data["NG"]["eICU → MIMIC|M2"]
    auroc = external["auroc"].replace(".", ",")
    lower = external["lo"].replace(".", ",")
    upper = external["hi"].replace(".", ",")

    plt.rcParams["pdf.fonttype"] = 42
    fig = plt.figure(figsize=(210 / 25.4, 297 / 25.4), facecolor="white")
    fig.add_artist(Rectangle((0, 0.83), 1, 0.17, transform=fig.transFigure, color=NAVY))

    fig.text(0.065, 0.966, "ĐẠI HỌC BÁCH KHOA HÀ NỘI  /  NHÓM 6", color="#91D9D7", fontsize=11, weight="bold")
    fig.text(0.065, 0.896, "Dự báo tăng creatinine huyết thanh\nở bệnh nhân hồi sức tích cực",
             color="white", fontsize=23, weight="bold")
    fig.text(0.065, 0.855, "Phạm Văn Bình · Nguyễn Đình Đạo", color="white", fontsize=11)

    fig.text(0.065, 0.791, "Câu hỏi nghiên cứu", color=TEAL, fontsize=14, weight="bold")
    fig.text(0.065, 0.741, "Dữ liệu 24 giờ đầu sau nhập ICU dự báo được đến mức nào tín hiệu tăng\n"
                           "creatinine huyết thanh (SCr) trong giờ 24–72? Hiệu năng thay đổi ra sao\n"
                           "khi áp dụng mô hình sang nguồn dữ liệu khác?", color=NAVY, fontsize=11)

    for x, value, label in [
        (0.065, data["nG"], "bệnh nhân"),
        (0.36, data["eG"], "ca có tín hiệu tăng SCr"),
        (0.66, auroc, "AUROC eICU → MIMIC"),
    ]:
        fig.text(x, 0.663, str(value), color=TEAL, fontsize=22, weight="bold")
        fig.text(x, 0.64, label, color=NAVY, fontsize=10)

    fig.text(0.065, 0.597, "Phương pháp và kết quả", color=TEAL, fontsize=14, weight="bold")
    fig.text(0.065, 0.521,
             f"MIMIC-IV Demo ({data['nM']} bệnh nhân) và eICU-CRD Demo ({data['nE']} bệnh nhân).\n"
             "Mô hình M2 dùng hồi quy logistic với 6 biến tĩnh và 3 biến động.\n"
             f"Kiểm định ngoài eICU → MIMIC: AUROC {auroc} (KTC 95% {lower}–{upper}).\n"
             "Hồi quy đa biến trên tập gộp ước lượng tỷ số odds hiệu chỉnh (aOR).",
             color=NAVY, fontsize=11, linespacing=1.35)

    forest = fig.add_axes((0.065, 0.226, 0.87, 0.267))
    forest.imshow(mpimg.imread(REPORTS / "hinh" / "bai_bao" / "hinh5_forest_aOR.png"))
    forest.set_axis_off()

    fig.text(0.065, 0.178, "Giới hạn", color=TEAL, fontsize=14, weight="bold")
    fig.text(0.065, 0.110, "Kết cục dựa trên SCr; nghiên cứu chưa xét lượng nước tiểu. Tập MIMIC\n"
                           f"chỉ có {data['eM']} ca, khiến khoảng tin cậy khi kiểm định ngoài còn rộng.\n"
                           "Kết quả mang tính thăm dò.", color=NAVY, fontsize=11, linespacing=1.35)
    fig.text(0.065, 0.055, "Nguồn dữ liệu · PhysioNet: MIMIC-IV Demo 2.2 và eICU-CRD Demo 2.0.1",
             color=NAVY, fontsize=9)

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUTPUT, metadata={"Title": "AKI–ICU · Poster Nhóm 6", "CreationDate": None})
    plt.close(fig)
    print(OUTPUT.relative_to(ROOT))


if __name__ == "__main__":
    main()
