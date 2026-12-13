# Bộ mẫu báo cáo chuẩn P-C-R-E

> Quy ước chung: Mọi mẫu phiếu đều phải giữ nguyên câu miễn trừ trách nhiệm ở dòng đầu tiên, không tô hồng số liệu, và ghi rõ ngày lập theo định dạng `dd/mm/yyyy`.

---

## Mẫu 1: Bản tin PCRE Đầu ngày (`<yyyy-mm-dd>_dau-ngay.md`)

```markdown
> *Kết quả phân tích và phản biện do AI hỗ trợ theo khung P-C-R-E, có giá trị tham khảo nội bộ; không thay thế quyết định, chữ ký của người có thẩm quyền.*

# BẢN TIN ĐIỀU HÀNH P-C-R-E ĐẦU NGÀY — <dd/mm/yyyy>

## 1. Hiệu chuẩn Tầng 0 (Khóa trục trước khi làm việc)
- **Vai trò hôm nay:** Thiết kế luật chơi & tháo gỡ nút thắt hệ thống (không sa vào làm thay sự vụ).
- **Tổng quan CSDL hiện hành:** <tổng việc giữ lại> VB giữ lại (<số XLC> XLC, <số khẩn> Khẩn/Có hạn), <số CAN_DUYET_XLC> việc chờ duyệt XLC, <số điểm nghẽn mở> điểm nghẽn đang mở.

## 2. 1–2 Điểm đột phá bắt buộc trong ngày (Nhóm 10% & Nút thắt hệ thống)
1. **[Điểm đột phá 1 — Tên cụm dự án/nút thắt]:**
   - *Mục tiêu vật lý trong ngày:* ...
   - *Đầu mối chịu trách nhiệm:* ...
   - *Rủi ro Tả khuynh / Hữu khuynh cần tránh:* ...
2. **[Điểm đột phá 2 — nếu có]:** ...

## 3. Việc có hạn / Khẩn & Hàng đợi cần chốt (từ QLVB)
| STT | Số ký hiệu | Ngày / Hạn XL | Cụm dự án / Đơn vị | Trích yếu ngắn | Đầu mối & Hành động |
|---|---|---|---|---|---|

## 4. Nhịp nhắc trong ngày
- **Đầu ngày:** Chốt 1–2 điểm đột phá trên, phân việc rõ 1 đầu mối.
- **Trước khi ký:** Bật chế độ `PCRE trước khi ký` nếu ký duyệt chủ trương/hồ sơ nhạy cảm.
- **Cuối ngày:** Chạy `PCRE cuối ngày` để đo kết quả thực chất và khép vòng xoáy ốc.
```

---

## Mẫu 2: Phiếu Phản biện Trước khi ký (`<yyyy-mm-dd>_phan-bien_<slug>.md`)

```markdown
> *Kết quả phân tích và phản biện do AI hỗ trợ theo khung P-C-R-E, có giá trị tham khảo nội bộ; không thay thế quyết định, chữ ký của người có thẩm quyền.*

# PHIẾU PHẢN BIỆN P-C-R-E TRƯỚC KHI KÝ: <TÊN VẤN ĐỀ / VĂN BẢN>
**Ngày lập:** <dd/mm/yyyy> | **Phân tầng 90/10:** <10% Dự án lớn <700 tỷ / 90% Dự án <100 tỷ / Điều hành chung>

## 1. Kiểm định Đồng thuận 3 Trụ cột (Đảng – Nhà nước – Nhân dân)
| Trụ cột | Câu hỏi chốt chặn | Đánh giá (Đạt / Cần gia cố / Nghẽn) | Ghi chú thực chất |
|---|---|---|---|
| **Đảng (Chiến lược)** | Có đồng trục chiến lược Trung ương & nhu cầu thực của dân, không chạy theo thành tích giải ngân? | | |
| **Nhà nước (Pháp chế)** | Đủ căn cứ pháp lý (đã tra `_KB`), đúng thẩm quyền, rõ 1 đầu mối chịu trách nhiệm? | | |
| **Nhân dân (Thụ hưởng)** | Có công bằng, không đẩy phần khó về phía dân/DN, dân có được biết–bàn–giám sát? | | |

## 2. Bóc tách sự thật & Lỗ hổng nếu Thanh tra sau 3 năm / Dân khiếu kiện
- **Mâu thuẫn chủ yếu / lỗi hệ thống:** ...
- **Soi lỗ hổng Thanh tra sau 3 năm:** ...
- **Soi nguy cơ Dân / DN khiếu kiện:** ...

## 3. So sánh Phương án & Kế hoạch dự phòng (Plan B)
| Tiêu chí | Phương án 1 (Đề xuất hiện tại) | Phương án 2 (Ngắn hơn / Ít ma sát hơn) |
|---|---|---|
| Nội dung cốt lõi | | |
| Thời gian & Nguồn lực | | |
| Rủi ro pháp lý / lòng dân | | |
- **Kế hoạch dự phòng (Plan B) & Điều kiện kích hoạt:** ...

## 4. Bảng đối chiếu bất đồng giữa các Trụ cột P–C–R–E (Bắt buộc)
| Điểm xem xét | Ý kiến Chiến lược (P) / Nguồn lực (R) | Ý kiến Phản biện (C) / Kiểm nghiệm (E) | Nội dung lãnh đạo cần chốt |
|---|---|---|---|

## 5. Kiến nghị trước khi đặt bút ký
- [ ] Các điều kiện cần khóa chặt trước khi ký: ...
- [ ] *(Nếu là hồ sơ dự án `E:\DU AN\`)* Có cần chạy rà soát pháp lý–kỹ thuật sâu qua `dtxd-xa` không? ...
```

---

## Mẫu 3: Biên bản Khép vòng Xoáy ốc Cuối ngày (`<yyyy-mm-dd>_cuoi-ngay.md`)

```markdown
> *Kết quả phân tích và phản biện do AI hỗ trợ theo khung P-C-R-E, có giá trị tham khảo nội bộ; không thay thế quyết định, chữ ký của người có thẩm quyền.*

# BIÊN BẢN KHÉP VÒNG XOÁY ỐC P-C-R-E CUỐI NGÀY — <dd/mm/yyyy>

## 1. Kết quả vật lý & thực chất đạt được trong ngày
- **Điểm đột phá đã chọn:** ...
- **Kết quả thực tế (hiện trường / hồ sơ / giải quyết vướng mắc):** ...

## 2. Cập nhật Nhật ký Điểm nghẽn Hệ thống
- **Điểm nghẽn đã gỡ / chuyển trạng thái:** ...
- **Điểm nghẽn mới phát hiện (nếu có):** ...

## 3. Nâng cấp xoáy ốc cho ngày mai
- **1 mắt xích quy trình / công cụ gây chậm trễ cần bỏ hoặc sửa ngay:** ...
- **Kiến nghị sửa đổi cơ chế / thể chế gửi cấp trên (nếu có):** ...
- **Đề xuất điểm đột phá mở đầu ngày mai:** ...
```

---

## Mẫu 4: Hồ sơ Điều hành Toàn trình Tầng 0 + 5 Bước (`<yyyy-mm-dd>_toan-trinh_<slug>.md`)

```markdown
> *Kết quả phân tích và phản biện do AI hỗ trợ theo khung P-C-R-E, có giá trị tham khảo nội bộ; không thay thế quyết định, chữ ký của người có thẩm quyền.*

# HỒ SƠ ĐIỀU HÀNH P-C-R-E TOÀN TRÌNH: <TÊN CHỦ TRƯƠNG / DỰ ÁN>
**Ngày lập:** <dd/mm/yyyy> | **Phân tầng:** <10% Dự án lớn (<700 tỷ) / 90% Dự án nhỏ (<100 tỷ)>

## Tầng 0. Cổng hiệu chuẩn chiến lược
- **Tôi là ai?** ...
- **Vấn đề thực sự là gì?** ...
- **Để làm gì?** ...
- **Kiểm định câu hỏi chốt chặn Tầng 0:** ...

## Bước 1. Nhận diện mâu thuẫn & Bóc tách sự thật khách quan *(Độc lập)*
- **Mâu thuẫn chủ yếu / lỗi hệ thống vs Cục bộ:** ...
- **Giải mã tâm lý & lợi ích các bên (Năng lực / Sợ trách nhiệm / Xung đột lợi ích):** ...

## Bước 2. Hoạch định mục tiêu theo trục thời gian (Lượng – Chất)
- **Tuần (Tích lũy lượng):** ...
- **Quý (Điểm nút):** ...
- **1 Năm (Bước nhảy chất):** ...
- **5 Năm (Phát triển toàn diện):** ...
- **Kiểm định chống Tả khuynh / Hữu khuynh:** ...

## Bước 3. Thiết kế Phương án qua "Lò lửa" Phản biện *(Độc lập)*
- **Phương án 1 / Phương án 2 / Plan B:** ...
- **Soi Thanh tra sau 3 năm & Dân khiếu kiện:** ...

## Bước 4. Tổ chức Nguồn lực 90/10 & Ma trận 1 Đầu mối
- **Phân bổ vốn, quỹ đất sạch, nhân sự:** ...
- **Ma trận 1 đầu mối & Công cụ kiểm soát (Gantt / Mốc chuẩn):** ...
- **Thủ tục / hội họp hình thức cắt bỏ:** ...

## Bước 5. Kiểm nghiệm Thực tiễn, Đồng thuận Quần chúng & Nâng cấp Xoáy ốc
- **Ma trận đồng thuận 3 trụ cột (Đảng – Nhà nước – Nhân dân):** ...
- **Cơ chế "Dân biết, dân bàn, dân làm, dân kiểm tra, dân giám sát, dân thụ hưởng":** ...
- **Thước đo KPI vật lý & Kiến nghị thể chế:** ...

## Phụ lục bắt buộc: Bảng đối chiếu bất đồng giữa các Trụ cột P–C–R–E
| Điểm xem xét | P / R | C / E | Quyết định đề nghị lãnh đạo chọn |
|---|---|---|---|
```
