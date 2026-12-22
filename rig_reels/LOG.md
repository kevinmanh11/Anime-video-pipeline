# LOG — chụp ảnh / tải reel rig

Ngày: 2026-12-20

## Yêu cầu
Steven không xem được 3 reel/post đã dẫn trong đánh giá hướng rig, yêu cầu chụp ảnh và download về.

## Nguồn
1. Dillon Goo (Facebook reel): https://www.facebook.com/reel/1697335301161984/
2. Kaenmara (Threads): https://www.threads.com/@kaenmara/post/DcMnHPqFwl2
3. Virendra Kumar @cgdash_ (Threads): https://www.threads.com/@cgdash_/post/DZXRrOJE-Ga

## Các bước và lỗi
- Thử connector Facebook `post read --url`: lỗi Facebook chưa kết nối tài khoản.
- Thử connector Threads `post --url`: cần `--account-id`; `threads-cli accounts` trả danh sách rỗng (chưa kết nối).
- Thử social.search theo post_url: chỉ lấy được thumbnail Facebook, Threads không có thumbnail/media.
- Chuyển sang trình duyệt cloud: mở và phát được cả 3 video không cần đăng nhập (đóng popup đăng nhập), chụp 3 khung rõ cho mỗi video, lưu dạng PDF page capture.
- Download video: 0/3. Cả Facebook reel lẫn Threads post đều không hiện chức năng download cho khách chưa đăng nhập; menu "..." chỉ có Copy link (Facebook thêm Report reel); chuột phải vào video không hiện menu "Save video". Không dùng cách vòng qua đăng nhập/DRM.
- Chuyển 9 PDF screenshot sang JPG bằng pdftoppm 110 dpi (tuần tự, RAM máy đang thấp). Ảnh Dillon Goo được crop vào khung video dọc bằng ffmpeg. Kiểm tra trực quan 3 ảnh mẫu (Dillon 1, Kaenmara 1, cgdash 1): khung rõ, đúng nội dung.
- Đóng gói 9 ảnh vào `rig_reels_screenshots.zip` (433 KB).

## Kết quả
- Ảnh: `images/dillon-goo-facebook-{1,2,3}-crop.jpg`, `images/kaenmara-threads-{1,2,3}.jpg`, `images/cgdash-rig-threads-{1,2,3}.jpg`
- Gói tải: `rig_reels_screenshots.zip`
- Video MP4: không tải được cái nào bằng chức năng trang/trình duyệt cung cấp cho khách chưa đăng nhập.
