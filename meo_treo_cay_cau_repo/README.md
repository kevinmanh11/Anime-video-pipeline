# Mèo trèo cây cau

Chuỗi ảnh và video mèo cam trèo cây cau, giữ nguyên nền cây cau, camera cố định.

## Video chính

`workspace/cat_areca_120fps/meo_treo_cay_cau_60fps_chan_tu_nhien.mp4`
— bản cuối: 720×1280, 60fps, 10 giây, 600 khung hình. Chân trước vươn–bám–kéo,
chân sau đạp đẩy ngược pha, đuôi quẫy giữ thăng bằng, có nhòe chuyển động nhẹ
như quay thật, không nhấp nháy.

## Các bản video khác

- `meo_treo_cay_cau_120fps.mp4` — bản đầu, 120fps, một tư thế.
- `meo_treo_cay_cau_60fps_nhieu_tu_the.mp4` — 60fps, nhiều tư thế.
- `meo_treo_cay_cau_60fps_anime_muot.mp4` — 60fps, vòng 12 khung anime.
- `meo_treo_cay_cau_60fps_muot_khong_nhap_nhay.mp4` — 60fps, hết nhấp nháy,
  biên độ chân còn nhẹ.

## Cấu trúc

- `workspace/imagine_media/` — ảnh gốc: chuỗi 4 ảnh mèo trèo cau, ảnh nền
  cây cau đã bỏ mèo, sprite mèo nền xanh, sprite sheet các tư thế.
- `workspace/cat_areca_120fps/` — video, ảnh preview và script dựng video.

## Chạy lại script

Cần Python 3 với `Pillow`, `numpy`, `scipy` và `ffmpeg`. Chạy từ thư mục gốc
của repo (thư mục chứa file README này):

```bash
python3 workspace/cat_areca_120fps/make_video_real60.py
```

Các script còn lại tương ứng với từng bản video ở trên:
`make_video.py` (120fps), `make_video_60fps.py` (nhiều tư thế),
`make_video_anime60.py` (anime), `make_video_smooth60.py` (không nhấp nháy).
