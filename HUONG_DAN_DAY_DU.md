# HƯỚNG DẪN ĐẦY ĐỦ — Làm lại pipeline video AI local từ đầu

> Viết 2026-12-22 từ kinh nghiệm thật đã đo trên molab (RTX PRO 6000 96GB).
> Số giây render trong tài liệu này là **số đo thật**, trừ chỗ ghi rõ "ước lượng".
> Mục tiêu gốc: 1 clip 10 phút/ngày chất lượng ngang Gemini Omni Flash, chạy local/free.
> Ngân sách GPU khoảng 100k VND/tháng — tiền chỉ để cứu hộ khi mất molab.

---

## 0. Lấy code về (máy mới / tài khoản Muse khác)

1. Clone repo private này:
   ```bash
   git clone https://github.com/kevinmanh11/Anime-video-pipeline.git
   cd Anime-video-pipeline
   ```
2. Repo chỉ chứa code + tài liệu + LOG. **Không có** model weights, clip mp4, ảnh khóa lớn, token.
   Model do script tự tải từ Hugging Face khi chạy lần đầu.
3. Đọc theo thứ tự: file này → `README.md` → `LOG.md` + `VERSIONS.md` của project định chạy.

Bản đồ thư mục:

| Thư mục | Việc |
|---|---|
| `small_model_molab_test/` | LTX-Video 2B distilled + `ltx_studio/ltx_studio.py` (studio một nút) |
| `pih3_portable/` | Gói pi-H3 portable chạy SSH trên máy GPU bất kỳ |
| `anisora_molab/`, `ltx25_molab/` | Script AniSora V3.2 / LTX-2.5 |
| `molab_handoff_build/` | Gói bàn giao model molab (AniSora/FastH3/pi-H3/Kijai) |
| `anime_fight_rig/`, `hybrid_pilot/`, `part_editor/` | Rig nhân vật, pilot hybrid, tool chỉnh bộ phận |
| `custom-skills/` | Skill đóng gói (keyframe khóa, VRoid 2.5D…) |
| `kaggle_t4_video_plan/`, `gpu_cloud_survey/`, `model_alternatives_research/` | Nghiên cứu GPU dự phòng, model thay thế |

---

## 1. Kinh nghiệm dùng molab (đọc kỹ, tránh mất buổi)

### 1.1 Quy tắc vàng
1. **Test mới = notebook mới sạch.** Shutdown notebook cũ, mở notebook mới, không dựng test chồng lên notebook cũ, không để lại cell rác (đã từng có cell token sót lại gây rối).
2. **Không chạy 2 notebook GPU song song** trừ khi chủ đích thử song song và đã kiểm tra chính sách. Chính sách molab (cập nhật 2026-12-04): cấm remote-control kiểu SSH, bypass editor marimo bằng UI khác như ComfyUI headless, chạy job non-interactive kiểu GPU farm, proxy/expose compute, nhiều tài khoản lách giới hạn — vi phạm có thể bị terminate/ban không cảnh báo. Đường chính vì vậy là **marimo direct trong notebook**, không ComfyUI headless.
3. **Kẹt "Scheduling sandbox" / "invalid response"**: tắt đi bật lại (shutdown/restart session) ngay, đừng reload chờ vô hạn. Quá 2 phút cell không lên thì mở trình duyệt trực tiếp xử lý tay.
4. **Sandbox có thể bị thu hồi** qua đêm/nghỉ lâu (đã xảy ra sáng 2026-12-21). Coi workspace notebook là tạm: code giữ ở GitHub/local, clip render xong tải về ngay, đừng để bản duy nhất trên molab.
5. Session tối đa khoảng 12 giờ; GPU là RTX PRO 6000 Blackwell 96GB, 4 CPU / 32 GiB RAM. Truy cập GPU đang được xét duyệt, ưu tiên người dùng học thuật đã xác minh — đừng coi molab là vĩnh viễn, luôn có phương án dự phòng (mục 7).

### 1.2 Cách tổ chức notebook cho nhanh
- **Một notebook một việc, ít cell, cell ngắn.** Code dài tách thành file `.py` riêng, cell chỉ gọi. Notebook nhồi code dài từng gây lỗi khó sửa.
- **Đóng gói thành studio một nút**: nạp model một lần, giữ model resident trong VRAM, các lần render sau chỉ tốn đúng giây GPU. Đây là khác biệt lớn nhất: render LTX chỉ 8 giây nhưng điều khiển qua giao diện trình duyệt từng bước (upload script, cài gói, nạp model, tải mp4) tốn 6–9 phút/clip. Studio một nút cắt hết phần đó.
- Studio chuẩn đã chốt: 5 cell, một khung hình không scroll, trái 1/4 option, phải 3/4 video, tab "Xem lại" tối đa 5 video gần nhất, có nút tải về ngay khi xong.
- **Chỉ dùng Upload ảnh, không dùng Path** (đã bỏ Path theo yêu cầu). Upload có thể desync sau khi nghỉ lâu → reload notebook là nối lại.
- Output marimo vượt 10MB sẽ lỗi hiển thị (video/ảnh nhúng base64). Preview thu về 640px JPEG.
- Timer chạy liên tục từng giây không chạy trong iframe molab (script inline bị sanitize); chỉ tin số "Done" cuối và timestamp trong log.
- Tên biến trong cell marimo dễ đụng nhau: dùng alias kiểu `_subprocess`, `_sys` cho import trong cell.
- Cell viền vàng "đang chạy" có thể là trạng thái cũ giả: xác minh bằng tiến trình thật / dung lượng workspace, đừng tin màu viền.

### 1.3 Kỷ luật render
- **Chờ chốt mới render**: chuẩn bị kịch bản + ảnh khóa trước, tự QC đồng nhất ở full-size, được duyệt mới chạy render.
- Cảnh nào xong tải/show ngay cảnh đó, kèm **fps, seed, độ phân giải, thời gian render** — luôn luôn.
- Đoạn nào lỗi **retake đúng đoạn đó**, không render lại cả clip.
- Ghi mọi bước tạo + lỗi + nguyên nhân + cách sửa vào `LOG.md` của project **trong lúc làm**. Clip đặt tên `vNN_mota` trong `clips/`, ghi vào `VERSIONS.md` để rollback/forward.
- Đánh giá cực kỳ khách quan/khắt khe: điểm yếu nhất trước, phân biệt số đo thật với ước lượng/tuyên bố hãng.

---

## 2. Đường nhanh nhất: LTX Studio một nút trên molab

Hợp cảnh rộng, nhân vật nhỏ, hành động phụ. Trần chất lượng khoảng 7,5/10 ở preset dưới.

1. Mở molab → tạo **notebook mới sạch** (shutdown notebook GPU cũ trước).
2. Upload `small_model_molab_test/ltx_studio/ltx_studio.py`, mở file đó.
3. Chờ cell model in **MODEL READY** (lần đầu tải model + cài gói vài phút, chỉ một lần mỗi session).
4. Upload **ảnh đầu + ảnh cuối** (khóa đầu-cuối là yếu tố quyết định, xem mục 3.2), sửa prompt/seed.
5. Bấm **Render**. Clip hiện ngay dưới nút; các lần sau model đã resident nên chỉ tốn giây GPU.
6. Tải clip về ngay, ghi `VERSIONS.md` + `LOG.md`.

Preset đã đo: **1152×640 / 121 frame / 24fps / 8 step / seed 42 → render 8,0 giây, peak VRAM 9,8GB**, khoảng 7,5/10 (kiếm cứng, mặt đọc được). Lưu ý studio mới kiểm tra cú pháp khi đóng gói; lần chạy đầu trên molab nếu lỗi thì sửa theo log cell, đừng đổi preset vội.

---

## 3. LTX-Video 2B distilled — số đo và bài học

### 3.1 Bảng preset đã đo (molab PRO 6000, 121 frame, 24fps, seed 42)

| Bản | Cấu hình | Render | Peak VRAM | Điểm | Kết luận |
|---|---|---|---|---|---|
| v01 | base 8 step, 832×480 | 3,2s | 17,3GB | ~2/10 | Nhân vật tan hình, bỏ |
| v02 | base 30 step, 832×480 | 10,5s | 17,3GB | ~5,5/10 | Vẫn tan giây cuối |
| v04 | distilled 0.9.8, 8 step mặc định, 832×480 | 3,9s | 18,9GB | ~6,5/10 | Giữ nhân vật suốt clip |
| v05 | distilled FP16 + xả T5 encoder, 832×480 | 3,4s | **9,4GB** | ~6,5/10 | Vừa T4 16GB (dư 6,6GB) |
| v06 | như v05, 960×544 | 4,4s | 9,8GB | ~6/10 | Nét hơn, trôi sash/kiếm đôi |
| v10 | khóa đầu-cuối, 960×544 | 4,6s | 9,8GB | ~7/10 | Hết sash đỏ |
| v13 | khóa đầu-cuối, **1152×640** | 8,0s | 9,8GB | **~7,5/10** | **Preset chốt** |
| v14 | multi-scale 768→1536 | 13,5s | 10,3GB | hỏng | Nhiễu toàn bộ, chưa kết luận (script lệch 3 chỗ) |

### 3.2 Bài học cốt lõi
1. **Bám prompt chữ rất yếu** (guidance-distilled chạy guidance 1, không CFG; ảnh khóa chi phối, prompt chỉ là gợi ý). Ép guidance 3 + negative (v08) chỉ đỡ chút, prompt một hành động (v09) còn tệ hơn. **Khóa ảnh đầu-cuối (frame 0 + frame cuối, strength 1.0) mới giải quyết phần lớn lỗi** — hết sash đỏ, giữ pose/trang phục.
2. **Đừng tự chế timesteps**: v03 dùng timesteps tùy chỉnh + vá bỏ sigmas → vỡ mosaic 0,5/10. Lỗi ở lịch tự chế, không phải checkpoint. Dùng 8 step mặc định của scheduler.
3. **FP16 + xả encoder** là chìa khóa vừa card nhỏ: mã hóa prompt bằng T5 trước, cast `prompt_embeds` sang float16, rồi xả text encoder, mới render. Load đồng resident peak 15,9GB sát trần T4; mã hóa tuần tự/trước peak render chỉ 9,4GB. Quên cast float16 → lỗi dtype BF16/Half.
4. **BF16 không tốn VRAM hơn FP16** (đều 2 byte). Peak cao hồi đầu là do encoder nằm chung VRAM. Rào cản BF16 trên T4 là tốc độ (không có phần cứng BF16/FP8), không phải VRAM.
5. **Tăng độ phân giải gần như không tăng VRAM** ở model này (960→1152 vẫn 9,8GB) nhưng render chậm gần gấp đôi. Mặt mờ/vũ khí mềm ở khung rộng là giới hạn pixel + nén latent: render thẳng 1152×640 sửa được phần lớn, chồng hiệu ứng thì không.
6. **Hiệu ứng tia lửa bằng prompt là cầu may** (v16 tệ hơn v13). Muốn tia lửa thì ghép hạt bằng code ở hậu kỳ (v17, tất định, chỉnh mạnh/yếu một thông số), hoặc bỏ hẳn — chốt cuối là bỏ.
7. **Pose đầu-cuối quá xa nhau** → giữa đoạn nhân vật bay treo, nền vỡ (v11 ~4,5/10). Chia đoạn ngắn hơn, pose khóa gần nhau hơn.
8. Cùng seed đổi độ phân giải = quỹ đạo chuyển động khác; đừng so "ổn định" giữa hai độ phân giải bằng một seed.
9. Đường dẫn checkpoint Hugging Face: dùng `blob/main`, đừng để nhân đôi `resolve/main`. Module đúng chứa `ltx_video`. Bản đã chạy: diffusers 0.35.2, transformers 4.57.3.

Script từng bản nằm ngay trong `small_model_molab_test/ltx_*.py`, đối chiếu `VERSIONS.md` để biết script nào ra clip nào.

---

## 4. pi-H3 — đường chất lượng chính (cận mặt, cao trào)

### 4.1 Số đo đã chốt
- **Đường ảnh khóa i2v là chính** (~8,4–8,5/10); character-reference (ref) vẽ lại nhân vật (~7,8/10), chỉ phụ.
- Spark-Attn 4-step 1344×768: **30 giây**/clip 5,875s, ~8,3/10. NVFP4 warm 28,1s — không phải bước nhảy tốc độ, đừng kỳ vọng.
- Direct marimo (không ComfyUI): warm clip 5,04s **20,48s** cache-hit; 10,125s **41,21s**. Lạnh (gồm nạp/compile) 53,83s, ấm cache-hit 14,96s ở 1152×640.
- **Preset sản xuất: 1152×640 / steps 4 / 18fps = 2,60 giây máy cho 1 giây phim** (10 phút phim ≈ 26 phút render một lượt). Nút thắt quyết định là **tỉ lệ retake**, không phải tốc độ thô: retake +30% → tỉ lệ hiệu dụng ~3,38:1.
- **Chiều cao render phải chia hết cho 32.** 1152×648 và 1088×612 đều trôi dọc/wrap cắt đầu chân (latent snap 648→640 rồi encode kéo giãn lại); 1152×640 sạch. Prompt "khóa camera" không sửa được lỗi này.
- Nhịp chuẩn: **render clip 10 giây nhịp nhanh (10–12 beat, không đứng vòng vo), tăng tốc 1,5× ở hậu kỳ** thành ~6,7s/cảnh; không render nhịp x2 nữa. Cắt ~0,6s đệm reset cuối mỗi clip.
- Chain nối đoạn còn duplicate người/reset cuối đoạn; oneshot dài tránh duplicate nhưng reset gần cuối. Lỗi đoạn nào retake đoạn đó.
- Kijai 2-step hết vệt ngang nhưng chậm (84,1s/10,125s; kèm Spark 40,1s) — chỉ cứu chất lượng. Vệt ngang là do DWD, không phải Spark.
- Nháp 512×288 chỉ duyệt nhịp/bố cục; không dự đoán được lỗi cận mặt bản cuối.
- Đổi fps chỉ đổi độ dài phát (frame ÷ fps), không đổi thời gian render khi giữ nguyên số frame.

### 4.2 Chạy lại
- Trên molab: notebook direct 5 cell (mục 1.2), Upload ảnh khóa, preset 1152×640/steps 4/18fps. Gói bàn giao model: `molab_handoff_build/` (AniSora/FastH3/pi-H3 Spark/NVFP4/Kijai, đọc `START_HERE_FOR_AI.md` trong gói trước).
- Ngoài molab: `pih3_portable/` — cài một lệnh qua SSH, queue chạy tuần tự có resume/log từng shot (seed/độ phân giải/fps/giây render), tự chặn chiều cao không chia hết 32. Chỉ profile Blackwell INT8+Spark (~42,3GB model) đã đo end-to-end; profile card khác (FP8/INT8 ~53,7GB) chưa render thử — shot đầu trên máy mới là shot đo, đừng hứa tốc độ.

### 4.3 Cổng quyết định trước khi dựng batch 10 phút
Chạy 10 shot liên tục ở preset chốt, đo tỉ lệ dùng được ngay. **Đậu ≥8/10 mới dựng batch**; dưới đó sửa khâu ảnh khóa/QC trước, đừng đổ GPU vào batch.

---

## 5. AniSora V3.2 FP8 — chuyên nét anime/hanfu, cảnh rộng

- Chuẩn tốc độ: **turbo 832×480 / 4 step = 30 giây/clip 5s**. Bản đẹp: **balanced40 960×544 / 4 step = 40 giây**. Ưu tiên độ phân giải hơn số step.
- 3 step vỡ cảnh + lộ watermark bilibili — 4 step là sàn. turbo20 (640×368, 20s) và turbo10 (512×288, 10s) đã bị chê xấu, bỏ.
- Native 832×480, 16fps, không audio; mạnh khung tĩnh/rộng nhân vật nhỏ (~8,2/10), yếu cận mặt và hai người chạm kiếm.
- Kiếm mỏng/mờ dần: sửa bằng ảnh khóa kiếm dày thép sẫm + prompt/negative, không sửa bằng tăng step.
- Setup tải 4 file FP8 ~37GB (Kijai HIGH/LOW + umt5 + wan_2.1_vae), không cần token, không phải weights gốc 126GB. Script trong `anisora_molab/`.
- Chạy song song 2 instance turbo20 được ~25% thông lượng (khác FastH3/pi-H3: song song không tăng thông lượng, chỉ chậm hơn tuần tự).

Phân vai ba tầng đã chốt: **cảnh xa VRoid/VRM diễn thật → zoom/cận mặt asset 2D (pose/lip-sync/blink) → hành động/cao trào mới dùng video model**, camera khóa. LTX làm cảnh rộng/phụ, AniSora nét anime/hanfu, pi-H3 giữ hình ảnh cuối cận mặt/cao trào.

---

## 6. Quy trình sản xuất một cảnh (áp cho mọi model)

1. **Canon/character sheet trước**: một nhân vật một sheet chuẩn; mọi ảnh khóa đối chiếu sheet ở full-size, sai là vẽ lại trước khi render. (Bài học đắt: set 6 cảnh từng sai nhân vật, thừa ông lão, thiếu 2 ảnh vì QC qua ảnh nhỏ.)
2. **Shotlist**: mỗi shot một hành động rõ, nhịp dày; pose đầu-cuối gần nhau nếu khóa hai đầu.
3. **Ảnh khóa**: giữ nguyên mọi chi tiết + tỉ lệ nhân vật/bối cảnh giữa các khóa, chỉ vài chi tiết di chuyển. Đếm đủ số ảnh, đúng thứ tự, trước khi gửi duyệt.
4. **Chờ chốt** rồi mới render (mục 1.3).
5. **QC clip ở full-size**, soi kỹ: kiếm tách đôi/hai đầu, nhân vật nhân đôi, tỉ lệ người nhảy/lớn bất thường, đầu ngửa, bàn/gậy gãy, reset cuối đoạn, khựng điểm nối. Điểm yếu nhất nêu trước.
6. **Retake đúng đoạn lỗi**, đổi một biến mỗi lần (seed hoặc ảnh khóa hoặc preset — không đổi tất cả rồi không biết cái gì sửa được lỗi).
7. **Hậu kỳ**: cắt đệm reset cuối clip, tăng tốc 1,5× nếu render nhịp nhanh, crossfade ngắn ở điểm nối nếu khựng, nội suy fps (RIFE/minterpolate) chỉ sau render để mượt — RIFE không biên đạo chuyển động mới.
8. Ghi `LOG.md` + `VERSIONS.md`, báo fps/seed/độ phân giải/giây render.

---

## 7. Nếu mất molab — dự phòng đã khảo sát

- **Kaggle 2×T4 không thay được molab** cho pi-H3/AniSora: VRAM không gộp, không BF16/FP8 phần cứng, quota ~30 giờ GPU/tuần, đĩa bền 20GB < bộ model 37–44GB. Nhưng **LTX 2B distilled FP16 vừa một T4** (peak 9,4–9,8GB); tốc độ T4 ước lượng chậm hơn molab **8–15 lần** (chưa đo thật: clip 5s preset 1152×640 molab 8s → T4 khoảng 64–120s). Hai T4 chạy song song hai clip thì thông lượng gấp đôi một card. Chi tiết: `kaggle_t4_video_plan/RESEARCH_vi.md`.
- Bộ lâu dài đề xuất: molab chính + **Modal 30 USD/tháng credit lặp lại** (~8,8 giờ PRO 6000/tháng) + ZeroGPU/Kaggle phụ. Credit một lần (Vultr/Civo/OVH/AceCloud…) chỉ nhận khi workload sẵn sàng đốt trước hạn; AceCloud hạn 7 ngày từ ngày tạo tài khoản + KYC giấy tờ Ấn Độ, chưa rõ tài khoản Việt Nam qua được — đừng tạo sớm. Chi tiết: `gpu_cloud_survey/RESEARCH_vi.md`.
- Credit GPUtw (120 phút PRO 6000 + 180 phút DGX Spark, hết hạn 01/01/2027) giữ dự phòng; DGX Spark là ARM, stack pi-H3 chưa chứng minh chạy được.
- Không dùng nhiều tài khoản để lách giới hạn molab/cloud.

---

## 8. Đẩy cập nhật lên GitHub

1. Chỉ đẩy **code + tài liệu + LOG/VERSIONS + ảnh mẫu nhỏ**. Không đẩy model weights, clip mp4, token/khóa.
2. Quét bí mật trước khi đẩy (pattern `hf_…`, `ghp_…`, `sk-…`, private key, `token="…"`).
3. Repo private `kevinmanh11/Anime-video-pipeline`, nhánh `main`. Tài khoản Muse khác muốn đọc cần được cấp quyền repo (private) hoặc clone bằng tài khoản chủ.
4. Mỗi lần đẩy ghi commit message rõ đã thêm/sửa gì; đẩy xong mở repo kiểm tra lại file đã lên thật.

---

## 9. Bảng lỗi thường gặp → cách xử lý

| Triệu chứng | Nguyên nhân đã gặp | Cách xử lý |
|---|---|---|
| Kẹt Scheduling sandbox / invalid response | Sandbox molab treo | Shutdown/restart ngay; >2 phút mở trình duyệt làm tay |
| Notebook qua đêm mất workspace | Sandbox bị thu hồi | Cài lại từ GitHub; clip/code không để bản duy nhất trên molab |
| Upload ảnh không ăn sau nghỉ lâu | Upload desync | Reload notebook |
| Output không hiện / lỗi hiển thị | Marimo output >10MB | Preview 640px JPEG, video tải riêng |
| Hình trôi dọc, cắt đầu/chân, vệt ngang | Chiều cao không chia hết 32 | Đổi 1152×640 (hoặc chiều cao ÷32) |
| Vệt ngang cận mặt pi-H3 2-step | DWD decode | Kijai LoRA 2-step (chậm) hoặc 4-step |
| LTX vỡ mosaic | Timesteps tự chế + vá sigmas | 8 step mặc định scheduler |
| LTX lỗi dtype BF16/Half | Quên cast prompt_embeds | Cast float16 sau mã hóa, trước khi xả encoder |
| LTX không nghe prompt, sash/kiếm trôi | Guidance-distilled, guidance 1 | Khóa ảnh đầu-cuối; sửa chữ/CFG không giải quyết |
| Giữa đoạn bay treo, nền vỡ | Pose khóa đầu-cuối quá xa | Chia đoạn ngắn, pose gần nhau |
| Kiếm mỏng/biến mất, mặt mờ | Vật mỏng + ít pixel + nén latent | Render thẳng độ phân giải cao hơn; ảnh khóa kiếm dày sẫm |
| Nhân vật nhân đôi/reset cuối đoạn | Chain nối đoạn | Oneshot hoặc retake đoạn lỗi; cắt đệm reset |
| Render 8s mà cả vòng 6–9 phút | Điều khiển giao diện từng bước | Studio một nút, model resident |
| Cell vàng tưởng đang chạy | Trạng thái cũ giả | Kiểm tra tiến trình/dung lượng thật |

---

## 10. Checklist bắt đầu lại trong 15 phút

- [ ] Clone repo, đọc file này + LOG/VERSIONS của project định chạy
- [ ] Shutdown notebook GPU cũ trên molab, mở notebook mới sạch
- [ ] Chọn đường: LTX studio (nhanh, cảnh rộng) / pi-H3 direct (đẹp, cận mặt) / AniSora (nét anime)
- [ ] Chuẩn bị ảnh khóa đầu-cuối, QC full-size đối chiếu character sheet, đếm đủ ảnh
- [ ] Chốt preset theo bảng số đo, chờ duyệt mới render
- [ ] Render → tải clip về ngay → QC full-size → retake đúng đoạn lỗi
- [ ] Ghi LOG.md + VERSIONS.md, báo fps/seed/độ phân giải/giây render
- [ ] Code/tài liệu đổi đáng kể → đẩy GitHub (quét bí mật trước)
