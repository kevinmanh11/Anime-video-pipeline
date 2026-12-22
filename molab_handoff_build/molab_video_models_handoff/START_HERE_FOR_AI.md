# START HERE — Handoff các model video AI đã chạy thật trên molab

> Dành cho AI/người tiếp quản: đọc file này trước, chọn đúng 1 folder model,
> làm theo README trong folder đó. Mọi số giây/điểm dưới đây là **đo thật**
> trên molab RTX PRO 6000 Blackwell 96GB (19–20/12/2026), không phải số hãng.
> LTX-2.5 **chưa chạy** nên không có trong gói này.

## Cấu trúc gói (1 zip, chia folder theo model)

| Folder | Model | Vai trò | Chuẩn đã chốt |
|---|---|---|---|
| `01_anisora_v32_fp8/` | AniSora V3.2 FP8 (Kijai, nền Wan2.2 14B) | Nét anime/hanfu, phụ | turbo 832×480/4 bước = **30s/clip 5s**; balanced40 960×544/4 bước = **40s** |
| `02_fasth3/` | FastH3 V2 + OmniRef NVFP4 (MiniMax H3) | A/B đời đầu họ H3 | i2v 1344×768, 141 frame/24fps (5,875s) = **~65s/clip**, ~8,4/10 |
| `03_pih3_15_dwd_spark/` | pi-H3 1.5 DWD INT8 + Spark-Attn tích hợp | Đơn giản khi cài lại; nháp nhanh | 4-step+Spark 1344×768 = **30s/clip 5,875s**, ~8,3/10 |
| `04_pih3_nvfp4_gptq/` | pi-H3 NVFP4 GPTQ + fused kernel + Spark-H3 | **FINAL nhanh nhất nhóm đẹp** | 4-step 1344×768 warm **28,1s/clip 5,875s**, **48,1s/clip 10,125s**, ~8,2/10 |
| `05_kijai_lora_2step/` | Kijai LoRA 2-step (bỏ DWD) ± Spark | Cứu chất lượng 2-step, hết vệt ngang | +Spark clip 10,125s warm **40,1s script / 45,49s executed**, ~8,0/10 |
| `06_docs_benchmarks/` | LOG đầy đủ, pipeline 10 phút/ngày, prompt 20s, research | Ngữ cảnh + số đo gốc | — |
| `assets_keyframes/` | Ảnh khóa đã dùng để đo (`duel_key1.png` là ảnh chuẩn A/B họ H3) | Tái lập benchmark | — |

**Kết luận chọn model:** final = `04` NVFP4; cài lại đơn giản = `03` Spark INT8
(chậm hơn ~6%); preview/nháp = `03` 2-step hoặc nháp 512×288; AniSora chỉ khi
cần nét anime/hanfu riêng. Đường **ảnh khóa i2v là chính** (ref vẽ lại nhân vật,
~7,8/10, chỉ dùng phụ).

## Quy trình molab chung (mọi model)

1. **Notebook mới sạch cho mỗi test/model** — không dựng test mới chồng notebook
   cũ, không chạy nhiều notebook GPU song song trừ khi được yêu cầu rõ.
   Attach GPU **RTX PRO 6000 Blackwell 96GB** (nút specs ở header).
2. Upload qua sidebar molab: file `setup_*.py` của folder đã chọn + ảnh khóa
   (vd `duel_key1.png`). Marimo **không có lệnh `!`**; mọi cell dùng
   `subprocess` với alias gạch dưới (hai cell cùng `import subprocess` sẽ lỗi
   "Multiple cells define subprocess"):
   ```python
   import subprocess as _subprocess, sys as _sys
   _subprocess.run([_sys.executable, "setup_pih3_molab.py", "--start"], check=True)
   ```
3. `--start` tự làm hết: kiểm tra GPU/đĩa → venv riêng (`<model>_workspace/.venv`)
   → clone ComfyUI (driver ≥580: v0.49.0 + PyTorch cu130; <580: v0.35.0 + cu128)
   → tải model từ Hugging Face (**không cần token**, repo công khai; có
   `HF_TOKEN` trong env thì đỡ giới hạn tốc độ, script không in token)
   → khởi động ComfyUI ở `127.0.0.1:8188`. Chạy lại an toàn: file đủ dung
   lượng bỏ qua, file dở resume. Setup mới tinh ~5–6 phút (tải 37–49GB).
4. Render bằng `--generate` (gửi graph qua API ComfyUI trong notebook,
   không cần mở giao diện). Clip đầu tiên luôn gồm nạp model + compile
   (có thể 90–145s) — **chỉ so sánh số warm** (clip thứ 2 trở đi, cùng shape).
5. **Tải clip về máy ngay sau render**: session molab tối đa ~12 giờ, idle bị
   tắt, file có thể không giữ qua session sau.
6. **Molab kẹt** "Scheduling sandbox / invalid response" kéo dài: shutdown/
   restart session ngay, không chờ reload; 2 phút không lên cell thì báo
   người dùng mở trình duyệt làm tay.
7. Không đổi `--listen 0.0.0.0` (ComfyUI không xác thực). Render lỗi: xem cuối
   `<model>_workspace/comfyui.log`. Thiếu node: chạy lại `--update-comfy --start`.

## Prompt họ H3 (02/03/04/05) — format bắt buộc

Prompt mặc định trong script là cảnh bà lão đấu kiếm rừng trúc, đã dùng cho mọi
A/B. Format: `integrated_multimodal_description: [Shot 1] ... 0.0-1.5s: ...`
chia nhịp theo timestamp + `overall_soundscape:` + `non_diegetic_music:`.
Length theo lưới **17k+5 frame @24fps**: 141 = 5,875s, 243 = 10,125s,
481 ≈ 20,04s. Clip 10–20s phải viết prompt riêng nhịp dày (xem
`06_docs_benchmarks/PROMPT_20S_NHIP_DAY_vi.md`); kéo giãn prompt 6s gây đứng
chờ ở cuối. Khóa consistency: giữ nguyên mọi chi tiết/tỉ lệ nhân vật qua các
ảnh khóa, chỉ vài chi tiết di chuyển; nối shot mượt, không khựng mỗi điểm nối.

## Số đo thật tổng hợp (warm, RTX PRO 6000)

- **AniSora**: final 720×1280/8 bước 180s; turbo 832×480/4 bước 30s (chuẩn);
  20s/clip bị chê xấu, 3 bước vỡ cảnh + lòi watermark — không dùng.
  Song song 2 instance cùng GPU không nhanh hơn tuần tự đáng kể.
- **FastH3**: i2v 1344×768 ~65s/clip 5,875s ~8,4/10; 480p+upscale 33,6s/clip
  chất lượng gần gốc. Shot dài hơn/song song 2 instance đều chậm hơn tuần tự.
- **pi-H3 dense**: 4-step 1344×768 55s ~8,3; 2-step 30s ~8,0; 832×480 ấm máy
  4-step 25s ~8,3, 2-step 20s ~7,8.
- **pi-H3 + Spark** (keep_percent 20): 4-step 1344×768 **30s** ~8,3; 2-step
  **25s** ~8,0 (còn vệt ngang cận cảnh, vệt do DWD); 832×480 không nhanh hơn dense.
- **pi-H3 NVFP4**: 28,1s/5,875s ~8,2; 48,1s/10,125s. Chậm hơn số tác giả
  (27,5s/10s trên RTX 5090); audit đã loại trừ overhead/throttle/fallback và
  giả thuyết sai bản torch (cu130 cho sampler ngang cu132).
- **Kijai 2-step**: dense warm 84,1s (chỉ cứu chất lượng); +Spark 40,1/45,49s,
  hết vệt, ~8,0 — chỉ nhanh hơn NVFP4 ~5% theo số bảo thủ.
- **Nháp**: 512×288 clip 20,04s warm 17,41s executed (0,87–1,0:1, mờ, chỉ duyệt
  nhịp); 640×360 tỉ lệ 1,39:1 rõ hơn. Hòa vốn GPU khi loại >~18% (512) /
  >~29% (640) shot ở vòng nháp.
- **Quy đổi 10 phút phim (NVFP4)**: ~48 phút render một lượt, retake ×1,3
  ≈ 62–63 phút. Nút thắt là ảnh khóa + QC, không phải GPU
  (`06_docs_benchmarks/PIPELINE_BATCH_10MIN_vi.md`).

## Việc chưa làm / chưa chứng minh (đừng hứa thay)

- Pipeline batch 10 phút/ngày chưa dựng (mới có kế hoạch); nhất quán nhân vật
  qua ~100 shot liên tục chưa chứng minh; đối thoại tiếng Việt/cảnh đông chưa test.
- `pih3-direct` (NVFP4 không qua ComfyUI) đang dở dang trên molab, chưa có
  code trong gói này.
- Điểm /10 là tự chấm khắt khe của Harbor, mẫu nhỏ (1 cảnh chuẩn seed 31 cho
  họ H3) — A/B mới phải cùng ảnh khóa + cùng seed mới so được.
