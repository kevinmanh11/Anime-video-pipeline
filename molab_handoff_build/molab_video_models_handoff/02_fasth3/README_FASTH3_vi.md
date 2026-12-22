# FastH3 V2 + OmniRef NVFP4 — đã chạy thật 19/12/2026

Đời đầu họ H3, A/B thắng AniSora về chất lượng. Sau này pi-H3 (folder 03/04)
nhanh hơn ~2 lần cùng chất lượng, nên folder này chủ yếu để tái lập A/B gốc.

## File
- `setup_fasth3_molab.py` — 1 file tự cài ComfyUI + tải 5 file model ~48,9GB
  (FastH3-8-Step-V2 NVFP4 13,6GB + OmniRef QAD NVFP4 13,77GB + encoder
  Qwen3VL NVFP4-AWQ 15,69GB + video VAE fp16 5,21GB + audio VAE 0,61GB),
  không cần token. Weights theo MiniMax H3 Community License.
- `VERSIONS.md` — clip A/B đã render + điểm.

## Chạy end-to-end trên molab (notebook mới, GPU RTX PRO 6000)
Upload `setup_fasth3_molab.py` + `../assets_keyframes/duel_key1.png`, rồi 2 cell:
```python
import subprocess as _subprocess, sys as _sys
_subprocess.run([_sys.executable, "setup_fasth3_molab.py", "--start"], check=True)
```
```python
import subprocess as _subprocess, sys as _sys
_subprocess.run([_sys.executable, "setup_fasth3_molab.py", "--generate",
                 "--mode", "i2v", "--image", "duel_key1.png",
                 "--seeds", "1,2,3,4"], check=True)
```
Mặc định 1344×768, length 141 frame @24fps = 5,875s, kèm audio.
`--mode {t2v,i2v,ref}`; `--width/--height/--length` ghi đè (length lưới 17k+5).
Clip ở `fasth3_workspace/output/`, tải về ngay.

## Số đo thật (warm)
- i2v bà lão ~8,4/10 (4/4 dùng được), Bạch Đằng ~8,5/10, ~65s/clip 5,875s.
- ref ~7,8/10 vẽ lại nhân vật — chỉ dùng phụ. **i2v ảnh khóa là đường chính.**
- 480p + upscale = 33,6s/clip, chất lượng gần gốc — đòn bẩy tốc độ đã đo.
- Shot dài hơn và song song 2 instance cùng GPU đều chậm hơn tuần tự 1344×768.
