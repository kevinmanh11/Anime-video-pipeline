# LOG

## 2026-12-21 v01 GIF 16fps giữa 2 cảnh đầu
- Yêu cầu Steven: tạo GIF 16fps giữa 2 cảnh đầu, người múa kiếm.
- Hiểu theo: nội suy chuyển động từ ảnh 1 (kiếm hạ) sang ảnh 2 (giơ kiếm cạnh mặt) rồi quay ngược để loop liền, tổng 4 giây.
- Cảnh báo chất lượng: hai ảnh khóa nền/góc máy/trang phục đã trôi khác nhau, nội suy quang học sẽ morph nền và có thể méo tay/kiếm; đây là GIF xem nhịp, không phải chuyển động múa kiếm thật do model video sinh.
- RAM available trước render khoảng 221MiB nên xuất 960x540, giới hạn thread.
- Thử nội suy trực tiếp ảnh 1 -> ảnh 2 bằng ffmpeg minterpolate mci: frame giữa bị bóng đôi người, mặt méo, kiếm mất. Nguyên nhân hai ảnh nền/góc máy khác nhau và minterpolate mặc định coi là scene change nên dup frame; tắt scd thì morph nhưng ghost. Loại bản trực tiếp.
- Cách sửa: tạo 4 ảnh trung gian edit tuần tự từ ảnh 1, giữ nguyên nền/nhân vật/trang phục, chỉ đổi tay phải và góc kiếm: hạ chéo -> ngang -> chéo lên -> dựng đứng cạnh mặt. Kiểm từng ảnh full size: đúng một người một kiếm, nền giữ tốt; yếu nhất kiếm ảnh cuối ngắn hơn và tay áo thay đổi nhẹ.
- Ghép 5 khóa (ảnh 1 + 4 trung gian) nội suy minterpolate mci scd=none lên 16fps, ping-pong xuôi/ngược để loop múa kiếm, 960x540.
- Lỗi ghép lần đầu: concat filter 5 đoạn ảnh cho timestamp sai, chỉ ra 17 frame/1,06 giây. Sửa bằng image sequence key000-key004 ở 2fps rồi minterpolate.
- Kết quả kiểm tra: MP4/GIF 960x540, 64 frame, 4,00 giây, loop ping-pong; GIF 9,7MB, MP4 1,9MB. Contact sheet frame 4/12/20/28/44/60: một người, nền ổn, góc kiếm tiến triển rõ; yếu nhất kiếm/arm mờ trong suốt ở frame nội suy và thân người gần như đứng yên.
