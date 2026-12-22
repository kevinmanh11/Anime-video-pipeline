# LOG — nghiên cứu kimodo-qwen-adapter

## 2026-12-21 01:42 (Asia/Saigon)

- Steven gửi link https://github.com/ubaada/kimodo-qwen-adapter ngay sau
  nghiên cứu UniMate, hiểu là nghiên cứu tiếp và so sánh.
- Đọc README repo + HF adapter + model card nvidia/Kimodo-SOMA-RP-v1.2.
- Clone shallow repo vào `repo/` (commit 9d78389, 2026-12-19), đọc code
  `kimodo_glb.py`: preset xương VRM `j_bip_*` có sẵn, map 22 khớp lõi,
  root scale theo chiều cao hông, chỉ đọc skin đầu tiên, gọi model với
  `post_processing=False`, CLI không expose constraint của Kimodo.
- Đối chiếu rig hanfu: 4 skin đều đủ 148 khớp nên skin đầu tiên dùng được.
- Kết luận ở RESEARCH_vi.md: test Kimodo trước UniMate cho nhân vật người;
  chưa cài/chưa chạy thử, chờ Steven duyệt test molab.
- Không gặp lỗi kỹ thuật trong lúc nghiên cứu.
