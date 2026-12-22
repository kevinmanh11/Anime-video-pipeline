# LOG — Dựng model anime Three.js vs Blender, có xương

## 2026-12-21 09:56 Asia/Saigon — Bắt đầu
- Yêu cầu Steven: nghiên cứu cách dựng model anime trên X thread bằng Three.js hay Blender tốt nhất, có cả xương; có sẵn thì lấy về luôn.
- Đã đọc MEMORY + báo cáo cũ RELATED_REPOS_X_THREADS_vi.md (Anime Character Studio/Nerolithos/OpenVibeModel/Charakuru/Mazat) để không lặp.
- RAM available lúc bắt đầu ~329MiB / 7.8GiB: chỉ tải file nhỏ tuần tự, không render nặng local.
- Tìm kiếm web/X: site:x.com không trả kết quả trực tiếp; dùng query mở + GitHub/itch/blog đối chiếu.
- Ứng viên mới: Broadside 50 CC0 rigged, Lida-V/3DCharaMakeStudio, banipest/deepseek-chan-3d, ekza-space/ekza-studio, crenet procedural compiler, pixiv three-vrm sample.

## Kết quả kiểm chứng
- DeepSeek-chan: clone depth1 17MB; GLB 3.252.440 byte, 1 mesh, 16 joint, Idle/Walk/Run, Draco+WebP+unlit, MIT. Tay mỗi bên 1 xương.
- pixiv VRM1 sample: 10.776.032 byte, VRM 1.0, 54 humanoid, 18 expression, spring/MToon/constraint, redistribution+commercial+modification Allow.
- Broadside Neve #1833: tải qua browser từ trang chính thức, zip 4.602.545 byte; VRM 4.601.884 byte, skin 69 joint, 54 humanoid, 17 blendshape, CC0, violent/commercial Allow. Không đăng ký/trả tiền.
- Lida fighter: MODEL-TERMS chỉ cho tham chiếu, cấm phát hành lại/bán sửa, không dùng avatar/game. Tải local 35.919.928 byte để parse: skin 59 joint, 54 humanoid, 18 expression. KHÔNG đóng zip giao. Clone toàn repo quá chậm (>99s, filter blob) nên dừng, chỉ lấy file tham chiếu.
- Mazat repo GitHub size ~916.963 KB, MIT; không clone lại vì đã nghiên cứu và RAM thấp.
- GitHub API một số repo trả rỗng (rate-limit/không rõ) nên số star/license lấy từ trang repo/search và file LICENSE thật khi có.
- Viết RESEARCH_vi.md; đóng gói zip gồm báo cáo + Neve + pixiv sample + DeepSeek GLB/scripts/LICENSE, loại Lida fighter.

## 2026-12-21 10:08 — Steven: người anime phải đẹp, có thể thay quần áo
- Neve/DeepSeek bị loại khỏi vai chính vì chưa đủ đẹp. Chuyển sang: VRoid CC0 Vivi/Vita/Victoria Rubin + Mazat export thật 2 outfit cùng mặt/tóc để chứng minh thay quần áo.
- Mazat export thật 2026-12-21: Lumi nữ Anime, shading Hoyo; A Woodland fairy dress 29.823.752 byte, B Midnight star gown 29.248.716 byte, cùng mặt/tóc hồng. Parse: VRM 1.0, 54 humanoid, skin 183 joint, 14 expression, mesh merged Face/Body/Hair, material outfit A/B khác rõ. Meta license trong file thiếu trường commercial/redistribution (chỉ name/authors trống/licenseUrl) dù trang Mazat tuyên bố dùng thương mại nhân vật export.
- Vivi/Vita/Victoria Rubin CC0: mỗi con 54 humanoid/15 expression, mesh Face/Body/Hair baked, material Tops/Shoes tách nhưng thay nguyên bộ phải Blender/VRoid. Mặt tự chấm 6-6,5/10.
- Mazat Face muc 1 (2026-12-21): Lumi doi Center part + Long waves, iris Ella->Raya, mat tim #9858cf, Eye size 21->25, Outer corner -18->3, Brow 133->153 Dark Brown height 2, Jaw -18->-26, Chin 0->6, Mouth -9->-18, moi #dc6377, Face paint Fawn. Export Mazat_Lumi_C_face_redesign.vrm. Gioi han: khong mi mat rieng, khong ma hong slider, khong ve texture/sculpt, hinh mat chi 4 slider.
- Mazat mat vong 2 + tu do (2026-12-21): bo Face paint, Eye 28/Outer 6/BrowH 4/Mouth -12/Chin 3/Jaw -26/lip #ea9777, export Mazat_Lumi_D_face_round2.vrm 29.369.076 byte. Dem editor that: nu 320 mon, nam 314 mon, chung 49 outfits/77 tops/56 bottoms/56 shoes; khac duy nhat Undershirts nu 8 nam 2. Co robe co phong (Wide sleeve/Wrap/Flared/Straight/Festival/Officer robe, Long/Moss tunic), 14 qipao, 3 yukata, Sakura kimono dress; khong hanfu/kiem khach dung nghia. Doi mau vai Primary- Quinary + hex + Apply PNG texture.
- Khu rang cua (2026-12-21 11:03): Steven hoi cach khu rang cua, da chot preset render Lumi/nhan vat 3D: render 2x do phan giai dich + MSAA (antialias:true, pixelRatio cap 2; EffectComposer thi bat MSAA tren render target) + downscale Lanczos, khong FXAA (mo mat/toc), SMAA neu con rang cua, TAA can than bong ma khi vung kiem nhanh; toc/vien trong suot bat mipmap+anisotropy, alphaTest khong qua cao, outline MToon mong khi render xa. Canh xa cast phu 1.5x du. Steven dap "ok". Chua render thu preset nay (RAM available ~157MiB luc ghi), ap dung o lan render Lumi that tiep theo.
