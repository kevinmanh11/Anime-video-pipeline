# pi-H3 1.5 DWD INT8 + Spark-Attn — đã chạy thật 20/12/2026

Phương án đơn giản nhất khi phải cài lại từ đầu (1 script, không node ngoài
ngoài piFlow). Nhanh hơn NVFP4 chỉ ~6% chậm hơn, chất lượng nhỉnh hơn chút.

## File
- `setup_pih3_molab.py` — tự cài ComfyUI + node `Lakonik/ComfyUI-piFlow` +
  tải 6 file ~44,3GB (base FL2VA int8 20,97GB + adapter DWD 4-step & 2-step
  mỗi cái 2,19GB + encoder NVFP4-AWQ 15,69GB + video VAE int8 2,6GB +
  audio VAE 0,61GB), không cần token.
- `graphs_api/*.json` — graph API thật đã gửi cho từng cấu hình (dense/Spark/
  2-step/nháp 512+640), dùng để đối chiếu node khi cần sửa tay.

## Chạy end-to-end trên molab (notebook mới, GPU RTX PRO 6000)
Upload `setup_pih3_molab.py` + `../assets_keyframes/duel_key1.png`, rồi:
```python
import subprocess as _subprocess, sys as _sys
_subprocess.run([_sys.executable, "setup_pih3_molab.py", "--start"], check=True)
```
```python
import subprocess as _subprocess, sys as _sys
# Chuẩn đẹp: 4-step + Spark (mặc định bật sparse), 1344x768, 5,875s
_subprocess.run([_sys.executable, "setup_pih3_molab.py", "--generate",
                 "--image", "duel_key1.png", "--seeds", "31",
                 "--width", "1344", "--height", "768", "--length", "141",
                 "--steps", "4"], check=True)
```
- `--steps {2,4}` chọn adapter DWD; `--no-sparse` tắt Spark (dense);
  `--label-suffix` phân biệt output. Clip ở `pih3_workspace/output/`.
- Spark dùng bản tích hợp ComfyUI ≥0.48: node `BlockSparseAttention`
  (tên cũ) / `ModelSparseAttention`, `selection='spark-attn'` format phẳng,
  `keep_percent=20`. Script tự dò tên node qua `/object_info`.

## Số đo thật (warm, cùng cảnh bà lão seed 31, length 141)
| Cấu hình | 1344×768 | 832×480 | Điểm |
|---|---|---|---|
| 4-step dense | 55s | 25s | ~8,3/10 |
| 2-step dense | 30s | 20s | ~8,0 / ~7,8 |
| 4-step + Spark | **30s** | 25s (không nhanh hơn) | ~8,3/10 |
| 2-step + Spark | **25s** | 20s | ~8,0/10, còn vệt ngang cận cảnh |

- Clip 10,125s (length 243) 2-step+Spark warm 30s nhưng vệt ngang rõ.
- Nháp 512×288/640×360 length 481 (~20s) 2-step+Spark: xem START_HERE.
- Vệt ngang là do adapter DWD 2-step (folder 05 bỏ DWD thì hết).
