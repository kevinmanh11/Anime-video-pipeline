# Anime Video Pipeline (Steven)

Kho code + tài liệu cho pipeline video AI local (molab/Kaggle) và rig nhân vật anime.
Tài khoản Muse khác clone repo này là đọc được toàn bộ đồ nghề.

## Nội dung chính
- `small_model_molab_test/` — LTX-Video 2B distilled: script test, `ltx_studio/ltx_studio.py` (studio một nút cho molab), LOG.md, VERSIONS.md
- `pih3_portable/` — gói pi-H3 portable (install + queue resume/log)
- `anisora_molab/`, `ltx25_molab/` — script/notebook AniSora, LTX-2.5
- `molab_handoff_build/` — gói bàn giao model molab
- `kaggle_t4_video_plan/`, `gpu_cloud_survey/`, `model_alternatives_research/` — nghiên cứu GPU dự phòng và model thay thế
- `anime_fight_rig/`, `hybrid_pilot/`, `part_editor/`, `anime_code_and_parts/` — rig nhân vật, pilot hybrid, tool chỉnh bộ phận
- `custom-skills/` — skill tự đóng gói (video keyframe khóa, VRoid 2.5D, ...)
- Các thư mục `*_research/` còn lại — nghiên cứu Kimodo, Mazat, UniMate, ThreadFit, FreeVideo...

## Không có trong repo
- Model weights (script tự tải từ Hugging Face khi chạy)
- Clip mp4 chưa chốt, ảnh khóa lớn, asset 3D (giữ ở kho riêng)
- Token/khóa bí mật

## Quy ước
- Mỗi project có `LOG.md` ghi từng bước tạo và lỗi gặp phải.
- Clip đặt tên `vNN_mota` trong `clips/`, ghi vào `VERSIONS.md`.
- Render luôn báo fps, seed, độ phân giải, thời gian render.
- Video Steven chốt: upload mp4 vào `videos_chot/`, đặt tên `<model>_<YYYYMMDD>_<HHmm>_<ten-goc>.mp4` (ngày giờ tạo Asia/Saigon), ghi cả tên gốc + fps/seed/độ phân giải/thời gian render/QC vào `videos_chot/INDEX.md`. Tên gốc trong project giữ nguyên để đối chiếu `VERSIONS.md`.

## Thư mục project bổ sung (2026-12-22)
- `anime_3d/` — script render/rig 3D (repo clone sculta/jolteon/bonedry/hullyeah không đẩy, clone lại từ nguồn gốc khi cần)
- `anime_character_studio_research/` — nghiên cứu Nerolithos/OpenVibeModel (bản clone deep_read không đẩy)
- `anime_model_3js_blender_research/` — nghiên cứu Three.js/Blender, Lida, Mazat
- `anime_parts_only/` — README bộ phận nhân vật (ảnh parts/sheets giữ local)
- `astra_character_tool/`, `astra_games_preview/` — tool mở game Astra + ghi chú preview
- `meo_treo_cay_cau_repo/` — project mèo treo cây cau
- `motion_bank/` — inventory/manifest asset 2D + script (asset/clip giữ local)
- `rig_reels/` — LOG rig reels
- `video_workflow_research/` — nghiên cứu quy trình video + test v1/v2 (repo clone không đẩy)
- `proactivity/` — bản nháp kế hoạch/scorecard/QC + draft skill quy trình video
