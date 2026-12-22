# Kiểm kê motion bank hiện có và phần còn thiếu
Ngày kiểm kê: 2026-12-20. Chấm khắt khe theo nhu cầu tập anime 30 phút.

## Tóm tắt một dòng
Đã có khung kiến trúc tái dùng và một kho dữ liệu chuyển động 3D chưa khai thác, nhưng **chưa có motion bank dùng được cho tập phim**: bank hiện tại lệch hẳn về đánh nhau, thiếu sinh hoạt/thoại/biểu cảm, và chưa có hệ nhãn tra cứu.

## 1. Bank dữ liệu chuyển động 2D (anime_engine.py)
12 primitives IK, ghép theo kịch bản sự kiện, đã tái dùng thật qua v07–v14 với nhân vật và góc máy khác nhau:
idle (0,7s), dash_slash (0,85s), block (0,8s), punch (0,8s), spin_kick (0,95s), sweep (1,05s), jump_over (1,1s), charge (1,3s), blast (0,65s), teleport_strike (0,8s), knockback (0,8s), settle (0,9s).
- Điểm mạnh: đổi nhân vật/nền/góc máy tự do, render bằng code không tốn GPU AI.
- Điểm yếu: 11/12 là đánh nhau; chỉ idle/settle dùng ngoài chiến đấu. Góc ngang 2.5D, chuyển động còn cứng, từng lỗi rời bộ phận/lệch grip.

## 2. Bank dữ liệu chuyển động 3D (chưa khai thác hết)
- **Kinemiq CC0**: zip có 35 animation GLB — Sword_slash, Block_with_the_sword, Dodge_roll, Punch x3, Hit x3, Death, Jump x3, Climb, Get_up, Run x2, Walk x5 (thường/formal/crouched/carrying/zombie), Idle x7 (relaxed/talking/sitting/crouching/arms_folded/sword/zombie), Sit_down, Stand_up, Pick_up_from_table, Interact, Dance.
  Ban đầu mới dùng 4 file cho v22/v23. **Cập nhật 2026-12-20:** cả 31 animation còn lại đã giải nén, retarget lên nữ kiếm khách và chụp sheet kiểm tra (`kinemiq_31_sheet1/2.png`); 8 animation đứng/đi/ngồi đã chỉnh đứng thẳng, profile + QC toàn frame ở `upright_profile.json`, preview chuyển động `clips/v01_kinemiq_upright_preview.mp4`. Chưa tách nền/gắn nhãn manifest nên vẫn chưa phải bank clip ghép tập được.
- **CMU mocap**: 15 file BVH trong archive_mocap_20261217, đã lưu trữ vì retarget lỗi; dùng lại phải sửa dấu góc + khóa bàn chân.
- Nguồn đã nghiên cứu nhưng chưa tải: Quaternius UAL 1+2, Mesh2Motion 170+ CC0, Mixamo ~2.446 (cần Adobe ID).

## 3. Nhân vật / rig
- Nữ kiếm khách VRM rigged 54 xương, kiếm gắn bone tay phải, 15 nhóm biểu cảm, 17 nhóm spring bone; hanfu trắng của Steven. Cận mặt tự chấm ~6/10, dưới chuẩn AI video ~8,5/10.
- Tool chỉnh bộ phận: 5 nhân vật × 2 góc, 13 bộ phận, xuất JSON áp vào engine.
- Character sheet: nhân vật áo đỏ (sheet, turnaround 5 góc, fighting poses, head/arm sheet, head-turn, torso, elbow, leg series) — nhiều sheet sai bước góc/thừa chi, chưa sạch để làm chuẩn.
- Chưa có: nam chính VRM tương đương, dàn nhân vật phụ cùng chuẩn, trang phục thay đổi theo tập.

## 4. Kho clip AI đã render (pixel bank thô)
- Họ H3: 38 clip (bà lão đấu lính, Bạch Đằng, các bản test tốc độ) — phần lớn là cùng một cảnh test lặp lại nhiều cấu hình, không phải thư viện đa dạng.
- AniSora: 44 clip (rừng trúc, Bạch Đằng, người nhỏ tuyết) — nhiều bản sửa lỗi của cùng cảnh.
- Đánh giá khắt khe: đây là **kho clip test**, chưa phải motion bank: không tách nền, không nhãn hành động/góc/khung hình, không tư thế đầu-cuối chuẩn để nối, nhân vật không phải dàn cast của series.

## 5. Bối cảnh / âm thanh
- Nền tuyết, rừng trúc, Bạch Đằng dạng ảnh khóa từng cảnh; chưa có kho background trống nhiều góc/nhiều thời điểm sáng-tối.
- Chưa có kho giọng nhân vật, nhạc, hiệu ứng dùng lại theo nhãn.

## Độ phủ cho tập 30 phút (tự chấm khắt khe)
| Nhóm chuyển động | Hiện có | Độ phủ |
|---|---|---|
| Đánh nhau kiếm tay đôi | 11 primitives + Kinemiq sword/punch/hit | ~60% |
| Idle / đứng chờ | idle, settle, Kinemiq idle x7 | ~50% |
| Đi / chạy / vào-ra cảnh | Kinemiq walk x5, run x2 (đã retarget chụp sheet, walk thường/trang trọng đã chỉnh thẳng) | ~30% |
| Ngồi / đứng / sinh hoạt | Kinemiq sit/stand/pick-up/interact (đã retarget chụp sheet) | ~20% |
| Thoại + cử chỉ tay | Idle_talking duy nhất, chưa có khẩu hình | ~10% |
| Biểu cảm / phản ứng | 15 nhóm blendshape VRM, chưa có clip phản ứng | ~15% |
| Nhiều góc máy | 2.5D ngang + OTS giả; 3D quay được nhưng mặt yếu | ~25% |
| Tương tác 2 nhân vật | Engine 2D có, AI clip chưa tách lớp được | ~30% |

## Phần thiếu theo thứ tự ưu tiên
1. **Hệ nhãn + tra cứu**: mọi asset hiện nằm rải rác 5 thư mục, không manifest chung (hành động/biểu cảm/góc/khung hình/thời lượng/loop/tư thế đầu-cuối). Không có lớp này thì bank lớn đến đâu cũng không ghép tự động được.
2. ~~Retarget 31 animation Kinemiq còn lại~~ **Đã làm 2026-12-20** (sheet + chỉnh thẳng 8 animation + preview v01); còn thiếu là kiểm tra chuyển động từng clip còn lại và tách kiếm khỏi tay phải cho pose sinh hoạt.
3. **Bank thoại và phản ứng**: cử chỉ nói chuyện nhiều mức cảm xúc, gật/lắc đầu, ngạc nhiên, cười, khóc; khẩu hình theo thoại.
4. **Dàn cast cùng chuẩn**: nam chính + nhân vật phụ rigged, character sheet sạch, trang phục theo trạng thái.
5. **Kho background trống** nhiều góc và ánh sáng cho các địa điểm lặp lại.
6. **Clip AI tách nền có nhãn** cho cảnh hero/bank nghi lễ (xuất hiện, tung chiêu) theo mẫu bank system của studio Nhật.
7. **Giọng + nhạc + hiệu ứng** theo nhãn nhân vật/tình huống.

## Kết luận
Phần khó nhất về kiến trúc (ghép chuyển động theo kịch bản dữ liệu, đổi nhân vật vẫn dùng lại) đã chứng minh xong từ cảnh tuyết. Phần thiếu không phải ý tưởng mà là **độ phủ sinh hoạt/thoại, chất lượng cận mặt, và hệ nhãn tra cứu**. Bước rẻ nhất tiếp theo: retarget toàn bộ Kinemiq và dựng manifest chung cho bank.
