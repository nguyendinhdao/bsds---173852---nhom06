"""
kiem_tra_truoc_khi_nop.py — Rà soát tự động danh mục 10 mục của sổ tay (mục 6) và ghi manifest SHA-256.

    python releases/kiem_tra_truoc_khi_nop.py              # chỉ kiểm tra
    python releases/kiem_tra_truoc_khi_nop.py --manifest   # kiểm tra và ghi releases/v1.0.0/MANIFEST_SHA256.csv

Các mục cần xác nhận thủ công hoặc đối chiếu trên GitHub được đánh dấu "nhóm tự làm".
"""
import argparse, csv, hashlib, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ok_all = True


def report(i, name, ok, detail):
    global ok_all
    mark = {True: "ĐẠT", False: "CHƯA ĐẠT", None: "NHÓM TỰ LÀM"}[ok]
    if ok is False: ok_all = False
    print(f"{i:>2}. [{mark}] {name}: {detail}")


# 1. 7 thư mục chuẩn
need = ["docs", "data", "notebooks", "prompts", "claims", "reports", "releases"]
miss = [d for d in need if not (ROOT / d).is_dir()]
report(1, "7 thư mục chuẩn", None if not miss else False, ("đủ 7 thư mục; công khai repo/cấp quyền cho giảng viên trên GitHub" if not miss else f"thiếu {miss}"))

# 2. README 5 mục
rd = (ROOT / "README.md").read_text(encoding="utf-8")
sec = ["Objectives", "Dataset Description", "Workflow", "Setup Instructions", "Limitations"]
ms = [s for s in sec if s not in rd]
report(2, "README đủ 5 mục", not ms, "đủ 5 mục" if not ms else f"thiếu {ms}")

# 3. 8 biểu mẫu không trống
docs = ["01_CLINICAL_QUESTION_TEMPLATE.md", "02_DATA_AUDIT_TEMPLATE.md", "03_LITERATURE_REVIEW_TEMPLATE.md", "04_REPRODUCIBILITY_PLAN_TEMPLATE.md",
        "05_STATISTICAL_ANALYSIS_PLAN.md", "06_MODEL_EVALUATION_TEMPLATE.md", "07_ETHICAL_REVIEW_TEMPLATE.md", "08_PROJECT_REFLECTION_TEMPLATE.md"]
bad = []
for d in docs:
    p = ROOT / "docs" / d
    if not p.exists(): bad.append(f"{d} (không có)"); continue
    t = p.read_text(encoding="utf-8")
    if len(t.split()) < 300 or re.search(r"\bTODO\b|\bTBD\b|lorem ipsum", t, re.I): bad.append(d)
group = sum((ROOT / "docs" / d).read_text(encoding="utf-8").count("nhóm điền") for d in docs if (ROOT / "docs" / d).exists())
report(3, "8 biểu mẫu docs/01–08 có nội dung", False if bad else None,
       f"trống/thiếu: {bad}" if bad else
       f"8/8 có nội dung, {group} ô phân công chưa điền. Cần kiểm tra các mục còn chờ xác nhận.")

# 4. Từ điển dữ liệu khớp tên cột
dd = (ROOT / "data" / "DATA_DICTIONARY.md").read_text(encoding="utf-8")
cols_dd = re.findall(r"^\| `([^`]+)` \|", dd, re.M)
with open(ROOT / "data" / "processed" / "tap_phan_tich_gop_903.csv", encoding="utf-8") as f:
    cols = next(csv.reader(f))
report(4, "Từ điển khớp tên cột của tập phân tích gộp", cols_dd == cols, f"{len(cols_dd)}/{len(cols)} cột, đúng thứ tự" if cols_dd == cols else f"lệch: {set(cols) ^ set(cols_dd)}")

# 5. Trích dẫn đã kiểm chứng
lr = (ROOT / "docs" / "03_LITERATURE_REVIEW_TEMPLATE.md").read_text(encoding="utf-8")
rows = re.findall(r"^\| (\d+) \| .*? \| (khớp[^|]*) \|", lr, re.M)
report(5, "Hồ sơ xác minh trích dẫn trong docs/03", len(rows) >= 22, f"{len(rows)} tài liệu có kết quả 'khớp' ở mục 4")

# 6. Kiểm định có giả định + KTC
need6 = ["04_box_tidwell.csv", "05_vif.csv", "07_OR_khi_bo_diem_anh_huong.csv", "02_kiem_dinh_little_mcar.csv"]
m6 = [x for x in need6 if not (ROOT / "reports" / "ket_qua" / "bo_sung" / x).exists()]
report(6, "Kiểm tra giả định, báo KTC/cỡ ảnh hưởng", False if m6 else None,
       f"thiếu {m6}" if m6 else
       "Có tệp kết quả Box–Tidwell, VIF, Cook và Little. Cần đối chiếu KTC hoặc cỡ ảnh hưởng của từng phép kiểm định.")

# 7. Khai báo AI + prompts
ai = (ROOT / "docs" / "AI_USAGE_DECLARATION.md").exists() and (ROOT / "prompts" / "PROMPT_LOG.md").exists()
npr = len(re.findall(r"^### P\d+", (ROOT / "prompts" / "PROMPT_LOG.md").read_text(encoding="utf-8"), re.M)) if ai else 0
report(7, "Khai báo AI và lịch sử prompt", None if ai else False,
       f"Có bản khai và {npr} mục prompt. Thành viên xác nhận tính đầy đủ, việc kiểm chứng và chữ ký."
       if ai else "thiếu bản khai hoặc nhật ký prompt")

# 8. Claim register liên kết bằng chứng
cr = list(csv.DictReader(open(ROOT / "claims" / "CLAIM_REGISTER.csv", encoding="utf-8-sig")))
mf = [p for r in cr for p in [x.strip().split(" ")[0] for x in r["bang_chung"].split(";")] if p and not (ROOT / p).exists()]
noconf = [r["ma"] for r in cr if not r["do_tin_cay"].strip()]
report(8, "Claim Register liên kết bằng chứng", not mf and not noconf, f"{len(cr)} tuyên bố, mọi file bằng chứng tồn tại, đều có mức tin cậy" if not mf and not noconf else f"thiếu file {mf} / thiếu mức tin cậy {noconf}")

# 9. Bí mật và thông tin nhạy cảm
SECRET = re.compile(r"(sk-[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----|"
                    r"xox[baprs]-[A-Za-z0-9-]{10,}|AIza[0-9A-Za-z_-]{35}|(?i:(api[_-]?key|secret|password|passwd|token)\s*[:=]\s*['\"][^'\"\s]{8,}))")
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
hits, emails, author_mails = [], [], set()
skip_dirs = {".git", "node_modules", ".venv", "venv", "raw"}
for p in ROOT.rglob("*"):
    if not p.is_file() or set(p.relative_to(ROOT).parts) & skip_dirs: continue
    if p.suffix.lower() not in {".py", ".js", ".md", ".csv", ".json", ".ipynb", ".txt", ".yml", ".yaml", ".toml", ".cfg", ".ini", ""}: continue
    try: t = p.read_text(encoding="utf-8", errors="ignore")
    except Exception: continue
    if SECRET.search(t): hits.append(str(p.relative_to(ROOT)))
    for e in EMAIL.findall(t):
        if e.endswith("hust.edu.vn"): author_mails.add(e); continue  # e-mail tác giả/GVHD in trên bài báo: chủ ý, không phải dữ liệu bệnh nhân
        if not e.endswith("example.com") and "noreply" not in e: emails.append(f"{p.relative_to(ROOT)}: {e}")
envs = [str(p.relative_to(ROOT)) for p in ROOT.rglob(".env*") if ".git" not in p.parts]
report(9, "Quét mẫu khóa API, tệp .env và địa chỉ e-mail", not hits and not envs and not emails,
       f"không thấy mẫu khóa phổ biến hay tệp .env trong phạm vi quét; {len(author_mails)} e-mail @hust.edu.vn của tác giả/GVHD in trên bài báo (chủ ý)" if not hits and not envs and not emails else f"khóa: {hits}; .env: {envs}; e-mail: {emails[:5]}")

# 10. Release
pk = ROOT / ".git" / "packed-refs"
tag = (ROOT / ".git" / "refs" / "tags" / "v1.0.0").exists() or (pk.exists() and "refs/tags/v1.0.0" in pk.read_text())
report(10, "Bản phát hành v1.0.0", None, ("tag git v1.0.0 đã có; " if tag else "chưa có tag git; ") + "tạo Release trên GitHub (releases/ISSUES_VA_MILESTONES.md mục 6)")

ap = argparse.ArgumentParser(); ap.add_argument("--manifest", action="store_true"); a = ap.parse_args()
if a.manifest:
    out = ROOT / "releases" / "v1.0.0" / "MANIFEST_SHA256.csv"; out.parent.mkdir(parents=True, exist_ok=True)
    files = sorted(p for d in ["reports/ket_qua", "data/processed", "claims"] for p in (ROOT / d).rglob("*") if p.is_file() and p.suffix in {".csv", ".json"})
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["duong_dan", "sha256", "bytes"])
        for p in files: w.writerow([p.relative_to(ROOT).as_posix(), hashlib.sha256(p.read_bytes()).hexdigest(), p.stat().st_size])
    print(f"Manifest: {len(files)} tệp → {out.relative_to(ROOT)}")
sys.exit(0 if ok_all else 1)
