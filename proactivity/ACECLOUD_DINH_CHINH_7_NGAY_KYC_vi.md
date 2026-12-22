# AceCloud — đính chính quan trọng trước khi đăng ký (2026-12-21)

## Điều Harbor báo sai/thiếu lúc 18:18
- Báo credit hạn 30 ngày theo FAQ và quy ra ~96 giờ RTX PRO 6000.
- Chưa nói KYC cá nhân dùng DigiLocker (hệ thống giấy tờ Ấn Độ) và bước tạo project đầu tiên có thể đòi thanh toán Razorpay QR ₹1,18.

## Kiểm tra lại trên trang chính thức AceCloud (18:23)
- Trang L40S chính thức: khách mới ở Ấn Độ nhận ₹20.000, tài khoản quốc tế nhận $200; **credit chỉ cộng khi đặt order đầu tiên sau đăng ký, hạn 7 ngày kể từ ngày tạo tài khoản**, trừ trước số dư ví.
  Nguồn: https://acecloud.ai/cloud/gpu/nvidia-l40s/
- FAQ chung vẫn ghi 30 ngày, nên hai trang chính thức mâu thuẫn nhau. Phải tính theo mốc xấu nhất: **7 ngày từ lúc tạo tài khoản**.
- Hướng dẫn onboarding chính thức: KYC cá nhân qua **DigiLocker**, doanh nghiệp qua GST; tạo instance/project đầu tiên quét Razorpay QR trả ₹1,18 hoàn lại được.
  Nguồn: https://acecloud.ai/blog/acecloud-enterprise-onboarding-guide/
- Chưa rõ tài khoản quốc tế (Việt Nam) có đường KYC thay DigiLocker hay không. Đây là điểm có thể chặn cứng.

## Quy đổi giờ đã sửa (nếu tính GST 18%)
- RTX PRO 6000 ₹208/giờ: 96,2 giờ chưa thuế → **81,5 giờ** gồm GST.
- L40S ₹142,12/giờ: 140,7 giờ → **119,3 giờ** gồm GST.
- H200 ₹274/giờ: 73,0 giờ → **61,9 giờ** gồm GST.
- Tài khoản quốc tế $200 có thể không chịu GST Ấn Độ; chưa xác minh.

## Cách làm an toàn
1. **Chưa tạo tài khoản vội** nếu chưa sẵn sàng chạy ngay, vì đồng hồ 7 ngày chạy từ ngày tạo tài khoản, không phải từ lúc credit cộng.
2. Nếu đã tạo: làm KYC + order đầu tiên ngay trong ngày, chụp màn hình credit/hạn dùng gửi Harbor kiểm tra.
3. Nếu kẹt DigiLocker/Razorpay: dừng, chụp màn hình bước kẹt; không nạp tiền thật để gỡ.
4. Trước khi launch máy: Harbor chuẩn bị sẵn gói cài pi-H3 qua SSH để không đốt ngày chờ cài đặt.
