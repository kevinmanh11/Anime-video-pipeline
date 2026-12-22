# LOG
- 2026-12-22: Tải Vespers of the Drowned (8,9 MB) và Eclipse Tokyo (7,6 MB) từ trang game gốc *.chatgpt.site về games/.
- Kiểm tra code: Vespers có hàm knight() dựng rig xương (Root/Pelvis/Spine/Chest/Neck/Head/Thigh/Calf/Foot), giáp từng mảnh. Eclipse có SkinnedMesh/Skeleton và biến toàn cục window.__G, window.__THREE__.
- Dựng index.html làm tool mở offline: chọn game, chơi trong iframe, nút quét rig, toàn màn hình.
- Chưa xuất GLB trong gói này; trích nhân vật là bước riêng (bắt SkinnedMesh+Skeleton rồi export, animation bake keyframe).

## Trích GLB bằng Node (2026-12-22)
- Cách làm: chạy script game trong Node với DOM/canvas stub + WebGLRenderer giả, bắt scene graph nhân vật, tự serialize GLB (mesh, normal, uv, COLOR_0 nếu có, skin/joints + inverseBindMatrices, material màu cơ bản).
- Vespers: lỗi đầu Blob.stream/DecompressionStream (bổ sung API Node), Path2D (stub), renderer.info.reset/CubeCamera (renderer giả). Bắt window.__hero từ hero=knight(). Kết quả vespers_knight.glb 4.199.784 byte, 77 node, 14 mesh, 1 skin/56 joint, 68.482 đỉnh, COLOR_0 đủ 14/14 mesh. Cao ~1,97m. Thiếu animation, texture (màu là vertex color coat).
- Eclipse: lỗi eclipseLoading (script nhỏ bị lọc), style.setProperty (stub), buildStage lỗi đọc data của stage (thay stage rỗng trong bản sao Node, không ảnh hưởng nhân vật). Boot dựng frame-body 81.472 đỉnh, head 19.094, hair cap/locks. Chọn root nhân vật chính trong scene. Kết quả eclipse_kaguya.glb 8.892.848 byte, 54 node, 24 mesh, 1 skin/24 joint, 181.963 đỉnh. Cao ~1,65m. Thiếu animation, texture/màu da-tóc-mặt (shader tùy biến, chỉ lấy được màu uniform uCol cho một số phần như kiếm), chỉ outfit mặc định yoi-settings-2, không kèm 10 outfit còn lại.
- Kiểm chứng: parse header/JSON chunk cả hai GLB (magic glTF, version 2), render điểm mây từ chính file GLB có skinning để xác nhận đúng hình hiệp sĩ/Kaguya cầm kiếm.

## 2026-12-22 Render lại preview sáng (Steven chê đen xì)
- Viết `render_preview.py`: parse GLB trực tiếp, áp node transform + skinning (joint world × inverseBind), tô mặt tam giác Lambert bằng numpy/PIL, painter sort theo depth, nền sáng (238,240,244), 900×1200. Ghi đè `your_files/vespers_knight_preview.png` và `eclipse_kaguya_preview.png`.
- Lần 1: Vespers quay lưng (mantle che mặt trước) vì mặt trước nhân vật hướng -Z; sửa flip camera. Vertex color giáp gần đen nên nâng sáng mạnh (gamma 0.32 + lift 0.34) — màu trong ảnh sáng hơn màu thật trong GLB, giữ sắc: giáp xám, mantle/plume đỏ sẫm, chuôi kiếm nâu.
- Eclipse: GLB không có vertex color, material gần như không có baseColorFactor trừ 2 phần kiếm tím (0.63,0.38,1.0 — màu thật). Còn lại tô tạm theo node: da đào (frame-body/head/hands), tóc tím sẫm, outfit chàm tím, phụ kiện tóc vàng, phần kiếm còn lại bạc.
- Lỗi thấy khi render: mesh `frame-body` của Eclipse có nhiều tam giác kéo dài bất thường quanh ngực/hông/đùi (điểm thì đúng hình, mặt nối xa). Preview lọc bỏ tam giác cạnh >6cm ở mesh này (tổng bỏ ~13k/344k tam giác) nên ảnh sạch hơn file thật; GLB gốc chưa sửa. Outfit `yoi-settings-2` chỉ gồm váy/cổ/tay áo, phần thân trên không có mesh outfit riêng trong GLB.
- Kiểm tra bằng mắt cả hai ảnh sau render: nhân vật chiếm khung, thấy rõ giáp/mũ lông/kiếm/khiên (Vespers) và tóc/mặt trống/outfit/kiếm tím (Kaguya). Mặt Kaguya vẫn trống mắt miệng như trong GLB.
