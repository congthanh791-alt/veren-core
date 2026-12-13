---
name: khoi-tao-du-an
description: Tạo thư mục dự án đầu tư xây dựng chuẩn tại E:\DU AN\<mã>_<tên>\ với 7 thư mục giai đoạn, thư mục 00_AI_Ra soat và file HO-SO-TOM-TAT.md có metadata YAML. Dùng khi người dùng muốn khởi tạo, thêm mới hoặc chuẩn hóa thư mục một dự án.
---

# Khởi tạo thư mục dự án đầu tư xây dựng

## Khi nào dùng
Khi cán bộ yêu cầu tạo dự án mới (ví dụ: *"Khởi tạo dự án mới: Trường mầm non xã, tổng mức 25 tỷ, vốn ngân sách xã"*).

## Quy trình

1. **Thu thập thông tin cơ bản** (từ câu lệnh của cán bộ; nếu thiếu thông tin không bắt buộc thì để mặc định và nhắc cán bộ cập nhật sau):
   - Mã dự án (`--ma`, nếu chưa có gợi ý dạng `DT-YYYY-NNN`, kiểm tra `E:\DU AN\` để không trùng);
   - Tên đầy đủ tiếng Việt (`--ten-day-du`) và tên ngắn không dấu (`--ten`);
   - Tổng mức đầu tư bằng đồng (`--tmdt`, ví dụ 25 tỷ -> `25000000000`);
   - Nguồn vốn (`--nguon-von`, mặc định `"Ngân sách cấp xã"`);
   - Nhóm dự án (`--nhom`: A/B/C — nếu cán bộ chưa nêu, tra nhanh `checklist-dtxd/references/nguong-chung.md` để gợi ý sơ bộ);
   - Loại, cấp công trình (`--cap`);
   - Chủ đầu tư (`--chu-dau-tu`, mặc định `"UBND xã"`);
   - Giai đoạn hiện tại (`--giai-doan`, chọn 1 trong 7 thư mục `01_Chu truong` .. `07_Quyet toan`).

2. **Chạy script khởi tạo:**
```powershell
$env:PYTHONIOENCODING='utf-8'
uv run "C:\Users\Thanh\.gemini\config\plugins\dtxd-xa\scripts\khoi_tao_du_an.py" `
  --ma "<MA>" --ten "<Ten ngan>" --ten-day-du "<Tên đầy đủ>" `
  --tmdt <so_dong> --nguon-von "<nguồn vốn>" --nhom <C> `
  --cap "<loại, cấp>" --chu-dau-tu "<chủ đầu tư>" --giai-doan "<01_Chu truong>"
```

3. **Báo lại cho cán bộ:**
   - Đường dẫn thư mục vừa tạo và link tới `HO-SO-TOM-TAT.md`;
   - Nhắc cán bộ bỏ hồ sơ gốc (`.docx`, `.pdf`, `.xlsx`) vào đúng thư mục `01_`..`07_` (nhắc không bỏ tài liệu MẬT);
   - Câu lệnh mẫu để bắt đầu rà soát (ví dụ: *"Rà soát giai đoạn chuẩn bị đầu tư dự án `<MA>`"*).
