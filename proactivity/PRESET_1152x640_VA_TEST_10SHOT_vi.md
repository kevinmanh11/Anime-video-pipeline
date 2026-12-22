# Chốt preset 1152×640 và test quyết định tiếp theo
Ngày: 2026-12-21 (số đo thật đêm 2026-12-20/21)

## Số đo thật
- Maple 1152×640, steps 3, 121 frame, 18fps = 6,72 giây video, render 17,9 giây → **2,66 giây máy / 1 giây video**. Không đường nối, không trôi dọc. Yếu nhất: nhấp nháy lá phong/kiếm.
- Váy trắng 1152×640, steps 4, 121 frame, 18fps = 6,72 giây video, render 17,47 giây → **2,60:1**. Một người, không trôi dọc, váy không lóe cháy.
- Lưu ý khắt khe: hai clip khác cảnh/prompt nên **chưa phải A/B steps 3 vs 4**. Không kết luận được steps 4 rẻ hơn; chỉ kết luận được câu "steps 4 lâu hơn khoảng một phần ba" chưa có bằng chứng trong cặp số đo này.

## Quy đổi sản lượng (một lượt, chưa retake, chưa ảnh khóa/QC)
- 10 phút phim ở preset này: khoảng 89 shot × 17,5 giây ≈ **26 phút render**.
- 30 phút phim: khoảng **78 phút render**.
- Đích 2:1 cần 20 phút máy cho 10 phút phim; hiện còn cách khoảng **30%**.
- Nếu retake thêm 30% shot: tỉ lệ hiệu dụng thành khoảng **3,38:1**, 10 phút phim tốn khoảng 34 phút render. Retake là biến quyết định, không phải tốc độ render thô.

## Preset mặc định đề xuất khóa lại
1152×640 (chiều cao chia hết 32), steps 4, 18fps, 121 frame/shot, một ảnh khóa đầu, kiếm thép tối, hạn chế trắng phát sáng, chỉ retake đoạn lỗi.

## Test quyết định: 10 shot liên tục
Mục đích duy nhất: đo tỉ lệ shot dùng được ngay lần đầu, vì đó là số chưa biết và quyết định pipeline 10 phút/ngày.
- 10 shot nối tiếp một cảnh, khóa cuối shot trước làm khóa đầu shot sau theo đúng hướng Steven đã chốt.
- Ghi cho từng shot: giây render, dùng được ngay hay retake, lỗi nặng nhất (duplicate / reset cuối / nhấp nháy / kiếm lóe / trôi).
- Ước lượng phần render: 10 × 17,5 ≈ 175 giây. Ảnh khóa và QC tính riêng, không giấu vào số render.
- Đậu: ít nhất 8/10 shot dùng được ngay, không duplicate/reset nặng. Khi đó dựng batch 10 phút là hợp lý.
- Rớt: từ 3 shot phải retake trở lên. Khi đó sửa prompt/khóa/QC trước, chưa dựng batch, vì retake ăn hết lợi thế tốc độ.
