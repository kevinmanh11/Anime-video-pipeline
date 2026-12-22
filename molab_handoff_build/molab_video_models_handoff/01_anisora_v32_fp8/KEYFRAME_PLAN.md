# Kế hoạch render khóa cảnh rừng trúc — CHỜ STEVEN CHỐT ẢNH

Ngày lập: 2026-12-19 17:49. Chưa render; Steven nói "Tạo ảnh để tôi
chốt cảnh đã" nên chỉ render khi Steven chốt 4 khóa (hoặc bản sửa).

## Ảnh khóa (đều 1280×720, cùng góc máy toàn cảnh ngang)

1. `bamboo_key1.png` (= `bamboo_duel_first_frame_v2.png`): trắng trái,
   xanh đen phải, hai kiếm chạm tóe lửa giữa khung.
2. `bamboo_key2.png`: xanh đen đẩy mạnh, trắng bị ép lùi trái, đỡ ngang.
3. `bamboo_key3.png`: trắng nhảy bổ từ trên xuống, xanh đen giơ kiếm đỡ.
4. `bamboo_key4.png`: lướt qua nhau, đáp lưng đối lưng, trúc đứt rơi.

Tự kiểm tra khắt khe trước khi chốt:
- Khóa 1→2 tư thế gần nhau (đều chạm kiếm chữ X): đoạn này ngắn nhất,
  tránh cảm giác đứng yên.
- Khóa 3→4 là đoạn khó nhất: trắng từ trên không bên trái đáp xuống
  bên phải, xanh đen xoay người. Cho đoạn này dài nhất.
- Khóa 4: tay cầm kiếm của bên xanh đen hơi khó đọc (chuôi kiếm tách
  khỏi lưỡi nhìn thoáng như hai đoạn), khúc trúc đứt bay lơ lửng.
  Nếu Steven khó tính, nên sửa khóa 4 trước khi render.

## Ba đoạn khóa đầu–cuối (WanFirstLastFrameToVideo)

Cấu hình: preset `balanced40` (960×544, 4 bước 2+2, CFG 1, shift 5,
SageAttention), upscale 1280×720. Đã kiểm tra `build_graph` với
`--last-image` cho cả 3 đoạn: đúng node WanFirstLastFrameToVideo,
end_image đúng file, length đúng.

| Đoạn | Khóa | Frame @16fps | Ước tính render* |
|---|---|---|---|
| 1 | key1 → key2 | 49 (~3,1s) | ~26s |
| 2 | key2 → key3 | 57 (~3,6s) | ~30s (đo thật 57 frame = 30s) |
| 3 | key3 → key4 | 65 (~4,1s) | ~34s |

Tổng 171 frame, bỏ 2 frame trùng ở điểm nối = 169 frame ≈ 10,6s.
*Ước tính từ số đo thật 57 frame/30s và 81 frame/40s ở cùng cấu hình.

Seed gợi ý: 1001, 1002, 1003.

## Prompt từng đoạn (tiếng Anh, script tự nối đuôi aesthetic/motion)

Negative chung: transparent sword, fading blade, disappearing weapon,
extra arms, extra swords, deformed hands, morphing outfit, changing
hairstyle, camera cut, scene change, text, watermark

Đoạn 1: "Two anime swordswomen duel in a sunlit bamboo forest, white
hanfu on the left, dark teal hanfu with red sash on the right. Their
thick dark steel blades clash with sparks at the center, then the dark
fighter drives forward with her whole body weight, forcing the white
fighter to slide back to the left while blocking across her body, feet
dragging through fallen leaves, sleeves and hair whipping from the
impact. Fixed wide camera, same bamboo forest, sunlight rays through
the bamboo, both swords solid and clearly visible in every frame."

Đoạn 2: "The white-hanfu swordswoman recoils, plants her foot and
leaps high into the air, then dives down with an overhead slash; the
dark-teal fighter braces low and raises her thick dark steel blade
above her head to block, sparks bursting where the blades meet. Strong
weight and inertia, skirt and sleeves billowing, fixed wide camera,
same sunlit bamboo forest, both swords solid and clearly visible."

Đoạn 3: "After the blocked overhead slash, the white-hanfu swordswoman
sweeps past the dark-teal fighter in mid-air and lands behind her; both
spin and settle back to back with lowered thick dark steel swords,
breathing hard, a cut bamboo stalk falling behind them, leaves
drifting down in the sunlight. Fixed wide camera, same bamboo forest,
both swords solid and clearly visible in every frame."

## Lệnh mẫu trên molab (sau khi Steven chốt)

```python
import subprocess as _subprocess, sys as _sys
_subprocess.run([_sys.executable, "setup_anisora_molab.py", "--generate",
                 "--preset", "balanced40", "--motion", "4.0",
                 "--image", "bamboo_key1.png",
                 "--last-image", "bamboo_key2.png",
                 "--length", "49", "--seeds", "1001",
                 "--prompt", "<prompt đoạn 1>",
                 "--negative", "<negative chung>"], check=True)
```

Lặp cho đoạn 2 (key2→key3, 57, seed 1002) và đoạn 3 (key3→key4, 65,
seed 1003). Cần upload bamboo_key1..4.png lên notebook anisora-v32
(key1 là bản sao của bamboo_duel_first_frame_v2.png đã có trên molab,
nhưng upload tên mới cho rõ).

## Ghép + kiểm tra

- Bỏ frame đầu của đoạn 2 và 3 khi ghép (trùng khóa), concat 16fps.
- Tạo contact sheet dày, tự chấm khắt khe (biên đạo, kiếm, chân/trọng
  lượng, nhất quán) trước khi gửi Steven.
- Nội suy 60fps: ưu tiên GPU/RIFE; ffmpeg minterpolate CPU mất ~3,5
  phút và có thể để vệt mờ quanh kiếm/tóc (đã ghi LOG 17:33).
