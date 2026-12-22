# LOG — Khảo sát GPU cloud cho pi-H3

## 2026-12-21
- Steven yêu cầu khảo sát trên mạng dịch vụ tốt nhất/rẻ nhất gồm ưu đãi để triển khai model, sau khi bàn 1.000 Colab units và tài khoản Pro.
- Đã tra giá tháng 12/2026: Vast.ai, RunPod, Salad, Colab Pro+/Ultra, Modal, Nebius, H100 (Vast/RunPod/Hyperstack/Lambda), ưu đãi Modal $30/tháng, RunPod referral, Civo $250, OVH $200, Lightning AI, startup credits.
- Xác minh pi-H3 NVFP4 chạy RTX 5090 32GB (peak ~29GB workflow chính thức), nên 5090 là ứng viên rẻ hơn RTX PRO 6000.
- Tính chi phí theo 16,9 giờ/tháng (10 phút/ngày) và 50,7 giờ/tháng (30 phút/ngày), tỉ lệ hiệu dụng 3,38:1 gồm retake.
- Kết luận: Vast.ai 5090 rẻ nhất dùng thật, RunPod 5090 Community cân bằng nhất, Colab Pro+ ổn định nhất; Salad batch rẻ nhất trên giấy nhưng rủi ro ephemeral/interruptible/VRAM.
- Chưa đăng ký, chưa nạp tiền, chưa test host thật. Chờ Steven chọn hướng test.
- Steven hỏi có nơi nào hào phóng như molab không, card nhỏ hơn cũng được. Đã tra ZeroGPU, Kaggle, Modal, Paperspace, Databricks Free, AMD Developer Cloud, GPUtw promo. Kết luận không nơi nào ngang molab; gần nhất ZeroGPU PRO $9/tháng 40 phút/ngày và Modal $30/tháng. Đã bổ sung vào RESEARCH_vi.md.
- 2026-12-21 17:45 Steven gửi ảnh chụp billing GPUtw: đã nhận cả hai credit Giáng sinh, NT$132 cho 120 phút RTX PRO 6000 96GB và NT$65 cho 180 phút DGX Spark 128GB, tổng +NT$197, số dư tiền thật NT$0. Cả hai hết hạn 01/01/2027 theo ảnh chụp, sớm hơn mốc 15/01 của chương trình và không phải 30 ngày kể từ ngày nhận như bài đăng nói. Chưa launch instance, chưa nạp tiền.

## 2026-12-21 18:13–18:17 — AceCloud kiểm tra chính thức, Steven chọn đăng ký
- Steven chọn "Đăng ký AceCloud 200 USD không cần thẻ".
- Kiểm tra acecloud.ai (chỉ đọc, không tạo tài khoản): link đăng ký https://customer.acecloud.ai/v1/en/register, email+mật khẩu, bắt buộc OTP số điện thoại + reCAPTCHA, không cần thẻ để nhận credit.
- Credit: "up to ₹20,000" (~200 USD), hạn 30 ngày theo FAQ; thời điểm cộng credit không công bố, GPU đủ điều kiện xác nhận lúc onboarding; dùng GPU phải qua KYC (không công bố giấy tờ cụ thể).
- Giá giờ (chưa gồm 18% GST, thanh toán INR): H200 ₹274/giờ, RTX PRO 6000 ₹208/giờ, L40S ₹142,12/giờ. ₹20.000 quy ra ~96 giờ PRO 6000 / ~73 giờ H200 / ~140 giờ L40S nếu được dùng cho các card này.
- Truy cập SSH root + 1 IP public, không có Jupyter; dung lượng đĩa NVMe không công bố.
- Chờ Steven tự đăng ký (cần OTP điện thoại của anh) rồi xác nhận credit/KYC.
- 2026-12-21 18:23 đính chính AceCloud sau kiểm tra lại trang chính thức: trang L40S ghi credit cộng khi đặt order đầu tiên, hạn 7 ngày kể từ ngày tạo tài khoản (mâu thuẫn FAQ 30 ngày), tài khoản quốc tế $200. Onboarding chính thức: KYC cá nhân qua DigiLocker, tạo project đầu tiên có Razorpay QR ₹1,18. Quy đổi gồm GST 18%: PRO 6000 ~81,5 giờ, L40S ~119,3 giờ, H200 ~61,9 giờ. Đã soạn ~/workspace/proactivity/ACECLOUD_DINH_CHINH_7_NGAY_KYC_vi.md. Chưa rõ tài khoản Việt Nam có đường KYC thay DigiLocker hay không.
