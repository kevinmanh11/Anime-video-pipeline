# Mục lục asset bổ sung 28–33 (sinh tối 25/12/2026, gom sáng 26/12)

Tiếp nối mục lục 01–27 ở `~/workspace/proactivity/asset_index_2026-12-25/INDEX_vi.md`.
Sau khi bản 27 tấm được gửi lúc 20:25, Steven sinh thêm **6 sheet** (21:14–22:13 giờ VN).
File gốc tên hash trong `~/workspace/imagine_media/` giữ nguyên; bản sao đổi tên ở `renamed/` cạnh file này.
QC dưới đây là xem full-size từng tấm sáng 26/12, chấm khắt khe theo thói quen của Steven.

## Bảng map 28–33

| # | Loại | Kích thước | QC full-size |
|---|---|---|---|
| 28 | Cổ trần 15 (võ tướng / nữ trẻ / bé gái × 5 góc) | 1600×1600 | Đủ 15 nhưng **yếu nhất đợt này**: mép trên/dưới không phẳng như prompt, cổ võ tướng dính mảng hàm + loe vai rất rộng, cổ nữ quá dài/mảnh và cột 30° ngắn hơn hẳn các cột còn lại, hàng bé gái gần như chỉ là cục cằm, cổ gần như không có. Cắt dùng được phải mask/crop tay từng mảnh, không plug-and-play. **Chưa có cổ Lâm Phong/kiếm khách (nam trẻ) và bà lão.** |
| 29 | Nam — miệng nghiêng 90° × 10 | 2240×1120 | Đủ 10 đúng thứ tự đóng/AH/EH/EE/OH/OO/cười/giận/hét/M-B. Lỗi: vẫn vẽ tai dù prompt cấm, mày đổi ở ô giận (không còn "chỉ miệng đổi"), răng EE thành khối trắng nhô ra. Đầu/hàm khá đều, dùng được. |
| 30 | Nữ — miệng nghiêng 90° × 10 | 2240×1120 | Đủ 10 đúng thứ tự, không tai. Lỗi: trán phồng to, hàm rất nhỏ so với đầu Bạch Vân, AH và EH đều há rộng gần giống nhau, mày đổi ở ô giận/hét, nét mềm hơn cast chính. Dùng được cho thoại nghiêng nhưng phải kiểm khi gắn tóc/mặt thật. |
| 31 | Nam — tay puppet 8 mảnh (tay áo xám + 3 tay, trước/sau) | 1600×1600 | Đủ 8, ngón tay ổn, tay nắm chuôi có lỗ trống đúng ý. Lỗi: tay áo trước/sau gần như cùng một ống hẹp, khuỷu gần như không gập, bàn tay to so với bề ngang tay áo. Đổi màu xám được như ý đồ. |
| 32 | Nữ — tay puppet 8 mảnh | 1600×1600 | Đủ 8 nhưng **tay ngắn/chibi**: nắm đấm tròn như cục, ô nắm đấm sau (hàng dưới, cột 3) gần như không có ngón, tay mở ngắn so với tay áo dài. Đây là tay nữ dùng chung, chưa phải tay riêng của Bạch Vân, và **chân Bạch Vân vẫn chưa có**. |
| 33 | Nam — áo trên nhìn sau lưng | 2080×1008 | Sạch, đối xứng, không đường may giữa, thắt lưng nút sau đúng prompt. Lỗi: vai tròn/phồng, thân áo bè ngang và ngắn (tỉ lệ hơi squat), không có ranh giới lỗ tay nên khi gắn tay 31 sẽ phải tự canh điểm nối vai. |

## Ma trận đủ/thiếu cập nhật (01–33)

- **Lâm Phong:** đầu ✓, trang phục △ (thiếu 1 món), chi ✓, miệng nam 13 △ + nghiêng 29 ✓, tay 31 ✓ (dùng chung nam), áo sau 33 ✓, **cổ nam trẻ chưa có**.
- **Bạch Vân:** đầu ✓, trang phục ✓ (thừa bản trùng 06), váy ✓, thân chính diện 23 ✓, miệng nữ 15 △ + nghiêng 30 ✓, tay nữ 32 △ (chibi, dùng chung), cổ nữ trong 28 △, **chân vẫn chưa có**.
- **Võ tướng:** đầu ✓, trang phục ✓, chi ✓ (thừa bản 22), cổ trong 28 △, miệng/mắt riêng chưa có.
- **Kiếm khách navy:** đầu ✓, trang phục ✓, chi ✓, **cổ và miệng/mắt riêng chưa có**.
- **Bà lão:** đầu ✓, thân áo ✓, **váy/quần, chi, cổ, miệng/mắt chưa có**.
- **Bé gái:** đầu ✓, thân áo ✓, cổ trong 28 △ (gần như cục cằm), **váy, chi, miệng/mắt chưa có**.
- **Nền:** 4 panorama 16–19 như cũ.

## Nhận xét thẳng

1. Đợt 28–33 lấp đúng 3 lỗ thật: miệng nghiêng 90° nam/nữ, tay tách mảnh đổi màu được, áo sau lưng. Cổ 28 là tấm yếu nhất — nếu rig cần cổ sạch thì nên sinh lại riêng hàng nam trẻ + bà lão với mép cắt phẳng, thay vì cố cứu cả sheet.
2. Tay nữ 32 và cổ bé gái trong 28 cùng một bệnh: tỉ lệ chibi/ngắn hơn cast chính. Sinh tiếp phần thiếu (chân Bạch Vân, váy/chi bà lão + bé gái) mà không khóa tỉ lệ theo hình đứng thẳng như chuẩn Steven đã chốt thì sẽ càng lệch scale.
3. Hai cặp trùng cũ 04/06 và 20/22 vẫn chưa chọn bản giữ; mục lục này không tự xóa bản nào.
