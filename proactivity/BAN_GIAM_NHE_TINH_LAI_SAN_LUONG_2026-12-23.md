# Bản giảm nhẹ: tính lại sản lượng 1 giờ/ngày, tối thiểu 20 phút hành động

Ngày soạn: 23/12/2026. Trạng thái: chỉ nghiên cứu, chưa render, chưa thuê GPU, chưa đăng ký dịch vụ nào.

## Stack Steven vừa chọn hướng

Steven nói "Dùng bản giảm nhẹ đi" (23/12/2026). Stack đã báo trong chat:

- Illustrious/NoobAI FP16 + Lightning/DMD2 4 bước + character LoRA + ControlNet-LLLite pose/depth, bỏ IP-Adapter.
- Sinh frame 960×544, batch 4, model resident, cache prompt/pose; Qwen-Image chỉ sửa ảnh khóa/frame hero.
- Ước lượng đã báo, **chưa đo**: đĩa 7–8GB, peak VRAM batch 4 khoảng 10–13GB, RTX 3090 hiệu dụng 0,6–1,0 giây/frame, Kaggle T4 1,5–2,5 giây/frame.
- ControlNet-LLLite của kohya-ss là adapter nhẹ cho SDXL, bản anime pose/depth chỉ khoảng 11–46MB mỗi bản, nhưng tác giả ghi rõ vẫn là bản thử nghiệm; sức khóa pose yếu hơn ControlNet đầy đủ là rủi ro phải đo, không mặc định bằng nhau. Nguồn: https://raw.githubusercontent.com/bmaltais/kohya_ss/master/docs/train_lllite_README.md và https://vladmandic.github.io/sdnext-docs/Control-Technical/

## Điểm yếu nhất mới lộ ra: keeper dự đoán không khớp trần cũ

Dự đoán chất lượng vừa báo trong chat: keeper thoại 85–92%, keeper hành động 60–80%. Đặt cạnh phân bổ hiện tại (thoại 4.800 frame thật/ngày, hành động ảnh ghép 5.964 frame thật/ngày, tổng 10.764), số frame phải sinh gross để đủ keeper là:

| Kịch bản keeper | Thoại | Hành động | Frame gross/ngày | So trần cũ 12.276 |
|---|---:|---:|---:|---:|
| Bi quan | 85% | 60% | khoảng 15.587 | vượt 27% |
| Giữa | 88,5% | 70% | khoảng 13.944 | vượt 13,6% |
| Lạc quan | 92% | 80% | khoảng 12.672 | vượt 3,2% |

Tức là ngay cả kịch bản lạc quan cũng vượt trần Kaggle + Salad đã tính trước đó. Con số "keeper toàn hệ ≥88%" trong cổng test cũ che mất sự thật là keeper hành động dự đoán thấp hơn nhiều; phải đo keeper tách thoại/hành động, không đo một số chung.

## Bản giảm nhẹ cứu được bao nhiêu

Nếu tốc độ ước lượng của bản giảm nhẹ đúng, trần gross/ngày đổi thành (Kaggle 30 giờ/tuần; Salad RTX 3090 bằng 100k khoảng 42,3 giờ/tháng):

| Tốc độ giả định | Kaggle T4 | Salad 3090 | Trần gross/ngày |
|---|---:|---:|---:|
| Chậm (T4 2,5s, 3090 1,0s) | khoảng 6.171 | khoảng 5.076 | khoảng 11.247 |
| Giữa (T4 2,0s, 3090 0,8s) | khoảng 7.714 | khoảng 6.345 | khoảng 14.059 |
| Nhanh (T4 1,5s, 3090 0,6s) | khoảng 10.286 | khoảng 8.460 | khoảng 18.746 |

Đối chiếu nhu cầu gross ở kịch bản giữa 13.944: trần giữa 14.059 chỉ dư khoảng 115 frame/ngày, tức biên dưới 1% — chưa trừ nạp model, trích pose, queue, QC, train LoRA. Nói thẳng: **phân bổ hiện tại chỉ vừa nếu cả tốc độ lẫn keeper đều đạt mức giữa trở lên, và vẫn không có biên sản xuất.**

## Phân bổ sửa để có biên thật, vẫn đủ 60 phút và 20 phút hành động

Giảm hình thật/giây, giữ nguyên thời lượng và đầu ra 18fps bằng giữ hình, lớp miệng/mắt/tóc, impact frame và RIFE:

| Phần | Thời lượng/ngày | Hình thật/giây | Frame thật/ngày |
|---|---:|---:|---:|
| Hành động hero pi-H3 preset đẹp | 3,4 phút | — | — |
| Hành động nhanh ảnh ghép | 6,6 phút | 7,5 | 2.970 |
| Hành động trung bình ảnh ghép/rig | 10 phút | 3 | 1.800 |
| Thoại/tĩnh | 40 phút | 1,5 | 3.600 |
| **Tổng** | **60 phút** |  | **8.370** |

Frame gross cần sinh theo cùng ba kịch bản keeper: bi quan khoảng 12.185, giữa khoảng 10.882, lạc quan khoảng 9.876. Cả ba đều nằm dưới trần giữa 14.059; kịch bản giữa dư khoảng 29% cho nạp model/QC/queue. Đánh đổi phải nói rõ: hành động nhanh 7,5 hình thật/giây và trung bình 3 hình/giây sẽ giật/nhảy pose hơn phân bổ cũ nếu RIFE và impact frame làm không tốt — đây là thứ cổng test phải chấm, không tự coi là miễn phí.

## Cổng test 60 giây cập nhật theo bản giảm nhẹ

Giữ lát cắt 20 giây hành động + 40 giây thoại, nhưng đo theo phân bổ sửa: khoảng 140 frame thật (7,5 giây hành động nhanh rút gọn tỉ lệ, 10 giây trung bình, 40 giây thoại, hero pi-H3 3,4 giây). Ngưỡng đậu sửa lại:

1. Keeper tách riêng: thoại ≥85%, hành động ≥65% ở chất lượng chấp nhận được; dưới mức đó phân bổ sửa cũng vỡ ở trần giữa.
2. Tốc độ đo thật gồm LLLite + LoRA + trích pose: T4 ≤2,0 giây/frame và 3090 ≤0,8 giây/frame hiệu dụng batch 4, hoặc tổng trần gross đo được ≥12.200 frame/ngày.
3. Điểm yếu nhất 10 checkpoint: hành động nhanh ≥6,5/10, thoại/cận tĩnh ≥7,5/10; riêng mục vũ khí và lỗi lạ không dưới 6/10 vì đó là chỗ dự đoán yếu nhất.
4. Báo fps, seed, độ phân giải, thời gian render; ghi LOG.md từng bước và lỗi.

Chưa render, chưa thuê GPU, chưa đăng ký gì. Cần Steven chốt: dùng phân bổ sửa làm chuẩn test, hay giữ phân bổ cũ và chấp nhận biên dưới 1%.
