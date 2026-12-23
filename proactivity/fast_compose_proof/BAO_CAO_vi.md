# Fast compose proof từ v20 (2026-12-23 tối)

## Kết quả đo thật
- v20 gốc: compose **171,0 giây máy** cho clip 10 giây (18fps, seed lá 42, 720×1280, 180 frame).
- Bản fast: **82,4 giây máy**, nhanh **2,08 lần**, cùng 18fps/seed 42/720×1280/180 frame.
- Frame 70 trích từ hai MP4 giống hệt nhau từng pixel (mean abs diff 0,0; 0% pixel lệch >10). Không đổi hình, không đổi đường cắt chân của Steven.

## Ba thay đổi, không đổi thuật toán vẽ
1. Bỏ ghi 180 file PNG trung gian (đo riêng: ~298ms/frame, khoảng 54 giây) — pipe raw frame thẳng vào ffmpeg x264 crf 18 như cũ.
2. Bỏ quét magenta toàn khung mỗi frame trong bản production (QC lấy mẫu riêng khi cần) và bỏ đo shoe-distance lặp lại trong compose.
3. Cache resize layer theo kích thước và cache nền theo vị trí scroll, thay vì resize LANCZOS toàn canvas ~9 layer mỗi frame.

## Ý nghĩa cho mục tiêu 1 giờ/ngày
- Ở tốc độ v20 gốc, 20 phút hành động rig tốn khoảng 5,7 giờ máy compose; bản fast còn khoảng 2,7 giờ (ước lượng nhân thẳng từ số đo 10 giây, chưa đo clip dài).
- Vẫn chưa đạt đích 2 giây máy/1 giây phim. Bước tiếp theo chưa làm: cắt mỗi layer về bounding box trước khi rotate/resize (hiện rotate toàn canvas 660×1168 kể cả vùng trong suốt), kỳ vọng giảm thêm nhưng phải đo mới tin.

## File
- `v20_fast_render.py` — script fast, sao từ `v20_render.py` chỉ sửa 3 điểm trên.
- `v20_fast.mp4` — clip fast 10,000 giây, 180 frame.
- Lỗi lúc thử: lần chạy đầu crash ở dòng in magenta max vì danh sách quét rỗng (sau khi đã compose xong frame); đã sửa và chạy lại sạch 82,4 giây.
