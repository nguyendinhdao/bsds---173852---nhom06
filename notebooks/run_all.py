"""
run_all.py — Chạy lại toàn bộ dự án: thực thi 7 notebook theo thứ tự và lưu kết quả vào chính notebook.

    python notebooks/run_all.py            # chạy 01 → 07
    python notebooks/run_all.py --tu 04    # chạy từ notebook 04 trở đi
    python notebooks/run_all.py --check    # chỉ so mã băm reports/ket_qua với releases/v1.0.0/MANIFEST_SHA256.csv

Hạt giống ngẫu nhiên cố định trong từng script: SEED = 20261121.
"""
import argparse, csv, hashlib, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NBS = sorted((ROOT / "notebooks").glob("0[1-7]_*.ipynb"))
MANIFEST = ROOT / "releases" / "v1.0.0" / "MANIFEST_SHA256.csv"


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def check():
    rows = list(csv.DictReader(open(MANIFEST, encoding="utf-8")))
    rows = [r for r in rows if r["duong_dan"].startswith("reports/ket_qua/")]
    bad = [r["duong_dan"] for r in rows if not (ROOT / r["duong_dan"]).exists() or sha(ROOT / r["duong_dan"]) != r["sha256"]]
    print(f"So {len(rows)} file kết quả với {MANIFEST.relative_to(ROOT)}: {len(rows) - len(bad)} khớp, {len(bad)} khác")
    for b in bad: print("  khác:", b)
    return not bad


def run(tu):
    import nbformat
    from nbclient import NotebookClient
    for nb_path in NBS:
        if nb_path.name[:2] < tu: continue
        t = time.time(); print(f"▶ {nb_path.name} ...", flush=True)
        nb = nbformat.read(nb_path, as_version=4)
        NotebookClient(nb, timeout=1800, kernel_name="python3", resources={"metadata": {"path": str(ROOT / "notebooks")}}).execute()
        nbformat.write(nb, nb_path)
        print(f"  xong sau {time.time() - t:.0f} s", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--tu", default="01", help="số thứ tự notebook bắt đầu, ví dụ 04")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    if a.check:
        sys.exit(0 if check() else 1)
    run(a.tu)
    if MANIFEST.exists():
        check()
