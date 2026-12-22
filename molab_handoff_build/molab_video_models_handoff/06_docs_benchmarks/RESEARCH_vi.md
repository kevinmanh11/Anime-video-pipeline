# Model khác tốt hơn hoặc nhanh hơn AniSora? — 2026-12-19

Mốc so sánh của Steven: AniSora V3.2 FP8 trên molab RTX PRO 6000 96 GB — 832×480, 81 frame 16 fps, 4 bước = 30 giây/clip 5 giây (chuẩn chất lượng); 960×544 = 40 giây; 1280×720 8 bước = 151 giây. Không âm thanh. Chuyên anime, giữ nhân vật/hanfu tốt, yếu ở morph khi khóa đầu-cuối lệch tỉ lệ và biên độ động tác.

Nguồn: tìm Threads + Facebook (nhóm ComfyUI/Stable Diffusion) và đối chiếu web/benchmark độc lập. Bài social phần lớn là quảng bá demo, ít số đo; số dưới đây ưu tiên benchmark có cấu hình rõ.

## Nhanh hơn AniSora, chạy local được

### 1. FastH3 V2 (Hao AI Lab / FastVideo) — ứng viên số 1 để test
- MiniMax H3 chưng cất 8 bước, có âm thanh stereo, 24 fps, khóa đầu-cuối (FL2VA) và tham chiếu nhiều ảnh/video/audio (OmniRef).
- Số hãng công bố trên đúng RTX PRO 6000: clip 5 giây 832×480 = 13,5 giây; 1344×768 = 36,5 giây, tính cả encode/decode/xuất MP4 khi máy ấm. Tức nhanh hơn AniSora khoảng 2,2 lần ở 480p và nhanh hơn cả preset balanced40 trong khi độ phân giải cao hơn, lại thêm âm thanh và 24 fps.
- H3 nói chung giữ tham chiếu/nhân vật và bám prompt tốt hơn Wan, nhưng không chuyên anime: có báo cáo trang phục trôi chi tiết và nét vẽ ngả 3D cel-shaded hơn 2D vẽ tay. Chưa có A/B anime trực tiếp với AniSora.
- Giấy phép MiniMax H3 Community License (Việt Nam không nằm trong vùng cấm EU/Anh/Hàn/Mỹ; thương mại trên 20 triệu USD/năm cần phép riêng).
- Kết luận: khả năng cao vừa nhanh hơn vừa tốt hơn cho cảnh nhiều chi tiết/âm thanh; phải test A/B bằng ảnh khóa Bạch Đằng và hanfu để chấm nét anime.

### 2. pi-H3 1.5 (Lakonik/ComfyUI-piFlow) — nhanh nhất để quét nháp
- H3 chưng cất 2–4 bước, bỏ VAE decoder (DWD), khóa đầu-cuối, âm thanh đồng bộ, chạy trong ComfyUI.
- Đo cộng đồng: RTX 4090 clip 5 giây khoảng 11 giây ở 544p và 18 giây ở 768p; một test trên RTX PRO 6000 cho video 10 giây trong 13–14 giây.
- Chất lượng bị đánh giá là "máy phác thảo, chưa phải production": 2 bước chỉ hợp cảnh đơn giản, bản đầu có lỗi tĩnh điện âm thanh; 1.5 cải thiện nhất quán i2v và giảm nhấp nháy. Không có chế độ tham chiếu.
- Kết luận: dùng quét seed/prompt/biên đạo cực nhanh, không thay bản final.

### 3. LTX-2.5 distilled (Lightricks) — nhanh + âm thanh, nét anime chưa chắc
- Đo độc lập cùng prompt/cùng card RTX 5090: clip 5 giây 1280×704 ấm máy 24,1 giây kèm âm thanh; RTX 5080 16 GB: 1344×768 ấm máy 29,1 giây. Trên PRO 6000 dự kiến nhanh hơn nữa. Khóa đầu-cuối, 24 fps.
- Một test line-art cho thấy LTX giữ nét mực sạch và nhân vật nguyên vẹn suốt clip nhưng chuyển động ít hơn Wan. Model thiên điện ảnh/thật, chưa chứng minh hơn AniSora về sakuga/chiến đấu anime.
- Giấy phép LTX: miễn phí dưới ngưỡng doanh thu 10 triệu USD.
- Kết luận: đáng test A/B thứ hai sau FastH3, nhất là cảnh cần âm thanh và chuyển động máy quay.

### 4. Helios-Distilled (PKU-YuanGroup) — nhanh thô, rủi ro chất lượng
- 14B autoregressive, Apache-2.0, tuyên bố 19,5 FPS trên H100 ở 384×640, sinh video dài tới 1 phút ít trôi.
- Đo độc lập H100 NVL: i2v 261 frame (10,9 giây) mất 39,2 giây ở chế độ chất lượng [2,2,2]; độ phân giải thấp, i2v từng có lỗi lệch train-inference đang sửa, không chuyên anime, không khóa cuối rõ ràng.
- Kết luận: chỉ đáng thử nếu cần video dài một mạch; không phải ứng viên thay AniSora cho shot anime 5 giây.

## Chuyên anime nhưng không hơn

- **AnimeGen-I2V** (AIdeaLab, Apache-2.0): fine-tune Wan 2.2 A14B cho anime. Đo RTX 5090 clip 720p khoảng 150 giây, chậm hơn AniSora nhiều; test cartoon độc lập thấy bóng ma nhân vật ở 2/6 clip; một bài Threads báo 9/18 clip hỏng rõ. Loại.
- **AniMatrix** (Tencent HY): bài báo tháng 5/2026, 15 họa sĩ chuyên nghiệp chấm thắng Seedance-Pro 1.0 ở 4/5 hạng mục anime. Nhưng tới 2026-12-19 chưa tìm thấy weights/code công khai để tải — vẫn là hứa hẹn "sẽ phát hành". Đưa vào danh sách theo dõi.
- **Wan 2.2 gốc + LightX2V**: chậm hơn (khoảng 2 phút/clip 720p trên 5090) và không chuyên anime bằng AniSora.

## Tốt hơn hẳn nhưng đóng/cloud, tốn tiền theo clip

- **Kling 4.0/4.5, Seedance 2.5/2.6, MAGI-2, Wan 3.0**: test anime độc lập tháng 12/2026 cho MAGI-2 và Kling 4.0 đạt 13/14 beat kịch bản, Seedance 2.5 khung hình đẹp nhất, Wan 3.0 rẻ nhất khoảng 0,39 USD/clip 5 giây 720p; MAGI-2 khoảng 0,42 USD/clip kèm âm thanh. Clip dài 30 giây một mạch, tham chiếu nhiều ảnh.
- MAGI-2 bản open Preview thì ngược lại: checkpoint 307 GB, trên một RTX PRO 6000 mất 18–32 phút/clip 10 giây — không dùng local được. Bản flagship 480B chưa mở weights.
- Kết luận: nếu một shot hero đáng tiền, thuê cloud Kling/Seedance/MAGI-2; sản xuất số lượng vẫn local.

## Đề xuất A/B trên molab (chưa chạy, chờ Steven chọn)

Cùng 2 ảnh khóa (hanfu múa kiếm + Bạch Đằng tàu cháy), cùng prompt, đo ấm máy:
1. AniSora chuẩn hiện tại 832×480/30 giây làm mốc.
2. FastH3 V2 832×480 và 1344×768.
3. LTX-2.5 distilled 1280×704.
4. pi-H3 1.5 4 bước 768p làm nháp.
Chấm: nét anime, giữ nhân vật/chi tiết, biên độ động tác, morph, âm thanh, giây/clip. Model nào thắng 2/3 cảnh thì chuyển làm máy chính, AniSora giữ vai trò chuyên anime dự phòng.

## Bổ sung 2026-12-19 18:54 — Wan Animate thì sao?

Wan Animate không cùng loại việc với AniSora. AniSora tự nghĩ chuyển động từ ảnh khóa + prompt. Wan Animate nhận 1 ảnh nhân vật + 1 video lái (driving video) rồi chép chuyển động, biểu cảm, nhịp thời gian của video lái sang nhân vật. Muốn dùng phải có sẵn video động tác tốt: người thật múa kiếm, clip anime, render VRM/rig, mocap.

- **Wan Animate 2** (Alibaba, 8/2026, Apache-2.0): đọc thẳng video lái, không trích skeleton/mặt như bản 1; giữ dáng người riêng của nhân vật, tay/mặt tốt hơn; có bản distilled chạy ComfyUI chính thức. Đo độc lập: RTX 5090 bản distilled 480×848, 81 frame (3,4 giây) mất trung vị khoảng 89 giây; RTX 5080 16 GB khoảng 166 giây. Chậm hơn AniSora rõ (30 giây/clip 5 giây trên molab), mỗi lượt chỉ 81 frame rồi nối lượt. Test 20 tình huống khó: đạt 9, đạt một phần 8, hỏng 3.
- Điểm mạnh cho Steven: động tác có trọng lượng/quán tính thật vì chép từ video lái, đúng tiêu chuẩn chuyển động tự nhiên; nhân vật/hanfu giữ ổn định; kiểm soát biên đạo chính xác từng nhịp. Hợp cảnh nữ kiếm khách múa/đấu kiếm một mình nếu có video lái cầm kiếm tương tự.
- Điểm yếu: không có video lái thì không chạy; kiếm/đạo cụ phải có trong video lái và dễ lỗi khi che khuất, xoay nhanh, tay qua mặt; nhiều nhân vật yếu; âm thanh chỉ chép từ video lái; cảnh Bạch Đằng (tàu, nhiều cung thủ, người nhảy) không hợp.
- **Viggle-Animate** là đối thủ cùng loại đáng chú ý hơn về tốc độ: fine-tune MiniMax H3, thay nhân vật trong video bằng một frame đã vẽ lại, giữ nguyên camera/nền/nhịp; hãng đo 26 giây/clip 124 frame 480×832 trên B200, cần card 96 GB ở bf16 (molab PRO 6000 vừa), có bản ComfyUI int8 pruned 21 GB. Weights theo giấy phép H3.
- Kết luận: Wan Animate 2 không nhanh hơn AniSora và không thay AniSora cho cảnh tự sinh; nó là công cụ riêng cho shot nhân vật cần động tác chuẩn. Muốn thử thì test 1 clip lái múa kiếm 3,4 giây với ảnh hanfu, so với AniSora cùng cảnh; hoặc test Viggle-Animate nếu muốn giữ nguyên nền/camera của video lái.

## Bổ sung 2026-12-19 18:57 — So với Veo 3 của Google có khập khiễng không?

- Nếu so AniSora/LTX/Wan Animate local với danh tiếng Veo 3 thời 2025 về video thật, vật lý, thoại/âm thanh, bám prompt, độ phân giải: khập khiễng thật. AniSora chuẩn của Steven là 832×480 upscale, 16 fps, không âm thanh; Veo 3.1 làm clip 4/6/8 giây, 720p/1080p/4K, 24 fps, âm thanh gốc, tối đa 3 ảnh tham chiếu.
- Nhưng tính đến 2026-12-19, Veo 3.1 đã cũ khoảng 14 tháng: Artificial Analysis chấm Elo 962, hạng 35 text-to-video có âm thanh, trong khi MiniMax H3 open weights đạt 1161 và Wan 3.0/Seedance 2.5/Kling 4.0 đều trên 1140. Tức FastH3 (H3 chưng cất) chạy local nhiều khả năng không thua, thậm chí hơn Veo 3.1 về chất lượng tổng thể, lại 15 giây, tham chiếu 9 ảnh/3 video/3 audio và không tốn tiền theo clip.
- So sánh công bằng với Google hiện tại phải dùng Gemini Omni Flash 1.2 (Elo khoảng 1148–1152), ngang nhóm H3/Kling, không phải Veo 3.1.
- Riêng anime 2D: Veo thiên thật/vật lý, dễ trôi nét vẽ; AniSora chuyên anime có thể giữ phong cách tốt hơn dù thua tổng thể. Wan Animate là việc khác (chép chuyển động), Veo không làm đúng việc đó.
- Chi phí Veo 3.1 API: Standard 0,40 USD/giây có âm thanh (clip 8 giây = 3,20 USD), Fast khoảng 0,96 USD/clip 8 giây, Lite khoảng 0,64 USD; local molab gần như miễn phí biên, retake không giới hạn, không watermark, kiểm soát seed/workflow.
- Kết luận: khập khiễng nếu lấy AniSora đấu Veo về độ thật/âm thanh; không khập khiễng nếu lấy FastH3/H3 đấu Veo 3.1 ở thời điểm tháng 12/2026.

## Bổ sung 2026-12-19 18:59 — So với Gemini Omni Flash 1.2

- Omni Flash 1.2 (Google, GA 2026-11-05): clip 3–15 giây, 720p native (1080p/4K upscale), 24 fps, âm thanh/thoại gốc lip-sync nhiều người nói, tối đa 6 ảnh tham chiếu (3 ảnh cho mỗi nhân vật, tối đa 2 nhân vật), khóa đầu-cuối cho clip 3–10 giây, sửa clip bằng hội thoại và nối dài tới 30 giây. Giá API khoảng 0,07 USD/giây ở 720p (clip 10 giây khoảng 0,70 USD, 15 giây khoảng 1,04 USD), có watermark SynthID, không nhận audio tham chiếu qua API.
- Chất lượng tổng thể ngang nhóm đầu: Elo text-to-video có âm thanh khoảng 1151–1152, MiniMax H3 khoảng 1159–1164, chênh lệch trong vùng nhiễu. Nhưng image-to-video Omni khoảng 1086, dưới H3 khoảng 1133–1134 — điểm quan trọng vì quy trình của Steven đi từ ảnh khóa. LTX-2.5 Elo khoảng 939, thấp hơn hẳn về chất lượng tổng thể dù nhanh.
- Omni mạnh ở thoại, sửa bằng chat, chuyển động máy quay, tiện và rẻ đủ cho shot hero. Local mạnh ở retake miễn phí, kiểm soát seed/workflow, không watermark, H3 nhiều tham chiếu hơn, AniSora chuyên anime, Wan Animate chép chuyển động. Chưa có bằng chứng Omni giữ nét anime 2D tốt hơn AniSora.
- Chi phí theo quy mô: 100 clip 10 giây Omni khoảng 70 USD chưa retake; retake 8 lần mỗi shot thành khoảng 560 USD. Local molab gần như miễn phí biên.
- Kết luận: Omni 1.2 là đối thủ thật, không khập khiễng như Veo 3.1; đáng A/B một clip 10 giây khoảng 0,70 USD với FastH3/AniSora cùng ảnh khóa, nhưng chưa có lý do bỏ local.

## Bổ sung 2026-12-20 — Model khác + distilled/quantized, lọc FREE + OPEN SOURCE

Steven siết điều kiện 08:12: "Phải free và open source nhé". Áp nghiêm túc nghĩa là code + weights tải về chạy local, giấy phép thoáng kiểu Apache-2.0/MIT/OpenMDW, thương mại được, không cấm lãnh thổ, không trần doanh thu. Theo chuẩn này **cả FastH3 lẫn pi-H3 đều không đạt open source thật** vì weights phái sinh MiniMax H3 Community License (cấm EU/Anh/Hàn/Mỹ, trần thương mại) — chúng chỉ là mốc tốc độ/chất lượng để so: FastH3 1344×768 65 giây/clip 5,875 giây ~8,4/10; pi-H3 4-step dense 55 giây ~8,3/10, 2-step 30 giây ~8,0/10 (Spark-Attn đang test riêng). LTX-2.5/Phai-M1 (LTX Community, trần 10 triệu USD), HunyuanVideo 1.5 và SkyReels V3 (community license) cũng bị loại theo chuẩn nghiêm, dù tải free.

### Đạt chuẩn free + open source, đáng xét

1. **FastPAN2 (MBZUAI IFM) — ứng viên số 1 theo chuẩn mới.** PAN 2 29B chưng cất 100 → 8 forward pass, VSA bỏ 90% attention, Apache-2.0 cả code lẫn weights, template ComfyUI core từ 0.48.0, bản INT8 ConvRot 27,5 GB + encoder 9,75 GB + rewriter Qwen3.8-27B W4A8 17,3 GB + Wan VAE. I2V/T2V 1248×704, 24 fps, 5–20 giây một mạch. Arena mù của hãng: win rate 60% so PAN 2 58% và FastH3 43%; RBench 56,97 > PAN 2 54,71; Physics-IQ 48,24 < 50,41. Điểm yếu đúng chỗ đau của Steven: chuyển động T2V ít hơn teacher 11%, I2V khung đầu nhảy/pop 1,45× teacher, **không có âm thanh**, chưa ai đo tốc độ template ComfyUI trên card tiêu dùng/workstation (hãng đo 1×B300: 9,12 giây/clip 5 giây; PAN 2 gốc INT8 trên 5090 là 262 giây/clip 5 giây ở 50 bước CFG, suy ra FastPAN2 có thể quanh vài chục giây trên PRO 6000 nhưng đây là ước lượng, chưa đo). Chưa có bằng chứng nét anime/đấu kiếm.
2. **Cosmos3-Super-Image2Video-4Step (NVIDIA) — chất lượng I2V cao nhất nhóm open, nhưng nặng.** 64B chưng cất DMD2 4 bước không CFG, OpenMDW-1.1 thoáng, thương mại được, từng #1 open-source Artificial Analysis I2V (Elo ~1271, 7/2026). Khuyến nghị 480p, 189 frame; bản FP8 cộng đồng ~64 GB nhưng NVIDIA nói cần multi-GPU H100/H200 hoặc 1×B200, FP8 cần ~93 GiB — PRO 6000 96 GB rất sát trần, cộng activation/VAE dễ OOM; latency 4-step là số suy ra 17,5× chứ chưa đo thật. Hợp shot hero thử một lần, không hợp máy sản xuất 10 phút/ngày. Cosmos3-Nano 16B vừa PRO 6000 hơn nhưng không có bản 4-step I2V chuyên dụng tương đương và chậm ở 35 bước.
3. **Wan 2.2 + LightX2V Lightning / AniSora V3.2 — Apache-2.0, đã quen tay.** Wan2.2 I2V A14B distilled 4 bước, FP8/INT8 ~15 GB/expert; đo H200 640×640 81 frame: FP8 23,1 giây, nhanh hơn FP16 9%, GGUF Q8–Q3 chậm hơn FP16 2–5% (quantized chủ yếu để vừa VRAM, không nhanh hơn khi card đã đủ chỗ). Không âm thanh, 16 fps ở bản 14B, chất lượng tổng thể dưới H3; AniSora là bản fine-tune anime của họ hàng này và Steven đã có chuẩn 30 giây/clip 5 giây 832×480. Đây là đường open source an toàn nhất cho nét anime, nhưng không thắng FastH3/pi-H3 về tổng thể.
4. **LingBot-Video MoE-DMD 30B-A3B — Apache-2.0, 8 bước, nhưng lệch miền.** TI2V 832×480 24 fps, ~3B active, FP8 experts; huấn luyện nặng dữ liệu robot/embodied, prompt JSON cấu trúc + rewriter 27B, không âm thanh, peak ~82 GB theo nhóm tác giả, bản GGUF cộng đồng chạy chậm kiểu streaming RAM. Chưa có bằng chứng anime/đấu kiếm; chỉ đáng thử nếu FastPAN2 hỏng.
5. **Helios-Distilled 14B — Apache-2.0, nhanh nhưng độ phân giải thấp.** I2V 261 frame (10,9 giây) mất 39,2 giây trên H100 NVL ở chế độ [2,2,2], trần thực tế 384×640, không âm thanh, không chuyên anime. Loại khỏi vai máy chính.
6. **MAGI-2 Preview 114B — Apache-2.0 nhưng quá chậm local.** NVFP4 cộng đồng trên đúng PRO 6000: 18 phút 31 giây/clip 1080p (3+5 bước) tới 32 phút 47 giây 540p 100 bước. Loại.
7. **SANA-Video 2.5 few-step — loại vì hai lý do:** bản phát hành chỉ text-to-video (không khóa ảnh đầu vào cho pipeline của Steven; bản reference trong paper chưa phát hành weights) và bản few-step/VAE âm thanh dính giấy phép MiniMax H3 dù base Apache-2.0. Số GB200 2,9 giây/clip 5 giây 4 bước không chuyển thẳng sang PRO 6000 được.

### Bài học quantized trên PRO 6000 96 GB

- GGUF/Q4/Q8 và weight-only NVFP4 chủ yếu giúp **vừa VRAM**; khi model đã vừa, chúng thường bằng hoặc chậm hơn FP16/FP8 vì dequant (Wan GGUF chậm hơn 2–5%; Cosmos NVFP4 dequant chậm ~4× FP8; LTX NVFP4 25,78 giây chậm hơn INT8 23,62 giây trên 5090).
- Quantized chỉ nhanh thật khi có kernel fused đúng định dạng: FP8 scaled (~9% ở Wan), INT8 ConvRot, hoặc NVFP4 W4A4 fused + Spark như bản pi-H3 NVFP4 GPTQ cộng đồng (12,5 giây/clip 5 giây 1344×768 trên 5090) — nhưng bản đó phái sinh H3 nên bị loại theo chuẩn open source nghiêm của Steven.
- Đòn bẩy tốc độ lớn nhất vẫn là **distilled ít bước + sparse attention**, không phải nén file.

### Kết luận 2026-12-20

Chưa có model free + open source thật nào được chứng minh tốt hơn FastH3/pi-H3 cho đúng việc của Steven (khóa ảnh i2v + đấu kiếm anime + âm thanh + 768p). FastPAN2 là ứng viên duy nhất có cơ hội tiệm cận/vượt về tốc độ và độ dài shot 20 giây trong nhóm Apache-2.0, đổi lại mất âm thanh gốc và rủi ro pop khung đầu/chuyển động yếu. Thứ tự test đề xuất nếu Steven giữ chuẩn nghiêm: (1) FastPAN2 INT8 cùng cảnh bà lão 5 giây + một shot 10–20 giây, đo ấm máy trên PRO 6000; (2) chỉ khi FastPAN2 hỏng mới xét LingBot DMD; Cosmos3-Super-4Step để dành shot hero. Nếu Steven nới chuẩn thành "tải free, chạy local, Việt Nam dùng được" thì pi-H3 NVFP4 GPTQ + Spark là nâng cấp tốc độ lớn nhất hiện thấy.

### Đính chính cùng ngày 08:13 — Steven: "Bỏ qua đoạn giấy phép đi"

Bỏ lọc giấy phép, chỉ xét tải free + chạy local + tốc độ/chất lượng cho khóa ảnh đấu kiếm anime có âm thanh, thứ tự đổi hẳn:

1. **pi-H3 4-step NVFP4 GPTQ + fused kernel + Spark (cộng đồng Maximilian228) — nâng cấp tốc độ lớn nhất.** Đo của tác giả trên RTX 5090, 1344×768, có âm thanh, ấm máy: **12,5 giây/clip 5 giây, 27,5 giây/clip 10 giây**, so pi-H3 INT8 + Spark workflow thường khoảng 22 giây/clip 5 giây (đo cộng đồng khác) và bản dense Steven vừa đo 55 giây/clip 5,875 giây trên PRO 6000. Chất lượng đo teacher-forcing so BF16: PSNR 30,5–31,7 dB so sàn nhiễu BF16-vs-BF16 33,4 dB, tác giả nói frame sạch, khác ở chi tiết mịn. PRO 6000 Blackwell cùng sm_120 với RTX 50 nên kernel NVFP4 W4A4 về nguyên tắc chạy được; rủi ro là installer gốc cho Windows + ComfyUI ghim 0.46.3 + node Triton, đem lên molab Linux phải cài tay. Ước lượng nếu số 5090 chuyển được: clip 5,875 giây khoảng 15 giây, 102 shot cho 10 phút phim khoảng 25 phút GPU một lượt.
2. **Phai-M1 distilled INT8 (fine-tune LTX-2.5 cho animation 2D/3D Trung Quốc + stylized CG) — model khác họ đáng test nhất.** Cùng tốc độ họ LTX: bản LTX-2.5 distilled INT8 đo độc lập 23,62 giây/clip 5 giây 1280×704 kèm âm thanh trên RTX 5090 ấm máy; có I2V + khóa đầu-cuối. Chưa có benchmark độc lập cho Phai-M1, LTX gốc Elo thấp và chuyển động ít hơn H3, nên đây là canh bạc nét anime, không phải chắc thắng.
3. **FastPAN2** giữ vị trí thứ ba: shot dài 20 giây hấp dẫn nhưng không âm thanh + pop khung đầu.
4. **Nhánh chất lượng H3 8 bước** nếu muốn final đẹp hơn pi-H3 4 bước mà vẫn nhanh hơn FastH3 đã đo: LightX2V Turbo 8-step đứng đầu arena i2v mù; Alibaba Acc PDD 8-step cho biên đạo tiến triển tốt hơn ở cảnh đấu kiếm dài (4-step dễ kẹt pose); DMAD 8-step tuyên bố hơn bản 4-step của chính họ. Chỉ chọn một, LoRA chưng cất không chồng nhau được.
5. Không đáng: FastH3 Trim (hãng đo nhanh hơn V2 khoảng 11%), HyperFlow Flash + pi-H3 adapter (20,2 so 22 giây, thoại kém hơn), H3-Tiny FewStep (chỉ Ref2VA), SANA-Video 2.5 (chỉ T2V bản phát hành), Cosmos3-Super-4Step (shot hero, sát trần VRAM).

Kết luận sau đính chính: không model khác họ nào chứng minh tốt hơn họ H3 cho việc của Steven; đường thắng rõ nhất là **giữ pi-H3 và đổi bản quantized/kernel** (NVFP4 GPTQ + Spark), Phai-M1 là phép thử khác họ duy nhất đáng một lượt A/B.

### Họ Wan có tốt không? (Steven hỏi 2026-12-20 08:19)

Tốt, nhưng là hạng hai cho việc của Steven. Wan local tải được chỉ tới **2.2 (7/2025)**; 2.5/2.6/2.7/3.0/HappyWan đều API-only, không weights. Wan2.2 I2V A14B không âm thanh, 16 fps ở bản 14B; TI2V-5B được 24 fps 1280×704 nhưng model nhỏ/yếu hơn và bản tối ưu NVFP4+SageAttention+FirstBlockCache trên RTX 5090 vẫn mất 50,83 giây cho clip 3,38 giây ở 20 bước — chậm hơn hẳn pi-H3 NVFP4. So cùng ảnh đầu, H3 giữ mặt/nhân vật và nhất quán tốt hơn Wan2.2; benchmark vật lý/VBench-I2V cũng nghiêng H3. Điểm mạnh thật của họ Wan: hệ sinh thái LoRA/ControlNet/VACE lớn, AniSora là nhánh fine-tune anime Steven đã đo 30 giây/clip 5 giây 832×480, và Wan Animate chép chuyển động từ video lái. Kết luận giữ nguyên: Wan/AniSora là chuyên gia anime + chép động tác, không phải máy chính thay FastH3/pi-H3.
