# Cổng test 60 giây cho mục tiêu 1 giờ/ngày, tối thiểu 20 phút hành động

Ngày soạn: 23/12/2026. Trạng thái: chỉ nghiên cứu, chưa render, chưa thuê GPU, chưa đăng ký dịch vụ nào.

## Ràng buộc Steven đã chốt trong chat 23/12/2026

- Bỏ molab khỏi bài toán.
- Miễn phí lặp lại + khoảng 100.000 VND/tháng.
- Vẫn yêu cầu 1 giờ phim/ngày.
- Tối thiểu 20 phút cảnh hành động/ngày.
- Đầu ra 18fps; chất lượng pi-H3 giữ cho cận mặt/cao trào.
- Modal: "Nghiên cứu thôi", không mở lại đăng ký khi chưa chốt lại.

## Điểm yếu nhất của phân bổ vừa tính: biên retake chỉ khoảng 14%

Phân bổ trong chat:

| Phần | Thời lượng/ngày | Hình thật/giây | Frame thật/ngày |
|---|---:|---:|---:|
| Hành động hero pi-H3 preset đẹp | 3,4 phút | — | — |
| Hành động nhanh ảnh ghép | 6,6 phút | 9 | 3.564 |
| Hành động trung bình ảnh ghép/rig | 10 phút | 4 | 2.400 |
| Thoại/tĩnh | 40 phút | 2 | 4.800 |
| **Tổng** | **60 phút** |  | **10.764** |

Trần frame giả định trong chat: Kaggle T4 khoảng 7.200 frame/ngày (2 giây/frame) + Salad RTX 3090 bằng 100k khoảng 5.076 frame/ngày (1 giây/frame) = khoảng **12.276 frame/ngày**.

Hệ quả chưa được nói rõ trong chat:

- Biên trống chỉ khoảng **1.512 frame/ngày, tức 14%**.
- Tỉ lệ frame dùng được ngay (keeper rate) phải đạt tối thiểu **10.764 / 12.276 ≈ 87,7%**. Dưới mức đó, riêng retake đã vượt trần Kaggle + Salad.
- Keeper 80% cần sinh khoảng 13.455 frame/ngày, vượt trần khoảng 10%. Keeper 70% cần khoảng 15.377 frame/ngày, vượt khoảng 25%.
- Các tốc độ 1–2 giây/frame là giả định chưa đo với đủ LoRA + IP-Adapter + ControlNet pose/depth + khóa nền. Nếu Kaggle chậm thành 2,5 giây/frame và Salad 1,5 giây/frame, trần còn khoảng 9.840 frame/ngày, thấp hơn nhu cầu 10.764 ngay cả khi keeper 100%.
- Chưa trừ thời gian train LoRA, trích pose, nạp model, queue, QC, dựng và quota Kaggle biến động.

Kết luận khắt khe: phân bổ 1 giờ/ngày **vừa trên giấy nhưng chưa có biên sản xuất thật**. Con số quyết định không phải giá GPU mà là hai số chưa đo: **giây/frame thật với đủ khóa nhân vật** và **keeper rate của frame hành động**.

## Cổng test quyết định: lát cắt 60 giây đúng tỉ lệ ngày sản xuất

Không test một cảnh đẹp đơn lẻ. Test đúng tỉ lệ 20 giây hành động + 40 giây thoại trong 60 giây:

| Đoạn | Thời lượng | Cách làm | Frame thật |
|---|---:|---|---:|
| Hero | 3,4 giây | pi-H3 preset đẹp, khóa đầu-cuối | — |
| Hành động nhanh | 6,6 giây | Ảnh ghép 9 hình/giây, RIFE lên 18fps | khoảng 59 |
| Hành động trung bình | 10 giây | Ảnh ghép/rig 4 hình/giây, cắt 2–4 giây/shot | 40 |
| Thoại/cận tĩnh | 40 giây | 2 hình/giây, lớp miệng/mắt/tóc | 80 |
| **Tổng** | **60 giây** |  | **khoảng 179 frame** |

Điều kiện test để số đo có giá trị:

1. Cùng một nhân vật hanfu + kiếm xuyên suốt; có ít nhất một shot kiếm qua gần mặt và một shot xoay người, vì đó là chỗ tay/kiếm/mặt dễ hỏng nhất.
2. Pose phải đến từ nguồn lặp lại được ở quy mô ngày (rig/mocap/thư viện pose), không vẽ tay từng frame cho bài test rồi ngoại suy.
3. Đo riêng: thời gian nạp model, giây/frame thật gồm ControlNet/IP-Adapter, thời gian trích pose, thời gian RIFE, thời gian QC của người, số frame sinh ra và số frame dùng được.
4. Chấm đủ 10 checkpoint của Steven (mặt, vũ khí, trang phục, hành động, nhịp, bối cảnh, hiệu ứng, lỗi lạ, khóa đầu-cuối, thông số), điểm tổng lấy mục yếu nhất.
5. Báo fps, seed, độ phân giải và thời gian render cho clip giao.

## Ngưỡng đậu/rớt, tính ngược từ trần ngày

Đậu để tiếp tục hướng 1 giờ/ngày khi đồng thời:

- Keeper rate frame ảnh ghép **≥ 88%** ở chất lượng chấp nhận được, hoặc có nguồn frame rẻ hơn bù phần thiếu.
- Tốc độ đo thật giữ trần Kaggle + Salad **≥ khoảng 12.300 frame/ngày** sau khi trừ nạp model/queue.
- Điểm yếu nhất trong 10 checkpoint của đoạn hành động nhanh **≥ 6,5/10** và thoại/cận tĩnh **≥ 7,5/10** (mức kỳ vọng đã báo trong chat; Steven có thể nâng ngưỡng).
- Thời gian QC + sửa của người cho 60 giây ngoại suy ra ngày sản xuất vẫn nằm trong quỹ thời gian Steven chấp nhận; con số này phải đo, không giả định bằng 0.

Rớt một ngưỡng thì không tăng sản lượng bằng cách sinh thêm frame mù. Ba đòn bẩy sửa theo thứ tự rẻ nhất:

1. Giảm hình thật/giây ở hành động trung bình và thoại bằng giữ hình, pan/zoom, lớp miệng/mắt/tóc, impact frame và tái sử dụng loop.
2. Tăng tỉ lệ tái sử dụng asset/pose/biểu cảm lên 40–60% như đã nêu, đo tỉ lệ tái sử dụng thật trong lát cắt 60 giây.
3. Chỉ khi hai đòn trên không đủ mới xét tăng ngân sách Salad hoặc giảm mục tiêu phút/ngày; không hạ chất lượng pi-H3 của đoạn hero để cứu số lượng.

## Việc chưa làm

Chưa chọn nhân vật/keyframe cho lát cắt, chưa dựng notebook Kaggle, chưa train LoRA, chưa thuê Salad, chưa hoàn tất Modal và chưa render. Bước tiếp theo cần Steven chốt là có chạy cổng test 60 giây này không, và dùng nhân vật/cảnh nào làm chuẩn.
