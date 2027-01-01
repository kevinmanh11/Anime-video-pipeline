---
name: fight-scene-video
description: Làm video cảnh đấu anime từ ảnh tư thế vẽ sẵn ghép trên nền khóa cứng (phương pháp spritesheet / chuỗi tư thế, canon Muse v3 của Steven), kết hợp kỹ thuật frame-by-frame animation (key/breakdown/inbetween, biểu đồ nhịp, smear/impact frame) cho đòn đẹp và cao trào. Dùng khi người dùng yêu cầu cảnh đánh nhau, đấu kiếm, võ thuật, clip hành động, hoạt hình từng khung, hoặc dựng/sửa/chấm một clip như vậy. Gồm khai báo canon, khóa nhân vật/bối cảnh, tư thế va chạm, nhất quán tay cầm kiếm, nhịp, tương tác môi trường, tiếng, script dựng và QC 10 checkpoint. Không dùng để xem/phân tích video có sẵn (đó là skill xem-video), không dùng cho video người thật.
---

# Skill Video Cảnh Đấu (canon Muse v3)

Dựng cảnh đấu từ **tư thế vẽ sẵn ghép trên một nền khóa cứng**. Tuyệt đối không vẽ người+nền chung từng khung: nền sẽ trôi, chân bay, tỉ lệ nhảy. Linh hoạt trang phục, thời đại, bối cảnh, vũ khí hay tay không; nguyên tắc đánh dưới đây không đổi.

Script trong thư mục skill này:
- `scripts/build_fight.py` — ghép tư thế + nền khóa thành MP4 (Python 3 + Pillow + ffmpeg). Cấu hình mẫu: `examples/scene.example.json`.
- `scripts/qc_contact.py` — trích bảng ảnh theo mốc giây + thông số clip để QC.

Tài liệu kèm: `references/canon-and-prompts.md` (bảng tay + khối prompt), `references/timing-and-sound.md` (nhịp, lướt lùi/lao, tiếng), `references/frame-by-frame.md` (hoạt hình từng khung), `references/qc-10-checkpoints.md` (chấm điểm). Đọc tài liệu đúng bước đang làm; cảnh đầu tiên đọc cả bốn. Khối prompt vẽ ảnh giữ tiếng Anh vì model ảnh hiểu tốt hơn.

## 0. Khai báo canon trước khi vẽ

Ghi vào `LOG.md` của project, một khối mỗi cảnh: nhân vật + trang phục, một địa điểm duy nhất và địa lý từng phía, vũ khí hay tay không, **tay chính của mỗi người** (tay cầm kiếm/tay đấm) và chân đá chính, ai thắng, đòn kết bằng tay/chân nào, nghi thức kết (thu kiếm, hạ thủ thế, phủi áo). Mặc định: cả hai cầm kiếm **tay phải**, bao kiếm **hông trái**, tay trái trống dùng đấm. Tay cầm vũ khí không bao giờ đấm; vũ khí không bao giờ biến mất.

Giữ **bảng tay** từng nhịp (xem tài liệu kèm): phía màn hình, hướng mặt/ánh nhìn, hướng di chuyển, tay cầm vũ khí, tay đánh/đỡ/thu kiếm, điểm chân và chiều cao thân đầu/cuối nhịp. Xét tay kiếm theo **nó nằm phía nào của tranh**, lần cẳng tay về vai — ghi "tay phải" trong prompt chưa đủ khi ngực quay về máy. Lật gương đổi tay thuận: tư thế lật phải vẽ lại thân trên và tay kiếm, cấm lật ngang rồi coi như cùng tay.

## 1. Khóa nhân vật và nền trước

- Một **bảng nhân vật / ảnh khóa va chạm** trước: hai người, vũ khí chạm thật tại một điểm, phông xanh phẳng `#00b140`. Mọi sheet sau lấy ảnh này làm tham chiếu. Ảnh khóa sai tay thì vẽ lại ảnh khóa, không sinh sheet tiếp từ khóa sai.
- **Chỉ một địa điểm.** Góc máy khác là cùng nơi nhìn từ phía khác: sinh mỗi góc mới lấy nền gốc làm tham chiếu, ghi rõ địa lý phải giữ (nhà phía nào, phía trống/vực, cổng, chất liệu đất, ánh sáng). Góc mới đổi kiểu nhà/địa hình là nơi khác — loại.
- Chân trời và mái nhà **ngang**; cấm đất nghiêng kiểu dutch angle. Giữ chân chạm đất bằng bậc thang ngang từng tầng phẳng hoặc dốc nhẹ; kiểm điểm chân dự kiến nằm trên đất trong nền trước khi vẽ tư thế.
- Cổng duyệt tách riêng khi người dùng chốt: kịch bản, ảnh khóa, render. Dừng đúng cổng người dùng nêu; không render trước nhờ gật đầu cũ.

## 2. Vẽ tư thế: va chạm một ảnh, đòn đối khác nhau

- **Nhịp va chạm vẽ hai người trong cùng một ảnh** để kiếm/chân tay chạm thật tại một điểm, tia lửa đúng điểm đó. Vẽ riêng gần như không bao giờ khớp điểm chạm. Chạy/vung riêng thì sheet tách được, khóa góc.
- Hai người không bao giờ cùng một động tác: mỗi đòn có đòn đối khác (bổ chéo–hất lên, đâm–chém ngang gạt, chém ngang–nhảy bổ, hất lên–xoay, xoay–đâm, nhảy bổ–quét thấp...).
- Sheet: phông xanh phẳng `#00b140`, toàn thân, lề xanh quanh người, không cảnh/bóng/chữ, mỗi người đúng một vũ khí, chân lộ hoàn toàn (vạt trên gối khi chạy). Dán khối prompt tay bắt buộc trong `references/canon-and-prompts.md` vào **mọi** sheet có vũ khí.
- Hướng chạy đúng chiều di chuyển: mặt/ngực/tóc/vạt chỉ theo quỹ đạo. Chạy về phía máy là mặt ba phần tư, không nghiêng ngang; lật ngang sheet nghiêng không chữa được hướng — vẽ lại.
- Ít tư thế tốt, nhịp rõ, hơn nhiều tư thế nhanh không nhịp. Clip hành động dài là **nhiều nhịp/cảnh ngắn**, không kéo giãn một nhịp.
- Tool ảnh có trần số ảnh mỗi cuộc trò chuyện thì mở cuộc mới mỗi đợt và đếm số ảnh; thử lại trong cuộc đã chạm trần hỏng mọi lượt.
- QC từng sheet cỡ đầy đủ trước khi dựng (bảng ảnh có nhãn): bảng tay từng ô, mỗi người một vũ khí, hướng mặt đúng, chân đọc rõ. Một ô hỏng vẽ lại sheet đó; cấm lật cả sheet chữa tay.

## 3. Tỉ lệ và vị trí: chiều cao theo mốc, điểm neo khóa

- Chuẩn hóa theo **chiều cao mốc cơ thể** (đỉnh đầu tới đế giày hình đứng thẳng tham chiếu), tuyệt đối không cắt sát từng hình rồi cân bằng chiều cao khung cắt — tư thế kiếm/váy chiếm khung làm thân nhỏ lại, tư thế gọn làm thân to lên. Một tỉ lệ thống nhất mỗi độ sâu.
- Chiều cao chỉ đổi theo độ sâu đã lên kế hoạch. To lên lúc hành động rồi nhỏ lại là lỗi nhảy tỉ lệ.
- Khớp nối: tư thế cuối nhịp trước và đầu nhịp sau cùng điểm chân/chiều cao, trừ khi chính nhịp đó di chuyển. Đo hai phía mỗi mối nối; sửa nhảy trong bản ghép.
- Dàn cảnh phải di chuyển: tiền/hậu cảnh, hai phía, điểm đến lên kế hoạch. Đánh giữa khung suốt clip là lỗi dàn cảnh. Kiểm vị trí trên bảng ảnh có mốc thời gian.
- Bóng tiếp xúc (ellipse mờ) dưới chân mọi khung.

## 4. Nhịp: chạy vào, giao đấu, lướt lùi, kết

Số liệu ở `references/timing-and-sound.md`. Hình dạng chuẩn:

1. **Chạy vào trước** theo điểm chân khóa (tỉ lệ phối cảnh), rồi mới giao đấu. Thu hẹp khoảng cách trước khi trao đòn.
2. Mỗi đợt: giữ giơ đòn → vung nhanh có vệt kiếm → **giữ điểm chạm** (kiếm chạm thấy rõ, rung nhẹ, tia lửa đúng điểm). Tay kiếm **chậm đủ để va chạm đọc được**; điểm chạm giữ vài frame, hòa chuyển 2–3 frame (snap), cấm hòa mờ dài gây bóng ma. Cắt cứng vào điểm chạm.
3. Giữa đợt: **lướt lùi hai hướng ngược nhau** (khác độ sâu/tỉ lệ), ánh nhìn/thủ thế giữ về đối thủ, không cắt, không quay lưng; lướt lao vào theo quỹ đạo ngược lại. Đổi góc lúc lướt vào (nền hòa sang góc mới cùng địa điểm).
4. Đợt luân phiên góc một địa điểm (chéo chiều sâu, dọc trục, chính diện, chéo dưới lên, chính diện kết — tùy cảnh).
5. Kết: đòn thắng **giữ điểm trúng ~1 giây**, thua bay lùi nhanh (~0,5 giây cung parabol, vũ khí rời tay), tiếp đất nằm yên; thắng giữ đòn tới khi đối thủ yên, snap 2–3 frame sang nghi thức kết mặt về người thua, giữ khung cuối ~1,25 giây.
6. Fps khớp màn hình (60fps hằng định cho màn 60Hz; mỗi tư thế giữ số frame nguyên). Nhanh hơn là đổi nhịp, không đổi fps.

## 5. Frame-by-frame: đòn đẹp vẽ từng khung

Chi tiết đầy đủ ở `references/frame-by-frame.md`. Frame-by-frame (FBF) dùng **thêm** vào pose-swap/rig: FBF giữ đòn đẹp nhất (cao trào, va chạm, cận cảnh), pose-swap/rig gánh chạy, lướt, thoại, cảnh xa. Vẽ mọi thứ FBF thì số tranh nổ và mất sản lượng; không khung nào FBF thì đòn thiếu trọng lượng.

- Ba loại tranh: **key** (mốc kể chuyện: lấy đà sâu nhất, điểm chạm, bật lại, kết) vẽ và duyệt trước; **breakdown** quyết định đường đi/cung; **inbetween** lấp theo biểu đồ nhịp, sinh tuần tự từ tranh trước đã duyệt, không sinh độc lập từ key đầu.
- Mỗi đòn ghi **biểu đồ nhịp** trước khi vẽ inbetween: tranh nào giữ mấy frame, spacing (khoảng cách tư thế) thưa/dồn ra sao. Lấy đà ngược hướng đòn, cung cong cho kiếm/đấm/đầu/hông, phản ứng vượt điểm dừng rồi hồi, tóc/vạt/bao kiếm trễ sau thân 2–4 frame (follow-through), squash/stretch tiết chế giữ thể tích, cấm biến dạng mặt/tay kiếm.
- Nhịp vẽ chọn số **chia hết cho 60** ở đầu ra 60fps: 30 tranh/giây giữ 2 frame (va chạm cực nhanh/smear), 20 giữ 3 (trao đòn chính), 15 giữ 4 (giao đấu thường), 12 giữ 5 (lấy đà/hồi/thoại), 10 giữ 6 (giữ thế/cảnh xa). Tránh vẽ 24 rồi xuất 60 (giữ lệch 2-3 gây giật); nhịp 24 thì xuất 24/48fps.
- **Smear** một tranh kéo dài kiếm/chi hoặc đa kiếm ở tốc độ cao nhất, tranh kề vẫn sắc; smear không thay điểm chạm thật. **Impact frame** tương phản mạnh đúng 1 tranh lúc trúng đòn kết. Vệt kiếm bám cung, mờ sau 2–3 tranh, không che tay kiếm/điểm chạm.
- Mọi tranh cùng canvas/điểm neo, kiểm chồng mờ tranh kề chống viền sôi/nhấp nháy; chuyển tranh **cắt cứng**, cấm hòa mờ giữa tranh FBF. Builder: beat `frames[]` + `hold_each` mặc định chuyển cứng (mẫu `examples/fbf.example.json`).
- Đếm ngân sách tranh trước khi vẽ (giây FBF × nhịp vẽ) và báo số tranh thật + giây FBF/giây tổng. Mặc định: chạy/lướt/thoại/cảnh xa pose-swap/rig; trao đòn thường pose-swap thêm 1 breakdown + 1 smear mỗi đòn; cao trào/đòn kết/phá môi trường/cận mặt FBF đầy đủ.

## 6. Tương tác môi trường (Muse v3)

- Di chuyển **lại gần** vật phá được (tường, thùng, lan can) trước đòn phá; đấm/chân/kiếm chạm vật ở khoảng cách thật. Vật không tự vỡ khi người đứng xa.
- Đuổi bắt trước, zoom sau khi tới: zoom là crop nền hiện có quanh vật, nhân vật phóng theo, vị trí không đổi qua zoom. Không vẽ lại nền để zoom.
- Đúng frame va, đổi nền nguyên → nền vỡ **cùng khung**, nhân vật không xê dịch; mảnh/bụi theo vật lý code; hư hại **giữ tới hết clip**, không cắt về nền nguyên, không đổi góc sau vỡ trừ khi người dùng chỉ đạo.
- Chuyển động nền phụ khai báo từng lớp (mây trôi thật chậm, cỏ đung đưa tại chỗ); núi/đá/đất dưới chân đứng yên.

## 7. Dựng

`scripts/build_fight.py scene.json` (mẫu `examples/scene.example.json`): mỗi nhịp khai báo ảnh tư thế (PNG trong suốt/phông xanh), điểm chân, chiều cao thân theo mốc, frame giữ, lướt từ/đến, frame chuyển, rung, điểm tia lửa. Key xanh kèm khử viền; tỉ lệ theo chiều cao thân nguồn đã khai báo nên không trôi. Clip tên `vNN_mota` trong `clips/`, ghi bước/lỗi vào `LOG.md` trong lúc làm, phiên bản vào `VERSIONS.md`. Chỉ làm lại nhịp/đoạn hỏng; đoạn đậu giữ nguyên.

Tiếng đặt theo mốc frame bản cuối, làm lại khi đổi nhịp (mốc/âm lượng ở `references/timing-and-sound.md`): chạy/bước rất nhỏ, vung rõ, chạm kiếm nhỏ, đấm trầm mạnh, ngã + kiếm rơi nhỏ, thu kiếm xoẹt dài chậm.

## 8. QC và bàn giao — yếu nhất trước

- Trích khung khắp **toàn bộ** clip (`scripts/qc_contact.py`), ít nhất mỗi giây một khung cộng mọi va chạm/chuyển/mối nối; xem cỡ đầy đủ, phóng to mặt/tay/điểm chạm. Thu nhỏ giấu đúng lỗi quan trọng.
- Chấm 10 checkpoint (mặt, vũ khí, trang phục, hành động, nhịp, bối cảnh, hiệu ứng, lỗi lạ, khóa đầu-cuối, thông số) mỗi mục /10, **tổng = mục yếu nhất, không trung bình**. Mở đầu báo cáo bằng mục yếu nhất + mốc thời gian. Cực kỳ khách quan/khắt khe; tách số đo thật khỏi ước lượng/tuyên bố hãng.
- Kiểm năm lỗi kinh điển: cảnh nghiêng; hướng chạy sai; lùi cùng hướng/ánh nhìn quay đi; tay kiếm nhảy bên/đấm bằng tay cầm kiếm; thắng quay mặt ra khoảng trống thay vì người thua.
- Luôn báo **fps, seed (hoặc "không seed"), độ phân giải, thời gian dựng, tổng thời gian từ ra lệnh gồm sinh ảnh**.
- Gói ảnh: cân thật, mỗi gói dưới ~6 MB (WEBP 95, cùng kích thước/tên, phẳng gốc zip); chia/đổi định dạng thay vì vẽ lại. Kiểm giải nén thật + mở đầu không cache đúng dạng người dùng dùng trước khi giao.

## Luật 24 frame mỗi động tác (Steven nâng 8→12→24 tối 2026-12-31)
Mọi động tác đều cần ít nhất **24 tranh trung gian vẽ thật** (sheet 6×4 phông xanh 0,177,64, mỗi ô một vị trí trung gian thật, cùng cỡ/cùng đường đất): chạy, giảm tốc, đứng dậy, ngồi, nhảy chém, đâm, lao, ngã, lướt... Không thay bằng hòa mờ/warp biến dạng khi đã có đường vẽ sheet; warp chỉ là dự phòng và phải báo rõ. Chuyển giữa hai động tác cũng là một động tác, cần sheet nối riêng (ví dụ chạy→đứng, đứng→ngồi) để liền mạch không cắt.
