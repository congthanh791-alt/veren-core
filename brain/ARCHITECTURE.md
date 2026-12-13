# Kiến trúc Hệ thống Quản lý Tài sản AI (`E:\AI`)

Tài liệu này quy định chuẩn mực tổ chức, đặt tên, vòng đời và quản trị mạng lưới cho toàn bộ **Skills, Plugins, MCP Engines, Projects, Data/Models và Reference Repos** trên ổ đĩa `E:\AI\`.

---

## 1. Cấu trúc 7 Vùng Chuẩn (Zone-Based Architecture)

```text
E:\AI\
├── README.md                          # Trung tâm điều phối (Master Index & Mermaid Network)
├── ARCHITECTURE.md                    # Chuẩn kiến trúc & quy ước đặt tên
├── _governance\                       # Bộ máy kiểm toán, registry.json (v2.0), SOP & scripts
├── 01_core-registry\                  # Lưu trữ chuẩn Skills & Plugins (liên kết Junction với C:\Users\Thanh\.gemini\config\)
├── 02_active-engines\                 # Engine/MCP Server đang chạy thực tế (Python .venv / Node)
├── 03_projects\                       # Dự án ứng dụng nội bộ & công cụ tự phát triển
├── 04_data-and-models\                # Kho dữ liệu cục bộ (rag-db) & LLM weights (ollama-models)
├── 05_workflows-and-automation\       # Kịch bản tự động hóa (n8n workflows)
└── 06_reference-and-archive\          # Mã nguồn tham khảo (read-only) & lưu trữ
```

---

## 2. Quy ước Đặt tên & Phân loại

1. **Định dạng tên thư mục:** Dùng `kebab-case` viết thường (ví dụ `autocad-mcp`, `local-rag-mcp`, `qlvb-csdl-cong-viec`), không giữ hậu tố `-main` hay tên viết hoa lộn xộn.
2. **Đánh số thứ tự vùng (`01_` → `06_`):** Sắp xếp theo mức độ gắn kết trực tiếp với phiên chạy AI (từ lớp định nghĩa Skill/Plugin → lớp thực thi Engine → Dự án → Dữ liệu/Model → Workflow → Tham khảo).
3. **Phân miền nghiệp vụ (6 Domains):**
   - `public-admin`: Hành chính công & Đầu tư xây dựng cấp xã (`dtxd-xa`, `pcre-dieu-hanh`, `qlvb-csdl-cong-viec`).
   - `construction-cad-bim`: Xây dựng, CAD, BIM & Bóc tách khối lượng (`autocad-mcp`, `opentakeoff`, `ddc-construction`).
   - `software-engineering`: Kỹ thuật phần mềm, Debug & AI Dev (`superpowers`, `mattpocock-skills`, `chrome-devtools-plugin`, `model-router`, `gia-su-minh-duc`).
   - `data-research-web`: Dữ liệu, Nghiên cứu học thuật & Web (`academic-research-skills`, `local-rag-mcp`, `firecrawl`, `mineru`, `last30days`, `data-agent-kit-plugin`).
   - `creative-media`: Thiết kế đồ họa & Dựng video (`canva`, `chatcut`, `ui-ux-pro-max-skill`).
   - `personal-utility`: Văn phòng, Tự động hóa & Cá nhân (`excellm`, `gdocs`, `gdrive`, `vietnamese-docx`, `ziwei-doushu`, `composio`, `n8n-workflows`).

---

## 3. Quy tắc Vòng đời & Liên kết Mạng lưới

1. **Nguyên tắc Single Source of Truth (`registry.json` v2.0):** Mọi node và cạnh phụ thuộc (`uses_engine`, `reads_data`, `source_of`, `git_worktree`) phải được khai báo trong [registry.json](file:///E:/AI/_governance/registry.json) và trực quan hóa trong [graph.mmd](file:///E:/AI/_governance/graph.mmd).
2. **Quản lý phụ thuộc qua Junction / Symlink:**
   - Không nhân bản thủ công skills giữa `C:\Users\Thanh\.gemini\config\`, `.agents\skills` và `.claude\skills`; dùng Windows Junction / Symlink.
   - Khi di chuyển engine có `.venv` hoặc `git worktree`, bắt buộc kiểm tra và sửa lại editable `.pth` / `git worktree repair`.
3. **Vòng đời tài sản:**
   - Thử nghiệm mới → đặt trong `03_projects\` (hoặc `03_projects\scratch-docs\`).
   - Khi trở thành công cụ chạy MCP/Skill thường trực → thăng hạng lên `02_active-engines\` và đăng ký cạnh `uses_engine`.
   - Khi chỉ để đọc tham khảo → chuyển xuống `06_reference-and-archive\` (không cài `node_modules` / `.venv`).
4. **Ngưỡng Context Budget:** Giữ tổng số model-invoked skills đang bật ≤ 45 và tắt các plugin nhóm `on-demand` / `bloat` (`data-agent-kit-plugin`, `firecrawl`, `chatcut`, `canva`...) khi không dùng.
