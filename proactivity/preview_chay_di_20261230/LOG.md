# LOG preview chay/di 2026-12-30
- Muc dich: Steven chua kiem mx (chay x1-8 nam/nu) va md (n1-8, d1-8 nam/nu); dung clip luoi 3x2 de cham chuyen dong trong 6 giay thay vi mo 48 tranh.
- Nguon: ~/workspace/ve65_20261230/mx-webp, md-webp, moi tranh 1764x1764 nen xanh.
- Dung: Python PIL ghep 6 o 640x540, nhan ten bo + so khung, moi tranh giu 5 frame o 60fps CFR (12 tranh/giay), 360 frame, 9 vong lap; ffmpeg libx264 CRF18 pipe raw, khong ghi PNG trung gian.
- Ket qua: clips/v01_xem_thu_chay_di_1920x1080_60fps.mp4, 1920x1080, 60fps, 360 frame, 6.0s, 4.74MB, dung 21.0s, khong seed (ghep tranh co san, khong sinh anh moi).
- Kiem: ffprobe dung thong so; trich frame giay 2 xem that, 6 nhan ro, nhan vat sang ro; contact sheet 48 khung da soi.
- Diem yeu nhat (khach quan): than tren/tay kiem pixel-identical nen dung yen tuyet doi, chi chan/vay doi, chay tai cho lo nua nguoi dong bang; vay nu bo x phinh to che chan nhieu khung. Day la loi cau truc cua bo tranh, khong phai loi dung clip.
