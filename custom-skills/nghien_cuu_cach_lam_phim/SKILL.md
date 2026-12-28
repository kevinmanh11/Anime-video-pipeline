---
name: nghien-cuu-cach-lam-phim
description: Nghiên cứu cách làm phim (kịch bản thoại, chọn shot, liên tục, blocking/diễn xuất) rồi áp dụng thành luật kiểm tra được vào tool đạo diễn 2D của Steven. Dùng khi Steven gửi video/repo/skill làm phim hoặc yêu cầu nâng chất lượng cảnh thoại/hài/hành động trong tool.
---

# Nghiên cứu cách làm phim, áp dụng vào tool của Steven

## Nguyên tắc gốc

1. Nghiên cứu để lấy **luật kiểm tra được bằng code**, không lấy cảm hứng chung chung.
   Mỗi nguyên tắc mượn về phải thành một trường dữ liệu, một cảnh báo lúc build,
   hoặc một số đo trên shot list. Không thành được thì ghi rõ là ý tưởng chưa chứng minh.
2. **Test trước, tốt rồi mới đóng thành skill** (Steven chốt 2026-12-21).
   Mọi luật mới chạy thử trên một cảnh có sẵn, báo điểm yếu nhất trước.
3. Phân biệt ba mức bằng chứng: đã đo thật trong tool / tuyên bố của tác giả skill /
   suy luận của Harbor. Skill đạo diễn trên GitHub phần lớn là checklist chưa đo.
4. Video anime có bản quyền (ví dụ Cheer Boys!! tập 1, Steven gửi 2026-12-28)
   chỉ là moodboard nhịp cảnh/biểu cảm/staging. Không cắt hình, không train,
   không sao chép thiết kế nhân vật.
5. Chuyển động nhân vật luôn lấy từ bộ motion UAL của Steven trước
   (skill `steven_motion_set`). Không xuất mp4 khi Steven chưa bảo.

## Nguồn đã đọc và phần mượn

- Leake et al. 2017, *Computational Video Editing for Dialogue-Driven Scenes*:
  idiom dựng phim thoại. Mượn: mở toàn cảnh định vị, người nói thấy mặt,
  cận dành cho câu cảm xúc, phản ứng người nghe.
- `wuwangzhang1216/DirectorSKILL` (MIT): beat map, blocking trước framing,
  shot list có coverage, continuity bible, mã lỗi QC.
- `chaoka-wooji/cinematic-storyboard-skill` (GPL-3.0 từ v2.2.0):
  chỉ mượn ý tưởng trường continuity (ai cầm đạo cụ, ai biết gì, setup/payoff)
  và validator lúc build. Không chép code GPL vào tool nếu chưa chốt giấy phép.
- `jtydhr88/screenwriting-skills` (MIT): thoại là hành động chơi được,
  beat là động từ, nói/không nói.
- `inhai-wiki/doodle-comedy-series` (MIT): một câu một shot,
  punchline phải có thay đổi nhìn thấy, ước lượng thời lượng từ độ dài câu.
- Hai skill đạo diễn hài 2D trong `Vicky8106/agentic-video-pipeline`
  (chưa rõ giấy phép, chỉ mượn ý tưởng): không lộ punchline hình ảnh
  trước từ khóa, nhịp anticipation -> impact -> reaction -> reset,
  từ điển diễn xuất người nghe.

## Áp vào tool hiện có

Tool đã mạnh phần camera, không làm trùng:
`v3/lib/sitcam.mjs` có wide/medium/close/two/ots/eye/dolly/cutaway,
`autoDirect` đã mở establishing, hai người mở đối thoại, qua vai,
phản ứng người nghe khi câu dài, ngân sách shot tối đa 5,5 giây.
`v3/lib/dao-dien.mjs` đã parse kịch bản, dựng cảnh, QA shot/mặt/vật cản.

Lớp còn thiếu là **trước camera**: kịch bản có chơi được không,
beat/reveal đúng nhịp không, liên tục đạo cụ/setup-payoff có vỡ không,
shot list dựng xong có phạm idiom không. Lớp đó nằm ở
`v3/lib/dao-dien-nghe.mjs`:

- `kiemKichBan(lines)`: thiếu action/động từ, câu quá dài,
  reveal lộ trước từ khóa, thiếu hold sau punchline,
  cảm xúc phẳng 4 câu, người nghe đứng im 3 câu.
- `goiYBeat(lines)`: giây ước lượng, mốc reveal đúng từ khóa,
  hold sau reveal tối thiểu 0,6 giây, diễn xuất người nghe xoay vòng,
  nhịp anticipation>impact>reaction>reset cho câu reveal.
- `chamShotList(shots)`: chấm shot list của `autoDirect`
  (truyền thẳng `list` hoặc `list.notes`): thiếu toàn cảnh mở,
  shot dài/ngắn, jump cut cùng người cùng cỡ, cận quá 65% thời lượng,
  lật trục qua vai, cảnh dài thiếu shot phản ứng.
- `kiemLienTuc(suKien)`: đạo cụ đổi tay không có hành động trao,
  payoff trước setup, setup chưa được trả.

Chạy test: `node v3/tools/kiem-dao-dien-nghe.mjs` (16 kiểm tra).

## Quy trình khi Steven gửi một video/repo/skill làm phim mới

1. Đọc/xem thật, ghi rõ giới hạn bằng chứng (transcript, khung hình đã xem).
2. Rút tối đa 5 luật có thể kiểm tra bằng code; ghi nguồn và giấy phép từng luật.
3. Đối chiếu tool hiện có: luật nào tool đã có thì không làm lại,
   chỉ đo xem tool có phạm luật đó không (ví dụ tỉ lệ cận).
4. Cài luật mới thành cảnh báo/validator trước, chưa đổi hành vi dựng cảnh.
5. Chạy trên một cảnh mẫu, báo điểm yếu nhất và số đo thật.
6. Steven chốt mới đổi mặc định của `autoDirect`/`dao-dien.mjs`
   hoặc đóng luật thành skill thường trực.

## Số đo đầu tiên (2026-12-28)

Cảnh thoại mẫu 12 giây qua `autoDirect` thật của repo goi-nhan-vat:
8 shot, shot trung bình 1,5 giây, điểm idiom 8,5/10.
Điểm yếu nhất: cận/qua vai chiếm 83% thời lượng (ngưỡng cảnh báo 65%),
tức tool đang cận gần như suốt cảnh thoại, cận mất lực nhấn câu cảm xúc.
Đây là số đo trên một cảnh mẫu tự dựng, chưa phải kết luận cho mọi cảnh.
