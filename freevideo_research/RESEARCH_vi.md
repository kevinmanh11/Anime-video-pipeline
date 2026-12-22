# Nghiên cứu repo FreeVideo — 2026-12-19

Repo: https://github.com/FlashML-org/FreeVideo

## Kết luận ngắn

FreeVideo đáng test A/B với AniSora V3.2 cho cảnh nhiều chi tiết/nhiều nhân vật (Bạch Đằng, rừng trúc), vì MiniMax H3 nhận khóa đầu–cuối + tối đa 9 ảnh tham chiếu + video/audio tham chiếu và sinh âm thanh gốc. Nhưng gần như chắc chắn **chậm hơn nhiều** chuẩn AniSora hiện tại của Steven (30 giây/clip 5 giây 832×480; 40 giây/clip balanced 960×544). Không nên thay AniSora làm máy render nhanh; nên dùng FreeVideo như máy chất lượng/consistency cho shot khó, nếu test thật chứng minh giữ chi tiết tốt hơn.

## Repo là gì

- FreeVideo (FlashML-org) là engine suy luận + ứng dụng desktop chạy **MiniMax H3** local, dựa trên bản tăng tốc 8 bước **VDN-H3** của OpenVDN (Video DeltaNet). Không phải model mới.
- Tính đến 2026-12-19: v0.7.1, khoảng 6.415 star, 921 fork, 112 release, code Apache-2.0. Repo tạo 2026-09-13, mở nguồn 2026-10-02, cập nhật gần như hằng ngày → mạnh nhưng còn non, nhiều issue.
- v0.7.0 (2026-12-18) chuyển thành ứng dụng standalone (infinite canvas), **không còn chạy như ComfyUI custom node** như các bài review cũ mô tả. Có 5 view: Create, Images, Canvas, Edit, Autopilot (agent tự lái qua MCP/CLI).
- Chạy NVIDIA compute capability ≥ 8.0 (RTX 30 trở lên, gồm card professional), tối thiểu 8 GB VRAM + 16 GB RAM; Linux cần driver ≥ 580. Card workstation/datacenter kiến trúc mới dùng FP8, GeForce dùng int8.
- Cài Linux/server: `git clone https://github.com/FlashML-org/FreeVideo.git && cd FreeVideo && ./setup.sh`. Setup kiểm tra GPU/RAM/đĩa, hiện kế hoạch, xác nhận rồi cài runtime + model, mở giao diện qua browser cổng 8188; có CLI `./freevideo generate --prompt-file prompt.txt --out video.mp4` và server qua SSH tunnel/token.
- Dung lượng: bộ model khoảng 49–53 GB tải về; một lần cài thật trên GPU thuê ghi kế hoạch đĩa khoảng 71 GB gồm cài đặt + cache dự phòng. Cần chừa đĩa tương đương AniSora (~52 GB trống) hoặc hơn.

## Khả năng của MiniMax H3 (model gốc)

- Sinh video **kèm audio stereo 32 kHz** trong cùng một lượt; 24 fps gốc (FreeVideo có xuất nội suy 48/60 fps từ v0.6.5).
- Độ dài gốc 4–15 giây/lượt; FreeVideo nối đoạn để làm video trên 1 phút, có timeline Edit, phụ đề tự động.
- Độ phân giải gốc cạnh ngắn 768 px (768p-class); 2K là workflow/API riêng của MiniMax, không nên kỳ vọng FreeVideo local cho 2K gốc. Thực tế cộng đồng render 1344×768, 768×1344, tới 1920×1088.
- Hai chế độ: FL2VA (0/1/2 ảnh: text-to-video, khóa đầu, khóa cuối, hoặc khóa đầu+cuối) và Ref2VA (tối đa 9 ảnh + 3 video + 3 audio tham chiếu, tổng 12 file). Đây là điểm hơn AniSora cho consistency: nạp character sheet nhiều góc + ảnh khóa cảnh cùng lúc.
- 4 mức chất lượng Light/Medium/High/Max. Light/Medium là hai lượt 8+3 bước kèm upscale học máy 2×/1,5×; High 16 bước, Max 20 bước một lượt. Preview nửa độ phân giải trước, chỉ finish bản ưng ý.
- LoRA cộng đồng của MiniMax H3 dùng được.
- Cộng đồng ghi nhận H3 giữ nét vẽ anime/2D, tỉ lệ và màu nhân vật khá tốt qua cả đoạn hành động, nhưng vung kiếm nhanh vẫn có thể nhòe/melt và mặt nhỏ ở xa bị mềm — có cả pipeline cộng đồng riêng để sửa các lỗi này. AniSora là model chuyên anime nên chưa chắc H3 thắng về phong cách; phải test cùng ảnh khóa mới kết luận.

## Tốc độ thực tế (điểm yếu lớn nhất)

Số đo cộng đồng trong repo (end-to-end, chủ yếu bản cũ hơn v0.7):

- RTX 5090 32 GB, 1344×768, 10 giây, Light: 249–400 giây tùy máy/bản; số của team khoảng 122 giây. Dọc 1088×1920 10 giây Light: 638 giây.
- RTX 5080 16 GB, 1344×768, 10 giây, Light: 240–312 giây.
- RTX PRO 5000 72 GB, 768×1344, 10 giây, High: 552 giây.
- Card 8 GB: thường 10–20 phút cho clip 10 giây 1344×768 Light.

So với AniSora đã đo thật trên molab RTX PRO 6000 96 GB: 30 giây/clip 5 giây 832×480 (4 bước), 40 giây/clip 960×544, 100 giây/clip 10 giây một lượt. FreeVideo trên cùng card PRO 6000 chưa có số đo công khai trực tiếp; ước lượng thận trọng cho clip 5 giây 832×480 Light là vài phút, không phải 30 giây. Lợi thế của FreeVideo là chất lượng/âm thanh/tham chiếu, không phải tốc độ.

## Giấy phép

- Code FreeVideo: Apache-2.0.
- Weights MiniMax H3/VDN-H3: **MiniMax H3 Community License**, không phải open-source thuần. Cấm dùng ở EU, Anh, Hàn Quốc, Mỹ. Việt Nam không nằm trong vùng cấm, nên Steven dùng tại Việt Nam được theo văn bản hiện tại. Thương mại được phép dưới ngưỡng doanh thu 20 triệu USD/năm (trên ngưỡng cần xin phép riêng); sản phẩm thương mại phải hiển thị "MiniMax H3". Không được dùng output để cải thiện model AI khác ngoài H3. MiniMax không nhận quyền sở hữu output.

## Rủi ro khi chạy trên molab

1. Setup tương tác (hiện kế hoạch, chờ xác nhận, mở browser) — cần bọc script tự động hóa, chưa có template cloud sẵn.
2. Tải ~50 GB model + đĩa kế hoạch ~71 GB; session molab có hạn giờ nên phải tải output về sớm, và cài lại mỗi session mới nếu không giữ được đĩa.
3. Repo thay đổi rất nhanh (112 release trong ~2,5 tháng); nên ghim phiên bản v0.7.1 khi test để kết quả so sánh được.
4. Driver Linux phải ≥ 580; cần kiểm tra trên molab trước khi tải model.
5. Chưa rõ CLI `generate` có đủ cờ khóa đầu/cuối/tham chiếu/seed/chất lượng như giao diện hay phải đi qua MCP/agent API — cần đọc `--help` sau khi clone, trước khi viết script render hàng loạt.

## Kế hoạch test A/B đề xuất (chưa chạy)

Dùng đúng bộ ảnh khóa Bạch Đằng và/hoặc rừng trúc đã duyệt, cùng prompt, so trực tiếp với AniSora:

1. Shot 5 giây khóa đầu–cuối, 832×480 hoặc 960×544, Light, đo thời gian thật trên PRO 6000.
2. Cùng shot với thêm ảnh tham chiếu (character sheet/thuyền) ở chế độ Ref2VA, xem consistency đầu rồng, buồm, người nhảy.
3. Chấm theo tiêu chí Steven: giữ chi tiết không biến dạng, chuyển động có biên độ, camera đứng yên đúng khóa, kiếm/vũ khí rõ, thời gian render.
4. Chỉ nhận FreeVideo vào quy trình nếu thắng rõ về consistency ở mức thời gian chấp nhận được cho shot khó; AniSora giữ vai trò render nhanh 30–40 giây.

## Nguồn chính

- Repo và README: https://github.com/FlashML-org/FreeVideo
- Hướng dẫn Linux/server: https://github.com/FlashML-org/FreeVideo/blob/main/docs/Linux.md
- Bảng thời gian cộng đồng: https://github.com/FlashML-org/FreeVideo/blob/main/docs/community-results.md
- Giấy phép weights: https://huggingface.co/OpenVDN/vdn-minimax-h3-edge/blob/main/LICENSE
- Thông số MiniMax H3: https://huggingface.co/MHWJJ/MiniMax-H3/blob/main/README.md
