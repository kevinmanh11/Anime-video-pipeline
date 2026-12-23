# Tạo video từ ảnh không cần GPU — nghiên cứu 2026-12-23

Bối cảnh: 1 giờ phim/ngày, tối thiểu 20 phút hành động, 18fps, không molab, free + ~100k/tháng.
Máy đo local: Muse VM 4 CPU, RAM 7.8GiB, ffmpeg 9.1 (máy yếu — số đo là cận dưới).
Ảnh test: bộ maple 1344x768 có sẵn. Đầu ra test 1152x640, 18fps.

## Kết luận thẳng
Không có AI image-to-video chạy CPU đạt chất lượng/sản lượng pi-H3. CPU thắng ở
**hoạt hình lớp (layer animation)**: tách lớp + rig xương 2D + parallax + camera +
hiệu ứng + snap pose. Nút thắt thật không còn là render mà là **nguồn ảnh khóa/pose**:
hành động 20 phút ở 6 pose/giây cần 7.200 pose/ngày nếu vẽ từng pose — không nguồn
nào cấp nổi. Chỉ rig tái dùng + motion bank mới phá được nút này.

## Số đo thật trên máy local (2026-12-23)
| Cách | Clip | Thời gian máy / 1s phim | QC khắt khe |
|---|---|---:|---|
| v01 camera pan/zoom + warp gió + lá rơi | 5s, 90 frame | **0,94 s/s** (4,69s/5s) | Mặt/kiếm/trang phục giữ nguyên 100% vì không sinh pixel mới. Yếu: nhân vật đứng yên thật, lá vẽ ellipse trông như chấm cam giả. Cần sprite lá thật + mask tóc/vải. |
| v02 ffmpeg minterpolate mci giữa 3 ảnh khóa | 1,06s, 19 frame | **4,2 s/s** (4,47s) | **Trượt nặng**: pose nhảy xa -> khung giữa tan thành bóng ma, nhân vật mờ đôi. Chỉ dùng khi 2 pose gần nhau. |
| v03 snap pose + rung camera | 1,5s, 27 frame | **0,32 s/s** (0,48s) | Nét mọi khung, đúng nhịp anime dứt khoát Steven chốt. Yếu: giật nếu pose thưa, cần smear/speed-line che. |

Quy ra 60 phút phim: v01-style ~56 phút máy, v03-style ~19 phút, minterpolate toàn
phim ~4,2 giờ (và hỏng ở hành động nhanh). Render CPU không phải nút thắt.

## Các đường đã rà soát
1. **AI i2v CPU (Wan/LTX/AnimateDiff qua stable-diffusion.cpp GGUF)** — chạy được
   trên giấy, chết ở sản lượng: Wan2.2-5B trên M2 (Metal + CPU VAE) ~25 phút cho
   clip 0,8s; Wan1.3B CPU ~55s/bước; AnimateDiff CPU ~2 phút/frame. 20 phút hành
   động = hàng nghìn giờ máy. Loại khỏi pipeline, chỉ đáng nghịch 1 clip hero qua đêm.
2. **Sinh ảnh khóa bằng CPU** — SDXL-Turbo OpenVINO (Intel) ~12s/ảnh 512, ~25s ở
   768; sd.cpp SD-Turbo q8 ~22s/ảnh 512 (7 CPU). Illustrious/NoobAI chất lượng thật
   trên CPU tính bằng phút/ảnh. CPU không cấp nổi frame hàng loạt; ảnh khóa vẫn
   lấy từ Muse/GPU free/web, CPU chỉ diễn.
3. **Tách lớp tự động CPU** — rẻ và đủ nhanh vì làm 1 lần/ảnh khóa:
   rembg isnet-anime (tách nhân vật anime), Depth Anything V2 Small ONNX
   (~0,1–0,4s/ảnh CPU) cho parallax độ sâu, MediaPipe pose (~25–33ms/frame)
   trích chuyển động từ video tham chiếu thành motion bank.
4. **Rig xương 2D từ ảnh** — đòn bẩy sản lượng thật: rig 1 lần, diễn mọi tập.
   Ứng viên mới cần kiểm chứng bằng file thật trước khi tin: Rigby2D (claim
   AutoRig PSD + lip-sync + MCP), TextRig (claim 1 PNG phẳng -> DragonBones qua
   MCP), OpenBone, Bone-2D (MIT, xuất Spine 4.3). Chưa repo nào được test ở đây;
   cổng đậu: rig nhân vật hanfu thật, vung kiếm không rách khớp/váy, xuất MP4/PNG
   sequence bằng CPU, đo thời gian rig 1 nhân vật.
5. **Nội suy frame CPU (RIFE ncnn / FILM / minterpolate)** — chỉ là keo nối pose
   gần. Số liệu ngoài mâu thuẫn lớn (10–30fps 1080p trên CPU mạnh vs 1,4s/frame
   540x960 trên 4 core llvmpipe) nên phải đo trên máy đích. Cấm morph pose xa
   (bằng chứng v02).
6. **EbSynth/ReEzSynth** — truyền phong cách từ ảnh khóa lên video dẫn (rig/3D
   blocking). Có bản CPU nhưng tốc độ CPU thật chưa đo; đáng test nếu đã có
   motion dẫn từ VRoid/mocap. Không tự tạo chuyển động từ 1 ảnh tĩnh.

## Kiến trúc đề xuất (0 GPU cho phần diễn)
- **40 phút thoại/tĩnh**: ảnh khóa + lớp mặt mắt/miệng (đã có) + parallax depth +
  camera + warp tóc/vải theo mask + sprite hiệu ứng thật. ~1s máy/1s phim.
- **~16 phút hành động thường**: rig xương 2D + motion bank (MediaPipe trích từ
  video tham chiếu/mocap của Steven) + snap nhịp + smear/speed-line/shake +
  nhiều cảnh ngắn. Nội suy chỉ nối pose gần.
- **~4 phút hero/cao trào**: nếu tuyệt đối 0 GPU thì snap pose vẽ kỹ + hiệu ứng,
  chấp nhận trần ~7/10 thay pi-H3 ~8,3/10. Muốn giữ 8,3 thì phần này vẫn cần
  GPU free như phân bổ cũ — CPU không thay được, nói thẳng.

## Cổng test tiếp theo (chưa chạy, chờ Steven chốt)
Test 60 giây: 30s thoại parallax+lớp mặt, 20s hành động rig/snap, 10s hero snap.
Đậu khi: render CPU <= 2 phút cho 60s phim, không bóng ma, mặt giữ >= 8/10,
kiếm không tách đôi, và rig 1 nhân vật hanfu xong trong <= 30 phút máy+người.
Trước đó test nhanh Rigby2D/TextRig trên 1 ảnh nhân vật thật để chọn rig.

## Nguồn chính
- builderai.tools/blog/running-ai-tools-without-a-gpu-2026 (video CPU = không)
- huggingface.co/jc-builds/Wan2.2-TI2V-5B-iOS (25 phút/clip 0,8s trên M2)
- tenstorrent.com AnimateDiff CPU baseline (~2 phút/frame)
- galuin.com/blog/imagegen-benchmark (SDXL-Turbo CPU 12s/512)
- dev.to minterpolate benchmark (19s máy/1s phim 720p, 20 thread)
- runlocalai.co/tasks/interpolation + FrameCore RIFE skill (số RIFE CPU mâu thuẫn)
- github.com/iamgatz/Bone-2D, Rigby2D, TextRig, OpenBone (claim, chưa kiểm file)
- rembg isnet-anime; Depth Anything V2 Small ONNX; MediaPipe pose lite

## Test rig hanfu thật 2026-12-23 (Rigby2D vs TextRig)
Nhân vật: swordswoman hanfu trắng/xanh 739x1333, kiếm tay phải, tóc dài, tay áo rộng.
- **TextRig: ĐẬU có điều kiện.** Agent viết skeleton 11 bones + 10 pieces + 2 animation
  (idle, sword_swing), build DragonBones 19,2s CPU, atlas 2017x1352. Lỗi thật đã bắt:
  thiếu piece forearm thì kiếm rời tay; polygon chồng nhau thì nhân đôi kiếm.
  Renderer gốc không chạy được trên máy này (Playwright Chromium download fail sau
  5 phút), preview bằng renderer CPU tự viết từ markup. Tóc/váy còn cứng, cần
  deform/path wave + polygon ôm silhouette hơn để hết fill bịa.
- **Rigby2D: TRƯỢT ở cửa vào cho bài toán này.** AutoRig không cắt ảnh phẳng
  (autorig PNG bị từ chối), cần PSD/layer cắt sẵn — tức vẫn phải làm khâu cắt lớp
  như TextRig trước. Render mặc định GPU/NVENC, đường software cần Playwright.
  Sample nila.rigby validate ok nên editor/runtime không phải đồ giả; vai trò hợp:
  chỉnh tay/lip-sync/film sau khi đã có layer, không phải máy rig từ 1 ảnh.
- Kết luận: pipeline CPU lấy TextRig làm máy cắt+rig từ ảnh khóa, Rigby2D để dành
  nếu sau này có PSD layer chuẩn. Cổng tiếp: render DragonBones thật (Pixi) +
  deform tóc/váy + motion bank vung kiếm nhiều góc.
