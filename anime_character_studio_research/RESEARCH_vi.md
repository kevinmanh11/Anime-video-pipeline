# Anime Character Studio — nghiên cứu repo

Ngày đọc: 2026-12-21 (Asia/Saigon)
Repo: https://github.com/ycwdjb599-hub/anime-character-studio
HEAD đọc tĩnh: 71738de151ba63aef6c9b68d9f3dad42a7cc983f (2026-12-19)
Trạng thái lúc đọc: tạo 2026-12-17, 7 commit, 222 star, 13 fork, 3 release. Chưa chạy code/test/render.

## Kết luận khắt khe

Đây không phải model image-to-3D và không phải máy bấm nút ra nhân vật toàn thân rigged. Nó là một Codex skill: bộ chỉ dẫn cho agent dựng/sửa nhân vật trong Blender từ tranh/turnaround, kèm một generator đầu tham số và công cụ QC render nhiều góc. Giá trị thật nằm ở phương pháp khóa mặt nhiều góc + vòng lặp sửa góc yếu nhất, không nằm ở asset có sẵn.

Ảnh demo A-Jian đẹp hơn họ VRoid ở cận mặt theo phong cách tranh minh họa Trung Hoa mềm/painterly, nhưng project, trang phục và video nguồn của A-Jian không nằm trong repo; README thừa nhận nhân vật demo trải qua nhiều vòng modeling, chọn lọc của người và tinh chỉnh. Không có số giờ, chi phí token/model hay tỉ lệ thành công trên nhân vật khác, nên không thể suy ra cài skill là ra chất lượng demo.

## Repo thật sự chứa gì

- `SKILL.md` + references: quy trình tiếp nhận reference, dựng đầu, toàn thân/rig, QC đa góc, xử lý lỗi mặt nghiêng/mắt xa/má/hàm/tóc.
- Generator đầu Blender tham số: mặt, tai, mắt/mi/mày/miệng, tóc các kiểu knot/double/cap/bob/none, hoa/phụ kiện dạng nét, cổ và collar/bust đơn giản.
- Rig đầu tối thiểu Neck + Head; điều khiển Blink.L/R, Smile, Talk, Gaze, LookUp bằng shape key/driver.
- Công cụ trích frame video turnaround, render kiểm tra 0/±30/±45/±60/±90/180 độ + tilt + biểu cảm + orbit, so đường viền hai ảnh đã căn chỉnh, tạo viewer/MP4 turntable.
- Hai profile đầu mẫu. Không có model A-Jian, không có outfit demo, không có generator thân/tay/chân/quần áo, không có exporter VRM/GLB chuyên dụng.

## Điểm mạnh đáng lấy

1. **Khóa mặt bằng nhiều góc, giữ 45° làm holdout:** dựng bằng 30°/60°, sau đó kiểm tra 45° chưa dùng để fit; tránh tự lừa bằng chính góc đã chỉnh.
2. **QC đúng chỗ đau của anime 3D:** mắt xa còn lộ bao nhiêu ở 45–60°, má chuyển xuống hàm, thái dương, tai, sau đầu/tóc, biểu cảm khi quay; sửa góc tệ nhất rồi kiểm tra góc kề, phía đối diện và chính diện đã duyệt; regression thì rollback.
3. **Phân biệt dữ kiện và suy đoán:** reference nào chứng minh góc nào, góc nào là inferred; không bịa điểm giống; tách báo cáo hình ảnh khỏi kiểm tra kỹ thuật.
4. **Đầu tham số có gu:** vertex-color/emission, mắt vẽ trên bề mặt cong, tóc có vệt lược/sợi bay, biểu cảm cơ bản. Demo cận mặt tự chấm khoảng 7,8–8,2/10 trong đúng phong cách painterly của nó, cao hơn cận mặt VRoid hiện tại khoảng 6/10; đây là chấm ảnh demo, không phải kết quả chạy thử.
5. **Hợp nhân vật gốc/hanfu:** workflow bắt đầu từ character sheet của mình, không phụ thuộc thư viện asset; demo cũng thiên về trang phục Trung Hoa.

## Điểm yếu / giới hạn

1. **Toàn thân chỉ là chỉ dẫn cho agent.** Thân, tay, ngón, quần áo nhiều lớp, rig toàn thân, skin weight, kiểm tra đi/nhảy/gập tay đều phải agent tự dựng trong Blender. Không có base mesh toàn thân, wardrobe, motion hay spring bone đi kèm.
2. **Phụ thuộc agent mạnh và vòng lặp dài.** README khuyên bật Persistent mode và chọn Ultra/Max nếu có. Chất lượng phụ thuộc năng lực agent + số vòng render/sửa + mắt người duyệt, không phải một checkpoint cố định.
3. **Đầu mẫu hẹp:** nữ trẻ/tranh mềm, đối xứng, tóc búi/bob/cap; chưa thấy nam, người lớn tuổi, tóc dài xõa kiếm khách, mặt góc cạnh anime cel, hay nhiều chủng nhân vật. Phong cách demo chưa chắc khớp cảnh anime cel + VRoid hiện tại.
4. **Rig/export chưa nối pipeline Steven:** chỉ Neck/Head, object gắn cứng theo bone, không skin deformation toàn thân, không VRM expression/spring bone, material emission/vertex-color và driver Blender khó mang nguyên vẹn sang VRM/GLB/web. Muốn dùng với UAL/Kimodo/UniMate vẫn phải dựng thân + rig humanoid + retarget từ đầu.
5. **Không giải quyết sản lượng video:** đây là khâu tạo một nhân vật chủ lực tốn nhiều vòng lặp; không tạo motion, không tăng tốc pi-H3, không thay lớp cận mặt/cao trào của pi-H3 trong sản xuất hằng ngày.
6. **Repo rất mới và thiếu giấy phép rõ ràng:** tạo 2026-12-17, 7 commit; root không có file LICENSE trong bản đọc. Theo nguyên tắc của Steven là không loại bỏ vì giấy phép, vẫn giữ trong hộp công cụ nhưng không coi là open-source/free dùng thương mại đã rõ quyền.
7. **Môi trường hiện tại chưa sẵn:** Muse local không có Blender trong PATH và RAM available lúc kiểm tra khoảng 614 MiB; chưa chạy script/test/render nên mọi nhận định chất lượng ngoài ảnh demo đều là ước lượng.

## So với các hướng đang có

- **Mazat:** thắng về tốc độ đẻ nhiều cast phụ/biến thể và export VRM rigged sẵn; thua Anime Character Studio về tiềm năng cận mặt có gu riêng.
- **VRoid hiện tại:** thắng về thân/rig/spring bone/expression và nối motion; thua về cận mặt.
- **Charakuru:** gần hơn ở đầu ra VRM toàn thân từ ảnh nhưng phụ thuộc dịch vụ/agent ngoài; repo này minh bạch hơn về QC mặt nhưng để agent tự làm phần thân.
- **pi-H3:** vẫn thắng hình ảnh cuối cận mặt/hành động và tốc độ sản xuất cảnh; repo này chỉ có thể tạo một nhân vật 3D chủ lực nhất quán để dùng lâu dài, không thay video model.

## Cách dùng hợp lý cho Steven

Không dựng pipeline chính quanh repo này. Giá trị thử nghiệm cao nhất là một test **head-only có cổng loại bỏ**: lấy một nhân vật nữ gốc của Steven, khóa character sheet + turnaround, dựng đầu/bust, render 0/±30/±45/±60/±90 + blink/smile/talk + orbit, chấm khắt khe cạnh VRoid và pi-H3. Chỉ khi cận mặt đạt khoảng 7,5/10 trở lên và giữ được khi quay mới đáng đầu tư thân/rig humanoid. Nếu dưới ngưỡng, chỉ giữ lại phương pháp QC đa góc/holdout 45° cho mọi test nhân vật sau này.

Chưa chạy code của repo; muốn test thật cần Steven duyệt chạy script và quyết định môi trường Blender (cài local trong Muse hoặc máy/molab phù hợp).
