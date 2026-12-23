# LOG — Nghiên cứu GNM của Google

## 2026-12-22 18:12 Asia/Bangkok
- Steven yêu cầu: “Nghiên cứu GNM của google”.
- Đọc memory liên quan: tiêu chí nhân vật anime đẹp cận mặt, free, rigged sẵn, thay quần áo nam/nữ, hanfu/kiếm; đường cận mặt hiện thắng là See-through → LivLiv; Mazat/VRoid quanh 6–6,5/10, pi-H3 khoảng 8,5/10.
- Kiểm tra RAM local trước khi nghĩ tới chạy thử: tổng 7,8 GiB, available khoảng 249 MiB. Không clone/chạy GNM local trong lượt này để tránh ngốn RAM; nghiên cứu từ repo/tài liệu chính thức, technical report và benchmark độc lập được đăng trong issue của repo.
- Nguồn chính đã đọc:
  - Repo `google/GNM`: trạng thái 7.613 sao, 673 fork, 277 commit tại lúc kiểm tra; Apache-2.0; tin GNM Prediction 2026-12-17 và GNM Body preview 2026-12-21.
  - `gnm/shape/README.md`, `README_HEAD.md`, `README_BODY.md`, `gnm/prediction/README.md`.
  - Trang dự án `google.github.io/GNM`.
  - Technical report GNM Head arXiv:2607.23687 qua kết quả tìm kiếm/tóm tắt số đo.
  - Issue benchmark Prediction v4 trong repo google/GNM (người dùng độc lập đo CPU): GLR/GMR/Fitter, peak RSS.
  - Nguồn phụ về stylized/anime, Blender/GLB và giới hạn appearance để đối chiếu, không dùng thay tài liệu chính thức khi có mâu thuẫn.
- Không render, không tải checkpoint, không sửa pipeline. Kết luận và cổng test đề xuất nằm trong `RESEARCH_vi.md`.

## 2026-12-22 18:16 Asia/Bangkok — Steven chốt Test A
- Steven chọn “Chạy Test A: GNM Prediction trên mặt anime”.
- Kiểm tra việc song song: một browser task molab khác đang retake clip LTX ở chat khác. Không shutdown molab và không mở GPU molab song song, đúng nguyên tắc của Steven. RAM local khả dụng khoảng 1,3 GiB, không đủ an toàn cho Prediction model lớn/fitter.
- Chọn đường Colab chính thức của GNM Prediction để chạy test độc lập. Chuẩn bị gói `gnm_test_a_package.zip` (5,4 MB): ảnh chính diện, ảnh 3/4, 30 frame lấy mẫu mỗi 4 frame từ clip v02 5 giây/24fps/768×768, script `run_test_a.py` và hướng dẫn Colab.
- Thiết kế lượt đầu: GLR edge_xxs + detector chính thức, fallback crop tay nếu detector/ROI trượt mặt anime; GMR vit_large; OpenXR mapper 68 kênh. Chưa chạy fitter toàn clip. Script xuất overlay landmark, results.json, openxr_curves.csv, identity drift, thời gian và peak RSS; đã kiểm tra cú pháp Python.
- Lỗi chuẩn bị: ffmpeg local không nhận `-vsync`, đổi sang `-fps_mode vfr`, trích đủ 30 frame.

## 2026-12-22 18:18–18:29 Asia/Bangkok — Test A chạy xong trên Colab
- Colab cấp Tesla T4 nhưng cảnh báo script không dùng GPU; thời gian đo là CPU/TFLite. Cài `google-gnm[predict]` 21 giây, script 154,34 giây, peak RSS 6.482 MB, không sửa script, không fitter.
- Detector chính thức tìm thấy mặt chính diện, góc 3/4 và 30/30 frame clip, confidence ảnh tĩnh khoảng 0,991, không fallback crop tay. GLR edge cho 729 landmark, sigma median 7,92 px chính diện, 7,04 px góc 3/4, clip 5,18–7,36 px; detector+GLR khoảng 0,64 giây/frame.
- QC overlay: mắt/miệng/viền hàm bám khá đúng; điểm da đầu/cổ trải vào tóc/cổ/ngực. Góc 3/4 bám nhưng cụm mắt xa dày/lệch hơn.
- GMR khoảng 3,10 giây/frame clip. Identity cosine front-vs-3/4 0,9076, clip min 0,8527, nhưng identity max-abs 20,03 chính diện, 33,64 góc 3/4 và 12,32–63,71 trong clip, xa khoảng điển hình −3..+3. Head pose ảnh chính diện yaw khoảng −41°, clip pitch trung bình khoảng 30°, không khớp mặt gần chính diện.
- Blink sạch: sample 6 khoảng 1,0 giây eyes_closed trái/phải đạt 0,530/0,495, đỉnh thứ hai sample 23 đạt 0,568/0,533. Jaw_drop gần 0; upper_lip_raiser đạt đỉnh đúng sample 21 khoảng 3,5 giây ở 0,179/0,197, nhưng lip_tightener nhảy mạnh nhất ở sample blink 6 tới 0,838/0,666, nhiễu chéo rõ.
- Phán quyết: GLR/blink đậu một nửa, GMR identity/pose/jaw trượt; chưa retarget thẳng OpenXR. Cổng còn lại là fitter có prior + identity dùng chung, Steven chưa chốt. Báo cáo `test_a_prediction/TEST_A_REPORT_vi.md`, output trong `test_a_prediction/outputs/`.

## 2026-12-22 19:48 Asia/Saigon — Steven chốt Test A2
- Steven chọn “Chạy Test A2: fitter cứu identity/pose”.
- Chuẩn bị gói `gnm_test_a2_package.zip`: front/view34, clip gốc 5 giây/24fps/768, bản sampled 30 frame/6fps để fitter video gọn, kết quả Test A để so và cổng đậu định trước (identity max-abs mục tiêu ≤5, pose chính diện ±15°, blink ≥0,35, miệng sample 21 rõ và không nhiễu chéo blink).
- Đường chạy dự kiến Colab chính thức, ưu tiên JAX CUDA trên T4; nếu JAX chỉ CPU thì fit ảnh trước rồi video sampled 30 frame. Không dùng molab trong lượt này để tránh xung đột việc khác và giữ cùng môi trường đo với Test A.
- 19:54 Asia/Saigon Steven nói “Stop”; đã đóng browser task Colab Test A2 ngay, chưa có kết quả fitter. Không tự chạy lại trừ khi Steven yêu cầu.
- 19:59 Asia/Saigon Steven nói “Tắt molab đi”; đã shutdown session `small-model-test` đang Running trên RTX Pro 6000, không xóa notebook/file. Danh sách molab xác minh Running 0, không còn session Running/Scheduling/Starting.
