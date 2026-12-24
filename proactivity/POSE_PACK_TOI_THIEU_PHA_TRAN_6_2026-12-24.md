# Pose pack tối thiểu phá trần 6/10 của rig hanfu v24
Ngày soạn: 2026-12-24. Căn cứ: v24 loop 20 vòng, 18fps, seed lá 42, 720×1280, 10 giây, compose 128,0 giây máy, tổng 6/10 (mục yếu nhất lỗi lạ 6; mặt/vũ khí/trang phục/hành động/nhịp/hiệu ứng/khóa đầu-cuối 7, bối cảnh 8, thông số 8). Chưa vẽ, chưa render bản mới.

## Kết luận khắt khe
Thêm hiệu ứng, deform tay áo hay chỉnh polygon nữa không phá trần. Ba nút cấu trúc còn lại:
1. Cẳng tay xa chưa cử động thật, chỉ tay áo sway.
2. Mặt chỉ có cười/miệng/chớp, không có biểu cảm hành động.
3. Chân chiếu 2D pha lướt qua nhau vẫn chồng, trượt stance 2,25px/frame; zoom còn viền magenta/maroon mép tóc/tay áo.

## Bộ tối thiểu nên vẽ (không vẽ lan man)
Sáu pose toàn thân cùng identity/trang phục/tỉ lệ, góc nghiêng khoảng 40°, bộ phận tách biệt rõ, kèm patch không tay/kiếm đắp tóc/áo sau tay cho từng pose:
1. Thủ thế thấp, kiếm chĩa xuống chéo, tay xa mở giữ thăng bằng.
2. Giơ kiếm qua đầu, thân vặn, tay xa kéo về sau.
3. Chém chéo xuống, trọng tâm dồn chân trước, tay áo bay lag.
4. Đỡ/gạt ngang, kiếm chắn trước thân, tay xa nâng ngang ngực.
5. Đâm thẳng, vai kiếm xoay tới, tay xa duỗi ngược.
6. Thu kiếm kết thế, mũi kiếm hướng lên (khóa về pose gốc hiện tại).

Sáu biểu cảm cùng tọa độ mặt: nghiêm khi thủ thế, hét/Quyết khi chém, ngạc nhiên khi đỡ, đau/né, cười nói (đã có), chớp mắt nhanh khoảng 0,11 giây (đã có timing). Mỗi biểu cảm cần biến thể toàn khung hoặc patch đúng tọa độ, không morph dần làm mờ mắt.

## Cách dùng để không tốn công
- Pose 1-6 là key pose snap: anticipation giữ pose cũ, chuyển dứt khoát 2-4 frame ở 18fps, settle bằng tay áo/tóc/váy lag. Không morph pose xa.
- Đi bộ vẫn dùng mocap Walk_Loop và polygon chân Steven đã cắt; chỉ khóa stance foot tốt hơn nếu đo được, không vẽ lại chân.
- Cẳng tay xa vẽ dài ẩn dưới tay áo như tay kiếm, proximal sau áo/tóc, distal layer trước; patch đắp sau tay bắt buộc.
- Cổng đậu từng pose: identity/trang phục khớp pose gốc khi xem full-size, tay/kiếm tách khỏi váy/tóc, không lỗ trắng sau tay, viền magenta không lộ ở khung thường. Pose trượt identity thì vẽ lại pose đó, không kéo cả bộ vào rig.

## Thứ tự làm tiết kiệm nhất
1. Vẽ thử pose 3 (chém chéo) + biểu cảm quyết + cẳng tay xa cử động. Đây là pose khó nhất và chạm cả ba nút.
2. Ghép thử 2 giây snap thủ thế -> chém -> thu kiếm, chấm 10 checkpoint. Chỉ khi hành động/lỗi lạ lên trên 6 mới vẽ nốt 5 pose còn lại.
3. Đủ 6 pose mới dựng video cổng 60 giây nhiều cảnh ngắn; chưa đủ thì v24 chỉ nên là tầng sản lượng cảnh xa/thoại, pi-H3 giữ cận mặt/cao trào.

## Điều không nên làm tiếp
- Không loop hiệu ứng vòng nữa trên cùng một pose.
- Không chỉnh polygon tay thêm: v22/v23 đã chứng minh trần tấm tay áo rigid 5/10.
- Không đầu tư pack 47 lớp LangCore trước khi pose pack này chứng minh cận mặt/thoại là nút yếu nhất.
