# Cổng test pi-H3 16GB + Vast.ai 30 giờ/tháng
Ngày soạn: 2026-12-23. Chưa thuê GPU, chưa render. Chờ Steven chốt.

## Phán quyết ngắn
Đừng thuê 30 giờ trước. Stack ~15,21GB mới ghép trên giấy, chưa chứng minh
khóa ảnh đầu-cuối/mặt anime/hanfu. Test chất lượng + peak VRAM trước trên
molab (0 đồng), đậu mới thuê Vast đúng 1 giờ để đo tốc độ card thật.

## Số đã đo / đã tính (retake +30%, 30 ngày)
- Preset nhanh 1152×640: 2,60 giây máy/giây phim → hiệu dụng 3,38.
  30 giờ GPU (tốc độ ngang mốc molab/5090) = 8,88 giờ phim/tháng = 17,8 phút/ngày.
  1 giờ phim/ngày cần 101,4 giờ GPU/tháng.
- Preset đẹp 1344×768: 30 giây/clip 5,875 giây → hiệu dụng 6,64.
  30 giờ GPU = 4,52 giờ phim/tháng = 9,0 phút/ngày.
  1 giờ phim/ngày cần 199,1 giờ GPU/tháng.
- Vậy 30 giờ/tháng gần đủ 10 phút/ngày preset đẹp (cần ~33,2 giờ),
  nhưng chỉ ~15% nhu cầu 1 giờ/ngày preset đẹp. Card chậm hơn mốc trên
  thì sản lượng giảm tỉ lệ thuận.

## Ngưỡng hòa vốn so RTX 5090 (giá snapshot Vast 22/12, chưa gồm bandwidth)
Mốc: 5090 ~0,64 USD/giờ, 30 giây/clip đẹp. Card rẻ chỉ thắng nếu
render clip đẹp 1344×768/5,875 giây nhanh hơn ngưỡng:
- RTX 4060 Ti 16GB (~0,11 USD/giờ, ~87k/30 giờ): < 174,5 giây/clip
- RTX 3090 24GB (~0,20 USD/giờ, ~166k/30 giờ): < 96,0 giây/clip
- RTX 4090 24GB (~0,47 USD/giờ, ~355k/30 giờ): < 40,9 giây/clip
Chậm hơn ngưỡng = rẻ theo giờ thuê nhưng đắt theo phút phim.

## Cổng test 2 bước
### Bước 1 — molab, 0 đồng: chứng minh stack 15,21GB giữ chất lượng
Stack: OrbitQuant W4A8 4 bước đã merge pi-H3 1.5 (11,4GB) +
Qwen3-VL-4B INT4/ClipProj (~2,84GB) + video VAE encoder (0,36GB) +
audio VAE (~0,61GB).
- Cùng 1 keyframe khóa đầu-cuối, cùng seed, 1344×768, 4 bước,
  chạy A/B với bản INT8 hiện tại (~8,3/10).
- Giới hạn bộ nhớ tiến trình ~16GB để ép điều kiện card 16GB
  (molab 96GB không tự chứng minh vừa 16GB nếu không ép).
- Đậu khi: peak VRAM ≤15,5GB, điểm yếu nhất trong 10 checkpoint
  (mặt, vũ khí, trang phục, hành động, nhịp, bối cảnh, hiệu ứng,
  lỗi lạ, khóa đầu-cuối, thông số) ≥8,2/10, không tụt >0,3 so INT8.
- Trượt chất lượng → dừng, không thuê Vast cho stack này;
  quay lại INT8 trên card 24GB+.

### Bước 2 — Vast đúng 1 giờ: chỉ đo tốc độ + chi phí thật
- Chỉ thuê sau khi Bước 1 đậu. Ưu tiên 4060 Ti 16GB nếu mục tiêu
  ngân sách ~100k/tháng; 3090 nếu muốn biên VRAM/tốc độ.
- Đo: thời gian nạp model, render ấm 3 clip cùng thông số,
  peak VRAM, bandwidth tải model/clip, tổng tiền thật của 1 giờ.
- Destroy instance ngay sau test để storage không tiếp tục tính tiền.
- Đậu khi: dưới ngưỡng hòa vốn ở trên và tổng chi phí quy ra
  phút phim keeper (đã gồm retake) nằm trong ngân sách Steven chốt.

## Việc chưa chứng minh
- Ghép ClipProj INT4 với OrbitQuant chưa test tích hợp khóa ảnh/mặt/hanfu.
- OrbitQuant từng peak 9,2GiB trên 4060 Ti 16GB nhưng chỉ ở
  832×480 (41 giây) và 1024×576 (69,1 giây) cho clip 5,2 giây;
  chưa có số 1344×768.
- Giá Vast là snapshot 22/12, host thật có thể khác; chưa gồm bandwidth.
