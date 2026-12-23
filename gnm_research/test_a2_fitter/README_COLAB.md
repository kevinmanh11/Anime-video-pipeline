# GNM Test A2 — fitter cứu identity/pose

Mục tiêu: kiểm tra fitter chính thức có prior + identity dùng chung có kéo kết quả GMR raw của Test A về miền hợp lý hay không, đồng thời giữ blink/môi.

Đầu vào:
- `inputs/front.png`, `inputs/view34.png`: 1280×1280.
- `inputs/clip_5s_24fps_768.mp4`: clip gốc 5 giây, 24 fps, 768×768, 120 frame.
- `inputs/clip_sampled30_6fps_768.mp4`: 30 frame lấy mẫu mỗi 4 frame, đóng gói 6 fps để fitter video chạy gọn; sample 6 = blink khoảng 1,0 giây gốc, sample 21 = miệng khoảng 3,5 giây gốc.
- `inputs/test_a_results.json`, `inputs/test_a_openxr_curves.csv`: số đo GMR raw để so.

Cổng đậu:
- Identity fitted max-abs giảm mạnh, mục tiêu ≤5, không còn 20–64.
- Head pose ảnh chính diện yaw/pitch trong khoảng ±15° quanh chính diện theo quy ước của fitter, hoặc render mesh chứng minh đầu thẳng.
- Blink sample 6 vẫn là đỉnh rõ, mục tiêu eyes_closed ≥0,35.
- Tín hiệu miệng sample 21 rõ hơn jaw raw gần 0 và không bị lip_tightener nhảy mạnh nhất ở sample blink.
- Video identity dùng chung thật, biểu cảm/pose theo thời gian không giật nặng.

Cần xuất: render/overlay front, view34, clip; JSON/CSV fitted identity, expression, rotations, OpenXR; thời gian từng stage, JAX device, peak RAM/VRAM nếu đo được.
