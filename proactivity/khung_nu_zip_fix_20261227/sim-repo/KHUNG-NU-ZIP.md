# Khung nữ zip không váy (nu_zip)

Cách dùng: nhân vật nữ đặt `quanDai: {bat:1, aoDai:0.38, hongVao:0.65}` trong tham-so.json,
`ghepAnh.an.vat=1`, `ghepAnh.hongQuan=1`, `ghepAnh.hongRong=1.02`, bỏ `vayAnh`/`ngoiAnh` khỏi rig.json,
thêm chiAnh dui/cang/ungNgang/ungThang (mượn khung nam, đã nhuộm đen).

Sửa code trong v3/lib/nhan-vat-code.mjs (3 chỗ, đều chỉ kích hoạt khi quanDai.bat>=0.5 ở nữ):
1. NG nữ zip: robeLen 15, tayRong/hoaVan/daiLua/tocDai/lacVay tắt, vatBay 0.15.
2. long (váy dài) tắt khi quanDai; skirt rỗng; đai code tắt.
3. Clip chân đứng nghỉ: nữ quanDai dùng yc -4 như nam thay vì +24 (hết hở hông).

Kiểm chứng 2026-12-27: nu_zip, nu_hd, nu_hd2, nu_bv, nam_lp đều tự kiểm 54 dáng 0 lỗi.
Bạch Vân/Lâm Phong không đổi (quanDai tắt).
Còn yếu: tay áo vẫn rộng dần ở cổ tay, giày là ủng đen ngắn chưa phải cao gót công sở, áo đọc hơi thể thao.

## Cách giải nén đúng (bản đóng gói lại 2026-12-27)
Giải nén thẳng vào thư mục gốc repo (thư mục chứa `v3/`), chọn ghi đè.
Zip bản này để `v3/` ở ngay gốc zip nên file rơi đúng chỗ; bản zip trước lồng thêm
một tầng `khung-nu-zip/` nên giải nén vào gốc repo sẽ thành `khung-nu-zip/v3/...`
và tool không thấy nhân vật mới.

Cảnh báo ghi đè: gói này thay `v3/lib/nhan-vat-code.mjs` bằng bản đã sửa 3 chỗ
(chỉ kích hoạt khi nữ bật quanDai), dựa trên repo commit 7e9e892 sáng 27/12.
Nếu file đó trên máy đã sửa tiếp sau mốc này, so sánh trước khi ghi đè để không mất sửa mới.
