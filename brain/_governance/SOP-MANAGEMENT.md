# SOP Quản Lý Tài Sản AI (`E:\AI`)

Bộ quy tắc vận hành chuẩn giúp hệ thống Antigravity và kho `E:\AI` luôn **gọn gàng**, **liên kết mạng lưới rõ ràng**, **không tràn Context Budget**, và **dễ bảo trì**.

---

## 1. Quy Tắc Context Budget (Hiệu Quả AI)

- **Ngưỡng mục tiêu:** Giữ tổng số **model-invoked skills ≤ 45** và **MCP servers chỉ bật những cái đang dùng hàng ngày**.
- **Phân tầng Plugin:**
  - **Core (Luôn bật):** `dtxd-xa`, `pcre-dieu-hanh`, `ddc-construction`, `opentakeoff`, `autocad-mcp`, `excellm`, `gdocs`, `gdrive`, `academic-research-skills`, `mattpocock-skills`, `superpowers`, `model-router`.
  - **On-Demand (Tắt mặc định, bật khi cần dùng):** `chatcut`, `canva`, `firecrawl`, `gemini-api`, `google-antigravity-sdk`, `chrome-devtools-plugin`.
  - **Loại bỏ (`bloat`):** `data-agent-kit-plugin` (40 skill GCP/BigQuery).
- **Cách bật/tắt chuẩn:** Thực hiện trong trang **Customizations** của Antigravity (không sửa tay `config.json`).

---

## 2. Quy Tắc 7 Vùng Lưu Trữ Trên `E:\AI\`

```text
E:\AI\
├── _governance\                 # Registry v2.0, graph.mmd, audit-system.ps1, cleanup-plan.ps1
├── 01_core-registry\            # Skills & Plugins (liên kết Junction với C:\Users\Thanh\.gemini\config\)
├── 02_active-engines\           # Engine chạy thực tế (autocad-mcp, excellm, opentakeoff, ddc, local-rag, ziwei)
├── 03_projects\                 # Dự án nội bộ & scratch-docs
├── 04_data-and-models\          # rag-db & ollama-models (OLLAMA_MODELS)
├── 05_workflows-and-automation\ # n8n-workflows
└── 06_reference-and-archive\    # Mã nguồn tham khảo (KHÔNG cài .venv / node_modules)
```

### 4 Luật Vàng Khi Thêm Repo Mới
1. **Không giữ file `.zip` sau khi giải nén.**
2. **Ưu tiên `git clone --depth 1` thay vì tải `-main.zip`** và đặt đúng vùng (`02_`, `03_` hoặc `06_`).
3. **Đặt tên thư mục theo chuẩn `kebab-case`**, không để lẫn driver/bộ cài vào `E:\AI\`.
4. **Cập nhật `E:\AI\_governance\registry.json` & `graph.mmd`** mỗi khi thêm engine hoặc dự án mới.

---

## 3. Lịch Bảo Trì Định Kỳ

```powershell
# Kiểm toán toàn hệ thống (an toàn 100%, chỉ đọc)
powershell -ExecutionPolicy Bypass -File "E:\AI\_governance\audit-system.ps1"
```


---

## 4. Chuẩn Soạn Thảo Văn Bản & Xuất Word (`/vietnamese-docx`)

- Mọi văn bản, công văn, báo cáo, phiếu tham mưu và nội dung soạn thảo tiếng Việt của cả **Antigravity** và **DeepSeek Harness** (chia sẻ qua `C:\Users\Thanh\.agents\skills\vietnamese-docx`) đều bắt buộc tuân thủ quy chuẩn `vietnamese-docx`.
- Xuất `.docx` bằng `fill_template.py` / `generate_docx.py` và kiểm tra bằng `validate_docx.py` trước khi bàn giao.
