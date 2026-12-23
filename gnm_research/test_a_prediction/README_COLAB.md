# GNM Test A — chạy trên Colab

Mục tiêu: kiểm tra GNM Prediction có bám mặt anime không, không chạy fitter toàn clip ở lượt đầu.

1. Mở Colab, chọn GPU T4 nếu có (CPU vẫn chạy được nhưng chậm hơn).
2. Upload `gnm_test_a_package.zip`, giải nén.
3. Cài package:
   `pip install -q "google-gnm[predict] @ git+https://github.com/google/GNM.git"`
4. Chạy:
   `python test_a_prediction/run_test_a.py`
5. Tải về `test_a_prediction/outputs/gnm_test_a_outputs.zip` và chụp/log các dòng `[GNM-A]`.

Đầu vào: ảnh chính diện, ảnh 3/4, 30 frame lấy mẫu mỗi 4 frame từ clip thoại 5 giây/24fps.
Đầu ra: overlay landmark, results.json, đường cong OpenXR 68 kênh, thống kê identity drift và thời gian/RAM.
