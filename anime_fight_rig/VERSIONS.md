# VERSIONS — Danh sách clip theo phiên bản (rollback/forward)

Quy ước từ 2026-12-17 (Steven yêu cầu): mỗi clip có tên phiên bản `vNN_mota.mp4` trong thư mục `clips/`, tăng dần theo thời gian tạo. Khi Steven nói "rollback về vNN" hoặc "forward tới vNN" là chuyển mốc hiện tại về đúng clip đó. Clip mới tạo luôn đặt tên phiên bản tiếp theo và ghi vào bảng này + `LOG.md`.

**Mốc hiện tại: `v14_169_fixgrip`** (16:9 sửa cầm kiếm/tay xa/khăn, 2026-12-17)

| Phiên bản | File | Nội dung | Thời lượng | Trạng thái |
|---|---|---|---|---|
| v01_fk_rig | `clips/v01_fk_rig.mp4` | Bản đầu: rig FK đoán góc khớp, góc nghiêng 2.5D, 12s | 12.0s | Lưu trữ |
| v02_fk_muot | `clips/v02_fk_muot.mp4` | FK mượt spline + secondary motion + chân thẳng, 12s | 12.0s | Lưu trữ |
| v03_25d_cheo | `clips/v03_25d_cheo.mp4` | 2.5D chéo đa góc (part 3/4 + nghiêng), lane chiều sâu, 12s. Steven chấm động tác 1/10 | 12.0s | Lưu trữ |
| v04_ik_test | `clips/v04_ik_test.mp4` | Clip test IK tay/chân, khóa bàn chân, trọng tâm trọng lực, timing 3 pha, 5s | 5.0s | Lưu trữ |
| v05_mocap_gayxuong | `clips/v05_mocap_gayxuong.mp4` | Mocap CMU retarget, lỗi lật dấu góc khớp làm gãy xương, 5.35s | 5.35s | Lưu trữ (lỗi) |
| v06_mocap_suarig | `clips/v06_mocap_suarig.mp4` | Mocap sau khi sửa dấu góc + giới hạn khớp, 5.35s | 5.35s | Lưu trữ |
| v07_engine_full | `clips/v07_engine_full.mp4` | Anime engine: 12 động tác nguyên thủy ghép theo kịch bản dữ liệu, full 12s | 12.0s | Lưu trữ |
| v08_newchar | `clips/v08_newchar.mp4` | Nhân vật C thương thủ sét tím thay B, cùng engine/kịch bản v07 | 12.0s | Lưu trữ |
| v09_kimdung | `clips/v09_kimdung.mp4` | Cặp Kim Dung: nữ áo trắng kiếm ngọc + nam áo xanh đen trọng kiếm, cùng engine | 12.0s | Lưu trữ |
| v10_kimdung_fixhead | `clips/v10_kimdung_fixhead.mp4` | Kim Dung sửa pivot đầu, hết hở cổ | 12.0s | Lưu trữ |
| v11_kimdung_169_ots | `clips/v11_kimdung_169_ots.mp4` | 16:9 1280×720, camera sau lưng luân phiên hai phía | 12.0s | Lưu trữ |
| v12_169_fixclothes | `clips/v12_169_fixclothes.mp4` | 16:9 sửa quần áo: chi xa đúng màu, tà áo/khăn gọn, eo chồng kín | 12.0s | Lưu trữ |
| v13_169_fixarmcoat | `clips/v13_169_fixarmcoat.mp4` | 16:9 sửa tay xa và vạt áo bay khỏi người | 12.0s | Lưu trữ |
| **v14_169_fixgrip** | `clips/v14_169_fixgrip.mp4` | 16:9 sửa grip kiếm vào đúng tay, tay xa hết xám mờ, khăn/vạt gọn, bỏ letterbox | 12.0s | **Hiện tại** |

## SHA-256
- v01_fk_rig: `aef80552f39ac310f2aa9ac28bb2e101a5810aa76e964f6c2f5a3673daef687f`
- v02_fk_muot: `72f36492b4f0a31f26ca8ec87edc987fbe64a7f4849cc00dfca10d06724a21f0`
- v03_25d_cheo: `6c99dc224ce33c084b4225b6092e3a97d657434d6172ebbfac983c14403017dd`
- v04_ik_test: `5645493b4a2c0d07a8581bd5164d657c5f2b98e3a677510df7e2d9d2ecff60e5`
- v05_mocap_gayxuong: `45a6ccc35e0d99273cf2b2289e5c8ee3a1629b0b02e32d7af13cfd7b55728c1b`
- v06_mocap_suarig: `8640d9763743b68161aa77c741743b74f302991281ab85bf6e37ad621e167baf`
- v07_engine_full: `89339840ec95ae34b39336e3c52efc4a9996e901285bb89c182daab96afc28e8`
- v08_newchar: `70ec2c0e542e0a285b9e288634127b9628ef873f04fe7bbb211bf660f99d1e2a`
- v09_kimdung: `023d633f6530e2f7a74d88d3211e6ed1e98445a53b82a5178e8c57cb39f69b64`
- v10_kimdung_fixhead: `2893f9b4c136c9ea4e4ce61b27101495a5c4fed60f401967d5096badadc10f84`
- v11_kimdung_169_ots: `f8e46469c33351b7d02bf5b48c649f67d0b17b3b72205f1bfaa56b86be02ab6b`
- v12_169_fixclothes: `c0dfa02b9d8aeb045e6cda8d3506b6b9e9b9b4287bb1726fa283181554eebd4d`
- v13_169_fixarmcoat: `8fa3688483ab2fdac25e7a1e6d84b36abbaf8a4d23aa208150d5f51537074619`
- v14_169_fixgrip: `f1006d562474dd2b362b55ef9d188abeee040ac2b4a37afb62a6871a63bafb6c`

## Code tương ứng
- v01: `rig_fight_v1.py` · v02: `rig_fight_v2.py` · v03: `rig_fight.py`
- v04: `motion_test.py` · v05/v06: `archive_mocap_20261217/mocap_test.py` · v07: `anime_engine.py` · v08: `scene_v08_newchar.py` · v09/v10: `scene_v09_kimdung.py` · v11/v12/v13: `scene_v11_169.py` · v14: `scene_v14_169_fixgrip.py`

| v15_solo_kimdung_f | `clips/v15_solo_kimdung_f.mp4` | Solo nữ Kim Dung theo cấu hình Steven tự chỉnh, 2 cú chém kiếm, 6s | 720×1280, 6.755.361 byte, SHA-256 f774f827f4411e05f9063f2344dd360cc8801ae570daa526cb0e3f0a236c2381 |
| v16_solo_fixgrip | `clips/v16_solo_fixgrip.mp4` | Solo nữ Kim Dung sửa grip: tay dính chuôi suốt cú chém, thân nghiêng theo | 720×1280, 6.877.961 byte, SHA-256 776f8d3d3ac92cab645b881172ad1f5778d3ae766626464579a4443de488c96f |
| v17_3d_swordswoman | `clips/v17_3d_swordswoman.mp4` | Clip 3D đầu tiên: Sculta trang phục + BoneDry rig/chém + render CPU trên nền tuyết, camera orbit | 720×1280, 1.714.159 byte, SHA-256 2783470183535f85f7b9d52b8498d52abcc44a58c8c3fb037f3fa35447546d9f |
| v18_3d_duel | `clips/v18_3d_duel.mp4` | Đấu 3D nữ trắng vs nam xanh đen, cloth simulation vạt áo/tóc, chém đồng bộ trên tuyết | 720×1280, 2.220.025 byte, SHA-256 0628eb6fe7cc745d58b9e08f30d1594e9fcc917efc6f30bd41915ed061317853 |
| v19_relief_from_image | `clips/v19_relief_from_image.mp4` | Người thật từ ảnh: relief 3D nữ kiếm khách áo trắng, camera orbit trên tuyết | 720×1280, 2.522.616 byte, SHA-256 36e5e15b7ce0714bbe12c442050a1cc074e60e96a3988b1292f08d5e69718a4b |
| v20_3q_rig | `clips/v20_3q_rig.mp4` | Nữ kiếm khách góc 3/4 từ ảnh, rig tay kiếm/đầu/váy/dải lụa, chém trên tuyết | 720×1280, 3.229.254 byte, SHA-256 333ee2aa5ddb3271457a47059408c8e5d9afbf6fd9a8078740b9002b9d14ad62 |
| v21_visual_hull_360 | `clips/v21_visual_hull_360.mp4` | Cách khác: visual hull 3 ảnh trước/nghiêng/sau, mô hình 3D quay 360 độ trên tuyết | 720×1280, 4.620.708 byte, SHA-256 0bdb15cd1bb2effb3e04ee5d21d6316bb0ad77e4f3d2ef033a225fb421238799 |
| v22_vrm_sword_test | `clips/v22_vrm_sword_test.mp4` | Test retarget animation CC0 (Kinemiq/Quaternius Sword_slash + sword idle) lên VRM swordswoman rigged: stance → lao chém → về stance, nền tuyết, camera orbit nhẹ | 720×1280, 60fps, 3.733s, 967.960 byte, SHA-256 2cc275912d2b2291c8548c1b78a1b4778dca73155fbe68a3a9796e70c79084c6 |
