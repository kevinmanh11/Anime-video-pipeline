# LOG — LTX-2.5 trên molab

## 2026-12-19 — Viết script cài ComfyUI + tải 5 file INT8

- Steven chọn hướng: model lớn ít bước (Distilled INT8, 8+3 bước, CFG 1)
  trên molab RTX PRO 6000 Blackwell 96GB, và yêu cầu viết script cài
  ComfyUI + tải 5 file INT8.
- Kiểm chứng nguồn hôm nay:
  - 5 file + thư mục đích theo docs.comfy.org/tutorials/video/ltx/ltx-2-5
    và docs.ltx.io (transformer INT8, text encoder INT8, video VAE BF16,
    audio VAE BF16, latent spatial upscaler x2; tổng ~39,71 GB).
  - Prompt enhancer `gemma4_e2b_it_int8_convrot.safetensors` là file thứ 6
    tuỳ chọn — cố ý không tải, README dặn tắt Prompt Enhance.
  - ComfyUI hiện tại v0.49.x yêu cầu PyTorch cu130+ (driver >= 580),
    Python 3.12-3.14; template LTX-2.5 native từ v0.32.0, nên fallback
    v0.35.0 + cu128 cho driver 570-579.
  - Repo Lightricks/LTX-2.5 gated: cần accept license + read token.
  - molab: chỉ file upload qua sidebar / mo.persistent_cache mới được giữ;
    session 12 giờ, idle 90 phút. Marimo không hỗ trợ lệnh `!`, dùng subprocess.
- Script `setup_ltx25_molab.py`: preflight GPU/đĩa, venv riêng, kiểm tra
  quyền HF + đủ 5 đường dẫn trước khi tải nặng, clone ComfyUI theo tag
  (fallback tải zip nếu không có git), cài torch theo driver, verify
  torch thấy CUDA/sm_120, tải model có resume + retry 3 lần + kiểm tra
  dung lượng, ghi `setup_state.json` (không chứa token), tuỳ chọn
  `--start` khởi động ComfyUI ở 127.0.0.1:8188 và chờ sẵn sàng.
- Chưa chạy thật trên molab (không có quyền truy cập notebook của Steven);
  chỉ kiểm tra cú pháp + dry-run tại máy Muse. Lỗi thực tế nếu có sẽ ghi
  tiếp vào đây khi Steven chạy và báo lại log.

## 2026-12-19 15:59 — Steven bảo dừng, chuyển hướng AniSora

- Đã tạo notebook molab "ltx-2-5", attach RTX PRO 6000 Blackwell,
  upload setup_ltx25_molab.py, tạo ô nhập HF token.
- Steven chưa dán token, script chưa chạy, chưa tải model nào.
- Steven nói "Thôi dừng, đang chuyển hướng anisora rồi": đã đóng
  cửa sổ trình duyệt molab, không chạy tiếp LTX-2.5 trừ khi Steven
  yêu cầu lại. Notebook/script vẫn còn để quay lại sau nếu muốn.
