# pi-H3 NVFP4 GPTQ + fused kernel — FINAL hiện tại, đã chạy thật 20/12/2026

Nhanh nhất nhóm đẹp ≥8,2/10: warm **28,1s/clip 5,875s**, **48,1s/clip 10,125s**
(1344×768, 4-step). Chỉ nhanh hơn Spark INT8 (folder 03) ~6% nhưng cài phức
tạp hơn (2 node pack ngoài). Giữ phiên warm chạy batch thì dùng bản này.

## File
- `setup_pih3_molab.py` — BẮT BUỘC chạy trước: dựng nền ComfyUI + piFlow +
  model INT8 (xem folder 03). Notebook NVFP4 chạy chồng lên nền này.
- `pih3-nvfp4.py` — notebook marimo thật đã chạy trên molab (9 cell, tải về
  nguyên trạng 20/12). Cell của nó tự: clone node
  `sergqwer/ComfyUI-MiniMax-H3-pi-H3-NVFP4`, tải Spark-H3
  `ComfyUI-Spark-H3-0.2.1-linux-x86_64-sm120-cu130.zip` từ
  `zechengtang/Spark-H3`, tải 4 file NVFP4 từ
  `Maximilian228/MiniMax-H3-pi-H3-NVFP4-GPTQ` (diffusion NVFP4 fc2int8 GPTQ +
  DWD head int8 + encoder Qwen3VL NVFP4 GPTQ) + video VAE fp16 từ
  `Comfy-Org/MiniMax-H3`, vá shim `torch.jit.script` cho piFlow gmflow,
  restart ComfyUI, kiểm tra node `H3EngineOptions/H3FusedModulationSpark/
  MiniMaxH3SparkAttentionSM120`, rồi render qua graph dựng từ example
  workflow của node pack (cell cuối: length 243, seed 31).
- `graphs_api/*.json` — graph API thật của các lần render/audit NVFP4.

## Chạy end-to-end trên molab (notebook mới, GPU RTX PRO 6000)
1. Upload `setup_pih3_molab.py` + `../assets_keyframes/duel_key1.png`.
   Chạy cell `--start` như folder 03, chờ ComfyUI sẵn sàng 127.0.0.1:8188.
2. Mở `pih3-nvfp4.py` làm notebook molab (hoặc dán từng cell theo thứ tự),
   chạy tuần tự từ trên xuống. Cell upload đầu tiên dùng để đưa file vào
   `/marimo/` nếu cần. Đường dẫn trong notebook cố định `/marimo/...` và
   `pih3_workspace/` — giữ nguyên tên thư mục.
3. Render thêm: sửa `--label/--length/--seed` ở cell render cuối
   (length 141 = 5,875s, 243 = 10,125s). Clip đầu gồm nạp model+compile
   (~112–144s), chỉ tính số warm từ clip 2 cùng shape.

## Lưu ý đã đo
- Không có đường 2-step (weights merge 4-step).
- Chậm hơn số tác giả 27,5s/10s trên RTX 5090; audit loại trừ overhead
  (~7,4s), throttle, fused fallback, và giả thuyết torch cu130 (sampler
  ngang cu132). Đừng mất thời gian thử lại các hướng đó.
- Stack đã chạy: ComfyUI v0.49, PyTorch 2.16.0+cu132 (venv của setup_pih3).
