# Preset LTX-2.5 trên molab (RTX PRO 6000 Blackwell 96GB) — cho Steven

Chốt nhanh: **model lớn, ít bước** — Distilled INT8, 8+3 bước, CFG 1.
Trên molab chỉ tải **một bộ duy nhất (INT8, ~39,7GB)**. Đừng tải cả INT8 lẫn BF16:
bộ BF16 ~71,1GB vừa VRAM 96GB nhưng ăn đĩa + thời gian tải trong session 12 giờ,
mà chênh lệch chất lượng nhỏ hơn chênh lệch giữa các seed. Tiền compute dồn cho nhiều seed.

## 1. Kiểm tra trước khi tải (2 phút, tránh mất cả session)

- `nvidia-smi` — xác nhận đúng RTX PRO 6000 Blackwell 96GB đã attach vào notebook.
- `df -h .` — cần trống tối thiểu ~50GB cho bộ INT8 + ComfyUI + video xuất
  (Lightricks khuyến nghị 100GB trống cho models/cache; dưới 50GB thì dừng, đừng tải dở).
- ComfyUI **≥ 0.32.0** mới có template LTX-2.5 native (T2V/I2V/FLF2V), không cần custom node.
- Repo `Lightricks/LTX-2.5` trên Hugging Face là **gated**: đăng nhập, accept license,
  tạo read token trước, rồi mới tải — không có token là tải fail giữa chừng.
- Session molab tối đa 12 giờ, idle >90 phút bị tắt: render xong tải video về ngay,
  đừng để clip nằm trên notebook.

## 2. Năm file cần tải (tổng 39,71GB)

| File | Thư mục dưới `ComfyUI/models/` | Size |
|---|---|---|
| `ltx-2.5-22b-distilled-transformer-comfy-int8-convrot.safetensors` | `diffusion_models/` | 21,50GB |
| `gemma4-12b-with-proj-ltx-2.5-comfy-int8-convrot.safetensors` | `text_encoders/` | 15,37GB |
| `ltx-2.5-video-vae-bf16.safetensors` | `vae/` | 1,47GB |
| `ltx-2.5-audio-vae-bf16.safetensors` | `vae/` | 0,36GB |
| `ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors` | `latent_upscale_models/` | 1,00GB |

Bỏ qua prompt enhancer `gemma4_e2b_it_int8_convrot.safetensors` (5,20GB) ở vòng đầu —
tự viết prompt kỹ còn kiểm soát tốt hơn cho anime chiến đấu.
Lưu ý: file INT8 ConvRot chỉ chạy trong ComfyUI, không dùng cho pipeline Python của Lightricks.

## 3. Setting cho video dọc của Steven

Điểm dễ vấp: **720 không chia hết cho 32**, mà LTX-2.5 bắt buộc width/height chia hết cho 32.
Đừng đặt 720×1280 trực tiếp.

- **Độ phân giải xuất: 736×1280** (0,94MP, ngang mức template mặc định 0,9MP),
  render xong **crop giữa 8px mỗi bên → đúng 720×1280**, không méo hình.
- Template tự chạy 2 giai đoạn: stage 1 ở nửa kích thước (368×640) **8 bước**,
  upscale latent ×2, stage 2 refine **3 bước**, sampler euler_ancestral, **CFG 1** suốt.
  Đừng tăng bước của Distilled — nó được huấn luyện cho đúng lịch 8+3 này.
- **Frame phải là 8n+1**, fps 24:
  - Quét seed: **97 frame ≈ 4 giây** — rẻ, chạy 6–8 seed cùng prompt để chọn chuyển động.
  - Bản chốt: **121 frame ≈ 5 giây** với seed/prompt đã chọn
    (đổi số frame có thể làm chuyển động lệch đi một chút so với bản quét, nên xem lại trước khi chốt).
- Muốn mượt kiểu 60fps như clip rig: render 24fps rồi nội suy khung hình ở hậu kỳ,
  đừng ép model sinh 60fps — tốn frame và dễ vỡ chuyển động.

## 4. Thứ tự làm trong một session molab

1. Kiểm tra GPU/đĩa/ComfyUI/token như mục 1.
2. Tải 5 file INT8 (mục 2), mở template **LTX-2.5 Image to Video** nếu đã có frame đầu
   (giữ được nhân vật hanfu trắng + kiếm của Steven), hoặc Text to Video nếu chưa.
3. Đặt 736×1280, 97 frame, 24fps, CFG 1, 8+3 bước. Quét 6–8 seed, chỉ đổi seed.
4. Chọn seed có chuyển động/trọng lượng tốt nhất → chạy 121 frame.
5. Crop 736→720, tải clip về máy ngay. Ghi lại seed + prompt + setting kèm clip
   để lần sau tái lập được (đặt tên theo quy ước `vNN_mota` như project rig).

## 5. Khung prompt cho cảnh kiếm khách hanfu (điền vào chỗ trống)

> Anime film still in motion, a young swordswoman in a flowing white hanfu with
> pale-blue gradient trim and a gold floral sash, long black hair, holding a
> straight Chinese sword in her right hand, [một hành động duy nhất, ví dụ:
> she lunges forward and slashes diagonally, sleeves and skirt trailing with
> inertia, feet planted firmly on snow], single continuous shot, camera
> [locked off / slow push-in], full body in frame, clean line art, soft
> cinematic lighting, snow background.

Nguyên tắc: **một hành động chính mỗi clip**, tả quán tính của tay áo/vạt áo và
chân bám đất (đúng tiêu chuẩn chuyển động tự nhiên của Steven), camera gần như đứng yên
để model dồn sức vào nhân vật thay vì lia máy.

## Nguồn kiểm chứng (19/12/2026)

- Kích thước file, tổng 39,71GB (INT8) / 71,11GB (BF16), quy tắc chia hết 32,
  frame 8n+1, pipeline 8+3 bước CFG 1, ComfyUI ≥0.32.0:
  https://quantacloud.net/guides/ltx-2-comfyui
- molab: 4 CPU, 32GB RAM, RTX PRO 6000 Blackwell 96GB, session 12 giờ, idle 90 phút:
  https://marimo.io/blog/reintroducing-molab
