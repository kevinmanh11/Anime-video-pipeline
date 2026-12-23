# GNM của Google — nghiên cứu theo tiêu chí của Steven

Ngày kiểm tra: 2026-12-22. Nguồn chính: repo chính thức `google/GNM`, tài liệu GNM Shape/Head/Body/Prediction, technical report GNM Head và một benchmark độc lập đăng trong issue của repo. Chưa chạy thử local vì RAM khả dụng của máy Muse lúc kiểm tra chỉ khoảng 249 MiB.

## Kết luận khắt khe trước

**GNM không giải bài toán mặt anime đẹp cận cảnh và không thay Mazat/VRoid, See-through → LivLiv hay pi-H3.** Nó là mô hình người thật tham số hóa rất mạnh, nhưng đầu ra là hình học trần, không tóc, không quần áo, không texture da/mặt. Không gian identity học từ scan người thật trưởng thành nên không tự sinh tỉ lệ anime: mắt lớn, mũi/miệng tối giản, cằm nhọn, mi dày và silhouette tóc vẫn phải làm bằng asset/shader/sculpt riêng.

Giá trị thật của GNM với Steven nằm ở hai lớp phụ:

1. **Bắt biểu cảm từ ảnh/video thật hoặc clip mẫu** rồi chuyển thành 383 hệ số biểu cảm hoặc 68 kênh OpenXR để lái nhân vật khác, nếu nó bám được mặt anime ngoài miền huấn luyện.
2. **Base cơ thể người có rig và biến thiên tỉ lệ** cho blocking, cast phụ realistic, thử quần áo/motion, hoặc làm mannequin chuẩn để retarget.

Không nên dựng pipeline nhân vật chính quanh GNM trước khi test hai điểm chết: bám mặt anime và biến dạng cơ thể ở pose kiếm cực đoan.

## GNM là gì

GNM = **Generative aNthropometric Model**, đọc như “genome”. Đây không phải model sinh ảnh/video kiểu diffusion và cũng không phải một nhân vật anime đóng gói sẵn. Nó là họ mô hình thống kê tham số hóa: một mesh mẫu cộng các basis tuyến tính cho identity/biểu cảm, cộng rig linear-blend skinning cho pose.

Repo chính thức tại lúc kiểm tra có 7.613 sao, 673 fork, 277 commit, giấy phép Apache-2.0. Các mốc gần nhất:

- 2026-07-28: technical report GNM Head.
- 2026-12-17: GNM Head Prediction, bắt tham số đầu từ ảnh/video RGB một camera.
- 2026-12-21: GNM Body preview, cơ thể toàn thân + đầu + tay trong một rig.

Apache-2.0 phủ code và model theo tài liệu chính thức, dùng thương mại được. Đây là điểm thắng rõ so với nhiều model cơ thể/mặt học thuật bị giới hạn phi thương mại.

## Ba phần chính

### 1. GNM Head

- Mesh 17.821 đỉnh, gồm da mặt/đầu/cổ, nhãn cầu, răng/lợi trên-dưới và lưỡi.
- Identity 253 chiều: 170 đầu, 3 nhãn cầu, 80 răng.
- Biểu cảm 383 chiều: 100 vùng mắt trái, 100 vùng mắt phải, 150 mặt dưới, 32 lưỡi, 1 đồng tử. Khoảng điển hình −3 đến +3.
- Rig 4 khớp: cổ, đầu, mắt trái, mắt phải.
- UV UDIM 7 tile 1001–1007, tách da, mắt trong/ngoài, răng và lưỡi.
- Semantic sampler sinh identity theo nhãn như gender/ethnicity và biểu cảm như happy/surprise.
- Backend NumPy, JAX, PyTorch, TensorFlow; Python 3.12+.

Điểm mạnh thật là miệng/mắt có cấu trúc giải phẫu, không phải vỏ mặt rỗng. Khi mở miệng, răng/lưỡi/gaze có cơ sở hình học tốt hơn nhiều rig mặt đơn giản. Điểm yếu với anime cũng nằm ngay ở đó: cấu trúc càng đúng người thật càng xa mặt tranh vẽ. Spec biểu cảm không có vùng brow riêng; chuyển động mày phải suy ra trong vùng mắt, cần kiểm tra khi diễn ngạc nhiên/tức giận.

Số đo Google tự báo trong technical report: trên 15.000 scan giữ lại, sai số scan-to-mesh trung bình 0,748 mm so với FLAME 0,971 mm; fitting ảnh synthetic một góc nhìn là 1,683 mm so với FLAME 2,172 mm. Đây là số của Google trên pipeline/topology của Google, chưa phải benchmark độc lập trung lập. Nó chứng minh GNM mạnh ở mặt người thật, không chứng minh đẹp anime.

### 2. GNM Body preview

- Một mesh thống nhất 37.105 đỉnh, 37.000 quad / 74.000 tam giác: cơ thể, tay, đầu/mặt, nhãn cầu, răng/lợi, lưỡi.
- Tổng 930 bậc điều khiển: identity 352, biểu cảm mặt 383, pose 195.
- Identity tách 61 mode tỉ lệ xương theo từng bone và 291 mode bề mặt/mô mềm cho body, face, teeth, hand, eyes.
- 64 khớp điều khiển gồm thân/đầu/mắt, tay và đủ ngón, chân/bàn chân/ngón chân; thêm 24 khớp helper chống xoắn tay/chân thành tổng rig biến dạng 88 khớp.
- Dùng chung không gian biểu cảm 383 chiều với GNM Head nên biểu cảm bắt từ Prediction chuyển thẳng sang Body được.
- Identity của Head và Body **không dùng chung**: hệ số mặt 253 chiều từ Head không cắm thẳng vào lát face 100 chiều của Body. Muốn cùng một người ở cả hai model phải fit lại identity Body.
- Template cao 1,708 m, A-pose, chân chạm đất.
- Chưa có trained pose correctives. Rig swing-twist giảm candy-wrapper khi xoắn, nhưng gập cực đoan vẫn có thể mất thể tích hoặc tự xuyên bề mặt. Đây là rủi ro trực tiếp cho cúi né, vặn eo, gập khuỷu/gối và pose kiếm.
- Dữ liệu huấn luyện chủ yếu người trưởng thành Bắc Mỹ/châu Âu. Đầu ra chỉ là hình học trần, minimally clothed, không tóc/quần áo/phụ kiện/albedo.

Body mới là preview và chưa có technical report/benchmark toàn thân riêng tương đương Head. Không nên coi số 930 DoF là bằng chứng chất lượng diễn xuất; phần lớn là identity/biểu cảm, còn pose correctives quyết định thịt khi gập lại đang thiếu.

### 3. GNM Head Prediction

Pipeline bốn tầng:

1. **GLR** dự đoán 729 landmark 2D dày đặc, gồm vùng trong miệng, kèm độ bất định từng điểm. Preset `vit_large` khoảng 1,6 GB; `edge_xxs` khoảng 33 MB.
2. **GMR** là ViT-L khoảng 1,9 GB, từ crop mặt 252×252 dự đoán identity 253, biểu cảm 383, rotation 4 khớp và translation.
3. **Fitter** bằng JAX tối ưu lại theo landmark, prior giải phẫu, phạt va chạm và làm mượt thời gian; video dùng một identity chung cho cả clip.
4. **OpenXR Mapper** khoảng 2,7 MB chuyển 383 hệ số biểu cảm thành 68 blendshape OpenXR. Gaze vẫn phải lái bằng rotation mắt/đầu riêng; không nên hiểu 68 kênh là toàn bộ diễn xuất mặt.

Prediction chỉ bắt đầu/mặt, không bắt pose toàn thân. Muốn cơ thể chuyển động vẫn cần mocap/motion model/retarget riêng như Kimodo hoặc motion bank hiện có.

Một benchmark độc lập trong issue của repo, chạy CPU 12 nhân và JAX CPU mặc định, đo:

- GLR `edge_xxs`: khoảng 131 ms/ảnh; GLR `vit_large`: khoảng 10,47 giây/ảnh.
- GMR: khoảng 2,5 giây/ảnh.
- Fitter một ảnh: khoảng 125,8 giây, chưa kể khoảng 14–16 giây tiền xử lý.
- Peak RSS khoảng 11,1 GiB khi nạp cả hai model lớn, GNM, JAX và Mitsuba.

Đây không phải số chính thức và GPU/JAX CUDA có thể khác hẳn. Nhưng nó đủ để kết luận: **không mặc định coi Prediction là realtime hay rẻ cho 10 phút phim/ngày**. Nếu chỉ dùng GMR CPU khoảng 2,5 giây/frame, riêng 10 phút ở 18 fps đã là khoảng 7,5 giờ suy luận, chưa fitting. Muốn dùng sản lượng phải đo GPU, lấy mẫu keyframe, chỉ chạy cận mặt thoại, hoặc chưng cất/edge hóa thêm.

## Chấm theo tiêu chí của Steven

| Tiêu chí | Đánh giá | Lý do |
|---|---:|---|
| Mặt anime cận cảnh 8,5/10 | **Trượt** | Mặt người thật, không tóc/mi/texture anime; identity bị khóa trong phân phối scan người |
| Free + thương mại | **Đậu mạnh** | Apache-2.0 cho code/model theo tài liệu chính thức |
| Rigged sẵn | **Đậu một phần** | Body có 64 khớp + ngón tay + helper; nhưng chưa pose correctives, chưa phải VRM/GLB nhân vật hoàn chỉnh |
| Thay quần áo nam/nữ | **Trượt sẵn, tự dựng được** | Không tủ đồ, không tóc, không hanfu/kiếm; phải retarget/may đồ và cloth riêng |
| Biểu cảm/lip-sync | **Tiềm năng cao** | 383 biểu cảm, răng/lưỡi/mắt thật, Prediction → OpenXR 68 |
| Hành động kiếm | **Chưa chứng minh** | Thiếu pose correctives, chưa test retarget kiếm/grip/chân trượt |
| Chạy local | **Được nhưng nặng ở Prediction** | Shape nhẹ hơn nhiều; Prediction tải khoảng 3,5 GB model lớn và fitter CPU rất chậm trong benchmark độc lập |
| Sản lượng 10 phút/ngày | **Chưa đậu** | Chưa có số GPU end-to-end; không thể nhân frame mù quáng |

## Dùng vào pipeline hiện tại thế nào cho đúng

### Đường đáng test nhất: lớp bắt biểu cảm

Video diễn mẫu hoặc clip cận mặt → GNM Prediction → biểu cảm 383/OpenXR 68 + head/eye rotation → lớp retarget biên độ → Mazat/VRoid, nhân vật 2.5D hoặc LivLiv.

Việc khó không nằm ở xuất 68 số. Việc khó là nhân vật đích có đủ blendshape và biên độ anime hay không. VRoid/Mazat biểu cảm hạn chế; LivLiv có blink/gaze/lip nhưng miệng tự suy từng yếu. GNM có thể cấp tín hiệu miệng/mắt/mày dày hơn, nhưng vẫn cần mapping và khuếch đại có kiểm soát, nếu không mặt anime sẽ chỉ nhúc nhích rất nhẹ hoặc méo.

Câu hỏi quyết định là Prediction có bám mặt anime vẽ tay hay không. Tài liệu/diễn giải bên ngoài nói demo có mặt comic/3D ngoài miền huấn luyện, nhưng chưa có benchmark anime độc lập đủ tin để chốt pipeline.

### Đường thứ hai: mannequin cơ thể và tỉ lệ

GNM Body có thể sinh nhiều tỉ lệ cơ thể người trưởng thành, có tay/ngón và biểu cảm mặt trong cùng mesh. Nó hợp làm:

- mannequin blocking/camera/pose;
- base thử quần áo hoặc cloth;
- cast phụ realistic ở cảnh xa;
- chuẩn retarget motion trước khi chuyển sang nhân vật anime.

Nhưng Mazat đã có nhân vật anime + tủ đồ và export VRM. GNM chỉ thắng Mazat ở giải phẫu mặt/tay, biến thiên cơ thể và giấy phép rõ. Nó thua ngay ở hình ảnh cuối anime.

### Đường thứ ba: neo hình học cho video model

Render depth/normal/landmark/mesh overlay từ GNM đã fit để khóa pose đầu, gaze và biểu cảm khi sinh ảnh/video. Về lý thuyết 3DMM làm neo không gian cho diffusion. Với pipeline pi-H3 hiện tại, chưa rõ đường nạp control này có sẵn hay phải sửa model; đây là hướng nghiên cứu, không phải tính năng dùng ngay.

### Đường không nên làm trước: nặn GNM thành nhân vật anime chính

Có thể extrapolate PCA ngoài ±3, cộng displacement sculpt, vẽ texture toon, gắn tóc/quần áo anime và export GLB/VRM. Nhưng đó là dự án tạo nhân vật mới, không còn là “dùng GNM có sẵn”. Rủi ro là mặt vẫn realistic/uncanny, basis biểu cảm kéo theo giải phẫu người thật, và công sức vượt việc chỉnh Mazat/VRoid vốn đã đúng ngôn ngữ anime.

## Cổng test đề xuất

### Test A — Prediction trên mặt anime, quyết định sống còn

Dùng một ảnh mặt nữ hanfu chính diện, một ảnh 3/4 và một clip thoại 5 giây đã có. Chạy GMR trước, chưa fitter toàn clip; lấy mẫu khoảng 30 frame. Đo thời gian, RAM/VRAM, overlay landmark và đường cong blink/miệng/gaze/head pose.

Đậu nếu landmark bám mắt/miệng ở cả chính diện và 3/4, blink/miệng mở có biên độ rõ, identity không trôi thành người khác và không cần fitter quá chậm cho từng frame. Trượt một trong các điểm này thì không đầu tư retarget.

### Test B — Body pose kiếm

Sinh một body nữ/một body nam bằng identity, retarget một motion chém kiếm và một pose cúi né/vặn người. Kiểm tra khuỷu, vai, eo, gối, cổ tay, ngón tay cầm kiếm, chân trượt và tự xuyên. Đậu nếu không mất thể tích rõ ở khung hình cảnh xa/trung; cận cảnh vẫn không kỳ vọng thắng nhân vật anime.

### Test C — Retarget biểu cảm sang nhân vật đích

Chỉ chạy nếu Test A đậu. Map OpenXR 68 sang Mazat/VRoid hoặc LivLiv, quay 5 giây thoại và chấm riêng miệng, blink, gaze, mày. Đây mới là test chứng minh GNM có ích cho phim, thay vì chỉ fit đẹp trên mesh của chính nó.

## Khuyến nghị cuối

Giữ GNM ở vai **công cụ bắt biểu cảm và mannequin cơ thể dự phòng**, không đổi nhân vật chính sang GNM. Ưu tiên Test A trước; nếu mặt anime bám tốt, GNM có thể bổ sung đúng điểm yếu miệng/biểu cảm của hybrid. Nếu Test A trượt, chỉ theo dõi GNM Body khi pose correctives và công cụ export/retarget trưởng thành hơn.

## Nguồn

- Repo chính thức: https://github.com/google/GNM
- Trang dự án: https://google.github.io/GNM/
- GNM Head guide: https://github.com/google/GNM/blob/main/gnm/shape/README_HEAD.md
- GNM Body guide: https://github.com/google/GNM/blob/main/gnm/shape/README_BODY.md
- GNM Prediction guide: https://github.com/google/GNM/blob/main/gnm/prediction/README.md
- Technical report: https://arxiv.org/abs/2607.23687
- Benchmark Prediction độc lập trong issue repo: https://github.com/google/GNM/issues/391
