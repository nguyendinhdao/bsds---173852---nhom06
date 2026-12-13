"""
gop_hai_nguon.py — Gộp MIMIC-IV Demo (n = 64) và eICU-CRD Demo (n = 839) thành một tập phân tích chung (n = 903).

Chạy (sau tong_hop_ket_qua.py và xay_dung_eicu.py):  python notebooks/src/gop_hai_nguon.py
Đầu ra: reports/ket_qua/hai_nguon/01_du_lieu_gop_hai_nguon.csv và data/processed/tap_phan_tich_gop_903.csv (cùng nội dung).
phan_tich_hai_nguon.py gọi lại build_pool() nên hai bước luôn dùng đúng một tập dữ liệu.
"""
import json
from pathlib import Path

import pandas as pd

BASE = ["age_per10", "map_mmhg_median_first24h", "heart_rate_bpm_median_first24h", "bun_mg_dl_median_first24h",
        "lactate_mmol_l_median_first24h", "vasopressor_recorded_first24h"]
DYN = ["map_std_24h", "hr_std_24h", "map_change_second_vs_first"]
COLS = ["nguon", "subject_id", "stay_id", "sex", "y", "esrd_hoac_loc_mau_man", "rrt_24_72h", "sinh_hieu_0_24h", "MAP_0_24h",
        "nhip_tim_0_24h", "xet_nghiem_0_24h", "SCr_tong_7d_truoc_den_72h"] + BASE + DYN


def build_pool(ROOT):
    """Trả về (pool, jm, ej): tập gộp, số liệu tóm tắt MIMIC (so_lieu_slide.json) và eICU (tom_tat_eicu.json)."""
    R = ROOT / "reports" / "ket_qua"
    m = pd.read_csv(ROOT / "data" / "raw" / "03_tap_phan_tich_scr_64.csv")
    m["nguon"] = "MIMIC"
    rec = pd.read_csv(R / "18_ban_ghi_moi_benh_nhan.csv")
    m = m.merge(rec[["stay_id", "sinh_hieu_0_24h", "MAP_0_24h", "nhip_tim_0_24h", "xet_nghiem_0_24h", "SCr_tong_7d_truoc_den_72h"]], on="stay_id")
    esrd_m = set(pd.read_csv(R / "14_co_CKD5_ESRD_theo_ICD.csv").subject_id)
    jm = json.load(open(R / "so_lieu_slide.json", encoding="utf-8"))
    m["esrd_hoac_loc_mau_man"] = m.subject_id.isin(esrd_m).astype(int)
    m["rrt_24_72h"] = m.subject_id.isin(jm["rrt"]["subjects_flipped"]).astype(int)
    m["subject_id"] = m.subject_id.astype(str)
    e = pd.read_csv(R / "eicu" / "eicu_03_tap_phan_tich.csv")
    ej = json.load(open(R / "eicu" / "tom_tat_eicu.json", encoding="utf-8"))
    pool = pd.concat([m[COLS], e[COLS]], ignore_index=True)
    return pool, jm, ej


def write_pool(ROOT, pool):
    out = ROOT / "reports" / "ket_qua" / "hai_nguon"; out.mkdir(parents=True, exist_ok=True)
    proc = ROOT / "data" / "processed"; proc.mkdir(parents=True, exist_ok=True)
    pool.to_csv(out / "01_du_lieu_gop_hai_nguon.csv", index=False)
    pool.to_csv(proc / "tap_phan_tich_gop_903.csv", index=False)


if __name__ == "__main__":
    ROOT = Path(__file__).resolve().parents[2]
    pool, _, _ = build_pool(ROOT)
    write_pool(ROOT, pool)
    print(f"Tập gộp: {len(pool)} bệnh nhân × {pool.shape[1]} cột; lớp 1 = {int(pool.y.sum())} "
          f"({100 * pool.y.mean():.1f}%)")
    print(pool.groupby("nguon").y.agg(n="size", lop_1="sum", ty_le="mean").round(3).to_string())
