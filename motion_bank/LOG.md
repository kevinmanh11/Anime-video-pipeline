# LOG — Kiểm kê motion bank

## 2026-12-20 — Kiểm kê theo yêu cầu của Steven
- Bước 1: tra memory (anime_engine 12 primitives, v07–v14 tái dùng, v22 retarget CC0, nguồn motion free đã nghiên cứu).
- Bước 2: quét filesystem các thư mục `anime_fight_rig`, `anime_3d`, `model_alternatives_research`, `anisora_molab`, `imagine_media` đếm file theo loại.
- Bước 3: mở `anime_engine.py` liệt kê 12 primitives + thời lượng; đọc `VERSIONS.md` xác nhận tái dùng qua v07–v14.
- Bước 4: kiểm tra zip Kinemiq: 37 entry, 35 file GLB animation (gồm sinh hoạt: ngồi/đứng/nhặt đồ/nói chuyện/đi/chạy/nhảy/leo) nhưng mới giải nén dùng 4 file (Sword_slash, Idle_with_a_sword, Block_with_the_sword, Dodge_roll).
- Bước 5: liệt kê clip AI đã render (38 clip họ H3, 44 clip AniSora), sprite/character sheet trong imagine_media, 15 file BVH mocap CMU lưu trữ, GLB trong anime_3d.
- Lỗi gặp phải: không có lỗi kỹ thuật; lưu ý số file mp4 trong anime_fight_rig (274) phần lớn là 246 vòng lặp hanfu v23 trùng lặp, không tính là motion bank.
- Kết quả: viết `INVENTORY_vi.md` cùng thư mục, chấm độ phủ từng nhóm chuyển động cho tập phim 30 phút và liệt kê phần thiếu theo thứ tự ưu tiên.

## 2026-12-20 — Chụp ảnh 31 animation Kinemiq còn lại
- Steven yêu cầu xem ảnh 31 animation chưa dùng. Kế hoạch: giải nén GLB từ zip Kinemiq, retarget lên nữ kiếm khách VRM bằng pipeline retarget_render_v22.py sẵn có, chụp 3 mốc 25%/50%/75% mỗi animation, ghép 2 contact sheet có nhãn tiếng Việt.
- Lưu ý: kiếm vẫn gắn tay phải trong mọi pose vì model hiện tại; root motion ngang bị khóa tại chỗ để nhân vật không đi khỏi khung.
- Lỗi bản chụp đầu: nhãn dài tràn sang ô bên cạnh; chạy bộ/nước rút nhân vật rời khỏi khung vì mới khóa root tại điểm đầu; nhân vật nhỏ trong khung. Cách sửa: nhãn chỉ còn tên tiếng Việt + thời lượng, khóa hẳn hips XZ tại chỗ cho ảnh tĩnh, crop giữa khung trước khi thu nhỏ. Render lại cả 2 sheet và tự xem kiểm tra.
- Kết quả: kinemiq_31_sheet1.png (16 animation sinh hoạt/di chuyển) và kinemiq_31_sheet2.png (15 animation nhảy/leo/đấm/trúng đòn/zombie), mỗi animation 3 mốc 25/50/75%, đã tự xem kiểm tra. Nhận xét: ngồi/đi/chạy/nhảy đọc rõ; talking idle tay chắp trước ngực còn cứng và kiếm dựng đứng vướng; dance chuyển động nhỏ; hit ngực/đầu rất nhẹ; crouch váy hở; model là bản đồng phục trắng v22 chưa phải hanfu, kiếm gắn tay phải trong mọi pose.

## 2026-12-20 — Chỉnh động tác đứng thẳng
- Steven yêu cầu chỉnh động tác cho đứng thẳng sau khi xem 2 sheet Kinemiq. Kế hoạch: đo độ nghiêng thân/đầu của nhóm đứng-đi-nói chuyện, tìm nguyên nhân ở retarget hay animation gốc, áp hiệu chỉnh tư thế rồi chụp lại so sánh trước/sau.
- Đo thật: thân chỉ nghiêng 3-7 độ nhưng đầu cúi hệ thống 10-16 độ ở nhóm đứng/đi/nói chuyện (animation gốc, không phải lỗi retarget vì pose bind đầu thẳng 0 độ). Hiệu chỉnh phân bổ spine/chest/upperChest mỗi xương 1,5 độ ngửa, neck 4 độ, head 5 độ. Kết quả đo giữa clip: đứng thư giãn thân 3,1->0,4 độ, đầu -14,3->-1,0 độ; nói chuyện thân 2,6->0,1, đầu -16,3->-3,0; đi bộ thân 6,8->4,5 (giữ nghiêng tới tự nhiên khi đi), đầu -14,0->-0,5.
- Loại Walk_carrying khỏi hiệu chỉnh vì pose gốc đã ngửa người/ngẩng đầu, áp thêm làm xấu hơn; thay bằng Idle_sitting trong sheet so sánh. Script render_upright_fix.py, ảnh kinemiq_upright_before_after.png, đã tự xem kiểm tra.

## 2026-12-20 — Preview chuyển động sau khi chỉnh đứng thẳng (proactive follow-through)
- Lý do: bản chỉnh đứng thẳng mới được kiểm chứng bằng ảnh tĩnh giữa clip; ảnh tĩnh không lộ được đầu gật theo thời gian, seam khi loop, hay trượt chân khi đi. Tự làm tiếp bước kiểm chứng còn thiếu thay vì chờ Steven hỏi.
- Bước 1: viết `render_upright_preview.py` render nối tiếp 8 animation đã chỉnh (đứng thư giãn/nói chuyện/khoanh tay/tương tác/đi bộ/đi trang trọng/ngồi chờ/nhảy múa) ở 720×1280, 60fps, camera bám hips XZ để walk cycle có root motion thật, không khóa chân tại chỗ kiểu treadmill.
- Bước 2: đo độ nghiêng thân + pitch đầu trên **mọi frame** (không chỉ giữa clip) và độ lệch pose đầu-cuối để chấm seam loop; lưu profile hiệu chỉnh + số đo vào `upright_profile.json` để tái dùng, không để hiệu chỉnh chỉ nằm trong script chụp ảnh.
- Lỗi gặp phải: lần render đầu bị runtime restart cắt giữa chừng, file mp4 chỉ có 472/912 frame (7,87s) và chưa có `upright_profile.json`. Kiểm tra bằng ffprobe trước khi chạy lại, chạy lại toàn bộ thay vì nối file dở.
- Kết quả kiểm tra: `clips/v01_kinemiq_upright_preview.mp4` đủ 912 frame, 15,2s, 720×1280, 60fps, 2,4MB; trích contact sheet xem lại, nhãn và nhân vật rõ, không vỡ hình.
- Số đo toàn clip: đứng/nói chuyện/khoanh tay/tương tác thân nghiêng trung bình 1,0–1,3°, đầu quanh 0° (nói chuyện gật −4,0° đến +5,9° là nhịp gật tự nhiên); đi bộ giữ nghiêng tới trung bình 4,8° theo chủ đích; ngồi chờ thân còn nghiêng trung bình 6,5° (ngồi chúi tới, chưa thẳng hẳn); nhảy múa thân dao động tới 7,3° theo động tác. Seam loop: idle/nói chuyện/tương tác/ngồi gần như 0°, đi bộ lệch khớp tối đa 4,4°, nhảy múa 5,9° — loop được, nhảy múa là kém nhất.
- Điểm yếu còn lại, nói khắt khe: kiếm vẫn gắn cứng tay phải trong mọi pose sinh hoạt; model vẫn là đồng phục trắng v22 chưa phải hanfu; ngồi chờ chưa thẳng; đây là preview kiểm chứng chuyển động, chưa phải bank clip tách nền dùng ghép tập.

## 2026-12-20 — Ngồi chờ thẳng hẳn + bỏ kiếm pose sinh hoạt (v02)
- Steven chọn chỉnh tiếp ngồi chờ cho thẳng hẳn và bỏ kiếm khỏi các pose sinh hoạt. Kế hoạch: tăng hiệu chỉnh riêng cho Idle_sitting (thân thêm ~6 độ ngửa, bù neck/head để đầu không ngẩng quá), render bản không kiếm bằng cách loại triangle material Sword khỏi static mesh, render preview v02 cùng 8 animation và đo lại toàn frame.
- Hiệu chỉnh ngồi riêng: spine/chest/upperChest mỗi xương 4,5 độ (thân tổng 13,5 độ), neck/head 0 để đầu giữ nguyên pitch. Đo toàn frame: ngồi chờ thân nghiêng trung bình 6,5 -> 1,3 độ, max 2,0 độ, đầu trung bình +2,9 độ như cũ.
- Bỏ kiếm: loại 2.130 triangle material Sword khỏi static mesh (33.341 -> 31.211 tris), file static_nosword.bin tái dùng được cho mọi pose sinh hoạt.
- Kết quả: clips/v02_kinemiq_upright_nosword_preview.mp4, 912 frame, 15,2s, 720x1280, 60fps; contact sheet kinemiq_upright_v02_contact.png đã tự xem: kiếm mất hẳn, ngồi thẳng, tay đặt đùi tự nhiên. Điểm yếu còn lại: tay nói chuyện vẫn chắp cứng, nhảy múa thân dao động tới 7,3 độ, model vẫn đồng phục trắng v22.

## 2026-12-20 — Nghiên cứu repo/nguồn asset nhân vật anime 2D
- Steven yêu cầu nghiên cứu các repo có sẵn asset nhân vật anime 2D để bổ sung kho. Đối chiếu với phần thiếu trong INVENTORY_vi.md: thoại ~10%, biểu cảm ~15%, dàn cast cùng chuẩn, nam chính và hành động toàn thân.
- Phạm vi tra cứu: GitHub Live2D/Inochi2D/Spine/DragonBones/layered PSD, catalog tachie PSD, visual novel sprite pack, CC0/CC BY asset; kiểm tra điều khoản asset tách khỏi giấy phép code.
- Kết quả chính: Arcalune có 21 nhân vật gốc thương mại được, mỗi nhân vật 6 pose × 11 biểu cảm + blink/lip-sync; Broadside có 16 nhân vật CC0 × 6 biểu cảm; Sutemo có PSD modular nữ/nam/nữ trưởng thành/bán thân thương mại được; Inochi2D Aka/Midori CC BY 4.0; Pink Sakura trong live2d-agent-kit CC BY 4.0 với 14 motion.
- Lỗi/rủi ro phát hiện: nhiều repo tưởng free nhưng asset không sạch — LivLiv cấm bạo lực và generate nhân vật khác bằng AI; Inkinesis không cấp quyền asset cho 30 rig mẫu; DragonBones asset CC BY-NC-SA; Noraneko phi thương mại; Eikanya/Azhar/My-Spiritual-Solace/GI Spine là nhân vật trích game/anime có bản quyền.
- Kết luận ghi ở ASSET_2D_REPOS_vi.md: nguồn có sẵn lấp tốt bank thoại/biểu cảm/cast phụ, nhưng không nguồn sạch nào giải quyết đấu kiếm/hanfu/toàn thân hành động đúng chuẩn; chưa tải asset trong bước nghiên cứu này.

## 2026-12-20 — Manifest + contact sheet asset 2D (ban nhe, tuan tu)
- Boi canh: tai xong Arcalune 21/21, Inkinesis 60/60 SHA khop, LivLiv 23, Broadside/Sutemo/Inochi2D co file; Pink Sakura 404. Manifest/contact sheet con thieu vi RAM available chi ~0,15-0,3 GiB (Balloon chiem ~6 GiB).
- Cach lam nhe RAM: script build_asset2d_manifest.py chi doc muc luc zip (khong giai nen hang loat), trich 1 anh neutral/nhan vat vao bo nho, xu ly tuan tu tung anh, canvas contact sheet ~10 MB. RAM available truoc khi chay ~736 MiB (Balloon da nha bot), sau chay ~581-746 MiB, khong OOM, chay ~6 giay.
- Ket qua: asset_2d_manifest/MANIFEST_asset2d.csv (97 muc: Arcalune 21, Broadside 16, Sutemo 4, Inochi2D 2, Pink Sakura 1 thieu, LivLiv 23, Inkinesis 30), MANIFEST_asset2d.md, contact_sheet_tier1.png (37/37 preview), contact_sheet_restricted.png (53/53 preview). Da tu xem ca 2 sheet.
- Nhan xet truc quan kha khe: Arcalune nhieu nhan vat ti le chibi/idol de thuong, khong phai nu kiem khach truong thanh; Broadside lo ro chat render 3D mat nho/mem, lech phong cach manh so Arcalune. LivLiv/Inkinesis truc quan gan chuan anime truong thanh da dang nam/nu hon han nhung can dieu chinh cach dung theo rui ro giay phep (nguyen tac Steven: khong loai cai gi ca, ve dieu chinh thoi).
- Chua xong: Sutemo/Inochi2D chua render preview PSD/INX, chua audit layer; Pink Sakura chua tai duoc; chua cham can mat tung nhan vat.
