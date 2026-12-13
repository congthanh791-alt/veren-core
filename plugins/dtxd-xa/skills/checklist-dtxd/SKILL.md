---
name: checklist-dtxd
description: Bộ tiêu chí rà soát hồ sơ đầu tư xây dựng cấp xã theo 5 chủ thể (thẩm tra, thẩm định, lựa chọn nhà thầu, quản lý dự án, thanh tra - kiểm toán) và 7 giai đoạn, mỗi tiêu chí có căn cứ đã kiểm chứng trong kho pháp lý. Dùng khi một agent dtxd-xa cần lập phiếu rà soát hoặc khi cập nhật bộ tiêu chí.
---

# Bộ tiêu chí rà soát đầu tư xây dựng (dtxd-xa)

## Các file tiêu chí

Mỗi agent chuyên môn có một file trong `references/`:

| Agent | File | Giai đoạn chính |
|---|---|---|
| Tư vấn thẩm tra | `references/tham-tra.md` | 02, 03 |
| Thẩm định (cơ quan chuyên môn về xây dựng thuộc UBND xã) | `references/tham-dinh.md` | 01, 02, 03 |
| Lập và lựa chọn nhà thầu | `references/lua-chon-nha-thau.md` | 04 |
| Quản lý dự án (Ban QLDA) | `references/quan-ly-du-an.md` | 05, 06, 07 |
| Thanh tra - Kiểm toán | `references/thanh-tra-kiem-toan.md` | 01 đến 07 |
| Ngưỡng và con số dùng chung | `references/nguong-chung.md` | tất cả |

Mã giai đoạn là mã thư mục hồ sơ: 01 Chủ trương; 02 Dự án/BCKTKT; 03 Thiết kế - Dự toán; 04 Lựa chọn nhà thầu; 05 Hợp đồng - Thi công; 06 Nghiệm thu - Thanh toán; 07 Quyết toán.

## Định dạng file tiêu chí (bắt buộc)

```markdown
# Bộ tiêu chí: <tên agent>
> Phiên bản: yyyy-mm-dd | Kho pháp lý: _KB dựng ngày ... | Số tiêu chí: N

## Giai đoạn 02 - Dự án/BCKTKT

| Mã | Tiêu chí kiểm tra | Hồ sơ cần đối chiếu | Căn cứ | Ngày hành vi | Rủi ro |
|---|---|---|---|---|---|
| TĐ-02-05 | Tổng mức đầu tư trong BCNCKT không vượt tổng mức trong QĐ chủ trương đầu tư | QĐ chủ trương; BCNCKT | Trước 01/01/2027: [Điều 6, 03/VBHN-VPQH]; Từ 01/01/2027: [Điều 83, 59/2026/QH16] | Ngày trình thẩm định | Đỏ |
```

Quy ước:
- **Mã** = `<tiền tố>-<giai đoạn>-<số thứ tự>`. Tiền tố: `TT` (thẩm tra), `TĐ` (thẩm định), `LCNT`, `QLDA`, `KT` (thanh tra - kiểm toán).
- **Căn cứ** viết theo định dạng `[Điều N khoản K điểm x, <số hiệu>]`, với `<số hiệu>` đúng như cột `so_hieu` trong `_KB/DIEU-INDEX.tsv`. Bộ tiêu chí là mẫu nên không ghi `@ngày`. Agent sẽ thêm `@ngày` khi lập phiếu thật.
- Nội dung chịu ảnh hưởng của mốc 01/01/2027 (chủ trương, quyết định đầu tư, kế hoạch vốn, phân loại dự án, đầu tư công) phải ghi **cả hai căn cứ**, trước và từ 01/01/2027.
- Tiêu chí có ngưỡng định lượng phải ghi ngưỡng **trích nguyên văn** trong cột Tiêu chí, ví dụ: *Ngưỡng: "…" (trích)*.
- **Rủi ro**: `Đỏ` (vi phạm điều kiện bắt buộc, có thể gây thất thoát hoặc bị thu hồi), `Vàng` (thiếu sót về thủ tục, khắc phục được), `Xanh` (khuyến nghị).
- Mọi file tiêu chí phải qua bước kiểm tra với kết quả **0 LỖI**:
  `uv run "g:\My Drive\0. Cong van\3. PHAP LY\_KB\_tools\verify_citations.py" "<thư mục references>" --checklist`

## Cách agent dùng bộ tiêu chí để lập phiếu rà soát

1. Đọc file tiêu chí của mình, phần các giai đoạn được giao.
2. Với từng tiêu chí: tìm hồ sơ tương ứng trong `00_AI_Ra soat\_van-ban-text\`. Xác định **ngày hành vi** từ hồ sơ. Mở Điều luật trong `_KB` để đối chiếu nội dung và hiệu lực tại ngày đó. Sau đó kết luận theo một trong các mức: `Đạt` / `Không đạt` / `Thiếu hồ sơ` / `Cần cán bộ xác minh` / `Không áp dụng`.
3. Phát hiện vấn đề nằm ngoài bộ tiêu chí thì vẫn ghi vào mục "Phát hiện khác", kèm căn cứ.
4. Phiếu ghi theo mẫu tại `references/mau-phieu-ra-soat.md`.
