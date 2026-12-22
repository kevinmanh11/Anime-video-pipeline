# Đọc sâu Nerolithos vs OpenVibeModel

Ngày đọc: 2026-12-21. Đã tải bản sao tĩnh về `deep_read/nerolithos` và `deep_read/openvibemodel`, đọc tài liệu/script/ảnh demo. Chưa cài skill, chưa chạy script/test, chưa mở Blender.

## Kết luận ngắn

- **Nerolithos là đường thực dụng hơn cho Harbor/Steven**: nhỏ, headless-friendly, thừa nhận cần donor/base tốt, tập trung đầu ra GLB và QA sau export. Nhưng bằng chứng công khai yếu: chỉ một ảnh so sánh toàn thân, không cận mặt/biểu cảm/motion, không kèm model.
- **OpenVibeModel sâu nghề hơn hẳn**: 19 skill, khoảng 15.044 dòng Python, case Snow có concept/full/face/topology/expressions và nhật ký sửa nhiều ngày. Nhưng case chứng minh là kemono, làm bằng Astra 6.3 + nhiều vòng phản hồi người, không kèm `.blend`; vận hành gốc đòi Blender foreground + MCP, rất lệch môi trường headless của Harbor.
- Cách dùng đúng: lấy **Nerolithos làm khung donor -> GLB -> QA**, mượn của OpenVibeModel kỷ luật **net-head/net-body, review thẩm mỹ độc lập, kiểm tra nửa chừng biểu cảm/chuyển động**, và giữ holdout 45° của Anime Character Studio. Không bê nguyên một repo nào làm máy sản xuất.

## Nerolithos/anime-character-modeling-skill

### Quy mô thật

- 22 file, khoảng 1,5 MB; HEAD đọc ngày 2026-12-21 là `b8d188a`, commit 2026-12-13.
- Tài liệu cốt lõi rất ngắn: `SKILL.md` 2.197 byte, workflow 3.981 byte, portrait notes 2.416 byte, verification 3.333 byte, fringe 1.869 byte.
- Script thật chỉ gồm QA Blender, báo cáo GLB/VRM, contact sheet reference, tải asset có hash/license record và fixture kiểm tra. Không có script tự dựng mặt/tóc/thân/quần áo.
- Không có `.blend/.glb/.gltf/.vrm/.fbx` nhân vật trong repo.

### Điểm mạnh thật

1. **Donor-first là quyết định đúng.** Mặt anime dùng topology/morph/UV/weight của base tốt, chỉ fit landmark và vá biên cần thiết; tóc/thân/quần áo dựng riêng. Cách này tránh lỗi agent nặn mặt từ primitive hoặc remesh toàn cục làm hỏng vòng mắt/miệng.
2. **QA sau export cụ thể.** `blender_qa.py` kiểm tra biểu cảm bắt buộc blink/smile/surprise/angry/sad/A/I/U/E/O có delta thật, bone bắt buộc tồn tại, vertex weight không rỗng/tổng gần 1, pose làm mesh skin dịch chuyển thật; sau đó render front/quarter/profile/rear/high/low, biểu cảm, blink 25/50/75%, pose và hai hướng sáng.
3. **Trung thực về giới hạn.** Smoke fixture chỉ là hộp trừu tượng để chứng minh script phát hiện morph/skin và render round-trip; repo nói rõ không đo chất lượng mặt anime. Ảnh fan study ngoài MIT, không kèm reference/mesh/game project.
4. **Hợp headless.** QA chạy Blender background, không đòi giao diện live/MCP. Đây là lợi thế lớn trong môi trường Muse hiện chưa có Blender trong PATH và RAM thấp.

### Điểm yếu khắt khe

- Ảnh final toàn thân sạch, tỉ lệ tốt hơn bản from-scratch, tóc/outfit đọc rõ; nhưng mặt trong sheet quá nhỏ để chứng minh cận cảnh. Mắt kém sống hơn bản đầu, miệng rất nhỏ, fringe còn cảm giác mũ cứng, tay đơn giản, chân mịn kiểu búp bê. Harbor chấm ảnh final khoảng **7,5/10 toàn thân xa**, cận mặt chỉ suy đoán khoảng **6,5/10** vì không có ảnh cận.
- Số 138.828 triangle/57 morph/74 bone là inventory tự báo của case riêng, không phải benchmark chất lượng hay tốc độ.
- Không có thời gian làm, số vòng sửa, token, tỉ lệ fail, video quay đầu/biểu cảm/múa kiếm.
- Donor là nút thắt: nếu donor mặt chỉ 6/10 như VRoid hiện tại, workflow không tự biến nó thành 8/10. Nó giữ và thích nghi topology tốt, không tạo gu mặt mới.
- QA script cần profile map đúng tên armature/face mesh/bone/morph; render Cycles 4 sample chỉ là plate kiểm tra, không chứng minh shader đẹp trong renderer đích.

### Chấm cho bài toán Steven

- Tính thực dụng: **8/10**
- Bằng chứng công khai: **5,5/10**
- Tự động hóa dựng hình: **4/10**
- Hợp môi trường Harbor: **7/10**
- Khả năng ra hero character nếu donor tốt: **7/10**; nếu donor là VRoid hiện tại: **6–6,5/10**

## Somiona/OpenVibeModel

### Quy mô thật

- 214 file, khoảng 16 MB; HEAD đọc ngày 2026-12-21 là `401b4e6`, merge ngày 2026-12-20.
- 19 skill, khoảng 10.831 dòng Markdown trong `skills/` và 15.044 dòng Python; có board UI, audit topology/pose/map/hardsurface/print/pattern, rig/expression helper, tests.
- Không có `.blend/.glb/.gltf/.vrm/.fbx` nhân vật trong repo; Snow chỉ có concept/render/topology/expression images và nhật ký.
- Phạm vi phình rất rộng: head/body/rig/lookdev/hardsurface/blockbench/live2d/fabricate/imgen/teach/board. Phần liên quan trực tiếp tới Steven chỉ khoảng một phần ba hệ thống.

### Điểm mạnh thật

1. **Case Snow nhìn thật và đẹp trong họ kemono.** Concept -> full body giữ outfit/tail/marking tốt; face front/quarter/profile và net-head sạch; expressions/gaze/head tilt có sức sống. Harbor chấm ảnh Snow khoảng **8,2/10 toàn thân** và **8,3/10 cận mặt kemono**.
2. **Bài học nghề có số đo.** Nhật ký/lessons ghi lỗi thật: mắt sai do tỉ lệ lòng trắng/mí chứ không phải khoảng cách mắt; thu hẹp mặt ngoài khóe mắt 34,84 -> 26,82 mm; seam tai giảm góc pháp tuyến; blink nửa chừng xuyên mắt; outline shell gây cảnh báo mesh giả; quần áo xuyên ở frame nửa chừng.
3. **Kỷ luật net-head/net-body rất đáng lấy.** Tắt tóc/quần áo kiểm tra khối đầu/thân, tách render đẹp/topology sạch/chuyển động không xuyên thành ba bài toán riêng.
4. **Review hai đường.** Thẩm mỹ bằng mắt đa góc/đa sáng/đa pose, kỹ thuật bằng script topology/pose/deformation; không lấy script xanh thay mắt người.
5. **Rig/perform sâu.** Có helper bones, PSD, weight hygiene, expression L/R audit, viseme, avatar prep và handoff VRChat/Unity/VRM/UE/Godot/Warudo trên tài liệu/script.

### Điểm yếu khắt khe

- Snow là **kemono**, không phải nữ anime người/hanfu. Tài liệu anime-human có thật và khá sâu, nhưng repo không có case anime-human tương đương Snow để chứng minh.
- Snow làm bằng **Astra 6.3 + nhiều vòng quan sát/phản hồi người**; chính repo nói chưa test một prompt từ số 0 tái tạo toàn bộ nhân vật. Nhật ký kéo dài 2026-12-15 đến 2026-12-19, chưa kể thời gian trước đó.
- Không kèm model nên không kiểm tra được topology thật, weight, morph, rig, export hay độ bền khi múa kiếm; ảnh topology là bằng chứng gián tiếp.
- Vận hành gốc yêu cầu Blender 5.1+ foreground, MCP live, một canvas sống, undo push và không hạ cấp lặng lẽ sang headless. Harbor hiện không có Blender GUI/MCP tương đương; bê nguyên quy trình sẽ kẹt môi trường trước khi kẹt modeling.
- Hệ thống quá lớn cho một test đầu: 19 skill và board/plugin/setup dễ biến dự án nhân vật thành dự án hạ tầng.
- Code MIT nhưng Snow concept/render CC BY-NC-SA 4.0 và không được dùng làm base; chỉ học phương pháp.

### Chấm cho bài toán Steven

- Độ sâu nghề: **9/10**
- Bằng chứng kemono: **8,5/10**
- Bằng chứng anime-human: **4/10**
- QA/tự động hóa phụ trợ: **8/10**
- Hợp môi trường Harbor hiện tại: **3,5/10**
- Tốc độ sản xuất cast: **3/10**
- Tiềm năng hero character nếu có vòng người duyệt dài: **8/10**

## So trực diện

| Tiêu chí | Nerolithos | OpenVibeModel |
|---|---|---|
| Triết lý | Donor/base tốt + dựng phần riêng + GLB QA | Native quad từ khối sạch + review thẩm mỹ/kỹ thuật |
| Đầu ra chứng minh | Ảnh toàn thân final, inventory tự báo | Snow concept/full/face/topology/expressions + diary |
| Cận mặt anime người | Chưa chứng minh | Chưa chứng minh; mạnh ở kemono |
| Rig/expression | QA morph/pose sau export | Tài liệu/helper sâu, ảnh expression Snow tốt |
| Tốc độ | Nhanh hơn nếu donor tốt | Chậm, nhiều vòng người |
| Harbor chạy được | Headless QA hợp; modeling vẫn agent tự làm | Foreground MCP lệch môi trường |
| Rủi ro chính | Donor yếu thì mặt yếu | Sa vào hạ tầng/skill quá lớn, anime-human chưa có case |

## Cách test đề xuất

Không test toàn thân ngay. Dùng cùng một character sheet nữ hanfu và donor VRM hiện tại, chạy cổng theo thứ tự:

1. **Donor audit:** inventory GLB/VRM, render mặt 0/±30/±45/±60/±90, blink/smile/talk; nếu mặt donor dưới 6,5/10 thì dừng, đổi donor thay vì dựng outfit.
2. **Head/hair only theo Nerolithos:** giữ topology/morph donor, dựng tóc module riêng; mượn OpenVibeModel net-head và kiểm tra blink nửa chừng, holdout 45° của Anime Character Studio.
3. **Cổng qua:** cận mặt ít nhất 7,5/10, quay đầu không vỡ mắt/miệng/tóc, blink không xuyên mắt. Không qua thì loại, không dựng thân.
4. **Body/outfit/rig:** chỉ khi đầu qua cổng mới dựng hanfu/thân, export GLB, chạy QA morph/weight/pose và pose kiếm.
5. **Motion gate:** walk/turn/sit/sword swing/guard; kiểm tra tay cầm kiếm, tay áo, tóc, chân chạm đất và frame nửa chừng.

Điều kiện trước test thật: Steven duyệt cài/chạy Blender trong môi trường Harbor hoặc chọn chạy trên máy có Blender foreground. Chưa nên cài toàn bộ OpenVibeModel; chỉ trích phương pháp cần thiết vào checklist test.
