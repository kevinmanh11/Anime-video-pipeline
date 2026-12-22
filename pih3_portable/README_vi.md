# Gói cài pi-H3 portable — phòng molab bị cắt

Dựng ngày 2026-12-21 theo yêu cầu của Steven. Mục đích: thuê máy Linux có GPU
ở bất kỳ nhà cung cấp nào (AceCloud, Vultr, Vast.ai, RunPod, Modal, GPUtw),
SSH vào, chạy một lệnh cài, rồi render hàng đợi shot pi-H3 ngay, không phụ
thuộc molab.

## Cấu hình đã đo thật (không phải quảng cáo)

- Đường chính: **pi-H3 1.5 DWD 4-step, diffusion INT8 ConvRot + Spark-Attn**
  (keep_percent 20), sigma shift 12/3, euler, DWD Decode bỏ VAE decoder.
- Đo trên molab RTX PRO 6000 ngày 2026-12-20: 1344×768, 141 frame
  (5,875 giây video) render **30 giây/clip**, chất lượng tự chấm ~8,3/10.
- Preset mặc định của gói: **1152×640, steps 4, 121 frame, phát 18fps**
  (6,72 giây video). Bản direct trên molab đo 17,47 giây/clip ở preset này;
  bản ComfyUI trong gói này chưa đo riêng ở 1152×640.
- **Chiều cao phải chia hết cho 32.** 648/612 gây trôi dọc và wrap hình
  (đã đo 2026-12-21). Script tự chặn height sai.
- Steps 2 có vệt ngang cận cảnh, không dùng mặc định. Muốn thử thì cài thêm
  adapter bằng `bash install.sh --with-2step` rồi đặt `"steps": 2` trong queue.

## Card hỗ trợ và profile tự chọn

| Card | Profile | Model tải | Trạng thái kiểm chứng |
|---|---|---|---|
| RTX PRO 6000 96GB | `blackwell` | ~42,3 GB | Đã đo thật trên molab |
| RTX 5090 32GB | `blackwell` | ~42,3 GB | Chưa đo gói này; peak VRAM ~29GB nên vừa nhưng chật |
| H200 141GB / H100 80GB | `fp8` | ~53,7 GB | File FP8 tồn tại thật, chưa đo tốc độ/chất lượng |
| L40S 48GB | `fp8` | ~53,7 GB | Chưa đo |
| A100 80GB | `int8` | ~53,7 GB | Chưa đo; A100 không có FP8/FP4 nên đi INT8 |

Chi tiết từng card ở thư mục `config/`. Script tự chọn profile theo tên GPU;
ép tay bằng `bash install.sh --profile int8` nếu profile tự chọn bị lỗi
(ví dụ FP8 trên H100/L40S trục trặc thì quay về `int8`).

Yêu cầu máy: Linux x86_64, driver NVIDIA ≥570 (≥580 cho cu130/Blackwell
thoải mái), Python 3.10–3.14 (tốt nhất 3.12), đĩa trống **60–70 GB**,
VRAM ≥32GB khuyến nghị (dưới 24GB script dừng). RAM hệ thống nên ≥32GB.

## Model tải từ đâu

Repo công khai trên Hugging Face, không cần token:

- `Comfy-Org/MiniMax-H3`: diffusion FL2VA pruned (INT8 20,97GB hoặc FP8
  20,96GB), text encoder Qwen3-VL 32B (NVFP4-AWQ 15,69GB cho Blackwell,
  INT8 27,14GB cho card còn lại), video VAE INT8 2,81GB, audio VAE 0,61GB.
- `Lakonik/pi-H3`: adapter DWD 4-step INT8 ConvRot 2,19GB.
- Code: ComfyUI (bản v0.49.0 với driver ≥580, v0.35.0 với driver 570–579)
  và node `Lakonik/ComfyUI-piFlow`. Spark-Attn dùng bản tích hợp trong
  ComfyUI (`BlockSparseAttention`, selection `spark-attn`), không cài node rời.

Weights theo MiniMax H3 Community License. Gói này không chứa token,
mật khẩu hay thông tin đăng nhập nào.

## Cách dùng trên máy thuê

1. Thuê máy, SSH vào, đưa gói này lên máy (scp/rsync/git tùy nhà cung cấp),
   giải nén, vào thư mục `pih3_portable`.
2. Cài một lệnh (tải model 42–54GB, thời gian tùy mạng máy thuê):

   ```bash
   bash install.sh
   ```

   Chạy lại lệnh này bất cứ lúc nào cũng an toàn: phần đã xong bị bỏ qua,
   tải dở được resume. Kiểm tra trước không cài gì: `bash install.sh --dry-run`.
3. Chuẩn bị queue: copy `queue/queue_mau.json` thành queue của anh, sửa
   prompt, seed và ảnh khóa. Ảnh khóa để cùng thư mục với file queue
   (đường dẫn tương đối) hoặc ghi đường dẫn tuyệt đối. Đặt tên shot theo
   quy ước phiên bản, ví dụ `v01_ten_canh`, để rollback/forward.
4. Kiểm tra queue trước khi đốt giờ GPU:

   ```bash
   python3 run_queue.py queue/queue_cua_toi.json --dry-run
   ```

5. Render:

   ```bash
   python3 run_queue.py queue/queue_cua_toi.json
   ```

   Script tự khởi động ComfyUI ở 127.0.0.1:8188 nếu chưa chạy, render tuần
   tự từng shot, ghi log từng shot (seed, độ phân giải, fps, thời gian render)
   vào `pih3_workspace/output/queue_log.jsonl`. Chạy lại cùng queue sẽ bỏ qua
   shot đã xong (resume); `--force` render lại tất cả.
6. **Tải clip về máy nhà ngay sau mỗi batch.** Máy thuê có thể bị thu hồi,
   hết credit hoặc bị reclaim bất cứ lúc nào; output trên máy thuê không
   phải nơi lưu trữ.

Muốn xem giao diện ComfyUI: dùng SSH tunnel
`ssh -L 8188:127.0.0.1:8188 user@may-thue` rồi mở `http://127.0.0.1:8188`.
Đừng mở ComfyUI ra internet trực tiếp, nó không có xác thực.

## Lưu ý theo nhà cung cấp

- **AceCloud**: credit hạn 7 ngày kể từ tạo tài khoản (theo trang L40S,
  mâu thuẫn FAQ 30 ngày), KYC DigiLocker chưa rõ đường cho tài khoản Việt Nam.
  Chỉ tạo tài khoản khi queue đã sẵn sàng đốt ngay. SSH root, không Jupyter.
- **Vultr**: credit 300 USD/30 ngày, cần gắn thẻ; card A100/L40S đi profile
  `int8`/`fp8`. Tắt máy trước khi credit hết để khỏi trừ thẻ.
- **Vast.ai / RunPod**: RTX 5090 rẻ nhất; destroy instance sau batch để khỏi
  tốn tiền storage. Model tải lại mỗi máy mới, tính cả thời gian tải vào giá.
- **Modal**: serverless, không phải máy SSH thường; gói này dùng được trong
  container có GPU + đĩa đủ lớn, nhưng cần bọc thêm lớp chạy Modal riêng,
  chưa làm trong gói này.
- **GPUtw**: 120 phút PRO 6000 hết hạn 01/01/2027; model phải để trong
  `/vault` theo quy định của họ, thư mục cài đặt nên trỏ `--root /vault/pih3_workspace`.

## Điểm yếu đã biết, nói thẳng

- Chỉ profile `blackwell` là đã đo thật end-to-end (trên molab). Profile
  `fp8` và `int8` mới kiểm chứng file tồn tại trên Hugging Face ngày
  2026-12-21, chưa render thử trên H100/H200/L40S/A100. Shot đầu tiên trên
  máy mới phải coi là shot đo: kiểm tra tốc độ, VRAM và chất lượng trước
  khi đốt cả queue.
- Encoder INT8 27,14GB làm bộ model profile fp8/int8 nặng hơn Blackwell
  11,4GB, tải lâu hơn và cần đĩa lớn hơn.
- Ảnh khóa cuối (`last_frame`) phụ thuộc node `MiniMaxH3ImageToVideo` trên
  máy đích có input đó hay không; script tự dò qua `/object_info` và cảnh báo
  nếu không có, khi đó shot chạy chỉ với ảnh đầu.
- Chưa có lớp bọc Modal/ZeroGPU, chưa tự động tải clip về, chưa QC tự động.
- Tốc độ trên card thuê khác molab sẽ khác; đừng lấy 30 giây/clip làm cam kết
  cho A100/L40S.
