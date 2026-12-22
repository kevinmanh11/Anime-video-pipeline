# QC khóa v2 — Harbor tự soi full-size, chưa phải Steven chốt

- S01 `keyframes/S01_first.webp`: PASS PRE. Áo nâu đúng canon, đúng 2 điêu sống, tên còn trên dây, không chữ. Rủi ro còn lại: quỹ đạo tên xuyên đôi điêu khi render.
- S04 `keyframes/S04_first_preimpact.webp`: PASS PRE. Đúng 3 người, tiền cảnh trái Hồng Thất Công/Hoàng Dung áo xanh, Quách Tĩnh áo nâu tụ khí, đá nguyên, chưa có rồng. Đây là frame đầu đúng vai, khác khóa va chạm cũ.
- S05 `keyframes/S05_first.webp`: PASS PRE. Hai hero nâu/xanh lá tiền cảnh thành, quân đội lớp xa, cờ trống không chữ. Rủi ro: đám đông nền khi render.
- S06 `keyframes/S06_first.webp`: PASS PRE. Đúng 2 người, áo nâu/xanh lá dưới hoàng hôn, không chữ.
- S02 quán nhỏ, S03 dạy chưởng: CHƯA vẽ lại trong lượt này (giới hạn 4 ảnh/lượt). Trạng thái IMG-*, chưa phải REF-*.
- Render gate: CLOSED. Chờ đủ 6 khóa + Steven chốt. Animated test đề xuất S04 + S01 trước.
- S02 `keyframes/S02_first.webp`: PASS PRE. Đúng 2 người, nâu/xanh lá, tường/vải trống không chữ, không bong bóng.
- S03 `keyframes/S03_first.webp`: PASS PRE có lưu ý. Đúng 3 người, hồ lô ở eo Hồng Thất Công, không chữ/hiệu ứng. Lưu ý: Quách Tĩnh có dao ngắn ở đai, prop phát sinh ngoài canon, P2.
- S04 last candidate `keyframes/S04_last_candidate.webp`: REJECT làm last frame. Đá vỡ/bụi/không rồng đúng ý, nhưng tay Hồng Thất Công tiền cảnh có dấu hiệu thừa tay khi vỗ tay. Đường chính giữ first-frame only như drama-skills khuyên cho action phức tạp; last frame chỉ dùng tham chiếu exit state.
- Bộ 6 first frame S01–S06 đã đủ, đều PASS PRE theo Harbor. Chờ Steven chốt mới render. Đề xuất animated test S04 + S01 trước, preset 1152×640/18fps/steps 4.
