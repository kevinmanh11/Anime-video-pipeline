# GNM Prediction Test A — kết quả mặt anime

Ngày chạy: 2026-12-22 18:18–18:29 Asia/Bangkok trên Google Colab. Runtime được cấp Tesla T4 nhưng Colab cảnh báo script không dùng GPU; số thời gian dưới đây là CPU/TFLite thực tế trong lượt chạy, không phải tốc độ GPU. Cài `google-gnm[predict]` 21 giây. Script chạy 154,34 giây, peak RSS 6.482 MB. Không sửa script, không chạy fitter.

Đầu vào: mặt nữ hanfu chính diện 1280×1280, cùng nhân vật góc 3/4 1280×1280, 30 frame lấy mẫu mỗi 4 frame từ clip v02 dài 5 giây, 24 fps, 768×768.

## Phán quyết khắt khe

**Đậu một nửa: landmark và blink bám mặt anime tốt hơn dự kiến. Trượt phần quyết định của GMR: identity/pose suy ra ngoài miền huấn luyện quá mạnh, jaw gần như không có tín hiệu.** Chưa đủ điều kiện retarget thẳng OpenXR sang nhân vật anime. Cổng tiếp theo duy nhất còn đáng thử là fitter có prior + identity dùng chung để xem nó có kéo identity/pose về miền hợp lý mà vẫn giữ blink/miệng hay không. Nếu fitter không cứu được, dừng GNM cho mặt anime.

## Số đo thật

### Detector + GLR edge_xxs

- Detector chính thức tìm thấy mặt ở cả ảnh chính diện, góc 3/4 và 30/30 frame clip; không dùng fallback crop tay.
- Confidence ảnh tĩnh: chính diện 0,9907; góc 3/4 0,9908. Box rất cao, khoảng 591×959 px chính diện và 544×950 px góc 3/4 trên ảnh 1280, vì nó bao cả đầu/cổ chứ không chỉ mặt.
- 729 landmark mỗi ảnh/frame. Sigma median chính diện 7,92 px, góc 3/4 7,04 px; sigma p95 lần lượt 31,68 và 29,60 px. Clip sigma median 5,18–7,36 px.
- Thời gian detector+GLR trung bình khoảng 0,64 giây/ảnh hoặc frame trong script.
- QC hình: điểm mắt/miệng/viền hàm bám khá đúng ở chính diện và clip; góc 3/4 vẫn bám nhưng cụm mắt xa dày và lệch hơn. Điểm da đầu/cổ trải vào tóc, cổ và ngực vì tóc anime che cấu trúc đầu thật; không nên dùng toàn bộ 729 điểm như mặt nạ mặt.

### GMR + OpenXR

- GMR chạy detector ROI cho mọi đầu vào, trung bình khoảng 3,10 giây/frame clip trên CPU Colab. Tải GMR lần đầu 24,01 giây.
- Identity front-vs-3/4 cosine 0,9076; clip identity cosine so frame đầu thấp nhất 0,8527, trung bình 0,9760. Nghe có vẻ ổn, nhưng độ lớn hệ số thì không: identity max-abs chính diện 20,03, góc 3/4 33,64, clip dao động 12,32–63,71, trong khi khoảng identity điển hình của GNM là −3 đến +3. Đây là ngoại suy ngoài miền huấn luyện, không phải identity dùng được.
- Pose cũng lệch: ảnh chính diện cho head rotation khoảng pitch 10°, yaw −41° theo axis-angle GMR; clip head pitch trung bình khoảng 30°, yaw −14°. Neck rotation quanh 164° có thể chứa quy ước trục, nhưng head yaw/pitch vẫn không khớp mặt gần chính diện.
- Blink là tín hiệu sạch nhất: sample 6, khoảng 1,0 giây, `eyes_closed_l` nhảy 0,086 → 0,530 → 0,156; `eyes_closed_r` 0,031 → 0,495 → 0,121. Có đỉnh blink thứ hai ở sample 23, khoảng 3,83 giây, tối đa 0,568/0,533.
- Miệng yếu và nhiễu chéo: `jaw_drop` chỉ khoảng 0,0003–0,0006 ở các sample kiểm tra, gần như bằng 0. `upper_lip_raiser_l/r` đạt đỉnh đúng sample 21, khoảng 3,5 giây, ở 0,179/0,197, nên có tín hiệu môi trên. Nhưng `lip_tightener_l/r` lại nhảy mạnh nhất ở sample blink 6, tới 0,838/0,666, chứng tỏ biểu cảm miệng bị nhiễm chuyển động mắt.
- Tám kênh gaze OpenXR bằng 0 như thiết kế; gaze phải lấy từ eye rotation. Eye rotation clip biến thiên độ lệch chuẩn khoảng 4° mỗi trục chính, nhưng có offset trung bình 13–15° pitch nên cần hiệu chuẩn và chưa chứng minh bám iris anime.

## Ý nghĩa cho pipeline

- GLR edge có thể là cảm biến landmark/blink cho mặt anime, rẻ hơn nhiều so với GLR large và không cần crop tay trong test này.
- GMR raw không dùng làm identity/pose nhân vật. OpenXR raw chỉ nên lọc lấy blink và một số kênh môi sau hiệu chuẩn; đưa thẳng 68 kênh sang LivLiv/Mazat sẽ mang theo nhiễu miệng và pose sai.
- Fitter là phép thử quyết định còn lại vì nó tối ưu theo landmark kèm prior giải phẫu và identity dùng chung cho clip. Nó có thể sửa identity/pose, nhưng cũng có thể làm mất biên độ blink/miệng anime. Chưa chạy nên không kết luận thay.
- Sản lượng: riêng GLR+GMR đo được khoảng 3,74 giây/frame mẫu trên CPU Colab, chưa fitter. Ở nhịp lấy mẫu 6 fps cho thoại, 10 phút cần 3.600 frame, tương đương khoảng 3,7 giờ CPU theo số đo này. Muốn sản lượng phải bỏ GMR ở đa số frame, chỉ dùng GLR/blink, chạy GPU thật, hoặc fitter theo keyframe rồi nội suy.

## File kết quả

- `outputs/overlay_front.jpg`
- `outputs/overlay_view34.jpg`
- `outputs/overlay_clip_sheet.jpg`
- `outputs/results.json`
- `outputs/openxr_curves.csv`
