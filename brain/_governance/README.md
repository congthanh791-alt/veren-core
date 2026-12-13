# AI Asset Manager

Hệ thống quản lý, kiểm toán (audit) và dọn dẹp an toàn cho các **repository AI (`E:\AI`)**, **Antigravity plugins**, và **standalone skills**.

## Thành phần

| File | Vai trò |
|---|---|
| `registry.json` | Danh mục chuẩn (Single Source of Truth) ghi rõ trạng thái, phụ thuộc (`usedBy`) và ngưỡng Context Budget |
| `audit-system.ps1` | Quét toàn bộ plugin, skill, `E:\AI`, đo dung lượng, cảnh báo tràn Context Budget và xuất báo cáo `reports/latest-audit.md` |
| `cleanup-plan.ps1` | Script dọn dẹp theo 3 tầng (Tier 1 / 2 / 3), **mặc định chạy Dry-Run** và khi `-Execute` sẽ đưa vào **Recycle Bin** (khôi phục được) |
| `SOP-MANAGEMENT.md` | Quy chuẩn vận hành để tránh phình dung lượng và tràn Context Budget về sau |

## Sử dụng nhanh

```powershell
# 1. Kiểm toán sức khỏe hệ thống (chỉ đọc, an toàn 100%)
powershell -ExecutionPolicy Bypass -File .\audit-system.ps1

# 2. Xem trước phương án dọn dẹp Tầng 1 (100% an toàn, ~2.57 GB)
powershell -ExecutionPolicy Bypass -File .\cleanup-plan.ps1 -Tier 1

# 3. Thực thi Tầng 1 (chuyển vào Recycle Bin — có thể khôi phục)
powershell -ExecutionPolicy Bypass -File .\cleanup-plan.ps1 -Tier 1 -Execute

# 4. Xem trước Tầng 1 + Tầng 2 (~4.55 GB)
powershell -ExecutionPolicy Bypass -File .\cleanup-plan.ps1 -Tier 1,2
```
