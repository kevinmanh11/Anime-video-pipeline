# Credit GPUtw hết hạn hôm nay 01/01/2027 — đốt hay bỏ

Cập nhật sáng 01/01/2027 từ kế hoạch 21/12/2026 (`~/workspace/proactivity/GPUTW_120_PHUT_KE_HOACH_vi.md`).

## Sự thật đã có

- Credit nhận 21/12 theo ảnh chụp của Steven: **NT$132 = 120 phút RTX PRO 6000 96GB** + **NT$65 = 180 phút DGX Spark 128GB**, tổng NT$197, **hết hạn 01/01/2027**. Số dư tiền thật NT$0, không phải nạp tiền.
- Chưa có ghi nhận đã dùng phút nào. Chưa rõ giờ cắt trong ngày 01/01 (0h hay cuối ngày, giờ Đài Loan hay UTC) — phải mở tài khoản kiểm tra mới biết còn dùng được không.
- Steven từng chốt 21/12: 120 phút là ít, đang có molab, giữ dự phòng, không chuẩn bị gói setup. Hôm nay là ngày cuối của vai dự phòng đó.

## Đánh giá khắt khe

- Giá trị thật chỉ khoảng NT$197. Bỏ hết hạn không mất tiền mặt, và đường sản lượng chính hiện tại là sprite sheet vẽ trên guide mocap — không phụ thuộc credit này.
- Setup pi-H3 lần đầu trên GPUtw chưa từng chạy: tải model ~36,5GB, CUDA template, tốc độ `/vault` đều chưa đo. Kịch bản xấu setup ăn 45–60 phút thì phần còn lại không đáng công ngồi canh.
- DGX Spark 180 phút dùng ARM, stack pi-H3 chưa chứng minh chạy được — không đốt thời gian debug ARM trong ngày hết hạn.
- Nếu đốt, chỉ đáng đốt vào đúng vai video generator còn giữ: **hero / va chạm hai người / camera động**, không đốt vào thoại cận mặt (lớp mặt Bạch Vân đã đủ) hay sản lượng thường (sprite gánh).

## Nếu đốt: thứ tự bắt buộc

1. **Kiểm tra số dư trước (2 phút, không cháy credit):** còn NT$197 không, giờ hết hạn ghi trong tài khoản là mấy giờ.
2. **Chuẩn bị offline trước khi launch:** script setup một lệnh + hàng đợi clip hero từ ảnh khóa đã có + prompt/seed/tên `vNN_mota`; Steven chốt ảnh khóa rồi mới launch (luật chờ chốt render).
3. **Launch máy RTX PRO 6000 nhãn + fast vault**, model và output để trong `/vault`, đặt auto-stop ngay khi RUNNING.
4. **Ngưỡng hủy cứng:** 15 phút chưa tải xong model hoặc 30 phút chưa ra clip đầu tiên thì stop, bỏ phần còn lại — không cố gỡ lỗi bằng credit sắp hết hạn.
5. Clip đầu kiểm full-size đạt mới thả hàng đợi; chỉ retake đoạn lỗi. Số đo molab cùng card: preset 1152×640/4 bước/18fps khoảng 17,5 giây/clip 6,72 giây (trần lý thuyết), nút thắt thật là QC/retake — mục tiêu thực tế 20–40 clip hero dùng được, không hứa hàng trăm clip.

## Nếu bỏ

Không làm gì cả. Credit hết hạn trong hôm nay, không phát sinh phí, không ảnh hưởng pipeline sprite/molab. Đây là lựa chọn hợp lệ nếu hôm nay ưu tiên vẽ động tác tiếp (đâm thẳng/đỡ kiếm guide đã sẵn chưa vẽ).
