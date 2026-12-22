# Test v2 render report — 2026-12-21
Preset: 1152x640, 18fps, steps 4, frames 121 requested, output 124 frames / 6.89s each. Audio OFF (studio default). Tổng render 6 cảnh: 109.03s cho 41.33s phim = 2.64:1.

| Cảnh | Seed | Render | QC Harbor (frame từng giây) |
|---|---|---|---|
| S01 bắn điêu | 101 | 18.40s | FAIL end state: một điêu rơi rõ, điêu còn lại vẫn bay; giây 6 tên xuất hiện lại trên cung (reset). Cắt 0-5s dùng tạm được. |
| S02 quán nhỏ | 102 | 17.93s | PASS: đúng 2 người, nâu/xanh lá, không chữ, biểu cảm sống. |
| S03 dạy chưởng | 103 | 18.33s | PASS: đúng 3 người, hồ lô giữ vị trí, động tác chưởng rõ, mờ chuyển động giây 3. |
| S04 chưởng rồng | 104 | 18.31s | PASS: rồng 1-3s đâm đá, đá vỡ/bụi 4-6s, rồng không xuất hiện lại, tiền cảnh không bị xuyên. |
| S05 Tương Dương | 105 | 17.82s | PASS có lưu ý: đúng 2 người/cờ trống/quân xa, nhưng động tác gần như tĩnh, chỉ chỉ tay. |
| S06 hoàng hôn | 106 | 18.24s | PASS: đúng 2 người, màu canon giữ, gió/tóc sống. |

Kết luận: 5/6 dùng được ngay, đạt cổng đề xuất đóng skill. Điểm yếu còn lại: S01 reset cuối clip, S05 thiếu hành động, chưa có audio, QC mới ở mức frame từng giây chưa xem chuyển động mượt từng frame.
Bản ghép: clips/v01_anh_hung_xa_dieu_6canh.mp4 (41.33s).
