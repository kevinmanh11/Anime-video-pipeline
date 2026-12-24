# LTX 60 giây 36 cảnh trên Kaggle T4
1. Tạo notebook Kaggle, bật GPU T4 x2, internet on.
2. Upload zip này, giải nén, cd vào thư mục.
3. pip install diffusers==0.35.2 transformers==4.57.3 accelerate imageio imageio-ffmpeg sentencepiece
4. python render_36scenes.py — resume-safe, cảnh xong không render lại.
5. Tải thư mục out/ về. Mỗi cảnh 121 frame 24fps 1152x640, tăng tốc 3x hậu kỳ, 36 cảnh = 60 giây.
Lưu ý: tốc độ T4 chưa đo, cảnh đầu là số đo thật. Peak molab 9,8GB khi xả encoder; script này giữ encoder nên peak cao hơn, T4 16GB có thể sát trần.
