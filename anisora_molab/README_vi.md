# AniSora V3.2 FP8 trên molab (Marimo)

Một file duy nhất `setup_anisora_molab.py` làm cả hai việc:

1. **Cài đặt:** kiểm tra GPU/đĩa → tạo venv → kiểm tra 4 file model trên
   Hugging Face → cài ComfyUI + PyTorch đúng bản CUDA theo driver → tải
   **4 file FP8 (~37,0 GB)** vào đúng thư mục `ComfyUI/models/...` →
   kiểm tra torch thấy GPU → khởi động ComfyUI.
2. **Render:** gửi graph image-to-video qua API ComfyUI ngay trong notebook,
   không cần mở giao diện ComfyUI (molab không nhất thiết forward cổng).

Không cần token hay accept license: cả 4 file đều công khai. Đừng tải
weights chính thức AniSora V3.2 trên Hugging Face — riêng thư mục đó đã
126 GB. Bản FP8 của Kijai là cùng model, nén lại cho ComfyUI.

| File | Nguồn | Đích | Dung lượng |
|---|---|---|---|
| `Wan2_2-I2V_AniSoraV3_2_HIGH_14B_fp8_e4m3fn_scaled_KJ.safetensors` | `Kijai/WanVideo_comfy_fp8_scaled` (`I2V/AniSora/`) | `models/diffusion_models/` | ~15,0 GB |
| `Wan2_2-I2V_AniSoraV3_2_LOW_14B_fp8_e4m3fn_scaled_KJ.safetensors` | như trên | `models/diffusion_models/` | ~15,0 GB |
| `umt5_xxl_fp8_e4m3fn_scaled.safetensors` | `Comfy-Org/Wan_2.1_ComfyUI_repackaged` (`split_files/text_encoders/`) | `models/text_encoders/` | ~6,74 GB |
| `wan_2.1_vae.safetensors` | `Comfy-Org/Wan_2.2_ComfyUI_Repackaged` (`split_files/vae/`) | `models/vae/` | ~0,25 GB |

Lưu ý VAE: model 14B dùng `wan_2.1_vae`, **không** dùng `wan2.2_vae`
(cái đó của bản 5B).

## Trước khi chạy

1. Trên molab: attach GPU (nút specs ở header notebook →
   RTX PRO 6000 Blackwell 96GB). Cần khoảng **52 GB đĩa trống**
   (37 GB model + PyTorch/ComfyUI/cache); script tự kiểm tra và dừng
   sớm nếu thiếu.
2. Upload `setup_anisora_molab.py` qua sidebar file của molab.
3. Upload luôn ảnh frame đầu (vd ảnh hanfu trắng) qua sidebar.

## Chạy trong molab (2 cell)

Cell 1 — cài đặt + khởi động ComfyUI (lần đầu chủ yếu chờ tải
PyTorch + 37 GB model; chạy lại là an toàn, file đủ dung lượng sẽ
bỏ qua, file dở sẽ resume):

```python
import subprocess as _subprocess, sys as _sys
_subprocess.run([_sys.executable, "setup_anisora_molab.py", "--start"], check=True)
```

Cell 2 — render quét 3 seed với prompt mặc định (nữ kiếm khách hanfu
trắng vung kiếm trong tuyết, dọc 720×1280, 81 frame @16fps, 8 bước):

```python
import subprocess as _subprocess, sys as _sys
_subprocess.run([_sys.executable, "setup_anisora_molab.py", "--generate",
                "--image", "hanfu_first_frame.png",
                "--seeds", "101,102,103"], check=True)
```

Clip lưu ở `anisora_workspace/output/anisora_v32_seed<seed>.mp4`.
**Tải clip về máy ngay**: session molab tối đa 12 giờ, idle lâu bị tắt
và file có thể không được giữ qua session sau.

## Tuỳ chỉnh render

```python
subprocess.run([_sys.executable, "setup_anisora_molab.py", "--generate",
                "--image", "hanfu_first_frame.png",
                "--last-image", "hanfu_last_frame.png",   # tuỳ chọn: chốt frame cuối để nối shot
                "--prompt", "Detailed English description of the motion...",
                "--motion", "4.0",        # 2.0-4.0, cao = chuyển động mạnh
                "--aesthetic", "5.5",     # 5.0-7.0
                "--seeds", "201,202",
                "--width", "720", "--height", "1280",
                "--length", "81", "--fps", "16",
                "--steps", "8", "--high-steps", "3"], check=True)
```

- Prompt viết tiếng Anh, càng chi tiết càng tốt. Script tự nối đuôi
  `aesthetic score: X. motion score: Y. There is no text in the video.`
  theo format AniSora nếu bạn chưa viết.
- `--last-image`: clip sẽ kết thúc đúng ở ảnh đó — dùng để nối nhiều
  shot 5 giây thành cảnh dài (frame cuối shot trước = frame đầu shot sau).
- Muốn test nhanh trước khi render 720×1280: `--width 480 --height 832`.
- Clip gốc 81 frame @16fps (~5 giây). Muốn 60fps mượt thì nội suy
  frame (RIFE) ở khâu sau, không tăng `--fps` (chỉ đổi tốc độ phát).

## Các chế độ hữu ích

- `python setup_anisora_molab.py --dry-run` — xem kế hoạch, không tải gì.
- `python setup_anisora_molab.py --check-only` — kiểm tra GPU/đĩa và
  xác nhận 4 file còn tồn tại trên Hugging Face (kèm dung lượng thật).
- `python setup_anisora_molab.py --print-graph` — in graph API sẽ gửi.
- Driver NVIDIA < 580: script tự hạ xuống ComfyUI v0.35.0 + PyTorch
  cu128. Driver >= 580: ComfyUI v0.49.0 + cu130.

## Nếu lỗi

- **Thiếu node** (script báo tên node): ComfyUI đang chạy quá cũ →
  chạy lại setup với `--update-comfy --start`.
- **Render lỗi**: xem cuối file `anisora_workspace/comfyui.log`.
- **Đĩa không đủ**: script dừng trước khi tải dở; xoá bớt file cũ
  trong notebook hoặc thêm `--ignore-disk` nếu chắc chắn đủ.
- ComfyUI chạy ở `127.0.0.1:8188` bên trong molab, không có xác thực —
  đừng đổi `--listen 0.0.0.0`.

Lưu ý marimo: các cell dùng alias `_subprocess`/`_sys` (dấu gạch dưới)
vì marimo cấm hai cell cùng định nghĩa một tên biến — dùng
`import subprocess, sys` ở cả hai cell sẽ báo lỗi
"Multiple cells define subprocess".

## Tăng tốc render (preset)

Baseline đo thật: `final` 720×1280, 8 bước = **180 giây/clip** trên
RTX PRO 6000. Muốn nhanh hơn thì giảm độ phân giải + số bước, và bật
SageAttention (attention 8-bit, nhanh khoảng 1,6×/bước trên Wan):

- `--preset preview`: 480×832, 6 bước (2 high + 4 low), tự upscale
  lên 720×1280 sau render. Ước tính ~40-60 giây kèm sage.
- `--preset turbo`: 480×832, 4 bước (2+2), tự upscale. Ước tính
  ~20-35 giây kèm sage — đổi lại chi tiết/motion kém bản final,
  hợp để quét seed/prompt nhanh rồi render final seed đẹp nhất.

Bật SageAttention (cài một lần, khởi động lại ComfyUI):

```python
import subprocess as _subprocess, sys as _sys
_subprocess.run([_sys.executable, "setup_anisora_molab.py",
                 "--skip-download", "--start", "--restart-comfy", "--sage"], check=True)
```

Render turbo:

```python
import subprocess as _subprocess, sys as _sys
_subprocess.run([_sys.executable, "setup_anisora_molab.py", "--generate",
                 "--image", "hanfu_first_frame_v2.png",
                 "--preset", "turbo", "--seeds", "101"], check=True)
```

Giữ nguyên 720×1280 + 8 bước mà đòi 20 giây/clip là nhanh gấp 9 lần —
không khả thi trên 1 GPU; mọi đường tới ~20 giây đều phải giảm độ
phân giải và/hoặc số bước.
- `--preset turbo20`: ngang 640×368, 4 bước + sage = **20 giây/clip**
  đo thật, tự upscale 1280×720. Video dọc dùng thêm
  `--width 368 --height 640`. Đừng giảm xuống 3 bước: cảnh vỡ và
  lòi watermark.
