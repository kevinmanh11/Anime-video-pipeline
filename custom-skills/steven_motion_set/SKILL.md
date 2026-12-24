# Steven's Motion Set — Always Use His Motion First

Steven chốt 2026-12-24: "LUÔN LUÔN DÙNG BỘ CỦA TÔI." Mọi chuyển động nhân vật (đi, chạy, đứng, thoại, ngồi, nhảy, đánh kiếm, đấm...) phải lấy từ bộ motion của Steven trước, không tự chế sóng sin/procedural thay thế.

## Bộ motion của Steven là gì

- File gốc: `~/workspace/user/files/mocap.zip` (Steven upload 2026-12-20) — Universal Animation Library (UAL) của Quaternius, CC0, 86 chuyển động.
- Clip đã dùng/kiểm chứng: `Walk_Loop` (33 frame/24fps), `Jog_Fwd_Loop`, `Jump_Loop`, `Sitting_Enter`, `Sitting_Talking_Loop`, `Idle_Talking_Loop`, `Idle_Loop`, `Sword_Attack`, `Punch_Jab`.
- Dữ liệu trích sẵn: góc hông/gối/cổ chân/pelvis Walk_Loop đã trích cho rig hanfu v17–v19 trong `~/workspace/cpu_rig_underlap_test/` (đọc LOG.md phần v17–v19 trước khi trích lại). Sprite mocap 12 khung/động tác cho Linh/Hạnh/Minh ở `~/workspace/hybrid_pilot/sprites/`.
- Bộ UAL không có clip vẫy tay — đoạn vẫy tay dùng `Idle_Talking_Loop` thay, nói rõ với Steven.

## Quy tắc áp dụng

1. Trước khi dựng bất kỳ chuyển động nhân vật nào, kiểm tra bộ của Steven có clip tương ứng không. Có thì dùng clip đó: retarget lên VRM/3D, trích góc khớp chiếu lên rig 2D/PSD, hoặc dùng sprite đã xuất. Nêu tên clip UAL trong LOG.md và khi báo Steven.
2. Không thay bằng sóng sin tự chế, gait tổng hợp (gait-motion-lab), hay motion bank ngoài khi bộ của Steven đã có động tác đó. Motion ngoài chỉ được đề xuất khi bộ của Steven thiếu hẳn động tác, và phải nói rõ là thiếu trước khi dùng.
3. Chiếu 3D→2D: lấy góc khớp thật (hông/gối/cổ chân/vai/khuỷu/pelvis bob+roll), nội suy về fps output (18fps), giữ loop liền mạch. Chân rig 1 mảnh không tách gối thì góc gối chỉ giả lập bằng nâng chân/scaleY — ghi rõ giới hạn, không giả vờ gập gối thật.
4. Khớp tốc độ thân với nhịp bước: thân phải đi thật theo stride (~1,1 m/s đi bộ) hoặc thu bước nhỏ kiểu đi dạo; gắn mocap vào blocking chậm sẽ trượt chân.
5. Hiệu chỉnh đã biết: đầu UAL cúi hệ thống, bù pitch spine/chest/neck/head để nhìn thẳng (bản v10 sân chùa); map đủ xương ngón tay khi retarget VRM. Đừng bù quá tay ngửa đầu.
6. Trích dữ liệu từ mocap.zip bằng parser tự viết thư viện chuẩn trong sandbox; không chạy code/script có sẵn trong zip.
7. Báo clip như thường: fps, seed, độ phân giải, thời gian render, chấm 10 checkpoint điểm yếu nhất, và tên clip motion của Steven đã dùng.
