# LOG — Test model nhỏ trên molab

## 2026-12-21 21:21 — Steven chốt thử trên molab
- Steven: "Thử trên molab đi. Mở notebook mới, shutdown và tắt notebook cũ đi".
- Kế hoạch: shutdown mọi notebook cũ đang chạy (không xóa), mở notebook mới sạch tên small-model-test, GPU mạnh nhất sẵn có.
- Bài test: LTX-Video 2B image-to-video từ ảnh khóa duel_key1.png (kiếm sĩ trẻ vs bà lão cầm gậy, rừng tre), 832x480, 121 frame, 24fps, seed 42. Hai cấu hình: 8 step guidance 1 (mô phỏng distilled/tốc độ) và 30 step guidance 3 (trần chất lượng bản base). Đo thời gian load, thời gian render từng clip, peak VRAM.
- Lưu ý trung thực: bản diffusers Lightricks/LTX-Video là 2B base, chưa phải checkpoint distilled 0.9.8 hai giai đoạn; số đo là để so chất lượng/tốc độ tương đối, không suy thẳng sang T4.
- Script ltx_test.py đã viết và kiểm tra cú pháp local trước khi đưa lên notebook.

## 2026-12-21 21:57 — Kết quả render thật trên molab
- Danh sách notebook lúc vào: Running 0, không có notebook cũ nào đang chạy nên không cần shutdown, không xóa notebook nào. Notebook mới small-model-test: https://molab.marimo.io/notebooks/nb_eC8iTsb2HJG3gpdT9LyFuT, GPU NVIDIA RTX PRO 6000 Blackwell, 4 CPU, 32 GiB RAM. Notebook để mở, hộp thoại Pair an agent đang mở.
- Lỗi gặp phải: chạy đầu với diffusers 0.43.0/transformers 5.27.1 lỗi parse tokenizer spiece.model (ValueError), cài sentencepiece không hết. Sửa bằng cặp tương thích diffusers==0.35.2/transformers==4.57.3, chạy lại script nguyên trạng thì thành công.
- Số đo log: LOAD_SECONDS=5.6; v01 8 step guidance 1 render 3.2 giây, peak VRAM 17.3GB; v02 30 step guidance 3 render 10.5 giây, peak VRAM 17.3GB. Cả hai 832x480, 121 frame, 24fps, 5.04 giây, seed 42, đã ffprobe xác minh.
- QC khung 0/30/60/90/120: v01 hỏng nặng, bà lão tan mặt từ khung 30, cả hai nhân vật nhòe ma từ khung 60, khung cuối toàn cảnh tan thành sương nhiễu, tự chấm khoảng 2/10, không dùng được. Lưu ý đây là bản base chạy 8 step guidance 1, không phải checkpoint distilled nên không kết luận distilled cũng hỏng vậy.
- v02 giữ nhân vật/nền/camera tốt tới khoảng khung 90, có chuyển động thật (bà lão giơ gậy đỡ, kiếm sĩ lao tới), giữa clip có nhòe/biến dạng nhẹ, khung 120 cả hai tan thành khối mờ. Tự chấm khoảng 5.5/10, cắt bỏ khoảng 1 giây cuối thì dùng tạm được cho cảnh xa/trung, chưa đạt chuẩn AniSora/pi-H3.
- Hệ quả Kaggle: peak VRAM BF16 17.3GB vượt 16GB của T4, muốn chạy T4 phải FP16/lượng tử hóa/offload và sẽ chậm hơn số đo molab; tốc độ PRO 6000 không suy thẳng sang T4.

## 2026-12-21 22:34 — Steven chốt test checkpoint distilled
- Steven trả lời "Ok" cho đề xuất test đúng checkpoint distilled 0.9.8 trên cùng notebook small-model-test.
- Bài test v03: ltxv-2b-0.9.8-distilled.safetensors single-file (transformer + VAE), LTXImageToVideoPipeline, timesteps tùy chỉnh [1000,993,987,981,975,909,725,0.03], guidance 1, guidance_rescale 0.7, decode_timestep 0.05, cùng ảnh khóa/prompt/832x480/121 frame/24fps/seed 42 như v01/v02 để so trực tiếp.
- Script ltx_distilled_test.py kiểm tra cú pháp local trước khi đưa lên notebook.
- Lượt chạy v03 đầu (22:34-23:06) chưa ra clip: URL single-file dạng /resolve/main/ bị diffusers nối trùng thành resolve/main/resolve/main (OSError Entry Not Found), sửa thành /blob/main/ thì checkpoint load được; sau đó pipeline diffusers 0.35.2 tự tạo sigmas nội bộ và truyền cùng timesteps nên retrieve_timesteps báo ValueError "Only one of timesteps or sigmas"; patch wrapper đầu tiên sai tên module, khi sửa thì kernel/sandbox notebook chết "kernel not found", restart/reconnect nhiều lần không lên. Đã sửa script local: URL /blob/main/ và monkeypatch retrieve_timesteps trong diffusers.pipelines.ltx.pipeline_ltx_image2video bỏ sigmas nội bộ khi có timesteps, giữ nguyên cấu hình test.

## 2026-12-21 23:22 — Kết quả v03 distilled và chẩn đoán
- Lượt chạy lại thành công về mặt kỹ thuật: load 40.6 giây (tải checkpoint), render 3.8 giây, peak VRAM 18.9GB, 832x480/121 frame/24fps/seed 42, ffprobe xác minh.
- QC: khung 0 đúng ảnh khóa, từ khung 30 toàn cảnh vỡ thành mosaic lá, nhân vật biến mất, khung 60/120 chỉ còn họa tiết lá. Tự chấm khoảng 0.5/10, không dùng được.
- Chẩn đoán thận trọng: chưa kết luận checkpoint distilled hỏng. Nghi phạm chính là đường chạy diffusers một giai đoạn với timesteps tùy chỉnh + monkeypatch bỏ sigmas (scheduler có thể áp shift sai), hoặc distilled 2B cần quy trình multiscale hai giai đoạn như bản đo RTX 3060 (7+3 step). Test phân biệt v04: cùng checkpoint, num_inference_steps=8 mặc định của scheduler, không timesteps tùy chỉnh, mọi thứ khác giữ nguyên.

## 2026-12-21 23:27 — Kết quả v04 distilled 8 step mặc định
- Load 5.0 giây, render 3.9 giây, peak VRAM 18.9GB, 832x480/121 frame/24fps/5.04 giây/seed 42, ffprobe xác minh, không lỗi.
- QC khung 0/30/60/90/120 và khung 60/120 cỡ đầy: nhân vật giữ được suốt clip, hành động tiến triển thật (kiếm sĩ chém tới, bà lão giơ gậy đỡ, có vệt sáng va chạm), nền/camera ổn định, không tan hình cuối clip. Điểm yếu: giáp kiếm sĩ bị đơn giản hóa thành áo tối, kiếm mỏng dần gần như biến mất trong tay ở khung 60-120, mặt trôi trẻ hơn, nét chuyển sang painterly/3D hơn anime 2D, vệt sáng khung 90 trông như thác nước. Tự chấm khoảng 6.5/10, tốt hơn v02 base 30 step (5.5/10) mà render nhanh hơn khoảng 2.7 lần.
- Kết luận: lỗi v03 nằm ở timesteps tùy chỉnh/monkeypatch của đường chạy, không phải checkpoint. Distilled 2B 8 step mặc định là cấu hình đúng để mang sang Kaggle, nhưng peak VRAM BF16 18.9GB vẫn vượt T4 16GB nên cần FP16/lượng tử hóa/offload.

## 2026-12-22 03:29 — Steven chốt test cấu hình vừa 16GB, restart notebook
- Steven: "Ok test thử. Notebook bị thu hồi rồi nên restart lại đi".
- Bài test v05 mô phỏng T4: transformer + VAE FP16, mã hóa prompt bằng T5 BF16 trước rồi xả text encoder/tokenizer khỏi VRAM, render distilled 8 step mặc định, cùng ảnh khóa/prompt/832x480/121 frame/24fps/seed 42. Đo peak VRAM sau xả encoder, giây render, so chất lượng với v04 BF16 18.9GB.
- Script ltx_fp16_test.py kiểm tra cú pháp local; notebook small-model-test restart session, workspace mất thì upload lại script + ảnh khóa, cài lại diffusers==0.35.2/transformers==4.57.3.

## 2026-12-22 03:52 — v05 FP16 + xả encoder: peak 9.4GB, vừa T4
- Restart notebook small-model-test: shutdown session cũ, mở lại đúng notebook, sandbox mới cấp nhanh không kẹt, GPU RTX PRO 6000. Workspace mất keyframe/script v05, đã upload lại; cài diffusers==0.35.2/transformers==4.57.3 + accelerate/imageio/imageio-ffmpeg/sentencepiece.
- Lỗi lần đầu: RuntimeError Input type (BFloat16) and bias type (Half) should be the same — prompt_embeds BF16 đưa vào transformer FP16. Sửa: cast prompt_embeds sang FP16 sau mã hóa (patch đầu thiếu indent gây IndentationError, sửa indent). Không đổi cấu hình test.
- Kết quả: LOAD_SECONDS=6.6, peak sau load 15.9GB (encoder + transformer cùng resident), sau xả encoder allocated 6.4GB, render 3.4 giây, PEAK VRAM RENDER 9.4GB (v04 BF16: 3.9 giây, 18.9GB). Clip 1,144,687 byte, ffprobe 832x480/24fps/121 frame/5.041667s.
- QC frame 0/30/60/90/120 + full-size 60/120: gần như v04, ~6.5/10; FP16 không thấy mất chất lượng. Lỗi cũ nguyên: kiếm mỏng gần biến mất frame 60-120, vệt sáng va chạm frame 90 như thác nước, giáp đơn giản hóa, nét painterly/3D.
- Kết luận Kaggle: peak render 9.4GB vừa một T4 16GB dư 6.6GB. Điểm nghẽn duy nhất là lúc load đồng resident 15.9GB sát trần; bản Kaggle phải mã hóa prompt trước (ngoài GPU hoặc tuần tự: load encoder -> mã hóa -> xả -> load transformer) để peak toàn trình ~11GB. Chưa đo tốc độ trên T4 thật.

## 2026-12-22 03:56 — Steven chốt test 960x544 trong VRAM dư
- Cùng cấu hình v05 (FP16, xả encoder, distilled 8 step, 121 frame/24fps/seed 42), chỉ đổi độ phân giải 832x480 -> 960x544 (544 chia hết 32). Đo peak VRAM còn dưới 16GB không, giây render, chất lượng so v05. Script ltx_fp16_960_test.py, chạy tiếp trên notebook small-model-test đang mở.

## 2026-12-22 04:00 — v06 960x544: peak 9.8GB, render 4.4 giây
- Chạy tiếp notebook đang mở, không restart/cài lại, không lỗi. LOAD_SECONDS=6.8, peak load 15.9GB, sau xả encoder 6.4GB, RESULT seconds=4.4 peak_vram_gb=9.8. Clip 1,278,809 byte, ffprobe 960x544/24fps/121 frame/5.041667s.
- So v05 832x480: peak chỉ +0.4GB (9.4 -> 9.8), render +29% (3.4 -> 4.4 giây). VRAM dư trên T4 còn 6.2GB; activation latent nén nên độ phân giải tăng ít tốn VRAM, tốn thời gian là chính.
- QC frame 0/30/60/90/120 + full-size 60/120: nét chi tiết hơn v05, kiếm rõ và cầm hai tay ở frame 60, nhưng quỹ đạo khác hẳn v05 cùng seed: frame 30 tay hai người dính nhau/gậy dựng đứng lạ, bà lão mọc thêm sash đỏ (trôi trang phục), frame 90 xuất hiện lưỡi kiếm thứ hai ở tay trái, frame 120 gậy xuyên vùng đầu kiếm sĩ. Chấm ~6/10, kém mạch lạc hơn v05 một chút dù nét hơn.
- Ước lượng chưa đo: 1152x640 peak khoảng 10.3GB vẫn vừa T4; nút thắt Kaggle là thời gian T4 chứ không còn VRAM.

## 2026-12-22 04:01 — Steven chốt test tiếp 1152x640
- Cùng cấu hình v05/v06, chỉ đổi độ phân giải 1152x640 (640 chia hết 32), 121 frame/24fps/seed 42. Đo peak VRAM (ước lượng ~10.3GB), giây render, chất lượng. Script ltx_fp16_1152_test.py trên notebook đang mở.

## 2026-12-22 04:01 — Steven nêu vấn đề LTX không hiểu prompt
- Nhận định: distilled guidance 1 (không CFG) nên prompt chỉ là gợi ý yếu, ảnh khóa chi phối; prompt hiện tại nhiều hành động chồng nhau trong 5 giây. Chuẩn bị sẵn script v08 test guidance 3 + negative prompt (kiếm đôi/trôi trang phục/camera) ở 960x544, chờ Steven chốt sau v07; CFG nhân đôi tính toán mỗi step nên render ước lượng chậm khoảng gấp đôi.

## 2026-12-22 04:02 — Tìm giải pháp LTX không hiểu prompt
- Steven ngắt lượt trước, yêu cầu tìm giải pháp. v07 1152x640 bị hủy giữa chừng, chưa có kết quả xác nhận; kiểm tra file trên notebook ở lượt chạy sau.
- Tra cứu: distilled 0.9.8 là guidance-distilled, hãng khuyến nghị guidance 1.0, STG 0 trong config chính thức; một số triển khai production vẫn dùng guidance 3-3.5. STG không có trong diffusers pipeline LTX đời đầu, chỉ ComfyUI node. Pipeline chính thức là multi-scale hai lượt (downscale 2/3, timesteps riêng), bản em chạy là một lượt scheduler mặc định. LTX hỗ trợ conditioning nhiều ảnh tại frame đích với strength riêng (khóa đầu-cuối/giữa).
- Xếp hạng giải pháp: (1) khóa bằng ảnh đầu-cuối/giữa thay vì chữ, (2) prompt một hành động duy nhất theo trình tự thời gian, (3) multi-scale chính thức, (4) CFG 3 ngoài khuyến nghị hãng, (5) bản dev nhiều bước guidance cao cho cảnh khó, (6) quét seed + cổng QC.
- Test ngay hai biến rẻ nhất trong một lần load: v08 guidance 3 + negative prompt, v09 prompt một hành động guidance 1; cùng 960x544/121 frame/24fps/seed 42 so với v06.

## 2026-12-22 04:51 — Steven lệnh restart
- Lượt test v08/v09 chạy từ 04:02 không trả kết quả, lâu bất thường so v06 khoảng 3 phút. Steven hỏi xong chưa lúc 04:40 rồi lệnh "Restart đi" 04:51. Đã dừng cửa sổ trình duyệt cũ, mở lượt mới: shutdown session notebook small-model-test, mở lại đúng notebook, upload script + keyframe, cài lại gói nếu cần, chạy ltx_prompt_fix_test.py. Kiểm tra luôn file v07/v08/v09 đã kịp xuất trên workspace chưa trước khi chạy lại.

## 2026-12-22 05:36 — Kết quả v08/v09: cả hai cách chữ đều không giải quyết
- Restart thành công dưới 2 phút, sandbox mới, cài lại gói, load 62.5 giây. Workspace không có v07/v08/v09 sẵn, v07 coi như không xuất file. Cảnh báo tokenizer 300>256 truncation, script chạy xong.
- v08 guidance 3 + negative: render 6.6 giây (+50% so v06 4.4), peak 9.8GB, 861,203 byte. QC: hành động đỡ + tia lửa rõ và giữ frame 60-90, một kiếm, nhưng bà lão vẫn mọc sash đỏ, gậy ngắn lại, frame 120 vũ khí nhòe dính nhau, ánh sáng gắt hơn. Bám prompt ~6.5/10, hơn v06 chút, không đáng giá nếu tính tốc độ Kaggle.
- v09 prompt một hành động guidance 1: render 4.1 giây, peak 9.8GB, 1,662,110 byte. QC tệ hơn: katana biến thành gậy gỗ, hai gậy chéo nhau frame 60-90, sash đỏ vẫn mọc, không tia lửa, giáp đơn giản hóa. ~5.5/10.
- Kết luận: sửa chữ/CFG không phải đáp án. Bước tiếp theo đúng là khóa ảnh đầu-cuối (conditioning frame đích) hoặc multi-scale chính thức.

## 2026-12-22 05:36 — Chuẩn bị ảnh khóa cuối cho test đầu-cuối
- Tạo keyframe_end.png bằng sửa ảnh từ keyframe_duel.png: cùng rừng tre/camera/nhân vật, kiếm sĩ lao tới chém xuống, bà lão giơ gậy hai tay đỡ, tia lửa tại điểm chạm, bà lão không sash đỏ. QC full-size: đúng ý, lỗi nhỏ đầu gậy phình cục, kiếm sĩ to/gần camera hơn ảnh đầu một chút nên nội suy có thể phồng tỉ lệ. Chờ Steven chốt mới render conditioning đầu-cuối.

## 2026-12-22 05:42 — Chuẩn bị sẵn script v10 khóa đầu-cuối, chờ Steven chốt ảnh cuối
- Sau khi giao v08/v09 và ảnh keyframe_end.png, Steven chưa chốt render hay vẽ lại. Không tự render theo quy tắc chờ chốt.
- Đã soạn sẵn ltx_flf_test.py để chốt là chạy ngay trên notebook small-model-test đang mở: LTXConditionPipeline + LTXVideoCondition(image, frame_index=0/120, strength=1.0), distilled 0.9.8 FP16 + mã hóa prompt rồi xả encoder như v05/v06, prompt giữ nguyên như v06/v08 để chỉ đổi một biến là khóa ảnh cuối, 960x544/121 frame/24fps/seed 42, 8 step mặc định scheduler (không timesteps tùy chỉnh như v03), guidance 1, image_cond_noise_scale=0.0 theo ví dụ chính thức của LTXConditionPipeline.
- Kiểm tra: keyframe_duel.png 1344x768 và keyframe_end.png 2016x1152 cùng tỉ lệ 1.75 nên resize 960x544 không lệch khung giữa hai khóa; script qua py_compile local (SYNTAX_OK). Chưa chạy trên molab, chưa đo thời gian/VRAM v10.
- Rủi ro còn lại: LTXConditionPipeline chưa từng chạy trong project này (v01-v09 đều LTXImageToVideoPipeline), nên lượt đầu có thể lỗi API/đường chạy; nếu lỗi thì ghi nguyên văn vào LOG rồi sửa, không đổi cấu hình test lặng lẽ.

## 2026-12-22 07:39 — Steven chốt ảnh cuối, render v10 đầu-cuối
- Steven chọn "Chốt ảnh cuối, render đầu-cuối". Chạy ltx_flf_test.py trên notebook small-model-test: khóa frame 0 keyframe_duel.png + frame 120 keyframe_end.png strength 1.0, 960x544/121 frame/24fps/seed 42, prompt giữ nguyên v06. Notebook để từ 05:36 có thể đã thu hồi, restart đúng notebook nếu cần, upload script + hai ảnh khóa, cài lại gói nếu môi trường mới.

## 2026-12-22 07:39 — QC lại khóa cuối trước khi Steven chốt: điểm va chạm ở frame 120 là quá muộn
- Soi lại cặp khóa đầu-cuối: ảnh đầu kiếm đã giương cao, ảnh cuối là đúng khoảnh khắc kiếm chạm gậy tóe lửa. Nếu khóa va chạm ở frame 120/121 thì model phải kéo cú chém suốt 5 giây mới chạm, nhịp sẽ chậm đều kiểu slow-motion và tia lửa chỉ xuất hiện ở frame cuối, không có đoạn giữ/recoil sau va chạm.
- Chuẩn bị thêm biến thể ltx_flf96_test.py (chưa render, chờ Steven chốt): giữ nguyên mọi thông số v10 (960x544/121 frame/24fps/seed 42/8 step/FP16 xả encoder), chỉ đổi frame_index của ảnh cuối từ 120 xuống 96 (va chạm ở giây 4,0, 24 frame cuối để model tự giữ thế/recoil) và làm rõ chủ sở hữu trong prompt: "the swordsman's red sash and the woman's blue robe" thay vì "red sash and blue robe" mơ hồ có thể gắn sash đỏ sang bà lão. File xuất v10b_ltx2b_distilled_fp16_960_flf96.mp4. Script qua py_compile.
- Lưu ý trung thực: đổi prompt làm mất tính một-biến so với v06; nếu muốn so khoa học thuần thì dùng ltx_flf_test.py gốc frame 120. Khuyến nghị thực dụng là bản 96 vì mục tiêu là clip dùng được, không phải thí nghiệm sạch.
- Ảnh khóa cuối vẽ lại thử sáng nay gần như trùng ảnh cũ (đầu gậy vẫn hơi phình, tỉ lệ nhân vật không đổi rõ) nên không thay keyframe_end.png, tránh báo cáo sửa mà không sửa thật.
- Đính chính cùng lượt: lần sửa prompt đầu tiên trong ltx_flf96_test.py không ăn (grep vẫn ra câu cũ), đã sửa lại và kiểm tra grep thấy đúng câu "the swordsman's red sash and the woman's blue robe", py_compile đạt. Steven đã chốt render v10 gốc frame 120 lúc 07:39 nên biến thể 96 chỉ để dành nếu v10 chậm nhịp, không chen vào lượt đang chạy.
- Notebook KHÔNG bị thu hồi: reconnect vào session cũ, workspace/package còn nguyên, không restart.
- Lỗi lần chạy đầu: ValueError "`mu` must be passed when `use_dynamic_shifting` is set to be `True`" tại pipeline_ltx_condition.py retrieve_timesteps (diffusers 0.35.2 không truyền mu; LTXImageToVideoPipeline có tính mu=calculate_shift). Sửa một lần: monkeypatch retrieve_timesteps bổ sung mu=3.505 (video_sequence_length=8160), không đổi cấu hình test. Patch nằm trong bản script trên notebook, bản local ltx_flf_test.py chưa có patch — cần đồng bộ nếu chạy lại.
- Kết quả: load 6,7 giây, peak sau load 15,9GB, sau xả encoder 6,4GB, render 4,6 giây, peak VRAM 9,8GB, 960x544/121 frame/24fps/seed 42. Clip clips/v10_ltx2b_distilled_fp16_960_flf.mp4 1.064.371 byte, ffprobe đúng 960x544/24fps/121 frame/5,04 giây.
- QC Harbor (frame 30/60/90/120 full-size): bà lão KHÔNG mọc sash đỏ ở mọi frame (lỗi cố hữu v06/v08/v09 đã hết), đúng một katana một gậy, tia lửa rõ frame 90/120, frame cuối khớp ảnh khóa cuối. Lỗi còn: frame 30 katana gần như biến mất chỉ còn vệt trắng sau lưng; frame 60 tay hai người dính nhau, vũ khí chéo khó đọc; hướng gậy lật giữa frame 60-90, frame 90 gậy thành vệt cam ngắn. Chấm ~7/10, tốt nhất trong loạt LTX 960. Kết luận: khóa ảnh đầu-cuối giải quyết được phần lớn lỗi bám prompt mà chữ/CFG không giải quyết được.

## 2026-12-22 08:41 — Steven yêu cầu video 10 giây nhịp hành động mạnh
- Kế hoạch: đoạn 1 dùng lại v10 (0-5 giây, lao tới chém, bà lão đỡ tóe lửa), đoạn 2 render mới khóa đầu-cuối (5-10 giây): đầu keyframe_end.png, cuối keyframe_counter.png (bà lão xoay người quét gậy ngang, kiếm sĩ nhảy lùi né, lá bụi tung), nối bỏ frame biên, 241 frame/24fps ~10,04 giây, 960x544, seed 43 cho đoạn 2.
- keyframe_counter.png vẽ bằng edit từ keyframe_end.png, chờ Steven chốt mới render đoạn 2 theo quy tắc.
- 2026-12-22 09:24 Steven chốt ảnh phản đòn. Script ltx_counter_test.py: khóa keyframe_end.png frame 0 -> keyframe_counter.png frame 120, 960x544/121 frame/24fps/seed 43, prompt phản đòn, đã nhúng sẵn mu patch vào bản local. Render đoạn 2 trên small-model-test rồi ghép v10 + v11 bỏ frame đầu đoạn 2 thành bản 10 giây.
- Đoạn 2 v11 xong: load 42,3 giây (môi trường mới cài lại gói), render 4,7 giây, peak 9,8GB, 960x544/121 frame/24fps/seed 43, file 1.987.673 byte. Ghép v10+v11 bỏ frame đầu đoạn 2 -> clips/v12_duel_10s_hanh_dong_manh.mp4, 241 frame, 10,04 giây, 24fps, 960x544, 6.090.519 byte.
- QC Harbor: điểm nối giây 5 liền mạch, không nhảy cảnh. Nhưng giữa đoạn 2 (frame 60 đoạn 2 / giây 7,5) hỏng nặng: cả hai nhân vật bay treo giữa không, nền rừng bị tường bụi vàng nuốt, katana thành hai lưỡi xanh, giáp kiếm sĩ biến mất. Frame 90 đoạn 2 khá hơn nhưng katana hai đầu, gậy phình như chùy, bụi quá dày. Chấm đoạn 2 ~4,5/10, bản 10 giây ~5,5/10. Nguyên nhân khả nghi: khoảng cách pose đầu-cuối đoạn 2 quá xa (đứng đỡ -> quét gậy + nhảy lùi) nên giữa đường model tự chế; khóa giữa hoặc retake seed khác là hướng sửa.

## 2026-12-22 09:55 — Steven chê vũ khí mềm, mặt mờ; thử cách 1 và 2
- v13: đoạn 1 khóa đầu-cuối 1152x640, seed 42, còn lại như v10.
- v14: multi-scale chính thức theo docs diffusers: lượt 1 768x416 timesteps [1000,993,987,981,975,909,725,0.03] output latent, latent upscaler 0.9.7 x2 lên 1536x832, lượt 2 denoise 0.999 timesteps [1000,909,725,421,0], resize về 1152x640. Khóa đầu-cuối cả hai lượt. Script ltx_sharp_test.py chạy cả hai trong một phiên.
- v13 xong: render 8,0 giây, peak 9,8GB (không tăng so 960), 1152x640/121 frame/24fps/seed 42, file 1.285.536 byte. QC: nét hơn v10 rõ, katana thẳng cứng, mặt đọc được, gậy rõ; chấm ~7,5/10. Cách 1 đậu.
- v14 multi-scale hỏng toàn bộ: render 13,5 giây (lượt 1 chỉ 1,1 giây), peak 10,3GB, nhưng hình là nhiễu chấm đỏ/xanh, không dùng được. Cảnh báo divide by zero ở scheduler lượt 2. Nghi nguyên nhân: upscaler/VAE FP16 lệch thang latent so bản chính thức BF16, hoặc timesteps tùy chỉnh va mu patch. Chưa sửa, chờ Steven chọn sửa BF16 hay bỏ multi-scale.

## 2026-12-22 10:10 — Rà lại v14: 3 điểm lệch ví dụ chính thức + đính chính VRAM BF16, soạn v15 chờ chốt
- So script ltx_sharp_test.py với ví dụ multi-scale chính thức của diffusers/Lightricks cho checkpoint 0.9.8 distilled: (1) v14 dùng latent upscaler `Lightricks/ltxv-spatial-upscaler-0.9.7` trong khi checkpoint/VAE là 0.9.8, ví dụ chính thức dùng upscaler 0.9.8; (2) v14 thiếu `tone_map_compression_ratio=0.6` khi gọi pipe_upsample; (3) mu patch cố định seq_len 8160 (đúng cho 960x544) cho cả lượt 1 768x416 (seq 4992) và lượt 2 1536x832 (seq 19968), nên shift lịch bị lệch ở cả hai lượt multi-scale. Cả ba đều là lỗi đường chạy của Harbor, chưa chứng minh điểm nào là nguyên nhân chính của nhiễu đỏ/xanh, nhưng đủ để không kết luận multi-scale/FP16 hỏng.
- Đính chính câu đã nói với Steven lúc 10:05: "sửa BF16 peak sẽ vượt 16GB của T4" là sai. BF16 và FP16 đều 2 byte/tham số; peak 18.9GB ở v04 là do T5 encoder đồng resident, không phải BF16. Với xả encoder như v05-v14, BF16 peak vẫn quanh 10.3GB như v14; rào cản BF16 trên T4 là tốc độ (Turing không có tensor core BF16), không phải VRAM.
- Đã soạn sẵn ltx_multiscale_v15.py (py_compile đạt, CHƯA render, chờ Steven chốt): giữ FP16/xả encoder/khóa đầu-cuối/timesteps/seed 42 như v14, chỉ sửa 3 điểm trên (upscaler 0.9.8, tone_map 0.6, mu theo seq_len từng lượt). Nếu v15 sạch thì multi-scale vẫn dùng được cho Kaggle; nếu vẫn nhiễu thì mới xét BF16 trên molab để phân biệt.
- 2026-12-22 10:18 Steven: "Bỏ hiệu ứng đi, mô hình này yếu lắm" — bỏ multi-scale/v15, không render thêm hiệu ứng trên LTX. Chốt preset LTX 1152x640 khóa đầu-cuối (v13 ~7,5/10) cho cảnh rộng/phụ; cảnh đấu kiếm cận, vũ khí cứng, mặt nét giao tầng hero AniSora/pi-H3.
- 2026-12-22 10:18 Steven đính chính: mặt ổn rồi, hiệu ứng tóe lửa làm không tới, làm lại. v16: cùng khóa đầu-cuối 1152x640, prompt nhấn nổ tia lửa cam + than hồng + vệt sáng tại điểm va chạm, seed 44. Script ltx_sparks_test.py.
- v16 xong: render 8,0 giây, peak 9,8GB, seed 44. QC tệ hơn v13: frame 90 cảnh tối sầm, katana biến mất, tia lửa thành cục lửa cam; frame 105/120 không còn tia lửa. Prompt nhấn hiệu ứng không ăn thua với LTX. Script ltx_sparks_test.py thiếu dòng gọi main, browser phải import gọi tay.
- Hướng sửa: ghép hiệu ứng tia lửa bằng code lên v13 tại điểm va chạm quanh frame 85-105, hạt sáng bắn tia + lóe sáng, tất định và kiểm soát được.
- v17: ghép tia lửa bằng code lên v13 (180 hạt, lóe sáng Gaussian tại điểm chạm frame 82-108, đỉnh frame 90), 1152x640/121 frame/24fps, seed gốc 42, render gốc 8,0 giây. Bản đầu lóe sáng thành đĩa vàng đặc, đã sửa mềm hơn. QC: tia lửa bắn rõ quanh điểm chạm, mặt/kiếm giữ nguyên v13.
- 2026-12-22 10:30 Steven đính chính: bỏ hẳn tia lửa đi (không phải làm mạnh hơn). Đã vẽ keyframe_end_nosparks.png bỏ tia lửa/lóe sáng, chờ chốt mới render lại 1152x640 prompt không tia lửa.
- 2026-12-22 10:31 Steven chốt ảnh không tia lửa. v18: khóa keyframe_duel -> keyframe_end_nosparks, 1152x640/121 frame/24fps/seed 42, prompt bỏ tia lửa. Script ltx_nosparks_test.py có đủ main guard.
- 2026-12-22 10:40 Steven chốt đóng gói một nút. Đã dựng ltx_studio/ltx_studio.py (marimo, upload đầu-cuối, prompt/seed/kích thước, nút Render, model resident, hiện clip + thông số) + README, zip your_files/ltx_studio_molab.zip. Chưa chạy thử trên molab (v18 đang render).
- v18 xong render 8,0 giây peak 9,8GB nhưng QC hỏng nặng giữa clip: frame 60/90 xuất hiện mặt hoạt hình cam khổng lồ che nhân vật, frame 0/120 sạch không tia lửa. Không giao. Retake v19 seed 43 cùng khóa.
- v19 seed 43 render 7,9 giây peak 9,8GB, không tia lửa nhưng QC vẫn lỗi: frame 60 kiếm đôi nằm ngang + bà lão mọc sash đỏ, frame 90 katana biến mất. LTX seed nào cũng có lỗi giữa clip, cần quét seed chọn bản sạch bằng studio một nút thay vì render từng bản qua trình duyệt.
- 2026-12-22 11:13 Steven: clip v17 ổn, chỉ bị tia lửa, clip vừa rồi kém. v20: lấy nền v13, xóa tia lửa/lóe sáng bằng thay pixel sáng quanh điểm chạm bằng nền frame 40 (camera khóa), frame 72-117. QC frame 90 hết tia lửa, còn vệt mờ nhẹ đầu gậy.
- v21: xóa tia lửa mạnh hơn v20 (vùng rộng 230px, ngưỡng sáng/ấm thấp hơn, frame 65-121). QC frame 90/96 hết tia lửa/lóe sáng; còn vệt đầu gậy mờ trôi nhẹ.
- 2026-12-22 11:20 Steven đính chính: ý là render lại không tia lửa (không xóa hậu kỳ). v22 quét seed 44/45/46 trong một lần chạy, khóa keyframe_duel -> keyframe_end_nosparks, 1152x640/121 frame/24fps.
- 2026-12-22 11:22 Steven: sau lượt quét seed này xóa hết notebook, làm lại chỉ còn giao diện bấm nút tương tự piH3 direct (trái option 1/4, phải video 3/4, một khung không scroll).
- Giao diện studio: margin 20px giữa cột trái và cột phải, tránh video tràn che options (Steven chốt 2026-12-22 11:22).
- v22 quét seed xong: 44 render 8,0 giây (kiếm mờ), 45 render 7,8 giây (sạch nhất, không tia lửa, kiếm cứng frame 90, giữa clip kiếm mềm thoáng qua), 46 render 7,6 giây (người khổng lồ che khung, hỏng). Peak 9,8GB cả ba. Giao seed45.
- Tiếp theo theo lệnh Steven: xóa hết notebook, dựng lại giao diện bấm nút kiểu piH3 direct, margin 20px giữa hai cột.
- Dựng studio trên molab chưa xong: đã xóa file ltx_*.py cũ, còn notebook.py + pyproject.toml; upload ltx_studio.py lỗi rồi hủy, chưa test Render. Cần chạy lại upload.
- 2026-12-22 13:58 rà lại ltx_studio.py trước khi chạy lại upload: lỗi layout thật — `mo.hstack(..., gap=20)` trong marimo tính gap theo rem (1rem=16px) nên thành 320px, không phải 20px Steven chốt. Đã sửa gap=1.25 (1.25rem=20px), giữ widths=[1,3] trái 1/4 phải 3/4, py_compile đạt, đóng lại your_files/ltx_studio_molab.zip sạch (chỉ ltx_studio.py + README, bỏ __pycache__). Chưa test trên molab.
- 2026-12-22 14:02 thử chạy lại upload studio từ phiên nền: trình duyệt phiên này chỉ đọc, notebook small-model-test hiện "Read-only preview" + nút Sign In, không upload/chạy cell/bấm Render được nên chưa dựng xong, không đổi gì trên notebook. Preview (cập nhật ~2 giờ trước) vẫn hiện nhiều cell thí nghiệm cũ tới v22, chưa thấy giao diện studio — lượt chạy lại trong chat chính phải kiểm tra cả cell trong notebook.py chứ không chỉ file ltx_*.py đã xóa, và test Render thật mới tính xong.
- 2026-12-22 14:44 Steven chốt chạy lại dựng studio bản sửa gap, test Render thật.
- Studio dựng xong trên molab 2026-12-22: notebook chỉ còn 4 cell studio, trái 1/4 phải 3/4 gap 20px, MODEL READY. Test Render thật seed 45: 1152x640/121 frame/24fps render 8,2 giây peak 19,3GB (encoder resident nên peak cao hơn bản xả encoder 9,8GB). Lỗi đã sửa trên molab: dropdown kích thước value sai nhãn; upload widget trong browser tự động không truyền giá trị nên thêm fallback đọc ảnh khóa từ workspace. Bản ltx_studio.py local chưa đồng bộ hai sửa này. Cột trái còn khoảng trắng lớn, trang editor vẫn scroll do cell code phía trên.
- Ảnh cuối mới nhịp nhanh 10s: keyframe_end_fast10s.png, chờ Steven chốt.
- 2026-12-22 17:07 đồng bộ bản ltx_studio.py local với hai sửa đã chạy thật trên molab: dropdown kích thước value="1152×640 (đã đo)" (nhãn, không phải "1152x640"), thêm fallback đọc keyframe_duel.png/keyframe_end_nosparks.png từ workspace khi upload widget desync. Cải tiến thêm so bản trên molab: kết quả render ghi rõ nguồn ảnh đầu/cuối (ảnh upload hay ⚠️ ảnh mặc định workspace) để render cặp 2 không âm thầm dùng lại ảnh cặp 1. py_compile đạt, đóng lại your_files/ltx_studio_molab.zip sạch (chỉ ltx_studio.py + README). Chưa upload bản này lên molab (Steven đang tự render cặp 1/cặp 2, không đụng notebook đang dùng); bản trên molab vẫn là bản cũ chưa có nhãn nguồn ảnh.
- 2026-12-22 17:11 Steven: tự thử tối đa 10 cách khác nhau ra video 20s. Thêm keyframe_land.png, keyframe_final.png. Script ltx_20s_10ways.py: W1 chain4 1152 s45, W2 chain4 s46, W3 chain2x241, W4 single 481, W5 single 361/18fps, W6 chain4 960, W7 chain4 832, W8 chain4 strength 0.8, W9 khóa giữa 2x241, W10 chain4 91 frame/18fps.
- Thử 20s bằng studio (không cell mới): 1152/241f/12fps s45 render 15,5s peak 22,7GB; 960 render 10,5s; 832 render 7,9s peak 21,9GB; 1152 s46 render 15,5s. Frames dropdown chỉ 81/121/161/241 nên 361/481 không chọn được. Cả 4 clip 20,08s, khung giữa s45/s46 sạch. v23_*.
- Chấm v23 20s s45 theo 10 checkpoint: mặt 7,5; vũ khí 6; trang phục 8; hành động 5; nhịp 4; bối cảnh 8; hiệu ứng 3 (giây 5 tóe lửa lớn dù prompt cấm); lỗi lạ 7; khóa đầu-cuối 8; thông số 10. Tổng theo mục yếu nhất: 3/10, không đạt vì tia lửa + nhịp kéo giãn.
- v24 20s 4 cảnh: cảnh1 v22 seed45 (render 7,8s), cảnh2 seed49 prompt hạ nhẹ (7,6s, sạch), cảnh3 seed45 (7,6s), cảnh4 seed45 (7,6s), đều 1152x640/121/24fps peak 19,3GB studio. Loại: cảnh1 s45 studio mặt trống, cảnh2 s45 cây khổng lồ, s47 tia lửa, s48 nổ sáng (có thể do upload desync fallback).
- v25 tăng tốc v24 lên 3,5 lần hậu kỳ.
- 12 cảnh: thêm khóa k5-k12, mỗi cảnh 121f/24fps tăng tốc 3x hậu kỳ = 20,16s.
- v26 12 cảnh final: seed 51/49/51/52/51/51/53/45/45/45/52/45, mỗi cảnh 121f/24fps/1152x640 render ~7,5-7,7s peak 19,3GB, tăng tốc 3x hậu kỳ = 20,00s. Tỉ lệ đậu lần đầu 5/12, retake 3 vòng mới sạch khung giữa.
- Gói Kaggle 36 cảnh 60s đóng xong, chờ Steven chạy Kaggle.
- Kaggle T4 OOM 14,51/14,56GiB do encoder resident; vá xả T5 sau mã hóa prompt.
- Vá 2: không pipe.to(cuda) toàn bộ, chỉ transformer+VAE lên GPU, encoder CPU từ đầu.
- Vá 4: mã hóa mọi prompt khi transformer còn CPU, xả encoder, rồi mới đưa transformer lên GPU.
- Vá 5: xóa text_encoder sau encode để execution device theo transformer CUDA.
- Kaggle T4 thật: cảnh1 67,5s, cảnh2 70,8s, cảnh3 71,0s, peak 9,8GB. 36 cảnh ước ~42 phút.
- v27 Kaggle 12 cảnh đầu speed3 20,25s. QC giữa cảnh: cảnh3 tia lửa, cảnh10 kiếm phát sáng, cảnh12 nhân vật hoạt hình sai, bụi cảnh2/6/9.

## 2026-12-24 Kaggle 36 cảnh / 60 giây (v28)
- Render Kaggle T4 xong ALL_DONE, cell 2720,606 giây. 36 cảnh, mỗi cảnh 67,5–73,5 giây, peak 9,8GB, seed 45–56 / 55–66 / 65–76.
- Vá quyết định: mã hóa mọi prompt trước khi transformer lên GPU, xả text encoder, pipe.text_encoder=None. Resident encoder và mã hóa từng cảnh đều OOM ~14,5GiB trên T4.
- Tải đủ scene01–36 + results.json về clips/kaggle36/. Ghép tăng tốc 3x: clips/v28_kaggle_60s_36canh.mp4, 1152x640, 24fps, 1452 frame, 60,5 giây (giữ frame đầu trùng ở điểm nối).
- QC frame giữa 36 cảnh: lỗi lặp theo vòng khóa — cảnh 3/15/27 tia lửa, 10/22/34 kiếm phát sáng, 12/24/36 nhân vật trắng hoạt hình sai hẳn, bụi nặng vài cảnh. Chưa retake.
- Đã gỡ báo cáo mỗi phút sau khi xong.
- 2026-12-24 13:04 Steven: tắt Kaggle; nhận định cần dây chuyền làm phim thật chi tiết rồi mới quay lại Kaggle. Đã soạn workspace/film_pipeline_detail/DAY_CHUYEN_LAM_PHIM_CHI_TIET.md dựa số đo T4 thật.
