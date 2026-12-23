# Repo chuyên về mặt Anime — nghiên cứu 2026-12-22

Mốc so của Steven: cận mặt VRoid/Mazat ~6–6,5/10 (da phẳng, mắt đơn giản, tóc khối, biểu cảm doll), pi-H3 ~8,5/10. Vẽ lại texture mặt trên VRM ước lượng chỉ lên 7–7,5 chính diện tĩnh, 6,5–7 khi quay/biểu cảm (chưa đo). Tiêu chí: free, đẹp cận mặt quay nhiều góc, biểu cảm + blink + lip-sync, nam+nữ, hợp hybrid (cận mặt 2D / cảnh xa VRM / cao trào pi-H3-LTX).

## Kết luận trước

**Không có repo nào cho sẵn đầu anime 3D đẹp 8,5/10 free + rig sạch.** Mặt đẹp chia làm 4 lớp, mỗi lớp một họ repo:

1. **Giữ nguyên tranh vẽ 2D rồi rig mặt** — trần đẹp cao nhất, vì mặt là tranh AI/vẽ tay gốc, không qua mesh. Đây là đường cứu cận mặt thật.
2. **Diễn xuất + shading mặt 3D** — nâng mặt VRM hiện có từ 6,5 lên quanh 7–7,5 ở góc đẹp, không phá trần mesh.
3. **Bổ sung morph/biểu cảm còn thiếu** — mặt diễn đủ, không đẹp hơn.
4. **Đầu donor/mô hình hóa** — repo nào cũng không kèm đầu đẹp; phải tự có donor.

## Lớp 1 — Mặt 2D/2.5D giữ tranh gốc (ưu tiên số 1)

### See-through — shitagaki-lab/see-through (SIGGRAPH 2026)
- 1 ảnh anime → tối đa **23 lớp PSD** đã inpaint phần bị che, có thứ tự vẽ; riêng mặt tách **7 phần: face / eyebrow / eyelash / eyewhite / irides / mouth / nose**. LayerDiff 3D (SDXL) + Marigold depth fine-tune anime + SAM body parsing. Có HF Space ZeroGPU chạy thử 1–2 PSD/ngày, 2–3 phút/ảnh 1280; local cần CUDA/PyTorch. Có bản ComfyUI-See-through.
- Tự nhận thẳng: **chưa phải image-to-Live2D** — thiếu rig deformation/physics/motion curve. Nó cho PSD nền, rig là bước sau.
- Giá trị với Steven: lấy 1 keyframe cận mặt đẹp kiểu pi-H3/ảnh khóa → PSD mặt tách lớp → rig blink/gaze/miệng. Mặt giữ nguyên chất tranh, đây là cách duy nhất chạm 8+/10 mà không render video model từng khung thoại.

### LivLiv Player — livliv-dev/player (1.802 sao, Apache-2.0, tạo 04/11/2026)
- Player WebGL2 57KB: PSD phân lớp **không cần rig tay** — đặt tên layer front hair/eyewhite/irides/eyelash/eyebrow/mouth là nó tự tìm mặt; thiếu mắt nhắm thì tự đóng mắt lên mi, 1 miệng thì tự sinh các miệng khác. Lip-sync mic/audio/video, face tracking webcam, thở/chớp/nhìn theo con trỏ, tóc đung đưa. Nạp cả VRM/PNGTuber cùng API. 23 nhân vật mẫu free with credit (thương mại cá nhân được, không bán/merch/train AI).
- Điểm yếu: format riêng `.livliv`, không đọc `.moc3`; quay đầu là warp 2.5D, góc nghiêng lớn sẽ lộ; miệng theo lời mới hỗ trợ tiếng Trung tốt.
- Hợp Steven nhất ở lớp phát: PSD từ See-through thả vào là diễn cận mặt thoại ngay trong browser, xuất khung ghép video được.

### Iki — zeikar/iki (127 sao, 1.120 commit, MIT)
- Live2D alternative: auto-rig từ PNG/PSD phân lớp trong browser vài giây, hoặc agent cắt 1 ảnh chính diện thành lớp + vẽ phần bị che (Nano Banana ~0,40 USD/request hoặc prompt tay free). Blink/gaze/miệng/turn/nod/tóc physics, format `.iki` JSON tự giữ.
- Điểm yếu: cần ảnh chính diện bust, 2 mắt lộ, mặt ≥1/4 bề ngang ảnh; góc 3/4/tay che mặt bị từ chối; early 0.x.

### Live2D Forge — pengx17/live2d-forge (674 sao, MIT, tạo 02/12/2026)
- 1 ảnh → avatar K2D2 WebGPU: blueprint layer_ir, tách lớp ngữ nghĩa, sửa occlusion, harmonic rigging 21 bone, verifier 7 check, capture MP4. Quy trình agent + blind visual review rất hợp cách làm của Steven.
- Điểm yếu: toolchain Pion lạ, gen layer tốn lượt tạo ảnh, mới 20 ngày tuổi.

### Talking Head Anime 2/3 — pkhungurn (CC BY 4.0 model)
- 1 ảnh anime → biểu cảm + quay đầu (+ thân ở bản 3) bằng neural morph, có iFacialMocap puppeteer. Điểm gãy cứng: **output khóa 256×256**, cần GPU NVIDIA mạnh. Chỉ còn giá trị tham khảo, không dùng cận mặt HD.

## Lớp 2 — Diễn xuất + shading mặt 3D (nâng mặt VRM hiện có)

### Code Frames anime-3d-character — code-frames (8 sao, MIT, tạo 17/12/2026)
- Skill Blender 5.3: nạp VRoid VRM 1.0 → **11 preset biểu cảm diễn xuất**, cel shading 3 tông + shadow cục bộ + rim ấm + bloom 2 lớp, portrait trong suốt, mặt/quay đầu/gaze sửa được, mắt dẫn đầu 4 frame kiểu diễn thật. Kỳ vọng shape `Fcl_` chuẩn VRoid.
- Đây là repo gần nhất với "làm mặt VRM diễn đẹp" chạy được ngay trên Lumi/Kaguya. Điểm yếu: 1 commit, test trên Windows, không kèm model, đẹp lên nhờ ánh sáng/diễn chứ không sửa mesh mặt.

### Ensō Engine — bản Blender 5.3 free/GPL cho anime NPR
- 25 node native: **Eye Parallax** (con ngươi nằm sau bề mặt mắt, mắt phẳng có chiều sâu khi camera move), face shadow bake sạch mọi góc sáng lan xuống cổ, ink line, cel, hatching, render pass mask mặt/tóc/mắt. Có bản Linux beta.
- Điểm yếu: fork Blender riêng, node Ensō mở trong Blender thường sẽ undefined; NPR Pack preset bán 149 EUR (engine free). Chỉ đáng nếu render cận mặt trong Blender, không mang sang Three.js được nguyên vẹn.

### SDF face shadow kiểu Genshin/WuWa + face normal ellipsoid
- Kỹ thuật quyết định mặt 3D có "anime" hay không khi quay đầu: bóng mặt không tính từ normal mesh thật (sẽ vỡ mũi/má) mà từ **SDF shadow map** theo hướng sáng so với đầu, hoặc normal chuyển từ ellipsoid. Repo mẫu: kaze-mio/UnityGenshinToonShader (Face SDF + blush), ChiliMilk/URP_Toon, GladiusTyrfing/HJT_Shaders (Blender, Face SDF + bóng mái tóc lên trán), kleineluka/backlace (SDF + eye parallax, Unity/VRChat).
- Với Three.js của Steven: tự port được — render mặt 9 góc sáng → distance transform ra SDF map → shader MToon tùy biến. Đây là nâng cấp mặt rẻ nhất có tác dụng thật khi quay đầu, chưa ai đóng gói sẵn cho three-vrm.

### Eye shader chuyên mắt
- ProcEye Studio (5 USD, Blender): iris procedural nhiều lớp, 22 preset, gaze target, thay iris VRoid/VRM 1 click. WuWa-Style Eye Shader (free, Blender Eevee): parallax iris + highlight phản ứng sáng. Mắt là nơi mặt VRoid lộ "doll" nhất; thay shader mắt + vẽ lại iris texture là đòn bẩy điểm/chi phí tốt nhất ở lớp 3D.

## Lớp 3 — Morph/biểu cảm còn thiếu

### vrm-expressions — zmmwwdkrvz-sketch (tạo 05/12/2026)
- Audit `.vrm`, nhận diện shape key VRoid/ARKit52/VRChat/MMD/tiếng Anh, tự wire vào preset VRM (lip-sync, blink, emotion, eye look), **tự dựng biểu cảm thiếu từ bộ phận** (brow/eye/mouth), tìm/dựng blink trái-phải từ hình học. Chỉ sửa dữ liệu biểu cảm, mesh/texture/rig giữ nguyên byte-for-byte.
- Dùng ngay cho Kaguya/Lumi/MMD convert: kiểm tra mặt diễn đủ chưa trước khi animate.

### HANA_Tool (Booth, ~10 USD, Unity)
- Tự sinh đủ **ARKit 52 Perfect Sync** cho VRoid (brow bất đối xứng, cheekSquint, mouthFunnel/Pucker...), thứ VRM preset gốc thiếu. Điểm yếu: trả phí, cần Unity + UniVRM, mắt nhắm có khi không kín bằng shape gốc. Chỉ cần khi face tracking/mocap mặt; diễn bằng keyframe thì vrm-expressions + shape Fcl_ đủ.

### VRMify — JiGuang283 (87 sao, GPL-3.0)
- Convert PMX/MMD/FBX/unitypackage → VRM 1.0/0.x thuần Python, MToon từ toon texture PMX, emotion preset brow/eye/mouth, SpringBone từ rigid body. Mở kho mặt MMD — họ mặt anime 3D đẹp nhất ngoài VRoid, morph mặt phong phú (blink/smile/miệng/highlight).
- Điểm gãy: **giấy phép từng model MMD** — đa số cấm redistribution/thương mại, nhân vật game (miHoYo...) càng không. Chỉ dùng model có terms rõ cho video thương mại, hoặc học topology/morph của chúng. Steven từng nới tiêu chí giấy phép cho việc trích asset, nhưng đăng video kiếm tiền thì terms model vẫn là rủi ro thật.

## Lớp 4 — Đầu donor / dựng mặt từ tranh (chưa ai đóng gói đầu đẹp)

- **Nerolithos/anime-character-modeling-skill**: donor base có license → adapt topology mặt không remesh toàn cục, case tự báo 57 morph/74 bone, test 21 pose đầu-cổ + 90 case mắt. Repo không kèm asset nhân vật.
- **Anime Character Studio (ycwdjb599-hub)**: agent dựng đầu Blender từ artwork/turnaround, duyệt mặt trước khi dựng thân; sample head 312 mesh/21 shape key. Chưa chứng minh likeness mặt đẹp.
- **TimothyVang/blender-character-skill**: sculpt + đo outline qua MCP, likeness mặt trước tự báo 0,9055.
- **OMGTex (CVPR 2026)**: 1 ảnh mặt mọi style (gồm anime) → UV texture sửa được trong 7 giây, dataset CANVAS 5.000 cặp. **Code chưa release** — theo dõi, chưa dùng được. Đây là hướng tương lai đúng nhất cho "vẽ texture mặt bằng AI".
- **AniGAN / UVMap-ID**: cũ, mặt thật→anime hoặc UV cho SMPL realistic, không hợp mặt anime 3D.

## Lớp phụ — Đo mặt để QC tự động
- **hysts/anime-face-detector**: landmark mặt anime 28 điểm (jaw/brow/eye/nose/mouth), MIT, có bản ONNX chạy browser. Dùng chấm keyframe mặt có trôi không, căn mặt khi ghép.
- **AnimeSeg**: segmentation 12 lớp gồm face/eye/brow/nose/mouth. **MDFLD**: landmark cartoon 68 điểm, research-only.

## Xếp hạng theo bài của Steven

1. **See-through → LivLiv** — cận mặt thoại giữ tranh 8+/10, blink/gaze/lip-sync, free, chạy browser. Thay đúng lớp cận mặt hybrid đã chốt.
2. **Code Frames + eye shader/texture mắt** — nâng mặt VRM Lumi/Kaguya khi phải quay 3D thật.
3. **SDF face shadow tự port Three.js** — sửa bóng mặt vỡ khi quay đầu, rẻ, dùng mọi nhân vật.
4. **vrm-expressions** — audit/dựng biểu cảm thiếu cho mọi VRM/MMD convert, chạy ngay.
5. **VRMify + kho MMD** — mặt đẹp nhất họ 3D nhưng giấy phép từng model là cổng chặn.
6. **Iki / Live2D Forge** — phương án 2.5D thay LivLiv nếu format riêng gây khó.
7. **Ensō** — chỉ khi render cận mặt Blender.
8. **HANA_Tool** — chỉ khi mocap mặt ARKit.
9. **OMGTex** — chờ code.

## Cổng test đề xuất (chưa chạy, chờ Steven chốt)

- **Test 1 — Mặt tranh sống (See-through → LivLiv)**: lấy 1 keyframe cận mặt nữ đẹp nhất đang có, tách PSD (HF Space ZeroGPU hoặc local), thả LivLiv, quay 5 giây blink + nhìn trái/phải + miệng nói theo audio mẫu. Đậu khi mặt giữ ≥8/10, không rách lớp khi quay đầu nhẹ, miệng không méo.
- **Test 2 — Mặt VRM diễn (Code Frames)**: Lumi vào Blender, render 11 biểu cảm + so neutral/sunset 3 góc. Đậu khi cận mặt ≥7/10 ở góc chính diện/3-4.
- **Test 3 — Audit biểu cảm (vrm-expressions)**: chạy trên Kaguya v3 + Lumi, báo morph thiếu/thừa. Rẻ nhất, làm trước cũng được.
