# Kế hoạch local đạt mức Omni Flash (không dùng Omni)

Chốt hướng với Steven 2026-12-19: Omni Flash là mốc chuẩn, không phải giải pháp. Mốc cần đuổi: clip đấu kiếm/gậy 6 giây, hình 9, consistency 8,5, biên đạo 8, trọng lượng 7, camera 8, tổng ~8,2/10. Local hiện tại AniSora rừng trúc 6,5–6,8/10 (biên đạo 5,5, camera 4, mượt 4).

## Vì sao local có cửa

- MiniMax H3 open weights Elo text-to-video ~1159–1164, ngang/nhỉnh hơn Omni ~1151; image-to-video H3 ~1134 so với Omni ~1086. Model gốc không thua, thua ở cách dùng.
- FastH3 V2 là H3 chưng cất 8 bước: trên RTX PRO 6000 như molab, clip 5 giây 832×480 khoảng 13,5 giây, 1344×768 khoảng 36,5 giây kèm âm thanh. Bản QAD-v2 giảm lỗi lượng tử hóa khoảng 13–19% so với V2 NVFP4 thường.
- H3 có đủ chế độ: T2VA (chỉ prompt), I2VA (ảnh đầu), FL2VA (khóa đầu-cuối), Ref2VA (9 ảnh + 3 video + 3 audio tham chiếu), prompt có cấu trúc shot/cut theo timestamp, camera và âm thanh trong một prompt.
- Molab RTX PRO 6000 96 GB đủ chạy bản chất lượng cao, không cần ép xuống cấu hình card nhỏ.

## Pipeline mục tiêu

1. **Kịch bản theo nhịp**: mỗi clip 5–6 giây chia 3–4 nhịp rõ (tấn công → đỡ → phản công → kết đòn có tiếp đất), viết prompt H3 đúng format chính thức: integrated_multimodal_description theo [Shot 1]/[Shot 2] kèm timestamp cắt cảnh, overall_soundscape, non_diegetic_music.
2. **Ảnh khóa + tham chiếu nhân vật**: tạo character sheet và ảnh khóa đầu/cuối cho từng nhịp; dùng Ref2VA giữ mặt/trang phục/vũ khí, FL2VA khóa đường đi chuyển động. Đây là lợi thế local mà Omni text-only không có.
3. **Render hai tầng**: FastH3 QAD-v2 quét seed nhanh (13–37 giây/clip), chọn seed tốt nhất, render final bằng H3 gốc nhiều bước hơn hoặc FastH3 ở 1344×768.
4. **QC tự động + retake**: trích contact sheet 3 fps, chấm khắt khe hình/consistency/biên đạo/trọng lượng/camera; dưới ngưỡng thì đổi seed/prompt render lại, ghi LOG.md từng vòng. Retake local miễn phí là vũ khí chính.
5. **Hậu kỳ**: nội suy RIFE lên 60 fps khi cần, upscale, Foley/âm thanh H3 gốc, ghép shot bằng frame cuối làm frame đầu shot sau.
6. **Đòn khó đặc biệt**: Wan Animate 2/Viggle-Animate chép chuyển động từ video lái (mocap/rig VRM của Steven) khi prompt không đủ kiểm soát biên đạo.

## Thí nghiệm đầu tiên (A/B cùng cảnh với Omni)

- Cảnh: lính giáp cầm kiếm đấu bà lão cầm gậy, 6 giây, 1280×720, 24 fps.
- Ba biến thể: (a) FastH3 T2VA chỉ prompt chi tiết như Steven đã dùng; (b) FastH3/H3 Ref2VA + ảnh khóa nhân vật; (c) AniSora cùng ảnh khóa làm mốc cũ.
- Chấm cùng thang với clip Omni, mục tiêu tổng ≥8,2 và biên đạo ≥8.
- Cần Steven gửi prompt gốc đã dùng cho Omni để A/B công bằng; nếu không, Harbor tự viết prompt tương đương theo mô tả clip.

## Rủi ro thật

- H3 không chuyên anime: nét có thể ngả 3D cel-shaded, trang phục trôi chi tiết. Ảnh khóa/Ref2VA và LoRA nhân vật là cách khắc phục, chưa được chứng minh trên cảnh của Steven.
- FastH3 distilled có thể mất chi tiết cảnh đông/bận; bản H3 gốc chậm hơn nhiều (5090 khoảng 167 giây/clip 5 giây 1344×768 ở 20 bước) nhưng vẫn nhanh hơn chờ Omni 5 phút.
- Chưa cài/chưa chạy FastH3 trên molab; cần kiểm tra file model, dung lượng đĩa và workflow ComfyUI trước khi hứa thời gian.

## Mục tiêu sản lượng: 10 phút mỗi ngày

Steven chốt 2026-12-19: một clip dài 10 phút mỗi ngày ở mức chất lượng Omni. Tính toán:

- 600 giây thành phẩm = 120 shot 5 giây, 100 shot 6 giây, 60 shot 10 giây hoặc 40 shot 15 giây.
- FastH3 1344×768 (36,5 giây cho 5 giây): render 1 lần đạt ngay khoảng 73 phút; retake trung bình 3 lần khoảng 3,6 giờ; 5 lần khoảng 6,1 giờ.
- FastH3 832×480 (13,5 giây cho 5 giây) quét nháp: 27 phút cho 1 lần, retake 5 lần khoảng 2,2 giờ, rồi chỉ render final shot đã chọn ở độ phân giải cao.
- So sánh Omni: 600 giây × 3 credit = 1.800 credit/ngày chưa retake, chờ tuần tự 100 clip × 5 phút = 8,3 giờ. Local là đường duy nhất khả thi cho sản lượng này.
- Nút thắt thật không phải GPU mà là: kịch bản/storyboard 100 shot, ảnh khóa/tham chiếu nhất quán, QC chọn take, dựng/âm thanh/phụ đề. Tất cả phải batch tự động, Steven chỉ duyệt ở các cổng chính.
- Điều kiện cần chứng minh trước khi cam kết: (1) FastH3 đạt ≥8,2/10 trên cảnh đấu nhau; (2) tỉ lệ take đạt không cần retake quá 3 lần; (3) molab chạy hàng đợi nhiều giờ ổn định, tự resume khi rớt phiên; (4) nhân vật giữ nhất quán qua 100 shot bằng Ref2VA/LoRA.
