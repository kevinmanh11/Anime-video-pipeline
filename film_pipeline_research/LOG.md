# LOG — Nghiên cứu repo pipeline dựng phim card nhỏ

## 2026-12-19 18:47 (Asia/Saigon)

1. Steven yêu cầu nghiên cứu các repo khác ngoài FreeVideo, đủ cả một pipeline dựng phim và đã có sản phẩm đo trên card nhỏ.
2. Tra bộ nhớ: bối cảnh AniSora V3.2 trên molab (chuẩn 30–40 giây/shot) và nghiên cứu FreeVideo cùng ngày; chưa có ghi chép repo pipeline nào.
3. Tìm web nhiều vòng: AI film studio open source, short-drama pipeline 8 GB, film pipeline đo thật, danh sách OpenSourceHiggsfield (138 project). Ứng viên nổi lên: OpenDrama, ai-film-pipeline, Kinoloom, Cinematic Studio, Vivijure, Aftertake, IV Studio, Qamba Studio, Director's Cut, Freefield, NodeTool.
4. Đọc trực tiếp README gốc của ai-film-pipeline (bảng Hardware and timings), Kinoloom (showcase + thời gian đo), Qamba Studio OSS (requirements). Đối chiếu OpenDrama/Vivijure/Aftertake qua bài phân tích và trang dự án.
5. Lọc theo hai tiêu chí đồng thời: đủ vòng kịch bản→dựng/export và có sản phẩm + số đo 8–16 GB. IV Studio/Qamba/Director's Cut/Freefield/NodeTool bị loại khỏi danh sách chính vì thiếu số đo card nhỏ hoặc thiếu vòng pipeline, ghi rõ lý do trong RESEARCH_vi.md.
6. Giới hạn: số đo của OpenDrama và Kinoloom là tác giả tự báo trên một máy; chưa cài/chưa chạy thử repo nào; chưa kiểm chứng khả năng cắm workflow AniSora vào OpenDrama.
7. Kết quả: `RESEARCH_vi.md` cùng thư mục. Chờ Steven chọn hướng: mượn phương pháp QC, thử OpenDrama trên molab, hay đo IV Studio.
