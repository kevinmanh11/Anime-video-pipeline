# Cài LTX-2.5 INT8 trên molab (Marimo)

Script `setup_ltx25_molab.py` tự làm: kiểm tra GPU/đĩa → tạo venv → kiểm tra quyền
tải repo gated → cài ComfyUI + PyTorch đúng bản CUDA theo driver → tải đúng
5 file INT8 (~39,7 GB) vào đúng thư mục `ComfyUI/models/...` → kiểm tra torch
thấy GPU → (tuỳ chọn) khởi động ComfyUI.

## Trước khi chạy (làm 1 lần)

1. Vào https://huggingface.co/Lightricks/LTX-2.5 — đăng nhập, **accept license**.
2. Tạo **read token** tại huggingface.co/settings/tokens.
3. Trên molab: attach GPU (nút specs ở header notebook → RTX PRO 6000 Blackwell 96GB).
4. Upload `setup_ltx25_molab.py` qua sidebar file của molab.

## Chạy trong molab (2 cell)

Cell 1 — ô nhập token dạng mật khẩu (không ghi token cứng vào notebook,
vì notebook molab có thể bị xem qua link):

```python
import marimo as mo
hf_token = mo.ui.text(kind="password", label="Hugging Face read token")
hf_token
```

Cell 2 — chạy script (marimo không hỗ trợ lệnh `!`, dùng subprocess):

```python
import os, subprocess, sys
env = dict(os.environ, HF_TOKEN=hf_token.value)
subprocess.run([sys.executable, "setup_ltx25_molab.py", "--start"], env=env, check=True)
```

Lần đầu chạy mất chủ yếu ở tải PyTorch + 39,7 GB model. Chạy lại script là
an toàn: file đã đủ dung lượng sẽ bỏ qua, file dở sẽ resume.

## Các chế độ hữu ích

- `python setup_ltx25_molab.py --dry-run` — xem kế hoạch, không tải gì.
- `python setup_ltx25_molab.py --check-only` — kiểm tra GPU/đĩa/token/license trước.
- `python setup_ltx25_molab.py --skip-download` — chỉ cài ComfyUI.
- Driver NVIDIA < 580: script tự hạ xuống ComfyUI v0.35.0 + PyTorch cu128
  (vẫn có template LTX-2.5 native). Driver >= 580: ComfyUI v0.49.0 + cu130.

## Lưu ý quan trọng

- **Chỉ tải 5 file**, không có prompt enhancer: trong template LTX-2.5
  (Text to Video / Image to Video) nhớ **tắt Prompt Enhance**, nếu không
  ComfyUI sẽ báo thiếu `gemma4_e2b_it_int8_convrot.safetensors`.
- ComfyUI chạy ở `127.0.0.1:8188` **bên trong** molab. Nếu molab không
  forward cổng ra trình duyệt của bạn, hãy gọi API ComfyUI từ cell notebook
  hoặc dùng tunnel riêng. Đừng đổi `--listen 0.0.0.0` khi chưa có mật khẩu,
  vì ComfyUI mặc định không có xác thực.
- Session molab tối đa 12 giờ, idle > 90 phút bị tắt; file tải về không
  nhất thiết được giữ qua session sau. Render xong tải clip về ngay.
- Setting gợi ý cho video dọc: **736×1280** (720 không chia hết cho 32),
  crop giữa thành 720×1280 sau render; 97 frame để quét seed, 121 frame
  bản chốt, 24fps, 8+3 bước, CFG 1.
