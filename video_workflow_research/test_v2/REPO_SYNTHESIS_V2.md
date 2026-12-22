# Tổng hợp 13 repo → quy trình test v2 (2026-12-21)

Đã đọc kỹ 13 repo, chỉ đọc text, không chạy script repo nào. Không bê nguyên repo nào.

## Lấy gì từ đâu
- **drama-skills** (xương sống): IMG/PLAN/REF phân biệt asset thật vs prompt; continuity lock + locked phrase; mỗi reference một việc; first frame là trạng thái mở đầu; tài liệu H3 phân biệt first-frame lock vs full-reference mất hard lock; soft-gate cho validator.
- **manju-laoli**: phòng lỗi/combat, entry→exit state, effect lifecycle/closure, spatial handoff trái/phải, QC P0/P1/P2, validator text xanh không chứng minh clip đúng.
- **ShortVideoDirector**: tách shot khỏi render_task, manifest rút gọn, reviewer độc lập, rough blocking cho cảnh khó.
- **seedance-prompts**: duration budgeting, continuation ghosting (trạng thái cuối phải chiếm khung), một main action, một camera move, forbidden pointers ≤5. Chỉ học cơ chế, không sao chép nguyên văn.
- **ai-film-production**: stills-first, complexity budget, renderability red/yellow + rescue, repair before reroll, sửa prompt remove→change→add.
- **DirectorSKILL**: difficulty rubric, QC PRE/POST/SEQUENCE, failure codes, three-strike đổi thiết kế.
- **universal-ai-film-director**: approval tách cổng, shot lifecycle DRAFT→PROPOSED→APPROVED→LOCKED, narrow repair.
- **video-director (SallyRS)**: storyboard start/end frame, animated test cảnh khó trước, continuity sheet + cut strip.
- **storyboard-studio**: asset trước scene, đóng gói deliverable duyệt một gói.
- **awesome-minimax-h3-skills**: prompt dialect local 3 trường, keyframe alignment line, identity density lặp nguyên văn, identity anchor, seam trim, không giao danh tính cho wide shot, trạng thái khẳng định thay negative.
- **ai-video-movie-production**: movie bible, cast-variant global prompt (shot 2 người không nhắc người thứ ba), QA gate trước concat.
- **character-consistency**: storyboard là hợp đồng, sửa board rẻ hơn sửa video.
- **ViMax**: first/last/motion tách riêng, static vs dynamic features, best-of-2 + VLM rubric có ngưỡng reject-all, reference selector theo hướng mặt.

## Bỏ gì
- Nghi lễ giấy tờ 25 chương / 53 rulebook / C1–C41 nguyên bộ.
- Cú pháp Seedance/Veo/Kling, RoPE continuation experimental, segment 15s cho hành động, retake mặc định 2–3 take.
- Chạy/cài code repo ngoài trong test này.

## Quy trình v2 cho 6 cảnh
Gate A canon → Gate B storyboard (difficulty + rescue) → Gate C keyframe PRE-QC → Steven chốt → Gate D animated test S04+S01 → Gate E batch còn lại → QC POST từng giây → SEQUENCE cut strip.
Đậu ≥5/6 shot dùng được ngay, không blocker, mới đóng skill. Ba lần hỏng cùng thiết kế thì split/restage.
