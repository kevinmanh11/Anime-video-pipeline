# Repo pipeline dựng phim đủ vòng + đã đo trên card nhỏ — 2026-12-19

Tiêu chí lọc (cả hai phải đạt):
1. Đủ pipeline dựng phim: kịch bản/shot list → nhân vật/tham chiếu → keyframe → video → thoại/nhạc/Foley → QC → dựng/mix/export.
2. Đã có sản phẩm thật và số đo trên card nhỏ (8–16 GB VRAM), không chỉ tuyên bố "chạy được".

## Đạt cả hai tiêu chí

### 1. OpenDrama — KKKKKENS/OpenDrama (Apache-2.0)
- Pipeline nửa sau sản xuất short-drama chạy không người trông: nhập export kịch bản/storyboard từ project shuohao-skills, sinh ảnh tham chiếu nhân vật/cảnh, render segment qua ComfyUI, nhạc, cắt + phụ đề + chuẩn loudness bằng FFmpeg, cổng review cuối fail-closed (soi mặt đổi, nhân vật lạ trong gương/màn hình, thoại lệch phụ đề).
- Sản phẩm đo thật: RTX 4060 8 GB, 5 shot, tập mẫu 34,7 giây 1280×720 24 fps trong khoảng 60 phút (ảnh tham chiếu 7,3 phút; 5 segment MiniMax H3 Ref2VA 50,3 phút; nhạc 2,7 phút; FFmpeg 15 giây).
- Tác giả báo đã hoàn thành 35 tập không người trông trong dự án 60 tập tính đến 2026-12-12; script/asset không công khai nên số liệu là tự báo, chưa tái lập độc lập.
- Điểm trừ: repo không kèm model hay workflow ComfyUI — phải tự cấp workflow và map prompt/thời lượng/output/ảnh tham chiếu; cần Node 18+, FFmpeg, ComfyUI đang chạy và một agent CLI. Nửa đầu (tiểu thuyết → outline → kịch bản → storyboard) nằm ở repo riêng.
- Hợp với Steven: CLI + ComfyUI nên chạy được trên Linux/molab; về nguyên tắc có thể cắm workflow AniSora thay H3 để giữ tốc độ 30–40 giây/shot.

### 2. ai-film-pipeline — barissabuncular/ai-film-pipeline (MIT)
- Pipeline đầy đủ nhất về phương pháp: beat sheet/shot list → keyframe Z-Image Turbo 1280×720 + LoRA nhân vật train ngay trên card → Wan 2.2 14B i2v Q4 GGUF Lightning 4 bước 960×544 → QC bằng panel judge mù (pass/trim/retake) → SeedVR2 upscale 1080p + RIFE → Foley đặt từng tiếng động đúng frame tiếp xúc, giọng Qwen3-TTS, nhạc ACE-Step → mix -14 LUFS → kiểm sync bằng mắt.
- Đo thật trên RTX 4060 Ti 8 GB: keyframe 7–15 giây; clip Wan 81 frame 4,3 phút ở 832×480 và 5,5–6,5 phút ở 960×544; SeedVR2 khoảng 7 phút/clip 5 giây; train LoRA nhân vật 3,5–4 giờ. LoRA tốt nhất giữ đúng nhân vật 34/36 ảnh so với 12/36 không LoRA; Foley 72/72 sự kiện trong vòng 1 frame.
- Sản phẩm: series fan-film Diablo, tập 1 dài 15 phút/216 shot đang sản xuất; tại 2026-10-13 đã duyệt 210/216 keyframe và 113 shot có clip đạt.
- Điểm trừ: code dạng portfolio/reference, chạy theo thư mục/model/shot list của chính dự án, không phải thư viện turnkey; Windows + ComfyUI portable; repo 1 commit, 1 star. Giá trị lớn nhất là học phương pháp QC/LoRA/Foley, không phải cài chạy ngay.

### 3. Kinoloom — harlixay7/Kinoloom (MIT) + driver abuzar18/cinematic-studio
- Studio web local: LLM viết truyện + story bible giữ nhân vật/địa điểm, Qwen-Image 2.1 làm ảnh cast và frame mở đầu, LTX-2.5/MiniMax H3 render shot, nối clip dài trong latent space (seamless chain), QA chuyển động + mặt so với ảnh cast, assembler cắt phim.
- Đo thật trên RTX 3070 8 GB + 64 GB RAM (máy duy nhất đã test): clip 5 giây 1080p LTX-2.5 khoảng 6 phút ấm máy, MiniMax H3 20–22 phút; take liền 16 giây 4 link mất 26–29 phút; ảnh tĩnh Qwen 38–78 giây. Showcase công khai kèm số QA độ nhảy tại điểm nối (0,85–1,15× so với 1,35–1,78× khi cắt cứng).
- Cinematic Studio là lớp driver chạy trên Kinoloom: ý tưởng → truyện/shot list → ảnh cast chấm độ giống → shot có thoại lip-sync → QA đo trôi mặt theo từng người → bản cắt cuối + phụ đề + bản dọc; chạy tiếp sau crash/reboot, hạ được xuống 32 GB RAM, khoảng 6 phút/shot LTX và 20 phút/shot hero H3 trên RTX 3070 8 GB.
- Điểm trừ: Windows-only, dự án một người, weights H3 phải tự cấp vì giấy phép; không hợp molab Linux, hợp máy Windows card nhỏ chạy qua đêm.

### 4. Vivijure — skyphusion-labs/vivijure (AGPL-3.0, nhiều repo)
- Studio tự host: planner/storyboard, cast + train LoRA nhân vật, keyframe SDXL, motion backend thay thế được, finish chain nội suy/upscale, assemble thành film.mp4; có MCP cho agent.
- Hai "cửa" card nhỏ đã chứng minh: LTX-Video trên 12 GB (tốc độ) và CogVideoX-5B trên 16 GB (chất lượng), đo trên silicon thật bằng cách cap VRAM RTX 4090 tới OOM ở 14 GB cho cửa 16 GB. Có phim mẫu Vivijure Speaks.
- Điểm trừ: model local đã cũ (LTX-Video 2B/13B, CogVideoX 720×480 8 fps), kiến trúc nhiều repo Cloudflare/local phức tạp, keyframe/LoRA nặng dựa RunPod. Đáng học kiến trúc, không đáng làm máy render anime hiện tại.

### 5. Aftertake — ItsSNOWMOBILE/aftertake (MIT)
- Studio local: generate shot, recast nhân vật, hiệu ứng lên footage thật, enhance SeedVR2/RIFE, nhạc ACE-Step, dựng Film layer cắt theo beat, agent qua MCP.
- Sản phẩm đo thật: phim 93 giây/72 shot làm trong chính Aftertake; test trên RTX 5080 16 GB; một take LTX-2.5 dọc 576×1024 dài 3,04 giây mất 82,68 giây engine.
- Điểm trừ: thiên về studio hiệu ứng/dựng hơn là pipeline kịch bản–nhân vật dài hơi; dự án experimental từ challenge, mới kiểm chứng trên một card 16 GB.

## Đủ pipeline nhưng chưa có số đo card nhỏ (loại khỏi danh sách chính)

- **IV Studio** (hollisorg/iv-studio, MIT, 200 star, 64 release): studio phim hoàn chỉnh trên ComfyUI + MiniMax H3, nhân vật lặp lại, giọng, nhạc, editor, agent MCP; tuyên bố 16 GB chạy được nhưng máy test là RTX 4090 24 GB và chưa tìm thấy bảng thời gian đo trên card 16 GB công khai. Đáng theo dõi nhất trong nhóm này.
- **Qamba Studio OSS** (qamba-labs/qamba-studio-oss, AGPL-3.0): plan nhiều vai (writer, continuity, cinematographer) → story bible reference sheet → render ComfyUI (H3/LTX/Wan) → timeline dựng thật. Nhưng README chỉ nói laptop Apple 16 GB chạy model nhỏ, checkpoint lớn cần nhiều hơn; demo/screenshot lấy từ bản hosted, Linux chưa kiểm chứng, chưa có số đo GPU nhỏ.
- **Director's Cut** (leonardofrito/Directors-Cut, MIT): asset nhân vật/đạo cụ/địa điểm + H3 Ref2VA, Pi-H3 cần ≥12 GB, tác giả dùng RTX 3080 Ti 12 GB; chưa thấy storyboard→dựng phim hoàn chỉnh kèm số đo.
- **Freefield** (neuregex/freefield, MIT): khoảng 120 app ảnh/video/VFX/audio, lab đo thời gian + peak VRAM từng app, nhưng đa số cần 24 GB và là menu hiệu ứng, không phải pipeline dựng phim.
- **NodeTool** (nodetool-ai/nodetool, AGPL): storyboard + timeline + agent, phim mẫu thật, nhưng video thường chạy provider online; chưa có số đo render local card nhỏ.

## Kết luận cho Steven

- Không repo nào thắng AniSora về tốc độ: card 8 GB làm phim thật đều tính 4–10 phút/shot 5 giây, trong khi AniSora trên molab là 30–40 giây/shot. Giá trị của các repo này là **lớp pipeline** (storyboard, consistency, QC, âm thanh, dựng), không phải engine render.
- Muốn mượn phương pháp ngay: ai-film-pipeline (QC mù, LoRA nhân vật, Foley đúng frame) và OpenDrama (cổng review fail-closed, quy tắc ảnh tham chiếu).
- Muốn thử chạy một studio hoàn chỉnh trên molab: OpenDrama hợp nhất (CLI + ComfyUI, Linux), cắm workflow AniSora của mình vào thay H3. Kinoloom/Cinematic Studio chỉ hợp máy Windows riêng.
- IV Studio là ứng viên studio hoàn chỉnh mạnh nhất về sản phẩm, chờ số đo 16 GB hoặc tự đo trên molab 96 GB rồi cap VRAM xuống để kiểm chứng.
