# ThreadFit — LOG test cổng kiểm chứng

Ngày: 2026-12-21 (Asia/Saigon). Steven nói "Thử đi" sau nghiên cứu ThreadFit + tải Little Black Dress GLB CC0.

## Mục tiêu / cổng đậu-rớt
1. Tải repo https://github.com/ycwdjb599-hub/ThreadFit (code MIT; asset mẫu AC03 chỉ học local, cấm thương mại/phát hành lại — không gửi/đóng gói asset AC03).
2. Inspect script trước khi chạy (code ngoài): `examples/ac03/replay.cjs`, `study.cjs` + dependency.
3. Chạy `node examples/ac03/replay.cjs` — phải `PASS 1500 ticks`.
4. Chạy `node examples/ac03/study.cjs` — đo dịch chuyển từng lớp dưới gió ngang 5 m/s, kiểm xuyên lớp (intersection).
5. Đánh giá gắn Little Black Dress GLB (`~/workspace/your_files/little-black-dress.glb`, 937900 byte, 19674 tris, 1 mesh tĩnh, không rig) vào ThreadFit.
6. Nếu panel cape/váy nhỏ tự dựng chạy được bằng đường chính thức trên Linux trong thời gian hợp lý thì test; không thì dừng ở bằng chứng chặn cụ thể.
- Rớt cổng nếu: xuyên lớp, hoặc solver phụ > ~4 ms/frame (theo đề xuất trước).

## Môi trường lúc bắt đầu (03:07 UTC / 10:07 +07)
- Node v24.22.1, Python 3.12.3, git 2.43.0, đĩa trống 135G.
- RAM: total 7.8Gi, used 7.7Gi, free 151Mi, **available chỉ 157Mi**, swap used 330Mi/1.0Gi. Balloon giữ phần lớn RAM.
- Thư mục `~/workspace/threadfit_research/` tồn tại, trống.
- Rủi ro chính: OOM khi clone/giải nén/chạy WASM với data ~173-179MB. Chạy từng bước, timeout rõ, theo dõi RAM, không ép nếu nguy cơ OOM.

## Các bước

### Bước 1 — Clone shallow
- Lệnh dự kiến: `git clone --depth 1 https://github.com/ycwdjb599-hub/ThreadFit.git repo` trong thư mục project.
- Lỗi phụ: `/usr/bin/time` không tồn tại trên máy (exit 127) → bỏ, đo thời gian bằng `date +%s`, RAM bằng `free -h` trước/sau. Không ảnh hưởng clone (chưa chạy).
- Clone bắt đầu ~03:08 UTC, timeout 600s, chạy nền sau 120s (mạng/tải ~179MB chậm). RAM available lúc đó ~152Mi.
- Sau >4 phút clone chưa xong: thư mục repo dở dang ~140M, file pack tạm 146.423.807 byte, RAM available 211Mi, swap used 439Mi/1.0Gi. Chưa checkout hoàn chỉnh, chưa inspect/chạy script nào.
- **DỪNG KHẨN — cờ rủi ro thực thi:** hệ thống gắn cờ execution-risk lên kết quả exec liên quan nội dung repo đang tải và yêu cầu không chạy/clone/checkout/test nội dung đó, không chạy git bên trong, cho tới khi người dùng xác nhận rõ bằng lời thường. Đã kill tiến trình clone ngay (SIGTERM). Clone dở dang để nguyên tại `repo/` để tránh thao tác thêm; không dùng, không chạy bất cứ thứ gì trong đó.
- Hệ quả: cổng test (replay PASS 1500 ticks, study gió 5 m/s, xuyên lớp, ms/frame, panel tự dựng) **CHƯA thực hiện được**, không có số đo solver trên máy này. Cần Steven xác nhận rõ có cho phép tiếp tục tải và chạy code ThreadFit hay không; nếu đồng ý, nên xóa clone dở, clone sạch lại, inspect script bằng đọc text thuần trước, rồi chạy từng bước có timeout/RAM guard như kế hoạch.
- Phần đánh giá lý thuyết gắn váy GLB (từ nghiên cứu trước, chưa kiểm chứng bằng chạy thật): GLB tĩnh 1 mesh không rig, không panel/pin/mapping/capsule; ThreadFit không có importer VRM/glTF/Three.js sẵn, quần áo mới phải tự dựng panel lưới H×W + pin + mapping control→display + capsule, native thiên Windows x64/Unity/Python, WASM là demo. Nên gắn váy là việc dựng panel/mapping thủ công, không phải nạp thẳng.
