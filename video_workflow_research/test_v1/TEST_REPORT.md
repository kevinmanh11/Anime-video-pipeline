# Test quy trình v1 — chưa render, chưa đóng skill

Ngày: 2026-12-21. Vật liệu: character sheet 3 nhân vật, bộ 6 khóa kịch bản mới, khóa chưởng đã chốt, clip chưởng seed 25 (1152×640, 18fps, 10,67s).

## Đã test thật
1. Lập BIBLE.md với style lock, locked phrase, màu canon, luật đếm người và vòng đời hiệu ứng.
2. Lập shots.json cho 6 shot: nhân vật, blocking, camera, beat theo giây, end_state, rủi ro generability, trạng thái duyệt.
3. Chạy validate.py: **6 shot, 0 lỗi schema, 24 cảnh báo cổng**. Chỉ **S04** qua canon; render_allowed = none vì chưa có khóa nào được Steven chốt cho vòng test này.
4. QC clip chưởng theo từng giây (qc_frames/dragon_per_second.jpg).

## Kết quả khắt khe
- **S01 reject:** Quách Tĩnh áo xám/đen thay vì nâu, chữ trong khung, điêu đã trúng ngay ở khóa.
- **S02 reject:** trang phục đúng nhưng chữ treo tường, mặt lệch sheet.
- **S03 reject:** bố cục tốt nhưng bong bóng thoại + chữ.
- **S04 qua canon nhưng sai loại khóa:** khóa là khoảnh khắc rồng va đá, không phải frame đầu. Đây là nguyên nhân quy trình khiến clip phải “diễn tiếp” sau va chạm rồi sinh rồng mới ở giây 8–10.
- **S05 reject:** cả hai sai màu trang phục, cờ/chữ, đám đông/chiến trường quá tải.
- **S06 reject:** ảnh đẹp nhưng áo xanh/hồng phá canon nâu/xanh lá.
- QC clip S04: rồng quá đặc/to, xuyên qua vùng tiền cảnh giây 1–5; đá vỡ rõ; rồng tan khoảng giây 7; **rồng mới xuất hiện lại giây 8–10**. Failure codes: EFFECT_REAPPEAR, EFFECT_SCALE, FOREGROUND_OCCLUSION, DURATION_OVERHANG.

## Quy trình bắt được gì trước render?
Nếu cổng này chạy trước, 5/6 khóa bị chặn trước khi tốn render. Ước lượng tiết kiệm dựa trên số đo cũ ~26,3s render/shot: tránh tối đa ~131s GPU cho 5 shot hỏng, chưa tính retake và thời gian người sửa. Đây là ước lượng từ preset cũ, không phải số đo vòng test này.

## Điểm yếu của chính quy trình v1
- Validator màu còn cứng: “patched brown” của Hồng Thất Công bị báo lệch “patched beige-grey” dù mắt người chấp nhận được. Cần họ màu + dung sai theo ánh sáng, không so chuỗi tuyệt đối.
- Validator chưa tự nhìn ảnh; canon_pass vẫn do Harbor chấm mắt. Muốn batch thật cần VLM QC có rubric + ảnh crop mặt/trang phục.
- Chưa chứng minh prompt sửa sẽ ra khóa đậu, và chưa chứng minh render đậu. Test này mới chứng minh cổng chặn lỗi rẻ hơn render, chưa chứng minh tỉ lệ thành công.

## Cổng tiếp theo để được đóng skill
1. Vẽ lại 5 khóa reject + khóa frame đầu S04 theo PROMPTS_CORRECTED.md, Harbor tự QC full-size.
2. Steven chốt bộ khóa.
3. Render test 6 shot, preset 1152×640/18fps, báo seed + thời gian từng shot.
4. Đậu ít nhất 5/6 shot dùng được ngay, không lỗi thêm/mất người, không hiệu ứng xuất hiện lại → mới đóng thành skill. Dưới ngưỡng thì sửa quy trình, test lại, chưa đóng.
