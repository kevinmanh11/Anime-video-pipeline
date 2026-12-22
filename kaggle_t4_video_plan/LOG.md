# LOG

## 2026-12-21 — Nghiên cứu phương án Kaggle 2×T4 nếu mất molab
- Steven hỏi giả định bị cắt molab hôm nay, chỉ dùng được Kaggle, cần phương án video tốt cho 2×T4.
- Đã tra cứu: quota/session Kaggle 2026, thông số T4 (không BF16/FP8), Wan2.2 TI2V-5B GGUF/Turbo, Wan2.2 A14B GGUF Q4 + LightX2V, AniSora V3.2 GGUF, HunyuanVideo 1.5 distilled, LTX-Video 2B distilled, báo cáo WanGP chạy trên Kaggle T4, giới hạn đĩa 20GB.
- Kết luận ghi trong RESEARCH_vi.md: lai 70% asset 2D/rig + 20% Wan2.2 TI2V-5B Turbo GGUF Q8 song song 2 card + 10% AniSora V3.2 GGUF Q4 hero; AI thuần ước 7,4 phút dùng được/ngày sau retake, không đạt 10 phút/ngày chất lượng cao.
- Chưa chạy test thật trên Kaggle; mọi tốc độ T4 là ước lượng, đã ghi cổng test 1 session với điều kiện đậu/trượt.
- Lỗi gặp phải: không có lỗi kỹ thuật; nguồn benchmark T4 trực tiếp cho đúng cấu hình GGUF rất ít nên phải suy từ benchmark RTX 5080/3060/4090 và báo cáo cộng đồng, đã ghi rõ mức không chắc chắn trong file nghiên cứu.

## 2026-12-21 19:41 — Câu hỏi mốc 30 giây/clip 5 giây trên T4
- Steven hỏi có model nào đạt khoảng 30 giây cho clip 5 giây không.
- Đã tra benchmark LTX-Video 2B distilled trên RTX 3060 (warm khoảng 30 giây/clip 832×480/121 frame), Wan2.2 TI2V-5B Turbo Q4 trên RTX 3060 (81,2 giây/49 frame cold), AnimateDiff Lightning trên RTX 4090, Self-Forcing/FastFrames realtime.
- Kết luận bổ sung vào RESEARCH_vi.md: không model nào đạt 30 giây/clip trên một T4 ở chuẩn chất lượng đã chốt; LTX 2B distilled chạy song song 2 card có thể chạm mốc đó về thông lượng hiệu dụng, ước lượng chưa đo; nâng LTX lên ứng viên bulk tốc độ trong cổng test.

## 2026-12-21 20:43 — Model nhỏ hơn, chất lượng duy trì?
- Steven hỏi có mô hình nhỏ hơn mà chất lượng vẫn duy trì không.
- Đã tra Motif-Video 2B, SANA-Video 2B, Wan2.1 1.3B, CogVideoX-2B, LTX-Video 2B và NAR-0.6B 4-step.
- Kết luận bổ sung vào RESEARCH_vi.md: benchmark tổng quát của model 2B mới gần model lớn, nhưng 50 step/VRAM mặc định khiến Motif/SANA không hợp T4; LTX 2B distilled vẫn là điểm cân bằng thực dụng, NAR-0.6B chỉ theo dõi; giữ chất lượng bằng thu hẹp miền cảnh và cascade, không phải phép màu tham số.
