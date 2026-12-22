# Bảng chốt pi-H3: 2 bước vs 4 bước (soạn 2026-12-20, trước khi có clip)

Mục đích: chốt ngưỡng TRƯỚC khi xem clip, tránh nới tay vì clip nhanh.
Mốc đã đo thật (FastH3, cảnh bà lão, ảnh khóa duel_key1, 141 frame):
- 1344×768: ~65 giây/clip, tự chấm ~8,4/10
- 832×480 + upscale: 25,4 + 8,2 = **33,6 giây/clip**, chất lượng gần bản gốc
- Mốc Omni Flash của Steven: ~8,2/10 — dưới mức này là không đạt mục tiêu

## Quy ra 10 phút phim (102 shot × 5,875 giây)

| Tổng thời gian/clip | 1 lượt | Retake ×1,3 | Retake ×2 |
|---|---|---|---|
| 65 giây (FastH3 768p) | 110 phút | 144 phút | 221 phút |
| 33,6 giây (FastH3 480p+upscale) | 57 phút | 74 phút | 114 phút |
| 25 giây | 42 phút | 55 phút | 85 phút |
| 20 giây | 34 phút | 44 phút | 68 phút |
| 15 giây | 26 phút | 33 phút | 51 phút |

Đọc bảng: từ 33,6 xuống 20 giây/clip chỉ tiết kiệm ~30 phút cho cả ngày
render (ở mức retake ×1,3). GPU đã không còn là nút thắt — ảnh khóa + QC mới là.
Nên tốc độ chỉ đáng đánh đổi khi chất lượng gần như không mất.

## Chấm từng clip (điền khi clip về, chấm khắt khe, điểm yếu nhất trước)

| Clip | Render (s) | +Upscale = tổng (s) | Điểm /10 | Lỗi nặng nhất |
|---|---|---|---|---|
| 4-step 832×480 seed31 | | | | |
| 4-step 1344×768 seed31 | | | | |
| 2-step 832×480 seed31 | | | | |
| 2-step 1344×768 seed31 | | | | |
| 4-step 832×480 seed32 (ấm máy) | | | | |

Kiểm bắt buộc mỗi clip: đúng 1 kiếm mỗi người suốt clip · tay cầm kiếm không
trôi · mặt/trang phục không đổi giữa chừng · đòn có trọng lượng, chân chạm đất
có quán tính · nhịp dày, không đoạn đứng chờ · tỉ lệ nhân vật so với bối cảnh
không phình ở cuối clip.

## Luật chốt đề xuất

1. **2-step chỉ thắng khi đủ cả ba**: điểm ≥ 8,2 (sàn Omni), kém 4-step
   không quá 0,3 điểm, và tổng thời gian (kèm upscale) nhanh hơn 4-step
   ít nhất 30%. Thiếu một điều kiện → giữ 4-step.
   (Tiền lệ của Steven: bản 20 giây/clip bị chê xấu, 3 bước vỡ cảnh —
   nhanh mà dưới sàn chất lượng là loại, không thương lượng.)
2. **pi-H3 chỉ thay FastH3 khi**: tổng ≤ 33,6 giây/clip ở điểm ≥ 8,4,
   hoặc cùng thời gian mà điểm cao hơn rõ. Ngang bằng thì giữ FastH3
   vì đã có script + số đo + 6/6 take đạt.
3. Nếu 2-step đạt sàn nhưng 4-step đẹp hơn hẳn (chênh > 0,5 điểm):
   dùng 4-step cho shot chính, cân nhắc 2-step chỉ cho shot phụ/cảnh xa.
