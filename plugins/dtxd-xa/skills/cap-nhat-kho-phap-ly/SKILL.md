---
name: cap-nhat-kho-phap-ly
description: Dựng lại kho tri thức pháp lý (_KB) sau khi bổ sung hoặc thay đổi văn bản Word (.doc/.docx) trong thư mục 3. PHAP LY, phân loại văn bản mới và kiểm tra lại toàn bộ trích dẫn trong bộ tiêu chí. Dùng khi người dùng yêu cầu "cập nhật kho pháp lý", "thêm văn bản mới", hoặc bổ sung quy định của UBND tỉnh.
---

# Cập nhật kho pháp lý (_KB)

Thư mục gốc: `g:\My Drive\0. Cong van\3. PHAP LY\`
Kho trích xuất: `g:\My Drive\0. Cong van\3. PHAP LY\_KB\`

**Nguyên tắc:** KHÔNG sửa, đổi tên, di chuyển hay xóa bất kỳ file gốc nào trong các thư mục luật (`3.1.`..`3.6.` hoặc thư mục bổ sung như `3.7. Quy dinh tinh`). Chỉ ghi vào `_KB\`.

## Quy trình (5 bước)

1. **Chuyển đổi file `.doc` cũ (nếu có file mới):**
   Kiểm tra xem có file `.doc` nào chưa có bản `.docx` tương ứng trong `_KB\_nguon-chuyen-doi\`:
   ```powershell
   $root = 'g:\My Drive\0. Cong van\3. PHAP LY'
   $conv = "$root\_KB\_nguon-chuyen-doi"
   Get-ChildItem $root -Recurse -Filter *.doc | Where-Object {
     $_.Extension -eq '.doc' -and $_.FullName -notlike "$root\_KB*" -and -not (Test-Path "$conv\$($_.BaseName).docx")
   }
   ```
   Nếu có, dùng Word COM mở ở chế độ read-only và `SaveAs2(..., 16)` vào `_KB\_nguon-chuyen-doi\`.

2. **Chạy dựng lại kho:**
   ```powershell
   cd "g:\My Drive\0. Cong van\3. PHAP LY\_KB\_tools"
   $env:PYTHONIOENCODING='utf-8'
   uv run build_kb.py
   ```
   Ghi nhận các dòng `CHƯA PHÂN LOẠI:` và `LỖI:`.

3. **Phân loại văn bản mới:**
   Với mỗi văn bản mới chưa phân loại:
   - Mở file `.md` vừa tạo trong `_KB\van-ban\` để đọc tên, trích yếu, **điều khoản hiệu lực thi hành**, và điều khoản bãi bỏ/sửa đổi văn bản cũ.
   - Hỏi hoặc đề xuất phân loại với cán bộ, sau đó thêm mục vào `_KB\_tools\phan-loai.yaml` (`tinh_trang`: `ap_dung` / `thay_bang_vbhn` / `tham_khao` / `ngoai_pham_vi`, `hieu_luc_tu`, `het_hieu_luc_tu`, `bi_thay_the_boi`, `chuyen_tiep`, `linh_vuc`, `agent`, `ghi_chu`).
   - Nếu văn bản mới thay thế hoặc bãi bỏ văn bản cũ (hoặc là VBHN mới hơn), cập nhật `het_hieu_luc_tu` / `bi_thay_the_boi` / `tinh_trang` của văn bản cũ tương ứng.

4. **Chạy tự kiểm tra kho (`--self-test`):**
   ```powershell
   cd "g:\My Drive\0. Cong van\3. PHAP LY\_KB\_tools"
   $env:PYTHONIOENCODING='utf-8'
   uv run build_kb.py --self-test
   ```
   Phải báo `SELF-TEST: ĐẠT`.

5. **Kiểm tra lại trích dẫn trong toàn bộ bộ tiêu chí:**
   ```powershell
   $env:PYTHONIOENCODING='utf-8'
   uv run "g:\My Drive\0. Cong van\3. PHAP LY\_KB\_tools\verify_citations.py" "C:\Users\Thanh\.gemini\config\plugins\dtxd-xa\skills\checklist-dtxd\references" --checklist
   ```
   Nếu văn bản mới làm phát sinh lỗi (ví dụ tiêu chí cũ đang trích văn bản nay đã thành `thay_bang_vbhn`), cập nhật bộ tiêu chí liên quan và chạy lại đến **0 LỖI**.

6. **Báo cáo ngắn** cho cán bộ: số văn bản trước/sau, tổng số Điều, văn bản mới đã gắn nhãn gì, có tiêu chí nào bị ảnh hưởng không.
