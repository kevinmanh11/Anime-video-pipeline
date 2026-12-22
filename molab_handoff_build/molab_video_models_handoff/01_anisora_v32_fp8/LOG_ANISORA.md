# LOG — AniSora V3.2 FP8 trên molab

## 2026-12-19 — Tạo bộ script

Bối cảnh: Steven dừng hướng LTX-2.5 trên molab ("Thôi dừng, đang chuyển
hướng anisora rồi") và chọn viết script AniSora V3.2 FP8 chạy trên molab.

Nghiên cứu trước khi viết:
- Repo chính thức bilibili/Index-anisora: V3.2 dựng trên Wan2.2 I2V A14B,
  8 bước inference, arbitrary-frame (đầu/giữa/cuối), xoay nhân vật 360°,
  weights Apache 2.0. Thư mục weights V3.2 chính thức trên Hugging Face
  nặng 126 GB — quá lớn cho đĩa molab, loại bỏ.
- Đường chạy thực tế: bản FP8 scaled của Kijai trong ComfyUI native
  Wan2.2 I2V. File HIGH/LOW mỗi file 15,0 GB tại
  `Kijai/WanVideo_comfy_fp8_scaled` → `I2V/AniSora/...`.
- Text encoder `umt5_xxl_fp8_e4m3fn_scaled.safetensors` (6,74 GB) lấy từ
  `Comfy-Org/Wan_2.1_ComfyUI_repackaged/split_files/text_encoders/`;
  VAE `wan_2.1_vae.safetensors` (0,25 GB) từ
  `Comfy-Org/Wan_2.2_ComfyUI_Repackaged/split_files/vae/`.
  Bẫy đã tránh: bản 14B dùng wan_2.1_vae, không dùng wan2.2_vae (của 5B).
- Số đo tham chiếu trên đúng GPU molab (RTX PRO 6000 96GB): 640×640,
  81 frame, 8 bước (3 high + 5 low), CFG 1, uni_pc/simple, shift 5
  hết 84,6 giây trong ComfyUI (blog sprited.ai). Ước tính 720×1280
  khoảng 3 phút/clip — chưa đo thật.
- Prompt format AniSora: mô tả chi tiết + `aesthetic score: X.X.`
  + `motion score: X.X.` + `There is no text in the video.`

Script `setup_anisora_molab.py` (một file, upload lên molab là chạy):
- Tái sử dụng khung của `setup_ltx25_molab.py`: preflight GPU/đĩa,
  chọn ComfyUI/PyTorch theo driver (>=580: v0.49.0+cu130; 570-579:
  v0.35.0+cu128), venv riêng, tải resume được, bỏ qua file đã đủ.
- Khác LTX: không cần HF token/license (4 file công khai); script tự
  kiểm tra 4 file tồn tại trên HF kèm dung lượng thật trước khi tải nặng.
- Thêm chế độ `--generate`: render qua API ComfyUI trong notebook
  (molab không nhất thiết forward cổng giao diện). Graph native
  WanImageToVideo, hoặc WanFirstLastFrameToVideo khi có `--last-image`
  để nối shot. Quét nhiều seed bằng `--seeds 101,102,103`, clip tự
  tải về `anisora_workspace/output/`. Trước khi render, script kiểm tra
  ComfyUI có đủ node cần thiết và báo rõ node thiếu nếu quá cũ.
- Mặc định: dọc 720×1280, 81 frame @16fps, 8 bước (3 high + 5 low),
  CFG 1, shift 5; prompt mặc định cảnh hanfu trắng vung kiếm trong tuyết.

Kiểm tra tại máy Harbor (chưa chạy thật trên molab):
- `py_compile` OK; `--dry-run` in đúng kế hoạch 4 file ~37,0 GB;
  `--print-graph` cho graph hợp lệ (mọi tham chiếu node tồn tại,
  KSamplerAdvanced chia bước 0→3 high, 3→8 low);
  `finalize_prompt` nối đuôi đúng và không nối trùng khi prompt đã có.
- Chưa kiểm chứng được: tải thật 37 GB, ComfyUI khởi động trên molab,
  render thật và chất lượng clip. Cần chạy cell 1 + cell 2 trên molab
  của Steven rồi xem clip đầu tiên.

## 2026-12-19 16:02-16:13 — Chạy thật trên molab: THÀNH CÔNG

- Dùng lại notebook molab cũ (đổi tên ltx-2-5 → anisora-v32), GPU RTX PRO
  6000 Blackwell 96GB driver 595.71.05 vẫn attach, không cần đăng nhập lại,
  không nhập token nào. Cell token LTX còn sót ở cell 1 đã bị xoá sau render.
- Setup chạy 5 phút 9 giây: ComfyUI v0.49.0, PyTorch 2.16.0+cu132
  (cuda_available=True, capability 12.0), tải đủ 4 file đúng dung lượng
  (15,00 + 15,00 + 6,74 + 0,25 GB), ComfyUI sẵn sàng ở 127.0.0.1:8188.
- Lỗi gặp phải 1: marimo báo "Multiple cells define subprocess" vì cả hai
  cell cùng `import subprocess, sys`. Đã sửa README + docstring script
  dùng alias `_subprocess`/`_sys`.
- Lỗi gặp phải 2: script in "Đĩa trống: 9223372036.8 GB" — overlay fs của
  molab báo số phi lý. Đã vá preflight: >100.000 GB thì coi như không đo
  được và bỏ qua kiểm tra đĩa thay vì tin số đó.
- Render seed 101: 720×1280, 81 frame @16fps, 8 bước (3+5), CFG 1,
  xong trong đúng 180 giây. Clip `output/anisora_v32_seed101.mp4`
  (5,06 giây, 1,83 MB, h264) đã tải về máy Harbor + contact sheet.
- Tự xem contact sheet (frame 0/20/40/60/80): nhân vật/hanfu/mặt giữ
  nhất quán tốt, grip kiếm đúng, tay áo/vạt váy bay theo chuyển động,
  không thấy bộ phận rời. Hạn chế: biên độ vung kiếm vừa phải, frame
  giữa lưỡi kiếm ra khỏi khung trái, chân gần như đứng yên dưới váy.
  Chưa quét seed 102/103, chưa nội suy 60fps.

## 2026-12-19 16:16 — Steven muốn 5s clip tạo trong 20s

- Phân tích: baseline final 180s; 20s ở nguyên 720×1280/8 bước là gấp
  9 lần, không khả thi trên 1 GPU. Đòn bẩy thật: SageAttention ~1,6×/bước
  (số đo cộng đồng trên Wan2.2), giảm độ phân giải 480×832 (43% số pixel),
  giảm bước 8→6→4 (AniSora đã distill sẵn cho 8 bước CFG 1, cộng đồng
  chạy 3+4 bước được; 4 bước là đánh đổi chất lượng). Cache TeaCache/
  MagCache ~1,8× trên Wan2.2 nhiều bước nhưng ở 8 bước gần như hết đất.
- Đã thêm vào script: `--preset final/preview/turbo` (preview 480×832
  6 bước, turbo 480×832 4 bước, tự upscale 720×1280 bằng ffmpeg),
  `--sage` (cài + bật SageAttention, lỗi thì chạy tiếp không sage),
  `--restart-comfy` (tắt ComfyUI cũ qua pid file để áp cờ mới).
  Ước tính turbo+sage ~20-35s/clip — CHƯA đo thật, cần benchmark trên molab.

## 2026-12-19 16:19-16:25 — Benchmark turbo + SageAttention, seed 201

- Upload script mới + hanfu_first_frame_v2.png; molab lưu script thành
  `setup_anisora_molab_1.py`, đã xoá bản cũ và đổi tên lại đúng.
- 16:21:33 chạy `--skip-download --start --restart-comfy --sage`:
  pkill tắt ComfyUI cũ OK (fallback mới hoạt động), cài
  sageattention-1.0.6 thành công, "Bật SageAttention cho ComfyUI",
  ComfyUI sẵn sàng 16:21:56 (cell 22,84 giây).
- 16:23:10 render turbo seed 201 (480×832, 81 frame @16fps, 4 bước 2+2,
  ảnh v2): **xong sau 70 giây**, upscale 720×1280 thêm ~1 giây.
  Chậm hơn ước tính 20-35 giây — đây là render đầu tiên sau restart nên
  gồm nạp ~37GB model vào VRAM. Cần đo lại lượt ấm (seed 202) mới kết luận.
- Clip: `output/anisora_v32_seed201_turbo_720x1280.mp4` (720×1280, 81 frame,
  16fps, 5,06 giây, 3,34MB) + contact sheet. Tự xem: nhân vật/hanfu/mặt
  nhất quán, động tác xoay người vung kiếm mạnh hơn seed 101, tóc/váy bay tốt,
  nền tuyết ổn định. Lỗi: frame ~60 lưỡi kiếm mỏng/mờ, frame 80 kiếm gần như
  biến mất còn vệt vàng ở tay; cuối clip camera zoom gần. Chất lượng turbo
  đủ để quét seed, chưa phải final.

## 2026-12-19 16:26-16:28 — Seed 202 ấm: 30 giây; đổi hướng video ngang 2.5D

- Seed 202 turbo (model đã ấm, không restart): **30 giây** render +
  ~1 giây upscale. Vậy 70 giây của seed 201 gồm ~40 giây nạp model;
  tốc độ ổn định turbo+sage là ~30 giây/clip 5 giây. Muốn ~20 giây cần
  giảm thêm (360p hoặc 3 bước) — chưa thử.
- Steven đổi hướng: video NGANG, người nhỏ đi nhiều, cảnh nhìn nghiêng
  kiểu 2.5D, vừa đi vừa múa kiếm. Đã tạo ảnh đầu mới
  `hanfu_side_16x9.png` (1280×720): nhân vật nhỏ ~45% chiều cao khung,
  nhìn nghiêng bước sang phải, kiếm giơ cao, nền tuyết nhiều lớp
  foreground/midground/background. Vá script: upscale tự nhận ngang/dọc
  (ngang phóng 1280×720).
- Steven chỉnh tiếp: người nhỏ nữa, góc 3/4, đi từ xa lại gần. Ảnh mới
  `hanfu_far_16x9.png` bản đầu người ~35% khung (chưa đủ nhỏ), tạo lại
  `hanfu_far_34_16x9.png` người ~22% chiều cao khung, góc 3/4 trên đường
  tuyết dẫn về phía camera, kiếm giơ cao. Render seed 302 sau seed 301.

## 2026-12-19 16:29-16:32 — Hai clip ngang 2.5D seed 301/302

- Seed 301 (nghiêng, người nhỏ đi sang phải múa kiếm, 832×480 turbo):
  render 30 giây, upscale 1280×720. Clip
  `output/anisora_v32_seed301_side_1280x720.mp4` + contact sheet. Tự xem:
  người giữ nhỏ trong khung ngang, bước đi + vung kiếm rõ, nền parallax
  trôi nhẹ, không lỗi rõ.
- Seed 302 (người rất nhỏ góc 3/4 đi từ xa lại gần): render 30 giây,
  upscale 1280×720. Clip `output/anisora_v32_seed302_far34_1280x720.mp4`
  + contact sheet. Tự xem: hiệu ứng lại gần rất rõ, người từ ~22% khung
  lớn dần tới ~70% ở frame cuối; kiếm đoạn giữa nhỏ/khó thấy, frame cuối
  mặt hơi hướng 3D/thật hơn và tay trái có vệt hồng mờ.
- Tốc độ ổn định turbo+sage: 30 giây/clip 5 giây cả dọc lẫn ngang.

## 2026-12-19 16:34-16:38 — Ép tốc độ ~20 giây: cách A thắng

- Cách A seed 303: 640×368, 4 bước + sage = **20 giây**, upscale 1280×720.
  Tự xem contact sheet: cảnh/người/kiếm giữ tốt, lại gần rõ, chỉ mềm hơn
  bản 832×480 một chút. Đạt mục tiêu Steven.
- Cách B seed 304: 832×480, 3 bước (1+2) = 20 giây nhưng HỎNG: cảnh sụp
  thành nền tối bùn, người mờ như bóng ma, lòi watermark bilibili.
  Kết luận: không giảm dưới 4 bước.
- Đã thêm preset `--preset turbo20` (640×368 ngang, 4 bước, tự upscale;
  dọc dùng --width 368 --height 640) vào script + zip.
- Clip: `output/anisora_v32_seed303_640x368_20s.mp4` (tốt),
  `output/anisora_v32_seed304_3steps_20s.mp4` (hỏng, giữ làm bằng chứng).

## 2026-12-19 16:41-16:44 — Giảm tiếp: 512×288 = 10 giây

- Seed 305, 576×320, 4 bước: vẫn **20 giây** (không nhanh hơn 640×368,
  có ngưỡng overhead cố định).
- Seed 306, 512×288, 4 bước + sage: **10 giây/clip**, upscale 1280×720.
  Tự xem: cảnh/người lại gần/kiếm vẫn đọc rõ, mềm hơn bản 20 giây nhưng
  dùng làm preview/quét seed rất tốt.
- Đã thêm preset `--preset turbo10` (512×288 ngang; dọc --width 288
  --height 512). Bảng tốc độ đo thật: final 720×1280/8 bước 180s,
  turbo 832×480/4 bước 30s, turbo20 640×368 20s, turbo10 512×288 10s.
  Sàn số bước là 4 (3 bước hỏng cảnh + watermark).

## 2026-12-19 16:46-16:52 — Test render song song 2 instance (ý của Steven)

- Instance 2 cổng 8189 dùng chung models, SageAttention bật, không OOM.
  Warm-up seed 400 mất 100 giây (nạp ~37GB model vào VRAM instance 2).
- Song song turbo20 seed 401+402: mỗi clip 30 giây (đơn lẻ 20 giây),
  tổng tường **31 giây cho 2 clip 5 giây**, so với tuần tự ~40 giây.
  Lời ~22-29%, không gấp đôi vì GPU compute phải chia nhau.
- Kết luận: song song có lời khi cần nhiều clip chất lượng turbo20+;
  nhưng turbo10 tuần tự (10s/clip) vẫn nhanh hơn song song turbo20.
  Steven chê chất lượng turbo10 là "xấu" nên mức xem được là turbo20+.
- Clip: `output/anisora_v32_seed401_parallel.mp4`,
  `output/anisora_v32_seed402_parallel.mp4`. Script:
  `parallel_test_molab.py`.

## 2026-12-19 16:53-16:55 — Steven chốt lại mức 30 giây

- Steven chê turbo20 (640×368) và turbo10 (512×288) đều xấu/mềm,
  yêu cầu quay lại mức 30 giây (832×480, 4 bước) làm chuẩn chất lượng.
- Seed 403 cùng cảnh far 3/4: render đúng 30 giây, upscale 1280×720,
  clip `output/anisora_v32_seed403_turbo30s.mp4`.

## 2026-12-19 16:57 — Cảnh mới: 2 người đánh nhau 10 giây, rừng trúc

- Steven yêu cầu cảnh 2 người đánh nhau 10 giây, nền rừng trúc, nắng
  xuyên qua rừng trúc, và reset VRAM nạp lại.
- Ảnh đầu `bamboo_duel_first_frame.png` (1280×720): nữ hanfu trắng bên
  trái đấu kiếm với nữ hanfu xanh đen đai đỏ bên phải, hai kiếm chạm nhau
  tóe lửa giữa khung, nắng xiên qua rừng trúc, lá bay.
- Kế hoạch 10 giây = 2 shot 5 giây nối nhau ở mức chuẩn 30 giây
  (832×480, 4 bước): shot 1 seed 501, trích frame cuối làm ảnh đầu shot 2,
  ghép bằng ffmpeg. Reset VRAM: tắt cả 2 instance ComfyUI, khởi động lại
  instance chính với SageAttention.
- Lỗi kiếm bên trắng mờ/thin: nguyên nhân lưỡi kiếm sáng mảnh trên nền
  trúc nắng sáng, ở 832×480 chỉ vài pixel, 4 bước + motion nhanh làm tan.
  Cách sửa: ảnh đầu v2 `bamboo_duel_first_frame_v2.png` lưỡi kiếm dày,
  thép tối viền đậm; prompt nhấn solid dark steel blade always clearly
  visible; negative thêm transparent/invisible/fading sword; nếu còn mờ
  thì tăng 6 bước.
- Shot 2 seed 502 (30 giây): kiếm hai bên mờ/biến mất nhiều đoạn.
  Ghép shot1+shot2 thành `output/bamboo_duel_10s.mp4` (161 frame, 10,06s).
- Bản sửa seed 503 (ảnh v2 kiếm dày tối + prompt/negative kiếm):
  kiếm đậm rõ hơn hẳn, chỉ frame ~60 kiếm trắng còn hơi mờ.
  Làm lại 10 giây chuẩn: shot1=503, shot2 seed 504 nối frame cuối 503
  với cùng prompt sửa kiếm.
- Shot 2 sửa seed 504: 30 giây. Ghép 503+504 thành
  `output/bamboo_duel_10s_fixed.mp4` (161 frame, ~10,06 giây, 1280×720).

## 2026-12-19 17:11-17:27 — Bản chất lượng, cấu hình 40s, clip 10s một lần

- Bản ưu tiên chất lượng: 1280×720 native, 8 bước, shot 601+602 mỗi
  shot 151 giây, ghép `output/bamboo_duel_10s_quality.mp4`.
- Steven muốn 40-50 giây đẹp nhất, chọn 1 cách theo kinh nghiệm:
  chọn 960×544/4 bước (ưu tiên độ phân giải, vì hạ phân giải là nguyên
  nhân bị chê xấu). Seed 701 đo thật **40 giây**, upscale 1280×720.
- Clip 10 giây một lần render: seed 801, 960×544, 161 frame, 4 bước =
  **100 giây**, không OOM. Chậm hơn nối 2 shot 5 giây cùng cấu hình
  (2×40=80 giây) nhưng liền mạch một mạch.

## 2026-12-19 17:32 — Tự đánh giá khắt khe cảnh rừng trúc

- Xem contact sheet dày (mỗi 16 frame) cả 3 bản quality/balanced40/
  one-render. Điểm khắt khe: hình ảnh/nền 8,5; nhất quán nhân vật 7,5;
  kiếm 7; biên đạo đánh nhau 5,5; trọng lượng/quán tính 5; camera 4;
  độ mượt 4 (16fps, chuẩn Steven là 60fps). Tổng: quality ~6,8/10,
  one-render ~6,6, balanced40 ~6,5. Chưa gần ngưỡng 9,5.
- Lỗi chính: hai người gần như đứng nguyên vị trí đâm-đỡ-reset, ít di
  chuyển chân, kiếm đôi lúc ngắn như dao, tay cầm chưa rõ, váy phồng
  biến hình, trúc nền morph, camera gần như đứng yên, không có lực va chạm.
- Hướng nâng: thiết kế nhịp đánh theo mốc thời gian/pose keyframe,
  đổi góc máy theo shot, nội suy RIFE lên 60fps, quét seed chọn,
  thử pose/lineart guidance của AniSora.

## 2026-12-19 17:33 — Làm lại biên đạo: 3 shot đổi góc máy

- Steven đồng ý làm lại theo hướng biên đạo + đổi góc + 60fps.
- Kế hoạch: 3 shot × 57 frame (3,56s) = ~10,7s, balanced40 960×544.
  Shot 1 toàn cảnh ngang (ảnh v2), shot 2 góc thấp `bamboo_shot2_lowangle.png`
  (trắng nhảy bổ xuống), shot 3 qua vai `bamboo_shot3_ots.png`
  (đen phản công, trắng né xoay, trúc bị chém đứt). Prompt ghi nhịp
  theo mốc giây. Sau render ghép + nội suy 60fps.
- Ước lượng: render ~30s/shot + overhead, tổng ~6-8 phút.
- Render 3 shot xong mỗi shot 30 giây. Ghép
  `output/bamboo_duel_v2_10s_16fps.mp4` (171 frame, 10,69s) và nội suy
  ffmpeg minterpolate lên `output/bamboo_duel_v2_10s_60fps.mp4`
  (634 frame, 60fps, CPU mất ~3,5 phút — lần sau nên nội suy bằng GPU/RIFE).
- Tự chấm lại: biên đạo/camera cải thiện rõ (toàn cảnh → góc thấp nhảy bổ
  → qua vai phản công), tổng ~7,6/10, vẫn chưa 9,5 vì chân/trọng lượng
  và nội suy ffmpeg có thể tạo vệt mờ quanh kiếm/tóc.

## 2026-12-19 17:44-18:00 — Khóa cảnh bằng keyframe

- Steven nhận xét 3 cảnh đổi góc không liên quan, yêu cầu tạo ảnh khóa
  cảnh để chốt trước. Đã tạo 4 keyframe cùng cảnh/góc máy
  (`bamboo_duel_first_frame_v2.png`, `bamboo_key2/3/4.png`), Steven chốt.
- Render 3 đoạn khóa đầu-cuối (--last-image) 960×544, 57 frame/đoạn,
  mỗi đoạn 30 giây, ghép bỏ frame trùng tại điểm nối:
  `output/bamboo_duel_keyframe_10s.mp4` (169 frame, ~10,56 giây, 16fps).
- Steven phát hiện cảnh cuối kiếm nhân vật đen tách chuôi/lưỡi như 2 kiếm
  (lỗi có sẵn trong ảnh khóa 4, Harbor xem strip nhỏ nên sót). Đã sửa
  `bamboo_key4_v2.png`: mỗi người đúng 1 kiếm liền chuôi-lưỡi, render lại
  đoạn 3 seed 1004 rồi ghép lại.

## 2026-12-19 17:44 — Chốt ảnh khóa cảnh trước khi render

- Steven chê bản 3 shot đổi góc "3 cảnh chẳng liên quan gì", yêu cầu
  lấy ảnh khóa cảnh và "Tạo ảnh để tôi chốt cảnh đã" — dừng render,
  chờ Steven chốt ảnh mới chạy tiếp.
- Tạo chuỗi 4 keyframe cùng góc máy toàn cảnh: key1 chạm kiếm tóe lửa
  (`bamboo_key1.png`, sao từ `bamboo_duel_first_frame_v2.png`), key2
  xanh đen đẩy trắng lùi (`bamboo_key2.png`), key3 trắng nhảy bổ xuống
  (`bamboo_key3.png`), key4 lướt qua đáp lưng đối lưng, trúc đứt rơi
  (`bamboo_key4.png`); strip xem nhanh `bamboo_keyframes_strip.png`.
  Cả 4 ảnh 1280×720.
- Tự kiểm tra: khóa 1→2 tư thế gần nhau nên đoạn ngắn; khóa 3→4 khó
  nhất (đổi vị trí + xoay người) nên đoạn dài nhất; khóa 4 tay cầm
  kiếm bên xanh đen hơi khó đọc, khúc trúc đứt lơ lửng — đã báo
  Steven cân nhắc sửa khóa 4 trước khi render.
- Chuẩn bị sẵn `KEYFRAME_PLAN.md`: 3 đoạn khóa đầu–cuối
  (49/57/65 frame @16fps, balanced40 960×544, seed 1001–1003, prompt
  + negative từng đoạn, lệnh molab, cách ghép bỏ frame trùng).
  Kiểm tra `build_graph` với `--last-image` cả 3 đoạn: đúng node
  WanFirstLastFrameToVideo + end_image + length. Lưu ý
  `--print-graph` in graph mẫu mặc định, không phản ánh tham số
  truyền vào — đừng dùng nó để kiểm tra last-image.
- Chưa render đoạn khóa nào; chờ Steven chốt.

## 2026-12-19 18:06 — Cảnh thuyền sông Bạch Đằng 10 giây

- Steven yêu cầu cảnh đánh nhau trên thuyền sông Bạch Đằng 10 giây.
  Theo bài học khóa cảnh, tạo trước 4 keyframe `bach_dang_key1..4.png`
  (chạm kiếm trên boong → trắng bị ép ra mạn thuyền → trắng nhảy bổ
  trước buồm → lưng đối lưng, buồm rách vết kiếm) chờ Steven chốt
  mới render 3 đoạn khóa đầu-cuối.
- Steven sửa hẳn cảnh: không phải đấu kiếm, mà thuyền nhỏ Đại Việt bắn
  cung, thuyền lớn Trung Quốc dần bốc cháy, quan Trung Quốc chạy tán
  loạn. Đã tạo 4 keyframe mới `bach_dang_war_key1..4.png` chờ chốt.
- Steven chỉnh bố cục: nhiều thuyền Đại Việt hơn, vây quanh thuyền Trung
  Quốc, thuyền Trung Quốc gần hơn nhìn rõ người. Đã tạo bộ khóa mới
  `bach_dang_war2_key1..4.png` chờ chốt.
- Steven chỉnh: 2 ảnh khóa cuối tàu Trung Quốc xoay sang trái. Đã tạo lại
  `bach_dang_war2_key3/4.png` mũi tàu quay trái, thân nghiêng mắc cọc.
- Steven chỉnh: thuyền nhỏ 4 cảnh ở 4 vị trí khác nhau (di chuyển vòng
  quanh). Đã tạo lại khóa 2/3/4 với vị trí thuyền nhỏ thay đổi rõ:
  khóa2 dồn phải, khóa3 áp sát trái/giữa, khóa4 tản hai biên.
- Steven chỉnh tiếp: khóa 3/4 mũi thuyền lớn xoay hẳn sang trái, khóa 4
  có người nhảy xuống sông rõ. Đã tạo lại key3/key4.
- Steven nói ảnh vẫn thế: kiểm tra lại thấy khóa 1/2 mũi tàu vốn đã hướng
  trái nên không thấy động tác xoay. Đã làm lại khóa 1/2 mũi rồng hướng
  PHẢI, khóa 3/4 mũi xoay sang TRÁI, để chuyển động xoay rõ ràng.
- Steven chốt kịch bản 4 ảnh: 1 thuyền to xa đi lại gần, 2 thuyền nhỏ bắt
  đầu bắn tên, 3 thuyền to cháy nhỏ, 4 cháy to người nhảy xuống. Đã tạo
  `bach_dang_seq_key1..4.png` và GIF storyboard
  `output/bach_dang_storyboard.gif` (crossfade, ~8,5 giây, lặp).
- Steven yêu cầu vẽ nhiều ảnh trung gian giữa 4 ảnh gốc để tự xem trước.
  Đã vẽ 6 ảnh trung gian (2 ảnh mỗi khoảng), tổng chuỗi 10 frame ở
  `seq_frames/frame01..10.png`, GIF xem trước
  `output/bach_dang_preview10.gif` và bảng ảnh
  `bach_dang_preview10_sheet.png`.
- Steven nhận xét ảnh trung gian không consistent. Đã vẽ lại 6 ảnh trung
  gian theo nguyên tắc sửa chặt từ ảnh gốc gần nhất: giữ nguyên mọi chi
  tiết/vị trí, chỉ thay đổi vài yếu tố mới (thuyền gần hơn, giương cung,
  tên lửa bay, lửa lan, người nhảy). Cập nhật GIF/bảng xem trước.
- Steven chốt tạo video cách lai. Render 5 đoạn khóa frame01→03→05→07→09→10,
  mỗi đoạn 33 frame/20 giây, ghép bỏ frame trùng:
  `output/bach_dang_battle_10s.mp4` + GIF `output/bach_dang_battle_10s.gif`.
- Steven bắt lỗi đoạn cuối Bạch Đằng: người nhảy xuống to dần lên. Nguyên
  nhân: `seq_frames/frame10.png` vẽ 3 quan nhảy tiền cảnh quá to so với
  đám đông trên boong ở frame09, AniSora phải biến người nhỏ thành người
  to trong 2 giây. Đã sửa ảnh khóa cuối thành
  `seq_frames/frame10_fixed.png`: giữ nguyên tàu đầu rồng/lửa/thuyền nhỏ/
  cọc/nền, chỉ thay 3 quan khổng lồ bằng khoảng 6 quan nhỏ đúng tỉ lệ
  đám đông trên boong, nhảy xuống nước có bọt sóng nhỏ. Đã tự xem kiểm
  tra: không còn người tiền cảnh quá khổ, đầu rồng giữ nguyên.
- Thử render lại riêng đoạn cuối (seed 2006, frame09→frame10_fixed,
  960×544, 33 frame, turbo 4 bước, motion 4.0, upscale 1280×720, negative
  thêm growing/enlarging/giant people) nhưng phiên trình duyệt mới mở
  notebook anisora-v32 ở chế độ read-only preview, đòi Sign In nên chưa
  upload/render được. Chưa xác minh ComfyUI còn warm/model còn nguyên.
  Chờ Steven đăng nhập molab rồi render tiếp đoạn cuối và ghép lại.
- Render lại đoạn cuối seed 2006 với frame10_fixed (người nhảy đúng tỉ lệ),
  ghép bản `output/bach_dang_battle_10s_v2.mp4` + GIF v2.
- Steven chê video khựng mỗi ~2-3 giây tại điểm nối đoạn. Đã ghép lại
  bằng crossfade chồng 0,375 giây tại 4 điểm nối và nội suy 60fps:
  `output/bach_dang_battle_smooth_60fps.mp4` + GIF smooth.
