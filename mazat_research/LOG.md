# LOG — Nghiên cứu Mazat (maravillalabs/mazat)

## 2026-12-21 01:32 — Nghiên cứu repo theo yêu cầu Steven
- Đọc README GitHub, trang mazat.maravilla.fun và docs (start/edit/export/agents/license) bằng browser text.
- Kiểm tra RAM local trước khi clone: available ~160 MiB (Balloon hypervisor như đã biết), đĩa trống ~136 GB.
- Clone partial `--depth 1 --filter=blob:none --no-checkout` vào `repo/` để đếm cây file. Lệnh `git ls-tree -l` kích hoạt tải blob hàng loạt nên chạy lâu; đã dừng tiến trình sau ~67 giây, không checkout, không chạy code repo.
- Đếm từ danh sách cây file (12.386 file): `public/library/stock` 7.942, `pieces` 2.974, `cel` 591, `motion` 136 (135 file .bin + index), `items` 125 file `.vroidcustomitem`, `thumbnails` 125, `skin` 60, `rigs` 59, `templates` 36 (= 12 nhân vật × 3 ảnh), `hair` 29 texture màu, `models` 24 ảnh preview, `features` 18.
- Template: akane, ciel, dahlia, elio, lumi, mika, momo, nox, pip, ren, roan, zephyr. Physique preview: Female Slim/Curvy/Hourglass/Athletic, Male Slim/Athletic/Muscular/Heavyweight.
- Pieces theo tiền tố tên file (gồm cả file phụ zones): Tops ~309, Onepiece ~197, Shoes ~190, Bottoms ~172, tóc Tied/Sideburns/Hanege/Front/AllHair/Back/Ahoge tổng ~800 file. Đây là số file, không phải số món đồ dùng được.
- Không thấy file tên hanfu/kimono/sword/weapon trong cây file.
- Lỗi/giới hạn: mở trực tiếp 2 ảnh showcase .webp bằng browser text thất bại (không có text trích xuất) nên chưa tự chấm cận mặt từ ảnh gốc độ phân giải cao; đánh giá chất lượng dựa trên mô tả screenshot, docs và mốc VRoid hiện tại của Steven, ghi rõ là chưa đo thật.
- Chưa chạy editor, chưa export VRM mẫu, chưa kiểm tra blendshape/spring bone/triangle count của file export thật.
- Kết luận và rủi ro giấy phép ghi ở `RESEARCH_vi.md` cùng thư mục.
