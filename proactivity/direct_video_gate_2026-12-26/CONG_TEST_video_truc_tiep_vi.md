# Cổng test video AI trực tiếp trong Muse — 26/12/2026

## Số đo thật sáng nay
- v02 đàn ông cưỡi ngựa: tổng 2 phút 33 giây cho clip 10 giây.
- v03 nam + nữ chung ngựa: tổng 2 phút 18 giây cho clip 10 giây.
- Trung bình hai lượt đo: **2 phút 25,5 giây / clip 10 giây**, dọc 720×1280, 24fps, công cụ không trả seed.
- Cả ba bản đạt ngay lần render đầu theo QC frame; v03 yếu ở 2 frame đầu người nam bị che một phần.
- Chưa chứng minh: quota/ngày, chạy song song được không, nhất quán nhân vật hanfu + kiếm qua nhiều clip, thoại/lip-sync.

## Quy đổi sản lượng (tuần tự, chưa retake)
| Mục tiêu | Số clip 10 giây | Thời gian chờ tuần tự |
|---|---:|---:|
| 5 phút hero/ngày | 30 | ~1 giờ 13 phút |
| 20 phút hành động/ngày | 120 | ~4 giờ 51 phút |
| 60 phút phim/ngày | 360 | ~14 giờ 33 phút |

Retake 20% nhân thêm 1,2 lần: 5 phút hero thành ~1 giờ 27 phút; 20 phút hành động thành ~5 giờ 49 phút.

Kết luận khắt khe: đường này **không tự gánh 1 giờ/ngày** nếu chạy tuần tự. Nhưng nó vừa đúng tầng hero 5 phút/ngày trong phân tầng cũ (5 hero + 15 action rig-previz + 25 thoại + 15 toàn cảnh) mà không cần molab/GPU — nếu qua cổng dưới đây và quota đủ ít nhất ~36 lượt/ngày kể cả retake.

## Cổng test quyết định (chưa chạy, chờ Steven chốt)
Chỉ 3 clip, mỗi clip 10 giây dọc, nhiều cảnh ngắn trong clip, cùng một cặp nhân vật hanfu có kiếm:
1. **Cận mặt + thoại ngắn**: mặt giữ nguyên, miệng khớp, không trôi trang phục.
2. **Đấu kiếm hai người**: kiếm không tách/gãy/biến dạng, tay cầm đúng, không thừa chi, nhịp nhiều cảnh.
3. **Nối tiếp clip 2**: cùng nhân vật/bối cảnh, khóa đầu khớp cuối clip trước, không khựng ở nối.

Chấm theo 10 checkpoint của Steven (mặt, vũ khí, trang phục, hành động, nhịp, bối cảnh, hiệu ứng, lỗi lạ, khóa đầu-cuối, thông số), tổng lấy mục yếu nhất.
- Đậu: cả 3 clip yếu nhất ≥8/10 và không lỗi kiếm/mặt rõ ràng → xếp đường này làm tầng hero, test tiếp quota bằng một batch 10 clip.
- Trượt một mục <8: chỉ dùng cho cảnh phụ/xa, pi-H3/rig vẫn giữ hero.
- Bị chặn quota/khu vực giữa chừng: ghi lại số lượt đã dùng trong ngày làm trần thật, không suy đoán.

Ước lượng thời gian cổng: 3 clip × ~2 phút 26 giây ≈ 7–8 phút chờ tuần tự, chưa kể QC. Đây là ước lượng từ hai số đo sáng nay, không phải cam kết.
