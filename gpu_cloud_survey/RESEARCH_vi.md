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

## Tính kỹ HF PRO vs Salad/Vast và chuẩn 1 giờ video/ngày — 2026-12-23
Giả định: 30 ngày/tháng, retake +30%, tỉ giá quy đổi 26.300 VND/USD. Preset nhanh 1152×640 steps 4 đo 2,60 giây máy/giây video; preset đẹp 1344×768 đo 30 giây/clip 5,875 giây = 5,11:1. Chưa gồm thuế/phí thanh toán, storage/bandwidth Vast, thời gian nạp model/queue.

| Chuẩn | GPU cần/ngày | GPU cần/tháng | Salad Lowest 0,25 USD/giờ | Vast median 0,60–0,67 USD/giờ | HF PRO |
|---|---:|---:|---:|---:|---:|
| 10 phút/ngày, preset nhanh | 0,56 giờ | 16,9 giờ | 4,23 USD (~111k) | 10,1–11,3 USD (~267–298k) | 9 USD (~237k), quota 20 giờ/tháng + 2 USD credit; vừa trên giấy nếu dùng đều và đóng gói Gradio chạy được |
| 10 phút/ngày, preset đẹp | 1,11 giờ | 33,2 giờ | 8,30 USD (~218k) | 19,9–22,2 USD (~524–585k) | Quota thiếu ~13 giờ/tháng; mua vượt quota 6 USD/giờ làm tổng ~87 USD, loại |
| 1 giờ/ngày, preset nhanh | 3,38 giờ | 101,4 giờ | 25,35 USD (~667k) | 60,8–67,9 USD (~1,60–1,79 triệu) | Thiếu ~81 giờ/tháng; tổng nếu mua vượt quota ~495 USD, loại |
| 1 giờ/ngày, preset đẹp | 6,64 giờ | 199,1 giờ | 49,79 USD (~1,31 triệu) | 119,5–133,4 USD (~3,14–3,51 triệu) | Thiếu ~179 giờ/tháng; tổng nếu mua vượt quota ~1.082 USD, loại |

- Salad RTX 5090: Lowest 0,25, Low 0,367, Medium 0,483, High 0,60 USD/giờ, tính theo giây khi running, CPU/RAM gồm trong giá (salad.com/pricing, kiểm tra 2026-12-23). Lowest dễ bị preempt nhất; image tối đa 35GB nén, storage ephemeral (docs.salad.com). Bộ model pi-H3 ~36,5GB chưa test đóng gói/tải ngoài.
- Vast.ai là marketplace, không giá cố định: snapshot 17/12/2026 median RTX 5090 0,60 USD/giờ, lọc verified + reliability ≥99% median 0,67; storage tính cả khi stopped, bandwidth tính riêng theo host. Phải destroy sau batch và lọc host storage/bandwidth rẻ.
- HF PRO 9 USD/tháng: ZeroGPU 40 phút/ngày = 20 giờ/tháng nếu dùng đủ 30 ngày, +2 USD credit (~20 phút vượt quota). Vượt quota 1 USD/10 phút = 6 USD/giờ. ZeroGPU large là nửa RTX PRO 6000 48GB quota 1×; tốc độ pi-H3 trên nửa card và quota trừ thật chưa đo, nên mốc 10 phút preset nhanh chỉ vừa trên giấy với biên ~18%.
- Kết luận 1 giờ/ngày: ngân sách trả tiền rẻ nhất trên giấy là Salad Lowest ~667k/tháng preset nhanh hoặc ~1,31 triệu preset đẹp, với điều kiện test đóng gói/node/VRAM đậu. Mức dùng thật ổn định hơn là Vast ~1,6–1,79 triệu preset nhanh. HF PRO không còn là ứng viên ở chuẩn 1 giờ/ngày. Molab free nếu giữ được quyền vẫn là đường 0 đồng duy nhất và đủ giờ GPU/ngày trên giấy; nút thắt chuyển sang ~613 shot/ngày, ảnh khóa/QC/kịch bản.

### Vultr 300 USD cho chuẩn 1 giờ/ngày — kiểm tra 2026-12-23
- Ưu đãi còn niêm yết trên vultr.com/coupons: 300 USD credit khách mới, dùng trong 30 ngày đầu, một mã/tài khoản, phải liên kết thẻ hoặc PayPal, sản phẩm chọn lọc, không cộng dồn ưu đãi khác. Xóa resource trước khi credit hết hạn để tránh trừ thẻ.
- Giá GPU Vultr cập nhật 10/12/2026: L40S 48GB 1,671 USD/giờ → ~179,5 giờ; A100 PCIe 80GB 2,397 USD/giờ → ~125,2 giờ. Không có RTX 5090, nên stack NVFP4 không chạy nguyên trạng; phải dùng pi-H3 INT8 ConvRot + Spark-Attn, tốc độ trên L40S/A100 chưa đo.
- Nếu tốc độ bằng số đo PRO 6000: preset nhanh cần 101,4 giờ GPU/tháng cho 1 giờ video/ngày, vừa trong 179,5 giờ L40S và còn dư địa cho card chậm hơn tối đa ~1,77 lần; preset đẹp cần 199,1 giờ, thiếu ~19,6 giờ (~33 USD credit) ngay cả khi tốc độ bằng PRO 6000.
- Giá trị thật thấp hơn mặt credit: 179,5 giờ L40S quy theo Salad Lowest 0,25 USD/giờ chỉ tương đương ~45 USD giờ GPU, theo Vast verified 0,67 tương đương ~120 USD. Credit khóa trong hệ Vultr giá cao và hết hạn 30 ngày.
- Kết luận: đáng nhận một lần khi gói INT8 portable + hàng đợi keyframe đã sẵn để đốt trong 30 ngày; không phải giải pháp ngân sách dài hạn và không đăng ký trước khi workload sẵn.

### Bản pi-H3 nhẹ hơn — kiểm tra 2026-12-23
- Không có pi-H3 kiến trúc nhỏ chính thức: pi-H3 1.5 là adapter chưng cất 2/4 bước trên MiniMax H3 33B bản pruned. Nhẹ hơn chỉ đến từ quantization, offload hoặc model H3 đã cắt khối.
- W4A8/NVFP4 pruned: diffusion 12,54GB so INT8 ConvRot 20,97GB; ComfyUI-piFlow v1.4.3 đã sửa nạp adapter trên base W4A8/W6A8. Tổng file với encoder NVFP4 15,7GB + adapter 2,19GB + VAE INT8 2,61GB khoảng 33GB. W4A8 lossy, chưa A/B chất lượng anime/hanfu/cận mặt với INT8; tốc độ pi-H3 4 bước trên RTX 4090/3090 chưa đo.
- GGUF pruned Q4 11,6GB/Q5 14,1GB/Q6 16,7GB nhẹ file nhưng tương thích adapter DWD + Spark không chắc; có benchmark ghi GGUF Q3 không tái dùng cho workflow pi-H3. Không lấy làm đường chính.
- HyperFlow H3 Flash là model cắt thật 13,7B, file Q4 9,1GB/INT8 16GB/NVFP4 10,94GB; pi-H3 adapter chạy qua node riêng. Số cộng đồng trên RTX 5090: 4 bước 1344×768 khoảng 20,2 giây/clip 5 giây, peak 24GB, so workflow pi-H3 gốc 22 giây/29GB; thoại kém tin cậy hơn, chất lượng anime chưa chấm.
- pi-H3 2 bước nhẹ compute nhưng chất lượng đã đo thấp hơn và có vệt ngang, không đạt chuẩn preset đẹp.
- Salad Lowest: RTX 3090 0,09, RTX 4090 0,16, RTX 5090 0,25 USD/giờ. Để rẻ hơn 5090 preset đẹp 30 giây/clip, 4090 phải render dưới ~47 giây/clip và 3090 dưới ~83 giây/clip cùng chất lượng. Cổng test quyết định là A/B W4A8 4 bước trên 4090/3090 với cùng keyframe/seed.

### Mục tiêu 16GB — kiểm tra 2026-12-23
- VRAM 16GB đã có đường chạy thật: pi-H3 OrbitQuant W4A8 transformer 4 bước đã merge adapter 11,4GB, peak 9,2GiB trên RTX 4060 Ti 16GB, nhưng benchmark chỉ 832×480 (41 giây/clip 5,2 giây, 4 bước) và 1024×576 (69,1 giây); chưa chứng minh 1344×768. Chất lượng so BF16 cùng seed LPIPS 0,381 ở 4 bước, tác giả không khẳng định tương đương chất lượng.
- Tổng file dưới 16GB trên giấy: OrbitQuant transformer 4 bước 11,4GB + VAE encoder 0,36GB + audio VAE khoảng 0,61GB + Qwen3-VL-4B INT4 2,81GB + ClipProj khoảng 0,03GB = khoảng 15,31GB. ClipProj thay encoder 32B bằng 4B, proof of concept, chưa tích hợp/chưa A/B với OrbitQuant runtime và chưa chấm anime/hanfu.
- Đường ComfyUI W4A8 + adapter + ClipProj 4B INT4 + VAE INT8 tổng khoảng 20,79GB, không đạt tổng file 16GB dù có thể vừa VRAM 16GB bằng offload.
- Cổng chốt: cùng keyframe/seed, 1344×768, 4 bước, peak VRAM ≤15,5GB, chất lượng ≥8,2/10 theo 10 checkpoint, thời gian đủ rẻ hơn Salad 5090.

## Setup hợp lý nhất không molab (2026-12-23)
- Muse: kịch bản, storyboard, character sheet, ảnh khóa hero, QC; không sinh frame hàng loạt.
- Kaggle T4 free: máy frame chính, Illustrious/NoobAI + Lightning/DMD2 4 bước, character LoRA, IP-Adapter, ControlNet pose/depth, khóa nền, tạo 6 hình/giây thoại và 9 hình/giây hành động, RIFE lên 18fps.
- Salad RTX 3090 bằng 100k/tháng (~42 giờ): tràn frame, train LoRA, upscale/QC, cứu khi Kaggle hết quota; không dùng 5090 thường xuyên vì chỉ ~15 giờ.
- Modal 8,8 giờ + ZeroGPU 2,5 giờ RTX PRO 6000: chỉ pi-H3 preset đẹp cho cận mặt/đấu kiếm/cao trào, khoảng 1,7 giờ phim/tháng hay 3,4 phút/ngày sau retake.
- Mục tiêu chuẩn: 10 phút/ngày, 18fps đầu ra; khoảng 3,4 phút pi-H3 + 6,6 phút ảnh ghép. 30 phút/ngày khả thi GPU nếu 6 hình/giây và tái sử dụng asset, nút thắt chuyển sang kịch bản/QC/nhất quán.

## Yêu cầu 1 giờ phim/ngày không molab
- Steven yêu cầu giữ 1 giờ phim/ngày. Chỉ khả thi dạng limited-animation hybrid, không phải toàn pi-H3.
- Phân bổ: 3,4 phút pi-H3 cao trào + 56,6 phút ảnh ghép/rig/layer.
- Nhịp hình: 60% thoại/tĩnh 2 hình/giây, 30% trung bình 4 hình/giây, 10% hành động 9 hình/giây; nội suy/giữ hình lên 18fps. Tổng khoảng 11.880 frame thật/ngày, vừa trần Kaggle+Salad khoảng 12.276 frame/ngày trước retake.
- Điều kiện bắt buộc: thư viện nhân vật tách lớp, biểu cảm/miệng/mắt, pose, nền, hiệu ứng, loop tóc/áo/đi bộ; tái sử dụng ít nhất 40–60%; QC tự động; kịch bản/shotlist sinh hàng loạt.
- Chất lượng kỳ vọng: thoại/cận tĩnh 7,5–8,5, phần thường 6,5–7,5, cao trào pi-H3 khoảng 8,3; không cam kết toàn phim 8,3.
- Yêu cầu bổ sung: tối thiểu 20 phút hành động/ngày trong 1 giờ phim. Phân bổ khả thi: 3,4 phút pi-H3 hero + 6,6 phút hành động nhanh 9 hình/giây + 10 phút hành động trung bình 4 hình/giây + 40 phút thoại/tĩnh 2 hình/giây = khoảng 10.764 frame thật/ngày. Nếu cả 20 phút hành động đều 9 hình/giây thì tổng 15.600 frame/ngày, vượt trần Kaggle+Salad khoảng 27% trước retake.
