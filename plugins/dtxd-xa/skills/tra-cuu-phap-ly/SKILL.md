---
name: tra-cuu-phap-ly
description: Cách tra cứu kho pháp lý đầu tư xây dựng (_KB) để tìm đúng Điều, kiểm tra hiệu lực theo ngày hành vi và trích dẫn đúng định dạng. Bắt buộc dùng trước khi bất kỳ agent dtxd-xa nào đưa ra căn cứ pháp lý.
---

# Tra cứu kho pháp lý (_KB)

Đường dẫn kho: `g:\My Drive\0. Cong van\3. PHAP LY\_KB\`

| Tệp | Dùng để |
|---|---|
| `MUC-LUC.md` | Xem danh mục văn bản: tình trạng, hiệu lực, văn bản thay thế, ghi chú. **Đọc đầu tiên.** |
| `DIEU-INDEX.tsv` | Chỉ mục từng Điều, gồm các cột `so_hieu`, `dieu`, `tieu_de`, `chuong`, `tinh_trang`, `hieu_luc_tu`, `het_hieu_luc_tu`, `file`, `line` |
| `van-ban/<số hiệu>.md` | Toàn văn, mỗi Điều mở đầu bằng `### Điều N. ...` |
| `phu-luc/<số hiệu>__phu-luc.md` | Mẫu biểu, phụ lục (ví dụ mẫu tờ trình, mẫu báo cáo thẩm tra trong phụ lục VBHN 91/2026) |
| `_tools/phan-loai.yaml` | Nguồn của phân loại. Chỉ sửa khi cán bộ yêu cầu. |

## Quy trình tra cứu (5 bước)

1. **Xác định ngày hành vi.** Đó là ngày ký quyết định, ngày trình, ngày phát hành HSMT, ngày ký hợp đồng, ngày nghiệm thu... được ghi trong hồ sơ. Hồ sơ không có ngày thì ghi "chưa xác định ngày" và dùng ngày rà soát.
2. **Tìm Điều.** Grep từ khóa trong cột `tieu_de` của `DIEU-INDEX.tsv`, hoặc grep thẳng trong `van-ban/*.md`. Ví dụ:
   `Select-String -Path "...\_KB\van-ban\74_VBHN_VPQH.md" -Pattern "chỉ định thầu"`
3. **Đọc nguyên văn.** Mở file tại số dòng `line` và đọc toàn bộ Điều, đến tiêu đề `### Điều` kế tiếp. Không kết luận khi chỉ dựa vào tiêu đề Điều.
4. **Kiểm tra hiệu lực tại ngày hành vi:**
   - chỉ dùng văn bản có `tinh_trang = ap_dung`, và chỉ dùng `tham_khao` khi không còn lựa chọn nào khác;
   - phải thỏa `hieu_luc_tu ≤ ngày hành vi`, và nếu có `het_hieu_luc_tu` thì ngày hành vi phải `< het_hieu_luc_tu`;
   - văn bản có VBHN thì **agent trích VBHN trong phiếu rà soát**; *lưu ý:* không bắt lỗi văn bản hành chính gốc của cơ quan nhà nước chỉ vì viện dẫn Luật/Nghị định gốc (còn hiệu lực tại ngày ký) thay vì VBHN — VBHN chỉ dùng để tra cứu và có thể ban hành sau ngày ký văn bản hồ sơ;
   - văn bản bị sửa đổi mà chưa có VBHN thì trích cả văn bản sửa đổi. Ví dụ NĐ 214/2025 được sửa bởi NĐ 349/2026; NĐ 254/2025 bị NĐ 193/2026 bãi bỏ Điều 30 đến Điều 47.
5. **Trích dẫn đúng định dạng:** `[Điều N khoản K điểm x, <so_hieu> @<yyyy-mm-dd>]`. Ví dụ:
   - `[Điều 32 khoản 4, 91/2026/VBHN-NĐ-BXD @2026-08-15]`
   - `[Điều 6, 821/QĐ-KTNN (Hướng dẫn kèm theo) @2026-10-01]`

## Mốc chuyển tiếp 01/01/2027 (BẮT BUỘC nhớ)

- Từ 01/01/2027, **Luật Ngân sách nhà nước 59/2026/QH16** có hiệu lực (Điều 100). Luật này thay **Luật NSNN 89/2025/QH15** và **Luật Đầu tư công 58/2024/QH15**, bản hợp nhất là 03/VBHN-VPQH.
- Hành vi **trước 01/01/2027** đối chiếu với 03/VBHN-VPQH và 89/2025/QH15. Hành vi **từ 01/01/2027** đối chiếu với 59/2026/QH16, gồm Chương VII về đầu tư công và Điều 102 về chuyển tiếp.
- Từ 01/01/2027, Điều 101 Luật 59/2026 sửa **điểm c khoản 1 Điều 17** và **khoản 1 Điều 70** Luật Xây dựng.
- Khi trích NĐ 85/2025, NĐ 275/2025 hoặc NĐ 254/2025 cho hành vi từ 01/01/2027, gắn thêm `[CẦN XÁC MINH HIỆU LỰC]`.
- Một số nội dung của Luật 59/2026 được thực hiện từ 21/11/2026 (khoản 2 Điều 100). Xem nguyên văn trước khi kết luận.

## Kiểm tra trích dẫn trước khi nộp phiếu

```powershell
uv run "g:\My Drive\0. Cong van\3. PHAP LY\_KB\_tools\verify_citations.py" "<đường dẫn phiếu .md>"
```

Kết quả phải là **0 LỖI**. Cảnh báo về khoản, điểm không tìm thấy thì phải đọc lại Điều và sửa.

## Khi không tìm được căn cứ

Ghi `[CHƯA CÓ CĂN CỨ TRONG KHO]`, để kết luận "Cần cán bộ xác minh", và đưa vấn đề vào mục "Đề nghị bổ sung văn bản" của phiếu. Ví dụ hay gặp: quyết định phân cấp của UBND tỉnh, đơn giá địa phương, chỉ số giá xây dựng của tỉnh.
