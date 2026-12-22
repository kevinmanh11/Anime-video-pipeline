# LOG — Gói cài pi-H3 portable

## 2026-12-21 21:20 — Dựng gói theo yêu cầu của Steven

Bối cảnh: Steven chọn "Dựng gói cài pi-H3 portable ngay để phòng molab cắt"
sau khi bàn kịch bản molab bị thu hồi (AceCloud/Vultr/Vast/RunPod/Modal/GPUtw).

### Đã đọc trước khi dựng
- `~/workspace/model_alternatives_research/setup_pih3_molab.py` (script đã chạy
  thật trên molab): 6 file ~44,3GB, node Lakonik/ComfyUI-piFlow, Spark-Attn
  tích hợp ComfyUI `BlockSparseAttention` selection `spark-attn` keep_percent
  20, sigma shift 12/3, pi-Flow Scheduler, DWD Decode.
- Gói bàn giao `molab_video_models_handoff.zip`, phần `03_pih3_15_dwd_spark`:
  số đo warm 4-step+Spark 1344×768 = 30 giây/clip 5,875 giây, ~8,3/10;
  dense 55 giây; 2-step có vệt ngang cận cảnh.
- `~/workspace/gpu_cloud_survey/RESEARCH_vi.md` + `LOG.md`: peak VRAM ~29GB
  trên RTX 5090, giá/credit các nhà cung cấp, AceCloud credit 7 ngày + KYC
  DigiLocker chưa rõ đường cho tài khoản Việt Nam, GPUtw hết hạn 01/01/2027.
- `~/memory/topics/ai-video-local-pipeline.md`: preset 1152×640 steps 4
  121 frame 18fps đo 17,47 giây (bản direct), height chia hết cho 32,
  648/612 gây trôi dọc/wrap.

### Quyết định thiết kế
- Đường chính giữ nguyên cấu hình đã đo thật: INT8 ConvRot + Spark-Attn
  4-step. Bỏ adapter 2-step khỏi mặc định (vệt ngang), chỉ tải khi
  `--with-2step`: bộ Blackwell còn 5 file ~42,3GB.
- Kiểm tra cây file Hugging Face `Comfy-Org/MiniMax-H3` qua API ngày
  2026-12-21: có sẵn diffusion FP8 scaled 20,96GB và text encoder INT8
  ConvRot 27,14GB. Từ đó thêm profile `fp8` cho H100/H200/L40S và `int8`
  cho A100 (encoder NVFP4-AWQ chỉ hợp Blackwell). Hai profile này CHƯA đo
  render, chỉ mới xác minh file tồn tại.
- Dung lượng video VAE INT8 trong script molab ghi 2,60GB, số thật trên HF
  là 2,81GB; gói này dùng 2,81GB.
- ComfyUI chỉ nghe 127.0.0.1 (không xác thực), xem giao diện qua SSH tunnel.
- Queue JSON/CSV, resume qua `queue_state.json`, log từng shot
  `queue_log.jsonl` kèm seed/độ phân giải/fps/thời gian render.
- Preset mặc định 1152×640, steps 4, 121 frame, 18fps; script chặn
  height không chia hết cho 32.

### File đã tạo
- `README_vi.md`, `install.sh`, `setup_pih3.py`, `run_queue.py`
- `config/` 5 file theo card: rtx_pro_6000, rtx_5090, h200, l40s, a100
- `queue/queue_mau.json`, `queue/queue_mau.csv`

### Lỗi gặp khi dựng và cách sửa
1. Dry-run cảnh báo sai "frames 121 ngoài lưới 17k+5": 121 là preset đã chạy
   thật trên molab, lưới latent là 17k+5 (141/243/481). Đã sửa validate để
   không cảnh báo 121, chỉ cảnh báo số ngoài cả hai dạng.
2. Dry-run không GPU in cảnh báo "driver None cũ": đã sửa chỉ cảnh báo khi
   có driver thật và dưới 570.

### Kiểm tra thật đã chạy (máy local không có GPU)
- `bash -n install.sh`: OK.
- `python3 -m py_compile setup_pih3.py run_queue.py`: OK.
- `setup_pih3.py --dry-run` profile blackwell (42,3GB) và fp8 (53,7GB): OK,
  in đúng danh sách file, không cài/tải gì.
- `run_queue.py queue/queue_mau.json --dry-run`: OK, 2 shot, cảnh báo thiếu
  ảnh khóa mẫu key1/key2/key3.png như kỳ vọng. CSV mẫu: OK, 1 shot.
- Queue height 648: bị chặn, exit 1, thông báo rõ lý do chia hết cho 32.
- Resume: tạo state giả có 1 shot xong, dry-run bỏ qua đúng shot đó,
  còn 1 shot sẽ render.
- HEAD request 8 link model Hugging Face: đều 302 (redirect CDN, file sống).
  GitHub ComfyUI và ComfyUI-piFlow: 200. Tag ComfyUI v0.49.0 và v0.35.0: 200.
- Chọn profile theo tên GPU: PRO 6000/5090 -> blackwell, H200/H100/L40S ->
  fp8, A100 -> int8. Driver 580 -> v0.49.0+cu130, 570 -> v0.35.0+cu128.
- `bash install.sh` trên máy không GPU: dừng exit 1 với thông báo rõ ràng,
  không cài gì.

### Chưa kiểm chứng được
- Render thật trên bất kỳ máy thuê nào (máy local không có GPU, không đăng ký
  dịch vụ, không chi tiền theo yêu cầu).
- Profile fp8/int8 trên H100/H200/L40S/A100: tốc độ, VRAM, chất lượng,
  Spark-Attn trên các card đó, input `last_frame` của node
  MiniMaxH3ImageToVideo trên máy đích.
- Thời gian cài/tải model trên mạng của từng nhà cung cấp.
- Lớp bọc Modal/ZeroGPU chưa làm (Modal không phải máy SSH thường).

### Đóng gói
- Zip tại `~/workspace/your_files/pih3_portable.zip`, không chứa model,
  không chứa token/mật khẩu, không chứa output render.
