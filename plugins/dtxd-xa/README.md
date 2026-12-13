# Plugin `dtxd-xa` — Hệ 5 agent rà soát đầu tư xây dựng cấp xã

> *Mọi kết quả do AI tạo ra chỉ có giá trị tham khảo nội bộ; không thay thế ý kiến, chữ ký của tổ chức, cá nhân có thẩm quyền và chứng chỉ hành nghề.*

Plugin đóng gói **1 agent điều phối** (vai UBND cấp xã) và **5 agent chuyên môn độc lập** phục vụ quản lý danh mục dự án đầu tư xây dựng cấp xã sử dụng vốn nhà nước.

## Thành phần

| Loại | Tên | Vai trò |
|---|---|---|
| Quy tắc cứng | `rules/AGENTS.md` | Miễn trừ pháp lý, bắt buộc trích dẫn có `@ngày`, cổng bảo mật MẬT/đấu thầu, chỉ đọc hồ sơ gốc, độc lập kiểm soát chéo |
| Agent điều phối (skill) | `dieu-phoi-dtxd` | Nhận lệnh tiếng Việt, quét bảo mật, giao việc song song cho 5 agent, kiểm chứng trích dẫn, tổng hợp & chỉ ra bất đồng, xuất Word |
| Agent 1 | `tu-van-tham-tra` | Rà soát thiết kế, dự toán, năng lực & tính độc lập của đơn vị thẩm tra (giai đoạn 02, 03) |
| Agent 2 | `tham-dinh` | Cơ quan chuyên môn về xây dựng thuộc UBND xã (Điều 32 khoản 4 VBHN 91/2026) & thẩm định chủ trương/nguồn vốn (giai đoạn 01, 02, 03) |
| Agent 3 | `lua-chon-nha-thau` | Rà soát KHLCNT, chia nhỏ gói thầu, hạn mức chỉ định thầu, E-HSMT, thời gian đấu thầu, đánh giá E-HSDT (giai đoạn 04) |
| Agent 4 | `quan-ly-du-an` | Ban QLDA cấp xã: hợp đồng, bảo lãnh, tạm ứng, thi công/nhật ký, nghiệm thu, thanh toán, quyết toán (giai đoạn 05, 06, 07) |
| Agent 5 | `thanh-tra-kiem-toan` | Hậu kiểm toàn vòng đời (01–07) theo QĐ 821/QĐ-KTNN, dòng thời gian, chuỗi giá trị, hiệu lực văn bản (mốc 01/01/2027), đối chiếu chéo 4 phiếu |
| Skill hỗ trợ | `tra-cuu-phap-ly` | Quy trình tra cứu `_KB`, ưu tiên VBHN, mốc chuyển tiếp 01/01/2027 |
| Skill hỗ trợ | `checklist-dtxd` | Bộ tiêu chí rà soát đã kiểm chứng trích dẫn cho 5 chủ thể + bảng ngưỡng chung + mẫu phiếu |
| Skill hỗ trợ | `khoi-tao-du-an` | Tạo thư mục chuẩn `E:\DU AN\<mã>_<tên>\` gồm 7 giai đoạn + `HO-SO-TOM-TAT.md` |
| Skill hỗ trợ | `cap-nhat-kho-phap-ly` | Dựng lại `_KB` khi bổ sung văn bản mới (kể cả quy định của UBND tỉnh) |

## Câu lệnh tiếng Việt thường dùng

1. **Khởi tạo dự án mới:**
   > *"Khởi tạo dự án mới: Trường mầm non xã A, mã DT-2026-002, tổng mức 25 tỷ, vốn ngân sách xã, nhóm C"*
2. **Bỏ hồ sơ gốc** (`.docx`, `.pdf`, `.xlsx`) vào đúng thư mục `01_Chu truong` .. `07_Quyet toan` trong `E:\DU AN\<mã>_<tên>\`. **Không bỏ tài liệu có dấu MẬT.**
3. **Rà soát theo giai đoạn:**
   > *"Rà soát giai đoạn lựa chọn nhà thầu dự án DT-2026-002"*
4. **Rà soát theo một chủ thể:**
   > *"Thẩm tra hồ sơ dự án DT-2026-002"*
   > *"Kiểm tra dự án DT-2026-002 theo góc nhìn thanh tra"*
5. **Rà soát toàn diện (chạy 4 agent song song, sau đó agent Thanh tra hậu kiểm và tổng hợp):**
   > *"Rà soát toàn diện dự án MAU-001 và xuất phiếu tổng hợp ra Word"*
6. **Cập nhật kho pháp lý (khi có văn bản mới của Trung ương hoặc UBND tỉnh):**
   Bỏ file Word vào `g:\My Drive\0. Cong van\3. PHAP LY\` (có thể tạo thư mục `3.7. Quy dinh tinh\`), rồi gõ:
   > *"Cập nhật kho pháp lý"*

## Lưu ý mốc pháp lý 01/01/2027

Từ ngày **01/01/2027**, **Luật Ngân sách nhà nước số 59/2026/QH16** có hiệu lực, thay thế **cả Luật NSNN 89/2025/QH15 và Luật Đầu tư công 58/2024/QH15** (VBHN `03/VBHN-VPQH`). Đồng thời Điều 101 Luật 59/2026 sửa điểm c khoản 1 Điều 17 và khoản 1 Điều 70 Luật Xây dựng. Hệ thống tự động kiểm tra hiệu lực theo **ngày hành vi** (`@yyyy-mm-dd`). Với NĐ 85/2025, NĐ 275/2025 và NĐ 254/2025, khi trích cho hành vi từ 01/01/2027 trở đi, hệ thống bắt buộc gắn `[CẦN XÁC MINH HIỆU LỰC]`.

## Công cụ dòng lệnh (nếu cần chạy trực tiếp)

```powershell
# Dựng lại kho pháp lý + tự kiểm tra
cd "g:\My Drive\0. Cong van\3. PHAP LY\_KB\_tools"
uv run build_kb.py --self-test

# Kiểm tra trích dẫn trong phiếu rà soát
uv run "g:\My Drive\0. Cong van\3. PHAP LY\_KB\_tools\verify_citations.py" "E:\DU AN\MAU-001_Duong GT xa\00_AI_Ra soat"

# Chuẩn bị hồ sơ & quét bảo mật (mã thoát 3 nếu có tài liệu MẬT)
uv run "C:\Users\Thanh\.gemini\config\plugins\dtxd-xa\scripts\chuan_bi_ho_so.py" "E:\DU AN\MAU-001_Duong GT xa"

# Xuất phiếu Markdown sang Word (.docx)
uv run "C:\Users\Thanh\.gemini\config\plugins\dtxd-xa\scripts\xuat_word.py" "E:\DU AN\MAU-001_Duong GT xa\00_AI_Ra soat\2026-12-04_TONG-HOP.md"
```
