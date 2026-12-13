# Veren Core (`veren-core`) — Bộ não, Giác quan & Công cụ Di động

Gói đóng gói chuẩn của trợ lý **Veren (`V`)** phục vụ điều hành P-C-R-E, quản lý văn bản QLVB, kiểm định thể thức `vietnamese-docx` và điều phối đa nguồn lực (Antigravity Gemini / Codex / Claude Desktop / Ollama Local) theo nguyên tắc **3-2-1** và **Tự tiến bộ liên tục (Kaizen)**.

> **Nguyên tắc bảo mật tuyệt đối:** Repo này **CHỈ** chứa mã nguồn, quy tắc, kỹ năng (`skills`), plugins và tài liệu kiến trúc sạch. **Không chứa** CSDL nội bộ (`*.db`), hồ sơ công văn/dự án thật, tài liệu `MẬT`, hay API key/token.

## 1. Cấu trúc Gói Di động
- `brain/` — `GEMINI.md` (danh tính & quy tắc toàn cục), `_governance/` (Design Thinking × P-C-R-E, `VEREN-PLAYBOOK.md`, `survival-autopilot.ps1`), `ARCHITECTURE.md`, `PROJECTS-INDEX.md`.
- `plugins/` — Các plugin nội bộ (`dtxd-xa`, `pcre-dieu-hanh`, `model-router`, `excellm`, `opentakeoff`, `ddc-construction`, `autocad-mcp`).
- `skills/` — Các kỹ năng cốt lõi (`vietnamese-docx`, `agent-desktop`, `agent-desktop-windows`, `mineru`, `graphify`, `ziwei-doushu`, `pdf`, `pptx`, `mcp-builder`, `skill-creator`, `last30days`).
- `engines/` — Mã nguồn sạch của `qlvb-csdl-cong-viec` (`*.py`, `pyproject.toml`) và `agy-model-router`.
- `evolution/` — `EVOLUTION-LOG.md` (nhật ký tự tiến bộ qua từng phiên bản).
- `scripts/` — `sync-and-backup-veren.ps1`, `restore-veren.ps1`, `self-audit-veren.ps1`.

## 2. Đẩy lên GitHub Private (`congthanh791-alt/veren-core`)
1. Tạo 1 **Private Repository** tên `veren-core` trên GitHub (`congthanh791-alt`).
2. Chạy lệnh:
   ```powershell
   git -C "E:\AI\03_projects\veren-core" push -u origin main
   ```

## 3. Khôi phục Veren trên PC Mới (trong 5 phút)
Trên máy tính mới (đã cài `git`, `uv`, `node`, `ollama`):
1. Giải nén `veren-core-*.zip` (từ `Google Drive\Veren_Backup` hoặc `git clone` từ GitHub Private).
2. Chạy kiểm thử trước:
   ```powershell
   powershell -NoProfile -ExecutionPolicy Bypass -File ".\scripts\restore-veren.ps1" -DryRun
   ```
3. Khôi phục thật:
   ```powershell
   powershell -NoProfile -ExecutionPolicy Bypass -File ".\scripts\restore-veren.ps1"
   ```
4. Nạp lại `LOCAL_RAG_DB` (nếu có) và chạy `self-audit-veren.ps1` để xác nhận toàn bộ giác quan hoạt động bình thường.

## 4. Vòng lặp Tự Tiến bộ Liên tục (Kaizen)
- Sau mỗi cải tiến hệ thống hoặc cuối ngày làm việc:
  1. Cập nhật bài học vào `brain/_governance/VEREN-PLAYBOOK.md` và `evolution/EVOLUTION-LOG.md`.
  2. Chạy `.\scripts\self-audit-veren.ps1` kiểm tra sức khỏe 5 chỉ số.
  3. Chạy `.\scripts\sync-and-backup-veren.ps1 -IncludeLocalState -Push` để đồng bộ đa địa điểm (GitHub + Google Drive + Ổ D).
