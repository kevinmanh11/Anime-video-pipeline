# Phim võ thuật SVG của Steven — cách vận hành bộ công cụ

Steven đưa gói ngày 2026-12-24 (`phim-vo-thuat-svg-2026-12-24_0_n5y1.zip` + `HUONG-DAN.md`, nói "Học nhé"). Đã giải nén vào `~/workspace/phim-vo-thuat-svg/` (297 file, 37MB) và chạy thử thật trên máy Muse ngày 2026-12-24. Đây là bản tóm tắt vận hành; chi tiết đầy đủ nằm trong project, đọc trước khi sửa:

- `~/workspace/phim-vo-thuat-svg/AGENTS.md` — luật hình + luật làm việc Steven đã chốt (bắt buộc đọc).
- `~/workspace/phim-vo-thuat-svg/HUONG-DAN.md` — hướng dẫn chính (chạy, nhân vật, Đạo diễn, trận đấu, nhân vật mới, kiểm tra, xuất phim, bản quyền).
- `~/workspace/phim-vo-thuat-svg/.claude/skills/nhan-vat-json/SKILL.md` — bảng "chê chỗ nào -> sửa khoá JSON nào".
- `~/workspace/phim-vo-thuat-svg/v3/nhan-vat/HUONG-DAN.md`, `v3/clips/xa-dieu/lp-bv/canh/README.md`.

## Bộ này là gì

Nhân vật = khung xương vẽ bằng code SVG (`v3/lib/nhan-vat-code.mjs`, file quan trọng nhất) + đầu PNG (mỗi nét mặt 1 ảnh: thuong/gian/dau/het) + thân áo SVG có điểm neo dán theo vai/eo (`lib/ghep-anh.mjs`). Tay/chân/giày/tà áo/váy do code vẽ, gập ở khớp. Không cần `npm install`, không GPU. Máy chủ dựng từng khung SVG khi trang hỏi; xem trực tiếp không cần xuất mp4.

5 nhân vật trong `v3/nhan-vat/`: `muse-lp` Lâm Phong (nam chính), `nu-thu` Bạch Vân (nữ chính), `ghep-nv01` võ tướng, `ghep-nv10` kiếm khách áo xanh, `lp-that` bản cũ. Tab Đạo diễn dùng 4 người đầu (mã `lp`, `bv`, `tuong`, `ngua`); trận đấu dài chỉ Lâm Phong + Bạch Vân.

## Chạy trên máy Muse (đã kiểm chứng 2026-12-24)

- Node v24 + ffmpeg có sẵn; Python3 + Pillow/numpy/scipy có sẵn (cắt ảnh nhân vật mới).
- Chrome: `/opt/meta-chromium/chrome` bị chặn policy ("Hatch WebGL domain policy"), không dùng được. Đã tạo wrapper `~/workspace/phim-vo-thuat-svg/chrome-muse.sh` trỏ tới Chromium headless shell của Playwright (`~/.cache/ms-playwright/chromium_headless_shell-*/...`) kèm `--no-sandbox --disable-dev-shm-usage`. Mọi lệnh chụp ảnh/kiểm tra phải đặt `CHROME_PATH=$HOME/workspace/phim-vo-thuat-svg/chrome-muse.sh`.
- Ví dụ 1: `cd v3 && CHROME_PATH=... node vi-du/ve-mot-nguoi.mjs muse-lp` — chạy 2,5 giây, ra `vi-du/ra-muse-lp.png/.svg`, đúng mẫu.
- Ví dụ 2: `node vi-du/canh-dao-dien.mjs` — 4,8 giây, cảnh 5,6 giây, ra `vi-du/ra-canh.png` (Lâm Phong chạy chém kiếm, ra chưởng; Bạch Vân đỡ gạt, trúng đòn).
- Công cụ web: `cd v3 && node tools/chinh-dau.mjs` -> http://127.0.0.1:5192/ (đã test HTTP 200). 4 tab: Tạo nhân vật, Chỉnh nhân vật (bộ anime cũ, không liên quan), Đạo diễn, Xem phim 7 cảnh.
- QC đã chạy: `kiem-moi-canh canh-4` lỗi số 0; `do-tach-chan canh-4` cột <28 = 0 cả hai người; `do-truot-chan` đi/lùi trượt 5–6%, chạy 24–34% (gót lăn, đúng như hướng dẫn cảnh báo).

## Luật cứng (từ AGENTS.md trong gói, Steven đã chốt)

1. Góc mặc định yaw ±30°, trong phim không quá 60°, không lộ lưng.
2. Hai chân luôn tách khi đứng/đánh, chân xa máy phía trước, chân dưới quần áo.
3. Không nét viền ở khớp vai/khuỷu/cổ tay; viền ngoài tay giữ.
4. Đầu liền cổ, cổ trong cổ áo, áo không che mặt. Tay cầm kiếm nắm quanh chuôi.
5. Di chuyển cảnh đánh: đứng nghỉ / đạp lướt / chạy một hướng; không bước lắt nhắt, không trượt chân. Trúng chưởng: bay sau, ngã, đứng dậy.
6. KHÔNG xuất mp4 khi Steven chưa bảo. Xem trực tiếp trên công cụ.
7. `rig.json`/`tham-so.json` chứa phần Steven kéo tay (nhất là `dauGoc`) — không ghi đè bằng script; thử thì chép nhân vật ra tên khác.
8. Sửa hình bằng JSON trước, code sau; số mới vào code phải gom vào `nhan-vat/_tham-so/mac-dinh.json`. Trước/sau sửa `nhan-vat-code.mjs`: `node tools/kiem/so-byte.mjs luu` rồi `so`.
9. Chỉ báo xong sau khi phóng to khung phim thật (`tools/kiem/xem-khung.mjs`) và tự nhìn đúng. Máy chủ chỉ nghe 127.0.0.1, giữ kiểm Host/Origin + chặn đường dẫn lạ.
10. Video dùng bàn tay bộ này phải ghi công Twemoji CC-BY 4.0 trong mô tả (câu đầy đủ ở HUONG-DAN mục 11); rồng Vecteezy, giọng Edge TTS, mocap kiểu Mixamo — kiểm quyền trước khi công khai gói.

## Bẫy kỹ thuật hay gặp

- `feet` là toạ độ màn hình, không đổi dấu theo hướng: nhìn phải `[[34,-4],[-40,-4]]`, nhìn trái `[[-34,-4],[40,-4]]` (phần tử đầu = chân xa máy). Ngược = chân bắt chéo.
- Chân không trượt: `walk` tăng bằng quãng đi màn hình / `tocDoDi(rig, s, run, yaw)`, đưa đúng yaw đang vẽ.
- Nhiều SVG chung trang phải tiền tố riêng mọi `id` (viền/cắt lẫn nhau nếu trùng). Mẫu trong `vi-du/ve-mot-nguoi.mjs`.
- Chụp khi PNG đầu chưa giải mã xong thì đầu đen; `lib/render.mjs` đã chờ `image.decode()`, code chụp mới cũng phải chờ.
- Dữ liệu Đạo diễn sai bị làm sạch lặng lẽ ở `dao-dien-kb.mjs` (`sachKB`), không báo lỗi: bước không chạy thì kiểm tên mã `lam`/`cach`/`noi` trước. Người bị đánh không tự đỡ/ngã — phải thêm bước `do_gat`/`trung_don` và canh `cho`. Tối đa 40 bước/người.
- Giữ nguyên `stickman_remotion_v2/` cạnh `v3/` (code v3 gọi sang đó lấy chrome.mjs).

## Hai cách dựng cảnh

- Đạo diễn (nhanh nhất): JSON trong `v3/clips/xa-dieu/lp-bv/canh/dao-dien/<ten>.json` — `noi` truc/ho/dao, `may` theo/dung + xa, mỗi người `buoc[]` gồm `den`/`cach` di/chay/luot/bay/lui, `lam` mã động tác (bảng đầy đủ HUONG-DAN mục 5), `mat`, `cho`/`giu`, `nhin`. Chưa có tiếng, chưa xuất mp4, chưa hiện trong tab Xem phim.
- Trận đấu dài: `canh/<ten>.don.json` mỗi dòng `{t, ai, chieu, kieu}` (kieu = doiDon/ne/do/trung), biên dịch qua `bien-dao.mjs` -> `bo-phap-moi.mjs` -> `bien-dao-3d.mjs` (`taoCanh(ten)` -> END/frame/camera). 4 cảnh kiểu này: canh-4, dao-ho-truc, mocap, truc-dao. 3 cảnh viết tay cũ (dao-hoa-kiem-3d, truc-lam-3d, truc-dao-3d) là bản chép riêng, sửa lỗi chung phải sửa từng file. Nền tranh Muse mới bật ở canh-4 + Đạo diễn.

## Nhân vật mới (tóm tắt)

Xin ảnh (câu lệnh mẫu ở `nhan-vat/_muse/cau-lenh/`: nền trắng trơn, mọi đầu cùng cỡ/tỉ lệ, thân áo không tay lỗ tay tô kín) -> cắt bằng script chép từ `tools/muse-mau/` (đo lại toạ độ, cờ `--ghi` chống ghi đè) -> thân áo SVG neo vaiTrai/vaiPhai/eo (+co/hong) -> chép thư mục muse-lp (nam) hoặc nu-thu (nữ), thay ảnh, `dauGoc: []` -> chỉnh mắt ở tab Tạo nhân vật góc 30° rồi 60° -> kiểm `ve-mot-nguoi.mjs <ten>`.

## Việc còn dở trong gói

Đạo diễn chưa mp4/tab Xem phim; võ tướng + kiếm khách chưa ảnh sau và chưa ảnh thoại; nền Muse chưa bật cảnh khác; vài đòn giơ tay che mặt; Lâm Phong/Bạch Vân đã có khẩu hình A/E/I/O/U + chớp mắt 0,11s qua thoai.json (sinh bằng tools/thoai/tao-mat-thoai.py), bước Đạo diễn có trường thoai + phụ đề, ghép tiếng bằng tools/thoai/ghep-thoai.mjs (Edge TTS, chưa chứng minh trên máy Muse); phát trực tiếp 9–21fps tuỳ máy; cảnh viết tay cũ chép code trùng.

## Liên hệ mục tiêu của Steven

Đây là trục CPU không GPU có sẵn nhân vật/động tác võ thuật chạy thật, bổ sung cho rig hanfu 2D (trần 6/10) và pi-H3 hero: hợp cảnh hành động toàn–bán thân số lượng lớn, nhưng phong cách phẳng hơn anime cận mặt pi-H3. Chưa có số đo sản lượng mp4/ngày trên máy Muse (chưa xuất theo luật), chưa chấm theo 10 checkpoint. Khi Steven bảo xuất mới đo fps/độ phân giải/thời gian render và báo đủ như thường lệ.

## Bộ motion UAL của Steven (nạp 2026-12-24)

85 clip UAL đã chuyển sang `clips/xa-dieu/lp-bv/mocap/UAL_*.json` bằng `tools/mocap-ual/chuyen-ual.py` (đọc mocap.zip, FK, 30fps); 30 động tác đăng ký trong thu-vien-don.json với mã `ual_*` qua `tools/mocap-ual/dang-ky.py`, chọn được trong tab Đạo diễn. Ưu tiên động tác `ual_*` hơn mocap Mixamo cũ theo luật bộ motion của Steven. Cảnh mẫu: `canh/dao-dien/ual-mau.json`.
