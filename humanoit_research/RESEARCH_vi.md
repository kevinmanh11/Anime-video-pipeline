# Nghiên cứu repo Humanoit — 2026-12-22

Repo: https://github.com/azakhary/humanoit · Editor hosted: https://humanoit.dev/
Kiểm tra lúc 17:44–17:47 Asia/Bangkok: tạo 2026-12-15, 6.524 sao, 941 fork, 244 commit, 0 release chính thức, HEAD c00e220. Tác giả Avetis Zakharyan, phát triển rất nhanh, nhiều commit ghi co-author Claude.

## Kết luận thẳng

**Đáng test 30 phút, không đáng thay pipeline hiện tại.** Humanoit là editor nhân vật 3D trên trình duyệt mạnh thật (nặn body/mặt, tóc sợi, may quần áo theo rập, rig + export GLB/FBX, điều khiển bằng MCP cho agent), nhưng với tiêu chí của Steven nó gãy ở 4 chỗ:

1. **Mặt anime không xuất ra được.** Đầu anime minh họa + tóc gom lọn chỉ là hiệu ứng preview trong editor; GLB/OBJ xuất ra dùng đầu người thật bên dưới (docs/editor.md mục Change the renderer, skills/humanoit-stylization). Chỉ ảnh PNG chụp viewport mới giữ được mặt anime. Nghĩa là không mang nhân vật anime này sang Three.js/Blender diễn tiếp được như VRoid/Mazat.
2. **Chỉ có nhân vật nữ.** Hai template duy nhất: Petite và Anime, cả hai nữ. Không có body nam; issue #71 ghi chỉnh Masculine tối đa + cao 178cm vẫn ra mặt trẻ androgynous, thư viện không có đồ nam và tóc nam ngắn.
3. **Không có hanfu/kiếm, và rập may chưa làm được tay áo.** Quần áo sẵn là đồ nữ hiện đại/gothic (váy plaid, crop top, hoodie, moto jacket, boots...). Editor có may rập 2D + mô phỏng vải, nhưng issue #73: panel tay áo không đặt được lên tay, bake lỗi — tay áo rộng hanfu đúng chỗ gãy này.
4. **Clone repo về không chạy được nhân vật.** Code MIT nhưng dữ liệu nhân vật/rig/texture là của Epic MetaHuman, nằm trong private asset directory không có trong repo (issue #58, #59 còn mở). Muốn dùng phải vào humanoit.dev (tải ~83MB dữ liệu nhân vật lần đầu, cache trình duyệt) hoặc có pack riêng. Mất trang hosted là mất đường dùng.

## Đã kiểm chứng bằng mắt (editor hosted v1.2, 17:45–17:47)

- Vào thẳng không đăng ký, không bắt cài Companion cho việc cơ bản. Load xong trong khoảng 1–2 phút. Có lỗi toast IndexedDB lặp lại nhưng không chặn thao tác.
- Template Anime: nữ tóc bạc dài mái bằng, mắt tím lớn, má hồng, mũi/miệng rất nhỏ, váy plaid đen ngắn, choker + dây chuyền thánh giá, boots đen. Cận mặt được mô tả sạch kiểu cel/toon, iris chi tiết, mi rõ. Lưu ý: Harbor chưa tự soi ảnh full-size (trình duyệt không trả file ảnh), phần này dựa trên báo cáo phiên test, chưa chấm điểm mặt chắc chắn.
- Thư viện quần áo hosted nhiều hơn code starter trong repo: thêm Dark Uniform Dress, Lace Gothic Dress, Dark Halter Dress, Plaid Ruffle Dress, sheer blouse, mini skirt... vẫn toàn đồ nữ tối màu hiện đại/gothic.
- Animation built-in chỉ có **Idle 45,3 giây** + preview Footsie Standing. Không có walk/run/emote. Có nút **Import GLB, FBX** cho motion ngoài — chất lượng retarget chưa test.
- Export phong phú hơn tài liệu ghi: preset Unreal 5.8 (FBX MetaHuman + DNA), Unity (GLB humanoid), Blender (GLB rig), Web/glTF, USDZ, Custom; kèm morphs, face controls ARKit 52, tóc dạng cards, quần áo, texture PBR, animation Idle. Chưa bấm export thật nên chưa kiểm GLB.
- Dialog điều khoản trong export ghi rõ: export MetaHuman chịu điều khoản Epic, nhân vật MetaHuman chỉ dùng với Unreal Engine.

## Điểm mạnh thật

- Nặn body/mặt tham số rất sâu: proportions, local contours, sculpt mặt, biểu cảm blink/gaze/smile/jaw, mắt dõi theo điểm, tay/chân chi tiết tới mức mô phỏng cơ bắp chân. Vượt xa VRoid về độ chỉnh hình thể.
- Tóc sợi thật (Shadow Blonde 20.000 sợi), nhuộm streak, chỉnh từng lọn; quần áo may theo rập 2D, nhuộm màu, xếp lớp, bake drape bằng solver NeDO qua Companion.
- Rig xuất được: issue #84 xác nhận người dùng thật mang sang UE thấy 52 bone track + 51 morph, blink/gaze chạy. Nhưng vật liệu mắt/da/tóc sang engine khác phẳng hơn editor rõ rệt, hiệu ứng shader nằm lại trong editor.
- MCP cho agent điều khiển editor (inspect, set controls, capture, design hair, set pattern, bake garment, save project) + wizard dựng nhân vật từ ảnh tham chiếu. Đây là điểm khác biệt lớn nhất so với VRoid/Mazat. Hạn chế: MCP chạy local cùng máy với tab editor, Harbor trong Muse không pair thẳng vào máy Steven được; Harbor chỉ lái được qua trình duyệt cloud bằng click, hoặc Steven chạy MCP client local.
- Fit body theo bản vẽ front/side/back (Drawings + Auto Align) — hợp việc dựng nhân vật theo character sheet.

## Giấy phép — đọc kỹ trước khi dùng cho phim

- MIT chỉ phủ code, tài liệu và 3 texture Soft Porcelain. Model nhân vật, rig, texture còn lại theo điều khoản Epic/Unreal; export MetaHuman chỉ dùng với Unreal Engine theo dialog trong editor.
- Issue #78 hỏi dùng nhân vật export trong game Unity WebGL thương mại có được không — chưa có trả lời chốt từ tác giả. SAFE-Hair (tóc từ ảnh) chỉ nghiên cứu phi thương mại nội bộ.
- Steven từng nói bỏ qua giấy phép khi xếp hạng model video; với asset nhân vật mang vào phim dài hạn thì đây là rủi ro thật, không phải thủ tục.

## So với đường hiện tại

| Tiêu chí | Humanoit | VRoid/VRM | Mazat | pi-H3 |
|---|---|---|---|---|
| Mặt anime cận | Đẹp trong editor, mất khi export mesh | ~6/10, mang đi được | ~6,5/10, mang đi được | ~8,5/10 |
| Nam + nữ | Chỉ nữ | Cả hai | Cả hai | Cả hai |
| Thay quần áo | Rất mạnh, đồ nữ hiện đại, chưa tay áo | Có, hanfu tự làm | 320 món nữ/314 món nam, có robe/qipao | Theo prompt/ảnh khóa |
| Rig/animation | Rig tốt, motion built-in chỉ Idle, import FBX/GLB chưa test | Rig sẵn, motion bank dùng được | Rig sẵn | Không cần rig |
| Chạy local/offline | Không, phụ thuộc hosted + pack Epic | Studio Win/Mac | Export VRM dùng local | molab |
| Agent điều khiển | MCP sâu | Không | Không | Qua notebook |

## Vai trò hợp lý nếu dùng

- **Máy dựng khóa pose/mặt nữ anime chụp PNG** cho pi-H3/LTX khóa đầu-cuối, khi cần mặt nhất quán hơn ảnh AI vẽ lại — với điều kiện chấp nhận một thiết kế đầu anime duy nhất cho mọi nhân vật nữ và đồ hiện đại/gothic.
- **Phòng may quần áo nữ hiện đại** và fit body theo character sheet, xuất GLB cho cảnh xa/hybrid nếu chấp nhận mặt người thật dưới lớp anime.
- Không dùng làm cast chính nam/nữ, không dùng cho hanfu đấu kiếm, không thay Mazat/VRoid.

## Cổng test đề xuất (30 phút, chưa chạy)

1. Trên humanoit.dev mở Anime, đổi 3 outfit, chụp PNG toàn thân + cận mặt + nghiêng 45°.
2. Export GLB preset Web (Steven duyệt điều khoản nếu dialog hiện), Harbor kiểm bones/morphs/material và render Three.js so mặt với ảnh editor.
3. Import một FBX motion kiếm từ motion bank, xem retarget có vỡ vai/cổ tay không.
Đậu cả 3 mới tính tiếp; gãy ở bước 2 thì chỉ giữ vai trò chụp PNG khóa.

## Nguồn đã đọc

README.md, LICENSES.md, docs/editor.md, docs/packages.md, docs/browser-and-mcp.md, docs/companion.md, src/content/starter.js, src/content/body-presets.js, src/content/night.js, skills/humanoit-stylization/SKILL.md (bản sao trong thư mục này); issue #58, #59, #65, #71, #73, #78, #84; phiên test editor hosted 2026-12-22 17:45–17:47.

## Kết quả cổng test 3 bước (2026-12-22 17:51–18:12)

Ảnh trong `clips/` v01–v06, Harbor đã tự soi full-size.

- **Bước 1 — outfit/góc: đậu một phần.** PNG mặc định, cận mặt, góc 3/4 lấy được ở 1070×759. Cận mặt tự chấm **~7,5/10**: mắt tím sạch, má hồng, nhưng miệng chỉ là vạch mờ, mũi chấm, trán cao, tóc sợi realistic màu tro chứ không phải lọn anime; hơn VRoid ~6, thua pi-H3/tranh vẽ ~8,5. Góc 3/4 mặt yếu hơn chính diện. Outfit Midnight mặc được fit sạch nhưng chụp PNG sau khi đổi outfit làm trắng viewport cả 3 lần thử — bug tái lập được, outfit thứ 3 không chụp được.
- **Bước 2 — export GLB: chưa kiểm được file.** UI export đổi giữa phiên (site deploy trực tiếp): không còn preset Web, thay bằng Game-ready GLB 52 bones/51 facial controls. Điều khoản hiện trong dialog tốt hơn lo ngại ban đầu: được dùng export trong project của mình kể cả thương mại, cấm phân phối lại raw data/mesh/texture/rig và cấm dựng thư viện nhân vật cạnh tranh. Export chạy xong trong trình duyệt nhưng không bắt được file tải về sau 3 lần, nên chưa kiểm bones/morphs/material và chưa render Three.js so mặt. Đây là phần còn nợ của cổng.
- **Bước 3 — import Sword_slash: retarget khớp đậu, diễn xuất rớt.** Import GLB không lỗi, không dialog mapping, bake ~75 giây. Khớp vai/khuỷu/cổ tay không xoắn, mặt vẫn anime khi chuyển động. Nhưng tay mở phẳng xòe ngón ở đỉnh chém nên gắn kiếm vào sẽ sai grip, cả hai chân rời sàn ở frame 28, pose đọc như ngã/múa chứ không có lực chém. Muốn dùng phải khóa ngón tay cầm kiếm + sửa root/grounding.

**Phán quyết sau test:** giữ vai trò hẹp như đã kết luận — chụp khóa mặt/pose nữ anime hiện đại cho pi-H3/LTX ở mức 7,5/10, may đồ nữ, thử motion nhanh. Không nâng lên cast chính. Phần nợ duy nhất đáng làm nốt là lấy file GLB thật để kiểm mặt mesh xuất ra, vì đó là điểm gãy lý thuyết lớn nhất chưa đo bằng file.
