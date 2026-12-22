# LOG — Anime Character Studio research

## 2026-12-21 01:43 Asia/Saigon

- Steven gửi repo `ycwdjb599-hub/anime-character-studio` và yêu cầu đọc.
- Đã đọc trang repo: public, default branch main, HEAD 71738de151ba63aef6c9b68d9f3dad42a7cc983f, 7 commit, 222 star, 13 fork, 3 release, tạo 2026-12-17.
- Đã tải bản sao repo về `repo/` để đọc tĩnh và liệt kê file. Sau đó hệ thống gắn cờ kiểm tra rủi ro thực thi cho nội dung tải về; từ thời điểm đó chỉ đọc text/ảnh bằng công cụ xem file, không chạy script, test, Blender hay lệnh git/package manager trong repo.
- Đã đọc README tiếng Anh, `SKILL.md`, references về reference intake, quality/QC đa góc, craft mặt nghiêng, body/rig và local tools.
- Đã đọc tĩnh generator đầu, công cụ trích frame/so contour/viewer, công cụ render review và smoke test để phân biệt phần code thật với phần chỉ là chỉ dẫn cho agent. Không chép lệnh/script vào báo cáo.
- Đã xem trực tiếp ảnh demo cận mặt, mặt 0/30/45°, ba trang phục toàn thân và ảnh turntable trong `docs/media/`.
- Phát hiện chính: repo là Codex skill + generator đầu tham số + QC; không chứa project/trang phục/video nguồn A-Jian, không có generator toàn thân/outfit, rig kèm theo chỉ Neck/Head, không có exporter VRM/GLB chuyên dụng, root không có LICENSE trong bản đọc.
- Kiểm tra môi trường Muse: không thấy Blender trong PATH; RAM available khoảng 614 MiB tại thời điểm kiểm tra. Chưa cài Blender, chưa chạy code/test/render.
- Đã viết `RESEARCH_vi.md` với kết luận, điểm mạnh/yếu, so sánh Mazat/VRoid/Charakuru/pi-H3 và đề xuất test head-only có cổng loại bỏ.
- Chờ Steven quyết định có duyệt chạy test thật hay chỉ giữ phương pháp QC.

## 2026-12-21 01:51 Asia/Saigon — tìm repo/bài X/Threads cùng chủ đề

- Steven yêu cầu tìm một loạt repo hoặc bài viết trên X/Threads về chủ đề agent dựng nhân vật Blender từ artwork/turnaround.
- Đã tìm Threads bằng nhiều cụm Anh/Trung/Nhật về Codex/Claude + Blender + character sheet/rigging; kết quả dùng được gồm @hsu_wenyen, @gongosam.ai, @buiduc5520 repost case @0xKense1 và một số bài Blender MCP chung.
- Đã tìm web/GitHub bằng cụm Anh/Trung/Nhật về Codex/Claude skill, Blender MCP, anime character, turnaround, reference-to-3D và X posts.
- Đã mở kiểm tra trực tiếp các repo Nerolithos/anime-character-modeling-skill, Somiona/OpenVibeModel, TimothyVang/blender-character-skill, CharlieDreemur/Anyone3D, Jee8825/3d-model-lab, code-frames/codeframes-anime-3d-character, codepawl/creator-generalist và raising-heart/character-studio; các repo phụ MAX-786, djeada, DiegoArias32, laxmimerit được kiểm tra qua kết quả tìm kiếm/trang tổng hợp.
- Hai kết quả tìm kiếm/mở trang chứa nội dung hướng dẫn agent bị hệ thống gắn cờ an toàn; không làm theo, không cài/chạy/tải thêm bất cứ thứ gì từ các kết quả đó, chỉ dùng thông tin mô tả độc lập từ các nguồn còn lại.
- Đã đối chiếu bài X của Hajime Tsui qua bản tổng hợp AI News Today on X, case @0xKense1 qua bản tổng hợp/Threads repost, Connta_FN qua AI3DHOT và hai bài Zenn về base body/hair và character modeling thực tế.
- Kết luận ghi vào `RELATED_REPOS_X_THREADS_vi.md`: chưa có repo chứng minh bấm nút ra nhân vật anime toàn thân đẹp/rig sạch; đường khả thi là donor/base hoặc image-to-3D thô + agent cleanup/rig + QC nhiều góc nhiều vòng. Thứ tự test đề xuất: Nerolithos donor workflow, OpenVibeModel vs Anime Character Studio head-only, code-frames trên VRoid hiện tại, Jee8825 nếu đi image-to-3D local + rebuild.
- Chưa cài, clone thêm hay chạy repo nào trong danh sách; chờ Steven chọn hướng test.

## 2026-12-21 01:53 Asia/Saigon — đọc sâu Nerolithos + OpenVibeModel

- Steven chọn đọc sâu hai repo đứng đầu danh sách.
- Đã tải bản sao tĩnh shallow vào `deep_read/nerolithos` (22 file, ~1,5 MB, HEAD b8d188a ngày 2026-12-13) và `deep_read/openvibemodel` (214 file, ~16 MB, HEAD 401b4e6 ngày 2026-12-20). Chỉ đọc tài liệu/script/ảnh; chưa cài skill, chưa chạy script/test/Blender.
- Nerolithos: đọc SKILL/workflow/portrait/fringe/verification, script blender_qa/glb_report/reference_review/make_fixture và xem ảnh character-study. Phát hiện không có model nhân vật trong repo, không có script tự dựng mặt/tóc/thân; giá trị chính là donor-first + QA GLB headless. Ảnh final toàn thân sạch nhưng không có cận mặt/biểu cảm/motion để chứng minh hero close-up.
- OpenVibeModel: kiểm kê 19 skill, ~10.831 dòng Markdown trong skills, ~15.044 dòng Python, tests/board/audit scripts; đọc Snow README/lessons, cấu trúc head-face/rig/review và xem concept/full/face/expressions. Phát hiện không có model nhân vật trong repo; Snow đẹp ở họ kemono nhưng làm bằng Astra 6.3 + nhiều vòng phản hồi người, repo tự nói chưa test một prompt tái tạo toàn bộ; vận hành gốc đòi Blender foreground/MCP nên lệch môi trường Harbor.
- Một kết quả tìm kiếm chứa nội dung hướng dẫn agent bị gắn cờ an toàn; không làm theo và không dùng nó làm nguồn cài đặt/thực thi.
- Đã viết `DEEP_READ_NEROLITHOS_OPENVIBEMODEL_vi.md`: kết luận dùng Nerolithos làm khung donor -> GLB -> QA, mượn OpenVibeModel net-head/net-body + review hai đường, giữ holdout 45° của Anime Character Studio; test head/hair only có cổng 7,5/10 trước khi dựng thân/outfit.
- Chờ Steven duyệt môi trường Blender/test thật.
