# Kiểm toán website tạo video miễn phí cho pipeline anime — 22/12/2026

**Phạm vi:** kiểm toán các website/dịch vụ tạo video miễn phí (ưu tiên AI text-to-video và image-to-video) dùng được cho series anime: ~102 shot/ngày, mỗi shot 5–6 giây, tổng 10 phút/ngày, keyframe-locked I2V, nhất quán nhân vật/trang phục hanfu, đấu kiếm, cận mặt, first frame và lý tưởng cả last frame, reference images, chaining/extension, tải MP4. Người dùng ở Việt Nam, ngân sách ~100.000 VND/tháng, ưu tiên miễn phí + không thẻ tín dụng. Chỉ xét **một tài khoản hợp lệ mỗi dịch vụ**; không multi-account, không VPN né vùng, không gỡ watermark, không vi phạm điều khoản.

**Ngày kiểm tra:** 22/12/2026 (Asia/Saigon). **Mức bằng chứng:** phần lớn quota được đối chiếu từ trang pricing/help/terms chính thức qua chỉ mục web và các trang bên thứ ba trích dẫn trang chính thức có ghi ngày kiểm tra tháng 10–12/2026; chưa đăng nhập tài khoản thật để kiểm chứng quota sau login, nên các con số chỉ hiện sau login được ghi rõ là "chưa xác minh sau login". Khi nguồn mâu thuẫn, báo cáo dùng điều khoản chặt hơn để tính dung lượng.

---

## 1. Kết luận điều hành (verdict)

**Điểm yếu nhất trước tiên: watermark + quyền thương mại.** Hầu hết free tier hosted đều đóng watermark nhìn thấy và/hoặc cấm dùng thương mại. Riêng Google Flow — nguồn miễn phí lặp lại mạnh nhất — tại Việt Nam bị gắn watermark nhìn thấy tự động trừ gói Ultra 20x đắt nhất, theo các nguồn trích trang help của Google. Vì vậy, nếu tiêu chí là "footage sạch, đăng YouTube kiếm tiền được", dung lượng miễn phí lặp lại **đã chứng minh được gần như bằng 0 giây/ngày** từ các generator hosted lớn; phần sạch chủ yếu đến từ demo open-source/Hugging Face Spaces độ phân giải thấp, queue dài, độ tin cậy thấp.

**Tổng dung lượng lặp lại thực tế (gross, trước retake, chấp nhận watermark):**

| Kịch bản | Giây/ngày | Phút/tháng (30 ngày) | % mục tiêu 600 giây/ngày |
|---|---|---|---|
| Chặt/chắc chắn, đã định lượng được (Flow 40 + Dreamina ~7–15 + PixVerse 5 + Leonardo ~6) | **~58–66** | **~29–33** | **~9,7–11%** |
| Lạc quan nhưng hợp lệ (cộng HF ZeroGPU ~17, Krea ~10 chưa xác minh, allowance tháng quy đổi ~4) | **~90–110** | **~45–55** | **~15–18%** |
| Keeper sau retake (giả định minh bạch: 1/3 lượt tạo dùng được cho shot đấu kiếm/cận mặt) | **~19–22** (kịch bản chặt) | **~10–11** | **~3–4%** |
| Sạch + thương mại, đã chứng minh | **~0** từ generator hosted; chỉ demo open-source thấp (~6–17 giây/ngày, không ổn định) | — | **~0–3%** |

**Không một website nào, và không tổ hợp hợp lệ nào, thay được local pipeline ở mức 10 phút/ngày.** Ngay cả kịch bản lạc quan cũng chỉ đạt khoảng một phần sáu mục tiêu ở dạng gross, trước khi trừ retake, watermark, giới hạn 480–720p, queue giờ cao điểm và thời gian đăng nhập/vận hành 6–10 website mỗi ngày. Vai trò đúng của free website là: (1) test prompt/keyframe, (2) hero shot thỉnh thoảng nếu chấp nhận watermark hoặc dùng credit một lần, (3) backup khi local queue đầy. Sản xuất chính vẫn phải ở local.

**Ngân sách 100.000 VND/tháng cũng không mua được lối thoát:** Google AI Plus tại Việt Nam được báo cáo 132.000 VND/tháng (vượt ngân sách, và vẫn watermark tại Việt Nam trừ Ultra 20x); Dreamina Basic Việt Nam 187.200 VND tháng đầu rồi 390.000 VND/tháng; Kling Standard, PixVerse Standard, Runway Standard đều ở mức giá USD hai chữ số. Các gói trả phí này nằm ngoài trọng tâm audit nhưng cho thấy "nâng cấp rẻ" không đóng được khoảng cách 10 phút/ngày.

---

## 2. Danh sách xếp hạng cho người dùng này (anime, I2V, không thẻ, Việt Nam)

Bài test quyết định dùng chung cho mọi lựa chọn: **một keyframe hanfu đấu kiếm** (cận mặt + kiếm trong khung), first frame cố định, thêm last frame nếu dịch vụ hỗ trợ, reference mặt/trang phục nếu có, prompt một hành động kiếm duy nhất 5–6 giây, tải MP4, ghi lại: watermark, độ phân giải thật, thời gian queue, số lần retry để có 1 keeper, mặt/trang phục có trôi không, kiếm có biến dạng không.

| Hạng | Dịch vụ | Vì sao | Giây dùng được/ngày (gross) | Test quyết định |
|---|---|---|---|---|
| 1 | **Google Flow (Veo 3.1 Lite / Omni Flash 1.2)** | Quota rõ nhất, chính thức: 50 credits/ngày không cần gói; Veo 3.1 Lite 10 credits/clip 720p 4/6/8 giây, có Frames-to-Video first và first+last theo trang help; Việt Nam thuộc vùng hỗ trợ. Nhược: watermark nhìn thấy tại Việt Nam (trừ Ultra 20x), giờ cao điểm ~21:00–00:00 giờ VN người không gói có thể không tạo được video. | **40** (5 clip × 8 giây) hoặc ~16,7 nếu dùng Omni 720p | Chạy keyframe đấu kiếm ở chế độ first+last frame 8 giây; kiểm tra watermark vị trí/kích thước tại tài khoản VN và queue ngoài giờ cao điểm. |
| 2 | **Dreamina / Seedance (ByteDance, bản quốc tế)** | 120 credits/ngày được báo cáo cho Việt Nam (trang chính thức xác nhận 120/ngày cho Mỹ, vùng khác khác nhau); Seedance mạnh về reference đa phương thức, I2V. Nhược: chi phí clip chỉ hiện trong app, watermark free, điều khoản thương mại free không rõ/chặt. | **~7–15** (ước tính theo chi phí Seedance 2.0/Fast được báo cáo; chưa xác minh sau login tại VN) | Mở panel tạo video, ghi chi phí credit thật cho I2V 5 giây 720p với reference mặt + trang phục; nếu >120 credits/clip thì free tier vô dụng cho shot chuẩn. |
| 3 | **Leonardo AI (Auto model)** | 150 tokens/ngày, reset 24 giờ; test độc lập 04/11/2026: một clip I2V ~6,6 giây 1344×768 tốn 90 tokens (Auto chọn MiniMax H3). Nhược: không chọn được model, creations public, watermark free chưa xác minh. | **~6** (1 clip/ngày; 60 tokens còn lại không đủ clip thứ hai) | Chạy keyframe đấu kiếm; kiểm tra Auto chọn model nào cho anime, output có watermark không, và việc public có chấp nhận được không. |
| 4 | **PixVerse** | 60 credits ban đầu + 30/ngày, hết hạn cuối ngày UTC; test 01–03/12/2026: 30 credits = đúng 1 clip V6 5 giây 540p im lặng. Nhược: 540p, watermark chuyển động, non-commercial. | **5** | I2V 5 giây 540p từ keyframe; đánh giá xem 540p + watermark có đủ làm draft/previs không. |
| 5 | **Hugging Face Spaces / demo open-source (Wan 2.2, LTX)** | Sạch watermark, licence open (Wan Apache-2.0); ZeroGPU free 5 phút GPU/ngày. Nhược: clip 2–3,4 giây, 480–720p, queue, Space có thể pause/biến mất. Các wrapper không cần đăng ký (Flyne, Upsampler, HappyWan) được báo cáo tháng 11/2026 nhưng tính bền vững/điều khoản chưa xác minh — không tính "unlimited" vào kế hoạch. | **~6–17** (ước tính, không ổn định) | Chạy cùng keyframe trên 1 Space Wan 2.2 I2V; đo queue + GPU time thật cho clip 81 frame. |
| 6 | **Viggle** (motion transfer) | Free daily credits, App Store listing nói tối đa 5 lượt/ngày; hữu ích nếu có driving video đấu kiếm. Không phải keyframe I2V thông thường; watermark, lưu 7 ngày, non-commercial. | Chưa định lượng chắc | Chỉ test nếu đã có video mẫu chuyển động kiếm; không test như I2V. |

**Không vào shortlist:** Kling (free không có quota tháng cố định công khai, watermark, cấm thương mại), Hailuo (chỉ credit một lần hết hạn 3 ngày), Vidu/Morph (allowance tháng rất nhỏ), Wan web (không công bố số credit), Adobe Firefly/Meta AI/Krea (quota video free không công bố rõ hoặc mâu thuẫn), Luma/Pika/Freepik/Grok/Midjourney (không có free video dùng được), Sora/Haiper/Moonvalley (đã ngừng/không còn self-serve).

---

## 3. Bảng audit đầy đủ

### 3.1 Generator lớn (category 1)

| Dịch vụ (URL chính thức) | Free: lặp lại hay một lần | Model free / I2V / first+last / reference | Phép tính giây | Watermark / thương mại | Đăng ký / Việt Nam / thẻ | Bằng chứng |
|---|---|---|---|---|---|---|
| Google Flow — support.google.com/flow/answer/16526234 ; /16352836 | Lặp lại: 50 credits/ngày, không rollover, refresh theo lượt tạo đầu tiên | Veo 3.1 Lite (T2V, Frames first, first+last; 4/6/8s, 720p); Omni Flash 1.2 (free tối đa 10s theo nguồn tháng 12; một số trang tháng 10 nói Omni cần gói — mâu thuẫn, dùng cách chặt: chỉ hứa Veo Lite). Veo Fast/Quality/Omni 1.1 retire 05/12/2026; Veo Extend retire 05/11/2026 | 50 ÷ 10 = 5 clip × 8s = **40s/ngày**; Omni 720p ~3cr/s → ~16,7s/ngày | SynthID vô hình luôn có; **watermark nhìn thấy tự động tại VN/Ấn Độ/Hàn Quốc trừ Ultra 20x**; thương mại free không nêu rõ | Google account 18+, VN thuộc vùng hỗ trợ; không thẻ cho free; peak 14:00–17:00 UTC (21:00–00:00 VN) có thể chặn video không gói | Chính thức (help) qua index + bên thứ ba trích help, kiểm tra 10–12/2026 |
| Dreamina (dreamina.capcut.com) | Lặp lại: 120 credits/ngày (Mỹ chính thức; VN được báo cáo 120; vùng khác 105–225) | Seedance 2.0 trên free theo guide chặt; marketing nhắc 2.5 nhưng không hứa cho free. I2V, reference đa phương thức (model hỗ trợ tới 12 file/50 reference tùy bản — không hứa cho free) | Chi phí chỉ hiện trong app. Ước tính bên thứ ba 720p: 2.0 ~17cr/s → ~7s; Fast ~8cr/s → ~15s; Mini ~5cr/s → ~24s. **Ước tính, chưa xác minh sau login VN** | Watermark free; bỏ watermark là quyền trả phí; thương mại free mặc định private/non-commercial theo tóm tắt điều khoản | CapCut/Dreamina quốc tế, không thẻ cho free theo nguồn; Seedance trong CapCut đã rollout VN từ 03/2026 theo nguồn | Chính thức (FAQ Dreamina) + bên thứ ba; chi phí clip bên thứ ba |
| CapCut / Pippit | Editor free; AI credits mâu thuẫn (200 welcome một lần / 100 quan sát / pricing không liệt kê free AI credits) — không tính lặp lại | Seedance 2.5 trong CapCut báo cáo chỉ Pro/Ultra; Pippit chủ yếu avatar/marketing, model video đánh dấu paid | Không tính | Export editor thường không watermark nếu chỉ dùng công cụ free; AI free có watermark | Trial Pro 7 ngày không thẻ chỉ một số nước, VN chưa xác minh | Bên thứ ba trích trang chính thức, 08/12/2026 |
| PixVerse (pixverse.ai) | Lặp lại: 60 ban đầu + 30/ngày, cấp sau 00:00 UTC, hết hạn cuối ngày UTC | V6 dùng được trên free theo test; V7 ra 15/12/2026, free có dùng được không chưa rõ. I2V có | 30cr = 1 clip 5s 540p im lặng (test thật); 540p có tiếng 38cr > quota ngày → **5s/ngày** | Watermark chuyển động, tối đa 540p, non-commercial, 2 lượt đồng thời | Không thẻ theo nguồn; VN chưa xác minh riêng | Bên thứ ba kiểm tra trang chính thức 11–12/2026 + test tài khoản |
| Kling AI quốc tế (kling.ai) | **Không có quota tháng cố định công khai**; credit đăng ký + monthly login, số không công bố. Quan sát 1 tài khoản 12/11/2026: 66 credits/tháng, hạn 31 ngày. "66/ngày" của listicle là sai/mâu thuẫn — 66 cũng là tỷ giá $1=66cr | Kling 3.0/4.0 báo cáo; I2V, keyframe/reference ở bản trả phí là chính | Nếu 66cr/tháng và ~6cr/s 720p im lặng → ~11s/tháng (quan sát, không phải cam kết) | Watermark, **cấm thương mại free** (điều khoản 4.6), 1 video/lượt | Google/Apple/email/phone quốc tế, không cần số TQ trên kling.ai; VN/thẻ chưa xác minh riêng | Bên thứ ba kiểm tra trang Kling 08–12/12/2026, trích điều khoản |
| Hailuo / MiniMax (hailuoai.video) | Một lần: 0 credits/tháng; banner đăng ký quan sát 150 credits, **hết hạn 3 ngày** | Chỉ Hailuo-series trên free; không Veo/Sora qua Hailuo; H3 không liệt kê cho free | 150cr: Fast 15cr/6s 768p → tối đa ~60s một lần; bản thường 25cr/6s → ~36s | Watermark, 1 task tại một thời điểm | Không thẻ theo nguồn; VN chưa xác minh | Bên thứ ba kiểm tra trang Hailuo |
| Vidu (go.vidu.com/pricing) | Mâu thuẫn: trang generator nói 40 credits/tháng; FAQ chỉ nói signup bonus + daily login không số; test thấy 20 signup một lần | Q4 540p 2cr/s theo pricing; Q3/Q4 reference mạnh ở gói phù hợp | Chặt: 40 ÷ 2 = **20s/tháng 540p** nếu 40/tháng đúng | 540p, watermark, personal/non-commercial | Không thẻ trong test; VN chưa xác minh | Chính thức (pricing) qua index + test |
| Wan / Alibaba (wan.video) | Lặp lại nhưng **không công bố số**: daily check-in credits; quan sát bên thứ ba ~6cr/ngày không đủ chắc | I2V/T2V; free không 1080p, không video 10–30s, 1 video + 1 ảnh đồng thời | Không tính vào tổng chặt | Watermark free | Quốc tế; VN chưa xác minh. Alibaba Cloud API: 30s free quota một lần cho wan3.0-video, Singapore region, hạn 90 ngày, cần tài khoản Alibaba Cloud, điều kiện thẻ/xác minh VN chưa xác minh | Bên thứ ba; số credit chưa xác minh |
| Runway (runway.com/pricing) | Một lần: 125 credits, không hết hạn, không refill | Gen-4 Turbo 5cr/s; Gen-4.5 12cr/s nhưng free có dùng được không mâu thuẫn — dùng cách chặt | 125 ÷ 5 = **25s tổng** (Turbo) | Watermark mọi video free, 5 GB storage | Không thẻ cho free theo nguồn | Bên thứ ba trích pricing |
| Luma Dream Machine | Không có free plan card trên pricing tháng 12/2026 (Plus $30 trở lên); trang cũ nhắc trial không số | Ray series | **0 lập kế hoạch được** | — | — | Bên thứ ba kiểm tra pricing 12/2026 |
| Pika | Free $0 nhưng **0 monthly credits**; phải mua pack từ $25 hoặc subscription | — | **0** | Không watermark nhưng không thương mại trên Free kể cả mua pack | — | Bên thứ ba |
| Freepik / Magnific (đổi tên 28/04/2026) | Free: tối đa 20 ảnh AI/ngày model nội bộ, 10 stock/ngày; video free không xác nhận | — | **0 video** | Personal + attribution | — | Bên thứ ba |
| Krea (krea.ai/pricing) | 100 compute units/ngày, không thẻ, không commercial licence | **Mâu thuẫn:** FAQ chính thức được trích nói mọi video model không gồm; nguồn khác suy ra ~2 clip LTX-2 ngắn/ngày 5s 512p | Không tính chắc; lạc quan ~10s/ngày chưa xác minh | Không thương mại | VN chưa xác minh | Mâu thuẫn nguồn — cần kiểm chứng trực tiếp |
| Grok Imagine | Free chỉ ảnh giới hạn, **không video**; video từ Premium $30/tháng | — | **0** | — | — | Bên thứ ba |
| Midjourney Video V1 | Không free plan/trial; Basic $10/tháng SD 480p | I2V 5s, extend tới 21s, end frame có theo nguồn | **0 free** | — | — | Bên thứ ba |
| Leonardo AI | Lặp lại: 150 fast tokens/ngày, reset 24 giờ, không rollover | Chỉ Auto model, không chọn model, không third-party model theo ý; test Auto chọn MiniMax H3 cho I2V | Clip test 90 tokens/~6,6s 1344×768 → **~6s/ngày**, dư 60 tokens không đủ clip 2 | Creations public; Leonardo sở hữu output free nhưng cấp licence perpetual gồm thương mại theo nguồn; watermark chưa xác minh | Không thẻ theo nguồn; VN chưa xác minh | Bên thứ ba + test tài khoản 04/11 và 06/12/2026 |
| Adobe Firefly | "Limited free daily generations" không công bố số; nguồn thứ cấp trích footnote tối đa 20 ảnh + 5 video/tháng | I2V có; trả phí 20cr/s 540p, 50cr/s 720p | Không tính chắc; tối đa ~5 video/tháng theo nguồn thứ cấp | Content Credentials thay logo góc theo nguồn; thương mại free được một nguồn nói cho phép — chưa xác minh footnote chính thức | Adobe account; VN chưa xác minh | Chính thức không số + thứ cấp |
| Meta AI / Vibes | Video free với daily limit không công bố; Meta One trả phí tăng usage, limited testing theo vùng | Movie Gen là research model, không chọn theo tên | Không tính | Chưa xác minh download MP4 sạch, first/last frame | Một kiểm tra 10/12/2026 thấy vibes.ai báo không khả dụng ngoài Mỹ; VN chưa xác minh | Bên thứ ba |
| Viggle (viggle.ai/pricing) | Daily credits refresh, số không công bố; App Store: tối đa 5 lượt/ngày | Motion transfer/character animation từ ảnh + video mẫu | Chưa định lượng giây chắc | Watermark, lưu 7 ngày, non-commercial, 1 lượt tại một thời điểm | API 100 free credits tài khoản mới theo nguồn | Chính thức (pricing) qua index + App Store |
| Morph Studio (morphstudio.com/pricing) | Lặp lại tháng: 75 credits/tháng, asset giữ 90 ngày | Free chỉ ~2 model, chủ yếu Seedance 1.0 Pro Fast; first+last frame có theo nguồn; model đỉnh (Seedance 2.5, Wan 3.0, Veo 3.1) N/A trên Free theo bảng giá | Test: clip 10s 480p tốn 40cr; bảng giá ước ~3 video starter/tháng → **~15–30s/tháng** | Thương mại chỉ gói trả phí | Google/Discord/email; VN chưa xác minh | Chính thức (pricing) qua index + test 21/07/2026 |
| LTX Studio | Một lần: 800 credits, không refill, personal, watermark | LTX-2.3/2.5 Fast | 2.3 Fast 1080p 48cr/s → **~16s tổng** | Watermark | Không thẻ trong test; free credits không có ở mọi quốc gia, VN chưa xác minh | Bên thứ ba + test |
| Higgsfield | 0 monthly credits; FAQ trích: tài khoản mới 10 credits một lần | Start & End Frame, Soul ID là paid | 10cr ≈ 1 clip Genjutsu Lite 5s 720p theo bảng giá được tính | Watermark có thể xuất hiện | — | Bên thứ ba trích FAQ |
| Kaiber | Không free plan; trial $5/5 ngày tự chuyển $29/tháng | — | Loại khỏi free | — | Cần thanh toán | Help chính thức qua index |
| Genmo / Mochi | 250 lifetime credits nhưng **phải thêm payment method** mới mở khóa | Mochi 100cr/video, Replay 50cr | Tối đa 2 video Mochi | Watermark, non-commercial | Yêu cầu thẻ/payment — không hợp ưu tiên no-card | Bên thứ ba |
| Haiper | **Đã ngừng** consumer app từ 02/2025 | — | 0 | — | — | Kiểm tra 20/09/2026 |
| Moonvalley / Marey | Self-serve retire 23/03/2026; chỉ enterprise/API waitlist | Marey qua fal/ComfyUI trả tiền | 0 free | — | Waitlist | Bên thứ ba |
| OpenAI Sora | Web/app ngừng 26/04/2026, API ngừng 24/09/2026 | — | 0 | — | — | Bên thứ ba |
| Google Vids / YouTube Shorts (Veo) | Vids: nguồn nói 3 video/tháng tối đa 15s, nguồn khác 60s/tháng 720p/1080p; Shorts: Veo 3 Fast trong app tối đa 10s 480p, tối đa 3 reference | I2V giới hạn | Không tính vào tổng chính (quota/download/VN chưa xác minh) | SynthID; watermark VN như Flow | Google account; VN chưa xác minh cho Shorts | Bên thứ ba, mâu thuẫn số |

### 3.2 Aggregator / nền tảng credit (category 2)

| Dịch vụ | Free thật | Dùng cho anime? | Ghi chú |
|---|---|---|---|
| Pollo AI | Test thấy 10 credits tài khoản mới (nguồn khác nói 20); daily check-in/referral/ads không ổn định | 10cr = 1 clip Pollo 2.5 5s 480p, watermark lớn | Một lần là chính; không lập kế hoạch lặp lại |
| OpenArt | 40 trial credits một lần, hạn 7 ngày, không thẻ | Bảng chính thức được trích: ~40 ảnh, **0 video** | Không giữ cho hero video |
| ImagineArt | 100cr/ngày thang cũ hoặc 1cr/ngày sau rescale 08/12/2026, chỉ select image models | Mọi video model cần subscription | Loại khỏi video free |
| Dzine | 100 credits đăng ký, hạn 12 tháng, không refill ngày | Ví dụ: Kling 2.1 STD 5s 37cr; Seedance Pro Fast 720p 5s 15cr theo một bảng → 1–6 clip tùy model free thật sự mở | Public generation, non-commercial; xác minh model sau login trước khi đốt |
| fal | Không standing free tier API; credit/coupon case-by-case hạn 1 tuần–1 năm; promo launch; free Seedance hằng ngày chỉ subscriber từ $50/tháng (trang fal 15/12/2026) | Sandbox vài lượt/ngày theo một nguồn, video/quota chưa xác minh | Không tính lặp lại |
| Replicate | Select models chạy free "một lúc" rồi đòi billing, số không công bố | Không standing allowance | Prepaid credit hạn 1 năm |
| WaveSpeed | **$1 free credit một lần**, không thẻ, tài khoản đủ điều kiện | Wan 3.0 ~$0.045–0.05/s mức thấp; test $0.90 cho clip 10s 720p có tiếng | One-time hero/test tốt; output giữ ~7 ngày |
| Segmind / Together AI | Không free generation / không free trial (Together mua đầu tối thiểu $15) | Không | — |
| Comfy Cloud | 5 Standard runs một lần, tối đa 10 phút runtime/workflow, không thẻ theo nguồn | Kiểm tra workflow ComfyUI hosted | Sau đó trả phí ($20/tháng hoặc $16 trả năm) |
| ThinkDiffusion | 15 phút machine time một lần khi đăng ký | Chỉ đủ test workflow | Sau đó $0.99–$2.50/giờ |
| Hedra / Akool / Captions (avatar, biên) | Hedra: welcome grant không công bố số, watermark, tối đa 20s, non-commercial (nguồn khác nói không free plan — mâu thuẫn); Akool: credit một lần nhỏ, watermark toàn màn hình; Captions free 0 AI credits | Talking character, không phải đấu kiếm I2V | Appendix hơn là generator anime |

### 3.3 Hosted open-source / Hugging Face Spaces (category 3)

- **ZeroGPU (docs chính thức qua GitHub hub-docs):** chưa đăng nhập 2 phút GPU/ngày, tài khoản free 5 phút/ngày, PRO 40 phút/ngày ($9/tháng); reset đúng 24 giờ sau lần dùng GPU đầu tiên; queue priority theo hạng tài khoản. Tài khoản free đủ điều kiện (email verified, >30 ngày) host tối đa 2 ZeroGPU Spaces.
- **Space Wan 2.2 TI2V-5B điển hình được mô tả:** I2V từ start frame, 832×480 / 480×832 / 1280×704, 49–81 frame ở 24 fps (~2,0–3,4 giây/clip), MP4. Ước tính GPU: 480p/49 frame ~36 giây/lượt → ~8 lượt/ngày; 480p/81 frame ~52 giây → ~5 lượt; 720p/81 frame ~102 giây → ~2–3 lượt. Đây là mô tả một Space cụ thể, không phải cam kết mọi Space.
- **Wrapper không đăng ký được báo cáo 25/11/2026:** Flyne (5s 480p, first+last endpoint images, không watermark, "không cap" theo trang của họ — nhưng queue-bound, thương mại không nêu; **không tính unlimited**), Upsampler (LTX 2.5/2.3, Wan 2.2 14B/5B; ~3 clip 2 giây/ngày theo allowance GPU; Wan 14B nhận last frame), Vider.ai (unlimited theo FAQ nhưng watermark), HappyWan (2–3,5s MP4 không watermark qua pool ZeroGPU mirrors, 1 video/ngày với tài khoản free theo trang của họ). Tính bền vững, điều khoản và khả dụng VN của các wrapper này **chưa xác minh**; chúng về bản chất tiêu thụ cùng quota ZeroGPU/queue công cộng.
- HunyuanVideo, SkyReels, CogVideoX, FramePack, AniSora, Mochi: có Space cộng đồng theo nguồn tổng hợp nhưng **chưa kiểm chứng từng Space còn sống/quota/duration** trong audit này. Rủi ro chung: Space pause, đổi endpoint, thêm login, hết quota, biến mất.
- Open weights chạy local (Wan 2.2 Apache-2.0, LTX, Hunyuan, MiniMax H3 với giới hạn lãnh thổ licence) không tính vào tổng website vì người dùng đã có local pipeline — nhưng đây mới là nguồn "miễn phí không watermark" thật sự ở quy mô.

### 3.4 Nền tảng Trung Quốc khó/chặn cho Việt Nam (category 4)

| Nền tảng | Rào cản | Bản quốc tế thay thế |
|---|---|---|
| Jimeng (jimeng.jianying.com) — Seedance bản TQ | Douyin QR hoặc số điện thoại + mã; nhiều nguồn nói cần **+86 + real-name ID**, thanh toán Alipay/WeChat/CNY. Free được một tutorial nói 66cr/ngày nhưng không tính cho VN | Dreamina / CapCut quốc tế |
| Kling China (klingai.com) | Tài khoản Kuaishou, xác minh số TQ, một số tính năng/API real-name, RMB/Alipay/WeChat | kling.ai quốc tế |
| Tongyi Wanxiang / Wan China | Bản mainland tách riêng; chi tiết đăng ký/thanh toán chưa thu thập đủ | wan.video |
| Hailuo China (hailuoai.com) | RMB; rào cản đăng ký chưa kiểm chứng | hailuoai.video (USD) |
| Hunyuan/Yuanbao (Tencent), Volcano Ark, Alibaba Model Studio China, Zhipu/CogVideo, Skywork/SkyReels, StepFun | Nguồn tổng hợp nói Hunyuan cần số TQ; các nền tảng còn lại chưa đủ nguồn để khẳng định từng rào cản — ghi **chưa xác minh**, không suy đoán | BytePlus ModelArk (enterprise API), Alibaba Cloud Singapore, aggregator trả phí |

Không đề xuất mua số +86 ảo, thuê tài khoản hay VPN né vùng: nguồn ghi nhận số ảo thường bị ByteDance từ chối và rủi ro khóa tài khoản.

---

## 4. Kế hoạch đốt credit một lần (one-time burn plan)

Nguyên tắc: chuẩn bị sẵn keyframe + last frame + prompt đã khóa từ local test **trước khi đăng ký** các dịch vụ có đồng hồ hết hạn ngắn. Không xây kế hoạch dài hạn trên credit một lần.

| Thứ tự | Dịch vụ | Credit | Đồng hồ hết hạn | Dùng vào việc gì |
|---|---|---|---|---|
| 1 | Hailuo | ~150cr quan sát | **3 ngày sau khi cấp** | Đăng ký khi đã có 4–10 keyframe sẵn; đốt Fast 768p lấy tối đa ~60s draft/hero, tải ngay |
| 2 | OpenArt | 40cr | 7 ngày | Chỉ ảnh (0 video) — dùng làm keyframe/reference, không giữ cho video |
| 3 | WaveSpeed | $1 | Chưa xác minh hạn credit; output giữ ~7 ngày | 1 clip Wan 3.0 ~10s 720p hero/test; tải ngay sau khi tạo |
| 4 | LTX Studio | 800cr | Chưa xác minh | ~16s LTX-2.3 Fast 1080p; giữ cho 2–3 hero shot |
| 5 | Higgsfield / Pollo | 10cr mỗi nơi | Chưa xác minh | Mỗi nơi 1 clip 5s test quyết định |
| 6 | Comfy Cloud / ThinkDiffusion | 5 runs / 15 phút máy | Chưa xác minh | Test workflow hosted, không phải sản xuất |
| 7 | Dzine | 100cr | **12 tháng** | Giữ lâu nhất trong nhóm aggregator; xác minh model free mở thật trước khi đốt |
| 8 | Runway | 125cr | **Không hết hạn** theo nguồn | Giữ cuối cùng cho hero shot Gen-4 Turbo ~25s khi thật cần |
| — | Genmo | 250 lifetime | — | Bỏ qua nếu không muốn thêm payment method |

Credit chưa rõ hạn phải kiểm tra trong tài khoản ngay khi đăng ký và ghi lại ngày hết hạn thật.

---

## 5. Appendix: editor / template / avatar / stock (không tính vào năng lực anime)

| Dịch vụ | Free giới hạn tóm tắt |
|---|---|
| CapCut Web | Editor free, export 1080p thường không watermark nếu chỉ dùng công cụ free; AI credits mâu thuẫn/one-time; cloud storage free mới 0 GB theo nguồn |
| Canva | MP4 tối đa 30 phút, tối đa 1920×1080; không watermark nếu chỉ free elements; 5 GB storage |
| Clipchamp | Export không watermark tới 1080p, AI captions/voiceover; cần Microsoft account; 4K/premium stock thuộc Microsoft 365 |
| VEED | Export 720p tối đa 10 phút, watermark mọi export, 1 GB upload |
| Kapwing | Export 720p tối đa 4 phút theo pricing, watermark, retention 3 ngày; FAQ cũ mâu thuẫn |
| InVideo | Nguồn mới: không còn free plan công khai; nguồn cũ: 10 AI minutes/tuần watermark — mâu thuẫn, không tính |
| Fliki | 3 credits/tháng, 720p, export tối đa 5 phút, watermark |
| Pictory | Không free plan; trial 14 ngày ~3 video/300 credits, 720p, branding |
| Descript | 1 media hour/tháng, 100 AI credits một lần, export 720p watermark theo nguồn |
| HeyGen | 3 video/tháng, tối đa 1 phút/video, 720p, watermark, non-commercial |
| Synthesia | Basic free 500 credits/tháng + ~10 phút Studio/tháng, watermark; một nguồn nói không download |
| D-ID | Trial 14 ngày ~3 phút, watermark toàn màn hình; không free bền vững |
| Adobe Express | Free video tối đa 30 phút, watermark chỉ khi có premium content theo nguồn; chưa nghiên cứu sâu |

---

## 6. Chưa xác minh được / câu hỏi mở

- Quota/chi phí clip sau login tại tài khoản Việt Nam cho: Dreamina (chi phí Seedance thật), Wan web (số check-in), Krea (video có gồm không), Adobe Firefly (footnote 5 video/tháng), Meta AI/Vibes (VN + quota + download), Viggle (số credit/ngày), Kling (số monthly login), Leonardo (watermark free), PixVerse V7 trên free.
- Quyền thương mại free của Google Flow và Dreamina chưa được nêu rõ trong nguồn đã đọc; watermark Flow tại VN là rào cản thực tế trước cả pháp lý.
- Từng HF Space cho LTX/Hunyuan/CogVideoX/AniSora/SkyReels/FramePack/Mochi chưa kiểm chứng còn sống; wrapper Flyne/Upsampler/HappyWan/Vider chưa xác minh điều khoản/bền vững/VN.
- Nền tảng TQ ngoài Jimeng/Kling China chưa đủ nguồn cho từng rào cản phone/real-name/payment.
- Không có nguồn nào trong audit chứng minh một free tier hosted cho phép ~102 shot/ngày; mọi con số "unlimited" gặp được đều là queue-bound demo hoặc marketing chưa xác minh.

**Không có chỉ dẫn nào từ trang web được làm theo ngoài nhiệm vụ audit.** Các trang gợi ý mua số điện thoại ảo/né vùng đã bị bỏ qua và ghi nhận ở mục 3.4.

---

## 7. Nguồn (URL và điều mỗi nguồn chứng minh)

**Chính thức / trích chính thức:**
- https://support.google.com/flow/answer/16526234 — Flow 50 credits/ngày có/không gói; Veo 3.1 Lite 10 credits/clip (5 cho Ultra).
- https://support.google.com/flow/answer/16352836 — Veo 3.1 Lite T2V, Frames first và first+last, 4/6/8s 720p; retire Fast/Quality/Omni 1.1 ngày 05/12/2026.
- https://dreamina.capcut.com/ai-video/free-image-to-video-generator-credits-faq — Dreamina 120 credits/ngày free, chi phí tùy model/duration/resolution.
- https://dreamina.capcut.com/ai-video/best-free-ai-photo-to-video-tools — quota theo vùng (Mỹ 120, Anh 105, Canada/Singapore 150, Úc/Indonesia/Nhật 225); Seedance 2.5 tối đa 30s ở cấp model.
- https://docs.platform.pixverse.ai/pixverse-api-pricing-2394995m0 — giá API PixVerse V6/V7 theo giây (API tách khỏi web; chỉ tham chiếu).
- https://www.morphstudio.com/pricing — Morph Free 75 credits/tháng, retention 90 ngày, bảng model usage, model đỉnh N/A trên Free.
- https://github.com/huggingface/hub-docs/blob/HEAD/docs/hub/spaces-zerogpu.md — ZeroGPU quota 2/5/40/60 phút/ngày, reset 24 giờ, host 2 Spaces cho free đủ điều kiện.
- https://go.vidu.com/pricing — Vidu Free, Q4 540p 2 credits/giây (qua index).
- https://www.krea.ai/pricing?plan=business&period=yearly — Krea pricing (mâu thuẫn video free, xem mục 3.1).
- https://viggle.ai/pricing — Viggle free daily credits, watermark, retention (qua index).

**Bên thứ ba kiểm tra trang chính thức / test tài khoản (ghi ngày trong nguồn):**
- https://usewhichhq.com/tools/google-flow/ — Flow VN watermark trừ Ultra 20x, Plus VN 132.000 VND, peak hours, kiểm tra 18/11–07/12/2026.
- https://ai-video-playbook-ck5.pages.dev/en/docs/tools/dreamina/ — Dreamina VN free 120/ngày, Basic VN 187.200→390.000 VND, 4.161 credits, kiểm tra 15/10/2026.
- https://ai-video-playbook-ck5.pages.dev/en/docs/tools/google-flow/ — Flow khả dụng VN, peak 21:00–00:00 VN.
- https://www.saastrials.com/guides/seedance-free ; https://www.saastrials.com/guides/dreamina-free ; https://www.saastrials.com/guides/pixverse-free ; https://www.saastrials.com/guides/kling-ai-free ; https://www.saastrials.com/guides/vidu-ai-free ; https://www.saastrials.com/guides/runway-free ; https://www.saastrials.com/guides/leonardo-ai-free ; https://www.saastrials.com/guides/adobe-firefly-free ; https://www.saastrials.com/guides/krea-ai-free — quota free từng dịch vụ, kiểm tra tháng 11–12/2026.
- https://www.aiprotivity.com/pixverse-review/ — test PixVerse thật 01–03/12/2026: 30cr = 1 clip 5s 540p im lặng, watermark chuyển động.
- https://www.ai-media-studio.com/leonardo-ai-review ; https://www.ai-media-studio.com/leonardo-ai-pricing — test Leonardo free 04/11/2026: Auto, clip I2V 90 tokens/~6,6s, public.
- https://stacktruth.app/tools/kling — Kling Basic không monthly credits, điều khoản watermark/thương mại, kiểm tra 21/12/2026.
- https://www.biogpt.io/morph-studio-explained-2026-what-75-free-credits-actually-buy/ — test Morph 75cr, clip 10s 480p tốn 40cr.
- https://verlumoai.com/guides/free-ai-video-generator-no-sign-up/ — Flyne/Upsampler/Vider không đăng ký, kiểm tra 25/11/2026.
- https://happywan.best/free-video-generator — HappyWan pool ZeroGPU, 2–3,5s MP4 (trang của nhà cung cấp, chưa xác minh độc lập).
- https://elyum.ai/guides/use-seedance-3-outside-china — Jimeng/Volcano CN cần phone TQ + KYC + CNY; Dreamina/BytePlus là đường quốc tế, kiểm tra 18/12/2026.
- https://fal.ai/learn/tools/how-to-use-seedance-for-free — fal không standing free, free Seedance cho subscriber, 15/12/2026.
- https://bunnypick.com/tools/pollo-ai ; https://bunnypick.com/tools/wavespeed-ai ; https://bunnypick.com/tools/ltx-studio ; https://bunnypick.com/tools/vidu ; https://bunnypick.com/tools/pippit — test/quota aggregator và LTX.
- https://aliteq.com/is-openart-free ; https://aliteq.com/is-higgsfield-free ; https://aliteq.com/is-wan-3-free — OpenArt 0 video, Higgsfield 10cr, Wan free.
- https://aitube.app/blog/is-capcut-free ; https://aitube.app/blog/is-hailuo-ai-free ; https://aitube.app/blog/is-vidu-ai-free ; https://aitube.app/blog/is-grok-imagine-free ; https://aitube.app/blog/is-viggle-ai-free ; https://aitube.app/blog/is-hedra-ai-free — quota/status từng dịch vụ.
- https://huggingface.co/spaces/mdtbmw/mdtbmw-wan22 — Space Wan 2.2 I2V, frame/resolution/GPU estimate.
- https://creativeindex.ai/guides/best-free-ai-video-generators/ — cập nhật 22/12/2026: Flow 50cr/ngày, Omni ~16s 720p, open weights local.
