# Nhật ký Tiến hóa Veren (`EVOLUTION-LOG`)

Theo dõi liên tục các cải tiến về **Bộ não (Quy tắc/Playbook)**, **Giác quan (Đọc/Kiểm chứng)**, **Công cụ (Skills/Plugins/Scripts)** và **Điều phối Quota** để đảm bảo Veren tự hoàn thiện qua từng phiên làm việc.

---

## `v1.0.0` — `2026-12-14` — Đóng gói Di động 3-2-1 & Tăng tốc QLVB Chế độ Sinh tồn
- **Giác quan đọc hồ sơ (`sync_cong_van_kb.py`, `qlvb_fast_triage.py`):**
  - Chuyển sang mở nhị phân `open("\\\\?\\" + abspath, "rb")` → `stream=` / `io.BytesIO` để chống triệt để lỗi `WinError 3` đường dẫn >260 ký tự trên Google Drive.
  - Bổ sung bộ lọc bảo mật `MẬT` / `TỐI MẬT` / `TUYỆT MẬT` / `BÍ MẬT NHÀ NƯỚC` chạy tự động trước khi trích nội dung (đã chặn an toàn `35186/SNNMT-BTTĐC`).
- **Hiệu suất & Quota (`survival-autopilot.ps1`, `pyproject.toml`):**
  - Chuẩn hóa `.venv` qua `pyproject.toml`; thêm telemetry `quota-telemetry.jsonl`, kiểm tra sức khỏe `local-rag` (`729.4 MB`), và cảnh báo ngưỡng quota tự động.
  - Xử lý trọn vẹn `192` văn bản QLVB Đợt 9–11 chỉ tiêu hao `2%` quota tuần / `1%` quota 5h Antigravity Gemini.
- **Khả năng phục hồi & Tự tiến bộ:**
  - Đóng gói `veren-core` theo chuẩn 3-2-1 (`Git/GitHub Private` + `Google Drive` + `Ổ D:\Veren_Backups`), kèm `restore-veren.ps1` và `self-audit-veren.ps1`.
