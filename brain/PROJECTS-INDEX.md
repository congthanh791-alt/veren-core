# SỔ CÁI QUẢN LÝ HỆ THỐNG DỰ ÁN — Ổ ĐĨA `E:\`

**Cập nhật:** 12/12/2026 | **Sổ đăng ký cấu trúc (JSON):** [registry.json](file:///E:/AI/_governance/registry.json) | **Trung tâm AI:** [README.md](file:///E:/AI/README.md)

---

## 1. Kiến trúc 3 Trục trên Ổ `E:\` & Liên kết Đám mây

```mermaid
flowchart TB
  E["Ổ E:\ (Trung tâm Dự án & AI)"]
  E --> AI["E:\AI\ (Hệ sinh thái AI, Code, Engines & Nghiên cứu)"]
  E --> DUAN["E:\DU AN\ (Hồ sơ Đầu tư Xây dựng — Chuẩn dtxd-xa 7 giai đoạn)"]
  E --> WORKDB["E:\WorkDB\ (Kho dữ liệu QLVB, SiYuan, n8n, Backup)"]
  GDRIVE["G:\My Drive\ (Bản sao lưu đám mây: 1. Du an & DE_TAI)"] -.->|Đồng bộ theo nhu cầu| E
```

- **Quy tắc bất biến:** Không tạo thư mục project rời trực tiếp tại gốc `E:\` hoặc `C:\Users\Thanh\`. Mọi project mới phải đi vào đúng trục tương ứng (`E:\AI\03_projects\`, `E:\AI\02_active-engines\`, hoặc `E:\DU AN\`).

---

## 2. Danh mục Dự án Đang hoạt động (`E:\AI\03_projects\`)

| STT | Tên Project | Lĩnh vực | VCS / Đặc thù | Đường dẫn |
|---:|---|---|---|---|
| 1 | `qlvb-csdl-cong-viec` | Hành chính công & Điều hành P-C-R-E | CSDL `qlvb_congviec.db` + `nhat-ky-pcre\` | [qlvb-csdl-cong-viec](file:///E:/AI/03_projects/qlvb-csdl-cong-viec) |
| 2 | `gia-su-minh-duc` | Phần mềm / Giáo dục | Git repo chính | [gia-su-minh-duc](file:///E:/AI/03_projects/gia-su-minh-duc) |
| 3 | `gia-su-minh-duc-wt-curriculum` | Phần mềm / Giáo dục | Git worktree (`curriculum`) | [gia-su-minh-duc-wt-curriculum](file:///E:/AI/03_projects/gia-su-minh-duc-wt-curriculum) |
| 4 | `agy-model-router` | Hạ tầng AI / Routing | Nguồn plugin `model-router` | [agy-model-router](file:///E:/AI/03_projects/agy-model-router) |
| 5 | `scratch-docs` | Soạn thảo văn bản (`vietnamese-docx`) | Chứa hồ sơ cá nhân/đặc biệt (`ly-lich-dang-nguyen-cong-thanh`) | [scratch-docs](file:///E:/AI/03_projects/scratch-docs) |
| 6 | `research-last30days` | Nghiên cứu xu hướng (`/last30days`) | Chuyển từ `Documents\Last30Days` (có NTFS Junction giữ tương thích) | [research-last30days](file:///E:/AI/03_projects/research-last30days) |

---

## 3. Danh mục Engine Chạy Nền & MCP (`E:\AI\02_active-engines\`)

| STT | Engine | Vai trò | VCS | Đường dẫn |
|---:|---|---|---|---|
| 1 | `autocad-mcp` | Điều khiển AutoCAD 2024 & DXF/DWG | Git | [autocad-mcp](file:///E:/AI/02_active-engines/autocad-mcp) |
| 2 | `excellm` | Tự động hóa Excel (COM + openpyxl) | Git | [excellm](file:///E:/AI/02_active-engines/excellm) |
| 3 | `local-rag-mcp` | RAG cục bộ (`rag-db` + Ollama) | Git | [local-rag-mcp](file:///E:/AI/02_active-engines/local-rag-mcp) |
| 4 | `opentakeoff` | Bóc tách khối lượng bản vẽ PDF/CAD | — | [opentakeoff](file:///E:/AI/02_active-engines/opentakeoff) |
| 5 | `ddc-construction-skills` | 238 kỹ năng xây dựng & dự toán | — | [ddc-construction-skills](file:///E:/AI/02_active-engines/ddc-construction-skills) |
| 6 | `ziwei-doushu` | Engine lập lá số Tử Vi Đẩu Số | — | [ziwei-doushu](file:///E:/AI/02_active-engines/ziwei-doushu) |

---

## 4. Kho Dự án Đầu tư Xây dựng & Dữ liệu Nghiệp vụ (`E:\DU AN\` & `E:\WorkDB\`)

### `E:\DU AN\` (Quản lý theo plugin `dtxd-xa`)
- [Duong_giao_thong_lien_ap](file:///E:/DU AN/Duong_giao_thong_lien_ap)
- [MAU-001_Duong GT xa](file:///E:/DU AN/MAU-001_Duong GT xa)
- [NGUON THUONG XUYEN](file:///E:/DU AN/NGUON THUONG XUYEN)

*(27 thư mục dự án khác trên `G:\My Drive\1. Du an\` và 11 thư mục đề án trên `G:\My Drive\DE_TAI\` vẫn giữ nguyên trên Google Drive làm bản sao lưu đám mây.)*

### `E:\WorkDB\` (Dữ liệu nghiệp vụ & Tự động hóa)
- [E:\WorkDB](file:///E:/WorkDB) — gồm `01_raw_drive`, `02_inbox_qlvb`, `03_archive_docs`, `04_siyuan_workspace`, `05_n8n_data`, `06_gin_helper`, `99_backups`, `extractor`.

---

## 5. Kho Tham khảo & Thư viện Đã Quy hoạch (`E:\AI\06_reference-and-archive\`)

- [system_prompts_leaks](file:///E:/AI/06_reference-and-archive/system_prompts_leaks) *(Git repo — chuyển từ `C:\Users\Thanh\system_prompts_leaks`)*
- [design-thinking-library](file:///E:/AI/06_reference-and-archive/design-thinking-library) *(Thư viện PDF Design Thinking & Thể chế — chuyển từ `E:\design thinking`)*
- Cùng các kho mã nguồn tham khảo có sẵn: `agent-desktop-src`, `desktop-tutorial`, `graphify-src`, `stirling-pdf`, `superpowers-src`, `ui-ux-pro-max-skill`.

---

## 6. Quy chuẩn Quản lý Project Mới

1. **Đặt tên:** Dùng `kebab-case` tiếng Việt không dấu hoặc tiếng Anh rõ nghĩa (ví dụ: `quan-ly-du-an-xa`), riêng dự án ĐTXD cấp xã dùng `<MÃ>_<Tên>` theo chuẩn `khoi-tao-du-an`.
2. **Phân vùng đích:**
   - Code, web app, script, nghiên cứu AI → `E:\AI\03_projects\<tên-project>\`
   - MCP server / Engine dùng chung cho nhiều project → `E:\AI\02_active-engines\<tên-engine>\`
   - Hồ sơ công trình ĐTXD → `E:\DU AN\<mã>_<tên>\`
   - Mã nguồn tham khảo / sách / tài liệu nền → `E:\AI\06_reference-and-archive\<tên>\`
3. **Cập nhật sổ cái:** Khi thêm hoặc lưu trữ (archive) project mới, cập nhật 1 dòng vào `E:\AI\PROJECTS-INDEX.md` và thêm node vào `E:\AI\_governance\registry.json`.
4. **Ghi chú dọn dẹp tương lai:** Thư mục `D:\Downloads\ziwei-doushu-main` là bản tải trùng với engine đang chạy tại `E:\AI\02_active-engines\ziwei-doushu` — có thể xóa khi dọn `D:\Downloads\`.
