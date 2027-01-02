# v03 NickStick — sẵn sàng render (chuẩn bị 2027-01-02 chiều, chưa render)

## Vì sao sửa đúng một thứ: nhịp
Đo chuyển động từng giây của v02 (mean |diff| frame kề, thang xám 288x160):
0–1s: 2,85 · 1–2s: 0,95 · 2–3s: 0,79 · 3–4s: 0,83 · 4–5s: 1,35 · 5–6s: 1,33 · 6–6,89s: 0,99.
So v01 cùng thước: 9,62 · 12,05 · 23,27 · 7,56 · 1,94 · 1,08 · 0,79.
Kết luận đo được: v02 không chỉ đuôi đứng yên — cả pha ép 1–4s gần như đóng băng
(chuyển động thấp hơn v01 khoảng 10–29 lần ở giây 1–3). Đó là lý do nhịp 5/10,
yếu nhất của v02. v03 chỉ sửa phân bổ thời gian, giữ nguyên mọi thứ còn lại.

## Thông số giữ nguyên (cô lập biến)
pi-H3 direct trên molab pih3-direct, 1152x640, 18fps, seed 42, steps 4,
121 frame segment, ảnh đầu key_t6, ảnh cuối key_t14, audio tắt, upscale tắt.
Render v02 đo thật 20,72s khi model đã nạp; sinh ảnh 0s.

## Prompt v03 (chỉ thêm nhịp theo mốc giây + cấm giữ yên)
"Already in motion: both fighters are mid-step toward each other, robes and hair trailing, no frozen start.
Timing beats, continuous motion through the whole shot, never hold a pose still for more than half a second:
0-1.5s the woman lunges in with two advancing steps and slashes diagonally, the man steps in and raises his blade to block;
at about 1.5s her blade edge meets his blade edge first, sparks burst exactly at the contact point;
1.5-2.2s the blades press briefly, both front feet plant flat, knees bend under the force, robes and hair keep moving;
2.2-3s both blades bounce apart, each fighter pushes off the planted foot;
3-5.5s both glide backward in opposite directions with visible retreating steps, still facing each other, swords lowered but ready, hair and robe hems trailing;
5.5s to the end they settle into guard while still shifting weight, breathing and adjusting footwork, no frozen final hold.
One main action only, no second slash, no sparks before contact.
Scale ladder: both fighters stay the same height and distance from camera the whole shot; neither grows, shrinks or teleports.
One sword per person, same hand from start to end. Camera locked at a low diagonal angle, no cut, no zoom.
Exit frame: both separated in guard, still facing each other. Clean anime cel shading, one hard shadow,
flat colors under consistent line art, temple courtyard background unchanged."

## Cổng chấm v03
10 checkpoint, tổng = yếu nhất. Đậu khi nhịp >= 7 và hành động + vũ khí cùng >= 7
(v02 đang nhịp 5, hành động 6, vũ khí 7), đồng thời mean |diff| giây 1–3 phải
cao hơn hẳn 0,79–0,95 của v02. Hỏng thì chẩn đoán 1 câu, sửa 1 thứ, tối đa 3 lượt.

## Rủi ro chờ
Model ~37,22GB chỉ nằm trong sandbox molab hiện tại; phiên dựng lại sáng nay mất
39 phút (tải model 842,5s). Sandbox bị thu hồi như đêm 01/01 thì phải tải lại từ đầu.
Render v03 lúc stack còn ấm chỉ tốn khoảng 21 giây máy theo số đo v02.
