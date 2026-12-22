# Phương án video nếu mất molab, chỉ còn Kaggle 2×T4

Ngày nghiên cứu: 2026-12-21. Trạng thái: nghiên cứu bàn giấy, chưa đo thật trên Kaggle T4. Mọi thời gian render trên T4 dưới đây là ước lượng suy từ benchmark card khác + báo cáo cộng đồng, phải qua cổng test mới được tin.

## Kết luận một dòng

Không cố chạy pi-H3/AniSora FP8 như trên molab. Phương án tốt nhất là **lai 3 tầng**: 70% thời lượng bằng asset 2D/rig/parallax/thoại (gần như không tốn GPU), 20% cảnh thường bằng Wan2.2 TI2V-5B Turbo GGUF chạy song song 2 card, 10% cảnh cao trào bằng AniSora V3.2 GGUF Q4 (dự phòng: Wan2.2 A14B GGUF Q4 + LightX2V + anime LoRA). Mục tiêu thực tế: 10 phút/tập/ngày dạng lai, không phải 10 phút AI video thuần chất lượng cao.

## Ràng buộc cứng

- Kaggle: GPU T4 x2, mỗi card 16GB riêng (không gộp thành 32GB), quota khoảng 30 giờ/tuần, session tối đa 12 giờ, 1 giờ chạy tính 1 giờ quota dù dùng cả 2 card. RAM 29GB, 4 CPU, đĩa lưu bền /kaggle/working 20GB.
- T4 là Turing 2018: FP16 tensor 65 TFLOPS, băng thông 300-320GB/s, không BF16/FP8/FP4 phần cứng, không SageAttention/FlashAttention2 chuẩn. Hệ quả: mọi checkpoint FP8/NVFP4 (pi-H3, AniSora FP8, LTX-2.x) mất lợi thế tốc độ hoặc không chạy; chỉ dùng GGUF dequant về FP16 hoặc FP16 thuần.
- Quota 30 giờ/tuần = trung bình 4,3 giờ/ngày. Đây là trần sản lượng thật, không phải VRAM.

## Xếp hạng model cho T4

### Tầng bulk (cảnh thường, số lượng lớn): Wan2.2 TI2V-5B Turbo GGUF Q8_0
- File Q8_0 5,4GB, nhu cầu VRAM ước khoảng 9,2GB, vừa thoải mái 1 card T4; bản Turbo là distill 4 step CFG 1, cộng đồng ghi 8 step nét rõ hơn hẳn 4 step nên chốt 8 step.
- Cấu hình đề xuất: ảnh khóa I2V, 832×480, 121 frame/24fps (5 giây) hoặc 97 frame (4 giây), CFG 1, encoder umt5 GGUF Q4_K_M chạy CPU/mã hóa trước toàn bộ prompt rồi unload.
- Ước lượng T4: 2,5-5 phút/clip/card (chưa đo). Chạy 2 worker song song, mỗi worker ghim 1 card.
- Điểm yếu: chất lượng/motion dưới A14B, mặt cận và tay/kiếm dễ hỏng; chỉ dùng cảnh trung/xa, một hành động, camera khóa.

### Tầng hero (cao trào, cận quan trọng): AniSora V3.2 GGUF Q4_K_M
- V3.2 dựa trên Wan2.2 I2V A14B, distill sẵn 8 step CFG 1, chuyên anime nên giữ nét 2D tốt hơn Wan gốc; đây là model Steven đã dùng bản FP8 trên molab (832×480/4 step = 30 giây) nên đã biết chất lượng trần của nó.
- Mỗi expert high/low Q4_K_M khoảng 9,4-9,65GB, chỉ 1 expert nằm trong VRAM tại một thời điểm, expert còn lại nằm RAM/disk mmap. Tổng bộ file khoảng 19GB + encoder + VAE, vượt đĩa bền 20GB nên để ở Kaggle Dataset đính kèm hoặc tải vào /tmp mỗi session.
- Cấu hình đề xuất: 832×480, 81 frame/16fps (5,06 giây), 8 step (3 high + 5 low), CFG 1. Ước lượng T4: 7-12 phút/clip (chưa đo; cộng đồng WanGP trên Kaggle báo 9-15 phút/video cho model 14B).
- Dự phòng nếu loader GGUF của AniSora lỗi: Wan2.2 I2V A14B GGUF Q4_K_M + LightX2V 4-6 step + anime style LoRA ở low-noise. Nhanh hơn (ước 5-9 phút) nhưng nét anime yếu hơn AniSora.
- Không chạy 2 worker hero song song: RAM 29GB + 4 CPU sẽ nghẽn dequant/swap expert. Lịch đúng là GPU0 chạy hero, GPU1 chạy bulk/upscale/RIFE cùng lúc.

### Tầng nháp: LTX-Video 2B distilled
- 8 step, 768×512, trên RTX 3060 đo 45 giây/clip 4 giây (cold). Ước lượng T4 1,5-3 phút/clip.
- Chỉ dùng duyệt nhịp/storyboard động. Chất lượng, motion và nét anime không đủ làm bản final; LTX-2.3/2.5 (22B, FP8, cần 32GB) loại hẳn khỏi T4.

### Loại bỏ
- pi-H3/FastH3: stack NVFP4/FP8 + peak VRAM khoảng 29GB, T4 không có phần cứng tương ứng.
- HunyuanVideo 1.5 step-distilled 480p: 8,3B, 8-12 step, RTX 4090 khoảng 75 giây/clip, nhưng encoder Qwen2.5-VL 7B nặng, không chuyên anime, ước lượng T4 6-10 phút/clip, không thắng AniSora ở cảnh hero cũng không thắng 5B Turbo ở bulk. Chỉ test nếu Wan hỏng identity.
- FramePack, HunyuanVideo 13B, CogVideoX-5B: chậm/offload nặng, không có lợi thế anime.

## Toán sản lượng (ước lượng, chưa đo)

Giả định giữa: bulk 4 phút/clip/card, 2 card song song = hiệu dụng 2 phút/clip 5 giây.

- AI video thuần: 30 clip/giờ quota = 2,5 phút phim/giờ; 30 giờ/tuần = 75 phút thô/tuần; trừ retake 30% còn khoảng 52 phút dùng được/tuần = 7,4 phút/ngày. Không đạt 10 phút/ngày chất lượng cao.
- Nếu bulk đo thật được 2,5 phút/clip: 48 clip/giờ, 120 phút thô/tuần, sau retake khoảng 12 phút/ngày. Đây là lý do phải test trước khi chốt format.
- Dạng lai 10 phút/tập: 7 phút asset 2D/rig/thoại (không tốn quota đáng kể) + 2 phút bulk (24 clip, khoảng 48 phút quota) + 1 phút hero (12 clip, khoảng 1,5-2 giờ chạy 1 card trong lúc card kia làm bulk). Tổng khoảng 2-2,5 giờ quota/tập, nằm trong trần 4,3 giờ/ngày và còn dư cho retake/setup.

## Quy trình vận hành trên Kaggle

1. Chuẩn bị ngoài GPU: kịch bản, shotlist máy đọc được, ảnh khóa (Muse hoặc Illustrious/NoobAI), prompt mã hóa trước. Không đốt quota cho việc nghĩ/sửa prompt.
2. Model để ở Kaggle Dataset riêng đính kèm (đọc từ /kaggle/input) nếu được; nếu không, tải vào /tmp đầu session. /kaggle/working 20GB chỉ chứa hàng đợi, clip đã xong và log; ghi checkpoint sau mỗi clip để session chết vẫn resume được.
3. Hai worker headless (không mở GUI ComfyUI qua tunnel, GUI ăn VRAM và quota chờ): worker A ghim cuda:0, worker B ghim cuda:1, cùng đọc một hàng đợi shot, clip xong ghi ngay kèm seed/thông số.
4. Master 832×480, upscale anime 1,5x lên 1248×720 ở cuối bằng model upscale nhẹ chạy trên card rảnh; hero 16fps nội suy RIFE lên 24fps. Không render trực tiếp 720p trên T4 trừ cảnh hero đặc biệt.
5. Thiết kế cảnh cho T4 thắng: camera khóa, một hành động/clip, cảnh trung/xa, tránh cận tay cầm kiếm, tránh trang phục trắng lớn, tránh đám đông. Cận mặt thoại giao cho asset 2D lip-sync/blink như kiến trúc hybrid đã chốt.
6. Chỉ retake đoạn lỗi, không render lại cả chuỗi.

## Cổng test trước khi cam kết (1 session Kaggle)

Cùng 3 ảnh khóa (thoại trung cảnh, hành động kiếm, cảnh xa) chạy: 5B Turbo Q8 8 step; AniSora V3.2 Q4 8 step; Wan A14B LightX2V 4 và 6 step; LTX 2B distilled. Đo cold/warm, VRAM/RAM đỉnh, hiệu quả song song 2 card, tỉ lệ clip dùng được ngay.

Điều kiện đậu:
- Bulk ≤4 phút/clip/card, dùng được ngay ≥70%, song song 2 card đạt ≥1,6x thông lượng 1 card.
- Hero ≤10 phút/clip, chất lượng tự chấm ≥7,5/10 ở 832×480.
- Nếu bulk trượt: tăng tỉ lệ hybrid lên 80-85% hoặc giảm format xuống 5 phút/ngày, không cố ép quota.
- Nếu hero trượt chất lượng: hero chuyển sang Wan A14B + anime LoRA và chấp nhận nét yếu hơn, hoặc dồn cao trào ít hơn nhưng dài hơn.

## Rủi ro nói thẳng

- Mọi số tốc độ T4 ở đây là ước lượng; chưa có benchmark công khai đáng tin cho đúng cấu hình GGUF này trên Kaggle.
- GGUF dequant trên CPU 4 lõi có thể thành nút thắt khi chạy 2 worker; hiệu quả song song phải đo, không mặc định 2x.
- Quota Kaggle là "khoảng 30 giờ, có thể hơn tùy nhu cầu", không phải cam kết cứng; session có thể bị thu hồi, nên hàng đợi phải resume được.
- Chất lượng trần sẽ thấp hơn pi-H3 trên molab rõ rệt (tự chấm kỳ vọng bulk 6,5-7,5/10, hero 7,5-8/10 ở 480p upscale), không đạt mức Omni Flash.

## Bổ sung 2026-12-21 19:41 — Có model nào đạt khoảng 30 giây/clip 5 giây trên T4 không?

Trả lời ngắn: ở chuẩn chất lượng Steven đã chốt (832×480, anime đẹp, giữ nhân vật, hành động rõ) thì không. Gần nhất là LTX-Video 2B distilled: đo thật trên RTX 3060 12GB, warm 30,1 giây text-to-video và 30,8 giây image-to-video cho clip 832×480, 121 frame/24fps, workflow 7+3 step. T4 yếu hơn về kernel BF16/FP8 và băng thông nên ước lượng 45-75 giây/clip/card khi đã tối ưu (model resident, mã hóa prompt trước, DiT/VAE FP16), chưa đo thật. Chạy song song 2 card thì thông lượng hiệu dụng khoảng 23-38 giây/clip, tức chạm mốc 30 giây/clip về sản lượng chứ không phải độ trễ một clip. Muốn một card chạm khoảng 30 giây phải hạ xuống 640×384 hoặc 768×432, 97 frame, 6-8 step một giai đoạn, và chấp nhận chất lượng/motion yếu hơn.

Các ứng viên tốc độ khác không đạt: Wan2.2 TI2V-5B Turbo Q4_K_M 6 step trên RTX 3060 đã mất 81,2 giây cho 832×480/49 frame (cold, unload giữa các lượt), nên clip 81-121 frame trên T4 vẫn tính bằng phút. AnimateDiff Lightning 4 step đo 3,5 giây/16 frame 512×512 trên RTX 4090, quy đổi sang T4 và 60 frame cho 5 giây thì vượt 90 giây, lại yếu identity. Self-Forcing Wan2.1-1.3B đạt 17 FPS nhưng trên H100, thiên text-to-video, yêu cầu phần cứng cao hơn Kaggle; FastFrames-S 1.3B 2-step là bản research-only. Hệ quả cho phương án Kaggle: nâng LTX-Video 2B distilled từ tầng nháp lên ứng viên bulk tốc độ phải test ngang hàng Wan 5B Turbo, nhưng chỉ giao cảnh xa/trung ít yêu cầu identity; cảnh hero vẫn AniSora/Wan.

## Bổ sung 2026-12-21 20:43 — Model nhỏ hơn mà chất lượng vẫn duy trì?

Có, nhưng phải tách ba nghĩa. (1) Nhỏ file bằng lượng tử hóa Q8 xuống Q5/Q4: chất lượng giữ phần lớn, VRAM giảm, nhưng tốc độ trên T4 không giảm tương ứng vì vẫn phải dequant và tính FP16. (2) Nhỏ tham số bằng kiến trúc mới: Motif-Video 2B đạt VBench 83,76 so với Wan2.2 A14B 84,23 và SANA-Video 2B đạt khoảng 84,05, tức điểm benchmark text-to-video tổng quát gần model lớn. Nhưng cả hai chạy mặc định khoảng 50 step; Motif-Video 2B đo trên H200 ở 1280×736/121 frame/50 step mất khoảng 1176 giây và mặc định cần khoảng 30GB VRAM, nên nhỏ tham số không đồng nghĩa nhanh trên T4. VBench cũng không đo giữ identity nhân vật anime từ ảnh khóa, tay/kiếm hay khóa camera. (3) Nhỏ và distilled ít bước: LTX-Video 2B distilled 8 step vẫn là điểm cân bằng thực dụng nhất cho Kaggle. NAR-0.6B 4-step đạt VBench 83,14 và thông lượng công bố 44 FPS nhưng huấn luyện ở 384×640/12fps, thiên text-to-video nghiên cứu, chưa chứng minh image-to-video anime giữ nhân vật và chưa rõ đường chạy T4, nên chỉ đưa vào danh sách theo dõi.

Cách duy nhất giữ chất lượng khi model nhỏ là thu hẹp miền bài toán: khóa ảnh đầu, một nhân vật/một phong cách bằng LoRA chuyên biệt, một hành động, camera khóa, cảnh xa/trung; hoặc cascade model nhỏ dựng chuyển động rồi refiner/upscale bổ sung chi tiết. Ngoài miền hẹp đó, model 0,6-2B sẽ thua model 5-14B ở identity, tay/kiếm, tương tác nhiều nhân vật và bám prompt phức tạp. Kết luận không đổi: LTX 2B distilled làm bulk tốc độ, Wan 5B Turbo làm bulk chất lượng, AniSora V3.2 GGUF làm hero; không thêm Motif/SANA vào cổng test Kaggle vì số step và VRAM mặc định, chỉ theo dõi NAR-0.6B nếu có weights image-to-video chạy được.

## Bổ sung 2026-12-21 21:57 — Test thật LTX-Video 2B trên molab
Steven chốt thử trên molab, notebook mới small-model-test (RTX PRO 6000, 4 CPU, 32 GiB RAM), không có notebook cũ nào đang chạy lúc vào. LTX-Video 2B base image-to-video từ ảnh khóa rừng tre, 832x480/121 frame/24fps/seed 42: 8 step guidance 1 render 3,2 giây nhưng QC khoảng 2/10 (nhân vật tan từ giữa clip, cuối tan toàn cảnh; lưu ý bản base không phải checkpoint distilled), 30 step guidance 3 render 10,5 giây QC khoảng 5,5/10 (giữ nhân vật/nền/camera tới khoảng khung 90, khung cuối tan, cắt khoảng 1 giây cuối dùng tạm). Peak VRAM BF16 17,3GB vượt 16GB của T4 nên bản Kaggle bắt buộc FP16/lượng tử hóa/offload và chậm hơn số molab. Chi tiết tại ~/workspace/small_model_molab_test/LOG.md.

## Bổ sung 2026-12-21 23:27 — Distilled 2B chạy đúng trên molab
Test phân biệt v04 (cùng checkpoint ltxv-2b-0.9.8-distilled, 8 step mặc định scheduler thay vì timesteps tùy chỉnh) render 3,9 giây trên RTX PRO 6000, peak VRAM 18,9GB, QC khoảng 6,5/10: giữ nhân vật/nền/camera suốt 5,04 giây, hành động đỡ gậy rõ, yếu ở kiếm mỏng dần và giáp bị đơn giản hóa. Tốt hơn bản base 30 step (10,5 giây, khoảng 5,5/10). Lỗi mosaic của v03 là do timesteps tùy chỉnh/monkeypatch, không phải checkpoint. Cấu hình mang sang Kaggle: distilled 8 step mặc định + FP16/lượng tử hóa/offload để vừa 16GB T4. Chi tiết ~/workspace/small_model_molab_test/LOG.md.
