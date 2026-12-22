# Gói A/B local đuổi mức Omni — sẵn sàng chạy khi Steven duyệt

Chuẩn bị 2026-12-19 sau khi Steven xem clip mẫu H3. Chưa cài, chưa tải model nào.

## Đính chính quan trọng so với kế hoạch trước

FastH3 không phải một model làm mọi chế độ. Có **hai checkpoint riêng**:

| Việc | Checkpoint đúng | Ghi chú |
|---|---|---|
| Chỉ prompt chữ (đúng cách Steven tạo clip Omni) | **FastH3 V2 / QAD-v2** (T2VA) | Bản V2 chỉ chưng cất text-to-audio-video; FL2VA/Ref2VA không nằm trong mục tiêu chưng cất của V2 |
| Ảnh khóa / tham chiếu nhân vật | **FastH3-Omni NVFP4 QAD Comfy** (Ref2VA) | Checkpoint riêng, nhận `<Picture 1>`, `<Video 1>`, `<Audio 1>` trong prompt |

Trộn hai bản này là lỗi sẽ làm A/B sai ngay từ đầu. Sampler cũng khác nhau: V2 dùng sigma shift video **10** / audio **3**; Omni dùng **12 / 3**. Cả hai đều 8 bước, CFG/guidance 1,0.

## File cần tải (molab RTX PRO 6000 Blackwell)

Dùng chung text encoder + VAE, nên tải cả hai checkpoint vẫn gọn:

- `fastvideo_fasth3_8step_v2_pruned_nvfp4.safetensors` — 13,6 GB (T2VA)
- `fasth3_omniref_qad_nvfp4_comfy.safetensors` — 13,77 GB (Ref2VA)
- `qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors` — 15,69 GB (dùng chung)
- `minimax_h3_video_vae_fp16.safetensors` — 5,21 GB (dùng chung)
- `minimax_h3_audio_vae_fp32.safetensors` — 0,61 GB (dùng chung)

Tổng cả hai đường: **khoảng 48,9 GB**. Chỉ đường Ref2VA: 35,27 GB. AniSora FP8 đang chiếm ~37 GB trên molab, nên script cài phải kiểm tra đĩa trống trước và dừng sớm nếu thiếu, không tải dở. Cần ComfyUI bản mới có node MiniMax H3 gốc (template FastH3 yêu cầu ComfyUI 0.36.0 trở lên).

Nguồn: model card FastVideo/FastH3-QAD-v2 và FastVideo/FastH3-Omni-NVFP4-QAD-Comfy trên Hugging Face; bảng dung lượng đối chiếu gói ComfyUI + FastH3 Omni công khai (35,27 GB, kiểm tra không cần token).

## Prompt A/B (dựng lại từ clip Omni của Steven, dùng khi chưa có prompt gốc)

Cảnh: lính giáp cầm kiếm đấu bà lão cầm gậy, 6 giây, 1280×720, 24 fps, anime 2D.

```text
integrated_multimodal_description: [Shot 1] A hand-drawn 2D anime duel in a
sunlit bamboo forest clearing. A young armored soldier with one steel sword
faces a small elderly woman with one wooden staff. 0.0-1.5s: the soldier
lunges forward and thrusts his sword; the old woman sidesteps and parries
with her staff, sparks flying at the contact point. [Shot 2] 1.5-3.0s: fast
close-up with speed lines, the old woman ducks under the blade and jabs her
staff into the soldier's chest plate, he staggers back with weight.
[Shot 3] 3.0-4.5s: they separate, circle each other with grounded footwork,
weapons raised, robes and armor cloth moving with inertia. [Shot 4]
4.5-6.0s: the soldier leaps and slashes downward; the old woman plants her
feet and blocks overhead with the staff, both landing firmly, dust bursting
from their feet, final held pose. Exactly one sword and one staff for the
whole clip, consistent faces, costumes and weapon lengths, no extra limbs,
no morphing, no text.
overall_soundscape: steel ringing on wood, cloth rustling, feet scraping
dirt, bamboo leaves in the wind.
non_diegetic_music: tense taiko drums and a single shamisen line, rising.
```

Nếu Steven còn prompt gốc đã dùng cho Omni, thay prompt trên bằng prompt gốc để A/B công bằng tuyệt đối.

## Quy trình đo (đo cả chất lượng lẫn khả thi 10 phút/ngày)

1. **Vòng 1 — text-only như Omni:** FastH3 V2, 4 seed, 832×480 quét nhanh trước, seed tốt nhất render lại 1344×768.
2. **Vòng 2 — có tham chiếu:** FastH3-Omni Ref2VA với ảnh khóa hai nhân vật, cùng prompt, 4 seed.
3. **Mốc cũ:** AniSora cùng ảnh khóa, 2 seed (đã biết khoảng 6,5–6,8/10 ở rừng trúc).
4. Chấm mù bằng contact sheet 3 fps, cùng thang với clip Omni: hình / consistency / biên đạo / trọng lượng-quán tính / camera, tổng mục tiêu **≥8,2**, biên đạo ≥8.
5. Ghi **tỉ lệ take đạt** (số seed qua ngưỡng trên tổng số seed) và thời gian ấm máy thật trên molab. Đây là hai số quyết định bài toán 10 phút/ngày: cần trung bình không quá 3 lần render cho một shot đạt.

## Tiêu chí quyết định

- Đạt ≥8,2 và tỉ lệ đạt ≥1/3: dựng pipeline batch 10 phút/ngày quanh FastH3.
- 7,5–8,2: FastH3 làm quét nháp, shot hero render H3 gốc nhiều bước hơn, đo lại.
- Dưới 7,5 cả hai vòng: dừng hướng FastH3, quay lại AniSora + Wan Animate cho đòn khó, báo Steven trước khi tốn thêm thời gian.
