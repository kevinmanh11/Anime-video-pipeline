# Khảo sát dịch vụ GPU triển khai pi-H3 — 2026-12-21

## Tiêu chí
- Model: pi-H3 NVFP4 (Blackwell sm_120, CUDA 13+), bộ file ~36,5GB, peak VRAM ~29GB trên RTX 5090 32GB theo workflow chính thức; RTX PRO 6000 96GB là card đang dùng trên molab.
- Sản lượng: 10 phút phim/ngày = ~16,9 giờ render/tháng; 30 phút/ngày = ~50,7 giờ/tháng (preset 1152×640, tỉ lệ hiệu dụng 3,38:1 gồm 30% retake).
- Giá khảo sát ngày 2026-12-21, USD, chưa thuế. Giá marketplace thay đổi theo giờ.

## Bảng chi phí ước tính/tháng (chỉ GPU + storage ghi rõ)

| Dịch vụ / GPU | Giá/giờ | 10 phút/ngày | 30 phút/ngày | Ghi chú |
|---|---:|---:|---:|---|
| Salad RTX 5090 batch | $0,25 | ~$4,2 | ~$12,7 | Rẻ nhất nhưng interruptible, container ephemeral, image cap 35GB nén, Windows giữ một phần VRAM |
| Vast.ai RTX 5090 (median host verified, reliability ≥99%) | $0,67 | ~$11,3 | ~$34,0 | Chưa gồm storage/bandwidth; host rẻ nhất verified ~$0,41 |
| RunPod RTX 5090 Community + network volume 100GB | $0,69 + $9/tháng | ~$20,7 | ~$44,0 | Hay hết hàng; referral thường +$5 sau nạp $10 |
| Colab Pro+ (G4 RTX PRO 6000, 600 CU) | cố định | $49,99 | $49,99 (sát nút) | ~48,6 giờ G4/tháng theo rate tháng 12; phụ thuộc cấp phát |
| Vast.ai RTX PRO 6000 | $1,00–1,47 | ~$16,9–24,8 | ~$50,7–74,5 | Chưa gồm storage/bandwidth |
| RunPod RTX PRO 6000 Community + volume | $1,69 + $9/tháng | ~$37,6 | ~$94,7 | Ổn định hơn marketplace |
| Nebius RTX PRO 6000 + disk | $1,80 | ~$37,5 | ~$98,4 | Datacenter thật, preemptible từ $0,79 (giá động, phải đặt max price) |
| Modal RTX PRO 6000, trừ $30 credit free/tháng | $3,39 + CPU/RAM | ~$27,3+ | ~$141,9+ | Serverless, không idle; $30 free ≈ 8,8 giờ GPU |
| Colab Ultra 5x (1.000 CU) | cố định | $99,99 | $99,99 | ~81 giờ G4/tháng; thừa cho 10 phút/ngày |

## Ưu đãi đáng dùng thật (cá nhân, không cần startup)
- **Modal Starter: $30 credit/tháng, lặp lại hằng tháng** — ưu đãi free tốt nhất dùng lâu dài; đủ ~8,8 giờ RTX PRO 6000, khoảng nửa nhu cầu 10 phút/ngày.
- **RunPod referral:** đăng ký bằng Google qua link giới thiệu + nạp $10, thường nhận thêm $5 (96% nhận ≤$10), hết hạn 90 ngày.
- **Civo: $250 credit tháng đầu** (cần thẻ), H100 $2,99/giờ → ~83 giờ H100; nhưng H100 không chạy stack NVFP4, phải dùng đường FP8/Spark chưa đo trên H100.
- **OVHcloud: $200 credit tháng đầu**, H100 ~$2,99/giờ → ~67 giờ; cùng hạn chế H100, quota GPU có thể bằng 0 lúc đăng ký.
- **Lightning AI:** credit free không còn niêm yết rõ từ 11/12/2026, không tính vào kế hoạch.
- Startup credits (RunPod $1K, Lambda $1K qua NVIDIA Inception, Nebius tới $50K) đều cần điều kiện startup/vốn, không tính chắc.

## Bẫy chi phí
- Vast.ai: storage tính cả khi stop (median ~$0,27/GB-tháng → 100GB ≈ $27/tháng nếu giữ instance), bandwidth tính riêng (median ~$0,013/GB; tải lại model 36,5GB mỗi ngày ≈ $14/tháng). Phải lọc host verified, reliability ≥99%, storage/bandwidth rẻ, và destroy instance sau batch.
- RunPod: pod stop vẫn tính volume disk $0,20/GB-tháng; dùng network volume $0,09/GB-tháng (100GB = $9) hoặc global volume beta 100GB đầu free.
- Salad: node là PC cá nhân, có thể rớt bất cứ lúc nào; disk ephemeral; image cap 35GB nén nên không bake trọn bộ model 36,5GB + ComfyUI; VRAM bị Windows giữ một phần trong khi peak đã ~29/32GB.
- Colab: units cháy cả lúc idle, cấp phát G4 không bảo đảm, rate đốt units tăng ~39% từ tháng 7 đến tháng 12/2026.

## Kết luận xếp hạng
1. **Rẻ nhất dùng thật: Vast.ai RTX 5090 on-demand, host verified reliability ≥99%** — khoảng $11/tháng cho 10 phút/ngày, $34/tháng cho 30 phút/ngày, cộng storage/bandwidth nếu chọn host khéo thì vẫn dưới RunPod/Colab. Rủi ro: marketplace, phải test host và tự động hóa destroy/retry.
2. **Cân bằng nhất: RunPod RTX 5090 Community + network volume** — khoảng $21/$44 mỗi tháng, dễ triển khai ComfyUI, storage bền, ít bẫy hơn Vast.
3. **Ổn định nhất không cần quản máy: Colab Pro+** — $49,99/tháng cố định, đủ 10 phút/ngày, sát nút 30 phút/ngày, rủi ro cấp phát G4.
4. **Free bổ trợ: Modal $30/tháng** chạy tràn/retake; **Civo/OVH credit** chỉ đáng nếu test đường H100 FP8 thành công.
5. Salad batch rẻ nhất trên giấy nhưng không nên làm máy chính cho model này.

## Việc cần test trước khi chốt (chưa chạy)
- Test 1 host Vast.ai RTX 5090: cài stack pi-H3 NVFP4, đo render preset 1152×640, peak VRAM, thời gian tải model, tổng hóa đơn thật cho 1 batch 10 phút.
- So cùng batch trên RunPod 5090 Community để có số đối chứng.
- Chỉ nạp tiền tối thiểu ($5–10) cho test; chưa đăng ký gói tháng nào.

## Có nơi nào hào phóng như molab không (card nhỏ hơn cũng được) — bổ sung 2026-12-21
- **Không nơi nào ngang molab.** Molab cho RTX PRO 6000 96GB free, session tới 12 giờ; hiện GPU access đã chuyển sang xét duyệt (ưu tiên academic đã xác minh), nên tài khoản đang có quyền là tài sản phải giữ, tránh vi phạm chính sách.
- Gần nhất về card: **Hugging Face ZeroGPU** cùng RTX PRO 6000, bản large 48GB tính quota 1×, free 5 phút/ngày, PRO $9/tháng được 40 phút/ngày. Nếu mỗi clip tốn ~30 giây quota thì PRO cho khoảng 80 clip/ngày ≈ 9 phút video/ngày, nhưng phải đóng gói Gradio Space, model nạp lúc startup, quota tính theo người gọi, chưa test với pi-H3/ComfyUI custom nodes.
- Hào phóng nhất về giờ free lặp lại: **Kaggle 2×T4 ~30 giờ/tuần** và **Modal $30 credit/tháng** (~8,8 giờ RTX PRO 6000 hoặc ~56 giờ T4). Kaggle không chạy stack NVFP4; Modal chạy được nhưng ít giờ card lớn.
- **Paperspace Growth $39/tháng** có máy A5000/A6000/A100-80G "free" khi còn capacity, nhưng hàng đợi và storage 50GB; bản free chỉ M4000 8GB.
- Ưu đãi một lần đáng gom: **AMD Developer Cloud $100 credit MI300X 192GB** (~38–50 giờ, hết hạn 30 ngày, cần duyệt + thẻ, ROCm nên không chạy stack CUDA/NVFP4), **Civo $250**, **OVH $200**, **GPUtw tặng 120 phút RTX PRO 6000** dịp Giáng sinh (số lượng giới hạn, hết hạn 15/01).
- Kết luận: giữ molab làm máy chính, gom Modal + ZeroGPU PRO ($9) làm máy phụ rẻ, Vast/RunPod 5090 làm phương án trả tiền khi molab bị thu hồi.
