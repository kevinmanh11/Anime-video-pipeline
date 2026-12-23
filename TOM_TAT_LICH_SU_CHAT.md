# Tóm tắt lịch sử chat — Steven × Harbor

> Bản tóm tắt quyết định/kết quả theo ngày, cập nhật tự động mỗi giờ cùng lịch đẩy GitHub.
> Không chứa transcript nguyên văn, token hay thông tin riêng tư. Chi tiết kỹ thuật: `HUONG_DAN_DAY_DU.md` + LOG.md từng project.
> Cập nhật lần đầu: 2026-12-22.

## Mục tiêu xuyên suốt
- Pipeline video AI **local/free** đạt chất lượng Gemini Omni Flash, **1 clip 10 phút/ngày**; ước mơ dài hạn 2 giây máy/1 giây phim, 1 tập anime 30 phút/ngày bằng thư viện nhân vật/chuyển động/bối cảnh tái sử dụng.
- Ngân sách GPU ~100k VND/tháng; không mua credit cloud làm giải pháp, tiền chỉ cứu hộ khi mất molab.
- Đánh giá cực kỳ khách quan/khắt khe, số đo thật tách khỏi ước lượng; luôn báo fps/seed/độ phân giải/giây render; chờ Steven chốt mới render; retake đúng đoạn lỗi.
- Tạo video AI trực tiếp trong Muse bị chặn theo khu vực tài khoản (thử 17 và 20/12) — đường đi là pipeline local + rig/code.

## 2026-12-17 — Khởi đầu rig anime
- Steven đặt tên trợ lý **Harbor**. Quy ước: ghi LOG.md chi tiết từng bước/lỗi, clip `vNN_mota` + VERSIONS.md.
- Dựng project anime fight rig: engine IK 12 động tác nguyên thủy + kịch bản dạng dữ liệu; tool chỉnh bộ phận nhân vật, tool chỉnh vị trí nhân vật.
- Sở thích: video dọc 720×1280/60fps mượt; động tác tự nhiên có trọng lượng/quán tính, khóa bàn chân/trọng tâm.

## 2026-12-18 → 19 — Rig, hanfu, chuyển hướng model video
- Loop hanfu v23 dừng ở vòng 246 theo lệnh "Dừng" (19/12), clip cuối ~9,2/10 chưa final — không tự chạy lại.
- LTX-2.5 trên molab dừng 19/12, chuyển hướng AniSora.
- **AniSora V3.2 FP8**: turbo 832×480/4 step = 30s/clip 5s (chuẩn), balanced40 960×544 = 40s (bản đẹp); 3 step vỡ cảnh.
- **FastH3 A/B**: đường ảnh khóa i2v là chính (~8,4–8,5/10), ref ~7,8/10; 480p + upscale 33,6s/clip gần chất lượng gốc. Kế hoạch batch 10 phút/ngày đã soạn, chưa chốt dựng.
- Nguyên tắc molab: test mới notebook mới sạch, không song song GPU, kẹt sandbox restart ngay.

## 2026-12-20 — pi-H3, hybrid, nhân vật 3D
- **pi-H3 1.5/Spark/NVFP4**: Spark 4-step 1344×768 30s ~8,3/10; NVFP4 28,1s không phải bước nhảy; Kijai 2-step hết vệt ngang nhưng chậm. Đường chính **marimo direct không ComfyUI**, studio 5 cell một khung, mặc định 18fps, chỉ Upload ảnh.
- **Chiều cao render chia hết cho 32** (1152×640 sạch; 648/612 trôi dọc). Preset 1152×640/steps 4 = 2,60:1, nút thắt là tỉ lệ retake; cổng test 10 shot đậu ≥8/10 mới dựng batch.
- Pilot hybrid "Quán Trà Lúc 0 Giờ" 176,8s ~7,1/10; kiến trúc 3 lớp chốt: cảnh xa VRoid/VRM, cận mặt asset 2D lip-sync/blink, cao trào video model, camera khóa.
- Nhân vật/motion: Charakuru cần credit + máy Windows/macOS; Mazat free/MIT hợp cast phụ; Kimodo thắng UniMate cho người; chưa repo nào bấm nút ra nhân vật toàn thân đẹp/rig sạch. Asset 3D phải free + rigged sẵn, đẹp mọi góc, thay được quần áo.
- RAM máy local Muse rất thấp (available ~0,16–0,33 GiB) — check trước việc nặng.

## 2026-12-21 — Dự phòng GPU, quy trình chuyên nghiệp, LTX 2B
- Kaggle 2×T4 không thay molab cho pi-H3/AniSora; bộ dự phòng molab + Modal 30 USD/tháng + ZeroGPU/Kaggle; AceCloud hạn 7 ngày + KYC Ấn Độ, chưa tạo tài khoản. Gói pi-H3 portable đã dựng.
- Quy trình video 7 khâu (canon → shotlist → asset → keyframe gate → prompt compiler → QC/retake → edit): test v2 đậu 5/6 dùng ngay. Nhịp chuẩn: render 10s nhịp nhanh, tăng tốc 1,5× hậu kỳ. "Test trước, tốt rồi thì đóng thành skill" — chưa chốt đóng skill.
- **LTX-Video 2B distilled 0.9.8**: FP16 + xả T5 encoder peak 9,4GB vừa T4; bám prompt chữ yếu, khóa ảnh đầu-cuối giải quyết phần lớn; 1152×640 khóa đầu-cuối ~7,5/10 render 8,0s. Multi-scale hỏng do script lệch, chưa kết luận.
- Sandbox molab bị thu hồi buổi sáng, cài lại xong (lạnh 53,83s, ấm 14,96s cache-hit).
- Đích tạo ảnh khóa 1 ảnh 3 giây; đường local Illustrious/NoobAI + Lightning ước lượng 1–2s/ảnh, chưa đo.

## 2026-12-22 — LTX studio, Astra, GitHub
- LTX: mặt/kiếm ở 1152×640 ổn, tia lửa bằng prompt/hậu kỳ đều chưa tới — Steven chốt render lại không tia lửa, quét seed; sau đó xóa notebook cũ, dựng lại giao diện bấm nút kiểu pi-H3 direct, margin 20px giữa hai cột.
- **Game GPT-6.3 Astra**: trích thật Vespers hiệp sĩ (56 joint) và Eclipse Kaguya (24 joint) ra GLB; bản v2/v3 làm đẹp mặt/outfit, vẫn 0 animation, Kaguya 1 outfit. Princess có 11 outfit rời nhưng 0 rig.
- **GitHub**: kết nối tài khoản kevinmanh11, repo private `Anime-video-pipeline` chứa code/tài liệu/LOG theo từng thư mục project + `HUONG_DAN_DAY_DU.md` + file tóm tắt này. Đẩy tự động mỗi ngày 18:00: có thay đổi tạo branch `auto/...` merge vào main, Steven phê duyệt thường trực, không thông báo trừ khi lỗi.
- **Video chốt**: upload mp4 qua trình duyệt vào `videos_chot/`, tên `<model>_<YYYYMMDD>_<HHmm>_<tên-gốc>.mp4`; hiện chưa clip nào chốt.
- **LTX không tia lửa**: v18 seed 42 giữa clip bịa mặt hoạt hình cam khổng lồ; v19 seed 43 kiếm đôi/sash đỏ/katana biến mất một đoạn — cả hai 1152×640/121 frame/24fps, render ~8s, peak 9,8GB, chưa sạch. Harbor đề xuất quét 5 seed bằng studio một nút, Steven chưa duyệt quét.
- **LTX studio một nút** đã đóng gói `ltx_studio_molab.zip` (model resident, hiện fps/seed/độ phân giải/giây render), mới kiểm tra cú pháp, chưa chạy thử trên molab. Render qua điều khiển trình duyệt chậm ở khâu thao tác (6–9 phút, đo 17–21 phút/lượt) chứ không phải GPU (~8s/clip).
- **LTX không tia lửa tiếp**: v20/v21 xóa tia lửa hậu kỳ từ v13 vẫn còn tia lửa — Steven muốn render lại thật. Quét seed 44/45/46 (1152×640/121 frame/24fps, render 7,6–8,0s, peak 9,8GB): chọn **v22 seed 45** sạch nhất (không tia lửa, mặt rõ, kiếm cứng lúc chạm gậy, chỉ mềm thoáng qua một nhịp), chờ Steven xác nhận chốt.
- **LTX studio dựng lại**: Steven yêu cầu xóa hết notebook small-model-test, chỉ còn giao diện bấm nút kiểu pi-H3 direct, margin đúng 20px giữa cột trái/phải. Upload `ltx_studio.py` thất bại/bị hủy nên giao diện chưa hiện; đã sửa lỗi `gap` (marimo tính rem) thành đúng 20px và đóng gói lại, chờ Steven chọn chạy lại hay để sau.
- **Kaguya v3/v4**: v3 đã giao thay v2 (khôi phục đủ 162.944 tam giác, sửa lỗi indices uint16 tràn); v4 nhúng texture mặt 2048 + ảnh beauty render toon/rim/outline/bloom ~7,5/10 so với game ~8,5/10 (lớp đẹp nằm ở render, GLB chỉ cải thiện texture mặt). Vẫn 0 animation, 1 outfit, mặt một biểu cảm.
- **Repo thực ra đang public** (đính chính, không phải private như ghi trước); Steven đã được hướng dẫn chuyển private qua Settings > Danger Zone, tính đến 13:57 chưa xác nhận đã chuyển.
- **Đẩy GitHub tự động**: lượt 11:38 bị chặn thẻ phê duyệt ghi hết hạn (48 file chờ); lượt 13:58 thành công — branch `auto/2026-12-22-1358`, PR #1 merge vào main (48 file); lượt 15:08 thành công — branch `auto/2026-12-22-1508`, PR #2 merge vào main (4 file). Steven đổi lịch từ mỗi giờ sang **mỗi ngày một lần lúc 18:00** (Asia/Saigon), các quy tắc còn lại giữ nguyên. Branch auto sau merge không tự biến mất; đề xuất bật "Automatically delete head branches" chưa được xác nhận.

- **LTX studio đã dựng lại + test Render thật thành công** trên molab: notebook chỉ còn 4 cell studio, cột trái ~1/4, cột phải ~3/4, gap đúng 20px, mặc định 1152×640/121 frame/24fps/seed 45, render 8,2s, peak 19,3GB (encoder resident). Còn fallback âm thầm khi upload desync (tự dùng cặp ảnh khóa trong workspace) — bản gói local đã thêm nhãn nguồn ảnh, chưa upload lên notebook; Steven chốt không tạo cell mới, giữ giao diện studio hiện tại.
- **LTX 20 giây**: kéo giãn 1 cảnh (241 frame/12fps) vẫn slowmo + tóe tia lửa, chấm 3/10. Steven chốt 20s phải gồm **4 cảnh riêng**; v24 nối 4 cảnh 1152×640/24fps/20,04s (seed 45/49/45/45, render ~7,6–7,8s/cảnh, peak 19,3GB) chấm 6,5/10 (yếu nhất: hành động cảnh 2), chưa chốt. Steven chê vẫn slowmo, tăng tốc 3,5× thành v25 5,71s; bài học mỗi nhịp hành động thật chỉ ~1,5s. Steven yêu cầu render lại 4 cảnh × 241 frame/24fps rồi tăng tốc 2× hậu kỳ để vẫn đạt 20s — chưa có kết quả. Setup LTX ổn nhất đã đo: khóa đầu-cuối từng cảnh, 1152×640/121 frame/24fps/8 bước/FP16, một hành động/cảnh, prompt đoạn văn theo thứ tự thời gian (JSON/gạch đầu dòng tệ hơn), quét 2–3 seed, retake đúng cảnh lỗi; cận mặt/đấu kiếm gần vẫn cần pi-H3/AniSora.
- **Chấm clip theo 10 checkpoint** (mặt, vũ khí, trang phục, hành động, nhịp, bối cảnh, hiệu ứng, lỗi lạ, khóa đầu-cuối, thông số), điểm tổng = mục yếu nhất, không lấy trung bình.
- **Viewer Three.js shader như game** cho Kaguya v4/Vespers đã dựng (toon 4 bậc, outline, rim, bloom kiếm, chụp PNG, tải GLB lên xem); còn thua game ở pose tĩnh (0 animation), mặt một biểu cảm, nền procedural. Steven chê beauty render CPU quá xấu (~7,5/10 trần). Đã sparse clone thêm AstraEffort (Princess đủ 11 outfit, 21 GLB) nhưng dừng trước kiểm kê rig/animation chờ Steven xác nhận xử lý tiếp.
- **Humanoit** (`azakhary/humanoit`): mặt/tóc anime chỉ là preview, GLB xuất ra đầu người thật; chỉ template nữ, không hanfu/kiếm, clone không chạy độc lập, MIT chỉ phủ code. Steven chốt 17:51 chạy **test 30 phút cổng 3 bước** (3 outfit/3 góc PNG, export GLB Web kiểm bones/morphs + render Three.js, import motion chém kiếm kiểm retarget) — chưa có kết quả.
- **Repo 3D có AI MCP**: stack đề xuất Mazat (đẻ cast VRM qua MCP) → Ekza Studio (rig/animate VRM/VRMA qua MCP, còn alpha) → công cụ QC Three.js; Morphora chỉ thăm dò; VRoid MCP Bridge mạnh nhất về tủ đồ/mặt nhưng chỉ Windows. Steven đổi hướng sang nghiên cứu mặt anime thay vì chốt test A/B/C.
- **Repo chuyên mặt anime**: không repo nào cho đầu anime 3D đẹp 8,5/10 free + rig sạch. Đường cận mặt thắng nhất: tranh 2D → See-through tách PSD (mặt 7 phần) → LivLiv Player diễn blink/gaze/lip-sync; lớp 3D (Code Frames, eye shader, SDF face shadow) chỉ nâng mặt VRM quanh 7–7,5/10. Steven chưa chốt test nào.
- **Đẩy GitHub 16:54**: branch `auto/2026-12-22-1654`, PR #3 merge vào main (1 file tóm tắt).

## 2026-12-23 — Không molab: 1 giờ/ngày, pi-H3 nhẹ, mặt vẽ tay
- **Lịch đẩy GitHub đổi thành 4 mốc/ngày: 9h, 14h, 18h, 21h** (Asia/Saigon), phê duyệt thường trực, im lặng trừ lỗi/bị chặn. Lượt 9h sáng nay được Steven yêu cầu đẩy ngay thay thế lúc 10:22.
- **Tính kỹ GPU cho 1 giờ phim/ngày**: toàn pi-H3 preset nhanh 1152×640 cần ~101,4 giờ GPU/tháng, preset đẹp 1344×768 ~199,1 giờ/tháng (đã gồm retake +30%). Rẻ nhất trên giấy Salad RTX 5090 Lowest ~667k VND/tháng (nhanh) / ~1,31 triệu (đẹp); Vast preset nhanh ~1,60–1,79 triệu; HF PRO loại cho 1 giờ/ngày (vừa trên giấy cho 10 phút/ngày preset nhanh). Vultr credit 300 USD chỉ là cầu nối 30 ngày (~179,5 giờ L40S), phải chuẩn bị gói portable + hàng đợi keyframe trước khi nhận, hết hạn máy còn chạy sẽ trừ tiền thật.
- **Giữ chất lượng pi-H3, giảm xuống 16GB**: Steven yêu cầu không hạ xuống LTX/model nhỏ để làm ngân sách rẻ giả, mục tiêu pi-H3 dưới 20GB rồi chốt **16GB** (chưa rõ tổng file hay VRAM). Không có pi-H3 kiến trúc nhỏ chính thức; stack ghép trên giấy ~15,21GB (OrbitQuant W4A8 merge adapter + Qwen3-VL-4B INT4/ClipProj + VAE) chưa test tích hợp. Cổng đậu: cùng keyframe/seed, 1344×768/4 bước, peak ≤15,5GB, điểm yếu nhất ≥8,2/10. File cổng test pi-H3 16GB + Vast 30 giờ đã soạn (`proactivity/PIH3_16GB_VAST30H_TEST_GATE_2026-12-23.md`), chưa thuê/render/chốt. Vast 30 giờ/tháng: RTX 5090 ~505–529k cho ~9 phút/ngày preset đẹp; muốn 10 phút/ngày preset đẹp cần ~33,2 giờ GPU/tháng.
- **Modal: chỉ nghiên cứu**. Steven nói "Modal đi" rồi chốt ngay "Nghiên cứu thôi" — không mở lại đăng ký, không gắn thẻ, không chạy GPU khi chưa chốt lại. Lượt đăng ký bằng GitHub bị dừng trước kết quả cuối; chưa có tài khoản/credit 30 USD/tháng nào kích hoạt. Nguồn free/rẻ hơn Vast trên giấy: molab + Modal + ZeroGPU cứu cảnh + Kaggle ~30 giờ/tuần 2×T4 test stack 16GB + Salad máy trả tiền rẻ (node dễ bị thu hồi, chỉ container). Packet.ai/Novita/Colab/AI Pro/TPU đều không thắng Salad/Vast cho pi-H3 hiện tại (TPU chưa có bản port CUDA/Spark-Attn đã đo).
- **Bài toán không molab, free + ~100k/tháng**: trần bền vững trên giấy ~26,5 giờ GPU mạnh/tháng ≈ 8 phút/ngày preset đẹp / 15,7 phút/ngày preset nhanh nếu toàn pi-H3. Steven chốt lại yêu cầu **vẫn 1 giờ phim/ngày, tối thiểu 20 phút cảnh hành động/ngày**, đầu ra 18fps — chỉ khả thi dạng hybrid: pi-H3 ~3,4 phút hero/cận mặt/cao trào, phần còn lại ảnh ghép/rig/layer. Phân bổ cũ 10.764 frame thật/ngày gần hết biên (keeper phải ≥88%); phân bổ sửa **8.370 frame thật/ngày** (hành động nhanh 7,5, trung bình 3, thoại 1,5 hình/giây) dư ~29% trên giấy (`proactivity/BAN_GIAM_NHE_TINH_LAI_SAN_LUONG_2026-12-23.md`). Cổng test lát cắt 60 giây (20s hành động + 40s thoại, ~179 frame) đã soạn (`proactivity/CONG_TEST_60S_1GIO_20PHUT_HANH_DONG_2026-12-23.md`), chưa chạy/chốt chuẩn.
- **Bản giảm nhẹ sinh frame**: Steven chọn Illustrious/NoobAI FP16 + Lightning/DMD2 4 bước + character LoRA + ControlNet-LLLite pose/depth, bỏ IP-Adapter, sinh 960×544 rồi upscale/RIFE, batch 4. Ước lượng chưa đo: peak VRAM batch 4 ~10–13GB, hiệu dụng ~0,6–1,0 giây/frame RTX 3090, 1,5–2,5 giây/frame Kaggle T4. Dự đoán khắt khe: thoại 7,5–8,2/10, đấu kiếm nhanh 5,5–6,8/10 — không thay pi-H3 ở đoạn hero. **Qwen-Image** (Steven đính chính: model tạo ảnh, không phải video) chỉ khóa/sửa ảnh hero, quá chậm sinh frame hàng loạt; Wan/Wan-Animate không gánh 20 phút hành động/ngày. Muse tạo ảnh (~12,89 giây/ảnh, trôi nền/trang phục) chỉ hợp ảnh khóa/character sheet/nền mẫu.
- **Mặt vẽ tay tách lớp**: thay See-through bằng vẽ — biến thể toàn khung từ ảnh tham chiếu + cắt patch mắt/miệng theo tọa độ gốc. Steven chốt nhịp: cử động hoặc thật mượt hoặc chuyển thật nhanh, **chớp mắt nhanh gấp 3 (~0,11 giây)**, tách hết mắt/mũi/miệng thành lớp gắn chuyển động, **đầu xoay dứt khoát không xoay dần** (morph dần làm mờ mắt). Đã có khẩu hình A/I/U/O tách lớp chính diện (v13) và nghiêng (v11); v14 snap 15 frame blur vẫn mờ mắt, **v15 snap 3 frame settle không blur** (60fps, 768×768, 7,45s) chờ Steven chấm/chốt đóng thành công thức.

- **Video từ ảnh không GPU** (nghiên cứu + đo thật 23/12, `cpu_image_video_research/RESEARCH_vi.md`): không AI i2v CPU nào đạt sản lượng/chất pi-H3 (Wan/AnimateDiff CPU tính giờ/clip ngắn). CPU thắng ở layer animation: đo trên VM 4 CPU, parallax+warp+hiệu ứng **0,94 giây máy/1 giây phim**, snap pose **0,32 giây/giây**, minterpolate **4,2 giây/giây và bóng ma khi pose nhảy xa** (cấm morph pose xa). Nút thắt thật là nguồn pose (20 phút hành động 6 pose/giây = 7.200 pose/ngày) nên rig xương 2D tái dùng + motion bank là đòn bẩy; Rigby2D/TextRig/OpenBone/Bone-2D mới là claim chưa kiểm file. Steven chưa chốt cổng test 60 giây/test rig.

## Việc đang mở / chưa chốt
- Chốt chuẩn cổng test 60 giây cho mục tiêu 1 giờ/ngày + 20 phút hành động (phân bổ sửa 8.370 frame/ngày hay giữ cũ); chạy cổng test pi-H3 16GB + Vast; chấm v15 mặt vẽ tay snap 3 frame; Modal giữ ở nghiên cứu, chưa đăng ký/gắn thẻ/chạy GPU.
- LTX v22 seed 45 và v24 chờ Steven xác nhận chốt; render lại 4 cảnh × 241 frame tăng tốc 2× đạt 20s; upload bản LTX studio có nhãn nguồn ảnh lên notebook; chốt clip đầu tiên đưa lên `videos_chot/`; chuyển repo GitHub về private.
- Kết quả test Humanoit 30 phút cổng 3 bước; chốt test mặt anime (See-through→LivLiv / Code Frames / vrm-expressions); xác nhận xử lý tiếp AstraEffort đã clone; phản hồi viewer Astra đã gần game chưa.
- Test 10 shot pi-H3 preset 1152×640; dựng batch 10 phút/ngày; đóng quy trình thành skill.
- Kaggle pack LTX/Wan; đo tạo ảnh batch 4; test Kimodo/Blender/Lida/Ekza; bake animation + trích outfit Kaguya.
- Hanfu v23 và LTX-2.5 giữ nguyên trạng thái dừng, chỉ chạy lại khi Steven yêu cầu.
