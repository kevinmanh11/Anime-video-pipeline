# Pipeline batch 10 phút/ngày — bản chuẩn bị sau A/B FastH3 (2026-12-19)

Dựa trên số đo thật tối 2026-12-19 trên molab fasth3-ab (RTX PRO 6000 96GB),
không dựa trên số hãng công bố.

## Số đo nền

- Setup từ notebook mới: 5 phút 41 giây (tải ~48,9 GB model).
- Render ấm: 60–70 giây/clip 5,875 giây (1344×768, 141 frame, 24fps, kèm audio).
  Hãng công bố 36,5 giây — thực tế chậm gần gấp đôi, kế hoạch dùng 65 giây.
- Đường ảnh khóa i2v thắng: bà lão ~8,4/10 (4/4 seed dùng được),
  Bạch Đằng ~8,5/10 (2/2 dùng được). Đường ref ~7,8/10, vẽ lại nhân vật — chỉ dùng phụ.
- Tỉ lệ take đạt trong mẫu nhỏ này: 6/6 i2v. Chưa đủ mẫu để cam kết cho 100 shot,
  ngân sách dưới đây vẫn chừa retake.

## Bài toán 10 phút

- 600 giây / 5,875 giây mỗi shot ≈ 102 shot.
- Render 1 lượt: 102 × 65 giây ≈ 1 giờ 50 phút.
- Ngân sách retake 1,3 lượt trung bình: ≈ 2 giờ 24 phút GPU.
- Kể cả retake gấp đôi: ≈ 3 giờ 40 phút — vẫn trong một buổi molab.
- Nút thắt thật: 102 ảnh khóa nhất quán + kịch bản 102 nhịp + QC chọn take.
  GPU không còn là nút thắt.

## Quy trình batch đề xuất

1. **Kịch bản theo nhịp**: chia phim thành shot 5,875 giây, mỗi shot 3–4 nhịp rõ,
   prompt theo format H3 (shot/timestamp, soundscape, music).
2. **Ảnh khóa**: 1 ảnh đầu cho mỗi shot, sinh hàng loạt từ character sheet;
   frame cuối shot trước làm tham chiếu cho ảnh khóa shot sau để giữ liên tục.
   Steven duyệt ảnh khóa theo lô (contact sheet), không duyệt từng ảnh.
3. **Render hàng đợi**: script setup_fasth3_molab.py mở rộng nhận danh sách shot
   (ảnh + prompt + seed), chạy tuần tự, ghi LOG từng shot, tự bỏ qua shot đã xong
   nếu rớt phiên (resume theo file output).
4. **QC tự động**: trích contact sheet 3fps mỗi clip, chấm hình/nhất quán/
   biên đạo/trọng lượng/camera; dưới ngưỡng tự xếp hàng retake seed mới,
   tối đa 3 lần/shot rồi mới báo Steven.
5. **Dựng**: ghép shot theo thứ tự, giữ audio gốc H3, chuẩn hoá loudness,
   phụ đề nếu cần, xuất bản 10 phút + contact sheet toàn phim để Steven duyệt cuối.

## Rủi ro chưa chứng minh

- Nhất quán nhân vật qua 102 shot (mẫu mới 2 cảnh rời).
- Shot dài hơn (10–15 giây) giảm nửa số ảnh khóa nhưng chưa test độ trôi —
  đây là nội dung của lựa chọn "test cảnh khó" nếu Steven chọn hướng đó.
- Phiên molab chạy hàng đợi 2–4 giờ ổn định + resume khi rớt: script phải
  kiểm tra bằng một đợt chạy dài thật, chưa hứa trước.
- Cảnh đông người/đối thoại tiếng Việt chưa test.

## Quyết định cần Steven chốt

- Dựng pipeline batch luôn (bước đầu: mở rộng script render hàng đợi + QC,
  chạy thử 10 shot liên tục một cảnh để đo nhất quán và resume), hoặc
- Test thêm cảnh khó trước (shot 10–15 giây, cảnh đông, đối thoại).

## Cập nhật số đo pi-H3 NVFP4 (2026-12-20)

Số đo thật warm trên RTX PRO 6000, 1344×768, 4-step:

- Clip 5,875 giây: **28,1 giây/clip**, tự chấm ~8,2/10.
- Clip 10,125 giây: **48,1 giây/clip** (diffusion ~35,9 giây, còn lại ~12,2 giây
  VAE decode/audio/encode).
- Quy đổi 10 phút phim: 60 shot 10,125 giây × 48,1 ≈ **48,1 phút render một lượt**;
  103 shot 5,875 giây × 28,1 ≈ 48,2 phút. Hai độ dài shot tốn GPU như nhau.
  Ngân sách retake ×1,3 ≈ 62–63 phút. So với kế hoạch FastH3 cũ (1 giờ 50 một lượt),
  render không còn là nút thắt; nút thắt là ảnh khóa + QC.
- Shot 10 giây giảm ảnh khóa từ 103 xuống 60, nhưng prompt phải viết riêng cho
  10 giây (prompt 6 giây kéo giãn gây đứng chờ ở cuối) và độ trôi nhân vật qua
  nhiều shot liên tục chưa được chứng minh.
- Bản 2-step Spark 1344×768: 25 giây/clip 5,875 giây, ~8,0/10, còn vệt ngang cận
  cảnh. Chỉ nhanh hơn NVFP4 4-step ~11%, tiết kiệm ~5,3 phút cho cả 10 phút phim;
  chỉ cần tỉ lệ retake tăng thêm >12,4% là mất hết lợi thế. Kết luận: 2-step chỉ
  hợp preview/QC nhanh, không dùng final. Chuẩn final hiện tại: **NVFP4 4-step**
  khi giữ phiên warm chạy batch; Spark INT8 4-step (30 giây, ~8,3/10) là phương án
  dự phòng đơn giản hơn khi phải cài lại.

## Cập nhật Kijai+Spark và tầng nháp 1:1 (2026-12-20 11:28)

Số đo thật warm trên RTX PRO 6000, cùng cảnh bà lão seed 31:

- **Kijai LoRA 2-step + Spark** (strength 0,87, bỏ DWD, keep 20), clip
  10,125 giây 1344×768: **40,1 giây** theo đồng hồ script, **45,49 giây**
  theo ComfyUI executed — lệch chưa giải thích được, ngân sách nên lấy số
  bảo thủ 45,5 giây. Vệt ngang cận cảnh hết hẳn (vệt là do DWD, không phải
  Spark), tự chấm ~8,0/10. So với NVFP4 4-step 48,1 giây ~8,2/10: chỉ nhanh
  hơn ~5% theo số bảo thủ, chất lượng thấp hơn. Đây là điểm cân bằng
  nhanh-sạch của 2-step, chưa thay được final NVFP4.
- **Nháp 512×288** 2-step DWD+Spark, clip 20,04 giây: warm 17,41 giây
  executed / ~20 giây script, tỉ lệ **0,87–1,0:1** — đạt mốc 1 giây render
  cho 1 giây video, nhưng mờ, gậy biến mất vài khung; chỉ duyệt nhịp/bố cục.
- **Nháp 640×360** cùng cấu hình: tỉ lệ **1,39:1**, rõ hơn đáng kể.

Quy đổi và điểm hòa vốn của tầng nháp (tính từ số đo trên, chưa đo batch):

- Nháp cả 10 phút phim: 512×288 tốn 8,7–10 phút, 640×360 tốn ~13,9 phút.
  Nháp cả tập 30 phút: 26–30 phút (512) hoặc ~41,7 phút (640).
- Nháp chỉ tiết kiệm GPU nếu tỉ lệ shot bị loại ở vòng nháp đủ cao: hòa vốn
  khi loại >~18% shot (512) hoặc >~29% shot (640), vì shot đạt vẫn phải
  render final NVFP4 ~48,1 phút/10 phút. Loại 30% shot: tổng nháp+final
  ~42,4 phút (512) hoặc ~47,6 phút (640) cho 10 phút phim. Loại 0% thì
  nháp chỉ cộng thêm thời gian.
- Giới hạn thật của nháp: độ phân giải thấp không dự đoán được lỗi cận cảnh
  của final (vệt ngang, kiếm ngắn lại), nên nháp lọc nhịp/bố cục, không thay
  QC final. Giá trị chính là duyệt nhịp cả tập trước khi đốt GPU final, và
  càng đáng khi tỉ lệ shot hỏng dự kiến cao (cảnh mới, prompt chưa chuẩn).
