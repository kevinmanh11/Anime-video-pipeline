# LOG - Nghiên cứu tạo video từ ảnh không cần GPU
- 2026-12-23 11:42 Steven yêu cầu nghiên cứu tạo video từ ảnh không cần GPU.
- Bối cảnh chốt trước: 1 giờ phim/ngày, tối thiểu 20 phút hành động, 18fps, không molab, free + ~100k/tháng, pi-H3 giữ cận mặt/cao trào.
- Máy đo local Muse: 4 CPU, RAM 7.8GiB (available thấp ~0.24GiB lúc bắt đầu), ffmpeg 9.1, không cv2, có numpy+PIL. Đây là máy yếu, số đo là cận dưới tốc độ.
- Ảnh test: proactivity/maple_keyframe/maple_key.png 1344x768 + key2/key3 cùng bộ.
- v01 parallax+warp+lá: 1152x640 18fps 5s, render 4.69s (0.94s/s), seed lá 42. QC: nét nguyên gốc, nhân vật tĩnh, lá ellipse giả.
- v02 minterpolate mci 3 key: 1.06s 19 frame, 4.47s (4.2s/s). QC TRƯỢT: khung giữa bóng ma khi pose nhảy xa (frames/v02_strip.png).
- v03 snap pose+shake: 1.5s 27 frame, 0.48s (0.32s/s). QC: nét mọi khung.
- Kết luận + kiến trúc ghi RESEARCH_vi.md. Chưa test Rigby2D/TextRig/RIFE/EbSynth thật, chờ Steven chốt cổng test.
