---
name: ziwei-doushu
description: >-
  Lập lá số và luận giải Tử Vi Đẩu Số (Zi Wei Dou Shu / 紫微斗数) theo hệ thống Thiên Kỷ
  của Nghê Hải Hạ (Ni Haixia Tian Ji), sử dụng engine mã nguồn mở tại E:\AI\02_active-engines\ziwei-doushu.
  Dùng skill này khi người dùng muốn an sao/lập lá số Tử Vi, tính giờ Mặt Trời thực (真太阳时),
  nhận diện cách cục (格局), xem Đại Hạn / Lưu Niên, hoặc tra cứu 1.848 trích dẫn gốc
  《天纪》 của Nghê Hải Hạ.
---

# Zi Wei Dou Shu Skill (Tử Vi Đẩu Số · 紫微斗数)

Skill này bọc trực tiếp engine mã nguồn mở tại `E:\AI\02_active-engines\ziwei-doushu` (thuật toán an sao chuẩn hóa theo `iztro` + bảng Miếu Vượng Đắc Lợi Bình Bất Hãm theo *Đẩu Số Toàn Thư*, 1.100+ dòng quy tắc Cách Cục, tính giờ Mặt Trời thực NOAA, và 1.848 trích dẫn nguyên văn từ giảng nghĩa *Thiên Kỷ* của Nghê Hải Hạ).

## Quy trình thực hiện

### 1. Thu thập thông tin đầu vào
Trước khi lập lá số, cần có đủ:
- **Ngày sinh Dương lịch** (`YYYY-MM-DD`). Nếu người dùng đưa Âm lịch, hãy quy đổi sang Dương lịch trước hoặc hỏi xác nhận.
- **Giờ sinh** (`HH:MM`) hoặc **Chi giờ** (`0=Tý/子` … `11=Hợi/亥`).
- **Giới tính** (`male` / `female`).
- *(Tùy chọn)* **Nơi sinh (kinh độ & múi giờ)** để hiệu chỉnh giờ Mặt Trời thực (真太阳时), đặc biệt quan trọng khi sinh gần ranh giới canh giờ lẻ (1h, 3h, 5h, ..., 23h).
  - Việt Nam dùng múi giờ UTC+7 → `--tz 420`. Kinh độ tham khảo: Hà Nội `--lon 105.85`, Đà Nẵng `--lon 108.20`, TP.HCM `--lon 106.63`.
  - Trung Quốc dùng UTC+8 → `--tz 480` (mặc định).
- *(Tùy chọn)* **Năm xem vận hạn** (`--year YYYY`, mặc định năm hiện tại).

### 2. Chạy CLI lập lá số
Chạy lệnh từ thư mục `E:\AI\02_active-engines\ziwei-doushu` bằng `npx tsx`:

```powershell
Set-Location 'E:\AI\02_active-engines\ziwei-doushu'; npx tsx 'C:\Users\Thanh\.gemini\config\skills\ziwei-doushu\scripts\ziwei-cli.ts' chart --date 1995-08-15 --time 14:30 --gender male --lon 105.85 --tz 420 --year 2026
```

Các tùy chọn bổ sung:
- `--hour 0..11`: truyền trực tiếp địa chi giờ (0=Tý, 1=Sửu, ..., 11=Hợi) thay cho `--time`.
- `--late-zishi next-day|current-day`: quy tắc giờ Tý muộn (23:00–23:59), mặc định `next-day` (tính sang ngày hôm sau).
- `--leap split|next-month|prev-month|origin-month`: quy tắc tháng nhuận, mặc định `split` (nửa đầu theo tháng trước, nửa sau theo tháng sau).
- `--school default|QS|XD1|ZZ|XD2`: chọn bảng độ sáng sao theo trường phái (`default`/`QS` = Đẩu Số Toàn Thư).
- `--json`: xuất JSON đầy đủ thay vì bảng Markdown.

### 3. Tra cứu nguyên văn Nghê Hải Hạ 《天纪》
Khi cần dẫn chứng khẩu quyết gốc của Nghê Hải Hạ cho một Chính tinh, Cung vị, hoặc Cách cục (tìm bằng chữ Hán giản thể, ví dụ `紫微`, `天机`, `夫妻`, `化忌`, `空宫`), chạy:

```powershell
Set-Location 'E:\AI\02_active-engines\ziwei-doushu'; npx tsx 'C:\Users\Thanh\.gemini\config\skills\ziwei-doushu\scripts\ziwei-cli.ts' quote --query "紫微 命宫" --limit 10
```

### 4. Trình bày và luận giải cho người dùng
- **Không tự bịa vị trí sao hay Tứ Hóa**: luôn dựa 100% vào kết quả từ `ziwei-cli.ts`.
- Khi trả lời bằng tiếng Việt, chuyển đổi thuật ngữ sang **Hán-Việt chuẩn Tử Vi** (có thể giữ chữ Hán trong ngoặc nếu cần đối chiếu).
- Trình bày mạch lạc:
  1. Thông tin cơ bản (Dương lịch, Âm lịch, Can Chi, Âm Dương Nam/Nữ, Ngũ Hành Cục, Mệnh/Thân cung, Mệnh Chủ/Thân Chủ).
  2. Tổng quan Tam Phương Tứ Chính (Mệnh – Tài Bạch – Quan Lộc – Thiên Di) và các Cách Cục phát hiện được.
  3. Phân tích chuyên sâu theo câu hỏi người dùng (sự nghiệp, tài lộc, tình duyên, sức khỏe, vận hạn Đại Hạn/Lưu Niên), có thể đối chiếu thêm khẩu quyết *Thiên Kỷ* qua lệnh `quote`.
- **Lưu ý về Lục Thân (Phụ Mẫu, Huynh Đệ, Tử Tức):** Theo giảng nghĩa *Thiên Kỷ* của Nghê Hải Hạ, Tử Vi Đẩu Số có giới hạn nhất định khi đoán chi tiết quan hệ Lục Thân — luôn nhắc người dùng rằng phần này mang tính tham khảo.

## Bảng đối chiếu thuật ngữ nhanh (Chữ Hán → Hán-Việt)

- **12 Cung:** 命宫 (Mệnh) · 兄弟 (Huynh Đệ) · 夫妻 (Phu Thê) · 子女 (Tử Tức) · 财帛 (Tài Bạch) · 疾厄 (Tật Ách) · 迁移 (Thiên Di) · 仆役/交友 (Nô Bộc) · 官禄 (Quan Lộc) · 田宅 (Điền Trạch) · 福德 (Phúc Đức) · 父母 (Phụ Mẫu)
- **14 Chính Tinh:** 紫微 (Tử Vi) · 天机 (Thiên Cơ) · 太阳 (Thái Dương) · 武曲 (Vũ Khúc) · 天同 (Thiên Đồng) · 廉贞 (Liêm Trinh) · 天府 (Thiên Phủ) · 太阴 (Thái Âm) · 贪狼 (Tham Lang) · 巨门 (Cự Môn) · 天相 (Thiên Tướng) · 天梁 (Thiên Lương) · 七杀 (Thất Sát) · 破军 (Phá Quân)
- **Tứ Hóa (四化):** 化禄 (Hóa Lộc) · 化权 (Hóa Quyền) · 化科 (Hóa Khoa) · 化忌 (Hóa Kỵ)
- **Độ sáng (庙旺利陷):** 庙 (Miếu) · 旺 (Vượng) · 得 (Đắc) · 利 (Lợi) · 平 (Bình) · 不/闲 (Bất/Nhàn) · 陷 (Hãm)

## Kiểm tra cài đặt
Nếu lần đầu chạy báo thiếu dependency trong `E:\AI\02_active-engines\ziwei-doushu`, chạy `npm ci` trong thư mục đó rồi thử lại.
