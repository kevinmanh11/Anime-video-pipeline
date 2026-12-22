# LTX Studio một nút (molab)
1. Mở molab, tạo notebook mới, upload `ltx_studio.py`, mở file đó.
2. Chờ cell model in MODEL READY (lần đầu tải model + cài gói vài phút, chỉ một lần).
3. Upload ảnh đầu + ảnh cuối, sửa prompt/seed, bấm Render. Clip hiện ngay dưới nút, render sau chỉ mất giây GPU vì model giữ resident.
Preset đã đo: 1152x640/121 frame/24fps/8 step render 8,0 giây, peak 9,8GB (molab PRO 6000).
