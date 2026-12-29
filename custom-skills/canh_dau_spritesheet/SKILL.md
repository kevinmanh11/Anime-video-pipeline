# Skill: Cảnh chạy + đấu kiếm spritesheet phông xanh (Steven chốt 2026-12-29)

Kết quả chuẩn: `~/workspace/canh_dau_spritesheet_20261229/clips/v36_nhip_3_nghi_4_nghi_cuoi_slowmo_960x540_60fps.mp4`
960×540, 60fps, 13,85 giây, có tiếng, không seed. LOG/VERSIONS trong thư mục project.

## 1. Nguyên tắc chung
- KHÔNG vẽ người+nền từng khung (nền trôi). Vẽ nhân vật trên phông xanh chroma `#00b140`, cắt ghép vào nền khóa bằng code.
- Cảnh kiếm chạm: BẮT BUỘC vẽ hai người chung một tư thế trong cùng ô (kiếm chạm thật, tia lửa đúng điểm chạm). Chạy/vung riêng thì khóa góc là đủ.
- Hai người KHÔNG làm cùng một động tác: đòn đối chiêu khác nhau (nam bổ chéo–nữ hất lên, nam đâm–nữ chém ngang gạt, nam chém ngang–nữ nhảy bổ, nam hất lên–nữ xoay, nam xoay–nữ đâm, nam nhảy bổ–nữ quét thấp...).
- Khóa cứng kích thước nhân vật kiểu SpriteCast: chuẩn hóa theo chiều cao nhân vật cố định (đấu: cặp cao 310px ở 960×540, neo chân x=480, y=508), không co giãn theo khung cặp/kiếm.
- Vị trí liền mạch giữa các sheet: đăng ký vị trí (căn sheet sau theo sheet trước bằng IoU mặt nạ alpha), ranh giới sheet từng nhảy 40–80px nếu không đăng ký.
- Ít nhưng chất: ít tư thế tốt, nhịp rõ, hơn nhiều tư thế nhanh không nhịp.

## 2. Tạo ảnh song song
- Trần cứng: tối đa 4 ảnh/lượt/chat. Tách nhiều chat mới chạy đồng thời, mỗi chat 1 sheet (hoặc 4 ảnh).
- Chat ủy nhiệm đã tạo đủ 4 ảnh thì bị chặn trần: mỗi đợt cần chat MỚI, không dùng lại chat cũ.
- Số đo 2026-12-29: 4 ảnh song song 1 chat xong 11,34–12,84s (2,83–3,21s/ảnh); 4 chat×4 ảnh = 16 ảnh trong 24,80s từ phát lệnh (1,55s/ảnh); 10 chat×4 = 40 ảnh trong 32,08s (0,80s/ảnh). Ảnh đơn lẻ vẫn ~10–13s, tốc độ đến từ song song. Quota bền nhiều đợt liên tiếp chưa chứng minh.
- Mỗi sheet: 1152×640, lưới 2×2 = 4 khung, đọc trái→phải hàng trên rồi hàng dưới, phông xanh thuần, không cảnh/bóng/chữ, toàn thân, lề xanh quanh người, mỗi người đúng 1 kiếm.
- Luôn kèm ảnh tham chiếu nhân vật/góc (ảnh khóa va chạm chuẩn) trong prompt để giữ trang phục và góc.
- Sheet xong: làm ảnh QC montage có nhãn, tự xem full-size, nhận diện sheet theo nội dung thật (không theo thứ tự phát lệnh), loại sheet lỗi (2 kiếm, sai góc) vẽ lại riêng.

## 3. Góc quay
### Cảnh chạy: góc chéo chiều sâu, KHÓA CỨNG (Steven đặt tay, giữ nguyên)
- Máy thấp, gần, chéo chiều sâu. Nam tiền cảnh dưới-trái, to, quay lưng ba phần tư, chạy chéo lên-phải vào sâu, nhỏ dần. Nữ hậu cảnh trên-phải, nhỏ, mặt ba phần tư, chạy chéo xuống-trái về phía máy, to dần. Không chính diện, không nghiêng ngang sân khấu.
- Xa thu nhỏ, gần phóng to (phối cảnh thật).
- Tọa độ chân + chiều cao Steven đặt bằng tool trên ảnh nền 1152×640 (GIỮ NGUYÊN khi đổi nhân vật/cảnh):
  - Nữ 1: (786, 292, cao 92) → Nữ 2: (713, 358, cao 126)
  - Nam 3: (461, 584, cao 274) → Nam 4: (631, 423, cao 144)
- Tool đặt vị trí: nền + ảnh người kéo bằng chuột, zoom CHỈ bằng slider (không bánh xe), neo chân, xuất JSON tọa độ/chiều cao trên 1152×640.
- Nền chạy: cảnh trống cùng góc chéo, không người, mặt đất rõ để chân chạm đất, bóng tiếp xúc vẽ bằng code.

### Cảnh đấu: cắt cảnh, xoay máy chính diện
- Sau chạy cắt hẳn sang đấu. Nền phải xoay sang chính diện cùng địa điểm (công trình giữa nền đối diện máy, sân phẳng nửa dưới, trống giữa sân).
- Hai người đứng giữa sân, nam trái mặt phải, nữ phải mặt trái, chính diện sân khấu.

## 4. Động tác chạy
- Chu kỳ chân theo bộ motion của Steven `Jog_Fwd_Loop` (UAL CC0 trong `~/workspace/user/files/mocap.zip`), 10 pha: chạm gót → hạ trọng tâm → qua người/gối nâng cao → bay → THU CHÂN dưới hông → lặp chân đối diện.
- Vạt áo/váy hất lên để thấy rõ hai chân, gối, giày. Không giấu chân trong váy.
- Kiếm khóa cứng khi chạy: tay phải cầm kiếm ngang hông, khuỷu hơi cong cố định, lưỡi chỉ xuống-sau góc 45° không đổi, tay kiếm KHÔNG vung. Chỉ chân, tay trái, vạt áo, tóc chuyển động. Vị trí kiếm không nhảy sau mỗi bước.
- Mỗi nhân vật 8–12 tư thế (3 sheet × 4), đổi tư thế mỗi 5 frame ở 60fps, vị trí nội suy mượt theo tọa độ đã đặt, giữ khung cuối 1 giây.
- Tốc độ cảnh chạy cuối: nhanh 1,5 lần.

## 5. Nhịp đánh nhau (công thức chốt)
Mỗi đòn 3 khung dùng thật (bỏ khung bật ra/thế thủ thừa giữa đòn):
1. Giơ/lấy đà: 6 frame
2. Vung mạnh có đường kiếm (nam vệt xanh-trắng, nữ vệt hồng-trắng): 3 frame
3. Chạm nhau tia lửa: DỪNG LÂU 54 frame (chỉ dừng lúc chạm), rung nhẹ 6 frame đầu
Chạm xong chuyển thẳng sang đòn vung tiếp theo. Crossfade 3 frame giữa tư thế, cắt cứng vào điểm chạm.
Trước chạm tăng tốc dần; ít khung nhưng chất.

Chia nhịp toàn cảnh (bản chốt v36):
1. Cảnh chạy (1,5x)
2. Nhịp đánh 1: 3 động tác, nghỉ thủ thế 1 giây
3. Nhịp đánh 2 dài hơn: 4 động tác, nghỉ thủ thế 1 giây
4. Nhịp cuối: 2 động tác đối + nữ gạt kiếm ĐẤM trúng ngực nam, đánh trúng SLOWMO NGAY, nam ngã xuống kiếm rời tay chậm, nữ thu kiếm vào bao chậm, giữ cảnh cuối.
Tốc độ đấu: nhanh 1,5 lần so với bản x3 (tức x4,5 bản gốc 54 frame chạm); từ đấm trúng slowmo 0,75x. Nhanh gấp đôi (x6) là quá nhanh.
Tổng 11 động tác: 9 đòn đối chiêu + đấm thắng + ngã/thu kiếm. 14 động tác là dài, bỏ 3 còn 11 vừa.

## 6. Âm thanh
- Tiếng chạy: lá xào xạc + bước chân rất nhẹ, ÂM LƯỢNG NHỎ.
- Tiếng vung kiếm: rõ, mỗi đòn hai lớp vung nam/nữ lệch nhau một nhịp nhỏ.
- Tiếng chạm kiếm: NHỎ thôi.
- Đấm trúng: tiếng trầm mạnh. Ngã: trầm + kiếm rơi leng keng nhỏ. Thu kiếm: xoẹt dài chậm + cách vào bao.
- Âm thanh đặt theo mốc frame thật (gồm crossfade), chỉnh lại mỗi khi đổi tốc độ/nhịp.

## 7. Dựng và bàn giao
- Cắt phông xanh: key màu + despill, lấy thành phần liên thông lớn nhất từng ô (kiếm vượt biên ô thì phân tích toàn sheet, lấy 4 thành phần lớn nhất xếp theo tâm x).
- Ghép nền khóa, bóng tiếp xúc ellipse mờ, rung/flash nhẹ lúc chạm.
- Xuất MP4 960×540 60fps + GIF xem nhanh 480×270 15fps.
- LUÔN báo fps, seed (ảnh Muse không seed), độ phân giải, thời gian dựng. Ghi LOG.md trong lúc làm, clip tên vNN_mota trong clips/, ghi VERSIONS.md.
- Tự xem lại clip full-size tìm lỗi trước khi giao: kiếm chạm thật chưa, vị trí nhảy không, chân trượt không, kích thước khóa chưa.

## 8. Ảnh chuẩn của bản gốc (tham chiếu)
- Nền chéo trống: `imagine_media/...73eb494c...webp`; nền chính diện: `...81219838...webp`; ảnh khóa va chạm góc chuẩn: `...29698cea...webp`.
- Sheet chạy khóa kiếm: nam 032b9a0e/afa6d00d/487390bc, nữ 587d8eaf/3ed2854b/db265b81.
- Sheet đòn đối: b14af776, 3afced8b, 5ded1531, b17eea39, d239cb39, 4b68aef3, e07d11ca, e20d5f3e, f522265d; đấm 85d35753; ngã/thu kiếm 0a93d96c; thế thủ 87db1b20.
- QC montage trong project: chay_khoa_kiem_qc.jpg, muoi_bon_dong_tac_qc.jpg, khoa_goc_qc.jpg.

## 9. Kiểm chứng nhân vật/cảnh khác (2026-12-29)
- Làm lại toàn bộ với nam đen-đỏ/nữ trắng-ngọc, phố đèn lồng hoàng hôn: `~/workspace/canh_dau_kiem_chung_20261229/clips/v02_kiem_chung_skill_pho_den_long_960x540_60fps.mp4` 960x540 60fps 14,03s, tổng 7/10 (yếu nhất vũ khí/lỗi lạ).
- Ổn: ảnh khóa tham chiếu giữ trang phục đồng nhất 18/18 sheet; 9 chat song song x 2 sheet xong ~3 phút; ô chạm tia lửa đúng điểm; nhịp 3-nghỉ-4-nghỉ-cuối slowmo và âm thanh theo mốc chạy thẳng từ công thức.
- Phải sửa/bổ sung vào quy trình: (1) GIỮ tọa độ chân khóa thì prompt nền chéo BẮT BUỘC mô tả mặt đất đi qua 4 điểm chân (phố/sân dốc leo lên phía trên-phải, mép đất xa ở khoảng giữa chiều cao khung) — nền phẳng thường làm nhân vật hậu cảnh bay trên mái; QC nền bằng cách chấm 4 điểm chân lên ảnh trước khi tạo sheet. (2) Kiếm khóa hông khi chạy model vẫn dao động góc nhẹ dù prompt ghi identical — cần QC riêng sheet chạy, sai rõ thì vẽ lại sheet đó. (3) Váy dài vẫn che chân một phần dù ghi lifted — ghi rõ trousers and shoes fully visible below hem.
