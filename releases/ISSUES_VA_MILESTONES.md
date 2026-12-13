# Đưa repo lên GitHub và làm quy trình nhóm

Các thao tác trên GitHub (Issues, Kanban, Pull Request, review, Release) phải do **thành viên nhóm thực hiện thật**. Tài liệu này chỉ chuẩn bị sẵn danh sách và lệnh. Lệnh dùng GitHub CLI (`gh`), cài từ https://cli.github.com và đăng nhập bằng `gh auth login`.

## 1. Tạo repo và đẩy lên

```bash
cd AKI_ICU_Nhom6                      # thư mục đã giải nén, đã có lịch sử git và tag v1.0.0
gh repo create AKI_ICU_Nhom6 --private --source . --remote origin \
   --description "Yếu tố nguy cơ AKI ở bệnh nhân ICU: hồi quy đa biến và kiểm chuẩn mô hình (HUST, Nhóm 6)"
git push -u origin main
git push origin v1.0.0
gh repo edit --add-topic biomedical-statistics,mimic-iv,eicu,acute-kidney-injury,logistic-regression
# cấp quyền cho giảng viên (thay <github-id> bằng tài khoản của thầy):
# gh api -X PUT repos/{owner}/AKI_ICU_Nhom6/collaborators/<github-id> -f permission=read
```

Bảo vệ nhánh `main` (bắt buộc review trước khi merge): *Settings → Branches → Add rule → `main` → Require a pull request before merging → Require approvals: 1*.

## 2. Milestones

```bash
gh api repos/{owner}/{repo}/milestones -f title="M1 · Câu hỏi và kiểm toán dữ liệu" -f description="docs/01, docs/02, notebook 01–03"
gh api repos/{owner}/{repo}/milestones -f title="M2 · Phân tích và đánh giá" -f description="docs/05, docs/06, notebook 04–06"
gh api repos/{owner}/{repo}/milestones -f title="M3 · Minh bạch và đạo đức" -f description="docs/03, docs/07, AI declaration, claims"
gh api repos/{owner}/{repo}/milestones -f title="M4 · Phát hành v1.0.0" -f description="Kiểm tra 10 mục, Release"
```

## 3. Nhãn và Issues

```bash
gh label create "data" -c "1F3864"; gh label create "analysis" -c "0E7C86"; gh label create "docs" -c "6B7280"
gh label create "review" -c "C0392B"; gh label create "group-task" -c "E67E22"
```

Issues đề xuất. Các việc đã xong trong v1.0.0 vẫn nên tạo rồi đóng bằng PR tương ứng để bảng Kanban phản ánh đúng; các issue có nhãn `group-task` là việc **nhóm còn phải tự làm**.

| # | Tiêu đề | Nhãn | Milestone | Trạng thái v1.0.0 |
|---|---|---|---|---|
| 1 | Đối chiếu toàn văn 12 dòng ma trận bằng chứng (docs/03) | docs, group-task | M3 | Cần làm |
| 2 | Điền bảng kiểm chứng của con người và ký xác nhận (AI_USAGE_DECLARATION §3.2, §5) | docs, group-task | M3 | Cần làm |
| 3 | Điền phân công và bài học cá nhân (docs/08 §2.3) | docs, group-task | M3 | Cần làm |
| 4 | GVHD xác nhận không cần phê duyệt IRB (docs/07 §4) | review, group-task | M3 | Cần làm |
| 5 | Chạy lại `python notebooks/run_all.py` trên máy của từng thành viên | review, group-task | M4 | Cần làm |
| 6 | Rà soát poster PDF trong `reports/poster/` | docs, group-task | M4 | Cần làm |
| 7 | Dán nguyên văn prompt P01 vào `prompts/PROMPT_LOG.md` | docs, group-task | M3 | Cần làm |
| 8 | Dựng cohort eICU theo định nghĩa nhãn MIMIC | data | M1 | Xong |
| 9 | Phân tích dữ liệu khuyết: Little MCAR, chỉ báo khuyết | analysis | M1 | Xong |
| 10 | Kiểm tra giả định logistic: Box–Tidwell, VIF, Cook, Hosmer–Lemeshow | analysis | M2 | Xong |
| 11 | Tính cỡ mẫu Riley 2020 và OR phát hiện được | analysis | M2 | Xong |
| 12 | Đánh giá công bằng theo giới, tuổi, dân tộc, nguồn | analysis | M3 | Xong |
| 13 | Sổ đăng ký tuyên bố `claims/CLAIM_REGISTER.csv` | docs | M3 | Xong |
| 14 | Kiểm tra danh mục 10 mục và phát hành v1.0.0 | review | M4 | Xong phần kỹ thuật; còn tạo Release trên GitHub |

Lệnh tạo (ví dụ cho 3 issue đầu; làm tương tự với các dòng còn lại):

```bash
gh issue create -t "Đối chiếu toàn văn 12 dòng ma trận bằng chứng (docs/03)" -l docs,group-task -m "M3 · Minh bạch và đạo đức" \
  -b "Đọc toàn văn từng nghiên cứu, kiểm tra cỡ mẫu, AUROC, hạn chế; đánh dấu cột 'Nhóm đối chiếu toàn văn'."
gh issue create -t "Điền bảng kiểm chứng của con người và ký xác nhận" -l docs,group-task -m "M3 · Minh bạch và đạo đức" \
  -b "docs/AI_USAGE_DECLARATION.md mục 3.2 và 5."
gh issue create -t "Điền phân công và bài học cá nhân (docs/08 §2.3)" -l docs,group-task -m "M3 · Minh bạch và đạo đức" -b ""
```

## 4. Bảng Kanban

```bash
gh project create --owner "@me" --title "AKI-ICU Nhóm 6"
# Thêm các issue vào project (số project lấy từ lệnh trên):
gh project item-add <số-project> --owner "@me" --url https://github.com/<owner>/AKI_ICU_Nhom6/issues/1
```

Cột: *Todo → In progress → In review → Done*. Issue "Xong" kéo thẳng vào Done sau khi PR liên kết được merge.

## 5. Quy trình Pull Request cho mọi thay đổi sau v1.0.0

```bash
git switch -c docs/evidence-matrix-fulltext
# ... sửa docs/03 ...
git commit -am "docs(literature): đối chiếu toàn văn 12 nghiên cứu"
git push -u origin docs/evidence-matrix-fulltext
gh pr create -t "docs: đối chiếu toàn văn ma trận bằng chứng" -b "Closes #1" -r <github-id-thành-viên-còn-lại>
# Thành viên còn lại review:
gh pr review <số-PR> --approve -b "Đã kiểm tra 12 dòng"
gh pr merge <số-PR> --squash --delete-branch
```

## 6. Release v1.0.0

Tag `v1.0.0` đã có sẵn trong lịch sử git. Sau khi đẩy tag:

```bash
gh release create v1.0.0 -t "v1.0.0 · Bản nộp cuối kỳ" -F releases/v1.0.0/RELEASE_NOTES.md \
   reports/slide/Slide_bao_cao_cuoi_ky_AKI_ICU.pptx reports/bai_bao/Bai_bao_AKI_ICU_Nhom6.pdf
```

Nếu nhóm sửa nội dung sau khi hoàn thành các issue `group-task`, nên phát hành `v1.0.1` thay vì sửa lại tag `v1.0.0`.
