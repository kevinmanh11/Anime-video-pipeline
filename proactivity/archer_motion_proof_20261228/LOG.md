# LOG — Archer motion proof (2026-12-28)
- Nguồn: PNG_Sequences trong zip Chibi Archer đã tải 02:11, 8 animation 30fps.
- Lỗi vòng 1: filter color source vô hạn, ffmpeg encode không dừng (part_idle phình 6,6MB), đã kill sau ~2,5 phút. Sửa: pad trực tiếp lên frame, preset ultrafast.
- v01: idle/walk x3/run x3/jump/shoot/crouch_shoot/hurt/death, nguồn 30fps nhân đôi frame thành 60fps CFR cho màn 60Hz, 720x1280, 706 frame, 11,77s, 5,8MB, dựng 6,1s (bản nền sáng cuối dựng lại, xem VERSIONS). Seed: không áp dụng (ghép frame có sẵn, không sinh AI).
- Lỗi vòng 2: pad giữ alpha trong suốt nên khi sang yuv420p thành hộp đen; sửa overlay lên nền kem shortest=1, QC strip sáng.
