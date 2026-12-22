# Repo và bài X/Threads cùng chủ đề agent dựng nhân vật Blender

Ngày tìm: 2026-12-21. Phạm vi: agent/Codex/Claude dựng hoặc sửa nhân vật anime/stylized trong Blender từ character sheet/turnaround, gồm skill, MCP, pipeline image-to-3D + cleanup/rig và bài chia sẻ X/Threads. Chưa cài/chạy repo nào trong danh sách này.

## Kết luận chung

Chưa thấy repo nào chứng minh bấm nút là ra nhân vật anime toàn thân đẹp, rig sạch và giữ mặt khi quay. Mẫu số chung của các case trông tốt là: base mesh donor hoặc mesh image-to-3D thô -> agent sửa trong Blender -> render nhiều góc -> người/agent QA chấm và sửa nhiều vòng. Skill dựng quad native cho khả năng chỉnh sửa tốt nhất nhưng chậm và phụ thuộc mắt người; pipeline Tripo/TRELLIS nhanh hơn nhưng topology/mặt/tóc vẫn phải cứu.

## Nhóm gần nhất với Anime Character Studio

### 1. Nerolithos/anime-character-modeling-skill
https://github.com/Nerolithos/anime-character-modeling-skill

- Gần nhất về đầu ra: reference art -> Blender editable + GLB skinned + review plates; không cần Tripo/Hunyuan/API image-to-3D.
- Cách làm thực dụng hơn dựng từ số 0: lấy donor/base mesh có giấy phép rõ, giữ topology mặt, dựng tóc/thân/quần áo thành phần riêng, toon shading, eye/secondary bones, export GLB rồi re-import kiểm tra biểu cảm/pose/góc sáng.
- Case cuối tự báo 138.828 triangle, 57 morph target, 74 bone; đã test 21 pose đầu/cổ và 90 case mắt trên bản export.
- Yếu: mới tạo 2026-12-13, 2 commit, 4 star; repo không kèm reference/character asset/game harness, showcase là fan art phi thương mại ngoài MIT, smoke test chỉ là fixture trừu tượng. Muốn dùng phải tự có donor tốt.
- Đánh giá: ứng viên test số 1 nếu mục tiêu là nhân vật toàn thân dùng được, vì nó thừa nhận cần base tốt thay vì giả vờ agent nặn đẹp từ hư không.

### 2. Somiona/OpenVibeModel
https://github.com/Somiona/OpenVibeModel

- Bộ skill dựng nhân vật quad-mesh native trong Blender cho Claude Code/Codex/Cursor; tách head/face, body/wardrobe, rig/deform, review thẩm mỹ và review kỹ thuật.
- Case Snow có character sheet, topology đầu, biểu cảm và nhật ký sửa nhiều vòng với phản hồi người; code MIT, ví dụ CC BY-NC-SA 4.0.
- Lúc đọc: tạo 2026-12-14, 32 commit, 109 star.
- Yếu: kinh nghiệm sâu nhất là nhân vật kemono/thú; mặt anime người ít bằng chứng hơn. Quy trình nặng, cần Blender foreground/MCP và nhiều vòng duyệt; không phải máy sản xuất cast nhanh.
- Đánh giá: đáng học nhất về topology sạch + QC hai đường thẩm mỹ/kỹ thuật; test head-only cạnh Anime Character Studio.

### 3. TimothyVang/blender-character-skill
https://github.com/TimothyVang/blender-character-skill

- Skill theo từng stage blockout/sculpt/clothes/retopo/UV/hair/shading/rig/lighting + MCP server điều khiển Blender live, sculpt, chụp viewport, đo outline so với reference.
- Có route anime/VRM riêng, helper váy xếp ly, tóc ribbon, armature humanoid, secondary chain, eye look/ARKit keys, export GLB skin/morph; nhiều test kỹ thuật tự báo pass.
- Yếu: 0 star, root không thấy LICENSE; speed-sculpt tự thừa nhận chỉ là mannequin, mặt/tóc trước còn thô nếu chưa fit reference. E2E proof mặt trước IoU 0,9055, trượt ngưỡng likeness nghiêm 0,98; retopo scripted vẫn dùng voxel/lowpoly proxy.
- Đánh giá: sâu kỹ thuật và đo lường nhất, nhưng chưa chứng minh gu mặt đẹp.

### 4. ycwdjb599-hub/anime-character-studio
https://github.com/ycwdjb599-hub/anime-character-studio

- Repo gốc Steven gửi: mạnh nhất ở QC mặt painterly nhiều góc/holdout 45° và generator đầu tham số.
- Yếu hơn ba repo trên ở toàn thân/rig/export: thân và rig humanoid chủ yếu là chỉ dẫn cho agent tự dựng.

## Nhóm pipeline thực dụng / đầu ra dùng ngay hơn

### 5. Jee8825/3d-model-lab
https://github.com/Jee8825/3d-model-lab

- Pipeline thật trên Mac: concept -> Pixal3D/TRELLIS.2 local -> cleanup -> dựng lại body dưới giáp -> Rigify + weapon/cape/collision rig -> PBR bake -> GLB/FBX/UE5; có key sword arts, Mixamo retarget và QA joint limit/snap/blade-in-body.
- Repo chứa script/docs/research/final models/textures/renders khoảng 1,1 GB; code MIT, art/model/texture CC BY-NC 4.0.
- Yếu: case chính là hiệp sĩ giáp, không phải anime girl/hanfu; phụ thuộc Mac/Metal/MPFB/Rigify/UE, script gắn path project, .blend lớn không kèm.
- Đánh giá: đáng mổ nhất nếu Steven muốn đường image-to-3D -> rebuild -> rig vũ khí/áo choàng, thay vì native modeling thuần.

### 6. code-frames/codeframes-anime-3d-character
https://github.com/code-frames/codeframes-anime-3d-character

- Không tạo nhân vật; mang VRoid/VRM có sẵn vào Blender, 11 preset biểu cảm/diễn xuất, cel shading ba tông, rim/bloom, head turn/gaze chỉnh được, render portrait trong suốt để composite.
- MIT, mới 1 commit/6 star, production asset/wardrobe/hair animation không kèm.
- Đánh giá: dùng ngay nhất cho lớp cận mặt hybrid hiện tại; không giải quyết mặt VRoid gốc chỉ khoảng 6/10, nhưng diễn xuất/ánh sáng có thể kéo cảm giác lên.

### 7. CharlieDreemur/Anyone3D
https://github.com/CharlieDreemur/Anyone3D

- Portrait -> expression sheet -> starting mesh -> fit mặt, tách môi, dựng răng/lưỡi, shape keys smile/jawOpen, kiểm tra silhouette 35°/90°.
- MIT, 377 star/39 fork lúc đọc, có scene Sam tải về và demo 360° biểu cảm.
- Yếu: chỉ đầu, thiên digital human/photo; Tripo được khuyến nghị mạnh cho ảnh thật và case Sam dùng lại mesh Tripo có texture. Không phải anime toàn thân.
- Đánh giá: học kỹ thuật miệng/biểu cảm và expression sheet; không thay workflow nhân vật anime.

### 8. MAX-786/claude-3d-harness — reference-to-3d
https://github.com/max-786/claude-3d-harness/blob/HEAD/library/cc/reference-to-3d/SKILL.md

- Skill source-locked: reference sheet/orthographic views là hợp đồng, trích measurement/silhouette/UV, dựng Blender và chỉ export khi validation/overlay đạt ngưỡng.
- Harness tổng có 58 Blender skill, registry và MCP server; MIT theo trang tổng hợp.
- Yếu: generic logo/mascot/product/character, chưa thấy case anime đẹp độc lập; Windows test sâu hơn macOS/Linux.
- Đánh giá: lấy ý tưởng manifest + overlay gate cho QC, không kỳ vọng gu nhân vật.

### 9. codepawl/creator-generalist
https://github.com/codepawl/creator-generalist

- Bộ skill sản xuất 2D/3D rộng, có model-characters từ drawing/turnaround, sculpt, rig, animate, QA; demo turnaround -> low-poly anime character.
- MIT, 446 star/105 commit lúc đọc, hoạt động mạnh hơn nhiều repo mới.
- Yếu: quá rộng, thiên content/short/low-poly/kitbash; không chuyên cận mặt anime đẹp.
- Đánh giá: hộp công cụ sản xuất phụ, không phải ứng viên nhân vật chủ lực.

### 10. raising-heart/character-studio
https://github.com/raising-heart/character-studio

- Codex plugin low-poly: mannequin T-pose tái dùng, clothing/face/hair/motion, GLB export và Three.js effects; validation GLB/weight/joint khá kỹ.
- MIT, 8 commit/0 star lúc đọc.
- Yếu: house style faceted low-poly, mặt tĩnh, tay mitten, tóc cứng; tự thừa nhận không phải automatic reference conversion.
- Đánh giá: hợp cast xa/game/low-poly, loại khỏi bài toán cận mặt đẹp.

### 11. djeada/blender-mcp-server và DiegoArias32/blender-production-mcp
https://github.com/djeada/blender-mcp-server
https://github.com/DiegoArias32/blender-production-mcp

- Lớp công cụ MCP typed tools/recipes hoặc production workflow checkpoint/candidate/QA cho character, rig, animation, facial performance, mocap retarget.
- Yếu: là hạ tầng điều khiển Blender, không tự tạo gu mặt/nhân vật; chất lượng vẫn do agent + skill + reference quyết định.
- Đánh giá: chỉ xét khi dựng môi trường Blender cho Harbor, không xếp cùng nhóm character creator.

### 12. laxmimerit/Claude-Skills — character-image-to-3d
https://github.com/laxmimerit/Claude-Skills/blob/main/character-image-to-3d/SKILL.md

- Checklist dựng nhân vật Blender MCP theo stage, topology animation-safe, silhouette và checkpoint.
- Yếu: generic, ít bằng chứng case thật trong kết quả tìm được.
- Đánh giá: tham khảo checklist, ưu tiên thấp.

## Bài X / Threads đáng xem

### Hajime Tsui (@hajimetwi3) — Codex SVG & 3D Design + Blender -> VRM
Bài tổng hợp: https://ai-on-x.takushio2525.com/en/articles/20261213-codex-svg-3d-character-workflow/

- Từ tranh gốc tạo four-view sheet, dựng GLB/VRM trong Blender, vòng QA riêng luân phiên kiểm tra toàn thân và cận mặt, cuối convert triangle sang quad.
- Tác giả nói không biết modeling và không dùng TRELLIS/Tripo; một bản tổng hợp khác ghi claim khoảng 7 phút, nhưng bài workflow cũng cảnh báo review loop tốn thời gian.
- Yếu: chỉ video của tác giả, chưa test độc lập; không rõ VRM export bằng add-on nào, miệng/quần áo/motion để vòng sau.
- Đánh giá: case X gần nhất với ý tưởng character sheet -> VRM bằng agent, nhưng số 7 phút chưa đáng tin như thời gian tới nhân vật dùng sản xuất.

### @hsu_wenyen — Threads, character sheet chibi -> Blender
https://www.threads.com/@hsu_wenyen/post/Dg3sFzuivlh

- Video cho thấy đưa sheet 4 góc vào Codex, kết quả model chibi trong Blender quay 360°, caption tiếng Trung gợi ý có thể thay Tripo.
- Yếu: chibi đơn giản, không thấy rig/biểu cảm/topology/thời gian thật; claim khớp reference chưa kiểm chứng.
- Đánh giá: xem để biết trần demo dễ; không suy ra làm được nữ kiếm khách chi tiết.

### @0xKense1 — X, Tripo + Claude + Blender samurai/game hero
Bản tổng hợp: https://data.openchamber.dev/opus-5-5-videos/v/0xkense1-2131034023019303040
Threads repost/list tool: https://www.threads.com/@buiduc5520/post/DgdBIFjHVnI

- Samurai tự báo 168 bone, 43 phần giáp, 29 spring chain; case hero khác dùng 4 agent khoảng 40 phút để sửa tay 6 ngón, rig và chép sword swing/guard idle.
- Chuỗi tool gồm Tripo, Blender MCP/Skills, mesh cleanup, GameRig/weight transfer, animation retargeting, Wiggle, bake/export.
- Yếu: mesh gốc từ Tripo, không phải native modeling; số phút/bone là tự báo, chưa thấy cận mặt anime và độ bền khi diễn dài.
- Đánh giá: bằng chứng thực dụng nhất cho đường image-to-3D + agent cleanup/rig/animation.

### @gongosam.ai — Threads, Hollow Warden
https://www.threads.com/@gongosam.ai/post/DgOyko7pKRx

- Claude Code + Blender cleanup mesh Tripo 395.358 -> 80.000 triangle, skeleton 129 bone, 78 cloth bone cho áo choàng/tay áo/dây chuyền.
- Yếu: nhân vật ma trùm đầu giấu mặt/tóc, không chứng minh anime face/hair.
- Đánh giá: học cleanup/rig vải/phụ kiện, không học mặt.

### Connta_FN — X, Claude + Blender tóc anime
Bản tổng hợp: https://ai3dhot.com/en/story/560e33d9-3c5c-4025-8156-45f59ce9e478

- Tiến độ dựng nhân vật anime, phần tóc đã xong; tác giả nói ép model sinh hair tuft rất khó.
- Yếu: chỉ progress post, không workflow/số đo kiểm chứng.
- Đánh giá: tín hiệu thật là tóc vẫn là nút thắt, khớp với các repo native.

### Zenn — base body + hair bằng AI × Blender
https://zenn.dev/yy7613/articles/c150ef962ccc1f?locale=en

- Ghi chép dài dựng đầu/thân anime game base bằng Claude Code headless, MPFB2 cho thân dưới cổ, prototype tóc bằng strand/clump, kiểm tra silhouette/intersection và part library tóc/quần áo.
- Bài học quan trọng: metric hình học pass vẫn có thể nhìn sai; tóc dài từng thành “rèm xẻ” và phải thiết kế lại.
- Đánh giá: bài đọc sâu nhất về tóc/base body, đáng đọc trước khi test native modeling.

### Zenn — Muse room + Claude Code character
https://zenn.dev/toridelaw/articles/muse-3d-room-claudecode?locale=en

- Nhân vật chibi dựng riêng bằng Claude Code + Blender headless khoảng 6 giờ, 9 vòng sửa chỉ riêng modeling; bài học chính là chất lượng hình và độ giống là hai bài toán khác nhau.
- Đánh giá: số liệu tỉnh táo để đối chiếu claim 7 phút/40 phút trên X.

## Thứ tự test đề xuất cho Steven

1. **Nerolithos donor workflow** cho một nhân vật toàn thân: dùng base/VRM tốt nhất hiện có làm donor, cổng kiểm tra GLB re-import + biểu cảm + pose kiếm.
2. **OpenVibeModel vs Anime Character Studio head-only** cùng một character sheet: chấm mặt 0/30/45/60/90, tóc, blink/smile/talk và thời gian/token.
3. **code-frames trên VRoid hiện tại** để lấy ngay lớp diễn cận mặt hybrid, không chờ nhân vật mới.
4. **Jee8825 pipeline** chỉ khi quyết định đi đường image-to-3D local + rebuild/rig vũ khí, vì chi phí môi trường cao hơn.
