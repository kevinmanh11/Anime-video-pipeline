# Cơ chế Live2D kiểu Rice Glassfield và repo/công cụ tạo nhân vật mới đi lại/hành động góc ngang

Ngày nghiên cứu: 2026-12-28. Ký hiệu bằng chứng: **[Chạy thật]** = có demo/repo/bài hands-on độc lập cho thấy chạy; **[Hãng/repo tuyên bố]** = tài liệu chính thức/README; **[Suy luận]** = kết luận kỹ thuật/ước lượng của báo cáo, chưa đo trực tiếp. Hầu hết nguồn đọc qua web index ngày 2026-12-28 (`index`), trang Rice mở trực tiếp cùng ngày.

## Summary — kết luận thẳng

1. **Rice không phải “nhân vật đi bộ sẵn”.** Live2D chính thức mô tả Rice là mẫu học Extension Interpolation + Inverted Mask, mặt nghiêng kiểu fighting game, dùng vòng triệu hồi xoay bằng Warp Deformer và inverted mask cho tóc mái che mắt/ngọn lửa; danh sách tính năng có Motion/Glue/Clipping+Reversed Mask/Blend Shape/Extended Interpolation/Skinning/Physics, file `.cmo3/.can3` và runtime `.moc3/.motion3.json/.physics3.json` [Hãng tuyên bố] https://www.live2d.com/en/learn/sample/rice-glassfield/ . Trang này **không xác nhận con số 96 parameters** trong đề bài và không liệt kê walk cycle; đừng dùng “96” như số đã kiểm chứng nếu chưa đếm trong file `.cmo3/.cdi3.json` của đúng phiên bản tải về.
2. **Muốn nhân vật anime tỉ lệ thường đi/hành động góc ngang cho phim local, ngân sách rất thấp: xương cut-out (DragonBones/Godot Skeleton2D/AnimeEffects/Tahoma2D) thực tế hơn parameter-puppet thuần Live2D/Inochi.** Live2D/Inochi mạnh ở mặt, tóc, váy, biến dạng mềm và idle/talk; đi bộ cần khóa chân chạm đất (foot plant), đổi thứ tự vẽ chân xa/gần, gập gối/hông đúng pha — không có IK/foot-lock gốc trong Cubism/Inochi nên phải key tay từng parameter [Suy luận từ cơ chế ở mục 1].
3. **Trong 3 phương án đề bài yêu cầu xếp hạng:** (c) Spine/DragonBones thắng về đi/hành động; (b) Inochi2D thắng về miễn phí/Linux/giấy phép nhưng editor đang chuyển hệ 0.9 và walk đau; (a) Cubism thắng chất lượng deformer/physics/mặt nhưng Editor không có Linux, bản FREE bị khóa 30 parameters nên không đủ kiểu Rice+walk, phải thuê PRO indie.
4. **Auto-rig 2026 đã tiến xa nhưng chưa có “một ảnh → nhân vật ngang đi/đánh dùng ngay”.** See-through chỉ ra PSD tách lớp; Anime2.5DRig chỉ rig avatar chính diện trong browser, không xuất `.moc3`; PSD2Live/Auto_Vtb và kirie tuyên bố xuất `.cmo3/.moc3` cho model chính diện/VTuber, còn rất mới, chưa thấy chứng minh độc lập cho walk góc ngang [Chạy thật một phần + repo tuyên bố, mục 3].
5. **Không tìm thấy pack Live2D góc ngang có walk/attack thật + giấy phép rõ ràng trên nizima ACTION/BOOTH/itch/GitHub trong phạm vi rà soát này.** Có sprite pack đi/đánh thật trên itch nhưng là pixel/sprite, không phải Live2D tỉ lệ anime mềm như Rice (mục 6).

## Findings

### 1. Cơ chế Rice Glassfield / Live2D Cubism

**Chuỗi tạo model [Hãng tuyên bố]:** PSD tách lớp → mỗi lớp thành **ArtMesh** có lưới tam giác → ArtMesh đặt trong **Warp Deformer** (lồng Bézier bóp/uốn) hoặc **Rotation Deformer** (trục xoay như khớp) → deformer/ArtMesh gắn **Parameter** với các **Keyform** tại giá trị parameter (vd -30/0/+30), runtime nội suy giữa keyform → **Physics** là con lắc: parameter đầu vào (góc đầu/thân) lái parameter đầu ra (tóc/váy đung đưa) → **Motion** (`.motion3.json`/timeline `.can3`) là đường cong giá trị parameter theo thời gian. Tài liệu hãng: ArtMesh/deformer/parameter/keyform https://docs.live2d.com/4.2/en/cubism-editor-tutorials/figure/ và https://docs.live2d.com/4.2/en/cubism-editor-manual/deformer/ ; physics nhóm đầu vào/đầu ra/con lắc https://docs.live2d.com/4.2/en/cubism-editor-manual/physics-operation/ và https://docs.live2d.com/4.2/en/cubism-editor-manual/physical-operation-setting/ .

Vai trò từng tính năng Rice dùng:

| Tính năng | Làm gì | Ý nghĩa cho nhân vật ngang |
|---|---|---|
| Extension/Extended Interpolation | Nội suy keyform theo đường cong thay vì thẳng, tránh co rút texture khi xoay/lắc; Rice dùng xoay Warp Deformer vòng triệu hồi [Hãng] https://docs.live2d.com/4.2/en/cubism-editor-manual/new-function4-0/ , https://www.live2d.com/en/learn/sample/rice-glassfield/ | Tóc/váy/đuôi/vũ khí vung đỡ “xẹp” hơn; không tạo khớp chân |
| Inverted/Reversed Mask | Đảo clipping mask: vùng mask trở thành vùng bị khoét/ẩn; Rice nhìn xuyên tóc mái che mắt, lửa nhấp nháy [Hãng] https://docs.live2d.com/4.2/en/cubism-editor-manual/invert-mask/ | Giấu phần chân/tay xa khi chồng lớp, tóc trong suốt; tốn mask texture, cần SDK ≥4.0 |
| Skinning | Nhiều Rotation Deformer trên một ArtMesh; mesh tự tách ở giữa các deformer và Glue lại, cho uốn mềm như tóc/dây [Hãng] https://docs.live2d.com/en/cubism-editor-manual/skinning/ | Gần nhất với “xương mềm” cho tóc/đuôi/tay áo; hãng tự ghi chưa phải skinning tự do kiểu 3D |
| Blend Shape | Parameter cộng “hiệu hình” 0→1 lên ArtMesh/Warp/Rotation/opacity/draw order/màu, tránh nhân tổ hợp keyform [Hãng] https://docs.live2d.com/en/cubism-editor-manual/blend-shape/ | Thêm biểu cảm/pose phụ (nắm tay, váy phồng, mắt nhắm) mà không nhân lưới keyform |
| Multiply/Screen color + Blend Mode | Nhân màu làm tối (bóng), screen làm sáng (lửa/phát sáng), gắn theo keyform/blend shape [Hãng] https://docs.live2d.com/en/cubism-editor-manual/blend-mode/ | Chân xa tối hơn, hiệu ứng chiêu; không thay được vẽ underlayer |
| Glue | Dán đỉnh hai ArtMesh để khớp nối không hở khi biến dạng [Hãng, trong trang Rice/skinning] | Khớp cổ tay/cổ chân/váy; sai glue gây kéo méo |

**Giới hạn cốt lõi cho đi/hành động toàn thân [Suy luận]:**
- Đây là **morph 2D theo parameter**, không phải skeleton có IK, constraint độ dài xương, foot IK hay va chạm mặt đất. Rotation Deformer xoay được đùi/cẳng, nhưng vị trí bàn chân là kết quả phụ của chuỗi góc; muốn chân chạm đất không trượt phải tự giải/tự key nghịch đảo bằng tay.
- **Không có thông tin mặt sau/3D thật.** Mẫu chính diện vẽ đối xứng hai mắt/hai chân nhìn trước; xoay parameter chỉ bóp mesh giả 3D trong biên độ nhỏ, không sinh được profile, chân trước/sau chồng nhau, tay vung qua thân. Vì vậy mẫu chính diện “không đi được” không phải vì thiếu motion, mà vì **thiếu tranh tách lớp ở góc ngang** (underlayer, chân xa, khớp gập).
- Rice đã vẽ góc ngang nên pose/action tại chỗ khả thi, nhưng mẫu được làm để dạy extension interpolation + inverted mask cho game app, không phải bộ locomotion: không có bằng chứng walk/run/jump cycle, foot plant, đổi draw-order theo pha bước trong trang chính thức. Muốn Rice đi phải **rig thêm** parameter chân/tay/hông + vẽ bổ sung phần bị váy/thân che, rồi tự animate; `.moc3` runtime không sửa rig được, cần `.cmo3` + Cubism PRO nếu vượt giới hạn FREE (trang Rice ghi mở file PRO bằng FREE thì không lưu/export được).
- Tổ hợp parameter nhân nhau: đầu X×Y×Z, thân, tay, chân, váy, tóc… dễ bùng keyform; blend shape giảm nhưng không xóa. Đây là lý do model VTuber chính diện tốn công và walk toàn thân càng tốn.

### 2. Repo/công cụ cùng cơ chế — bảng xếp hạng

Tiêu chí chấm cho nhu cầu phim local: miễn phí, tạo nhân vật mới từ PSD, đi/hành động ngang, render hàng loạt/headless, giấy phép thương mại nhỏ, Linux.

| Hạng cho mục tiêu này | Công cụ | Tạo mới từ PSD? / chỉ phát lại? | Giấy phép & nền tảng | Bảo trì gần nhất thấy được | Physics tóc/váy | Walk/action ngang |
|---|---|---|---|---|---|---|
| 1 (xương, miễn phí) | **DragonBones + runtime / LoongBones kế nhiệm** | Editor xương+mesh+IK tạo mới; runtime chỉ phát | Runtime MIT; editor cũ miễn phí nhưng portal/desktop Pro không còn cập nhật tích cực, đội chuyển sang LoongBones web [index] https://github.com/DragonBones/DragonBonesJS , https://www.blog.udonis.co/mobile-marketing/mobile-games/game-development-tools | DragonBonesJS còn push 2026-12 theo index GitHub; editor là rủi ro chính | Yếu/không phải physics con lắc chuẩn; làm tay/spring phụ | **Tốt**: bone/IK/mesh, clip idle/walk/attack riêng |
| 1b (ngoài danh sách, rất đáng cân nhắc) | **Godot Skeleton2D+Polygon2D** | Tạo mới trong Godot, mesh weights, AnimationPlayer | MIT, Linux/Win/mac, headless render khả thi | Godot còn phát triển; IK 2D còn experimental theo nguồn phụ https://t1k.the1studio.org/skills/t1k-godot-base-skeleton2d/ | Tự viết spring/verlet hoặc key tay | **Tốt** nếu tự giải IK 2 xương cho chân; render frame bằng engine |
| 2 (deformer mở) | **Inochi2D: Creator/Session/SDK** | Creator rig mới từ PSD (import PSD còn WIP, blend/hidden layer có thể sai); Session phát/tracking; SDK nhúng | BSD-2-Clause, không phí giấy phép, Linux/Win/mac; format `.inx` project sửa được / `.inp` puppet đóng gói, **không tương thích Live2D** [Hãng/repo] https://github.com/inochi2d/inochi2d-docs/blob/HEAD/docs/source/inochi2d/faq.rst | Stable Creator 0.8.6 (2024-09), push thấy 2025-06; SDK 0.9 overhaul lớn đang làm, Creator/Session đổi renderer Vulkan/Metal [repo] https://github.com/Inochi2D/inochi-creator/releases , https://store.steampowered.com/news/app/2108550/view/528748782770193873 | Có SimplePhysics con lắc/spring lái parameter [repo phụ] https://github.com/huskysis/bevy_inochi2d/blob/HEAD/README.md | Được về nguyên tắc bằng parameter/animation (từ 0.8 lưu animation trong model), nhưng không IK/foot-lock; walk key tay đau như Live2D |
| 3 (phim trực tiếp) | **AnimeEffects** | Tạo mới: import PSD/ORA, mesh deformation + keyframe timeline; không runtime game | GPL-3.0, Win/mac/Linux AppImage [repo] https://github.com/hidefuku/AnimeEffects | Cộng đồng AnimeEffectsDevs, v1.7 2025-08, stable v1.7.1 theo README fork; export MP4/WebM/GIF/PNG sequence qua FFmpeg https://yukusai.itch.io/animeeffects/devlog/1002080/v17-has-been-released | Không physics tự động đáng kể; key tay | **Khá cho phim**: pose/key từng frame, xuất video thẳng; tái dùng rig kém hơn xương |
| 4 | **Tahoma2D / OpenToonz** | Tạo mới cut-out hierarchy + Plastic tool mesh+skeleton trên một tranh | BSD, thương mại tự do; Tahoma2D có Linux, OpenToonz bản chính thức thiên Win/mac (Linux tự build) [index] https://www.star-beast.com/guides/free-animation-software.html | Tahoma2D 1.6.3 (2026-09), OpenToonz 1.8.0 (2026-06) theo nguồn tổng hợp trên | Không physics tóc tự động; Plastic uốn mềm https://tahoma2d.readthedocs.io/en/latest/create_animations_using_plastic_tool.html | Khá cho phim frame-by-frame/cut-out; rig tái dùng vừa, học xsheet nặng |
| 5 | **Synfig Studio** | Tạo mới vector/cut-out PNG, skeleton bones weighted | GPL-3, Win/mac/Linux | 1.5.5 (2026-03) theo nguồn tổng hợp trên | Không physics con lắc; tween/bone | Được nhưng UI/bone workflow cũ, mesh raster yếu hơn Spine/DragonBones https://wiki.synfig.org/Skeleton_Layer |
| 6 (trả phí tốt nhất cho xương) | **Spine** | Tạo mới xương/mesh/weights/IK/physics constraint (Pro) | Essential $69 không mesh/IK; Professional $379 một lần, Enterprise khi doanh thu ≥$500k; runtime cần giấy phép editor [index] https://charmotion.app/guides/spine-vs-rive | Còn phát triển (4.2 physics, 4.3 sliders theo nguồn trên) | Physics constraint từ 4.2 (Pro) | **Tốt nhất** walk/attack, skins đổi đồ/vũ khí, CLI export |
| 7 | **Moho** | Tạo mới bone/Smart Bones, import PSD | Debut $59.99 (PSD ≤10 lớp, giới hạn), Pro $399.99 một lần; Win/mac, không Linux chính thức [index] https://keenverdict.com/review/moho-debut | Moho 14.x còn cập nhật 2026 | Pro có physics/particles | Rất tốt cho phim rigged, nhưng giá Pro + không Linux |
| 8 | **Creature** | Tạo mới bone/mesh motors, procedural walk, mocap transfer | Basic $50, Pro upgrade $99, Enterprise $800; Win/mac thiên game [index] https://creature.kestrelmoon.com/more_info_2.html | Còn bán/cập nhật AI walk theo trang hãng; cộng đồng nhỏ | Bend physics/wind/soft-body motors [Hãng] | Walk procedural là điểm mạnh tuyên bố; rủi ro học cụ + format/runtime riêng |
| 9 | **E-mote (M2)** | Chủ yếu template/license B2B, Free Movie Maker PSD→video; không phải OSS | Proprietary, Windows/WebGL; SDK trả phí theo giấy phép, bản free hạn chế thương mại theo nguồn cũ https://mtwo.co.jp/en/blog/2012/12/15/e-mote-licence/ | Không thấy release công khai gần cho indie | Parameter động kiểu Live2D | Chính diện/standing picture; không khuyến nghị cho ngân sách thấp/Linux |
| — | **kirie** | Không phải editor deformer; pipeline agent tạo model Live2D từ 1 ảnh (mục 3) | MIT, Python | Repo tạo 2026-12, cực mới https://github.com/Francesco149/kirie | Kế thừa model xuất ra | Chưa chứng minh walk ngang |

**Phân biệt tạo mới vs phát lại:** Cubism Editor/Inochi Creator/Spine/DragonBones editor/AnimeEffects/Tahoma2D/Synfig/Moho/Creature tạo nhân vật mới. Cubism SDK, pixi-live2d-display, live2d-py, Inochi Session/SDK, Spine/DragonBones runtime chỉ phát lại model đã rig. nizima ACTION là editor video key parameter trên `.moc3` có sẵn, không tạo rig từ PSD.

### 3. Tự động hoá tạo rig

| Công cụ | Đầu vào → đầu ra thật | GPU/chi phí | Mức chứng minh & giới hạn |
|---|---|---|---|
| **See-through** (SIGGRAPH 2026) https://github.com/shitagaki-lab/see-through | 1 ảnh anime → PSD tới ~23 lớp ngữ nghĩa + inpaint phần bị che + thứ tự vẽ. **Không rig, không `.moc3`** | Mặc định 1280px cần ~12–16GB VRAM; offload ~10GB; NF4/block-swap ~8GB [repo] ; HF Space ZeroGPU 1–2 lần/ngày theo README | **[Chạy thật]** bài hands-on độc lập ra PSD 23 lớp nhưng kết luận “bản nháp PSD tự động”, vẫn phải gộp/tách/đặt tên/vẽ phần chuyển động rồi rig tay https://lilting.ch/en/articles/see-through-anime-layer-decomposition . Code Apache-2.0; weights có điều khoản riêng (OpenRAIL++ theo repo phụ) — kiểm tra trước khi bán dịch vụ. Thiên chính diện; góc ngang/profile và chân chồng nhau chưa chứng minh |
| **Anime2.5DRig** (852wa/hakoniwa) | PSD tách lớp đúng naming → avatar browser tự mesh/blink/lip-sync/hair physics/head-turn giả 3D. **Không xuất `.moc3/.cmo3/Inochi`** | Không GPU, chạy client-side WebGL, MIT | **[Chạy thật]** nhiều repo vendoring/dùng lại runtime MIT và demo PSD→động ngay https://www.miaainow.com/en/ai-live2d/ , https://github.com/shinshin86/still2rig-psd . Chỉ chính diện/idle-talk; không walk |
| **PSD2Live / Auto_Vtb_beta** | PSD tách lớp → tuyên bố tự mesh/deformer/physics/idle và xuất `.cmo3` sửa được + `.moc3` runtime, có CLI/MCP | GPL-3.0 theo nguồn tổng hợp; Windows/macOS build, Java; không cần GPU cho rig | **[Repo tuyên bố + dấu hiệu dùng thật]** README mô tả pipeline đầy đủ https://github.com/ltwtlol/auto_vtb_beta/blob/HEAD/README_en.md ; bài tổng hợp ghi ví dụ “not hand-fixed”, xuất moc3 vào VTube Studio https://stringers.io/en/news/github-tsunehimatoi_psd2live.html . Chưa kiểm chứng độc lập trong nghiên cứu này về chất lượng, tính hợp lệ format với mọi SDK, và **không có bằng chứng walk góc ngang**; preset là mặt/thân chính diện, gập gối tuyên bố không đồng nghĩa locomotion |
| **kirie** | 1 ảnh + coding agent + image model → tuyên bố `.moc3` + project sửa được + PSD + trang camera | MIT; image model ~$3–8/nhân vật hoặc GPU local ~10GB theo repo/review; agent vẽ tay bằng code tốn 45–95 phút phần trên theo README | **[Repo tuyên bố, rất mới 2026-12]** tự ghi model thứ hai vẫn cần sửa code/ticket tay cho coat/dress/back hair, và kiểm tra export bằng Cubism Core 5.1 https://github.com/Francesco149/kirie . Chưa đủ thời gian để coi là ổn định; chính diện VTuber |
| **Cubism 5.1 auto deformer/sway + 5.0 auto face** | PSD trong Cubism PRO → tự sinh hierarchy deformer người + sway tóc, chỉnh slider | Cần PRO, Win/mac | **[Hãng tuyên bố]** https://docs.live2d.com/en/cubism-editor-manual/new-function5-1/ . Giảm việc khởi tạo, không tự tách lớp, không walk |
| **Textoon** (text-to-Live2D) | Text → nhân vật Live2D theo template trong ~1 phút theo paper | Không thấy code/weights tải chạy công khai trong rà soát | **[Paper]** https://arxiv.org/html/2501.10020v1 . Giới hạn template; không dùng được ngay cho nhân vật riêng góc ngang |
| Still2Rig PSD / live2d-auto-pipeline / Image2Live | Ghép See-through + Anime2.5DRig hoặc PSD2Live | Phụ thuộc GPU/API/agent | Alpha/orchestration; kế thừa giới hạn trên, thêm rủi ro bảo trì https://github.com/shinshin86/still2rig-psd |

**Kết luận mục 3 [Suy luận]:** dùng See-through/Anime2.5DRig để **nháp nhanh chính diện** thì hợp lý; cho nhân vật ngang đi bộ, PSD tách lớp vẽ tay đúng underlayer vẫn là đường chắc nhất. PSD2Live đáng thử nghiệm có kiểm chứng (mở `.cmo3` trong Cubism, chạy `.moc3` bằng SDK chính thức, kiểm tra giấy phép GPL khi phân phối công cụ) nhưng không nên đặt lịch sản xuất dựa trên tuyên bố.

### 4. Runtime phát lại / render headless hàng loạt

| Runtime | Giấy phép | Render video/frame hàng loạt |
|---|---|---|
| **Cubism SDK Web/Native + Core** | Framework mở theo Live2D Open Software License, **Core proprietary**; cá nhân/doanh nghiệp nhỏ doanh thu năm <10 triệu yên được miễn phí publication trong các plan đã xem, lớn hơn phải ký/trả phí theo vùng/nền tảng [Hãng] https://www.live2d.com/en/sdk/license/running_plan01/ | Không có “render farm CLI” chính thức đơn giản cho indie; thực tế là chạy WebGL/OpenGL, đặt parameter theo frame, chụp canvas/FBO → PNG sequence → FFmpeg [Suy luận]. Headless Chrome cần GPU/WebGL ảo, kiểm tra mask/blend kỹ |
| **pixi-live2d-display** | Wrapper MIT, nhưng vẫn cần Cubism Core proprietary riêng https://github.com/guansss/pixi-live2d-display | Pixi RenderTexture hỗ trợ render-to-texture; chụp frame hàng loạt trong browser/Electron khả thi [repo + suy luận]. Repo chính ít cập nhật gần đây theo index (last commit 2024 ở nguồn phụ), có fork Pixi v7 |
| **live2d-py** (EasyLive2D) | Wrapper MIT; Core phải tự tải từ Live2D, không kèm repo https://github.com/Arkueid/live2d-py | Python + OpenGL context (pygame/Qt/GLFW), tuyên bố Linux x64 cho v3; chụp framebuffer từng frame để xuất PNG là khả thi nhưng phải tự viết vòng lặp/delta-time cố định cho physics deterministic [repo + suy luận] |
| **Inochi2D SDK** | BSD-2-Clause, không phí tích hợp, C FFI/D/Rust/WASM thử nghiệm | Tự viết renderer OpenGL/Vulkan offscreen; format mở nên kiểm soát tốt, nhưng ít ví dụ render hàng loạt sẵn; 0.9 đổi renderer/format là rủi ro [repo] |
| **Spine runtime + CLI** | Runtime dùng theo giấy phép editor; CLI export JSON/binary/atlas và ảnh/video, nhưng export ảnh/video cần windowing + OpenGL, không headless thuần [Hãng] https://it.esotericsoftware.com/spine-command-line-interface | Tốt nhất cho batch export nếu có máy có GPU/display ảo (Xvfb trên Linux là suy luận cần thử) |
| **DragonBonesJS/Godot** | MIT | Pixi/Phaser/Godot chụp frame hoặc Godot `--headless` render movie; Godot phù hợp pipeline local nhất [Suy luận] |

Lưu ý phim: nếu chỉ cần video cuối, **xuất PNG sequence có alpha + FFmpeg** an toàn hơn quay màn hình; cố định fps và bước physics (vd 1/24 hoặc 1/30) để tóc/váy không đổi theo máy.

### 5. Đường thực tế nhất: nhân vật kiểu Rice nhưng đi/hành động được

#### 5.1 Vẽ tách lớp thế nào [Suy luận kỹ thuật, dựa cơ chế mục 1]

Vẽ **profile 3/4 ngang nhẹ** (không profile phẳng tuyệt đối nếu muốn thấy hai mắt/vai), tỉ lệ thường, pose trung tính chân hơi tách, tay hơi rời thân. Mỗi phần phải có **underlayer vẽ thừa 15–30%** dưới lớp che:

- Đầu: mặt, tai, mắt gần/xa (xa nhỏ/tối hơn), mày, miệng nhiều hình (đóng/mở/cười), tóc trước/giữa/sau tách lọn, phụ kiện.
- Thân: cổ, ngực, bụng, hông/pelvis, lưng; áo tách thân trước/sau, tay áo gần/xa tách khỏi cánh tay.
- Tay ×2 (gần/xa, xa tối hơn): bắp tay, cẳng tay, bàn tay nhiều pose (mở/nắm/cầm vũ khí) — swap bằng opacity/draw order.
- Chân ×2: đùi, cẳng, bàn chân (gót/mũi tách nếu được), giày; vẽ đùi lên tận hông dưới váy/quần, cẳng lên quá gối.
- Váy/đuôi/áo choàng: tách 3–6 mảnh dọc để physics/warp, vẽ mặt trong váy + quần/đùi underlayer.
- Vũ khí/hiệu ứng riêng lớp; bóng đổ tách lớp multiply.
- Đặt tên lớp nhất quán, giữ PSD gốc + PNG từng lớp; đây là tài sản dùng lại được cho mọi công cụ, tránh khóa format.

#### 5.2 Rig tối thiểu cho walk ngang

Xương/parameter tối thiểu ~25–40: root bob Y, pelvis rotation, torso lean, head; mỗi chân thigh/shin/foot (6), mỗi tay upper/forearm/hand (6), váy/tóc 4–8 output physics, mắt/miệng/mày 4–6, draw-order/opacity swap chân xa, weapon. Walk cycle 8–12 pose chính (contact–down–passing–up mỗi bên) ở 24fps, vòng 16–24 frame; khóa bàn chân chạm đất trượt ngược tốc độ nền, hông bob 2 lần/vòng, tay vung ngược chân cùng bên, đầu ổn định, tóc/váy trễ pha. Attack dùng pose swap + smear frame vẽ tay sẽ đẹp hơn cố warp một pose.

#### 5.3 Ước lượng công sức một nhân vật [Suy luận, người đã biết vẽ + rig cơ bản]

| Hạng mục | Giờ |
|---|---|
| Thiết kế + PSD tách lớp underlayer | 6–16 |
| Rig xương walk/action (DragonBones/Godot/Spine) | 8–20 |
| Rig deformer kiểu Live2D/Inochi thêm mặt/tóc/váy | 20–50 (lần đầu 40–100) |
| Walk + idle + run cơ bản | 6–16 |
| Mỗi attack/action riêng | 4–10 |
| Render pipeline + sửa lỗi | 4–12 |

Nhân vật thứ hai cùng template giảm 40–60% nếu tái dùng skeleton/parameter naming.

#### 5.4 Xếp hạng 3 phương án yêu cầu (5 = tốt nhất cho nhu cầu này)

| Phương án | Miễn phí | Tạo mới | Đi/hành động | Render batch/headless | Thương mại nhỏ | Tổng |
|---|---:|---:|---:|---:|---:|---:|
| (a) Cubism FREE | 5 | 3 (30 param/100 ArtMesh/1 texture 2048 khóa cứng [index] https://techzella.com/software/live2d-cubism/ ) | 2 | 2 | 4 (<10M yên) | 16 |
| (a) Cubism PRO indie | 2 (~$13/tháng hoặc ~$89/năm đầu theo index) | 5 | 3 | 3 (nizima ACTION/SDK) | 4 | 17 |
| (b) Inochi2D mở | 5 | 4 | 2 | 3 (tự viết) | 5 (BSD) | 19 |
| (c) Spine Pro | 1 ($379) | 5 | 5 | 4 (CLI+OpenGL) | 5 (<$500k) | 20 |
| (c) DragonBones | 5 | 4 | 5 | 4 (runtime MIT/web) | 5 | 23 nhưng trừ rủi ro editor legacy |

**Đề xuất từng bước cho ngân sách rất thấp + Linux:**
1. Vẽ PSD ngang tách lớp như 5.1, xuất PNG từng lớp.
2. Rig xương trong **DragonBones cũ/LoongBones thử trước** hoặc **Godot Skeleton2D** nếu muốn pipeline headless bền vững; làm walk/idle/attack, khóa chân.
3. Tóc/váy: bone phụ + spring tự viết/key trễ pha; mặt: swap mắt/miệng theo frame cho phim (đẹp và rẻ hơn parameter mặt đầy đủ).
4. Render PNG alpha sequence theo shot → composite FFmpeg/Blender/Kdenlive.
5. Chỉ khi cần cảnh thoại chính diện mềm kiểu VTuber mới làm thêm bản Inochi2D (miễn phí) hoặc Cubism PRO thuê theo tháng cho nhân vật chính; dùng chung PSD.
6. Thử PSD2Live/See-through trên bản sao để nháp, không để chúng quyết định format gốc.

### 6. Mẫu sẵn góc ngang đi/đánh + giấy phép

- **Rice Glassfield:** dùng được cho cá nhân/doanh nghiệp nhỏ <10 triệu yên/năm cả thương mại theo trang chính thức, nhưng phải theo Free Material License + Sample Data Terms, ghi credit theo điều khoản, và hãng cảnh báo nội dung bạo lực/grotesque có thể bị coi ảnh hưởng hình ảnh nhân vật https://www.live2d.com/en/learn/sample/rice-glassfield/ , https://www.live2d.com/en/learn/sample/model-terms/ . Không có walk/attack cycle được liệt kê; không nên biến Rice thành nhân vật đánh nhau thương mại mà không đọc kỹ điều khoản.
- **nizima ACTION!!:** là editor video browser của Live2D: import `.moc3`, key parameter, áp motion có sẵn, bake physics, lip-sync https://docs.nizima-action.com/en/tutorials/live2dmodel/ . Không tìm thấy bằng chứng nó bán/cấp pack nhân vật ngang walk/attack; model mẫu nổi bật là VTuber chính diện.
- **BOOTH/nizima market:** rà soát từ khóa Nhật/Anh không ra sản phẩm Live2D ngang walk/attack xác minh được tên+giá+giấy phép; kết quả chủ yếu VTuber chính diện. **Không khẳng định không tồn tại**, chỉ là chưa kiểm chứng được — cần tìm trực tiếp trên booth.pm/nizima.com bằng từ khóa 横向き/歩行モーション và đọc điều khoản từng item trước khi mua.
- **itch.io sprite pack (không phải Live2D):** ví dụ Sidescroller Starter Pack có idle/walk/jump/attack/hurt/death, giấy phép thương mại không bán lại asset https://vibeforge.itch.io/sidescroller-starter-pack ; Ember Ruins Fighters $4.99, walk/run/attack, giấy phép thương mại không phân phối lại https://v2khoi.itch.io/ember-ruins-fighters . Đây là pixel/sprite frame, chỉ hợp làm reference timing hoặc game pixel, không thay nhân vật anime mềm tỉ lệ thường.
- **Godot rig mẫu:** Momo Sailor Chibi có idle/walk/run/jump, 22 bones, Polygon2D weights, dùng thương mại trong sản phẩm hoàn chỉnh, không bán lại asset https://vvki.itch.io/momo-sailor-chibi-godot . Chibi, không phải Rice; giá không nêu trong đoạn index đã đọc nên không ghi.

## Rủi ro/giới hạn nói thẳng

- Cubism/Inochi parameter-puppet **không tự sinh locomotion**; mọi walk đẹp đều do tranh tách lớp + key tay/IK bên ngoài.
- Inochi2D 0.9 đổi format/renderer: khóa phiên bản Creator/SDK cho một dự án phim, sao lưu `.inx` + PSD/PNG gốc.
- DragonBones editor legacy: xuất JSON/atlas + giữ PNG lớp để chuyển sang Spine/Godot khi cần; thử LoongBones điều khoản trước khi phụ thuộc SaaS.
- PSD2Live/kirie/See-through weights: kiểm tra giấy phép và tính hợp lệ khi phân phối; model AI tách lớp có thể sai underlayer, mắt/miệng, chân xa.
- Giấy phép Live2D tách ba lớp: Editor, SDK/Core publication, sample material — miễn phí một lớp không miễn các lớp còn lại.
- Giá/quyền trong báo cáo lấy từ index tháng 12/2026, có thể đổi; kiểm tra lại trang bán trước khi chi tiền.

## Could not verify

- Số parameter chính xác của Rice (đề bài nói 96) và danh sách motion đầy đủ trong file tải về.
- Chất lượng thật của PSD2Live/kirie trên nhân vật góc ngang, và việc `.moc3` của chúng chạy đúng mọi SDK/VTube Studio.
- Sản phẩm BOOTH/nizima Live2D ngang walk/attack cụ thể với giá/giấy phép.
- Render headless thật trên máy Linux của người dùng (GPU/WebGL/Xvfb) cho Cubism/Spine/Inochi.
- Điều khoản weights See-through cho thương mại ở bản tải cụ thể.

## Sources

- Rice + điều khoản mẫu: https://www.live2d.com/en/learn/sample/rice-glassfield/ ; https://www.live2d.com/en/learn/sample/model-terms/
- Cubism manual: https://docs.live2d.com/4.2/en/cubism-editor-tutorials/figure/ ; https://docs.live2d.com/4.2/en/cubism-editor-manual/deformer/ ; https://docs.live2d.com/4.2/en/cubism-editor-manual/physics-operation/ ; https://docs.live2d.com/4.2/en/cubism-editor-manual/invert-mask/ ; https://docs.live2d.com/en/cubism-editor-manual/skinning/ ; https://docs.live2d.com/en/cubism-editor-manual/blend-shape/ ; https://docs.live2d.com/en/cubism-editor-manual/blend-mode/ ; https://docs.live2d.com/en/cubism-editor-manual/new-function5-1/
- Cubism giá/giới hạn/SDK license: https://techzella.com/software/live2d-cubism/ ; https://www.live2d.com/en/sdk/license/running_plan01/
- Inochi2D: https://github.com/inochi2d/inochi2d-docs/blob/HEAD/docs/source/inochi2d/faq.rst ; https://github.com/Inochi2D/inochi-creator/releases ; https://store.steampowered.com/news/app/2108550/view/528748782770193873
- AnimeEffects/Tahoma2D/Synfig: https://github.com/hidefuku/AnimeEffects ; https://yukusai.itch.io/animeeffects/devlog/1002080/v17-has-been-released ; https://tahoma2d.readthedocs.io/en/latest/create_animations_using_plastic_tool.html ; https://wiki.synfig.org/Skeleton_Layer ; https://www.star-beast.com/guides/free-animation-software.html
- Spine/DragonBones/Moho/Creature/E-mote: https://charmotion.app/guides/spine-vs-rive ; https://it.esotericsoftware.com/spine-command-line-interface ; https://github.com/DragonBones/DragonBonesJS ; https://keenverdict.com/review/moho-debut ; https://creature.kestrelmoon.com/more_info_2.html ; https://mtwo.co.jp/en/blog/2012/12/15/e-mote-licence/
- Auto-rig: https://github.com/shitagaki-lab/see-through ; https://lilting.ch/en/articles/see-through-anime-layer-decomposition ; https://www.miaainow.com/en/ai-live2d/ ; https://github.com/ltwtlol/auto_vtb_beta/blob/HEAD/README_en.md ; https://stringers.io/en/news/github-tsunehimatoi_psd2live.html ; https://github.com/Francesco149/kirie ; https://arxiv.org/html/2501.10020v1 ; https://github.com/shinshin86/still2rig-psd
- Runtime: https://github.com/guansss/pixi-live2d-display ; https://github.com/Arkueid/live2d-py ; https://docs.nizima-action.com/en/tutorials/live2dmodel/
- Mẫu sẵn: https://vibeforge.itch.io/sidescroller-starter-pack ; https://v2khoi.itch.io/ember-ruins-fighters ; https://vvki.itch.io/momo-sailor-chibi-godot
