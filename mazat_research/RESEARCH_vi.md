# Mazat (maravillalabs/mazat) — nghiên cứu 2026-12-21

Nguồn: https://github.com/maravillalabs/mazat · https://mazat.maravilla.fun · docs start/edit/export/agents/license. Chi tiết quá trình ở LOG.md.

## Nó là gì
- Editor nhân vật 3D anime chạy trên trình duyệt (WebGL 2), bản desktop Windows/macOS (Python 3.10+), hoặc điều khiển bằng AI agent qua MCP/CLI (Node 22.12+).
- Repo tạo 2026-12-17, lúc nghiên cứu: 117 star, 29 fork, 15 commit, 7 release, MIT. Rất mới, chưa có cộng đồng kiểm chứng dài hạn.
- Tạo nhân vật từ template/new character: 3 style Anime (tỉ lệ đầy đủ) / Chibi / PS2; physique nam-nữ nhiều dáng; slider vai-tay/thân/chân; tóc ghép Front+Back, Length/Volume, đổi màu; quần áo Tops/Bottoms/Outfits nhuộm màu vải; shading Flat/Anime/Hoyo/Manga + chỉnh outline/cel threshold.
- Export VRM 1.0 rigged kèm texture/material/biểu cảm mặt hỗ trợ (blink, happy, khẩu hình aa/ih/ou/ee/oh). Lưu project sửa tiếp `.avatar.json`. Import được VRM 1.0 tự chứa nhưng control phụ thuộc rig/material gốc; wardrobe/body slider đầy đủ chỉ cho template/new character.
- Motion library + blink/expression timing chỉ là preview trong editor, không đóng gói thành animation trong VRM export; docs khuyên lấy chuyển động từ Mixamo/Kimodo/MotionBricks rồi retarget.
- Tích hợp Unity/Unreal/Godot/Three.js/Blender qua integration kit.

## Thư viện đi kèm (đếm cây file, 12.386 file)
- 12 template nhân vật; 125 `.vroidcustomitem` + 125 thumbnail; ~2.974 file pieces (tops/onepiece/shoes/bottoms/tóc/phụ kiện, gồm file phụ nên số món thật thấp hơn); 135 file motion preview; 30 tông da mặt + 30 tông da thân; 12 brow + 6 iris.
- Không thấy hanfu/kimono/kiếm/vũ khí theo tên file.

## Điểm mạnh thật cho Steven
1. Đúng bài toán cast: free, rigged sẵn, export VRM 1.0, nam+nữ, thương mại theo tuyên bố hãng không royalty/attribution. Khớp kiến trúc hybrid đã chốt: cảnh xa VRoid/VRM diễn thật, cận mặt asset 2D đẹp, cao trào pi-H3.
2. Agent-first: MCP/CLI tạo biến thể cast hàng loạt (một nhân vật → cả đội NPC đổi tóc/áo/màu) — đúng nhu cầu dàn cast phụ nhiều tập mà không tốn render AI.
3. Shading Hoyo/Anime + outline chỉnh được có thể khớp cảnh anime cel của skill vroid_anime_scene tốt hơn VRoid mặc định; cần test thật mới khẳng định.
4. Chạy browser, không chiếm molab GPU; tạo cast không đụng ngân sách render 2:1.

## Điểm yếu / rủi ro (khắt khe)
1. **Chưa giải quyết cận mặt.** Đây vẫn là họ mesh/texture kiểu VRoid; mốc cận mặt VRoid hiện tại tự chấm ~6/10, pi-H3 ~8,5/10. Chưa có bằng chứng Mazat vượt mốc đó; kỳ vọng 6–6,5/10 cận mặt, 7–7,5/10 cảnh xa/toàn thân — là ước lượng, chưa export/test thật.
2. **Nguồn gốc asset đáng ngờ.** Thư viện chứa `.vroidcustomitem`, thư mục `stock`, tên piece kiểu VRoid (Tops-Initial, SkinColor_Face_01...) nhưng trang license/credits không nhắc pixiv/VRoid. Tuyên bố MIT toàn repo + "fork và mở rộng thư viện asset" có thể vượt quyền họ có nếu asset trích từ VRoid Studio (pixiv cho dùng output thương mại nhưng không phải CC0 và hạn chế dựng character creator từ mesh của họ). Điều chỉnh cách dùng: dùng editor/export nhân vật cho video của mình như output VRoid; không fork/phát hành lại thư viện asset, không dựng tool tạo nhân vật thương mại từ nó khi chưa rõ quyền.
3. **Repo 4 ngày tuổi**: 15 commit, pull request bị tắt, rủi ro bỏ dự án/lỗi export chưa lộ. Không đặt pipeline phụ thuộc sống còn vào nó; export VRM ra giữ local là tài sản thật.
4. **Không có hanfu/kiếm**: nhân vật kiếm khách vẫn cần custom item của Steven hoặc làm trong Blender rồi import; import thì mất phần lớn control wardrobe.
5. **Không có animation đóng gói**: motion chỉ preview; vẫn cần UAL/Mixamo retarget như hiện tại. Chưa rõ 135 motion preview có xuất được không.
6. Chưa đo: triangle count, spring bone tóc/váy khi chạy/đấu kiếm, blendshape đủ lip-sync không, VRM export có nạp sạch vào tool chỉnh vị trí/engine hiện tại không.

## Kết luận
Đáng test, không đáng đổi pipeline. Giá trị lớn nhất là **máy đẻ cast phụ + biến thể trang phục/tóc/màu bằng agent, export VRM rigged free**, bổ sung đúng lớp cảnh xa của hybrid pilot. Không thay pi-H3 ở cận mặt/cao trào, không thay custom hanfu của Steven.

Test đề xuất (chưa chạy, chờ Steven duyệt vì cần chạy editor/export thật): tạo 1 nữ + 1 nam style Anime, export VRM, nạp vào tool/scene hiện tại, chụp cận mặt + toàn thân + pose đi/chạy, so thẳng với VRoid hiện tại và đo thời gian tạo 1 nhân vật. Tiêu chí đậu: cận mặt ≥6,5/10, toàn thân cảnh xa ≥7,5/10, export nạp sạch, spring bone không vỡ khi chạy.
