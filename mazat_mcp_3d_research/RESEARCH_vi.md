# Mazat và các repo 3D mới có AI MCP — nghiên cứu 2026-12-22

Tiêu chí lọc của Steven: free (ngân sách ~100k VND/tháng), rigged sẵn, nam+nữ, mặt anime đẹp quay mọi góc, thay được quần áo, agent điều khiển được qua MCP, hợp pipeline hybrid (cảnh xa VRM diễn thật / cận mặt 2D / cao trào pi-H3-LTX). Số sao/commit đọc trực tiếp trên GitHub ngày 2026-12-22; tuyên bố tính năng là của repo, chưa chạy thử trừ Mazat/Humanoit đã test trước đó.

## Kết luận trước

Không có repo MCP nào giải quyết cận mặt anime ~8,5/10 như pi-H3. MCP giải quyết khâu khác: **đẻ cast hàng loạt + rig/animate + QC cảnh bằng agent, không tốn render AI**. Stack đáng dựng nhất:

**Mazat (đẻ cast VRM) → Ekza Studio (rig/animate/IK/VRMA qua MCP) → threejs-devtools-mcp hoặc threepilot (QC cảnh Three.js, chụp khung, xuất MP4/GIF)**, Blender MCP chỉ khi cần sửa hanfu/kiếm. Humanoit chỉ chụp PNG khóa. Morphora đáng test rẻ. VRoid MCP Bridge mạnh nhất về tủ đồ/mặt nhưng cần Windows chạy VRoid Studio, Harbor trong Muse (Linux) không chạy thay được.

## 1. Mazat — maravillalabs/mazat

- Cập nhật 2026-12-22: tạo 17/12/2026, **169 sao, 39 fork, 22 commit, 8 release, MIT**, PR vẫn tắt. Nguồn: https://github.com/maravillalabs/mazat
- Editor browser/desktop: style Anime/Chibi/PS2, nam+nữ, tóc Front+Back, tủ đồ lớn (đếm trước đó: nữ ~320 món, nam ~314 món, có robe/qipao/yukata, **không hanfu/kiếm đúng nghĩa**), shading Flat/Anime/Hoyo/Manga, export **VRM 1.0 rigged** + biểu cảm/khẩu hình, project `.avatar.json`.
- MCP: Node 24, `npm ci`, MCP client chạy `node tools/mcp.js`; kèm 3 skill cho agent: create-avatar, edit-avatar-item, import-mazat (handoff Unity/Unreal/Godot/Three.js/Blender). Ví dụ hãng: agent đổi màu áo khoác ấm/lạnh, giữ mặt/tóc, lưu project + VRM riêng từng bản — đúng bài đẻ biến thể cast phụ.
- Đã đo thật trong nhà: export Lumi 2 outfit cùng mặt/tóc (VRM 1.0, 54 humanoid bone/183 skin joint/14 biểu cảm), mặt thiết kế lại mức 1 ~6,5/10. Tức cảnh xa/toàn thân dùng được, cận mặt vẫn thua pi-H3 rõ.
- Điểm yếu nhất: (1) cận mặt trần ~6,5/10; (2) thư viện chứa `.vroidcustomitem`/tên piece kiểu VRoid nhưng credits không nhắc pixiv — dùng output cho video thì ổn như output VRoid, **không fork/phát hành lại thư viện asset**; (3) repo 5 ngày tuổi, motion chỉ preview không đóng gói animation; (4) import VRM ngoài thì mất phần lớn control wardrobe.

## 2. Repo character-creator có MCP (cùng lớp với Mazat)

### Ekza Studio — ekza-space/ekza-studio ⭐ đáng test nhất trong đợt này
- Tạo 18/10/2026, **1.872 commit** nhưng chỉ 8 sao, alpha, MIT theo README (GitHub hiện NOASSERTION). https://github.com/ekza-space/ekza-studio
- Không đẻ nhân vật đẹp; nó là **studio modeling + rig & skin + animate VRM/VRMA trong browser**: nạp GLB/VRM, IK chân, FK tay, Dope Sheet, Graph Editor, bake clip vào file gốc hoặc xuất VRMA/animation-only GLB. Auto-Rig wizard: GLB tĩnh T/A-pose → marker đoán từ silhouette → skeleton VRM → bind skin → thư viện clip CC0 (UAL) → export VRM 1.0.
- MCP `ekza-studio-mcp`: agent làm việc live trong tab editor (pairing code) hoặc headless trên file; key pose, retime clip, chụp viewport contact sheet, rig model tĩnh, export VRMA/VRM; mỗi thay đổi là 1 undo step, có Revert all AI changes; loopback only, không telemetry. npm chưa publish, cần Node 24 + pnpm.
- Hợp Steven ở chỗ: rig/animate chính nhân vật Mazat + GLB trích từ game Astra (Kaguya/vệ sĩ đang 0 animation), IK chân khóa bàn chân đúng yêu cầu trọng lượng. Điểm yếu: alpha, modeling chỉ low-poly box (không sculpt/UV/paint), chưa FBX/BVH import, chưa facial expression trong VRMA, chưa onion skin.

### Morphora — Arxana04/Morphora (mới, 1 sao)
- Editor anime browser Three.js, cập nhật 21/12/2026, MIT. 10 body preset, 7 morph slider, 1 rig chung **62 bone**, quần áo layer swap live, **gắn prop GLB vào tay/lưng/hông** (kiếm!), import model từ TRELLIS/Tripo/Blender, export GLB rigged + JSON runtime spawn trong Three.js.
- MCP 12 tool: status/get/update character, list assets, screenshot, reference image, import model, update prop, history, save, export. Token-protected, chạy local Node 24/pnpm 12.
- Điểm yếu: 1 sao, V2 character còn đang review (Anya/Alex V2 mới preview), mặt đẹp đến đâu chưa có bằng chứng, export GLB không phải VRM (mất biểu cảm chuẩn VRM). Đáng test 30 phút vì prop-attach + screenshot loop đúng nhu cầu kiếm khách, nhưng không đặt pipeline lên nó.

### VRoid MCP Bridge — mcjo79/vroid-mcp (+ froz3ncore, drew-codes-things/vroidstudio-mcp)
- Điều khiển thẳng VRoid Studio thật qua BepInEx plugin tiêm vào process: **63 MCP tool, 1.750 preset, 50 category**, batch 200 thao tác/lượt, sửa slider mặt/thân/tóc/quần áo, recolor texture layer, chụp screenshot QC, export VRM native, undoable. Bản froz3ncore tuyên bố 86 tool; bản drew cho VRoid 2.17.1.
- Đây là đường tủ đồ + mặt mạnh nhất (VRoid gốc + custom item hanfu của Steven dùng được). Điểm gãy: **chỉ Windows (hoặc Wine/Proton), khóa cứng version VRoid 2.16/2.17.1 theo hash DLL**, tiêm plugin vào app đóng của pixiv — gãy mỗi lần VRoid update, điều khoản pixiv chưa rõ cho automation kiểu này. Harbor không chạy được trong Muse; chỉ dùng được nếu Steven chạy máy Windows và cho agent nối vào.

### Humanoit — azakhary/humanoit (đã nghiên cứu + đang test cổng 3 bước)
- Tạo 15/12/2026, ~6,5k sao, MIT phần code. Nặn body/mặt, tóc sợi, may rập quần áo, MCP pairing local, export GLB/FBX/USDZ.
- Điểm gãy đã chốt: **mặt anime chỉ là preview, GLB xuất ra đầu người thật**; chỉ template nữ; asset MetaHuman/Epic ngoài repo, quyền thương mại ngoài Unreal chưa rõ. Vai trò tối đa: chụp PNG khóa mặt/pose.

### Seidr-Smidja — hrabanazviking/Seidr-Smidja
- Agent-only VRM forge từ 05/2026: spec YAML → VRoid base template → Blender headless → validate VRChat/VTube → render preview → export VRM; 4 cửa MCP/CLI/REST/skill. Cần VRoid Studio host (kể cả qua Tailscale) + Blender VRM add-on. Ý tưởng đúng nhưng phụ thuộc máy Windows chạy VRoid, ít bằng chứng output đẹp.

## 3. Repo sinh 3D bằng AI qua MCP (text/ảnh → mesh → rig)

- **Tripo / Meshy / Rodin (Hyper3D) / Mint / Ludo**: đều đã có MCP chính thức (remote OAuth hoặc local CLI), auto-rig + motion preset. Giá đo tháng 12/2026: Meshy Pro 20 USD/tháng (~0,60 USD/model có texture), Tripo Pro 20 USD (~0,17 USD/model, API image-to-3D 0,20–0,40 USD), Rodin Creator 30 USD (~0,50 USD/model). Free tier: model public/non-commercial hoặc download bị khóa. Với ngân sách 100k/tháng (~4 USD) đây chỉ là cứu hộ từng nhân vật chính, không phải đường sản lượng. Lida 3DCharaMakeStudio và bakboem/ai-3d-character-pipeline (09/12) đều dựng trên Tripo MCP ~130 credit/nhân vật.
- **MacWulf/3dmodelingstack (Stack3D)** — tạo 18/12/2026, 3 sao, MIT: MCP local, ảnh tham chiếu → TRELLIS.2 reconstruct → cleanup/texture → UniRig rig → retarget → verify Godot. Free thật nhưng cần Windows + NVIDIA GPU + ComfyUI stack + Blender, weights không kèm, license từng thành phần khác nhau. Mặt anime/hanfu qua TRELLIS vẫn rủi ro chảy như đã đánh giá trước.
- **three.ws MCP-3D**: hosted, text/ảnh → GLB → auto-rig Make-It-Animatable (Mixamo skeleton + ARKit blendshape) → apply/text-to-animation, trả phí OAuth/x402. Tiện nhưng phụ thuộc dịch vụ + tiền.
- **TimothyVang/blender-character-skill** (27/11/2026): skill + MCP sculpt/đo outline trong Blender từ concept, route anime/VRM, likeness mặt trước tự báo 0,9055 (dưới ngưỡng nghiêm 0,98). Đường agent nặn tay trong Blender, chậm, chất lượng chưa chứng minh.

## 4. MCP cho DCC/engine (dựng cảnh, không đẻ nhân vật)

- **Blender**: cộng đồng ahujasid/mcp-for-blender ~39k sao (đổi GPL-3.0 từ 11/2026) + Blender Lab chính thức v1.0.3 (Blender 5.1+). Agent chạy Python trong Blender, chụp viewport, kéo asset Poly Haven/Sketchfab, gọi Tripo/Meshy/Rodin/Hunyuan. Mạnh nhất để sửa mesh/hanfu/kiếm, nhưng `execute_blender_code` là chạy code tùy ý — chỉ chạy local, bật safe mode.
- **Three.js**: DmitriyGolub/threejs-devtools-mcp (69 tool inspect/edit scene/material/shader/animation live, chụp khung video), MarkusMeyer1/threepilot-mcp (07/12, starter + kiểm tra browser thật + xuất MP4/GIF/HTML), Keeno-Corp/paprika3d (agent thành game studio, tự báo +20 điểm 3JSBench — tuyên bố hãng), google/three-live (sandbox + MCP verify headless, xuất GLB/USDZ, hợp CAD hơn anime). Lớp này khớp viewer/tool Three.js hiện tại của Steven nhất cho QC tự động.
- **Engine**: Godot AI (hi-godot, MIT, live editor), hybridindie/godot-mcp (208 tool), Unity CLI MCP chính thức (Unity 6+), Unreal MCP chính thức còn Experimental. Chỉ đáng khi Steven chuyển cảnh sang engine; hiện tại Three.js + pi-H3/LTX nhẹ hơn.

## Xếp hạng theo bài của Steven

1. **Mazat** — giữ vai máy đẻ cast phụ/biến thể qua MCP, export VRM giữ local. Đã có bằng chứng export thật.
2. **Ekza Studio** — mảnh còn thiếu: rig/animate/IK/VRMA bằng agent cho Mazat + Astra GLB. Test tiếp theo nên là cái này.
3. **threejs-devtools-mcp / threepilot** — QC cảnh + xuất clip từ tool Three.js hiện có.
4. **Morphora** — test rẻ 30 phút vì gắn kiếm/prop + screenshot loop; 1 sao nên chỉ thăm dò.
5. **VRoid MCP Bridge** — mạnh nhất nếu Steven có máy Windows chạy VRoid; Harbor không tự chạy được.
6. **Humanoit** — chỉ PNG khóa, chờ kết quả cổng test đang chạy.
7. **Tripo/Meshy/Rodin MCP** — cứu hộ nhân vật chính khi cần, tính tiền từng con, ngoài ngân sách sản lượng.
8. **Stack3D/TRELLIS local** — free nhưng Windows GPU + mặt anime rủi ro; để dành khi có máy/GPU riêng.

## Cổng test đề xuất (chưa chạy, chờ Steven chốt)

- **Test A (Ekza, ~45 phút, chạy được trong Muse)**: nạp Kaguya v3 hoặc Lumi Mazat vào Ekza, agent qua MCP rig/animate 1 cú chém + walk, export VRMA/GLB, chụp contact sheet, chấm chân trượt/vai xoắn/mặt. Đậu khi clip nạp lại vào viewer Three.js của mình chạy sạch.
- **Test B (Morphora, ~30 phút)**: clone, tạo 1 nữ + gắn prop kiếm vào tay, MCP screenshot 3 góc + export GLB kiểm bone. Đậu khi mặt ≥6,5/10 và prop không trôi khi animate preview.
- **Test C (Mazat MCP thật, ~30 phút)**: chạy `tools/mcp.js` local, agent đẻ 6 biến thể NPC nam/nữ từ 1 project (đổi tóc/áo/màu), export 6 VRM, đo thời gian/con. Đậu khi ≤2 phút/con và nạp sạch vào tool chỉnh vị trí.
