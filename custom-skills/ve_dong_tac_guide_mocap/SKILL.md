---
name: ve_dong_tac_guide_mocap
description: Vẽ động tác nhân vật anime 24 tranh liền mạch bằng guide mocap của Steven, sơn nhân vật theo sheet 6 tư thế, giao clip 18fps + slowmo đánh số. Dùng khi Steven yêu cầu tạo thêm động tác, vẽ frame ready cho video, hoặc sửa giật/đứt chuyển động.
---

# Vẽ động tác trên guide mocap

Chốt qua thực nghiệm 2026-12-31 với Bạch Vân (chem-c, chem-dash, đi bộ).
Nguyên tắc gốc: **chuyển động có trước, vẽ sau**. Model ảnh chỉ sơn bề mặt
lên silhouette đã khóa; không để model tự đoán pose/spacing/vị trí.

## Vì sao cách cũ giật (số đo thật)

- Một ảnh 24 tranh tự do: tâm thân nhảy 95–113px ở biên hàng, IoU tranh kề
  thấp nhất 0,16. Layout guide ô trống + marks chỉ khóa danh tính/tay chân,
  không khóa cung chuyển động.
- Vẽ từng frame maxres 2048 riêng: model phóng mỗi pose theo chiều cao
  riêng (frame nhỏ còn 49% khung), IoU tụt 0,09–0,21, nhân vật co giãn.
- Guide mocap + sheet 6 tư thế: IoU đi bộ 0,55–0,89, chem-dash vẽ lại
  0,28–0,92, không còn chỗ đứt dưới 0,25 sau neo tâm.

## Quy trình chuẩn

1. **Chọn clip trong bộ motion của Steven trước** (`mocap.zip`, UAL CC0,
   skill `steven_motion_set`). Không tự chế motion khi bộ của anh đã có.
2. **Render guide mannequin** 24 frame bằng SpriteCast
   (`creature.py mannequin <spec>.json`, cần playwright + scipy).
   Góc nghiêng 45°, tay đỏ cầm kiếm, tay xanh trống, chân vàng/xanh lá,
   que magenta là kiếm. Bước này lâu nhất (nhiều phút cho nhiều action),
   chạy nền và báo trạng thái, không để Steven chờ mù.
3. **Ghép guide thành 4 sheet 3200×1408, mỗi sheet 6 tư thế**
   (Steven chốt 2026-12-31, khổ như `bvd-namnghieng-c.webp`):
   - Pose hẹp (đi, đứng): 6 hình một hàng ngang, nhân vật cao ~850px.
   - Pose rộng (lao, chém): lưới 3 cột × 2 hàng, nhân vật cao ~640px,
     tránh ô hẹp làm nhân vật nhỏ.
   - Crop chung một khung cho cả 24 frame từ union bbox; không crop riêng
     từng frame.
4. **Vẽ 4 sheet song song** — đẩy sang side chat vẽ khi Steven yêu cầu,
   hoặc luồng song song tương đương. Prompt khóa cứng:
   đúng 6 hình toàn thân, mỗi hình trọn ô, giữ nguyên pose/vị trí/kích
   thước/hướng/góc tay chân mannequin; tay đỏ cầm kiếm thép mảnh đúng que
   magenta, tay xanh trống; không màu mannequin, không chép bố cục ảnh
   mẫu (mẫu chỉ lấy trang phục), nền xanh phẳng, không bóng/sàn/chữ/hiệu
   ứng, tỉ lệ 6 hình đều tuyệt đối, chi tiết sắc nét theo mẫu nhân vật.
   Quá tải dịch vụ ảnh thì gom sheet thiếu vẽ lại, không bỏ động tác.
5. **Hậu kỳ giữ khung gốc**: cắt ô đều đúng tọa độ sheet, key xanh theo
   màu nền đo thật, alpha mềm ở biên. Cấm fit-to-cell/cắt sát từng hình
   rồi kéo bằng chiều cao (phá tỉ lệ, đã đo hỏng). Cấm extract của
   sprite-gen cho phim vì thu pose rộng 520→277px.
6. **Đo IoU tranh kề + tâm thân**. Mục tiêu: không chỗ đứt dưới 0,25,
   tâm không nhảy ngược hướng chuyển động. IoU trên 0,9 mọi tranh là
   không thể với pose đổi thật (0,9 = gần trùng khít; đoạn đóng băng mới
   đạt 0,92) — không hứa, không ép bằng warp/rig cứng.
   Đoạn giật cục bộ: neo tâm thân, làm mượt quỹ đạo cửa sổ 5, chặn dịch
   ±40px, chỉ áp đoạn lỗi.
7. **Giao clip**: bản thường 18fps (mỗi tranh 1 frame, phim sản lượng)
   + bản slowmo đánh số tranh (mỗi tranh giữ 12 frame ở 60fps) để Steven
   soi. Video 1920×1080. Zip 24 frame WEBP q95 alpha dưới 6MB.
   Luôn báo fps, seed (thường không seed), độ phân giải, thời gian gồm
   sinh ảnh. Ghi LOG.md + VERSIONS.md, clip tên `vNN_mota`.

## Vẽ nét nhưng nhanh nhất (so sánh đo thật 2026-12-31)

| Cách | Thời gian | Chiều cao nhân vật | Tỉ lệ/đăng ký |
|---|---|---|---|
| Sheet 6 tư thế 3200×1408, 4 ảnh song song | ~13–30 giây/sheet | 640–850px | đều trong sheet, IoU tốt nhất |
| Sheet 4 tư thế 2048×512 | ~20–30 giây/sheet | ~380px | đều nhưng nhỏ, mặt/thêu giản lược |
| Từng frame 1024×1024 | ~20–60 giây/frame | ~750px | trôi nhẹ |
| Từng frame 2048×2048 | ~30–60 giây/frame, 24 lượt | ~1975px nguồn | trôi scale nặng, phải chuẩn hóa |

Kết luận: **sheet 6 tư thế là điểm ngọt tốc độ/nét/đăng ký** cho sản
lượng. Nhân vật 640–850px trong sheet, đặt vào khung 1920×1080 cao
khoảng 1080px là phóng 1,3–1,7 lần, nét chấp nhận được cho toàn cảnh.
Chỉ khi cần cận cảnh/hero mới vẽ lại từng frame 2048 từ frame sheet đã
duyệt pose, và bắt buộc chuẩn hóa scale theo frame nguồn + neo đáy/tâm.
Không vẽ maxres thẳng từ guide khi chưa duyệt pose ở sheet.

Mẹo giữ nét trong sheet: nhân vật chiếm tối đa ô, chi tiết mẫu rõ
(thêu, khóa đai, giáp), cel-shading hai bậc, viền nâu mảnh; mặt profile/
cúi ít chi tiết là giới hạn guide, không sửa bằng vẽ lại mù.

## Lỗi đã gặp, không lặp lại

- Ảnh mẫu turnaround bị chép thành hai hình trước–sau: prompt phải ghi
  một hình duy nhất mỗi ô, mẫu chỉ lấy trang phục.
- Kiếm ngược hướng que magenta ở frame đầu, mũi kiếm sát mép ô: kiểm
  mắt từng sheet trước hậu kỳ, lỗi nặng vẽ lại sheet đó.
- Mark cyan/blue xung đột phông xanh khi key: guide dùng tay đỏ/xanh
  dương + que magenta, key theo màu nền đo thật.
- Bốt gót nhẹ, panel hông mềm hơn mẫu rigid: lỗi nhẹ lặp lại, ghi nhận
  khi giao, không vẽ lại cả sheet vì lỗi này.

## Chuẩn xuất 720p (Steven chốt 2026-12-31)

Xuất **1280×720 là đủ**. Nhân vật trong sheet cao 640–850px đặt vào
khung 720p gần như 1:1, không phóng, nét giữ nguyên. Không cần lượt
maxres 2048 cho sản lượng; maxres chỉ khi Steven yêu cầu riêng.

## Tối ưu 1 phút (đo 2026-12-31, chạy + đứng thủ)

- Vẽ thẳng 4 ảnh song song trong một chat, không qua luồng con: 23 giây
  cho cả 4 sheet (luồng con cộng ~25 giây khởi tạo/QC/báo cáo).
- Hậu kỳ nhanh: key song song 4 sheet, pipe frame thẳng vào ffmpeg
  preset ultrafast, WEBP q95 song song: 6,5 giây (bản cũ 22,4 giây).
  Đổi lại file clip to hơn khoảng 3 lần.
- Ngân sách điển hình: vẽ 23 + hậu kỳ 7 + kiểm contact/giao 5
  = ~35 giây. Vẽ lại 1 sheet vẫn dưới 60 giây.
- Prompt khóa cứng ngay lượt đầu, thiếu là vẽ lại ăn hết ngân sách:
  tay xanh trống xa kiếm không chạm chuôi; cấu trúc kiếm theo độ dài
  que magenta — que dài thì lưỡi dài đúng que và dưới nắm chỉ chuôi
  ngắn, que ngắn (kiếm chĩa xuống/về camera) thì lưỡi rút ngắn dọc
  khoảng một cẳng tay, cấm tự chế kiếm dài chéo; khóa scale/vị trí
  đầu-chân đúng mannequin, cấm phóng to hình trong ô.
- Đứng thủ là ca chứng minh: bản đầu vẽ+hậu kỳ 31 giây nhưng kiếm
  lệch độ dài giữa các sheet vì que ngắn mơ hồ, sửa 3 lượt thành
  99 giây. Khóa mô tả kiếm từ đầu là điều kiện của mốc 1 phút.
