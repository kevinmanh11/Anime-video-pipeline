# kimodo-qwen-adapter + NVIDIA Kimodo — nghiên cứu cho pipeline của Steven

Ngày: 2026-12-21. Nguồn: repo ubaada/kimodo-qwen-adapter (đọc cả code
`kimodo_glb.py` 699 dòng), model card nvidia/Kimodo-SOMA-RP-v1.2, HF adapter.
Chưa cài/chưa chạy thử — điểm chất lượng là kỳ vọng, chưa phải số đo.

## Kết luận trước

Đây không phải model motion mới. Nó là **adapter thay text encoder Llama-3-8B
của NVIDIA Kimodo bằng Qwen3-0.6B**, kèm script retarget/bake animation vào
GLB nhân vật của mình. Giá trị thật nằm ở Kimodo phía sau.

So với UniMate vừa nghiên cứu: với nhân vật người anime của Steven, **Kimodo +
adapter này thắng gần như mọi mặt quan trọng** — giấy phép thương mại được,
clip dài tới 10 giây một lượt, train trên 700 giờ mocap người thật, script
nhận diện sẵn xương VRM `J_Bip_*`, cài nhẹ, VRAM 2,43GB. UniMate chỉ hơn ở
skeleton phi nhân loại (thú/vật) và in-betweening/motion editing có sẵn.
Khuyến nghị: **test Kimodo trước, hoãn UniMate**.

Kỳ vọng tự chấm (chưa đo): đi/chạy/sinh hoạt 7,5–8/10, võ thuật tay không
7–7,5/10, múa kiếm (model không biết có kiếm) 5–6/10, biểu cảm/cận mặt 0 —
nó chỉ sinh chuyển động thân, mặt vẫn là mặt VRoid.

## Kimodo là gì

- Model diffusion text-to-motion của NVIDIA, 282M tham số, train trên
  Bones Rigplay **700 giờ mocap** người thật, skeleton SOMA (bản v1.2 xuất
  77 khớp). NVIDIA ghi model mạnh nhất ở locomotion, gesture, **combat**,
  dancing, sinh hoạt thường ngày.
- Prompt tự nhiên nhiều giai đoạn ("A person runs forward and then jumps."),
  độ dài tùy chọn tối đa **300 frame @30fps = 10 giây** một lượt — gấp 5 lần
  đoạn 2 giây của UniMate, không phải nối expansion.
- Ngoài text còn nhận **constraint**: pose toàn thân tại frame khóa, vị trí
  tay/chân (end-effector), đường đi/waypoint trên mặt đất. Đây là kiểm soát
  dàn cảnh thật (đi tới đúng điểm, tay chạm đúng chỗ). Nhưng lưu ý: script
  adapter chỉ expose prompt/frames/steps/seed/quant, **không expose
  constraint** — muốn dùng phải gọi API Kimodo gốc và tự gắn encoder Qwen vào.
- Giấy phép: code Kimodo Apache-2.0, model **NVIDIA Open Model License**,
  model card ghi rõ "ready for commercial use"; adapter Apache-2.0. Sạch hơn
  hẳn checkpoint CC BY-NC của UniMate cho YouTube kiếm tiền.
- Giới hạn NVIDIA tự thừa nhận: còn foot skating (trượt chân), không phải
  lúc nào cũng bám prompt, **chỉ sinh motion người thật, không làm được
  chuyển động cartoon/phi vật lý kiểu anime**, không nhận biết vật thể
  xung quanh (kiếm, bàn, ghế), mỗi model một skeleton cố định.

## Adapter Qwen đóng góp gì

- VRAM tổng 17,2GB → **2,43GB** (bf16), bản q4 xuống **0,85GB**; tải encoder
  1,27GB thay vì 16,1GB. Trên molab GPU lớn thì không cần q4, cứ bf16 cho sạch.
- Benchmark tự báo cáo của tác giả trên 64 prompt: R@1/R@5 bằng bản Llama
  (67,2%/93,8%), tương đồng text-motion 98,8%. Nhưng motion sinh ra khác bản
  Llama ở mức MPJPE 0,232m — không phải giống hệt, và benchmark là tự đo,
  repo mới tạo 2026-12-18, 14 commit, 65 star, một tác giả.
- Script `kimodo_glb.py` ba lệnh: `generate` prompt → clip master `.npz`,
  `bake` clip → GLB nhân vật bất kỳ (CPU, dưới 1 giây theo code), `animate`
  gộp cả hai. Clip master tái dùng cho nhiều nhân vật không cần GPU lại,
  `--anims-only` xuất file animation ~50KB. Đây đúng định dạng motion bank
  Steven cần: một kho `.npz` gắn nhãn, bake lên cast nào cũng được.

## Kiểm tra code retarget với rig của Steven (đọc code thật)

- Preset tên xương có sẵn **`j_bip_c_hips`, `j_bip_l_upperarm`, ...** — rig
  VRoid hanfu của Steven map tự động, không cần bone-map tay. Map 22 khớp lõi
  (hông, cột sống ×3, cổ, đầu, vai/tay/cẳng tay/bàn tay, đùi/cẳng chân/
  bàn chân/ngón chân hai bên).
- Ngón tay, tóc, váy, mắt không được animate: chúng giữ pose rest theo
  xương cha. Grip kiếm phải pose tay cố định; tóc/váy để spring bone mô
  phỏng khi render như hiện tại.
- Retarget chuyển rotation toàn cục, root scale theo tỉ lệ chiều cao hông
  của nhân vật đích, chân đặt lại mặt đất. Tỉ lệ anime (đầu to, chân ngắn,
  vai hẹp) là rủi ro thật: sải bước scale theo chiều cao hông chỉ gần đúng,
  vẫn có thể trượt chân; tay áo hanfu/váy dài dễ xuyên chân khi đá/ngồi.
- Script chỉ đọc skin đầu tiên của GLB — file hanfu có 4 skin nhưng mỗi skin
  đều chứa đủ 148 khớp nên không sao. Animation được bake thêm vào GLB gốc,
  giữ mesh/material; extension VRM có thể bị pygltflib làm rơi khi lưu lại,
  cần kiểm chứng lúc test, hoặc tách animation rồi áp về file VRM gốc.
- Một chi tiết đáng ngờ: script gọi model với `post_processing=False` — nếu
  Kimodo gốc có hậu xử lý khóa chân tiếp xúc thì bản này đang tắt, foot
  skating có thể tệ hơn bản chính thức. Test phải soi chân kỹ.
- Cài đặt nhẹ: torch>=2.2, transformers, peft, pygltflib, bitsandbytes +
  `git+https://github.com/nv-tlabs/kimodo.git`. Không conda Python 3.10,
  không bpy như UniMate. 50 bước diffusion mặc định, chưa có số giây/clip
  công bố — phải đo warm trên molab.

## So nhanh Kimodo+adapter vs UniMate cho Steven

| Tiêu chí | Kimodo + Qwen adapter | UniMate |
| --- | --- | --- |
| Skeleton | Người (SOMA77), retarget VRM sẵn preset | Mọi topology 5–70 khớp |
| Độ dài một lượt | Tới 10 giây, prompt nhiều giai đoạn | 2 giây, nối expansion |
| Dữ liệu | 700 giờ mocap người | 13.769 clip hỗn hợp Mixamo/Objaverse/Truebones |
| Kiểm soát | Pose/path/tay-chân constraint (script chưa expose) | In-betweening, motion editing |
| Thương mại | NVIDIA Open Model, ghi rõ dùng được | Checkpoint CC BY-NC |
| VRAM / cài | 2,43GB, pip thường | Nhỏ nhưng conda py3.10 + bpy nặng |
| Điểm yếu chung | Không biểu cảm, không đạo cụ, một nhân vật/lần, mặt VRoid | như Kimodo, thêm trượt chân nặng hơn |

## Kế hoạch test đề xuất (chưa chạy, chờ Steven duyệt)

- Notebook molab mới sạch, cài adapter + Kimodo, bf16, tải encoder Qwen +
  Kimodo-SOMA-RP-v1.2 (~vài GB, không phải 16GB Llama).
- Prompt test trên rig hanfu: walks forward confidently / runs then jumps /
  waves hello / sits down and stands up / punches and kicks (combat) /
  swings a sword (kỳ vọng yếu) / dances; mỗi prompt 150–300 frame.
- Đo: giây/clip warm, trượt chân, xuyên váy/tay áo, độ bám prompt nhiều
  giai đoạn, bake lại lên nhân vật nam thứ hai xem motion bank tái dùng thật.
- Tiêu chí đạt: sinh hoạt/locomotion ≥7,5/10, combat ≥7/10 và tốc độ
  ≤2 giây máy/giây video thì chốt Kimodo làm máy đẻ motion bank lớp cảnh xa,
  UniMate chỉ giữ cho thú/vật nếu sau này cần.
