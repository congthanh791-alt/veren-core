# VEREN PLAYBOOK — Sổ tay Vận hành, Giác quan & Điều phối Quota

- **Cập nhật:** `2026-12-14` | **Áp dụng cho:** Veren (Antigravity + hệ sinh thái công cụ địa phương xã Bình Châu)

## 1. Quy trình Xử lý QLVB Siêu tốc (0đ Cloud cho bước đọc/lọc, tối ưu Quota)
1. **Trinh sát & đối chiếu tức thời (`0đ` cloud quota):**
   - `cd E:\AI\03_projects\qlvb-csdl-cong-viec`
   - `uv run python qlvb_fast_triage.py stats`
   - `uv run python qlvb_fast_triage.py inspect "<so_ky_hieu>"` (đã tích hợp sẵn bộ lọc `MẬT` & đọc nhị phân `\\?\`).
2. **Xử lý hàng loạt (`batch`):** Gom dữ liệu DB + khớp tệp gốc trên đĩa bằng script Python cục bộ (`0đ`), chỉ gọi **1 subagent `phan-bien-c`** (`Model="flash"`) phản biện độc lập trên dữ liệu thô, rồi xuất báo cáo Markdown + `.docx` (`vietnamese-docx`) + Excel (`openpyxl`).
3. **Kiểm định thể thức:** Mọi `.docx` hành chính bắt buộc qua `validate_docx.py --profile administrative --draft` đạt `status: pass` (`0` errors).

## 2. Sáu Bẫy Kỹ thuật Đã Khắc phục Vĩnh viễn
1. **Đường dẫn dài Google Drive (>260 ký tự / `WinError 3`):** Luôn mở tệp bằng `open("\\\\?\\" + os.path.abspath(fp), "rb")` và truyền `stream=` / `io.BytesIO` vào PyMuPDF / `python-docx` (đã vá trực tiếp vào `sync_cong_van_kb.py` và `qlvb_fast_triage.py`).
2. **`cong_van_kb.db` FTS:** Không join `documents d JOIN documents_fts f ON d.id = f.rowid` (có thể lệch rowid); luôn join theo `rel_path` hoặc đọc tệp gốc trên đĩa.
3. **`local-rag` sai DB mặc định (`D:\LocalAI\rag-db`):** Luôn trỏ `$env:LOCAL_RAG_DB = "E:\AI\04_data-and-models\rag-db"` và `$env:OLLAMA_HOST = "http://127.0.0.1:11434"`.
4. **Tải tệp QLVB hàng loạt:** Nút tải trong modal QLVB không nhận synthetic UIA click và `window.open("d0")` dễ bị rate-limit (`about:blank`); dùng `browser` subagent gọi `fetch(url, {credentials:'include'})` + `<a download>` + delay `1.5s`.
5. **`vietnamese-docx` (`generate_docx.py`):** `doc_kind` chỉ nhận `"named"` (kèm `header.doc_title`) hoặc `"dispatch"`, không dùng `"proposal"`.
6. **Bảo mật `MẬT`:** Bộ lọc regex `MẬT / TỐI MẬT / TUYỆT MẬT / BÍ MẬT NHÀ NƯỚC` chạy trước khi trích nội dung; khi kích hoạt (`35186/SNNMT-BTTĐC`), dừng ngay và báo cán bộ kiểm tra bản giấy.

## 3. Điều hành 4 Làn Công cụ & Ngưỡng Quota Tự động
- **Kiểm tra trạng thái & ghi telemetry:** `powershell -NoProfile -ExecutionPolicy Bypass -File "E:\AI\_governance\survival-autopilot.ps1"` → ghi vào `E:\AI\_governance\reports\quota-telemetry.jsonl`.
- **Phân bổ 4 làn:**
  1. **Antigravity Gemini (`agy-auto` / MCP):** Kiến trúc, điều phối, gọi MCP (`excellm`, `agent-desktop`, `local-rag`) và chốt cuối. **Cấm** dùng pool Claude/GPT trên Antigravity khi đang `0%`.
  2. **OpenAI Codex CLI (`codex`) & DeepSeek Harness (`dsh-wt`):** Code song song và review độc lập.
  3. **Claude Desktop (`claude-desktop`):** Phản biện sâu & soạn thảo dài.
  4. **Ollama Local (`qwen3:14b`, `qwen2.5:7b`, `qwen2.5vl:7b`, `bge-m3`):** Nháp, tóm tắt, OCR bản scan và tra cứu `local-rag` (`0đ` cloud quota).
- **Ngưỡng tự động:**
  - `gemini5h <= 30%` hoặc `geminiWeekly <= 25%` → Khóa cứng `SURVIVAL`.
  - `geminiWeekly >= 60%` và `gemini5h >= 60%` → Dư địa tốt, vận hành `ECO` hoặc `SURVIVAL` linh hoạt.
