# Dựng model anime có xương: Three.js hay Blender? (X thread + repo, 2026-12-21)

## Kết luận khắt khe trước

**Không chọn một trong hai. Cách tốt nhất là Blender tạo/sửa model + VRM/GLB làm hợp đồng + Three.js (three-vrm) diễn/render.**
Three.js không phải công cụ nặn nhân vật đẹp; nó là renderer/runtime. Dựng nhân vật hoàn toàn bằng code Three.js (primitive/loft) trần chất lượng là chibi/low-poly. Ngược lại Blender một mình diễn realtime/preview chậm và khó đóng gói web/tool kéo-thả như Steven đã dùng.

Xếp hạng thực dụng cho Steven:
1. **Có sẵn dùng ngay, cast phụ/cảnh xa:** Broadside CC0 (đã lấy Neve) + Mazat export VRM + VRoid/Shino hiện có → three-vrm.
2. **Nhân vật chính từ tranh của mình:** Lida 3DCharaMakeStudio hoặc Charakuru (Tripo + Blender agent, 10 bước, có kiếm/motion mẫu) — thực dụng nhất trên X hiện nay, nhưng tốn Tripo/token và cần máy Windows/macOS + Blender.
3. **Không trả Tripo:** donor VRM tốt + Nerolithos/OpenVibeModel/Anime Character Studio trong Blender headless, QC nhiều góc. Chậm, phụ thuộc donor, chưa repo nào chứng minh bấm nút ra mặt đẹp.
4. **Code thuần Blender bpy → GLB → Three.js:** DeepSeek-chan (đã lấy) chứng minh làm được chibi có xương/animation; Crenet chứng minh compiler parametric 58+ xương nhưng tốn 4,5 ngày/1,22 tỉ token tự báo. Không phải đường nhân vật chính cận mặt.
5. **Code thuần Three.js:** img2threejs — hợp prop/creature/low-poly, demo Dual-Sword Warrior còn placeholder. Không dùng cho nữ kiếm khách chi tiết.

## Bằng chứng X / cộng đồng

- **@hajimetwi3:** tranh gốc → four-view sheet → Codex SVG & 3D Design + Blender → GLB/VRM, vòng QA toàn thân/mặt riêng. Claim 7 phút là tự báo, chưa kiểm chứng độc lập; miệng/quần áo/motion để vòng sau.
- **Lida (@LidaMidorin) 3DCharaMakeStudio:** app 10 bước, Claude Code/Codex + TripoMCP + Blender; kèm fighter VRM 1.0 tham chiếu, Elyse Blend 151 xương, 28 motion + kiếm (14 motion M* phi thương mại). Đây là gói hoàn chỉnh nhất tìm thấy cho bài toán kiếm.
- **Charakuru (@nanocle):** 1 tranh → 8 view → Tripo Smart Mesh chọn đầu/thân → Blender weight/spring/VRM. Cần Codex + Tripo trả phí.
- **DeepSeek-chan (banipest):** 100% Blender bpy từ three-view, silhouette IoU tự báo 91/94/88%, xuất GLB Draco, viewer Three.js. MIT.
- **Crenet procedural compiler:** BMesh toán học trong Blender headless, rig-by-construction, QA gate; tự báo 1.540 lần chạy Blender/1,225 tỉ token. Bài học: metric pass vẫn có thể xấu, phải QA clay + nhiều góc.
- **Ekza Studio:** Three.js/React Three Fiber, modeling low-poly + Rig & Skin + Auto-Rig → VRM 1.0, MIT nhưng alpha. Đáng thử khi có mesh tĩnh cần gắn xương nhanh trong browser, chưa thay Blender sửa mặt/tóc.
- **Mazat:** editor Three.js, template Anime/Chibi/PS2, export VRM 1.0 rigged, MCP/CLI cho agent, MIT, nhân vật xuất dùng thương mại. Repo ~917 MB nên không clone lại; đã có nghiên cứu cũ, chưa export thật.

## Đã lấy về và kiểm chứng thật (parse file, không tin quảng cáo)

| File | Kích thước | Xương | Biểu cảm/anim | Quyền |
|---|---:|---|---|---|
| `models/broadside_neve/Neve-Broadside-1833.vrm` | 4,60 MB | skin 69 joint, 54 humanoid | 17 blendshape, 0 anim | **CC0**, commercial + violent Allow trong meta |
| `models/VRM1_Constraint_Twist_Sample.vrm` (pixiv) | 10,78 MB | 54 humanoid, skin tới 137 joint | 18 preset expression, spring bone, MToon | VRM Public License, redistribution/commercial corporation/modification Allow, credit unnecessary |
| `repos/deepseek-chan-3d/docs/deepseek-locomotion.glb` | 3,25 MB | **16 joint** (tay mỗi bên 1 xương, không khuỷu/cổ tay/ngón) | Idle/Walk/Run | Code/asset MIT; nhân vật fan-made, tránh dùng thương mại nguyên trạng |
| `models/lida_fighter_reference_ONLY.vrm` | 35,92 MB | skin 59 joint, 54 humanoid | 18 preset expression | **Chỉ tham chiếu học cấu trúc; cấm phát hành lại/bán bản sửa, không dùng làm avatar/game asset** — không đóng vào zip giao |

Broadside còn 1.754 nhân vật CC0 tải từng con không cần đăng ký; pack itch 50 con có VRM/GLB/FBX, 67 xương theo trang (Neve đo thật 69 joint), 9–14k triangle. Trần chất lượng: stylized/hoodie, hợp cast phụ/cảnh xa, không phải cận mặt 8/10 và không hanfu/kiếm.

## Cách dựng tốt nhất đề xuất cho Steven

```
Tranh/character sheet khóa
→ (A) Lida/Charakuru: Tripo tách đầu/thân/tóc/props → Blender sửa mặt/mắt 3D/tóc từng lọn
  hoặc (B) donor CC0/VRoid → Blender thay tóc/trang phục/kiếm, giữ topology mặt
→ Rig VRM 1.0: 54 humanoid + ngón + spring tóc/váy/tay áo + biểu cảm aa/ih/ou/ee/oh/blink
→ QC bắt buộc: clay không tóc, mặt 0/30/45/60/90°, pose kiếm cực đoan, re-import GLB/VRM
→ Three.js + @pixiv/three-vrm: diễn, lip-sync, blink, look-at, spring bone, render frame
→ pi-H3 chỉ cho hành động/cao trào như kiến trúc hybrid đã chốt
```

Cổng loại bỏ: mặt nghiêng 45° dưới 7,5/10 hoặc tay cầm kiếm gãy weight thì dừng, không dựng tiếp thân/trang phục.

## Nguồn chính
- https://github.com/Lida-V/3DCharaMakeStudio
- https://github.com/banipest/deepseek-chan-3d
- https://broadside2037.itch.io/free-3d-anime-characters
- https://broadside2037.com/vrchat-avatars/anime-blue-hair-neve-1833
- https://github.com/pixiv/three-vrm
- https://github.com/ekza-space/ekza-studio
- https://github.com/maravillalabs/mazat
- https://crenet.games/blog/procedural-3d-anime-compiler/
- https://ai-on-x.takushio2525.com/en/articles/20261213-codex-svg-3d-character-workflow/
- https://ai-on-x.takushio2525.com/en/articles/20261208-3dcharamakestudio-tripo-mcp-3d-characters/
