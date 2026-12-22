# LOG

## 2026-12-17 — Video AI nữ kiếm sĩ áo trắng chiến đấu trời tuyết
- Yêu cầu: video dọc 9:16, ưu tiên 720x1280, khoảng 8-10 giây, một cảnh liên tục không cắt cảnh.
- Ảnh nhân vật gốc: `~/workspace/anime_3d/assets/turnaround_swordswoman/front.png` (512x1024).
- Kế hoạch: tạo reference sheet nhân vật (thêm kiếm mảnh cầm tay phải) + reference bối cảnh núi tuyết, sau đó generate 1 clip AI 10 giây, kiểm tra frame/kích thước/fps bằng ffprobe/ffmpeg, ghi phiên bản vào VERSIONS.md.
- Đã tạo reference sheet nhân vật 2048x1152: `references/character_sheet.webp` (front/3-4/side/back + biểu cảm, kiếm mảnh cầm tay phải). Kiểm tra trực quan: đúng khuôn mặt, tóc, hanfu trắng-xanh, đai nơ, phụ kiện.
- Đã tạo reference bối cảnh 1152x2048: `references/setting_snow_mountain.webp` (núi tuyết hoàng hôn xanh lạnh, thông xa, mây núi, không người).
- Đã gọi generate video AI: 9:16, 10 giây, 1 cảnh liên tục, biên đạo đứng yên -> nâng kiếm/xoay -> 2 đường chém -> nhảy xoay/đáp tuyết -> pose cuối; âm thanh gió tuyết/kiếm/guzheng+piano, không thoại.
- LỖI: model video trả 403 `video_not_available` — "Video generation isn't available in your country or region." Đây là giới hạn khu vực của tài khoản, không phải lỗi prompt; hệ thống yêu cầu không retry/không dùng đường khác để bypass. Vì vậy KHÔNG có file MP4 nào được tạo trong lần này.
- Việc thay thế đã làm: tạo keyframe tĩnh 1152x2048 `references/keyframe_sword_slash_snow.webp` từ character sheet + setting để Steven xem hướng hình ảnh/pose chém kiếm trong tuyết. Kiểm tra trực quan: đúng nhân vật, một kiếm ở tay phải, vệt sáng bạc, tuyết hất ở chân, không chữ/watermark/người thứ hai.
- Hướng còn lại nếu Steven muốn có video thật: render bằng rig/code như project anime_fight_rig (kiểm soát 720x1280/60fps) hoặc dùng dịch vụ video AI ngoài mà Steven có quyền truy cập; không thử lại model video tích hợp cho tài khoản này.
