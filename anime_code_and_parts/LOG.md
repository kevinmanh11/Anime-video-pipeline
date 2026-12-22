# LOG — Video anime chiến đấu trời tuyết (rigging character bằng code)

> Quy tắc của Steven (2026-12-17): **LUÔN LUÔN ghi chi tiết từng bước tạo và lỗi gặp phải vào file LOG.md.**
> File này ghi lại toàn bộ quá trình tạo project `anime_fight_rig`, gồm cả lỗi, nguyên nhân, cách sửa và kết quả kiểm tra.

## 1. Yêu cầu gốc
- Tạo 1 video 2 người dạng anime chiến đấu trên nền trời tuyết.
- Dạng rigging character, nhưng nhân vật tạo ra từ ảnh, chỉ code để rig (không dùng AI video).
- Nhiều động tác phức tạp, nhiều góc quay gần/xa.
- Bối cảnh giữ nguyên, nhìn theo góc 2.5D.
- Kế thừa gu từ các video trước của Steven: 720×1280, 60fps, mượt, không giật cục, không nhấp nháy.

## 2. Kế hoạch kỹ thuật đã chọn
1. Tạo ảnh nền trời tuyết (1 ảnh duy nhất, giữ nguyên suốt video).
2. Tạo 2 ảnh nhân vật dạng **parts sheet 3×3 trên nền xanh chroma** (mỗi ô 1 bộ phận: đầu, thân, bắp tay, cẳng tay, đùi, cẳng chân, khăn, vũ khí, tà áo) để cắt ra rig.
3. Code rig FK (forward kinematics) bằng Python + PIL: mỗi bộ phận xoay quanh pivot khớp, keyframe tư thế theo thời gian, nội suy easing từng khung hình ở 60fps.
4. Camera 2.5D: cùng 1 ảnh nền, crop/zoom/pan theo parallax (nền zoom ít hơn nhân vật, tuyết foreground trôi nhanh hơn) để tạo góc gần/xa mà bối cảnh không đổi.
5. Hiệu ứng code: vệt chém, tia lửa va chạm, vòng xung kích, aura nạp năng lượng, đạn băng/lửa, afterimage khi dash/teleport, tuyết 3 lớp độ sâu, rung camera, flash va chạm, bóng đổ trên băng.
6. Âm thanh synth bằng numpy: trống 150bpm + bass + tiếng vung kiếm + tiếng va chạm, mux AAC vào MP4.
7. Encode H.264 CRF16, GOP rất dài (`-g 10000 -keyint_min 10000 -sc_threshold 0`) để tránh chớp hình do I-frame định kỳ (bài học từ video mèo trèo cây cau).

## 3. Các bước thực hiện chi tiết

### Bước 1 — Kiểm tra môi trường
- Tạo thư mục `workspace/anime_fight_rig/assets`, `workspace/anime_fight_rig/preview`.
- Kiểm tra: ffmpeg 8.1.2, Pillow 10.2.0, numpy 1.26.4 — đều sẵn sàng.

### Bước 2 — Tạo 3 ảnh gốc (song song)
- Ảnh nền: trời tuyết anime dọc 9:16, núi tuyết, hồ băng, thông hai bên, khoảng trời trống ở giữa cho nhân vật đánh nhau → `assets/media-generation-vertical-anime-background-art-0-...webp` (1152×2048).
- Nhân vật A (nữ kiếm sĩ băng, tóc bạc-xanh, nhìn sang phải): parts sheet 3×3 nền xanh #00FF00 → `assets/media-generation-anime-2d-rigging-character-par-0-b526debb-...webp` (1600×1600).
- Nhân vật B (nam đấu sĩ lửa đen/đỏ, tóc dựng, nhìn sang trái): parts sheet 3×3 tương tự → `assets/...-2f196921-...webp` (1600×1600).
- Đã mở xem cả 3 ảnh: nền đẹp, 2 parts sheet đúng lưới 3×3, từng bộ phận tách rời rõ ràng → dùng được, không cần tạo lại.

### Bước 3 — Viết code rig `rig_fight.py` (bản đầu)
- Chroma-key: alpha tính theo độ vượt trội của kênh xanh, khử ám xanh (despill) ở viền.
- Cắt sheet thành 9 part theo lưới 3×3, trim theo bounding box alpha.
- Rig FK: góc khớp đo từ hướng thẳng xuống, dương = về phía trước mặt; các khớp vai/khuỷu/cổ tay, hông/gối/cổ chân, cổ, vũ khí; chi xa (far limb) dùng cùng part nhưng làm tối 0.68 để tạo chiều sâu 2.5D; lật gương (mirror) toàn bộ part khi nhân vật đổi phía.
- Keyframe biên đạo 12 giây cho cả 2 nhân vật (mỗi nhân vật ~30 keyframe) + keyframe camera riêng.
- Timeline trận đấu:
  - 0.0–0.85s: hai nhân vật lao vào từ hai phía, đáp xuống mặt băng, vào thế thủ (góc rộng).
  - 0.85–1.35s: đối mặt, camera đẩy gần dần, A giơ kiếm.
  - 1.35–2.3s: A dash chém bổ dọc → B đỡ bằng dao găm (va chạm, tia lửa); A chém ngang → B cúi né.
  - 2.3–2.95s: A lộn vòng chém, B lộn ngược né đòn, cả hai đáp xuống.
  - 2.95–4.2s: B phản công dash đấm → A đỡ kiếm; B đấm bồi; A quét chân thấp → B nhảy qua.
  - 4.2–5.7s: đánh trên không: đá cao, chém dao, lộn qua đầu nhau, **đổi phía** (A sang phải, B sang trái, rig tự lật gương).
  - 5.7–7.3s: nạp aura băng/lửa, A phóng sóng băng, B phóng chưởng lửa, hai luồng va nhau nổ ở giữa.
  - 7.3–9.2s: dịch chuyển tức thời (afterimage) đổi vị trí 3 lần, đỡ đòn cận cảnh, camera zoom gần nhất.
  - 9.2–10.4s: nạp đòn cuối, camera lia cận cảnh từng người rồi kéo ra.
  - 10.4–12.0s: lao vào va chạm cuối (flash + xung kích lớn), cả hai bị hất văng, đáp xuống, về thế thủ, camera kéo rộng, tuyết rơi yên lại.
- Camera: 22 keyframe (tâm + zoom 0.92→1.55), nền parallax hệ số 0.42, rung khi va chạm.
- Âm thanh: synth trống/bass 150bpm, whoosh theo 8 vệt chém, impact theo 20 điểm va chạm.

### Bước 4 — Chạy preview lần 1 → LỖI #1
- Lỗi: `KeyError: 'upperarm_far'` khi vẽ chi xa.
- Nguyên nhân: hàm lấy part tra bảng kích thước theo tên `upperarm_far` nhưng bảng chỉ có `upperarm`.
- Cách sửa: bỏ hậu tố `_far` khi tra kích thước.
- Chạy lại preview: 10 frame mẫu (0.85, 1.60, 2.55, 3.47, 4.95, 6.45, 7.28, 8.35, 10.40, 11.60s) + contact sheet, mất 14.2s (~1.4s/frame → dự kiến render 720 frame quá lâu, ghi nhận để tối ưu sau).

### Bước 5 — Xem contact sheet lần 1 → LỖI #2 (nhiều vấn đề hình ảnh)
Quan sát: nhân vật trông rời rạc, chi bị tách, khăn/áo của B ngược hướng, đầu quá to, chân không chạm đất, flash cuối quá trắng, close-up cắt mất người.
Phân tích & sửa từng mục:
1. **Khăn + tà áo của B ngược hướng**: B nhìn sang trái nên khăn phải bay về phải; ảnh gốc khăn bay sang trái, đã lật gương ảnh nhưng quên đổi pivot (vẫn để pivot ở đầu phải 0.93) → khăn phủ ngang mặt. Sửa pivot khăn B thành (0.07, 0.55), tà áo B thành (0.14, 0.06).
2. **Tỉ lệ cơ thể**: đầu A cao 235 (tóc quá dài phủ thân) → giảm 198; đầu B 158 → 134; thân tăng 178→192/194; đùi/cẳng chân tăng để chân dài chạm băng; dao găm B 215 quá to → 172; tà áo 215/220 → 165/170; khăn rút ngắn dần về sau (200/195 → 178/172).
3. **Chi quá dày**: thêm hệ số ép chiều ngang theo part (đùi 0.76, bắp tay 0.80, cẳng chân 0.85, thân/đầu 0.94, cẳng tay 0.88).
4. **Hở khớp**: khi vẽ chi, dịch part ngược hướng chi 16–20 đơn vị để chồng lên khớp trước.
5. **Chân không chạm đất**: tăng độ dài đoạn đùi/gối (SEG th 122→132, sh 132→142), scale nhân vật 0.82→0.92, bóng đổ đậm hơn và nhỏ lại (vẽ ellipse nhỏ rồi blur, thay vì blur cả khung hình).
6. **Camera**: nâng tâm camera lên ~25px để nhân vật cao hơn trong khung; giảm zoom cực cận (1.95→1.55 rồi 1.42) tránh cắt người; đưa vị trí teleport/charge về gần tâm hơn.
7. **Hiệu ứng**: flash va chạm giảm hệ số 0.5→0.26; aura giảm alpha 52→34; tuyết giảm kích thước/alpha; vòng xung kích giảm alpha; vệt chém tăng độ đậm/độ dày.
- Chạy lại preview: 12.1s. Hình khá hơn nhưng **vẫn còn hở khớp rõ** (boot tách khỏi đùi, thân bị cụt trên) → cần đào sâu nguyên nhân.

### Bước 6 — Chẩn đoán hở khớp → LỖI #3 (lỗi gốc quan trọng nhất)
- Cắt crop phóng to frame 0.85s: thấy thân B mất phần trên, đùi A mất phần dưới, boot nằm tách hẳn.
- In kích thước part đã cắt + vẽ dải part kiểm tra (`preview/parts_A.png`, `parts_B.png`): part gốc đầy đủ, đúng kích thước.
- **Nguyên nhân gốc**: hàm `draw_part` xoay part trên canvas đệm hình vuông cạnh = đường chéo ảnh. Với part có pivot ở một đầu (thân pivot ở đáy, đùi pivot ở đỉnh), phần ảnh vươn ra khỏi pivot dài hơn nửa canvas đệm → **bị cắt mất khi xoay**. Đây là lý do thân cụt trên, đùi cụt dưới.
- Cách sửa tạm: canvas đệm = 2 × khoảng cách xa nhất từ pivot tới các cạnh ảnh + 6.
- **Lỗi phụ phát hiện cùng lúc**: cắt part theo lưới cứng bị dính mảnh của part hàng xóm lấn ô (tóc A lấn vào ô cẳng tay, mảnh khăn/áo lấn ô vũ khí) làm bounding box phình ra, part bị thu nhỏ/ lệch pivot. Cách sửa: lọc connected-component bằng `scipy.ndimage.label`, giữ component lớn nhất + các chi tiết nhỏ gần part chính (tua kiếm, charm), xóa phần còn lại.
- Kiểm tra phụ: máy không có `cv2` (ModuleNotFoundError) nhưng có `scipy` 1.11.4 → dùng scipy, không cần cài thêm.
- Chạy lại preview: 15.6s. **Nhân vật liền khớp, đúng chất rig anime.** Còn vài lỗi nhỏ: dao B chĩa vào mặt A ở thế thủ, frame lộn vòng 8.35s hơi sát mép, nhân vật charge sát mép trái, vòng xung kích quá tròn đều.

### Bước 7 — Tối ưu tốc độ render → LỖI #4 (chậm)
- Profile 6 frame: 5.08s; `Image.rotate` trên canvas đệm lớn chiếm 3.57s (70%), resize part 0.67s, blur toàn khung 0.59s.
- Tối ưu:
  1. Xoay bằng `rotate(expand=True)` trực tiếp trên ảnh part (nhỏ hơn nhiều) + công thức biến đổi pivot theo ma trận xoay. Đã kiểm chứng công thức bằng cách so với phương pháp cũ ở 3 góc (30°, -70°, 140°): sai khác trung bình chỉ ~0.1/255 → khớp.
  2. Lượng tử hóa scale part theo bước 0.004 để cache resize trúng nhiều frame liên tiếp.
  3. Cache ảnh nền đã crop theo hộp lượng tử hóa 4px, resize BILINEAR thay LANCZOS.
  4. Blur hiệu ứng: thu nhỏ nửa khung → blur → phóng lại; bỏ blur tuyết foreground.
  5. Render song song 4 tiến trình (`multiprocessing.Pool.imap`, giữ đúng thứ tự frame, ghi thẳng vào stdin của ffmpeg).
- Kết quả đo: preview 10 frame còn 8.9s; test song song 48 frame hết 5.7s → ước tính 720 frame khoảng 1.4 phút (chưa tính encode).
- Đồng thời sửa lỗi nhỏ ở Bước 6: giãn khoảng cách thế thủ, hạ tay cầm dao của B, đưa vị trí charge vào trong, giảm zoom close-up teleport.

### Bước 8 — Render chính thức
- Chỉnh cuối thế thủ của B (hạ cẳng tay 74→52, dao 28→8; cuối video tương tự) bằng `sed`, rồi chạy `python3 rig_fight.py render`.
- Render chạy nền sau ~128s chờ; tổng thời gian thực 2 phút 22 giây (user CPU 3m11s nhờ song song), exit code 0, đủ 720/720 frame, không lỗi encode.

### Bước 9 — Kiểm tra đầu ra (verification)
- `ffprobe`: H.264, **720×1280, 60/1 fps, 720 frame, duration 12.000s**, file 21,063,991 byte (~21MB); stream audio AAC đi kèm.
- Trích 3 frame trực tiếp từ file MP4 (frame 30, 360, 690) ghép `preview/verify_from_mp4.png` và mở xem: nhân vật liền khớp, nền trời tuyết giữ nguyên, hiệu ứng/aura/afterimage hiển thị đúng, không vỡ hình.
- SHA-256 của file video: `aef80552f39ac310f2aa9ac28bb2e101a5810aa76e964f6c2f5a3673daef687f`

## 4. Sản phẩm cuối
- Video: `anime_chien_dau_troi_tuyet_rig_60fps.mp4` (720×1280, 60fps, 12s, có nhạc/hiệu ứng âm thanh).
- Code rig: `rig_fight.py` (chạy `python3 rig_fight.py preview` để xem frame mẫu, `python3 rig_fight.py render` để render lại).
- Ảnh gốc: `assets/` (1 nền + 2 parts sheet nhân vật).
- Ảnh kiểm tra: `preview/contact_sheet.png`, `preview/frame_*.png`, `preview/poster.png`, `preview/verify_from_mp4.png`, `preview/parts_A.png`, `preview/parts_B.png`, `preview/crop_stance.png`.
- Âm thanh gốc: `audio.wav`.

## 5. Bài học rút ra (áp dụng cho các video rig sau)
1. Canvas xoay part phải đủ lớn theo khoảng cách từ pivot, hoặc dùng `rotate(expand=True)` + biến đổi pivot (nhanh và đúng).
2. Parts sheet cắt theo lưới cứng luôn phải lọc mảnh lấn ô bằng connected-component.
3. Part lật gương phải lật cả pivot, không chỉ lật ảnh.
4. Luôn render preview contact sheet và mở xem trước khi render full; crop phóng to để chẩn đoán hở khớp.
5. Encode GOP dài + CRF thấp để tránh nhấp nháy; render song song nhiều tiến trình.
6. **Mọi bước và lỗi đều ghi vào LOG.md** (quy tắc của Steven từ 2026-12-17).

---

## 6. Vòng 2 — Phản hồi của Steven (2026-12-17 11:20): "Quá cứng. Tôi cần mượt như anime ấy. Ngoài ra chân đứng ko đc thẳng"

### 6.1 Chẩn đoán nguyên nhân cứng
1. Nội suy keyframe theo từng đoạn bằng smoothstep/snap: vận tốc về 0 ở mọi keyframe → chuyển động khởi động/dừng liên tục, cảm giác robot, không có quán tính/overshoot như anime.
2. Khăn, tà áo, tóc là part cứng xoay nguyên khối, chỉ rung góc nhỏ → thiếu secondary motion (chuyển động phụ trễ pha).
3. Không có hitstop (khựng hình ngắn khi va chạm), không có smear/ghost cho tay/vũ khí khi vung nhanh, camera cũng dừng vận tốc ở mỗi key.
4. Root di chuyển gần như tuyến tính giữa các key, thiếu cung nhảy, thiếu squash/stretch theo vận tốc, thiếu nhún thở/idle.
5. **Chân đứng không thẳng**: thế thủ mặc định đặt đùi 30°/-34°, cẳng chân -14°/16° (thế tấn cong), hip ở y=838; nếu duỗi thẳng chân với hip đó thì bàn chân sẽ lún dưới mặt băng, nên phải nâng hip lên ~790 khi đứng thẳng và tính lại điểm chạm đất.

### 6.2 Kế hoạch sửa vòng 2
1. Thay nội suy đoạn bằng **spline Catmull-Rom** cho mọi thông số tư thế + camera: vận tốc liên tục qua keyframe, có overshoot tự nhiên (follow-through).
2. **Secondary motion**: khăn/tà áo uốn sóng bằng warp ảnh theo cột/hàng với pha trễ dần ra ngọn; tóc A đung đưa theo hàng; đầu/vũ khí/chi xa trễ pha theo vận tốc root và vận tốc góc.
3. **Hitstop cục bộ** quanh các va chạm mạnh (làm chậm thời gian tư thế ~0.02s rồi bắt kịp, không lệch tiếng).
4. **Smear ghost** cho tay cầm vũ khí khi vận tốc góc lớn; afterimage giữ nguyên khi dash/teleport.
5. **Squash/stretch** theo vận tốc dọc của root + nhún thở khi đứng yên; cung parabol phụ cho các đoạn nhảy/lộn.
6. **Chân thẳng khi đứng**: thế thủ/charge/nạp đòn đổi sang đùi ~10°/-12°, cẳng chân ~-5°/5° (gần thẳng đứng), hip nâng lên y≈790-800 để đế giày chạm đúng mặt băng y≈1055; chỉ cong chân khi đáp xuống/quét chân/đánh nhau (động tác), sau đó duỗi thẳng lại có nảy đàn hồi.
7. Kiểm tra bằng contact sheet + dải frame liên tiếp (mỗi 3 frame) ở đoạn chém và đoạn đứng để đánh giá độ mượt bằng mắt, rồi render bản mới, kiểm tra ffprobe + frame trích từ MP4, ghi kết quả vào LOG này.

### 6.3 Thực hiện sửa vòng 2 — chi tiết
- Sao lưu code v1 thành `rig_fight_v1.py` trước khi sửa.
- Chân thẳng: BASE đổi đùi/cẳng chân từ 30°/-14° và -34°/16° thành 11°/-5° và -13°/5°; các key đứng/charge/nạp đòn nâng hip từ y≈838 lên y≈792-812 để đế giày chạm mặt băng; key đỡ đòn 3.25s bổ sung chân cong chủ động (động tác), các key đáp xuống giữ cong rồi duỗi thẳng.
- Nội suy: thay smoothstep từng đoạn bằng spline Catmull-Rom (easing đoạn được làm mềm: snap → 1-(1-u)^2, in → u^1.5, out → 1-(1-u)^1.6), áp dụng cho cả tư thế và camera; thêm cung hang-time -30px cho đoạn nhảy/lộn; clamp squash 0.72-1.15.
- Secondary motion: thêm hàm `_warp` uốn sóng khăn (theo cột, neo ở đầu gắn cổ), tà áo (theo hàng, neo ở trên), tóc A (theo hàng, mạnh dần xuống ngọn); pha sóng lượng tử hóa 0.18 rad để cache; khăn/áo/đầu/chi xa/vũ khí trễ pha theo vận tốc root (lag tối đa 18°).
- Squash/stretch theo vận tốc dọc root (tối đa +9%/-6%), nhún thở ±2.6px khi đứng yên.
- Hitstop: quanh va chạm mạnh (power ≥ 1.0) thời gian tư thế chậm lại tối đa 0.022s trong cửa sổ 0.09s rồi bắt kịp, không lệch tiếng.
- Smear: khi tổng thay đổi góc vai+khuỷu trong 1/30s vượt 13°, vẽ ghost tay+vũ khí của frame trước với alpha 0.17.
- Lỗi phát sinh khi kiểm tra preview vòng 2: spline overshoot làm B ở đoạn charge (frame 6.45s) ngả người và chân hơi rời mặt băng. Cách sửa: clamp overshoot root x trong khoảng đoạn ±30px, y trong khoảng đoạn -26/+20px.
- Kiểm tra preview: contact sheet 10 frame + `seq_stance_strip.png` (0.55-1.18s, bước 0.07s: đáp cong chân → duỗi thẳng → giơ kiếm liên tục, chân thẳng chạm băng) + `seq_slash_strip.png` (1.28-1.88s, bước 0.05s: lấy đà, dash, vệt chém, đỡ đòn, cúi né — chuyển động liên tục, khăn/tóc uốn sóng). Thời gian preview 15.5s (thêm warp + 23 frame strip).

### 6.4 Render + kiểm tra bản mượt (v2)
- Render chính thức: 2 phút 36 giây (song song 4 tiến trình), exit code 0, đủ 720/720 frame, không lỗi encode.
- File: `anime_chien_dau_troi_tuyet_rig_muot_60fps.mp4`.
- `ffprobe`: H.264, 720×1280, 60/1 fps, 720 frame, duration 12.000s, 22,151,855 byte (~22MB).
- Trích frame 51 (đứng thẳng đối mặt), 387 (nạp aura), 705 (về thế thủ cuối) từ chính MP4 ghép `preview/verify_v2_from_mp4.png` và mở xem: chân đứng thẳng, đế giày sát mặt băng kèm bóng đổ, khăn/tóc uốn sóng, không vỡ hình.
- SHA-256: `72f36492b4f0a31f26ca8ec87edc987fbe64a7f4849cc00dfca10d06724a21f0`
- Bản v1 vẫn giữ nguyên (`anime_chien_dau_troi_tuyet_rig_60fps.mp4`, code `rig_fight_v1.py`) để đối chiếu.

---

## 7. Vòng 3 — Góc nhìn 2.5D chéo bằng rig 2D đa góc (Steven chọn 2026-12-17 11:30)

### 7.1 Bối cảnh quyết định
- Steven hỏi góc 2.5D chéo và khả năng chuyển nhân vật 3D để rig rồi render 2D, yêu cầu trả lời trước làm sau.
- Đã tư vấn: 3D dễ diễn hoạt góc chéo nhưng khó dựng model anime từ ảnh (tóc/váy/khăn, gắn xương, render nặng); đề xuất 3 hướng: (a) 2.5D chéo rig 2D đa góc giữ nét anime, (b) 3D toon render 2D, (c) test cả hai.
- Steven chọn (a) **2.5D chéo bằng rig 2D đa góc**.

### 7.2 Kế hoạch vòng 3
1. Tạo thêm parts sheet **góc 3/4** cho cả 2 nhân vật (dùng sheet góc nghiêng cũ làm ảnh tham chiếu để giữ đúng trang phục/tóc/vũ khí), vẫn lưới 3×3 nền xanh chroma.
2. Rig đa góc: đoạn đứng/charge/đỡ đòn dùng bộ part 3/4, đoạn dash/chém/lộn/trên không dùng bộ part góc nghiêng; chuyển góc bằng crossfade ~0.12s tại các mốc chuyển động nhanh để không bị pop hình.
3. Chiếu chéo (diagonal projection): trục đánh nhau nghiêng xuống trái→phải (x thu 0.88, y cộng 0.30×độ lệch x), nhân vật phía trước (bên phải) lớn hơn phía sau; thêm lane chiều sâu đổi chỗ khi đánh trên không và teleport (nhân vật sau vẽ trước, nhỏ hơn, cao hơn).
4. Bối cảnh giữ nguyên ảnh trời tuyết nhưng nghiêng nhẹ -4° cho đường chân trời chéo song song trục đánh; thêm vệt băng chéo tiền cảnh; bóng đổ xoay chéo theo trục.
5. Hiệu ứng (điểm va chạm, vệt chém) chiếu cùng phép chiếu chéo, vệt chém xoay thêm ~17°.
6. Giữ nguyên hệ chuyển động mượt vòng 2 (spline, secondary motion, hitstop, chân thẳng), preview kiểm tra, render bản mới, ghi lỗi phát sinh vào LOG này.

### 7.3 Lỗi phát sinh khi tạo parts sheet góc 3/4 (lần 1)
- Cách làm lần 1: đưa parts sheet góc nghiêng cũ làm ảnh tham chiếu để giữ trang phục.
- Kết quả: model ảnh sao chép gần như nguyên trạng sheet cũ (đầu vẫn profile nghiêng, thân vẫn góc nghiêng) → không dùng được làm góc 3/4, crossfade sẽ không thấy khác biệt.
- File lỗi giữ lại để đối chiếu: `assets/media-generation-same-anime-ice-swordswoman-cha-0-42d6534b-...webp`, `assets/media-generation-same-anime-dark-flame-fighter-0-acf42ec4-...webp`.
- Cách sửa: tạo lại KHÔNG dùng ảnh tham chiếu, mô tả nhân vật bằng chữ và nhấn mạnh mặt 3/4 thấy cả hai mắt, ngực hướng chéo về phía camera, thấy cả hai vai; chấp nhận trang phục có thể lệch nhẹ so với bản nghiêng nhưng ưu tiên đúng góc.

### 7.4 Lỗi phát sinh khi preview vòng 3
- Parts sheet 3/4 lần 2 (không ảnh tham chiếu) đạt yêu cầu: thấy cả hai mắt, ngực hướng chéo về camera. File dùng chính thức: A `assets/...-e49c8c48-...webp`, B `assets/...-e11f7517-...webp`. Trang phục lệch nhẹ so với bản nghiêng (áo khoác B, váy A) nhưng cùng tông màu/nhân vật, chấp nhận được khi crossfade lúc chuyển động nhanh.
- Lỗi 1: nhân vật phía sau (A, bên trái) đứng lơ lửng trên bóng đổ ~48px; nhân vật phía trước (B) chân lún ~22px. Nguyên nhân: scale chiều sâu làm độ dài chân thay đổi nhưng vị trí hông chiếu chéo không neo theo mặt đất. Cách sửa: `y_chiếu = y_mặt_đất_chéo - (1055 - y_gốc) × scale_chiều_sâu`, tức chiều cao trên mặt đất cũng scale theo chiều sâu.
- Lỗi 2: vệt băng chéo tiền cảnh quá rõ, trông như vết xước thẳng. Cách sửa: giảm alpha 26→12, độ dày 3→2.
- Điểm đạt: trục đánh chéo trái-trên/phải-dưới rõ, nhân vật sau nhỏ và cao hơn, nhân vật trước lớn và thấp hơn, chân trời nghiêng -4.5°, bóng đổ xoay chéo -17°, bộ part 3/4 đọc rõ ở đoạn đứng/charge.
- Lỗi 3: bóng đổ chéo lệch xuống dưới chân do xoay ellipse với `expand=True` làm canvas to ra nhưng tọa độ dán vẫn tính theo kích thước cũ. Cách sửa: dán theo tâm của ảnh bóng sau khi xoay (`rx - w/2, gy - h/2`).
- Kiểm tra lại frame 0.85s (đứng 3/4 chéo) và 6.45s (charge, đã đổi lane: B sau-trái, A trước-phải): góc chéo và chiều sâu đọc rõ, chân thẳng, mặt/ngực 3/4 thấy cả hai mắt.

### 7.5 Render + kiểm tra bản 2.5D chéo (v3)
- Render chính thức: 3 phút 18 giây (song song 4 tiến trình; lâu hơn v2 do crossfade vẽ 2 bộ rig ở đoạn chuyển góc + nền nghiêng), exit code 0, đủ 720/720 frame, không lỗi encode.
- File: `anime_chien_dau_troi_tuyet_25d_cheo_60fps.mp4`.
- `ffprobe`: H.264, 720×1280, 60/1 fps, 720 frame, duration 12.000s, 22,345,476 byte (~22MB).
- Trích frame 51 (đứng 3/4 chéo, A lane sau/B lane trước), 387 (charge sau khi đổi lane), 705 (thế thủ cuối) từ chính MP4 ghép `preview/verify_v3_from_mp4.png` và mở xem: góc chéo + chiều sâu rõ, mặt/ngực 3/4, chân thẳng, bóng đổ chéo dưới chân, không vỡ hình.
- SHA-256: `6c99dc224ce33c084b4225b6092e3a97d657434d6172ebbfac983c14403017dd`
- Các bản trước vẫn giữ để đối chiếu: v1 `anime_chien_dau_troi_tuyet_rig_60fps.mp4`, v2 mượt `anime_chien_dau_troi_tuyet_rig_muot_60fps.mp4`, code sao lưu `rig_fight_v1.py`, `rig_fight_v2.py`.

---

## 8. Vòng 4 — Steven chấm động tác 1/10, yêu cầu cách khác cho cử động tự nhiên như anime (2026-12-17 11:38)

### 8.1 Chẩn đoán vì sao động tác vẫn xấu dù đã mượt khung hình
1. Sai phương pháp gốc: biên đạo bằng cách **đoán góc khớp FK** (vai bao nhiêu độ, gối bao nhiêu độ) rồi nội suy. Người thật/anime không chuyển động theo góc khớp độc lập; họ chuyển động theo **quỹ đạo của bàn tay, bàn chân, đầu kiếm và trọng tâm cơ thể**, các khớp tự gập theo.
2. Bàn chân không khóa xuống đất (foot planting): chân trượt theo root, mất cảm giác trọng lượng.
3. Trọng tâm không có trọng lực/quán tính thật: nhảy, đáp, dash đều là nội suy vị trí, không có nén khi đáp, không có chuyển trọng lượng giữa hai chân.
4. Timing chưa theo nguyên lý anime: thiếu anticipation rõ (lấy đà ngược hướng), strike quá đều, recovery thiếu overshoot/settle, thiếu pose hold.
5. Đầu/thân không hướng theo đối thủ và hướng chuyển động (look-at, torso twist) nên người trông như rối gỗ.

### 8.2 Phương pháp mới (thay hệ động tác, giữ nhân vật/nền/góc chéo)
1. **IK 2 xương cho cả tay và chân**: biên đạo bằng vị trí đích của bàn tay/bàn chân trong không gian, code tự giải góc vai/khuỷu và hông/gối (khuỷu hướng xuống-sau, gối hướng trước như người thật).
2. **Khóa bàn chân**: chân trụ cố định tọa độ thế giới khi đứng/dash/đáp; chân bước đi theo cung nhấc chân; chuyển trọng lượng bằng cách dịch trọng tâm qua chân trụ.
3. **Trọng tâm có vật lý**: dash tăng tốc, nhảy theo parabol trọng lực, đáp nén squash rồi nảy về đứng thẳng; thân nghiêng theo vận tốc và gia tốc.
4. **Timing anime 3 pha** cho mỗi đòn: anticipation (lấy đà ngược, chậm) → strike (nhanh, snap, smear) → recovery (overshoot rồi settle, pose hold ngắn), kèm hitstop khi va chạm.
5. **Look-at + torso twist**: đầu luôn hướng đối thủ, thân xoắn theo hướng đòn.
6. Làm **clip test 5 giây một hiệp đấu** (thủ thế → A dash chém → B đỡ và phản đấm → A đá xoay → B quét chân → A nhảy qua đáp xuống → về thế thủ) để Steven chấm động tác trước, đạt mới dựng lại full 12 giây. Tránh render full rồi lại sai.

### 8.3 Clip test IK — lỗi khi preview và cách sửa
- Code mới: `motion_test.py` (dùng lại nhân vật/nền/hiệu ứng của `rig_fight.py`, thay toàn bộ hệ biên đạo).
- Lỗi 1: frame lấy đà 1.0s nhân vật A bị cắt mép trái và mờ do crossfade góc đúng lúc lùi sâu. Sửa: vị trí lấy đà x 166→184, camera mốc 1.3s tâm 432→408 và zoom 1.36→1.27.
- Lỗi 2: cú đá xoay chân còn thấp (chạm gối đối thủ thay vì tầm ngực). Sửa: đích bàn chân y 758→700.
- Lỗi 3: khoảng cách va chạm chém hơi xa, thân A bị B che. Sửa: A dash x 350→338, tay chém 152→140, B đỡ x 574→560.
- Điểm đạt ở preview: chân trụ khóa đất khi dash/đỡ/đáp, gối/khuỷu gập tự nhiên theo IK, trọng tâm hạ khi lấy đà và nén khi đáp, nhảy qua quét chân có cung trọng lực, về thế thủ chân thẳng.
- Lỗi 4 (khi render clip test): `ValueError: operands could not be broadcast` trong `synth_audio` vì rút ngắn DUR xuống 5s làm đoạn bass cuối vượt quá buffer âm thanh. Cách sửa: cắt mọi đoạn synth (kick/hat/bass/whoosh/impact) theo phần buffer còn lại. Lỗi này tiềm ẩn từ trước, chỉ lộ ra khi đổi thời lượng.

### 8.4 Render + kiểm tra clip test động tác IK
- Render: 1 phút 12 giây, exit code 0, đủ 300/300 frame.
- File: `motion_test_ik_60fps.mp4` — `ffprobe`: 720×1280, 60/1 fps, 300 frame, 5.000s, 7,031,069 byte.
- Trích frame 60 (lấy đà), 169 (đá xoay), 248 (đáp xuống) từ chính MP4 ghép `preview/verify_motion_from_mp4.png` và mở xem: dáng lấy đà hạ trọng tâm, chân đá duỗi thẳng tới đối thủ, chân trụ khóa đất, không vỡ hình.
- SHA-256: `5645493b4a2c0d07a8581bd5164d657c5f2b98e3a677510df7e2d9d2ecff60e5`
- Trạng thái: chờ Steven chấm clip test. Nếu đạt: dựng lại full 12s bằng hệ IK. Nếu chưa đạt: nâng cấp tiếp theo là dùng dữ liệu chuyển động tham chiếu (mocap/pose reference) retarget vào rig, hoặc key-pose anime vẽ sẵn rồi nội suy hình thái.

---

## 9. Vòng 5 — Dùng chuyển động tham chiếu thật (Steven chọn 2026-12-17 12:24)

- Steven xem clip test IK và đánh giá vẫn chưa tự nhiên, chọn hướng dùng chuyển động tham chiếu.
- Kế hoạch: lấy dữ liệu chuyển động người thật (mocap BVH công khai hoặc video tham chiếu + pose estimation), trích skeleton theo thời gian, retarget vào rig 2 nhân vật hiện tại (giữ nền tuyết, góc chéo 2.5D, 60fps). Làm clip test ngắn trước để Steven chấm.
- Bước đầu: kiểm tra công cụ sẵn có trên máy (mediapipe/opencv/blender) và khả năng tải dữ liệu mocap công khai (CMU Mocap Database — dữ liệu nghiên cứu miễn phí, có các bài võ thuật/kiếm).

### 9.1 Nguồn chuyển động và retarget
- Máy không có mediapipe/opencv/blender; internet hoạt động. Chọn **CMU Graphics Lab Motion Capture Database** (dữ liệu mocap người thật, dùng miễn phí, nguồn mocap.cs.cmu.edu), bản BVH chuyển đổi tại github.com/una-dinosauria/cmu-mocap. Đã tải 14 clip võ thuật vào `mocap/` (swordplay 02_07/08/09, karate 135_*, punching/kicking 143_*, blocks/punch 144_*, boxing 13_17).
- Viết `bvh.py`: parser BVH + forward kinematics ra tọa độ khớp 3D theo frame (120fps). Vẽ stick-figure contact sheet để chọn đoạn: A dùng **02_08 swordplay từ 3.9s** (lunge/thrust/né), B dùng **143_24 punching-kicking từ 2.0s** (đấm/đá/guard). Phân tích tốc độ tay để chọn cửa sổ 6 giây hoạt động nhất.
- Lỗi dữ liệu: mocap có frame nhảy khớp (peak tốc độ tay bất thường ở đầu clip). Cách sửa: median filter 5 frame khử spike + gaussian smoothing nhẹ trước khi retarget.
- Retarget (`mocap_test.py`): chiếu skeleton 3D về mặt phẳng nghiêng (góc chiếu chọn theo phương sai chuyển động), lật gương B để đối mặt A, góc chi lấy từ vector đoạn xương thật, root theo hông thật (thu nhỏ quãng di chuyển 0.62 để không xuyên nhau), tăng tốc nhẹ 1.12× cho chất anime, hiệu ứng va chạm đặt tại đỉnh tốc độ tay thật.
- Lỗi preview 1: tay cầm dao của B ở hông, dao chỉ ngược ra sau (chọn sai tay gần). Sửa: tay gần của B đổi Right→Left (tay guard/đấm phía trước).
- Lỗi preview 2: ngưỡng phát hiện va chạm 620px/s quá cao nên không có hit effect nào. Sửa: hạ xuống 360px/s.
- Điểm đạt ở preview: dáng fencing/stance, chuyển trọng lượng, bước chân và cúi né trông như người thật vì lấy từ mocap; kiếm thrust chạm tới mặt đối thủ.

### 9.2 Render + kiểm tra clip test chuyển động tham chiếu
- Render: 56 giây, exit code 0, đủ 321/321 frame. Va chạm phát hiện tại 0.24/0.88/1.81/2.34/2.98/4.08/5.03s.
- File: `motion_reference_mocap_60fps.mp4` — `ffprobe`: 720×1280, 60/1 fps, 321 frame, 5.350s, 6,631,994 byte.
- Trích frame 60/180/300 từ chính MP4 ghép `preview/verify_mocap_from_mp4.png` và mở xem: dáng thrust/step-back/stance như người thật, không vỡ hình.
- SHA-256: `45a6ccc35e0d99273cf2b2289e5c8ee3a1629b0b02e32d7af13cfd7b55728c1b`
- Ghi nguồn: dữ liệu chuyển động từ CMU Graphics Lab Motion Capture Database (mocap.cs.cmu.edu), bản BVH qua github.com/una-dinosauria/cmu-mocap. Nhân vật/nền/hiệu ứng vẫn của project, chỉ chuyển động lấy từ người thật.
- Trạng thái: chờ Steven chấm. Hướng tiếp theo tùy phản hồi: dựng full bằng biên đạo mocap nhiều đoạn (kiếm/karate/đấm đá/nhảy), hoặc cường điệu anime hơn trên nền mocap (tăng tốc độ/biên độ/hiệu ứng).

---

## 10. Vòng 6 — Steven: rig xương trông như bị gãy xương, yêu cầu kiểm tra lại (2026-12-17 12:29)

- Kiểm tra cận cảnh các khớp vai/khuỷu/hông/gối/cổ ở nhiều pose mocap, vẽ overlay skeleton để đối chiếu điểm neo khớp với part ảnh.
- Giả thuyết lỗi cần kiểm chứng: (1) chiếu mocap 3D xuống 2D làm khuỷu/gối gập ngược chiều giải phẫu khi chi xoay về phía camera; (2) độ dài part ảnh không khớp độ dài đoạn xương nên hở/thừa ở khớp; (3) neo vai/hông chi xa lệch khỏi thân; (4) lỗ trong suốt ở nách part thân lộ nền; (5) cổ/đầu lệch khi thân nghiêng.

### 10.1 Kết quả kiểm tra — tìm thấy lỗi gốc gãy xương
- Đo góc gập khớp trên toàn bộ clip mocap: nhân vật B khuỷu gập trung bình **-52°/-103°** (gập ngược hoàn toàn), gối **+40°** (gập ngược); nhân vật A có đoạn khuỷu tới -179° và gối xa +44°.
- Nguyên nhân gốc: khi lật gương skeleton B để đối mặt A, tọa độ u đã lật nhưng góc đoạn xương tính trực tiếp trên u đã lật, rồi hệ vẽ lại nhân hướng mặt f=-1 một lần nữa → dấu góc bị lật hai lần, tay/chân B gập ngược chiều giải phẫu. Root và lean của B cũng bị lật hai lần tương tự.
- Cách sửa: góc đoạn xương tính theo thành phần hướng mặt `du × f`; lean nhân f; root bỏ nhân f. Thêm giới hạn khớp giải phẫu: khuỷu gập [-8°, +155°], gối gập [-155°, +8°] để khử đoạn chiếu 3D→2D làm khớp gập ngược.
- Kiểm tra lại sau sửa: A khuỷu [-8,152]/[-8,155], gối [-57,-3]/[-42,8]; B khuỷu [-8,111]/[32,153], gối [-152,0]/[-83,-1] — toàn bộ trong giới hạn giải phẫu.
- Độ dài part so với đoạn xương: bắp tay/cẳng tay/đùi/cẳng chân đều chồng khớp 13-16 đơn vị, không hở khớp; lỗi chính là dấu góc, không phải tỉ lệ part.

### 10.2 Render lại sau khi sửa rig + kiểm tra
- Bản lỗi giữ để đối chiếu: `motion_reference_mocap_broken_rig.mp4`.
- Render lại: 53 giây, exit code 0, đủ 321/321 frame.
- File: `motion_reference_mocap_60fps.mp4` — `ffprobe`: 720×1280, 60/1 fps, 321 frame, 5.350s, 6,712,235 byte.
- Trích frame 18 (B đá về trước), 140 (stance), 300 (thrust) từ chính MP4 ghép `preview/verify_rigfix_from_mp4.png` và mở xem: khuỷu/gối gập đúng chiều giải phẫu, dao hướng về trước, không còn gãy xương.
- SHA-256: `8640d9763743b68161aa77c741743b74f302991281ab85bf6e37ad621e167baf`

---

## 11. Rollback về bản trước mocap (Steven yêu cầu 2026-12-17 12:47)

- Steven yêu cầu rollback về bản trước mocap.
- Đã đưa toàn bộ phần mocap ra khỏi project chính vào `archive_mocap_20261217/` (dữ liệu BVH `mocap/`, `bvh.py`, `mocap_test.py`, hai clip mocap và audio test) để khôi phục trạng thái trước vòng mocap; không xóa hẳn để còn đối chiếu khi cần.
- Bản chính thức khôi phục: **v3 2.5D chéo đa góc** `anime_chien_dau_troi_tuyet_25d_cheo_60fps.mp4` (code chính `rig_fight.py`), đã kiểm tra lại bằng ffprobe và SHA-256 khớp bản ghi ở mục 7.5.
- Clip test IK vòng 4 (`motion_test_ik_60fps.mp4`) vẫn giữ trong project như bản thử trước mocap.

### 11.1 Đính chính rollback (Steven làm rõ 2026-12-17 13:02)
- Ý của Steven là rollback về **clip test IK vòng 4** (`motion_test_ik_60fps.mp4`, code `motion_test.py`: IK tay/chân, khóa bàn chân, trọng tâm trọng lực, timing anime 3 pha), không phải bản v3 2.5D chéo. Mục 11 ghi nhầm đích rollback, đính chính tại đây.
- Đã kiểm tra lại file IK bằng ffprobe và SHA-256 khớp bản ghi ở mục 8.4. Từ đây bản IK là mốc hiện tại để phát triển tiếp; phần mocap vẫn nằm trong `archive_mocap_20261217/`.

---

## 12. Đặt tên phiên bản cho từng clip (Steven yêu cầu 2026-12-17 13:03)

- Quy ước mới: mỗi clip đặt tên `vNN_mota.mp4` trong `clips/`, tăng dần theo thời gian; rollback/forward theo số phiên bản. Danh sách + SHA-256 + code tương ứng ghi ở `VERSIONS.md`.
- Đã đặt tên hồi tố cho 6 clip đã có: v01_fk_rig, v02_fk_muot, v03_25d_cheo, **v04_ik_test (mốc hiện tại)**, v05_mocap_gayxuong, v06_mocap_suarig. File gốc giữ nguyên tên cũ, bản trong `clips/` là bản sao đã kiểm tra hash khớp.
- Từ nay clip mới tạo luôn lấy số phiên bản tiếp theo (v07, v08...) và cập nhật `VERSIONS.md` + `LOG.md`.

---

## 13. Ý tưởng: anime tái sử dụng từ code khi không có video generator (Steven hỏi 2026-12-17 13:14)

- Steven hỏi ý tưởng, chưa yêu cầu triển khai. Đã tư vấn hướng xây "anime engine" từ code: thư viện nhân vật (parts sheet + pivot + biểu cảm), thư viện động tác nguyên thủy (dash/chém/đỡ/đấm/đá/quét/nhảy/charge/teleport) dùng IK + khóa chân + trọng tâm + timing 3 pha, sân khấu parallax, camera shot, hiệu ứng, kịch bản cảnh dạng dữ liệu, render 60fps.
- Tái sử dụng ở 3 mức: đổi nhân vật giữ động tác, đổi động tác giữ nhân vật, đổi kịch bản giữ cả hệ.
- Chờ Steven chọn hướng trước khi làm.

---

## 14. Xây anime engine từ v04_ik_test (Steven chọn 2026-12-17 13:14)

### 14.1 Thiết kế engine
- File engine: `anime_engine.py`, tách khỏi clip cụ thể. Gồm: (1) IK solver tay/chân từ v04, (2) thư viện động tác nguyên thủy có tham số (idle_guard, dash_slash, block, punch, spin_kick, sweep, jump_over, charge, blast, teleport_strike, knockback, settle), mỗi động tác gồm 3 pha anticipation/strike/recovery và khóa bàn chân, (3) bộ ghép kịch bản cảnh dạng dữ liệu (danh sách sự kiện theo thời gian cho từng nhân vật), (4) camera/effects/hitstop/smear/afterimage, (5) render 60fps.
- Động tác định nghĩa theo tọa độ tương đối hướng mặt nên cùng một primitive dùng được cho cả hai nhân vật đối mặt nhau; đổi kịch bản là đổi trận đấu mà không sửa engine.
- Clip chứng minh tái sử dụng: **v07_engine_full** 12 giây ghép hoàn toàn từ primitives (cùng block/charge/dash dùng cho cả A và B), góc chéo 2.5D, đổi lane sau teleport.

### 14.2 Lỗi preview v07 và cách sửa
- Lỗi: cộng dồn quãng đường các primitive làm hai nhân vật xuyên qua nhau giữa clip, cuối clip A văng khỏi khung phải (A kết thúc x=584, B x=338 nhưng hướng mặt không đổi).
- Cách sửa: thêm tham số tỉ lệ quãng đường `dx_scale` cho từng sự kiện trong kịch bản (dash/teleport/knockback chỉnh riêng), cân lại để kết thúc A x≈346, B x≈430 đối mặt nhau; va chạm cuối dời tới x=392.

### 14.3 Render + kiểm tra v07_engine_full
- Aura charge lúc preview quá đặc (alpha 52), giảm xuống 30 trước render.
- Render: 2 phút 45 giây, exit code 0, đủ 720/720 frame.
- File: `clips/v07_engine_full.mp4` — `ffprobe`: 720×1280, 60/1 fps, 720 frame, 12.000s, 17,971,801 byte.
- Trích frame 78 (dash chém/đỡ), 414 (teleport chém), 690 (va chạm cuối) từ chính MP4 ghép `preview/verify_v07_from_mp4.png` và mở xem: động tác ghép từ primitives đọc rõ, không vỡ hình, hai nhân vật đối mặt nhau ở cuối.
- SHA-256: `89339840ec95ae34b39336e3c52efc4a9996e901285bb89c182daab96afc28e8`
- Đã cập nhật `VERSIONS.md`: mốc hiện tại v07_engine_full, clip tiếp theo v08.

---

## 15. Thử nhân vật mới vào engine (Steven chọn 2026-12-17 13:20)

### 15.1 Kế hoạch chứng minh tái sử dụng
- Tạo nhân vật C mới hoàn toàn: nữ thương thủ sét tím, tóc tím dài buộc cao, trang phục đen/tím, khăn tím, thương sét dài. Tạo 2 parts sheet lưới 3×3 nền xanh (góc nghiêng + góc 3/4) giống chuẩn A/B.
- Gắn nhân vật C thay B, giữ nguyên engine, kịch bản, camera, hiệu ứng của v07; clip mới **v08_newchar** 12s. Nếu chạy được chỉ bằng thay cấu hình nhân vật thì chứng minh engine tái sử dụng thật.

### 15.2 Gắn nhân vật C vào engine
- Parts sheet C góc nghiêng: `assets/media-generation-anime-2d-rigging-character-par-0-85497c8b-064c-4986-81bc-135ce4574f8c.webp` (1600×1600); góc 3/4: `assets/media-generation-anime-2d-rigging-character-par-0-9dfd438c-fd16-41da-9a64-4a50a527e2aa.webp`. Cả hai đúng lưới 3×3, mặt hướng trái như chuẩn nhân vật phía phải.
- File cảnh `scene_v08_newchar.py`: chỉ khai báo cấu hình nhân vật C (pivot/size/màu/aura, thương dài 300) và thay vào engine; kịch bản/primitive/camera/hiệu ứng giữ nguyên v07.
- Cải tiến engine nhỏ: màu tint afterimage và aura charge lấy từ cấu hình nhân vật thay vì hardcode đỏ/xanh, để nhân vật mới tự có màu riêng.

### 15.3 Preview v08
- Preview 12 khung: nhân vật C diễn toàn bộ primitive của B (đỡ, đấm bằng thương, quét chân, charge aura tím, đá xoay, dash cuối) không vỡ rig, chân thẳng, thương không lệch tay.
- Lỗi nhỏ: vệt quét chân vẫn màu cam của B (hardcode trong danh sách hiệu ứng); đã đổi sang tím trong file cảnh.
- Render v08_newchar 12s.

### 15.4 Render + kiểm tra v08_newchar
- Render 2 phút 55 giây, exit code 0, đủ 720/720 frame. File `clips/v08_newchar.mp4`: 720×1280, 60/1 fps, 720 frame, 12.000s, 19,407,594 byte.
- SHA-256: `70ec2c0e542e0a285b9e288634127b9628ef873f04fe7bbb211bf660f99d1e2a`
- Cập nhật VERSIONS.md: mốc hiện tại v08_newchar, clip tiếp theo v09. Kết luận: thay nhân vật chỉ cần parts sheet + cấu hình, engine tái sử dụng thật.

---

## 16. Phiên bản nhân vật Kim Dung 1 nam 1 nữ (Steven yêu cầu 2026-12-17 13:24)

- Nữ: kiếm khách áo trắng phong cách Tiểu Long Nữ, tóc đen dài, dải lụa trắng, kiếm ngọc. Nam: hiệp khách áo xanh đen phong cách Dương Quá, tóc búi cao, trọng kiếm đen.
- Mỗi người 2 parts sheet lưới 3×3 nền xanh (nghiêng + 3/4), gắn vào cùng engine/kịch bản, clip **v09_kimdung** 12s.

### 16.1 Parts sheet + gắn vào engine
- Nữ nghiêng `...843486f5...webp`, nữ 3/4 `...4910bcc8...webp`, nam nghiêng `...aa2ddc54...webp`, nam 3/4 `...def10919...webp` (đều 1600×1600, lưới 3×3 nền xanh, kiểm tra bằng ảnh ghép `preview/kimdung_sheets.png`).
- File cảnh `scene_v09_kimdung.py`: thay cả hai nhân vật (nữ áo trắng kiếm ngọc aura xanh nhạt, nam áo xanh đen trọng kiếm aura ngọc), kịch bản/engine giữ nguyên; vệt quét đổi màu ngọc.

### 16.2 Preview v09
- Preview 12 khung: cặp Kim Dung diễn trọn kịch bản, kiếm ngọc/trọng kiếm không lệch tay, chân thẳng, aura xanh nhạt/ngọc đúng nhân vật. Áo trắng nữ hơi hòa nền tuyết nhưng vẫn đọc rõ nhờ tóc đen và bóng đổ.
- Render v09_kimdung 12s.

### 16.3 Render + kiểm tra v09_kimdung
- Render 2 phút 52 giây, exit code 0, đủ 720/720 frame. File `clips/v09_kimdung.mp4`: 720×1280, 60/1 fps, 720 frame, 12.000s, 15,939,025 byte.
- Trích frame 78/414/690 từ chính MP4 ghép `preview/verify_v09_from_mp4.png` và mở xem: cặp Kim Dung rõ nét, không vỡ rig.
- SHA-256: `023d633f6530e2f7a74d88d3211e6ed1e98445a53b82a5178e8c57cb39f69b64`
- Cập nhật VERSIONS.md: mốc hiện tại v09_kimdung, clip tiếp theo v10.

---

## 17. Sửa đầu rời khỏi thân v09 (Steven báo 2026-12-17 13:29)

- Kiểm tra zoom khung 1.30/2.99/6.89/8.55 (`preview/zoom_heads.png`): đầu nam hở khoảng trống trên cổ áo, nhất là góc nghiêng; nguyên nhân pivot đầu nam y=0.84 với size 168 làm cằm nằm cao hơn cổ áo, tóc hai bên hẹp không che được khoảng hở. Đầu nữ cũng hơi cao nhưng tóc dài che bớt.
- Cách sửa trong `scene_v09_kimdung.py`: đầu nam nghiêng pivot (0.36,0.84)->(0.42,0.66), size 168->185; nam 3/4 pivot y 0.88->0.70, size 172->185; nữ nghiêng pivot y 0.42->0.48; nữ 3/4 pivot y 0.68->0.72. Mục tiêu đầu hạ xuống chồng lên cổ áo, không còn hở.
- Clip sửa render thành **v10_kimdung_fixhead**, giữ v09 để rollback.
- Kiểm tra zoom sau sửa (`preview/zoom_heads_fixed.png`, khung 0.40/1.30/2.99/6.89): đầu nam đã hạ chồng lên cổ áo, hết khoảng hở; đầu nữ cũng liền thân hơn. Render v10_kimdung_fixhead.
- Render v10: 2 phút 59 giây, exit code 0, đủ 720/720 frame. File `clips/v10_kimdung_fixhead.mp4`: 720×1280, 60/1 fps, 720 frame, 12.000s, 15,891,244 byte.
- Trích frame 78/414/690 từ chính MP4 (`preview/verify_v10_from_mp4.png`) mở xem: đầu liền thân ở cả ba khung.
- SHA-256: `2893f9b4c136c9ea4e4ce61b27101495a5c4fed60f401967d5096badadc10f84`
- Cập nhật VERSIONS.md: mốc hiện tại v10_kimdung_fixhead, clip tiếp theo v11.

---

## 18. Chuyển 16:9 + góc quay sau lưng hai người (Steven yêu cầu 2026-12-17 13:35)

- Hiểu yêu cầu: khung ngang 16:9 (1280×720), camera đặt sau lưng từng người nhìn về đối thủ (over-the-shoulder), luân phiên hai phía: sau lưng nữ nhìn nam, rồi sau lưng nam nhìn nữ.
- File cảnh `scene_v11_169.py`: giữ nguyên engine/kịch bản/nhân vật Kim Dung v10; người ở tiền cảnh vẽ lớn (scale 1.62) cắt mép khung bằng bộ part 3/4, đối thủ nhỏ hơn (0.98) phía bên kia; cắt cảnh cứng theo shot như phim (6 shot), nền tuyết crop ngang có lia nhẹ, tuyết/aura/vòng va chạm vẽ theo tọa độ màn hình mới.
- Clip **v11_kimdung_169_ots** 12s.
- Lỗi preview: crop nền ngang lấy vùng núi nên nhân vật lơ lửng trên núi, không thấy mặt băng. Sửa crop nền xuống y=940 để có đường chân trời băng ở dưới chân đối thủ.
- Crop y=940 vẫn toàn núi; hạ tiếp xuống y=1280 thì mặt băng chiếm nửa dưới khung, chân đối thủ chạm băng, người tiền cảnh cắt mép dưới đúng chất over-the-shoulder. Render v11.
- Render v11: 1 phút 46 giây, exit code 0, đủ 720/720 frame. File `clips/v11_kimdung_169_ots.mp4`: 1280×720, 60/1 fps, 720 frame, 12.000s, 13,553,315 byte.
- Trích frame 78/414/690 từ chính MP4 (`preview/verify_v11_from_mp4.png`) mở xem: shot sau lưng nữ và sau lưng nam luân phiên rõ, đầu liền thân.
- SHA-256: `f8e46469c33351b7d02bf5b48c649f67d0b17b3b72205f1bfaa56b86be02ab6b`
- Cập nhật VERSIONS.md: mốc hiện tại v11_kimdung_169_ots, clip tiếp theo v12.

---

## 19. Sửa quần áo không khớp v11 (Steven báo 2026-12-17 13:38)

- Kiểm tra zoom khung 0.40/2.99/5.20/6.89 (`preview/clothes_zoom.png`): (1) chi xa nữ bị làm tối 0.68 biến váy trắng thành xám như quần xám, tay xa thành cục xám sau lưng; (2) tà áo nam quá lớn phồng thành cục ở hông không khớp thân áo; (3) khăn nam cuộn như ống sau vai; (4) tay áo nữ hai lớp rộng chồng lệch; (5) eo váy nữ hở giữa thân và đùi váy.
- Cách sửa: thêm cấu hình `far_dark` theo nhân vật (nữ 0.88, nam 0.80 thay vì 0.68 chung); giảm tà áo nữ 175->140, nam 180->145; khăn nữ 185->160, nam 175->140; tay áo nữ upperarm 120->108, forearm 128->118; thân nữ 190->198 và đùi váy 150->165 để chồng eo; áp dụng cả bộ nghiêng và 3/4.
- Clip sửa **v12_169_fixclothes**, giữ v11 rollback.
- Kiểm tra zoom sau sửa (`preview/clothes_fixed.png`): chi xa nữ đã trắng khớp váy, tà áo/khăn nam gọn lại, eo váy chồng kín hơn. Render v12_169_fixclothes.
- Render v12: 1 phút 43 giây, exit code 0, đủ 720/720 frame. File `clips/v12_169_fixclothes.mp4`: 1280×720, 60/1 fps, 720 frame, 12.000s, 12,911,764 byte.
- SHA-256: `c0dfa02b9d8aeb045e6cda8d3506b6b9e9b9b4287bb1726fa283181554eebd4d`
- Cập nhật VERSIONS.md: mốc hiện tại v12_169_fixclothes, clip tiếp theo v13.

---

## 20. Sửa tay và vạt áo bay khỏi người (Steven gửi ảnh 2026-12-17 13:42)

- Ảnh Steven chụp: tay xa nam tách thành ống tay đen lơ lửng bên trái thân, vạt áo xanh tách khỏi hông bay sang trái. Nguyên nhân: neo vai xa local(-10,154) cộng offset lùi 16 làm vai xa nằm ngoài thân áo; neo vạt áo local(-16,26) xa hông và tà áo còn lớn nên khi xoay/flutter tách khỏi người.
- Cách sửa: neo vai xa vào trong thân local(-2,156), offset lùi tay xa 16->6, tay xa vẽ mờ alpha 0.6 để đọc là chi phía sau; neo vạt áo vào hông local(-8,34), giảm tà áo nam 145->120, nữ 140->125 (cả 3/4 tương ứng), giảm góc flutter vạt áo.
- Clip sửa **v13_169_fixarmcoat**, giữ v12 rollback.
- Kiểm tra preview sau sửa (`preview/armcoat_fixed.png`, khung 0.40/2.99/6.89/9.44): tay xa đã khuất sau thân, vạt áo bám hông gọn hơn. Render v13_169_fixarmcoat.
- Render v13: 1 phút 37 giây, exit code 0, đủ 720/720 frame. File `clips/v13_169_fixarmcoat.mp4`: 1280×720, 60/1 fps, 720 frame, 12.000s, 12,604,143 byte.
- SHA-256: `8fa3688483ab2fdac25e7a1e6d84b36abbaf8a4d23aa208150d5f51537074619`
- Cập nhật VERSIONS.md: mốc hiện tại v13_169_fixarmcoat, clip tiếp theo v14.

---

## 21. Xuất project (Steven yêu cầu 2026-12-17 14:00)

- Đóng gói `anime_fight_rig_export.zip`: toàn bộ code engine/cảnh, assets parts sheet + nền, clips v01–v13, archive mocap, LOG.md, VERSIONS.md, README.md hướng dẫn chạy.
- Loại khỏi gói: `preview/` (192MB ảnh kiểm tra), các MP4 trùng tên cũ ở thư mục gốc (đã có bản vNN trong clips/), `__pycache__`.

---

## 21. Tự rà soát v13 + sửa grip/tay xa/khăn thành v14 (2026-12-17, sau v13)

- Rà soát chủ động v13 bằng contact sheet 2fps (24 khung) + khung đầy đủ 0.40/2.99/6.89/9.44 trích từ chính MP4: còn 4 lỗi Steven chưa kịp chỉ: (1) kiếm nam tiền cảnh không nằm trong tay — nắm đấm trống trước ngực, chuôi kiếm lơ lửng bên cạnh; kiếm nữ tiền cảnh cũng lệch tay. Nguyên nhân: vũ khí neo vào điểm IK `hand_n`, trong khi nắm đấm vẽ trong ảnh part cẳng tay lệch khỏi trục cẳng tay (đo pixel da tay: nữ 3/4 tâm tay ở (0.79, 0.82) của part, nam 3/4 (0.30, 0.92)), và pivot vũ khí đặt ở đầu chuôi thay vì giữa chuôi. (2) Tay xa alpha 0.6 thành ống tay xám mờ lòi sau lưng (lỗi phụ của cách sửa v13). (3) Khăn 3/4 là dải lụa cuộn vòng, pivot (0.30, 0.10) nằm trong khoảng trống giữa vòng nên trông như ống cuộn sau vai; vạt áo 3/4 pivot cũng nằm ngoài vải. (4) Hai vạch mờ letterbox trên/dưới khung.
- Cách sửa: `rig_fight.py` thêm neo grip theo `hand_frac` — tính vị trí nắm đấm thật từ part cẳng tay (kể cả hệ số bóp ngang 0.88 và lật gương) rồi neo giữa chuôi kiếm vào đó; `far_arm_alpha` cấu hình được. File cảnh mới `scene_v14_169_fixgrip.py` (dựa scene_v11): hand_frac đo từ pixel da tay 4 bộ part, pivot vũ khí về giữa chuôi, tay xa alpha 0.92 (đặc, tối màu đọc là chi phía sau), khăn 3/4 thu 145/165 -> 60/65 và pivot lên mép vải, vạt áo thu còn 100-105 pivot lên mép vải, bỏ letterbox, cắt thành phần tua kiếm rời bằng connected-component (tua còn nối bằng dây mảnh nên vẫn giữ, đọc là tua kiếm).
- Lỗi trong lúc sửa: lần đầu ước lượng hand_frac nữ (0.57, 0.83) bằng mắt từ ảnh ghép bị lệch ~40px ở khung tiền cảnh; đo lại bằng pixel da tay (0.79, 0.82) thì tay chạm chuôi. Preview 12 khung (`preview/v14_contact.png`) kiểm tra: cả hai cầm kiếm đúng tay ở khung tiền cảnh và đối thủ, khăn hết cuộn ống, vạt áo bám hông, tay xa hết xám mờ, hết vạch letterbox.
- Clip sửa **v14_169_fixgrip**, giữ v13 rollback.
- Steven làm rõ chỉ cần ảnh bộ phận, không cần video: đóng gói riêng `anime_parts_only.zip` gồm 10 parts sheet gốc đặt tên rõ theo nhân vật/góc và 90 ảnh part đã cắt nền trong suốt (9 part × 10 bộ).
- Steven làm rõ tiếp: ảnh bộ phận + tất cả code, chỉ bỏ video. Đóng gói `anime_code_and_parts.zip`: toàn bộ file .py (engine, rig, các scene, mocap archive), assets ảnh (parts sheet + nền), parts đã cắt trong suốt, LOG/VERSIONS/README, dữ liệu BVH mocap; loại mọi file .mp4, preview và __pycache__.
