# Kế hoạch dùng 120 phút GPUtw RTX PRO 6000 — không đốt vào setup

Ngày lập: 2026-12-21. Nguồn điều kiện ưu đãi: bài đăng GPUtw đã kiểm tra trong chat (120 phút RTX PRO 6000 96GB, 1 lần/người, credit hạn 30 ngày sau khi nhận, chương trình tới 15/01 hoặc hết 150 suất; bài 15/12 còn 41 suất). Nguồn vận hành: tài liệu chính thức GPUtw (https://gputw.ai/en/docs/docs/ports), đọc 2026-12-21.

## Nguyên tắc số 1

**Nhận credit ngay để giữ suất, nhưng chưa bấm Deploy/launch instance.** Credit chỉ cháy khi instance RUNNING; nhận sớm không tốn phút nào, còn launch khi chưa chuẩn bị script + ảnh khóa + prompt là đốt phút miễn phí vào tải model và sửa lỗi. Hạn dùng là 30 ngày kể từ ngày nhận nên không cần dùng ngay hôm nay.

## Giá trị thật của 120 phút (preset 1152×640, steps 4, 18fps, 17,47 giây render/clip 6,72 giây)

| Setup + tải model | Phút render còn lại | Clip tối đa lý thuyết | Phút video tối đa |
|---|---:|---:|---:|
| 0 phút | 120 | ~412 | ~46,2 |
| 30 phút | 90 | ~309 | ~34,6 |
| 45 phút | 75 | ~258 | ~28,8 |
| 60 phút | 60 | ~206 | ~23,1 |

Đây là trần lý thuyết chưa trừ nạp model, QC và retake. Mục tiêu thực tế: setup ≤30 phút, ra khoảng 20–30 phút video dùng được sau retake. Setup vượt 45 phút là thất bại về kinh tế — dừng, sửa script offline, quay lại sau (credit còn hạn 30 ngày).

## Chuẩn bị TRƯỚC khi launch (không tốn phút nào)

1. Script setup một lệnh: cài môi trường CUDA 13+/PyTorch đúng bản pi-H3 NVFP4, tải bộ model ~36,5GB, kiểm tra checksum/dung lượng, in nvidia-smi + peak VRAM.
2. Hàng đợi render đóng gói sẵn: ảnh khóa đã duyệt + prompt + seed + tên clip vNN_mota, chạy tuần tự không cần người ngồi bấm từng clip.
3. Script tự sao lưu output sang `/vault` sau mỗi clip và tự tắt máy khi xong (GPUtw có auto-stop timer và lệnh gputw-shutdown trong instance).
4. Quyết trước ngưỡng hủy: 15 phút chưa tải xong model hoặc 30 phút chưa render được clip đầu tiên thì stop instance, không cố.

## Khi launch

- Chọn máy RTX PRO 6000 96GB có nhãn **+ fast vault** (cùng datacenter với vault, đọc/ghi `/vault` nhanh hơn nhiều lần theo tài liệu GPUtw).
- Template ComfyUI hoặc PyTorch/Jupyter đều có sẵn; chọn theo script đã chuẩn bị, kiểm tra CUDA version ngay phút đầu.
- **Model và output để trong `/vault`** — tài liệu GPUtw ghi rõ stop/delete xóa mọi thứ trong instance trừ `/vault`. Để model ngoài vault là lần sau tải lại 36,5GB và đốt tiếp credit.
- Đặt auto-stop timer ngay khi instance RUNNING, phòng quên tắt.
- Render clip test đầu tiên, kiểm tra full-size, rồi mới thả hàng đợi batch. Chỉ retake đoạn lỗi.

## Rủi ro chưa kiểm chứng

- Chưa ai trong dự án chạy pi-H3 trên GPUtw: tốc độ mạng tải 36,5GB, CUDA của template và tốc độ `/vault` đều chưa đo. Con số 17,47 giây/clip là đo trên molab cùng card.
- Giá niêm yết RTX PRO 6000 trên trang GPUtw có thể thay đổi theo máy; 120 phút là quy đổi theo mức giá trong bài ưu đãi, cần đối chiếu số credit thực nhận trong tài khoản.
