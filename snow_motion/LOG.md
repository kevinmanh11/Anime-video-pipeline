# LOG — Snow motion

## 2026-12-21 09:07 Asia/Saigon

- Steven yêu cầu cho Snow di chuyển 10 giây.
- Repo OpenVibeModel không kèm .blend/model Snow, chỉ có ảnh render; tạo video AI trực tiếp trong Muse vẫn bị chặn theo khu vực. Chọn render code 2.5D từ `Full.webp`: tách nền theo khoảng cách màu, warp lát ngang cho tóc/thân/đuôi đung đưa, thở/bob/tilt nhẹ, chớp mắt 4 lần, tuyết rơi, bóng đất. 720×1280, 24fps, 10 giây.
- v01 lỗi: mảng int16 bình phương tràn số làm alpha hỏng, quần áo đen thành trong suốt/trắng; blob nền vẽ alpha không blend thành vòng trắng cứng. Đã sửa sang float32 và alpha_composite overlay có blur.
- v02 render 26,3 giây, 240 frame, đúng 10,000 giây, 1,47 MB. Đã trích contact sheet 4 frame kiểm tra: nhân vật nguyên vẹn, nền sạch, frame chớp mắt thấy mí trắng hơi rõ nhưng ngắn 0,22 giây.
- Giới hạn: đây là idle 2.5D từ ảnh tĩnh, không phải rig 3D thật; tay/chân không bước, đầu không quay. Muốn chuyển động thật cần đưa ảnh khóa sang pi-H3 trên molab hoặc có file model.

## 2026-12-21 09:41 Asia/Saigon — đi lại/chạy/nhảy

- Steven sửa yêu cầu: di chuyển là đi lại, chạy, nhảy, không phải idle.
- Làm puppet 2.5D từ ảnh Full: cắt hai chân/đuôi/thân, chân xoay quanh hông + nhấc luân phiên, thân bob/roll, đuôi lag. Timeline 10 giây: 0,5–3,5 đi về phía camera, 3,5–6,5 chạy nhanh dần + bụi chân, 6,5–7,0 lấy đà, 7,0–8,2 nhảy, 8,2–8,6 tiếp đất, còn lại idle/chớp mắt. 540×960/24fps vì RAM available chỉ khoảng 155 MiB lúc bắt đầu.
- v03 lỗi scale quá lớn cắt đầu khi nhảy, polygon chân dính túi/dây tạo vệt đen. v04 thu scale/giảm swing vẫn cắt tai và còn vệt. v05 thu polygon chân, vệt trắng giữa hai chân. v06 thêm backing đen quá rộng thành tấm đen hai bên. v07 backing chỉ ở khe giữa hai chân, nhảy thấp hơn; contact sheet 6 frame kiểm tra đạt mức puppet xem được, còn vệt mảnh cạnh giày và tay vẫn trong túi nên không vung tay.
- Giới hạn thật: chân là ống quần cắt từ ảnh tĩnh xoay quanh hông, không có gối/bàn chân 3D, không quay người; muốn đi/chạy/nhảy tự nhiên như model thật cần pi-H3 i2v hoặc file rig.
