# LOG — Cô gái cưỡi ngựa trên biển

- Video ID: 3b3831ce-5bcb-51e6-b51b-f4c6e8954463
- Yêu cầu gốc: "Tạo video cô gái cưỡi ngựa trên biển" (2026-12-26)

## Các bước đã làm
1. Tạo 3 sheet tham chiếu trong `references/`:
   - Cô gái: tóc nâu dài, váy trắng dài hai dây, chân trần (nhiều góc + biểu cảm).
   - Ngựa: lông nâu hạt dẻ, vệt trắng trên trán, bờm/đuôi đen, yên + dây cương da nâu.
   - Bối cảnh dọc 9:16: bãi biển hoàng hôn, sóng ngọc lam, cát ướt phản chiếu, dừa xa.
2. Kiểm tra trực quan cả 3 sheet: đạt, đồng nhất.
3. Render 1 clip duy nhất 10 giây, dọc 9:16, một cú tracking liên tục: camera chạy song song bên hông ngựa phi dọc mép sóng, rồi vòng cung sang góc 3/4 trước và đẩy gần vào mặt cô gái cười; tóc/váy/bờm/đuôi bay trong gió biển, vó ngựa bắn nước. Không thoại; tiếng sóng/vó ngựa/gió + nhạc piano/dây nhẹ.
4. QC: trích 5 frame (0,5 / 2,5 / 5 / 7,5 / 9,5 giây) ghép contact sheet trong `qc/`, xem full-size frame 5 giây. Kết quả: một cô gái, một ngựa xuyên suốt; mặt/váy/màu ngựa/vệt trắng trán khớp sheet; không nhân vật thừa, không chữ/watermark. Điểm yếu nhỏ: ở frame giữa, một tay cô gái bị khuất sau thân ngựa (tự nhiên theo góc máy), không phải lỗi hình thể.
5. Chép bản chốt sang `final/v01_co_gai_cuoi_ngua_tren_bien.mp4`.

## Thông số bản v01
- Độ phân giải: 720×1280 (dọc 9:16)
- FPS: 24
- Thời lượng: 10,0 giây
- Codec: H.264 + AAC, dung lượng ~18,4 MB
- Seed: công cụ render không trả seed (không có số để báo)
- Lỗi gặp phải: không có; render thành công ngay lần đầu.

## v02 — Đổi sang đàn ông (2026-12-26)
- Yêu cầu gửi lúc: 09:17:18 Asia/Saigon, 2026-12-26 (Steven: "Đổi sang đàn ông đi. Đo từ lúc gửi yêu cầu đến lúc có kết quả").
- Kế hoạch: giữ nguyên ngựa nâu vệt trắng trán, bãi biển hoàng hôn, cú tracking 10s dọc 9:16 của v01; chỉ thay cô gái bằng một người đàn ông. Tái dùng sheet ngựa + bối cảnh, tạo sheet nhân vật nam mới.
- Sheet đàn ông tạo xong, kiểm tra đạt: tóc nâu ngắn, áo linen trắng tay xắn, quần be xắn gấu, chân trần (references/media-generation-16-9-photorealistic-character-0-b2826f18-0252-45ac-9163-787ec4d437cd.webp). Bắt đầu render v02 lúc 09:17:40 Asia/Saigon, dùng v01 làm video tham chiếu cảnh/chuyển động + sheet đàn ông/ngựa/bãi biển.
- Render v02 xong, QC trích 5 frame (0,5/2,5/5/7,5/9,5s) trong `qc/v02/` + xem full-size frame 5s: một người đàn ông duy nhất (không còn cô gái), mặt/áo trắng/quần be khớp sheet nam; ngựa nâu vệt trắng trán, bãi biển hoàng hôn, tracking vòng cung vào cận mặt cười giữ nguyên như v01; không nhân vật thừa, không chữ/watermark. Lỗi: không có, đạt ngay lần render đầu.
- Thông số v02: 720×1280 (dọc 9:16), 24fps, 10,0s, H.264+AAC (âm thanh gốc v01 được giữ), ~18,6 MB. Seed: công cụ không trả seed. Thời gian render clip (09:17:40 → ~09:19:42) khoảng 2 phút 02 giây.
- Chép bản chốt sang `final/v02_dan_ong_cuoi_ngua_tren_bien.mp4`.
- Tổng thời gian từ lúc gửi yêu cầu (09:17:18) đến lúc file v02 chốt + QC xong (09:19:51): 2 phút 33 giây.

## v03 — Cả nam và nữ (2026-12-26)
- Yêu cầu gửi lúc: 09:26:50 Asia/Saigon, 2026-12-26 (Steven: "Taoj video có cả nam và nữ").
- Kế hoạch: giữ nguyên ngựa nâu vệt trắng trán, bãi biển hoàng hôn, cú tracking 10s dọc 9:16 của v01/v02; lần này cả cô gái (váy trắng, ngồi trước) và người đàn ông (áo linen trắng, ngồi sau, tay giữ dây cương) cùng cưỡi chung một con ngựa phi dọc mép sóng — chọn chung một ngựa để khung dọc 9:16 rõ cả hai khuôn mặt và tránh lỗi thừa chân ngựa. Tái dùng 4 sheet có sẵn (cô gái, đàn ông, ngựa, bối cảnh) + v02 làm video tham chiếu cảnh/chuyển động/âm thanh.
- Bắt đầu render v03 lúc 09:27 Asia/Saigon.
- Render v03 xong, QC trích 5 frame (0,5/2,5/5/7,5/9,5s) trong `qc/v03/` + xem full-size frame 5s: đúng 2 người (cô gái váy trắng ngồi trước, đàn ông áo linen trắng ngồi sau vòng tay giữ cương) trên đúng 1 ngựa nâu vệt trắng trán xuyên suốt; bãi biển hoàng hôn, vó bắn nước, tracking vòng cung vào cận hai khuôn mặt cười giữ nguyên như v01/v02; không nhân vật/ngựa thừa, không chữ/watermark. Điểm yếu nhỏ: ở 2 frame đầu người đàn ông bị cô gái che một phần (tự nhiên theo góc bên hông), từ giữa clip trở đi thấy rõ cả hai mặt. Lỗi: không có, đạt ngay lần render đầu.
- Thông số v03: 720×1280 (dọc 9:16), 24fps, 10,0s, H.264+AAC (âm thanh gốc được giữ, original_audio_restored), ~19,4 MB. Seed: công cụ không trả seed.
- Chép bản chốt sang `final/v03_nam_va_nu_cuoi_ngua_tren_bien.mp4` (v01, v02 vẫn giữ để rollback).
