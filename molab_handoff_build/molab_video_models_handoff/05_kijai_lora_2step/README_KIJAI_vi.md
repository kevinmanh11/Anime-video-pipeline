# Kijai LoRA 2-step (bỏ DWD) — đã chạy thật 20/12/2026

Cứu chất lượng đường 2-step: hết vệt ngang cận cảnh của DWD, ~8,0/10.
Dense thì chậm (84,1s), phải bật Spark mới đáng dùng.

## Cấu hình đã đo
- File: `Kijai/MiniMax-H3_comfy` →
  `loras/pi-H3/minimax_pi_h3_1_5_2step_fl2va_pruned_rank_64_fp16` (~582MB),
  **strength 0,87**, VAE decode thường, nền base FL2VA int8 + encoder/VAE
  của folder 03 (chạy trên cùng notebook pih3-nvfp4, ComfyUI đã có sẵn).
- Graph API thật trong `graphs_api/`: `kijai_2step_*` (dense, bypass sparse)
  và `kijai_spark_2step_*` (Spark keep_percent 20) — gửi thẳng các graph này
  qua `POST http://127.0.0.1:8188/prompt` sau khi upload ảnh khóa, hoặc dùng
  làm mẫu sửa seed/prompt/length. Đây là cách tái lập chính xác nhất vì
  không có script riêng cho Kijai (render bằng graph tay trên molab).

## Số đo thật (warm, clip 10,125s length 243, 1344×768, seed 31)
- Dense (bypass sparse): **84,1s** — chỉ cứu chất lượng, không cứu tốc độ.
- + Spark keep 20: **40,1s** theo script / **45,49s** ComfyUI executed
  (lệch chưa rõ nguyên nhân, ngân sách lấy 45,5s), vệt hết hẳn, ~8,0/10.
- So NVFP4 4-step 48,1s ~8,2/10: chỉ nhanh hơn ~5% bảo thủ, chất lượng thấp
  hơn — chưa thay được final, hợp làm preview sạch.
