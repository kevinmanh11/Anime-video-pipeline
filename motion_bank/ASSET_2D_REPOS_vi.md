# Nghiên cứu repo/nguồn asset nhân vật anime 2D bổ sung kho
Ngày: 2026-12-20. Tiêu chí: nhân vật gốc, dùng được cho video/thương mại, có biểu cảm/pose/layer/rig, bổ sung phần thiếu của kho hiện tại (thoại ~10%, biểu cảm ~15%, dàn cast cùng chuẩn). Chấm khắt khe: giấy phép code không tự động bao phủ asset nhân vật.

## Kết luận ngắn
Có nguồn đáng nhập, nhưng **không nguồn nào giải quyết cảnh hành động/đấu kiếm chất lượng anime**. Giá trị thật nằm ở bank thoại/biểu cảm/cast phụ. Ba nguồn mạnh nhất:
1. **Arcalune Tachie** — 21 nhân vật gốc thương mại được, mỗi nhân vật 6 pose × 11 biểu cảm, PSD/PNG, mắt/miệng cho blink/lip-sync.
2. **Broadside 2037** — 16 nhân vật CC0, 6 biểu cảm, full-body/bán thân/portrait; giấy phép sạch nhất.
3. **Sutemo** — PSD modular nữ/nam/nữ trưởng thành/bán thân, >10 biểu cảm + outfit/tóc, thương mại được; dựng biến thể cast nhanh.

Điểm yếu chung: phong cách hiện đại/idol/học đường, không khớp hanfu/kiếm hiệp; trộn nhiều nguồn trong cùng series sẽ lộ lệch nét. Nên chọn một họ hình ảnh cho một series, các nguồn còn lại làm bank tham chiếu/diễn viên phụ.

## Nhóm A — Nên nhập kho sau khi tải và kiểm tra file thật

### 1. Arcalune Tachie (catalog, không phải GitHub repo)
- URL: https://arcalune.com/en/tachie
- Nội dung: mỗi nhân vật 6 pose × 11 biểu cảm = 66 PNG biểu cảm, PSD layer mắt/mày/miệng, PNG blink/lip-sync cho YMM4/PSDTool.
- Nhân vật gốc thương mại được: 21 nhân vật (Nanami Lala, Shimotsuki Sena, Katagiri Misaki, Kozuki Mirei, Watanuki Miru, Hibino Rui, Mashiba Yui, Sumikawa Nina, Fumino Kaoru, Komaki Rino, Hodaka Hina, Fujishiro Kaname, Komori Kohaku, Chigusa Minto, Akemiya Mia, Kurebayashi Niko, Awase Minamo, Hachiya Mieru, Aimori Ruri, Amamiya Meru, Shirakumo Yura).
- Điều kiện trang chính: nhân vật gốc dùng mục đích kiếm tiền được, credit tùy chọn, không phân phối lại PSD/PNG như asset độc lập. Nhân vật Tohoku/Zundamon là fan work phi thương mại — loại khỏi kho sản xuất.
- Lưu ý khắt khe: toàn bộ sprite do AI tạo; cần đọc file điều khoản trong từng zip trước khi sản xuất. Chủ yếu nữ/idol hiện đại, chỉ vài nam; pose sinh hoạt/thoại, không có chiến đấu.
- Giá trị cho kho: **cao nhất cho thoại + phản ứng**. Sena/Misaki/Mirei gần khí chất lạnh/huyền bí nhất nhưng vẫn không phải hanfu.

### 2. Broadside 2037 — Free Visual Novel Sprites
- URL: https://broadside2037.com/free-visual-novel-sprites
- Nội dung: 16 nhân vật, mỗi nhân vật 6 biểu cảm (neutral/joy/angry/sorrow/fun/blink), 3 cỡ: bán thân 1000×1200, toàn thân 800×1200, portrait 512×512, PNG nền trong.
- Giấy phép: CC0 1.0, thương mại/sửa/cắt ghép không cần credit.
- Lưu ý: render từ model 3D, một pose duy nhất, streetwear London tương lai gần, độ phân giải vừa phải; cận mặt lớn sẽ mềm.
- Giá trị: cast phụ sạch giấy phép nhất; có thể dùng làm ảnh khóa/tham chiếu mà không vướng điều khoản AI riêng.

### 3. Sutemo — Female/Male/Mature/Halfbody Character Sprite
- URL: https://sutemo.itch.io/female-character ; https://sutemo.itch.io/male-character-sprite-for-visual-novel ; https://sutemo.itch.io/female-mature-anime-sprite ; https://sutemo.itch.io/halfbodyfemalesutemo
- Nội dung: PSD một file/pack, 5 màu tóc, tổ hợp tóc trước/sau, khoảng 10+ biểu cảm và outfit. Bản nữ gốc 1011×1145, bản nam 1158×1287.
- Điều kiện: dùng cá nhân/thương mại (gồm video) được; không bán lại sprite độc lập, không làm character creator từ asset.
- Lưu ý: bust-up/half-body, một pose nền, cùng một khuôn mặt gốc nên biến thể dễ bị nhận ra là cùng người đổi tóc/đồ.
- Giá trị: dựng nhanh dàn phụ cùng nét cho cảnh thoại; không đủ toàn thân/hành động.

### 4. Inochi2D example-models — Aka & Midori
- URL: https://github.com/Inochi2D/example-models
- Nội dung: 2 nhân vật rigged Inochi2D, có PSD nguồn; giấy phép CC BY 4.0.
- Lưu ý: repo chứa Git LFS reference, tác giả dặn không clone repo để lấy model; tải từ trang download Inochi Creator/Session. Chỉ 2 nhân vật, cũ.
- Giá trị: mẫu rig 2D sạch giấy phép để test pipeline thoại; không đủ làm cast.

### 5. Ariakage/live2d-agent-kit — Pink Sakura
- URL: https://github.com/Ariakage/live2d-agent-kit
- Nội dung: 1 nhân vật Live2D hoàn chỉnh, 30 layer, 41 parameter, 14 motion (wave, finger heart, hand-to-chin, idle, blink, speech bob), 8 preset biểu cảm, texture HD.
- Giấy phép: asset Pink Sakura CC BY 4.0; code repo MIT/GPL tách riêng.
- Lưu ý: chỉ 1 nhân vật nữ; motion thoại/gesture nhẹ, không chiến đấu.
- Giá trị: test rig thoại chất lượng cao và học cấu trúc layer/motion; đồng thời repo là workflow tạo Live2D cho nhân vật của mình.

### 6. Live2D official sample models
- URL điều khoản: https://www.live2d.com/eula/live2d-sample-model-terms_en.html
- Nội dung: nhóm nhân vật gốc gồm Haru, Mao Niziiro, Hiyori Momose, Rice Glassfield, Ren Foster, Shizuku, Chitose, Hibiki, Miara, Kei, Izumi, Epsilon, Koharu/Haruto, Tororo/Hijiki, Nito, Mark-kun, Wankoromochi, v.v.; rig/motion/expression chất lượng cao.
- Điều kiện: theo Free Material License + điều khoản sample; phải ghi copyright notice. Một số nhân vật cấm đổi thiết kế (Hiyori, Miara), Shizuku phải giữ tên/setting. Collaboration characters (Jin Natori, Tsumiki Harugasa) phi thương mại, không sửa/phân phối — loại.
- Lưu ý khắt khe: đây là nhân vật của Live2D, không biến thành cast gốc của series được nếu bị cấm redesign; chỉ hợp vai khách mời/sample hoặc học rig.
- Giá trị: chuẩn chất lượng rig thoại; không phải kho cast sở hữu.

## Nhóm B — Dùng có điều kiện, không đưa vào pipeline chính

### LivLiv Player — 23 nhân vật
- URL: https://github.com/livliv-dev/player
- Nội dung: 23 nhân vật .livliv, thở/chớp/nhìn/nói/lip-sync, 4 nhân vật full-body; cá nhân thương mại được nếu credit.
- Chặn cứng cho hướng hiện tại: giấy phép cấm nội dung bạo lực, cấm train/fine-tune AI và cấm dùng để generate nhân vật khác; công ty thương mại phải xin phép; không bán asset/merch.
- Kết luận: chỉ hợp cảnh thoại phi bạo lực trình diễn trực tiếp; **không dùng làm tham chiếu pi-H3, không dùng đấu kiếm**.

### Chiara/Tenshi Yoru — Female character sprites
- URL: https://tenshi-yoru.itch.io/free-vn-sprites
- Nội dung: canvas 1360×2160, 2 body, 2 pose, 14 tóc, 11 đồ, 7 mắt, 14 mày, 8 miệng; thương mại được nếu credit.
- Chặn: cấm dùng với AI để tạo asset mới; không dùng làm base vẽ lại, chỉ đổi màu.
- Kết luận: sprite trực tiếp được, tránh pipeline AI.

### Breezy — Visual Novel Sprites
- URL: https://breezy-the-cat.itch.io/visual-novel-sprites
- Nội dung: 4 nhân vật PSD/PNG, mỗi nhân vật >5 biểu cảm, một nhân vật 18 biểu cảm.
- Mâu thuẫn: ghi CC0 nhưng đầu trang ghi “DO NOT USE MY WORK FOR GENERATIVE AI”.
- Kết luận: chỉ dùng trực tiếp nếu thích nét; tôn trọng yêu cầu tác giả, không đưa vào AI pipeline.

### Inkinesis — 30 example avatars
- URL: https://github.com/codewayco/Inkinesis
- Nội dung: 30 rig mẫu từ 94 nhân vật đánh giá, mỗi rig có Inochi2D .inp + Live2D package, tay/chân cử động, biểu cảm.
- Chặn giấy phép: LICENSE-ASSETS.md nói rõ không cấp thêm quyền asset; việc dùng/phân phối phụ thuộc điều khoản dịch vụ tạo ảnh và quyền đầu vào.
- Kết luận: **chỉ nghiên cứu/test nội bộ**, không nhập kho sản xuất. Giá trị thật là code prompt-to-rig Apache-2.0 cho nhân vật của mình.

### DragonBones Demos
- URL: https://github.com/DragonBones/Demos
- Nội dung: demo armature/rig 2D nhiều animation.
- Giấy phép asset CC BY-NC-SA 4.0; phong cách cũ, không đúng anime đẹp.
- Kết luận: học cấu trúc rig/action, không dùng sản xuất thương mại.

### NoranekoGames Yume Series
- URL ví dụ: https://noranekogames.itch.io/miki ; https://noranekogames.itch.io/aiko
- Nội dung rất giàu pose/outfit/biểu cảm, một số asset 4K, PSD editable.
- Chặn: không dùng thương mại.
- Kết luận: loại khỏi kho sản xuất dù nội dung tốt.

## Nhóm C — Loại bỏ
- **Eikanya/Live2d-model, AzharRizkiZ/Live2D-Model, imuncle/live2d**: bộ sưu tập model trích từ game/anime; giấy phép repo không bao phủ nhân vật gốc. Chỉ xem cấu trúc, không nhập kho.
- **esonhjz/My-Spiritual-Solace**: PSD/CMO3/MOC3 của nhân vật có bản quyền, chỉ học tập/phi thương mại.
- **Senkin219/GI-Character-Spine**: Spine nhân vật Genshin Impact của HoYoverse.
- **LangCore Live2D Studio asset**: CC BY-NC-ND 4.0, phi thương mại/không phái sinh.
- **Pixel/sprite sheet CC0 số lượng lớn**: nhiều nhưng pixel/chibi/game sprite, dưới chuẩn cận mặt và chuyển động anime Steven muốn; chỉ hợp NPC xa/minigame.

## Đối chiếu phần thiếu của kho
| Phần thiếu | Nguồn bổ sung tốt nhất | Mức lấp đầy thực tế |
|---|---|---|
| Thoại + khẩu hình | Arcalune, Pink Sakura, Live2D samples | Tốt cho cảnh đứng nói; vẫn thiếu đi lại khi nói, tương tác vật lý |
| Biểu cảm/phản ứng | Arcalune 11 mặt, Sutemo 10+, Broadside 6 | Lấp mạnh bank phản ứng tĩnh/bán thân |
| Dàn cast | Arcalune 21, Broadside 16, Sutemo modular | Nhiều người nhưng lệch phong cách giữa các nguồn |
| Nam chính/phụ | Sutemo male, Broadside, Arcalune vài nam, Ren Foster | Có lựa chọn, chưa có nam kiếm khách đúng chất |
| Toàn thân/hành động | Broadside toàn thân tĩnh; Inkinesis rig tay chân nhưng vướng giấy phép | Yếu; không thay pi-H3/VRM |
| Đấu kiếm/hanfu | Không nguồn sạch nào đạt | Vẫn phải tự tạo bằng ảnh khóa + pi-H3 hoặc VRM |

## Đề xuất nhập kho theo tầng
- **Tầng 1 (tải + audit file thật):** Arcalune 21 nhân vật gốc, Broadside 16 CC0, Sutemo 4 pack, Inochi2D Aka/Midori, Pink Sakura.
- **Tầng 2 (chỉ khi chấp nhận điều kiện):** Live2D original samples cho vai sample/học rig; Chiara/Breezy dùng trực tiếp không AI.
- **Không nhập sản xuất:** LivLiv cho hướng đấu kiếm/AI, Inkinesis examples, DragonBones, Noraneko, mọi collection trích game/anime.

Bước tiếp theo hợp lý: tải Tầng 1, kiểm tra độ phân giải/layer/điều khoản trong zip, dựng contact sheet + manifest nhãn (nhân vật/giới tính/pose/biểu cảm/outfit/giấy phép/được dùng AI hay không). Chưa tải trong nghiên cứu này.
