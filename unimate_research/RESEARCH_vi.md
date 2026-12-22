# UniMate (Friedrich-M/UniMate) — nghiên cứu cho pipeline của Steven

Ngày: 2026-12-21. Nguồn: GitHub repo, README rig_preprocess, model card Hugging Face
Linzhan/UniMate, arXiv:2609.05415, project page. Chưa cài/chưa chạy thử — mọi điểm
chất lượng dưới đây là kỳ vọng, chưa phải số đo trên rig của Steven.

## Kết luận trước

UniMate là **text-to-motion cho skeleton đã rig sẵn**, không phải model video,
không tạo nhân vật, không rigging, không render hình đẹp. Đưa rig GLB/FBX + prompt
tiếng Anh, nó sinh animation 60 frame/30fps = **2 giây** cho đúng skeleton đó,
xuất GLB/FBX đã gắn chuyển động.

Với Steven: đáng test làm **máy đẻ motion bank cho lớp cảnh xa VRoid/VRM** trong
kiến trúc hybrid 3 lớp, vì nó giải đúng 3 lỗi pi-H3 hay mắc: duplicate người,
reset cuối clip, kiếm lóe trắng — rig thì nhân vật nhất quán tuyệt đối, một người
một kiếm, đổi góc camera/nền không render lại motion. Nhưng nó **không thay pi-H3**
ở cận mặt/cao trào: mặt vẫn là mặt VRoid (~6/10 như đã chấm), không có nền,
ánh sáng, biểu cảm, khẩu hình. Tự chấm kỳ vọng: motion đơn giản (đi/chạy/nhảy/
đấm/đá/ngồi đứng) 7–7,5/10; đấu kiếm hai người có tiếp xúc vũ khí 4–5/10.

Rủi ro lớn nhất không phải kỹ thuật mà là giấy phép: code MIT nhưng **checkpoint
CC BY-NC 4.0 (phi thương mại)** — đăng YouTube bật kiếm tiền là vùng rủi ro.
Theo nguyên tắc "không loại cái gì, điều chỉnh thôi": dùng để test/research và
đẻ motion nháp thì ổn; sản xuất thương mại cần cân nhắc lại hoặc tự train.

## Nó làm được gì (theo repo/model card)

- Một model duy nhất (74,1M tham số, bản khuyến nghị `unimate_uniml3d_f60_v3`,
  150k steps) animate skeleton 5–70 khớp bất kỳ topology: người, thú 4 chân,
  chim, cá, côn trùng, rắn, vật có khớp. Không train lại theo rig, không
  test-time optimization.
- Input: rigged GLB/glTF/FBX (có animation hay không đều được) qua
  `rig_preprocess` → thư mục asset (`cond.npy` + GLB canonical + preview),
  rồi sampler nhận prompt. **Không cần tải dataset 88GB** nếu dùng asset của mình.
- Output cố định 60 frame @30fps (2 giây); dài hơn bằng **motion expansion**
  nối nhiều prompt, đoạn sau ghim frame đầu vào đuôi đoạn trước.
- Hai ứng dụng zero-shot cùng model: **in-betweening** (ghim pose đầu/cuối,
  sinh chuyển tiếp — hợp workflow khóa keyframe của Steven) và **motion editing**
  (giữ một số khớp, sinh lại phần còn lại theo prompt mới).
- Prompt phải ngắn, một động tác, bắt đầu "An object ..." (vd "An object kicks
  with the right leg."), tiếng Anh; `--cfg_scale` mặc định 3, tăng 5–7 nếu
  model phớt lờ prompt. Sinh nhiều mẫu (`--num_repetitions`) rồi chọn.
- Dataset UniML3D: README nói 13.769 clip / 7.430 skeleton (paper ghi 13.006
  sequence — bản release đã mở rộng), nguồn Mixamo + Objaverse-XL + Truebones ZOO.
- Tốc độ: repo tuyên bố "real time" nhưng không công bố số giây/clip chính thức
  trong README. Nguồn phụ (chưa kiểm chứng) nói ~1,3 giây/prompt trên H100,
  ~1,2GB VRAM; bản port WebGPU của bên thứ ba đo 10–30 giây/clip 2 giây trên
  Apple M4 Max tùy số khớp. Checkpoint tải về 1,19GB (gồm optimizer), weights
  thuần ~283MB + text encoder flan-t5-base tải riêng lần đầu.

## Điểm yếu — nói thẳng

- **Không có mô hình tiếp xúc (contact):** chính model card thừa nhận motion
  nhiều tiếp xúc sẽ trượt chân, trôi, lơ lửng, xuyên sàn; cần foot-locking/IK
  hậu xử lý. Đây đúng điểm Steven chấm gắt nhất (trọng lượng/quán tính).
- **Một skeleton mỗi lần, không hiểu đạo cụ:** không có đối thủ, không biết
  kiếm là gì, không giữ grip/tương tác hai người. Cảnh đấu kiếm thật vẫn phải
  dựng tay hoặc để pi-H3.
- **Giới hạn 70 khớp** (tối đa 71): rig game đầy đủ ngón tay/mặt/phụ kiện phải
  rút gọn trước. Kiểm tra thật trên file của Steven:
  `swordswoman_hanfu_rigged.glb` có **148 skin joints** (63 tóc, 16 váy/ngực
  spring, 4 mắt, 30 ngón tay) — vượt giới hạn hơn gấp đôi. Phần lõi `J_Bip`
  bỏ ngón tay/toe-end còn đúng **22 khớp** kiểu Mixamo, dùng được.
- **Chỉ sinh rotation + quỹ đạo root:** xương trượt/giãn giữ nguyên độ dài
  rest; tóc/váy spring bone, biểu cảm, khẩu hình nằm ngoài model.
- **Chất lượng không đều:** tác giả tự ghi "many motions and skeletons still
  fail", dữ liệu lệch về humanoid + locomotion phổ biến; motion lạ có thể
  đứng yên, giật, lệch prompt.
- **Cài đặt nặng và kén môi trường:** Python 3.10 + conda, torch 2.5.1+cu124,
  bpy 4.0 (Blender làm module), transformers 5.16.1, hai git dependency
  (CLIP, Motion), setuptools<81, `--no-build-isolation`. Dễ xung đột với môi
  trường pi-H3 hiện tại trên molab — phải env/notebook tách riêng.
- **Gán nhãn khớp:** mặc định dùng LLM (DeepSeek API key) để map tên xương
  sang từ vựng giải phẫu + chọn cặp facing; không có key thì fallback rule
  offline. Tên VRoid `J_Bip_L_UpperArm` khá đọc được, và 22 khớp lõi map tay
  được nên không bắt buộc tốn API.
- **Giấy phép dữ liệu rối:** checkpoint CC BY-NC 4.0; Truebones là pack thương
  mại và model card ghi có cáo buộc chưa kiểm chứng về nguồn asset từ game
  thương mại; Mixamo theo điều khoản Adobe; Objaverse-XL theo từng object.

## Áp vào pipeline của Steven thế nào

Đường dùng hợp lý nhất, không đụng pi-H3:

1. Rút gọn rig hanfu xuống 22 khớp lõi (bỏ tóc/váy/mắt/ngón tay khỏi skeleton
   đưa vào UniMate), map nhãn tay, chạy `rig_preprocess` với review.
2. Sinh motion bank: đi, chạy, nhảy, ngồi/đứng, vẫy, đấm, đá, chém đơn giản —
   mỗi prompt sinh 3–5 mẫu chọn mẫu sạch, expansion nối thành chuỗi 6–10 giây.
3. **Retarget rotation về rig VRM gốc** (không dùng GLB canonical của UniMate
   làm bản cuối vì sẽ mất expression/spring bone/chất liệu VRM): tóc/váy để
   spring bone tự mô phỏng, ngón tay pose grip kiếm cố định, kiếm gắn tay phải
   như hiện tại.
4. Render lớp cảnh xa bằng rig như hybrid pilot; cận mặt/cao trào vẫn pi-H3.

Lợi thế so với pi-H3 ở lớp này: nhất quán nhân vật tuyệt đối, motion tái dùng
thật qua nhiều tập/nền/góc máy (đúng hướng thư viện tái sử dụng), retake một
đoạn 2 giây rẻ. Nhược điểm: trần chất lượng hình là VRoid, tiếp xúc chân yếu,
đấu kiếm phức tạp không kỳ vọng cao.

## Kế hoạch test đề xuất (chưa chạy, chờ Steven duyệt)

- Notebook molab mới sạch, env riêng (không chồng lên notebook pi-H3), cài
  requirements, tải checkpoint v3 150k + flan-t5-base. Không tải dataset.
- Asset: bản rút gọn 22 khớp của `swordswoman_hanfu_rigged.glb`.
- Prompt test: walks forward / runs forward / jumps in place / punches forward /
  kicks with right leg / squats and stands up / swings a sword (kỳ vọng yếu) +
  expansion 3 đoạn + in-betweening hai pose khóa.
- Đo: giây/clip warm trên GPU molab, trượt chân, xuyên sàn, độ bám prompt,
  chất lượng điểm nối expansion. Tự chấm khắt khe từng clip, giao Steven xem.
- Tiêu chí đạt: motion đơn giản ≥7/10 và ≤5 giây máy/giây video thì đáng đưa
  vào motion bank lớp xa; dưới mức đó thì giữ làm công cụ phụ, không đầu tư thêm.

Máy local Muse hiện không có GPU và RAM khả dụng rất thấp nên không test tại
chỗ được; test thật phải qua molab như các model trước.
