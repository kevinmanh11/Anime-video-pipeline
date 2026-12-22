# LOG — Nghiên cứu repo FreeVideo

## 2026-12-19 18:40–18:45 (Asia/Saigon)

1. Steven yêu cầu "Nghiên cứu free video repo", sau đó làm rõ repo tên là **freevideo**. Lượt đầu bị Steven ngắt khi đang tra bộ nhớ/project; chưa có tác vụ nền nào chạy, chuyển sang nghiên cứu đúng repo.
2. Tra bộ nhớ: không có ghi chép nào về FreeVideo; bối cảnh liên quan là AniSora V3.2 FP8 trên molab RTX PRO 6000 (chuẩn 30 giây/clip 5 giây 832×480, balanced40 960×544 = 40 giây) và quy trình 4 ảnh khóa đầu–cuối.
3. Tìm web: xác định repo là `FlashML-org/FreeVideo` — engine chạy MiniMax H3 local từ 8 GB VRAM, bản mới nhất v0.7.1 ngày 2026-12-19.
4. Đọc trực tiếp README repo, hướng dẫn Linux, bảng thời gian cộng đồng và giấy phép MiniMax H3 Community License trên Hugging Face.
5. Đối chiếu thêm thông số MiniMax H3 (4–15 giây, 24 fps, audio stereo 32 kHz, FL2VA khóa đầu–cuối, Ref2VA tối đa 9 ảnh/3 video/3 audio tham chiếu), mức chất lượng Light/Medium/High/Max, dung lượng model ~49–53 GB và một lần cài thật trên GPU thuê (kế hoạch đĩa ~71 GB).
6. Lỗi/giới hạn gặp phải:
   - Link "AI agents" trong README trỏ tới `docs/AGENTS.md` trả 404 khi đọc qua trình duyệt; dùng nguồn phụ về MCP/CLI agent thay thế, ghi rõ chưa kiểm chứng cờ CLI đầy đủ.
   - Nhiều bài review cũ (trước v0.7.0) mô tả FreeVideo là ComfyUI plugin; từ v0.7.0 repo đã standalone, không còn custom node — đã loại thông tin cũ khỏi kết luận.
   - Chưa có số đo FreeVideo trực tiếp trên RTX PRO 6000; ước lượng tốc độ dựa trên RTX 5090/5080/PRO 5000 trong bảng cộng đồng, ghi rõ là ước lượng.
7. Kết quả: viết `RESEARCH_vi.md` cùng thư mục. Kết luận: đáng test A/B cho shot khó cần consistency + âm thanh, không thay AniSora về tốc độ. Chưa cài, chưa render, chờ Steven chọn.
