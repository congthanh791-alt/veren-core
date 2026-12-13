# Mẫu phiếu rà soát hồ sơ đầu tư xây dựng

File này chứa 2 mẫu chuẩn: (1) Phiếu rà soát của từng agent chuyên môn; (2) Phiếu tổng hợp của agent điều phối.

---

## Mẫu 1: Phiếu rà soát chuyên môn

Đặt tên file: `00_AI_Ra soat\<yyyy-mm-dd>_<ten-agent>.md`
(ví dụ: `2026-12-04_tham-dinh.md`, `2026-12-04_tu-van-tham-tra.md`, `2026-12-04_lua-chon-nha-thau.md`, `2026-12-04_quan-ly-du-an.md`, `2026-12-04_thanh-tra-kiem-toan.md`).

```markdown
> *Kết quả rà soát do AI hỗ trợ, có giá trị tham khảo nội bộ; không thay thế ý kiến, chữ ký của chủ thể có thẩm quyền.*

# PHIẾU RÀ SOÁT HỒ SƠ: <TÊN CHỦ THỂ>

## 1. Thông tin chung
- **Mã dự án:** `<ma_du_an>`
- **Tên dự án:** <tên dự án>
- **Chủ thể rà soát (vai AI):** <tên chủ thể> (`<tên agent>`)
- **Phạm vi giai đoạn rà soát:** <ví dụ: 01, 02, 03>
- **Thời điểm lập phiếu:** `<yyyy-mm-dd HH:MM>`
- **Cảnh báo bảo mật / đấu thầu (nếu có):** <Không / nêu rõ cảnh báo>

## 2. Danh sách tài liệu đã đọc và tài liệu thiếu
### 2.1. Tài liệu đã đọc
- `<đường dẫn tương đối file gốc>` (số hiệu, ngày văn bản nếu có)

### 2.2. Tài liệu bị chặn / không đọc được / chưa có
- <ghi rõ nếu có file MẬT bị chặn, file scan chưa OCR, hoặc thư mục giai đoạn trống>

## 3. Tóm tắt kết quả rà soát
| Mức kết luận | Số lượng | Trong đó rủi ro Đỏ | Rủi ro Vàng | Rủi ro Xanh |
|---|---:|---:|---:|---:|
| Đạt | 0 | — | — | — |
| Không đạt | 0 | 0 | 0 | 0 |
| Thiếu hồ sơ | 0 | 0 | 0 | 0 |
| Cần cán bộ xác minh | 0 | 0 | 0 | 0 |
| Không áp dụng | 0 | — | — | — |
| **Tổng cộng** | **0** | **0** | **0** | **0** |

**Điểm trọng yếu cần lưu ý ngay (mức Đỏ):**
- `<Mã tiêu chí>`: <tóm tắt ngắn gọn sai sót, chênh lệch số liệu, trích dẫn `[Điều ..., <số hiệu> @<yyyy-mm-dd>]`>

## 4. Bảng chi tiết theo tiêu chí

### Giai đoạn <XX> - <Tên giai đoạn>

| Mã | Tiêu chí | Ngày hành vi | Kết luận | Mức rủi ro | Nội dung phát hiện / Bằng chứng trong hồ sơ | Căn cứ pháp lý | Kiến nghị xử lý |
|---|---|---|---|---|---|---|---|
| <Mã> | <tóm tắt tiêu chí> | <yyyy-mm-dd> | Đạt / Không đạt / Thiếu hồ sơ / Cần cán bộ xác minh / Không áp dụng | Đỏ / Vàng / Xanh / — | <trích số liệu, tên file, trang/mục cụ thể> | `[Điều N khoản K điểm x, <số hiệu> @<yyyy-mm-dd>]` | <yêu cầu bổ sung/sửa/xác minh> |

## 5. Phát hiện khác (ngoài bộ tiêu chí chuẩn)
- <Nếu có: mô tả rõ bằng chứng, ngày hành vi, căn cứ pháp lý, mức rủi ro. Nếu không: ghi "Không có.">

## 6. Văn bản pháp lý đề nghị bổ sung vào kho
- <Liệt kê các nội dung phải ghi `[CHƯA CÓ CĂN CỨ TRONG KHO]`, ví dụ quy định phân cấp của UBND tỉnh, đơn giá địa phương...>

## 7. Danh mục văn bản pháp lý đã tra cứu
- `<số hiệu>` — <trích yếu ngắn> (hiệu lực từ `<yyyy-mm-dd>`, hết hiệu lực nếu có)
```

---

## Mẫu 2: Phiếu tổng hợp của agent điều phối

Đặt tên file: `00_AI_Ra soat\<yyyy-mm-dd>_TONG-HOP.md`.

```markdown
> *Kết quả rà soát do AI hỗ trợ, có giá trị tham khảo nội bộ; không thay thế ý kiến, chữ ký của chủ thể có thẩm quyền.*

# PHIẾU TỔNG HỢP RÀ SOÁT HỒ SƠ DỰ ÁN

## 1. Thông tin dự án và đợt rà soát
- **Mã dự án:** `<ma_du_an>` — **Tên:** <tên dự án>
- **Tổng mức đầu tư:** <số VNĐ> | **Nguồn vốn:** <nguồn> | **Nhóm / Cấp:** <nhóm / cấp>
- **Giai đoạn hiện tại:** <giai đoạn> | **Phạm vi đợt rà soát:** <giai đoạn>
- **Thời điểm tổng hợp:** `<yyyy-mm-dd HH:MM>`
- **Các agent đã tham gia (chạy độc lập):** <danh sách + link phiếu con>
- **Kết quả kiểm tra trích dẫn (`verify_citations.py`):** `<N trích dẫn, 0 LỖI, K cảnh báo>`
- **Cảnh báo bảo mật:** <Không / danh sách file bị chặn hoặc thông tin đấu thầu nhạy cảm>

## 2. Bảng tổng quan kết quả theo chủ thể
| Chủ thể (agent) | Đạt | Không đạt (Đỏ/Vàng/Xanh) | Thiếu hồ sơ | Cần xác minh | Không áp dụng | Phiếu chi tiết |
|---|---:|---|---:|---:|---:|---|

## 3. Các vấn đề KHÔNG ĐẠT trọng yếu (ưu tiên xử lý)
### 3.1. Mức Đỏ (dừng / khắc phục trước khi phê duyệt hoặc thanh toán)
| STT | Nội dung phát hiện | Giai đoạn | Agent phát hiện | Bằng chứng tóm tắt | Căn cứ pháp lý | Kiến nghị |
|---:|---|---|---|---|---|---|

### 3.2. Mức Vàng / Xanh
| STT | Nội dung phát hiện | Giai đoạn | Agent phát hiện | Mức | Căn cứ pháp lý | Kiến nghị |
|---:|---|---|---|---|---|---|

## 4. Bảng đối chiếu bất đồng giữa các agent
> Agent điều phối KHÔNG tự ý chọn một bên; liệt kê đầy đủ để cán bộ quyết định.

| STT | Nội dung / Vấn đề | Agent A — Kết luận & căn cứ | Agent B — Kết luận & căn cứ | Gợi ý điểm cán bộ cần kiểm tra |
|---:|---|---|---|---|

## 5. Hồ sơ còn thiếu cần yêu cầu bổ sung
- <Liệt kê theo từng giai đoạn>

## 6. Nội dung cần cán bộ xác minh / bổ sung văn bản vào kho
- <Các mục `[CHƯA CÓ CĂN CỨ TRONG KHO]` và `[CẦN XÁC MINH HIỆU LỰC]`>

## 7. Đề xuất thứ tự công việc cho lãnh đạo UBND xã
1. <Việc khẩn cấp trước>
2. <Việc tiếp theo>
```
