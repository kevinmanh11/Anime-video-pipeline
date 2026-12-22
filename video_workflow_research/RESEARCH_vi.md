# Nghiên cứu quy trình / skill video AI chuyên nghiệp — 2026-12-21

Phạm vi: X, Threads, GitHub. Mục tiêu áp dụng: pipeline local pi-H3/MiniMax H3 của Steven, anime dài, nhân vật nhất quán, 10 phút/ngày, chờ Steven chốt khóa mới render.

## Kết luận khắt khe trước

1. **Không có skill nào bấm nút là ra tập phim đạt chuẩn.** Phần lớn repo là phương pháp prompt + cấu trúc thư mục + cổng duyệt; chất lượng vẫn phụ thuộc ảnh khóa, model video và QC. Star cao chỉ chứng minh độ phổ biến, không chứng minh tỉ lệ shot dùng được.
2. **Điểm chung của workflow tốt không phải prompt dài.** Nó là: bible/canon khóa trước → asset sheet → storyboard/animatic → duyệt still → render draft → QC từng shot → sửa đúng đoạn lỗi → ghép. Prompt chỉ là một khâu.
3. **Lỗi hôm nay của cảnh Quách Tĩnh/Hoàng Dung/Hồng Thất Công là lỗi quy trình, không phải thiếu model:** nhân vật trôi giữa cảnh, thêm người, sai người bắn chưởng, rồng xuất hiện lại sau khi biến mất. Các workflow tốt đều có cơ chế chặn đúng 4 lỗi này: locked phrase + REF ID, đếm người/blocking trong shot contract, beat theo giây có trạng thái kết thúc, QC frame theo giây trước khi giao.
4. **Đáng học nhất cho Steven:** cấu trúc 12 skill của drama-skills, phương pháp stills-first/repair-before-reroll của ai-film-production, và recipe H3 long-form/identity-anchor. ViMax đáng học kiến trúc multi-agent nhưng nặng và thiên API cloud. Không nên cài nguyên một bộ rồi chạy mù.

## GitHub — các ứng viên thật

### 1. zenstory-ai/drama-skills — gần nhất với sản lượng truyện dài
- 12 agent skill MIT cho Claude Code/Codex: viết tập, asset, image prompt, storyboard, video prompt, produce, edit, breakdown, review. Có interface Seedance, GPT Image, **MiniMax H3**, speech, music.
- Cơ chế giữ nhất quán: continuity lock chỉ khóa chi tiết không đổi theo cốt truyện; locked phrase dán nguyên văn vào prompt; `IMG-*`/`PLAN-*`/`REF-*` tách prompt, kế hoạch đính kèm và file ảnh thật; mỗi shot có first-frame prompt + danh sách nhân vật/bối cảnh/prop phải giữ.
- Sản xuất chỉ chạy sau khi người dùng xác nhận batch đã preview — khớp quy tắc “chờ Steven chốt mới render”.
- Yếu: tài liệu/tên file gốc tiếng Trung, thiên short drama/motion comic; chưa có bằng chứng tỉ lệ shot đậu trên anime hành động dài.
- Nguồn: https://github.com/zenstory-ai/drama-skills/blob/main/docs/open-source-short-drama-pipeline.md

### 2. iret77/ai-film-production — phương pháp đạo diễn sâu nhất
- Skill MIT, 25 chương, profile riêng cho MiniMax H3 theo guide chính thức; vẫn Seedance/Higgsfield-first. Ít star (15 lúc kiểm tra) nên độ phổ biến thấp, nhưng nội dung có nhãn nguồn/độ tin cậy và A/B test nội bộ.
- Nguyên tắc cốt lõi: stills-first; canon before invention; references over prose; repair before reroll; ellipsis over simulation (model không render nổi thì cắt/ám chỉ bằng dựng phim).
- Quy trình storyboard-first 9 cổng: idea → bible + beat lint → storyboard + continuity plan → animatic → sheets → 3D blockout → location anchors → draft takes → production takes.
- Mỗi prompt qua 7 bước: canon, routing, references, writing, lint, delivery, review. Take đúng 90% thì sửa 10%, không reroll toàn bộ. Mọi thứ được duyệt trở thành canon trong production bible sống.
- Yếu: nặng, dễ biến thành nghi lễ giấy tờ nếu áp nguyên cho 10 phút/ngày; cần rút thành checklist máy kiểm được.
- Nguồn: https://github.com/iret77/ai-film-production

### 3. alperktt/awesome-minimax-h3-skills — áp dụng trực tiếp nhất cho pi-H3
- Bộ skill H3: prompt writer, ComfyUI runner, local setup, workflow recipes, storyboard-grid prompter.
- Recipe long-form: chain shot bằng last frame làm keyframe đầu shot sau + **identity anchor cố định** để drift không cộng dồn; global prompt giống hệt mọi cảnh, chỉ thêm action/thoại của shot; cắt 2 frame + 0,25 giây audio ở đầu clip nối để hết nhịp khựng.
- Nhất quán nhân vật: dùng **cùng một file reference** cho mọi clip, không vẽ lại reference từng clip; reference lớn hơn output, cùng tỉ lệ khung; retention list cụ thể mặt/trang phục/palette; không giao danh tính cho shot quá xa — wide để thiết lập, medium/close để nhận diện.
- Blocking rẻ trước: 832×480/short rung kiểm cấu trúc, timing, audio rồi mới nâng cấp. Prompt hỏng ở draft thì final chỉ là bản hỏng đắt hơn.
- Cảnh báo: một số nhận định là kinh nghiệm cộng đồng, chưa phải số đo của Steven trên pi-H3 direct; phải A/B trên cùng khóa.
- Nguồn: https://github.com/alperktt/awesome-minimax-h3-skills/blob/HEAD/skills/h3-workflow-recipes/SKILL.md

### 4. HKUDS/ViMax — kiến trúc multi-agent đáng học, không nên bê nguyên
- 13.524 star, MIT lúc kiểm tra. Idea/Script/Novel → multi-shot video; storyboard trước, mang character reference + keyframe qua các cut, shot độc lập render song song rồi ghép.
- Mặc định sinh 2 candidate cho mỗi keyframe và dùng vision model chọn ảnh tốt hơn — cơ chế best-of-k + VLM judge rất đáng lấy cho khâu ảnh khóa.
- Có Web UI, checkpoint, sửa prompt từng shot và regenerate riêng keyframe/clip.
- Yếu với Steven: thiên provider API cloud, hệ thống lớn; local pi-H3 direct trên molab không khớp sẵn. Học kiến trúc vai trò + best-of-k + checkpoint, không thay pipeline hiện tại bằng ViMax.
- Nguồn: https://github.com/HKUDS/ViMax

### 5. Các skill nhỏ đáng tham khảo theo khâu
- `guyaga/storyboard-studio`: một concept → SCRIPT.md, SCENE_PROMPTS.md, storyboard HTML; hero portrait khóa, mô tả nhân vật dán nguyên văn, đính hero/location/prop reference từng cảnh. Mạnh ở deliverable duyệt, yếu vì Veo/Kling + Gemini.
- `nikhilash6/character-consistency-skill`: một storyboard nhiều panel khóa nhân vật rồi một reference-to-video đọc cả chuỗi. Bài học: nhất quán thắng/thua ở storyboard, sửa storyboard rẻ hơn sửa video. Không nên cắt panel rời nếu model đọc được cả board.
- `jlacroix82/ai-video-movie-production`: movie bible gồm style-lock paragraph giống hệt từng segment, character bible, beat sheet; FL2VA chain last→first, Ref2VA xem clip trước + reference gốc.
- `wuwangzhang1216/DirectorSKILL` (541 star theo chỉ mục shortdramaskills): shot list, keyframe/video prompt, director style, mã lỗi F1–F19 để chẩn đoán generation hỏng. Đáng lấy ý tưởng failure-code.
- `lixiaoxiao9888-create/manju-laoli-skill` (~4k star theo chỉ mục): motion comic/short drama Trung Quốc, pre-lock, asset lock, storyboard 3 track cho cảnh thường/hành động, QC theo luật C1–C41, chuyển prompt Seedance sang format 6 phần của MiniMax H3. Gần thể loại truyện tranh/anime dài, nhưng beta và tích hợp nhiều nguồn; cần đọc kỹ trước khi dùng.

## X / Threads — mẫu workflow đang thắng

1. **Character sheet → storyboard board → reference-to-video.** Trên X, mẫu được lưu nhiều là một sheet GPT Image (front/side/back/close-up/biểu cảm/prop/palette) rồi đưa Seedance; ví dụ thread storyboard 8 panel + character sheet trong một ảnh của @HeyAbhishek. Bài học không phải “một ảnh thần kỳ”, mà là khóa danh tính + thứ tự beat trong cùng một artifact duyệt được.
2. **Tách staging khỏi identity.** Clay/3D previs board giữ camera, blocking, hướng màn hình, số người; character/environment sheet giữ danh tính; video model chỉ hợp nhất. Đây là cách chặn lỗi thêm ông già, sai vị trí, người quá to/nhỏ.
3. **Mỗi reference một việc, nói rõ việc nó không kiểm soát.** Ví dụ image 1 = mặt, image 2 = trang phục/tóc, image 3 = địa điểm. Nhồi reference không nhãn làm model trộn vai.
4. **Anime trên Threads:** character sheet có nhãn chi tiết trước, rồi mới animate; sheet đẹp nhưng không có shot contract vẫn trôi khi hành động phức tạp.
5. **MiniMax H3 trên Threads:** 9 open skill chính thức, trọng tâm h3-prompt-writing với cấu trúc integrated_multimodal_description / overall_soundscape / non_diegetic_music; thông điệp đúng: “cinematic, epic” là điều ước, không phải prompt.
6. **Short drama:** người mới không thiếu tool, họ chết ở khâu nối quá nhiều tool thành pipeline. Chuẩn hóa đầu vào/đầu ra từng khâu quan trọng hơn thêm model.

## Quy trình đề xuất cho Steven — bộ skill riêng, không cài mù

Tên tạm: `anime-episode-production` gồm 7 skill con + 1 controller.

1. **canon-bible**: style-lock paragraph, character bible, location/prop bible, locked phrase nguyên văn, REF ID, trạng thái trang phục theo tập. Không có bible đã duyệt thì không vẽ cảnh.
2. **script-to-shotlist**: beat → shot 4–10 giây; mỗi shot có mục đích kịch, số người, blocking, cỡ cảnh, một camera move, action progression, thoại, âm thanh, trạng thái đầu/cuối. Generability lint: hành động quá nhiều, quá nhiều người, vật thể biến mất/xuất hiện lại, chữ trong khung, tay cầm vũ khí phức tạp → tách shot hoặc đổi cách kể.
3. **asset-sheets**: character sheet nhiều góc + biểu cảm + prop; location sheet nhiều góc; scale anchor. Duyệt sheet một lần, dùng cùng file cho mọi cảnh.
4. **storyboard-keyframes**: grid để duyệt nhịp + first/last frame riêng cho render; best-of-2 cho khóa khó, VLM/ Harbor tự soi full-size: đếm người, mặt, tóc, trang phục, vị trí, tỉ lệ, hướng mắt/vũ khí. **Cổng cứng: Steven chốt mới render.**
5. **h3-prompt-compiler**: global preamble giống hệt, retention list, beat theo giây, trạng thái kết thúc dứt khoát (rồng phá đá → tan hết → không xuất hiện lại), audio/voice reference, failure-specific negative. Xuất Render Slate: model, mode, reference, seed, fps, resolution, thời lượng.
6. **render-qc-retake**: draft rẻ cho shot rủi ro → final; trích frame mỗi giây + frame đầu/cuối/nối; chấm theo failure code; chỉ retake đoạn lỗi; repair/trim trước reroll; ghi tỉ lệ shot đậu ngay, retake, thời gian render.
7. **edit-assembly**: ffmpeg ghép, cắt seam, kiểm thoại đủ, loudness, phụ đề, version `vNN_mota`, VERSIONS.md, LOG.md.

### Dữ liệu máy đọc được cho mỗi shot
`shot_id, scene_id, duration_s, characters[], ref_ids[], locked_phrases[], blocking, camera, action_beats[{t_start,t_end,action,end_state}], dialogue, audio, first_frame, last_frame, prompt, seed, fps, resolution, render_s, qc_status, failure_codes[], retake_of`

Không có schema này thì “skill chuyên nghiệp” chỉ là văn xuôi đẹp; có schema mới batch, resume, QC tự động và đo retake được.

## Cách kiểm chứng trước khi tin

A/B cùng 6 cảnh Quách Tĩnh hiện tại:
- Nhánh A: cách làm ad-hoc vừa rồi.
- Nhánh B: bible + shot contract + asset sheet + storyboard gate + H3 compiler + QC frame/giây.
- Đo: shot dùng được ngay /6, số retake, tổng phút người + render, lỗi nhất quán, lỗi thêm/mất người, lỗi beat kết thúc.
- Chỉ nhận quy trình mới nếu đậu ít nhất 5/6 shot ngay hoặc giảm retake rõ rệt mà không chậm hơn đáng kể. Sau đó test 10 shot liên tục, cổng 8/10 như đề xuất trước, mới dựng batch 10 phút.
