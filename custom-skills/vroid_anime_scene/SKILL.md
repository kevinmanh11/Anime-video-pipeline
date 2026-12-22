# Skill: VRoid trong cảnh anime 2.5D (khóa cứng)

Dựng cảnh xa/trung cho series anime: nhân vật VRoid/VRM diễn hoạt trong không gian
cảnh vẽ flat cel-shaded, camera khóa cứng, zoom cận mặt cắt asset 2D, hành động
dùng video model. Đã test 5 cảnh: cafe, classroom, street, livingroom, garden
(2026-12-20, project ~/workspace/hybrid_pilot/).

## Nguyên tắc đã chốt với Steven
1. Nhân vật dùng VRoid. Toàn bộ cảnh xung quanh là anime cel khớp VRoid.
2. Thả người vào cảnh: barista sau quầy, khách ngồi bàn, giáo viên sau bàn,
   người bán cạnh xe đẩy. Không ảnh trôi trên nền.
3. Cảnh KHÓA CỨNG: camera cố định, không dolly/pan/parallax trôi. Chỉ nhân vật diễn.
4. Nhìn xa: nhân vật khoảng 1/3 chiều cao khung, giấu nhược điểm mặt VRoid.
   Không bao giờ zoom cận mặt VRoid; cận mặt cắt asset 2D, hành động video model.
5. Có nhân vật nam thật (VRoid Base Male CC0), không clone nữ đổi màu tóc.

## Công thức cảnh
- Backwall: ảnh AI flat cel-shaded anime TV background, 16:9, eye-level,
  sàn phối cảnh 1/3 dưới, khoảng trống giữa cảnh, không người, không tiền cảnh.
  Prompt bắt buộc: "Clean lineart, flat color blocks, two-tone cel shading,
  limited palette, NO painterly texture, style matching VRoid MToon".
- Prop tiền cảnh: ảnh AI cùng style trên nền xanh #00FF00 (quầy/bàn/xe đẩy/ghế),
  key xanh + despill + erode alpha 3px. Prop là lớp che cơ thể nhân vật.
- Lớp: backwall (z=-4.2, plane 17x9.56) -> nhân vật (z=-0.6..0.5)
  -> prop tiền cảnh (z=0.78..1.08). Ghế tách mask riêng nằm sau nhân vật,
  bàn nằm trước; KHÔNG crop prop làm gãy đôi đồ vật.
- Camera khóa: position (0,1.9,7.4), lookAt (0.1,1.2,0), fov 42, 1280x720.
- Nhân vật: three-vrm, normalized bone pose, humanoid.update() +
  expressionManager.update() (KHÔNG vrm.update() - spring bone tóc nổ).
  Nữ: swordswoman_white_rigged.vrm; Nam: cast_vrm/vroid_base_male.vrm (CC0).
  Đổi màu tóc/áo qua material name chứa Hair/Tops.
- Diễn hoạt: tay lau quầy tròn, đầu quay/nod, blink lệch pha, miệng aa theo thoại,
  ngồi: upperLeg.x=1.45, lowerLeg.x=-1.35, y=-0.16.
- Bóng tiếp xúc: ellipse mờ dưới chân từng nhân vật.

## Quy trình test cảnh mới
1. Tạo backwall + prop (2 ảnh AI), key prop.
2. Thêm config vào SCENES trong vroid_scene/index.html:
   {back, layers:[[url,w,x,y,z]], chars:[[x,z]x3], seated:index|-1}
3. Render still: node capture.mjs still <scene> (puppeteer chrome-headless-shell).
4. QC full-size: vị trí đứng/ngồi khớp đồ vật, prop không gãy đôi/trùng lớp,
   nhân vật không bị prop che mất, chân chạm sàn có bóng, không vệt xanh,
   không dải đen đáy khung, nam/nữ đọc rõ.
5. Ổn mới render seq 192 khung 24fps -> ffmpeg libx264 crf18.
6. Ghi LOG.md + VERSIONS.md, clip vNN_mota trong clips/.

## Lỗi đã gặp
- Painterly background lệch style VRoid -> vẽ lại flat cel.
- Crop bàn để lộ nhân vật -> bàn gãy đôi. Tách mask ghế/bàn thay vì crop.
- Prop trùng đồ đã có trong backwall (bàn phòng khách) -> bỏ lớp prop.
- Nhân vật sau prop bị che mất (người bán sau xe đẩy) -> đặt cạnh prop.
- Spring bone tóc bay ngang khi vrm.update() -> chỉ humanoid+expression update.
- Thừa ngoặc khi patch pose ngồi -> PAGEERROR, kiểm tra syntax trước render.

## Hiệu chuẩn vị trí đứng (bắt buộc, Steven bắt lỗi 2026-12-20)
- Không đặt nhân vật theo tọa độ đoán. Render still, crop nửa dưới khung,
  kiểm tra từng người: chân chạm đúng mặt sàn vẽ, bóng ngay dưới chân,
  không đứng lên ghế/bàn, không lơ lửng, không bị prop che mất đầu/thân,
  tỉ lệ khớp đồ vật cạnh đó.
- Config chars dùng [x, z, dy]: dy hạ nhân vật xuống mặt sàn vẽ của từng cảnh
  (sàn mỗi backwall một độ cao phối cảnh khác nhau), bóng đi theo dy.
- Nhân vật đứng ở lối trống (lối đi lớp học, lòng đường, lối sân),
  không đứng sau dãy bàn/ghế khiến chân đè lên mặt ghế.
- Người bán đặt cạnh xe/quầy, không sau prop cao che mất người.
- Tỷ lệ người theo ảnh: scale nhân vật theo vật tham chiếu trong cảnh
  (cửa ~2,1m, bàn học 0,75m, quầy 1,05m, xe đẩy 2,2m). Config chars
  [x,z,dy,scale], scale đã đo: cafe 1,35, classroom 1,3, street 1,45,
  livingroom 1,3, garden 1,4; người ngồi scale nhỏ hơn đứng 0,15-0,2.
