# LOG — nghiên cứu UniMate

## 2026-12-21 01:40 (Asia/Saigon)

- Steven gửi link https://github.com/Friedrich-M/UniMate yêu cầu nghiên cứu.
- Đọc README repo (2.958 star, MIT, SIGGRAPH Asia 2026), README
  `data_process/rig_preprocess`, model card HF Linzhan/UniMate,
  arXiv:2609.05415, project page, requirements.txt.
- Kiểm tra thật rig của Steven bằng script parse GLB:
  `swordswoman_hanfu_rigged.glb` 148 skin joints (63 tóc, 16 spring váy/ngực,
  4 mắt, 30 ngón tay, lõi J_Bip 64; bỏ ngón/toe-end còn 22 khớp),
  kiếm là node `Sword_RHand`, không có animation clip.
- Kiểm tra máy local: không GPU, RAM khả dụng ~184MiB → không test local được.
- Kết luận ghi ở RESEARCH_vi.md: đáng test làm máy đẻ motion bank lớp cảnh xa
  VRoid, không thay pi-H3; rủi ro chính checkpoint CC BY-NC 4.0, không contact
  model, giới hạn 70 khớp. Chưa cài/chưa chạy thử, chờ Steven duyệt test molab.
- Không gặp lỗi kỹ thuật trong lúc nghiên cứu.
