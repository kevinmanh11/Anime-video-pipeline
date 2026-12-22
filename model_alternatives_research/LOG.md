# LOG — Model tốt hơn/nhanh hơn AniSora

## 2026-12-19 18:51 (Asia/Saigon)

1. Steven hỏi còn repo/model nào tốt hơn hoặc nhanh hơn AniSora không, dặn tìm trên Threads và Facebook.
2. Tra bộ nhớ: mốc AniSora molab 30 giây/clip 832×480, balanced40 960×544, chất lượng 1280×720 151 giây; LTX từng dừng để chuyển AniSora; FreeVideo chậm.
3. Tìm Threads và Facebook nhiều vòng (AniSora, AniMatrix, AnimeGen, LTX-2.5, FastH3/pi-H3, Helios, Kling/Seedance). Kết quả social: Threads có bài AniMatrix của Yi (@haoyi.im, 2026-05-07) và bài cảnh báo AnimeGen hỏng 9/18 clip (@rea_startups, 2026-12-09); Facebook nhóm ComfyUI chủ yếu bàn LTX-2.5/H3 turbo, ít benchmark anime. Phần lớn bài social là demo quảng bá nên đối chiếu thêm benchmark web độc lập.
4. Ứng viên local nhanh hơn: FastH3 V2 (PRO 6000: 13,5 giây/480p, 36,5 giây/768p, hãng công bố), pi-H3 1.5 (4090: 11–18 giây/clip 5 giây; PRO 6000: 10 giây video trong 13–14 giây, chất lượng nháp), LTX-2.5 distilled (5090 ấm máy 24,1 giây/1280×704), Helios-Distilled (19,5 FPS H100 ở 384×640, rủi ro chất lượng/i2v).
5. Loại AnimeGen-I2V (chậm ~150 giây/720p trên 5090, bóng ma, hỏng nhiều), AniMatrix (chưa có weights công khai tính đến 2026-12-19), MAGI-2 Preview open (18–32 phút/clip trên PRO 6000). Cloud Kling/Seedance/MAGI-2/Wan 3.0 tốt hơn nhưng tốn tiền theo clip, không phải repo local.
6. Giới hạn: chưa A/B trực tiếp model nào với AniSora trên cùng ảnh khóa anime; số FastH3 là hãng công bố; chưa cài/tải model nào.
7. Kết quả: `RESEARCH_vi.md` cùng thư mục, kèm kế hoạch A/B 4 model trên molab chờ Steven chọn.

## 2026-12-19 18:54 (Asia/Saigon) — Wan Animate

1. Steven hỏi tiếp "Wan animate thì sao".
2. Tra bộ nhớ: Steven coi trọng động tác tự nhiên có trọng lượng/quán tính và từng yêu cầu chuyển động tham chiếu; mocap cũ đã lưu trữ.
3. Tìm web + Threads/Facebook: Wan Animate 2 (8/2026, Apache-2.0) chép chuyển động từ video lái sang ảnh nhân vật, không trích skeleton; distilled đo RTX 5090 khoảng 89 giây/clip 3,4 giây 480×848, RTX 5080 16 GB khoảng 166 giây; test 20 tình huống khó đạt 9, một phần 8, hỏng 3. Facebook nhóm ComfyUI có workflow Wan Animate 2 và Viggle Animate H3.
4. Phát hiện thêm Viggle-Animate (H3 finetune thay nhân vật, 26 giây/clip 124 frame trên B200, cần 96 GB bf16, có ComfyUI int8 21 GB, giấy phép H3).
5. Kết luận ghi vào RESEARCH_vi.md: Wan Animate chậm hơn AniSora, khác loại việc, hợp shot kiếm khách một mình khi có video lái tốt, không hợp cảnh Bạch Đằng. Chưa cài/chưa test, chờ Steven chọn.

## 2026-12-19 18:57 (Asia/Saigon) — So với Veo 3

1. Steven hỏi thật so sánh các model này với Veo 3 của Google có khập khiễng không.
2. Kiểm tra số liệu tháng 12/2026: Veo 3.1 clip 4/6/8 giây, tới 4K, âm thanh gốc, 3 ảnh tham chiếu, Standard 0,40 USD/giây; Artificial Analysis Elo 962 hạng 35, dưới MiniMax H3 open weights 1161. Flagship Google hiện tại là Gemini Omni Flash 1.2 Elo khoảng 1148–1152.
3. Kết luận ghi vào RESEARCH_vi.md: AniSora đấu Veo về độ thật/âm thanh thì khập khiễng; FastH3/H3 đấu Veo 3.1 tháng 12/2026 thì không, thậm chí có lợi thế. Chưa mua/chưa test Veo.

## 2026-12-19 18:59 (Asia/Saigon) — Gemini Omni Flash 1.2

1. Steven hỏi so với Omni 1.2 Flash thì sao.
2. Kiểm tra: clip 3–15 giây, 720p native, âm thanh gốc, 6 ảnh tham chiếu, khóa đầu-cuối 3–10 giây, sửa bằng hội thoại, khoảng 0,07 USD/giây 720p; Elo T2V khoảng 1151–1152 ngang H3 1159–1164, I2V khoảng 1086 dưới H3 1133–1134; LTX-2.5 Elo khoảng 939.
3. Kết luận ghi vào RESEARCH_vi.md: Omni là đối thủ thật, đáng A/B một clip khoảng 0,70 USD, chưa có lý do bỏ local. Chưa mua/chưa test.

## 2026-12-19 19:08 (Asia/Saigon) — Steven gửi clip Omni Flash Bạch Đằng

1. Steven upload clip tạo bằng Omni Flash: 8,04 giây, 1280×720, 24 fps, 192 frame, có audio AAC (mean -22,4 dB, max -4,1 dB).
2. Harbor trích contact sheet 2 fps tại output/omni_bach_dang_contact.png và tự xem: đầu rồng/cọc gỗ/nền giữ nhất quán tốt, thuyền nhỏ đổi vị trí, tên lửa và cháy buồm rõ, câu chuyện dễ hiểu trong một shot.
3. Lỗi còn: tàu lớn đã ở gần/mắc cọc ngay từ đầu chứ không đi từ xa lại, mũi tàu không xoay trái rõ, người trên tàu lớn gần như đứng yên và không thấy nhảy xuống nước, buồm cháy có morph/sập, số thuyền nhỏ thay đổi, vài vệt sáng lấp lánh lạ ở góc dưới phải.
4. Chấm khắt khe: câu chuyện 8,5/10, hình/nền 9/10, consistency 8,5/10, chuyển động nhân vật 6,5/10; tổng thể tốt hơn bản AniSora Bạch Đằng trước (consistency 7, chuyển động 6) ở độ ổn định hình, nhưng chưa đạt kịch bản đầy đủ của Steven.

## 2026-12-19 19:11 (Asia/Saigon) — Steven gửi clip Omni đấu kiếm/gậy

1. Steven upload clip thứ hai: 6,04 giây, 1280×720, 24 fps, 144 frame, có audio (mean -21,1 dB, max -0,7 dB). Harbor trích contact sheet 3 fps tại output/omni_fight_contact.png.
2. Biên đạo rõ nhịp: lính lao đâm kiếm, bà lão đỡ gậy; cận cảnh speed-line bà cúi né kiếm rồi chọc gậy vào thân lính tóe tia lửa; tách ra, chạm kiếm-gậy, cùng giơ vũ khí, lính nhảy bổ chém từ trên xuống và bà giơ gậy đỡ.
3. Nhân vật/giáp/mặt giữ nhất quán tốt, đúng một kiếm một gậy phần lớn clip, grip hợp lý, camera biết cắt cận cảnh. Lỗi: độ dài/hình gậy thay đổi, kiếm ngắn/dây đỏ xuất hiện thêm ở vài đoạn, chân trượt và vị trí reset, bà lão phần lớn đứng một chỗ, cú nhảy cuối treo lơ lửng không có tiếp đất/kết thúc, vệt sáng lấp lánh góc dưới phải.
4. Chấm khắt khe: hình 9/10, consistency 8,5/10, biên đạo 8/10, trọng lượng/quán tính 7/10, camera 8/10, tổng khoảng 8,2/10 — hơn rõ bản AniSora rừng trúc 6,5–6,8/10.

## 2026-12-19 19:29 (Asia/Saigon) — Chi phí/thời gian Omni của Steven

1. Steven cho biết clip đấu kiếm/gậy tốn 10 credit, chờ 5 phút, chỉ từ prompt chi tiết do ChatGPT tạo, không dùng ảnh đầu.
2. Đối chiếu giá Flow tháng 12/2026: Omni Flash 1.2 niêm yết 3 credit/giây ở 720p (clip 6 giây = 18 credit) và 1 credit/giây ở 360p; mọi tài khoản có 50 credit/ngày không cộng dồn, Pro Việt Nam 489.000đ/tháng thêm 1.000 credit/tháng, Ultra 5x 2.250.000đ thêm 10.000. Mức 10 credit của Steven rẻ hơn giá niêm yết 720p, có thể do cài đặt/khuyến mãi/tài khoản.
3. Tính theo mức Steven: 50 credit miễn phí/ngày = 5 clip/ngày; Pro dùng hết cả credit ngày lẫn tháng khoảng 2.500 credit/tháng = 250 clip. Đánh đổi chính là chờ 5 phút/clip, chậm khoảng 10 lần AniSora 30 giây, đổi lấy chất lượng đấu nhau khoảng 8,2/10 so với 6,5–6,8 local.
4. Bài học: prompt chi tiết theo nhịp là yếu tố quyết định; Harbor có thể viết prompt kiểu đó kèm ảnh khóa/tham chiếu cho shot hero Omni, local dùng quét nháp/retake.

## 2026-12-19 19:33 (Asia/Saigon) — Đính chính credit Omni

Steven đính chính clip đấu kiếm/gậy tốn 18 credit, không phải 10. Mức này khớp giá niêm yết Flow 3 credit/giây × 6 giây ở 720p. Tính lại: 50 credit miễn phí/ngày làm được 2 clip 6 giây (36 credit, dư 14) hoặc 1 clip 10 giây (30 credit, dư 20); gói Pro dùng hết credit ngày + tháng khoảng 2.500 credit/tháng tương đương khoảng 138 clip 6 giây. Kết luận không đổi: Omni đáng cho shot hero, local thắng quét nháp/retake.

## 2026-12-19 19:34 (Asia/Saigon) — Chốt hướng local đạt mức Omni

1. Steven nói rõ: muốn local đạt mức như clip Omni, không phải dùng Omni. Harbor ghi vào MEMORY.md mục Preferences và viết kế hoạch LOCAL_OMNI_LEVEL_PLAN_vi.md.
2. Cơ sở: H3 open weights Elo T2V ~1159–1164 ngang Omni ~1151, I2V ~1134 hơn Omni ~1086; FastH3 V2/QAD-v2 trên RTX PRO 6000 khoảng 13,5 giây/clip 480p và 36,5 giây ở 1344×768 kèm âm thanh; H3 có T2VA/I2VA/FL2VA/Ref2VA và prompt shot/cut theo timestamp.
3. Pipeline: kịch bản theo nhịp → ảnh khóa + tham chiếu nhân vật → FastH3 quét seed → final H3/FastH3 1344×768 → QC contact sheet + retake miễn phí → RIFE/upscale/Foley; Wan Animate cho đòn khó cần video lái.
4. Thí nghiệm đầu: A/B cùng cảnh lính đấu bà lão 6 giây, ba biến thể FastH3 text-only, H3 Ref2VA + ảnh khóa, AniSora mốc cũ; mục tiêu tổng ≥8,2. Chưa cài FastH3, chờ Steven duyệt và gửi prompt gốc nếu còn.

## 2026-12-19 19:35 (Asia/Saigon) — Mục tiêu 10 phút/ngày

Steven nêu mục tiêu một clip dài 10 phút mỗi ngày. Harbor tính: 600 giây = 100 shot 6 giây; FastH3 1344×768 render 1 lần khoảng 73 phút, retake 3 lần khoảng 3,6 giờ, 5 lần khoảng 6,1 giờ; quét nháp 832×480 retake 5 lần khoảng 2,2 giờ. Omni cần 1.800 credit/ngày chưa retake và chờ tuần tự khoảng 8,3 giờ, không khả thi. Ghi vào MEMORY.md và LOCAL_OMNI_LEVEL_PLAN_vi.md; nút thắt là pipeline batch/QC/nhất quán 100 shot, chưa cam kết đạt được trước khi A/B FastH3.

## 2026-12-19 19:36 (Asia/Saigon) — Clip mẫu H3 cho Steven xem trước

Steven hỏi có clip hoàn thiện xem trước không. Harbor tải clip mẫu anime sword fight của ToonBee (H3 Max 768p, từ một ảnh tĩnh, prompt chi tiết theo nhịp) về output/h3_anime_warrior_sample.mp4: 5,18 giây, 1344×768, 24 fps, có audio. Tự xem contact sheet: nhân vật/trang phục giữ tốt, rút kiếm, lao tới, chém cây pha lê, nhảy lên cành, camera đổi góc; nét anime đẹp nhưng hơi 3D/cel, đánh một mình với vật thể chứ chưa phải đấu hai người. Đây là clip mẫu của bên thứ ba, không phải render local của Harbor.

## 2026-12-19 19:41 (Asia/Saigon) — Gói A/B sẵn sàng + đính chính hai checkpoint

1. Sau khi Steven xem clip mẫu H3 và chưa chọn bước tiếp, Harbor chuẩn bị trước gói A/B để Steven duyệt là chạy ngay, chưa cài/chưa tải gì.
2. Kiểm tra model card chính thức phát hiện đính chính quan trọng: FastH3 V2/QAD-v2 chỉ chưng cất text-to-audio-video (FL2VA/Ref2VA không thuộc mục tiêu chưng cất); đường ảnh tham chiếu là checkpoint riêng FastH3-Omni NVFP4 QAD Comfy (Ref2VA). Sampler shift cũng khác: V2 video 10/audio 3, Omni 12/3, cả hai 8 bước CFG 1.
3. Dung lượng: hai diffusion 13,6 + 13,77 GB, dùng chung encoder NVFP4-AWQ 15,69 GB + video VAE FP16 5,21 GB + audio VAE 0,61 GB = khoảng 48,9 GB cả hai đường, 35,27 GB chỉ Ref2VA. Cần ComfyUI ≥0.36.0 có node H3 gốc; script cài phải kiểm tra đĩa molab trước (AniSora đang chiếm ~37 GB).
4. Viết AB_TEST_PACK_vi.md: prompt dựng lại từ clip Omni lính đấu bà lão (thay bằng prompt gốc nếu Steven còn), quy trình 4 seed text-only + 4 seed Ref2VA + mốc AniSora, chấm mù cùng thang 8,2, đo tỉ lệ take đạt và thời gian ấm máy để quyết bài toán 10 phút/ngày, kèm tiêu chí dừng/đi tiếp.

## 2026-12-19 19:48-19:53 — Steven duyệt thử FastH3, yêu cầu molab MỚI
- Steven: "Thử đi làm thế nào mà có kết quả tốt nhất là được khống chế thời
  gian", rồi "tắt phiên molab đang chạy đi và mở một phiên mới để tránh dính
  12 tiếng". Harbor mở lại notebook cũ anisora-v32 để tắt phiên — Steven phản
  đối ("Sao cứ mở lại ani sora thế", "Đã bảo là mở một cái MoLab mới rồi mà").
  Đã sửa: bỏ hẳn notebook cũ, chỉ tạo notebook mới tên fasth3-ab, GPU RTX PRO
  6000. Bài học: Steven nói molab mới là tạo mới, không tái dùng notebook cũ.
- Chuẩn bị trong lúc chờ: script `setup_fasth3_molab.py` (tái dùng khung
  AniSora: preflight, venv, tải HF resume, ComfyUI API; graph FastH3 tự điền
  input node theo object_info để tránh đoán tên field; V2 shift 10/3
  res_multistep, OmniRef shift 12/3 euler, 8 bước, VSA keep 10). Dry-run OK:
  5 file 48,9 GB. File shared lấy từ FastVideo/FastH3-Omni-Comfy (đã xác minh
  qua HF API: encoder 15,69 + video VAE fp16 5,21 + audio VAE 0,61 GB).
- Ảnh khóa mới `assets/duel_key1.png` (1344x768, lính giáp kiếm đỏ vs bà lão
  gậy rừng trúc, đúng 1 kiếm 1 gậy, toàn thân) để chạy i2v/ref thay vì chỉ
  text — đường chất lượng cao nhất mà vẫn khống chế thời gian.
- 20:03 lỗi setup lần đầu: script thiếu tiền tố `diffusion_models/` cho file
  V2 trong repo HF nên verify_hf_files dừng trước khi tải. Browser worker xác
  minh đường dẫn thật, sửa 1 dòng trên molab, chạy lại setup lúc ~20:05.
  Đã sửa cả bản local. Upload đủ 3 file đúng tên gốc. GPU RTX PRO 6000
  Blackwell Server Edition 96GB xác nhận.
- 20:47 phát hiện lỗi vận hành: cell setup chạy lại thực ra CHƯA chạy (nút
  play vàng stale), fasth3_workspace chỉ 43M (.venv), không tiến trình
  setup/pip/hf, không hết đĩa. Mất ~42 phút chờ oan. Bài học: kiểm chứng cell
  đã chạy thật bằng terminal ps/du ngay sau khi bấm, không tin viền vàng.
  Đã yêu cầu bấm chạy lại ngay + theo dõi terminal.
- 20:48-20:53 setup chạy thật xong trong 5 phút 41 giây: ComfyUI sẵn sàng
  127.0.0.1:8188, PyTorch 2.16.0+cu132, CUDA True, RTX PRO 6000 Blackwell.
  5 file model tải xong (V2 13,61GB lúc 20:52:01, OmniRef, encoder, VAEs
  xong 20:53:33). Bắt đầu render i2v seed 1-4 cảnh bà lão.
- 20:55 render i2v seed1 lỗi HTTP 400: BlockSparseAttention thiếu input bắt
  buộc sink_conditioning. Sửa: truyền sink_conditioning=exact_kv_and_rows
  (mặc định của ComfyUI) vào node sparse attention, render lại.
- 21:00 render lỗi tiếp: BlockSparseAttention cần input selection dạng
  DynamicCombo (method vsa + keep_percent nằm trong selection), script truyền
  phẳng nên bị bỏ. SigmaShift đúng tên shift_video/shift_audio. Sửa selection
  theo object_info; nếu 1 lần sửa không qua thì bỏ node sparse, render không
  VSA để khống chế thời gian.
- 21:07 clip đầu xong: fasth3_i2v_seed1 render 80 giây (gồm nạp model),
  seed2 65 giây, 1344x768 141 frame 24fps có VSA. Đang render seed3-4,
  tiếp ref 1-2 và Bạch Đằng 11-12.
- 21:10 batch i2v xong 4/4, tải về zip 45,8MB, giải nén clips/.
  Render: seed1 80s, seed2-4 mỗi clip 65s (1344x768, 141 frame, 24fps,
  5,875s, có audio). Tự xem contact sheet 3fps: cả 4 clip đều dùng được,
  đủ nhịp lao đâm -> đỡ gậy tóe lửa -> cận cảnh speed lines -> tách ra ->
  nhảy chém, bà lão giơ gậy đỡ, tiếp đất bụi đất. Nhân vật/trang phục/vũ khí
  nhất quán, đúng 1 kiếm 1 gậy. Lỗi nhẹ: cận cảnh nền đổi, độ dài gậy dao
  động, chân trượt nhẹ. Chấm: hình 9, nhất quán 8,5, biên đạo 8,5,
  trọng lượng 7,5, camera 8,5 -> tổng ~8,4/10, ngang/nhỉnh hơn Omni 8,2.
  Seed1 cận cảnh mặt lính đẹp nhất, seed4 biên đạo rõ nhất.
- 21:18-21:19 batch ref xong 2/2 (65s, 60s), tải về zip 10,3MB.
  Tự xem: biên đạo đủ nhịp nhưng nhân vật bị vẽ lại (giáp bạc + mũ, bà lão
  áo tím/nâu, thêm kiếm đeo hông), phong cách phẳng hơn i2v. Chấm ~7,8/10.
  Kết luận: i2v từ ảnh khóa giữ nhân vật tốt hơn ref cho cảnh này.
- 21:23 batch Bạch Đằng xong 2/2 (seed11 70s, seed12 65s), tải về zip
  17,7MB. Tự xem: thuyền lớn tiến lại gần, cung thủ bắn tên lửa vòng cung,
  buồm cháy lan, đầu rồng rõ và lớn dần, thuyền nhỏ đổi vị trí. Chưa thấy
  người nhảy xuống nước rõ; lửa buồm hơi đều dạng lưới. Chấm ~8,5/10.
- Tổng kết A/B 8/8 clip: i2v bà lão ~8,4 (4/4 dùng được), ref ~7,8,
  Bạch Đằng i2v ~8,5 (2/2 dùng được). Render ấm 60-70s/clip 5,875s
  1344x768 kèm audio. Đạt mốc Omni 8,2. Tắt lịch báo mỗi phút.
- 21:30 chuẩn bị sẵn PIPELINE_BATCH_10MIN_vi.md từ số đo thật A/B (render ấm
  65s/clip thay số hãng 36,5s; i2v 6/6 take dùng được; 102 shot cho 10 phút,
  ~1h50 render 1 lượt, ~2h24 với retake 1,3x). Chưa chạy gì thêm, chờ Steven
  chọn dựng pipeline hay test cảnh khó.
- 23:11 Steven chốt test giảm thời gian render không mất chất lượng:
  A) song song 2 luồng ComfyUI (8188/8189) seed21/22 so baseline 130s/2 clip;
  B) shot dài 243 frame ~10,1s seed23 so 130s/11,75s. Kiểm tra session
  fasth3-ab còn sống trước, chết thì tạo notebook mới fasth3-speed.
- 23:16 test B shot dài xong: seed23 243 frame (~10,1s) render 135,5s,
  chậm hơn theo giây video (13,4s render/giây) so clip 141 frame
  (11,1s render/giây). Shot dài không giảm thời gian. Tiếp test A song song.
- 23:24 test A song song xong: seed21@8188 105,6s, seed22@8189 150,7s
  (gồm load lạnh), tổng 151,2s/2 clip so tuần tự 130s. Song song chậm hơn
  do tranh chấp GPU. Kết luận: tuần tự 141 frame 65s/clip vẫn nhanh nhất;
  shot dài và song song đều không giảm thời gian.
- 23:42 Steven chốt test 480p + upscale: render seed31 832x480 length141
  so mốc 1344x768 65s, tải về upscale lanczos 1344x768 so chất lượng.
- 23:43 test 480p xong: seed31 832x480 render 25,4s so 65s ở 1344x768
  (nhanh 2,6 lần). Upscale lanczos lên 1344x768 mất 8,2s CPU local.
  Tổng 33,6s/clip, tỉ lệ render/video ~5,7 lần. Chất lượng contact sheet
  gần bản gốc, nét mềm hơn nhẹ khi soi kỹ. AI upscale chưa test.
- 23:50 clip 20s 480p xong: seed32 481 frame render 100,5s (5,0 lần độ
  dài), không lỗi giới hạn độ dài. Upscale lanczos đo kèm khi giao.
- 2026-12-20 00:0x Steven nhận xét clip 20s seed32 "Nhịp độ chậm quá".
  Chuẩn bị sẵn PROMPT_20S_NHIP_DAY_vi.md: prompt viết riêng cho 20 giây
  với 12 nhịp đánh nối nhau (~1,6s/nhịp, cấm đứng chờ/vòng quanh),
  thông số dự kiến giống seed32 (i2v duel_key1, 832x480, 481 frame,
  seed33, kỳ vọng ~100s render + ~26s upscale). Kèm phương án so sánh
  3 clip 5,875s nối nhau (~76s render cho 17,6s phim, nhịp đã chứng
  minh ở seed1-4) so với 1 clip 20s một mạch (100,5s). Chưa render,
  chờ Steven chốt hướng.
- 00:06 song song 2 clip 20s nhịp dày seed33/34: tổng 211,3s so tuần tự
  ước 201s, song song vẫn chậm hơn, không lợi throughput. Upscale cả hai.

## 2026-12-20 07:18-07:21 (Asia/Saigon) — Steven chốt test pi-H3 1.5, notebook MỚI
- Steven: "Thử mô hình pi h3 xem", rồi "Mở ở sidechat khác đi", rồi
  "Mở notebook mới nhé. Shutdown các notebook còn đang mở". Đây là xác nhận
  cài/tải pi-H3 trong notebook mới (không tái dùng fasth3-ab), đồng thời tắt
  các notebook molab đang mở.
- Hệ quả notebook mới: không còn encoder/VAE dùng chung của fasth3-ab, nên
  tổng tải ~42,1 GB (base FL2VA int8 convrot 20,97 + adapter DWD 4-step
  pi_h3_1_5_4step_dwd_adapter_int8_convrot 2,19 + encoder NVFP4-AWQ 15,69 +
  video VAE int8 convrot ~2,6 + audio VAE fp32 0,61), thay vì ~23,2 GB nếu
  cài đè lên fasth3-ab.
- Đối chiếu docs chính thức Lakonik/ComfyUI-piFlow docs/piH3.md: pi-H3 1.5
  DWD 4-step, sigma shift 12/3, pi-Flow Scheduler max_raw_t=1.0,
  final_step_size_scale=0.5, euler, DWD Decode bỏ VAE decoder; sparse
  attention khuyến nghị Spark-Attn, trên ComfyUI >=0.48 thay node Spark-H3
  riêng bằng Model Sparse Attention tích hợp method=spark-attn. Prompt phải
  chi tiết đúng format H3 (dùng lại prompt bà lão của FastH3).
- Viết setup_pih3_molab.py từ khung setup_fasth3_molab.py đã chạy thật:
  ComfyUI v0.49.0 + PyTorch cu130, clone ComfyUI-piFlow vào custom_nodes,
  tải 5 file HF resume được, graph tự dò tên node adapter/scheduler/DWD và
  input thật qua /object_info (không đoán tên field). Dry-run local OK:
  đúng 5 file 42,1 GB, không cài/tải gì ở máy Harbor.
- Kế hoạch đo: cùng ảnh khóa assets/duel_key1.png, length 141, seed 31:
  832x480 trước (so FastH3 25,4s render + 8,2s upscale), rồi 1344x768
  (so FastH3 65s, ~8,4/10), thêm 832x480 seed 32 để có số ấm máy. Ghi thời
  gian thật từng clip, tải về clips/, tự xem contact sheet chấm khắt khe.
- 07:29 Steven bổ sung: "Thử 2 bước và 4 bước". Script cập nhật: tải thêm
  adapter DWD 2-step pi_h3_1_5_2step_dwd_adapter_int8_convrot (+2,19 GB,
  tổng ~44,2 GB), thêm --steps 2|4 (adapter + pi-Flow Scheduler cùng số
  bước; max_raw_t=1.0, final_step_size_scale=0.5 giữ nguyên cho cả hai theo
  docs pi-H3 1.5). Ma trận render chốt lại, cùng ảnh khóa/prompt/length 141/
  seed 31: 4-step 832x480, 4-step 1344x768, 2-step 832x480, 2-step
  1344x768, rồi 4-step 832x480 seed 32 lấy số ấm máy. Lỗi khi vá script:
  thay chuỗi hai lần tạo "ADAPTER_FILES[steps]S[steps]" gây SyntaxError,
  đã sửa và dry-run lại OK (6 file 44,2 GB).
- 07:48 Steven: "Xong cái nào show cho tôi cái đó". Đổi cách giao: mỗi clip
  render xong tải riêng clip đó về và báo mốc ngay để Harbor gửi Steven xem,
  rồi tự render tiếp clip sau, không chờ đủ 5 clip mới giao một cục.
- 07:51 Steven: "Pair an agent và check luôn đi". Harbor cài uv/uvx vào
  workspace/tools/uv-venv (uvx 0.14.0), tải sẵn marimo và kiểm tra
  `marimo pair --help`/`pair prompt --help` (pair prompt --url --with-token,
  pair list/execute --notebook). Đã yêu cầu phía trình duyệt mở
  Actions -> Pair an agent trong pih3-15, gửi token pair về nội bộ và báo
  trạng thái shutdown/GPU/setup/render ngay; setup/render trong trình duyệt
  vẫn chạy tiếp song song.
- 07:52 mốc từ molab: lúc bắt đầu Running=0, không có notebook cũ nào đang
  chạy để shutdown. Notebook mới pih3-15
  (https://molab.marimo.io/notebooks/nb_pq8iNGUgRanB3NEn9bct6B), 4 CPU /
  32 GiB / RTX PRO 6000 Blackwell 97887 MiB. Upload script bản mới 40940
  byte (phía molab đã vá lỗi quote trong node_info) + duel_key1.png.
  Setup bản cũ 5 phút 28 giây (00:29:44-00:35:12 UTC) + bản mới 14 giây
  tải adapter 2-step. Render DENSE (ComfyUI không có ModelSparseAttention
  nên không dùng được spark-attn tích hợp; chưa cài Spark-H3 riêng).
  Cả 5 clip xong, length 141, seed 31 trừ clip cuối:
  a) 4-step 832x480: 65s (clip đầu, gồm nạp model lạnh)
  b) 4-step 1344x768: 55s
  c) 2-step 832x480: 20s
  d) 2-step 1344x768: 30s
  e) 4-step 832x480 seed32: 25s (ấm máy)
  So FastH3: 1344x768 65s, 832x480 25,4s render. pih3_clips.zip
  27.428.451 byte (5 mp4 + 5 graph + setup_state) đã tải phía trình duyệt,
  đang tải riêng từng mp4 để giao Steven xem từng clip và chấm chất lượng.
  Pair an agent: hộp thoại đang mở chờ kết nối, lệnh
  uvx marimo@latest pair prompt --url https://sb-e567edd53e21866c.sb.molab.run/
  --notebook nb-ftsn8hwfnrz5t9nq --with-token; token trong UI bị che
  (********2d02), phía trình duyệt không trích xuất token rõ, cần Steven
  copy token từ hộp thoại nếu muốn Harbor pair tiếp.
- 07:56 clip về tay Harbor: giải nén pih3_clips.zip vào clips/ (5 mp4 +
  graph + setup_state), ffprobe xác nhận cả 5 đều 5,875s, 24fps, có audio,
  đúng độ phân giải. Tự xem contact sheet 3fps từng clip, chấm khắt khe:
  * 4-step 1344x768 seed31 (55s): ~8,3/10. Đủ nhịp lao đâm, đỡ gậy tóe
    lửa, cận cảnh gậy chọc giáp, tách ra, nhảy bổ, bà lão giơ gậy đỡ,
    tiếp đất bụi đất. Đúng 1 kiếm 1 gậy, nhân vật/trang phục nhất quán.
    Trừ: mặt lính bị cắt ở cận cảnh, độ dài gậy dao động. Ngang ngửa
    FastH3 8,4 nhưng nhanh hơn 65s -> 55s.
  * 2-step 1344x768 seed31 (30s): ~8,0/10. Đủ nhịp, có lóe sáng khi
    chạm đòn nhảy chém. Trừ: vệt ngang artifact ở đoạn cận cảnh, kiếm
    ngắn lại thành dao găm trong cận cảnh, tóc bà lão phát sáng 1 frame.
    Nhanh hơn FastH3 768p khoảng 2,2 lần, chất lượng nháp tốt.
  * 4-step 832x480 seed31 (65s lạnh): ~8,1/10. Bà lão mờ/bóng ma ở
    frame bị đâm, đầu lính bị cắt cận cảnh.
  * 2-step 832x480 seed31 (20s): ~7,8/10. Vệt ngang + bóng ma rõ hơn.
  * 4-step 832x480 seed32 (25s ấm): ~8,3/10, đẹp nhất ở 480p, cận cảnh
    speed lines + tóe lửa rất tốt, ngang FastH3 480p 25,4s về tốc độ.
  Kết luận tạm: 2-step 768p 30s là đường quét nháp/retake nhanh nhất còn
  dùng được; 4-step 768p 55s tiệm cận chất lượng FastH3. Cả hai còn chạy
  dense, chưa Spark-Attn nên chưa phải tốc độ tối đa của pi-H3.
- Lỗi setup phía molab và cách sửa: (a) ComfyUI-piFlow không nạp vì
  torch 2.16 bỏ torch.jit.script (gmflow.py:11), vá shim identity;
  (b) node_info() không URL-quote tên node có dấu cách nên báo thiếu
  'Load LakonLab Adapter' — đã đồng bộ sửa quote vào setup_pih3_molab.py
  local và py_compile OK; (c) không có ModelSparseAttention nên fallback
  dense. Notebook pih3-15 không shutdown, hộp thoại Pair an agent còn mở.
- 08:06 Steven chon: "Cai Spark-Attn test tiep cho nhanh hon nua".
  Doi chieu docs piH3.md + huong dan sparse attention ComfyUI 0.48:
  node hien thi "Model Sparse Attention" nhung class that la
  BlockSparseAttention (ten cu) — script chi tim ModelSparseAttention
  nen truot node va chay dense. FastH3 tung dung BlockSparseAttention
  chay duoc tren cung ComfyUI. Da va setup_pih3_molab.py: thu
  BlockSparseAttention truoc, method=spark-attn, verbose=True de log
  xac nhan sparse that, them --label-suffix. Ke hoach render lai cung
  seed: 4-step 1344 seed31, 2-step 1344 seed31, 4-step 832 seed32,
  2-step 832 seed31, suffix _spark, so voi dense 55/30/25/20 giay.
  Neu built-in spark-attn loi/khong co: cai standalone Spark-H3 0.2.1
  linux sm120 cu130 vao custom_nodes + install.py + restart ComfyUI,
  node MiniMax H3 Spark Attention mode speed.
- 08:12 trang thai Spark: upload script va 08:06, ComfyUI van chay
  (1149 node, BlockSparseAttention co that), khong restart. Clip _spark
  dau tien bat dau 08:07:40 nhung loi sau 5,39 giay:
  BlockSparseAttention.execute() thieu doi so 'selection' du graph gui
  selection={'method':'spark-attn','keep_percent':20.0} — format
  DynamicCombo long dict sai. Dang doc source node tren molab de va;
  Harbor goi y format phang "selection":"spark-attn" +
  "selection.keep_percent":20.0 va da dong bo vao script local.
  Luu y min_tokens mac dinh 12288 co the fallback dense o sequence
  ngan, can doc verbose log.

- 2026-12-20 08:11-08:12 Steven yeu cau nghien cuu tiep model khac + ban
  distilled/quantized, so voi FastH3/pi-H3, roi siet: "Phai free va open
  source nhe". Da tra web: FastPAN2 (Apache-2.0, 8 buoc, INT8 ComfyUI,
  arena thang FastH3 theo hang, khong audio, pop khung dau, chua do toc do
  card thuong), Cosmos3-Super-I2V-4Step (OpenMDW-1.1, #1 open I2V thang
  7/2026, 64B/FP8 ~93GiB sat tran PRO6000, latency suy ra chua do),
  Wan2.2 LightX2V/AniSora (Apache, FP8 nhanh hon FP16 9%, GGUF cham hon
  2-5%), LingBot MoE-DMD (Apache, 8 buoc, mien robot, 480p, khong audio),
  Helios-Distilled (Apache, 384x640), MAGI-2 Preview NVFP4 (Apache nhung
  18-32 phut/clip tren PRO6000), SANA-Video 2.5 few-step (chi T2V + dinh
  giay phep H3, loai), LTX-2.5/Phai-M1/Hunyuan/SkyReels (community license,
  loai theo chuan nghiem). Ket luan ghi vao RESEARCH_vi.md muc bo sung
  2026-12-20: chua model open source that nao chung minh tot hon
  FastH3/pi-H3 cho khoa anh + dau kiem anime + audio; FastPAN2 la ung vien
  test so 1 theo chuan moi. Chua cai/chua render model nao trong dot nay,
  cho Steven chon. Luu y FastH3/pi-H3 hien tai cung khong dat open source
  nghiem vi giay phep MiniMax H3 Community.

- 2026-12-20 08:13 Steven dinh chinh: "Bo qua doan giay phep di". Da xep lai
  khong loc giay phep trong RESEARCH_vi.md: 1) pi-H3 NVFP4 GPTQ + fused +
  Spark (12,5s/clip 5s 768p tren 5090 theo tac gia, PSNR 30,5-31,7dB so
  BF16; PRO6000 cung sm_120, rui ro cai tay tren molab Linux), 2) Phai-M1
  distilled INT8 (ho LTX 23,62s/clip 5s 1280x704 tren 5090, anime chua
  chung minh), 3) FastPAN2, 4) nhanh chat luong H3 8 buoc
  LightX2V/Acc PDD/DMAD chon mot. Chua cai/render, cho Steven chon.
- 08:14 clip Spark a xong: va format phang selection='spark-attn',
  selection.keep_percent=20.0 tren molab. 4-step 1344x768 seed31 render
  30 giay (08:13:46-08:14:16), dense truoc do 55 giay — nhanh hon 45%.
  Verbose: BlockSparseAttention sparse producer path 45124 tokens,
  start 0.0 end 1.0, sink exact_kv_and_rows, min_tokens 12288.
  Zip rieng 8.287.648 byte da tai ve, giai nen vao clips/.
- 08:16 clip Spark b xong: 2-step 1344x768 seed31 render 25 giay
  (08:15:21-08:15:46), dense 30 giay. Zip rieng 7.084.685 byte, giai
  nen vao clips/.
- 08:17 clip Spark c xong: 4-step 832x480 seed32 render 25 giay
  (08:16:47-08:17:13), bang dense 25 giay. Sparse chay that:
  17932 tokens > min_tokens 12288, khong fallback. O 832x480
  attention khong con la nut that nen Spark khong nhanh hon.
- 08:19 clip Spark d xong va tong ket: 2-step 832x480 seed31 render
  20 giay (08:18:11-08:18:31), bang dense 20 giay. Bang Spark vs dense
  cung seed/cau hinh: 4-step 1344: 30 vs 55 giay (-45%); 2-step 1344:
  25 vs 30 (-17%); 4-step 832: 25 vs 25; 2-step 832: 20 vs 20.
  Sparse chay that o ca hai do phan giai (45124 / 17932 tokens).
  Ket luan: Spark-Attn chi thang o 1344x768; o 832x480 attention khong
  con la nut that. Duong final 4-step 1344 Spark 30 giay/clip 5,875s
  ~8,3/10, nhanh hon FastH3 65 giay hon 2 lan o chat luong ngang ngua.
  pih3_spark_clips.zip 23.360.479 byte da tai ve. Notebook pih3-15
  khong shutdown, Pair an agent mo lai cho ket noi. Tat bao cao 20s.

- 2026-12-20 08:19 Steven hoi "Ho wan ko tot a". Da tra lai: Wan local chi
  toi 2.2, ban moi API-only; TI2V-5B NVFP4 toi uu van 50,83s/clip 3,38s
  tren 5090; H3 giu nhan vat/nhat quan tot hon Wan2.2 cung anh dau. Ket
  luan ghi RESEARCH_vi.md: Wan tot hang hai, chuyen gia anime (AniSora) +
  chep dong tac (Wan Animate), khong thay FastH3/pi-H3 lam may chinh.

- 2026-12-20 08:24 Steven hoi tu danh gia AniSora 30s so ho H3 cung khoang
  25-30s. Da xem lai contact sheet seed403 turbo30s (832x480 native,
  upscale 1280x720, 81 frame 16fps, 5,06s, khong audio) va pi-H3 Spark
  4-step 1344x768 30s (141 frame 24fps, 5,875s, co audio). Tu cham:
  AniSora tong the ~7,2/10 (net anime/nen ~8,2, bien dao phuc tap ~6,5),
  pi-H3 Spark ~8,3/10; chenh khoang 1,1 diem, pi-H3 con nhanh hon tinh
  theo giay phim (5,1x thoi gian thuc so 5,9x). Luu y khac canh, chua
  phai A/B cung anh khoa.
- 08:25 Steven chon test tiep pi-H3 NVFP4 GPTQ + fused kernel.
  Nguon: HF Maximilian228/MiniMax-H3-pi-H3-NVFP4-GPTQ (DiT 14,3 GB
  adapter 4-step merge san, DWD head 0,6 GB, encoder NVFP4 GPTQ
  16,4 GB; VAE goc Comfy-Org) + repo sergqwer/ComfyUI-MiniMax-H3-pi-H3-NVFP4
  (node H3 Fused Modulation (Spark), H3 Engine Options top-k
  0.05,0.05,0.10,0.10; installer Windows ghim ComfyUI v0.46.3,
  torch 2.13 cu130, Spark-H3 0.2.0). Tren molab Linux phai cai tay:
  clone node pack vao custom_nodes cua pih3-15 (ComfyUI v0.49,
  torch 2.16 cu132), cai Spark-H3 standalone ban linux sm120,
  tai 31,3 GB model, dung graph theo example workflow, render cung
  canh ba lao 1344x768 4-step seed31 length141 hai lan (compile +
  am may), suffix _nvfp4, so moc Spark INT8 30 giay.
- 08:29 cai xong NVFP4 tren pih3-15: clone node pack sergqwer vao
  custom_nodes (triton co san), Spark-H3 standalone 0.2.1
  linux-x86_64-sm120-cu130 install.py rc=0. Tai model: DiT NVFP4
  14.302.909.922 byte (33,2s), DWD head 642.352.928 (1,8s), encoder
  NVFP4 16.461.056.970 (33,6s), video VAE fp16 5.207.880.496 (12,5s).
  Dang restart ComfyUI xac nhan node roi render clip dau.
- 08:37 trang thai NVFP4: ComfyUI restart xong, node that
  H3EngineOptions, H3FusedModulationSpark,
  MiniMaxH3SparkAttentionSM120. Graph dung tu example workflow
  (1344x768 length141 seed31, top-k 0.05,0.05,0.10,0.10) nhung
  submit HTTP 400 missing_node_type: node subgraph hash trong
  workflow chua expand. Dang va converter; chua loi torch/Triton.
- 08:42-08:44 clip NVFP4 lanh xong: submit 08:42:43 sau khi va
  converter expand subgraph + fill widget inputs (enabled,
  dwd_gpu_pixels, topk_schedule, rowmax_amax). Render 82,3 giay
  (ComfyUI 80,74s), buoc 1 38,25s/it gom compile/nap, buoc sau
  4,88-5,65s/it. Log: Spark-H3 active SM120 47140 packed tokens,
  unexpected_fallbacks=[]. Zip 8.862.392 byte giai nen vao clips/.
- 08:48 clip NVFP4 warm that xong 28,1 giay (ComfyUI 27,70s; buoc
  4,99/4,88/5,12/5,26 s/it). Lan warm y het dau 4,0s do cache toan
  graph, da cache-bust ten anh. Chi nhanh hon Spark INT8 30 giay
  khoang 6%, xa so tac gia 12,5 giay/5 giay tren RTX 5090 (clip nay
  5,875 giay/141 frame). Dang render clip length 243.
- 08:52 clip NVFP4 10 giay dau tien xong 112,2 giay: buoc 1 compile
  shape moi 72,98s/it, buoc sau 8,52/9,36/9,51s/it. Render them clip
  10s warm that de co so cong bang so tac gia 27,5 giay.
- 08:56 molab mat kernel khi bam render clip 10s warm: Kernel not
  found, Try again 2 lan khong reconnect, sandbox scheduling lai.
  Chua xac nhan render da submit. Dang khoi phuc.
- 09:14 Steven chot: mo session moi tao notebook moi cho sach. Bo
  pih3-15 ket sandbox invalid response tu 08:56. Tao notebook moi
  pih3-nvfp4, cai lai stack NVFP4, render 10s fresh + 10s warm.
- 09:16 Steven mở side chat mới "pi-H3 NVFP4 notebook mới" để tiếp tục. Browser task cũ vẫn là task duy nhất tạo notebook pih3-nvfp4 (không tạo trùng); đã dặn chat cũ cập nhật status file + LOG và chuyển mọi mốc/clip sang chat mới. Lịch báo mỗi 20 giây đã chuyển đích sang chat mới và dry-run OK (changed=false, trạng thái cuối 09:14). Chưa xác nhận notebook mới tạo xong.
- 09:16 notebook moi pih3-nvfp4 da tao (nb_1GPQNMNMggyrQh8WdT32Zw),
  4 CPU/32GiB/RTX Pro 6000, dang Scheduling sandbox. Notebook cu
  pih3-15 bam Shutdown 2 lan khong an, van hien Running, khong xoa.
- 09:18 Steven gui video YouTube KqS_vNY26vQ (AI Ninja, MiniMax H3
  Pi-H3 Turbo, 214 giay): khuyen bo DWD adapter, dung Kijai LoRA da
  strip DWD ~500MB + VAE decode thuong, strength 2-step 0,85-0,90,
  bypass sparse khi 2-step, 4-step cho fast motion, manual sigmas,
  euler, 0,8-1MP; tac gia do 130s/clip 10s 0,88MP tren 5060 Ti 16GB.
  Doi chieu so do cua minh: DWD on dinh, khong thay contrast burn,
  NVFP4 warm 28,1s/clip 5,875s. Kijai LoRA dang A/B chat luong.
- 09:19 pih3-15 da shutdown xong. pih3-nvfp4 shutdown session mo lai
  session sach van invalid response: backend sandbox molab loi dien
  rong. Cho + reload dinh ky.
- 09:20 reload pih3-nvfp4 van invalid response, khong loi cap phat
  GPU/quota, header van RTX Pro 6000, notebook Running.
- 09:21 Steven tu thao tac tay tren trinh duyet rieng; tam dung
  reload/cai dat tu dong tranh gianh tay.
- 09:23 Steven tra quyen dieu khien trinh duyet. Kiem tra: pih3-nvfp4 da qua Scheduling sandbox, editor/cell da len, Reconnected, khong con invalid response, chi 1 o trong, GPU RTX Pro 6000 Blackwell. Dong cua so chat moi tranh gianh session, bao phia tu dong chay tiep cai sach stack NVFP4 + render 10s fresh/warm.
- 09:23 sandbox pih3-nvfp4 da len (Reconnected, cell hien), Steven
  tra quyen dieu khien. Bat dau cai sach stack NVFP4.
- 09:24 Steven chot quy tac: gap man hinh ket sandbox nhu vua roi thi tat di bat lai; 2 phut khong duoc thi mo trinh duyet bao Steven luon. Da ghi MEMORY.md + AGENTS.md va truyen cho phia tu dong.
- 09:24 quy tac moi Steven chot: molab ket Scheduling sandbox/invalid
  response thi tat di bat lai ngay, khong cho reload lau; 2 phut khong
  len cell thi bao ngay de mo trinh duyet cho Steven lam tay.
- 09:29 cai dat dang cho the phe duyet cua Steven, chua co output
  cell/tai model.
- 09:49 sandbox len nhung upload loi: setup input_grant_size_mismatch,
  anh stale_operation/widget Model not found. Cell setup chua chay,
  chua tai model. Thu widget moi, upload tung file.
- 09:51 upload xong setup 41.601 byte + anh 1.903.911 byte vao
  /marimo/, cell setup --start chay that (output ke hoach 44,2GB,
  VRAM 96GB, tao venv, dang pip install).
- 09:56 setup xong 5m21s rc=0, ComfyUI v0.49 san sang 127.0.0.1:8188,
  model nen pi-H3 tai xong. Cai tiep node sergqwer + Spark-H3 + NVFP4.
- 10:02 tai model NVFP4 xong, Spark-H3 SM120 san sang. Va
  torch.jit.script, restart ComfyUI, dung graph render 10s fresh.
- 10:04 render clip 10s fresh bat dau (length243 seed31, gom nap
  model + compile).
- 10:07 clip 10s fresh xong 144,2s (buoc 84,79/8,70/9,34/9,88 s/it,
  gom nap model + compile). Render warm cache-bust.
- 10:09 clip 10s warm xong 48,1s (buoc 8,66/8,50/9,33/9,42 s/it),
  cham hon so tac gia 27,5s tren RTX 5090. Tong ket NVFP4: warm
  5,875s 28,1s, warm 10,125s 48,1s tren PRO 6000.
- 10:20 Steven yeu cau render clip 2-step dai 10 giay. NVFP4 khong
  co duong 2-step (merge 4-step), dung DWD 2-step INT8 + Spark tich
  hop tren pih3-nvfp4, length243 seed31.
- 10:20 tong ket sau test NVFP4: quy doi 10 phut phim — 60 shot 10,125s x 48,1s
  = 48,1 phut render mot luot, retake x1,3 ~62,5 phut; 103 shot 5,875s x 28,1s
  = 48,2 phut, GPU nhu nhau, shot 10s giam anh khoa 103->60. Ban 2-step 25s
  ~8,0/10 chi nhanh hon NVFP4 ~11%, tiet kiem ~5,3 phut/10 phut phim, retake
  tang >12,4% la mat loi the — chi hop preview, chuan final NVFP4 4-step.
  Da cap nhat PIPELINE_BATCH_10MIN_vi.md muc 2026-12-20.
- 10:23 clip 2-step 10s dau xong 70s gom nap model INT8 (buoc
  23,47/12,70 s/it). Render warm.
- 10:25 clip 2-step 10s warm xong 30s (buoc 9,98/11,85 s/it), so
  NVFP4 4-step warm 48,1s. Chat luong tu cham ~7,8/10.
- 10:29 Steven chot A/B Kijai LoRA cuu 2-step: file Kijai/MiniMax-H3_comfy
  loras/pi-H3/minimax_pi_h3_1_5_2step_fl2va_pruned_rank_64_fp16
  ~582MB, strength 0,87, VAE decode thuong, bypass sparse.
- 10:37 clip Kijai dau xong 103,8s gom nap model, buoc dense
  26,58/28,56 s/it. Render warm.
- 10:39 Kijai warm xong 84,1s dense (buoc 25,66/29,17), cham hon
  DWD 2-step Spark 30s gan 2,8 lan; vet ngang het, chat luong ~8,0.
  Kijai chi thang chat luong, thua toc do khi bypass sparse.
- 11:02 Steven chot thu Kijai 2-step + bat Spark keep 20, mot bien.
- 11:09 Kijai+Spark clip dau 45,43s (buoc 10,72/10,74), sparse
  that. Loi validation extra_tokens va 0. Render warm.
- 11:11 Kijai+Spark warm script 40,1s / ComfyUI executed 45,49s
  (buoc 10,73/10,74, sparse 77728 tokens). Vet ngang het, ~8,0/10.
  So DWD+Spark 30s ~7,8 co vet, NVFP4 48,1s ~8,2.
- 11:15 Steven yeu cau nhap 1:1 clip 20s: thu 640x360 2-step DWD
  Spark length481, prompt nhip day 20s; >1,5 thi thu 512x288.
- 11:21 nhap 512x288 warm executed 17,41s/script 20s, ti le
  0,87-1,0:1 dat muc 1:1. 640x360 ti le 1,39:1.
- 11:28 tong ket sau nhap 1:1: cap nhat PIPELINE_BATCH_10MIN_vi.md
  muc Kijai+Spark + tang nhap, MEMORY.md va topic pipeline. Diem hoa
  von nhap: loai >18% shot (512) hoac >29% (640) moi tiet kiem GPU so
  voi final-only NVFP4 48,1 phut/10 phut; nhap khong du doan duoc loi
  can canh final. Kijai+Spark lay so bao thu 45,5s (executed) thay vi
  40,1s script khi ngan sach.
- 11:49 Steven yeu cau audit vi sao NVFP4 khong dat 12,5s tac gia:
  versions, length121 warm x2, tach encode/sampler/decode/save,
  fused fallback, GPU clock, NVENC neu save cham.
- 12:11 audit NVFP4: length121 warm executed 24,87/25,12s, sampler
  17,6s (4,4 s/it) da vuot tong 12,5s tac gia; overhead ~7,4s,
  save ~1s. GPU 100% clock 2422MHz, khong fallback/throttle.
  Chenh la toc do kernel/stack, khong phai overhead.
- 12:13 doi chieu sau audit: stack minh PyTorch 2.16.0+cu132,
  tac gia pin PyTorch 2.13+cu130, Spark-H3 binary linux sm120 cu130.
  ComfyUI blog: NVFP4 acceleration chi ho tro PyTorch cu130, sai ban
  sampling co the cham toi 2x — khop dung 25s vs 12,5s va sampler
  4,4 vs ~1,9-2,2 s/it. Gia thuyet chua chung minh (blog 2026-01,
  cu132 moi hon co the da ho tro): test mot bien venv rieng torch
  cu130, cung graph length121 warm x2, truoc khi ket luan phai
  Windows/5090. Nguon: blog.comfy.org NVFP4 optimizations.
- 12:17 Steven chot thu torch cu130 venv rieng, render audit 121
  warm x2. Tieu chi sampler ~2,2s/it la dung thu pham cu132.
- 12:58 Steven BO cu130: clip dau 93s sampler 4,31/4,50 s/it ngang
  cu132, gia thuyet sai torch cham 2x bi bac bo. Giu cu132 moc
  25s/clip 5s, 48,1s/clip 10,125s.
- 13:01 don cell pih3-nvfp4: 37 cell -> xoa 29 (11 code thu nghiem
  + 18 trong), con 8 cell stack NVFP4 cu132. Kernel/GPU song.
- 13:05 Steven chot thu duong tuong tac marimo khong ComfyUI,
  NVFP4 truc tiep, A/B length121 seed31.
- 13:12 download pih3-nvfp4.py 15121 byte ve local, 9 @app.cell
  (8 cell stack + header). Dang shutdown/xoa tren molab.
- 13:18 pih3-nvfp4 da download + xoa khoi molab, chi pih3-direct
  Running. Tiep tuc direct khong ComfyUI.
- 14:11 direct xong: warm tong 48,31/47,63s, sampler 20,89/20,73s,
  decode 19,27/18,67s, conditioning 6,5s. Cham hon ComfyUI 25s do
  overhead decode/conditioning, sampler gan ngang.
- 14:19 Steven chot tach phan DWD decode thanh code doc lap trong
  pih3-direct, khong chay ComfyUI; A/B length121 seed31, muc tieu
  decode <19s va tong warm gan moc ComfyUI 24,87/25,12s. Dang lam.
- 14:2x Steven de xuat giau ComfyUI trong file py upload, cell chi
  goi den. Da tu choi: la lach enforcement molab (chinh sach cam
  bypass editor bang ComfyUI/non-interactive/circumventing), rui ro
  terminate/ban. Giu duong sach tach DWD decode thanh module.
- 14:29 tach DWD decode: warm tong 44,36/43,95s, DWD decode rieng
  0,04-0,06s, audio decode 15,3-15,7s la nut that. Van phu thuoc
  ComfyUI internals o DWD head patch/sampler holder.
- 14:35 toi uu audio+cache conditioning: warm2 tong 20,48s,
  audio 0,04s, conditioning cache hit 0,01s, sampler 18,62s.
  Nhanh hon ComfyUI 24,87s.
- 14:56 direct prompt moi 121 cache-miss tong ~23,3s; clip 243
  warm2 tong 41,21s sampler 37,15s, nhanh hon ComfyUI 48,1s.
- 15:23 scene2 xong render warm2 40,83s sampler 36,91s; tai zip loi
  1,8MB, clip con tren molab, dang tai lai.
- 15:32 crystal warm2 tong 41,28s sampler 36,95s.
- 15:37 tu cham kha khe crystal local vs mau ToonBee (trich khung 1fps):
  local dep tinh/can mat tot (~8,5) nhung ke chuyen yeu hon mau: khong
  nhay len canh ro rang, cuoi clip cay pha le nguyen ven tro lai va nhan
  vat reset ve vi tri dau (dut continuity). Mau 5,18s nhip day: chem ->
  vo cay -> nhay len canh. Local 10,125s keo dai sinh doan reset.
  Tong tu cham local ~7,8/10, mau ~8,4/10. De xuat retake 5s/121 frame,
  prompt beat chat, ket thuc dung tren canh cay vo, khong reset.
  Anh doi chieu: ~/workspace/proactivity/crystal_compare/compare_strip.png
- 15:42 crystal 480+upscale warm2 tong 24,12s sampler 11,91s
  upscale 5,64s save 6,43s.
- 15:57 crystal fast20 warm2 tong 13,78s sampler 11,91s
  upscale+encode 1,73s. Dat duoi 20s.
- 16:01 crystal noaudio warm2 tong 12,72s sampler 11,93s encode 0,73s.
- 16:13 crystal branch warm2 tong 12,72s.
- 16:31 crystal branch 5step warm2 tong 15,63s sampler 14,84s.
- 18:13 crystal 960 warm2 tong 17,07s sampler 16,12s.
- 18:26 crystal 960 3step warm2 tong 13,09s.
- 19:12 UI render 960 2step tong 9,98s; loi KeyError total o panel
  Download chua hien.
- 19:52 studio 5 cell, clip dark tong 16,38s sampler 13,33s.
- 19:58 tu xem lai clip dark (trich khung 1fps, strip o
  ~/workspace/proactivity/dark_sword_check/strip_1fps.png): kiem da
  thanh den thep o phan lon khung nhung mui kiem van loe trang o
  khung can (~giay 4-6), chua het han nhap nhay. Loi nang hon: clip
  khong chem vao cay ro rang, cuoi clip nhan vat reset ve tu the
  toan canh dau va cay nguyen ven (dut continuity, loi cu lap lai).
  File xuat 1344x768/24fps/10,125s du label 960. Tu cham kha khe
  ~7,0/10 cho ban dark nay: dat mau kiem toi mot phan, hong ke chuyen.
- 20:03 studio upscale option, test tong 12,39s.
- 20:06 studio FPS, test 16fps tong 8,33s.
- 20:14 prompt rung phong do han che trang da gui Steven, nhung anh khoa
  studio van la crystal_key.png trang pha le: prompt khong du, i2v khoa
  khung dau trang se xung dot prompt. Da tao anh khoa khop prompt
  assets/maple_key.png 1344x768 (hanfu teal/charcoal, mot kiem thep toi,
  canh cay thap ben phai, khong trang/phat sang), kiem tra truc quan dat.
  Chua render, cho Steven tu dung trong studio hoac yeu cau render.
- 20:24 studio Path/Upload + 3 keyframe, maple tong 18,77s.
- 20:35 chan doan maple v2: ca 3 khoa dung cung maple_key.png nen
  khung giay 5 quay ve dung tu the dau (reset), doan 1 gan nhu
  khong tien truyen. Da tao san khoa 2 (5s, vua chem xong, la phong
  tung, cung ti le/vi tri) va khoa 3 (10s, dung tren canh thap ben
  phai, cung ti le, kiem toi chi xuong) o
  ~/workspace/proactivity/maple_keyframes_v2/maple_key2_5s.png va
  maple_key3_10s.png, kiem tra truc quan: nen giu nguyen, dung mot
  nguoi, mot kiem toi. Chua render ban 3 khoa khac nhau, cho Steven chon.
- 20:42 Render 2 subtab, normal 10,27s keyframe 18,43s.
- 21:04 chain layout, maple 20,48s.
- 21:23 studio compact left Vbox, timer live gioi han marimo.
- 22:34 restart render done 48,74s cold.
- 23:07 maple chain 20s tong 43,22s.
- 23:26 Steven bat loi maple chain 20s v1: khung co 2 nguoi (mot dung
  dat mot tren canh), tu cham truoc sot loi duplicate.
- 23:28 maple chain 20s v2 seed23 tong 39,72s, bao kiem 20 khung mot
  nguoi. QC lai 23:38 (strip 1fps + khung full-size t=6,5s o
  ~/workspace/proactivity/maple_20s_qc/): v2 VAN con duplicate o ~6,5s
  (mot nguoi vung kiem trai, mot nguoi ngoi tren canh phai), kiem loe
  trang doan 2, doan 3 nen sang bung mo, cuoi cac doan reset ve tu the
  dau. Bao cao kiem 20 khung truoc do sai.
- 23:32 maple oneshot 20s frames481 tong 66,07s (sampler 58,25s, cham
  hon chain v2 39,72s ~1,66x tong). QC 1fps 23:38: khong duplicate o
  cac khung 1fps, chem cay ro ~9-11s nhung kiem loe sang diem cham,
  len canh ~13-15s, khung 17-19s roi xuong dat va reset ve gan tu the
  dau thay vi pose cuoi tren canh. Strip: maple_20s_qc/oneshot_1fps.png
  va chain_v2_1fps.png.
- 2026-12-21 01:41 doi chieu strip 960/1088/1152/1152-locked
  (~/workspace/proactivity/maple_drift_check/compare_960_1088_1152_locked.png):
  ban 1088x612 va 1152x648 khong chi pan camera ma co duong noi ngang
  giua khung, phan duoi lap lai canh lech doc (wrap/roll). Ca hai chieu
  cao 612/648 deu khong chia het 32; 544 (960) va 768 (1344) chia het
  32 va khong thay duong noi. Log render 1152-locked ghi latent height
  snap 648->640 roi encode keo len 648. Gia thuyet manh nhat: lech
  chieu cao latent/conditioning gay wrap, khong phai bucket/pan nhu
  bao Steven truoc do. Test phan biet sach nhat: giu nguyen seed/prompt
  1152-locked, chi doi 1152x648 -> 1152x640 (640 chia het 32), encode
  dung 1152x640 khong keo. Chua render, cho Steven chon.
- 2026-12-21 11:03 studio sua xong sau reclaim (comfy_kitchen), cold 55,11s warm 15,33s.
- 11:10 Steven yeu cau video 1 phut Anh hung xa dieu. Ban v1 61s render 168,73s dung anh khoa maple khong lien quan, Steven che, bo.
- 11:17-11:25 tao 6 anh khoa Quach Tinh/Hoang Dung/Hong That Cong/chuong rong/ban doi dieu/hoang hon, Steven duyet kich ban 6 canh 0-60s va 6 anh.
- 11:30-11:33 scene1-3 v2 xong, gui Steven ngay tung canh theo yeu cau. QC khat khe 11:35: ca 3 lech kich ban (canh1 khong cuoi ngua; canh2 trung 1 dieu khong xuyen doi khong dan reo; canh3 Hoang Dung ao vang bay tren thao nguyen khong quan nho ao xanh). Retake chi canh loi, canh 4-6 dang render.
- 11:40 doi chieu anh khoa goc: khoa canh1 von dung dat 1 dieu, khoa canh3 von Hoang Dung mot minh tren thao nguyen truoc leu, nen retake cung khoa se lap loi. Da ve 2 khoa sua o ~/workspace/proactivity/anh_hung_xa_dieu_keys_v3/ (canh1 cuoi ngua giuong cung 2 dieu lao xuong; canh3 quan nho Hoang Dung ao xanh thu tai Quach Tinh), kiem tra truc quan dung kich ban, cho Steven duyet truoc khi dung retake. Khoa canh2 von dung (cuoi ngua, 2 dieu, dan du muc), loi o chuyen dong, retake cung khoa.

## 2026-12-21 15:07 — QC khóa chưởng + vẽ lại (proactive)
- Khóa vừa giao lúc 15:02 KHÔNG đạt: không có tảng đá, đầu rồng không hướng vào đá, Quách Tĩnh tiền cảnh to + búi tóc/áo rách sẫm lệch character sheet, Hồng Thất Công áo nâu thay vì be vá.
- Vẽ lại từ character sheet + bố cục ảnh mẫu Steven gửi: Hồng/Hoàng tiền cảnh trái, Quách Tĩnh xa áo nâu tóc đuôi ngựa, Hoàng Dung áo xanh lá, Hồng áo be vá + bầu rượu, đá vỡ phải. Bản 1 lỗi đầu rồng quay về lòng bàn tay; sửa bản 2 đầu rồng hướng vào đá và tan vào điểm vỡ. Chưa render, chờ Steven chốt.
- File: ~/workspace/proactivity/media-generation-edit-this-exact-anime-keyframe-0-c6ecfc2d-1784-4a83-a5b6-b4ec44bb60ff.webp

## 2026-12-21 15:39-16:18 — Cảnh chưởng Anh hùng xạ điêu, chốt khóa và cắt 0-8s
- 15:39 Steven chốt khóa chưởng bản sửa (Hồng Thất Công + Hoàng Dung áo xanh tiền cảnh trái, Quách Tĩnh xa áo nâu đúng character sheet, đầu rồng hướng vào tảng đá), cho render.
- Seed 15: 1152x640, 18fps, render 26,21s, file clips/anh_hung_xa_dieu_chuong_chot.mp4. Steven chê: rồng phá đá rồi phải biến mất dứt khoát, yêu cầu đổi seed/prompt.
- Seed 25: 1152x640, 18fps, render 26,36s, file clips/anh_hung_xa_dieu_chuong_chot2.mp4. Lỗi Steven bắt: từ giây 8 rồng tự xuất hiện lại. Steven nói không cần render lại, cắt từ giây 8.
- Bản cắt clips/anh_hung_xa_dieu_chuong_chot2_0-8s.mp4 đã giao 16:18; kiểm chứng ffprobe: đúng 8,000s, 144 frame, 1152x640, 18fps.
- QC strip 1fps + khung cuối (~/workspace/proactivity/chuong_cut_qc/): trong 0-8s không còn đoạn rồng xuất hiện lại sau giây 8; điểm yếu còn lại là đuôi rồng 6-8s tan thành vòng sáng xoáy trên đá vỡ chứ không biến mất sạch hoàn toàn, cắt ở 8s vẫn giữa vệt sáng. Không tự render lại theo lệnh Steven.
