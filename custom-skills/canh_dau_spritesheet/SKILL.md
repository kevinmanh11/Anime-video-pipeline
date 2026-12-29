# Skill Muse v3: Cảnh đấu spritesheet tương tác môi trường (Steven chốt 2026-12-29 18:03)

Kết quả chuẩn mới nhất: `~/workspace/canh_dau_kiem_chung_20261229/clips/v12_kiem_chung_skill_pho_den_long_960x540_60fps.mp4`
960×540, 60fps, 14,40 giây, có tiếng, không seed. Bản gốc sân chùa: `~/workspace/canh_dau_spritesheet_20261229/clips/v36_nhip_3_nghi_4_nghi_cuoi_slowmo_960x540_60fps.mp4`.
Một clip hoàn chỉnh từ ra lệnh tới giao: ~4,5–5,5 phút (tạo ảnh song song ~3 phút, dựng máy ~20 giây, còn lại QC).

## 0. LINH HOẠT THEO CẢNH — NGUYÊN TẮC ĐÁNH KHÔNG ĐỔI (Steven chốt 2026-12-29 16:30)
Skill này KHÔNG fix cứng kiếm/hanfu/cổ trang/địa điểm/đòn cụ thể. Mỗi cảnh tự chọn: thời đại, trang phục, bối cảnh, nhân vật, vũ khí hoặc tay không (đấm/đá/gậy...), người thắng, đòn kết, nghi thức kết (thu kiếm / hạ thủ thế / phủi áo...). Ví dụ cảnh hiện đại: áo khoác/hoodie/sneaker, sân thượng bãi xe, đấm đá tay không.
**Nguyên tắc bất biến mọi cảnh:** (1) nền một địa điểm khóa cứng, chỉ đổi góc máy, chân trời ngang, chân khớp đất theo tọa độ khóa; (2) hướng chạy đúng chiều di chuyển, mặt/ngực/tóc-vạt theo quỹ đạo; (3) hai người không làm cùng động tác, đòn đối khác nhau, va chạm vẽ chung một ô chạm thật một điểm; (4) nghỉ giữa đợt lùi hai hướng di chuyển ngược nhau, giữ hướng nhìn đối thủ, rồi lao vào lại; (5) **canon tay/chân khai báo trước mỗi cảnh và giữ xuyên suốt** — tay cầm vũ khí/tay đấm chính/chân đá chính không nhảy bên, tay đang cầm vũ khí không dùng đấm, kết cảnh đúng tay/chân đã khai báo; (6) người thắng mặt + đòn kết hướng về đối thủ, giữ điểm trúng, thua bay/ngã, thắng mới hạ thế — **chuyển tư thế kết nhanh dứt khoát snap 2–3 frame, cấm hòa mờ dài gây bóng mờ hai tư thế chồng nhau** (Steven chốt 16:50); (7) nhịp ít tư thế chất, chạm dừng rõ, âm thanh theo mốc; (8) QC từng sheet + khung clip theo các nguyên tắc trên, sai là vẽ lại sheet đó.
**Khai báo canon đầu mỗi cảnh (ghi LOG):** nhân vật/trang phục, địa điểm + địa lý từng phía, vũ khí hay tay không, tay chính mỗi người, chân đá chính nếu có, người thắng + đòn kết bằng tay/chân nào, nghi thức kết. Bảng tay+hướng mục dưới là mẫu cho kiếm tay phải; cảnh khác điền lại bảng tương đương theo canon của cảnh đó, nguyên tắc giữ nguyên.

## 1. Nguyên tắc chung
- KHÔNG vẽ người+nền từng khung (nền trôi). Vẽ nhân vật trên phông xanh chroma `#00b140`, cắt ghép vào nền khóa bằng code.
- Cảnh kiếm chạm: BẮT BUỘC vẽ hai người chung một tư thế trong cùng ô (kiếm chạm thật, tia lửa đúng điểm chạm). Chạy/vung riêng thì khóa góc là đủ.
- Hai người KHÔNG làm cùng một động tác: đòn đối chiêu khác nhau (nam bổ chéo–nữ hất lên, nam đâm–nữ chém ngang gạt, nam chém ngang–nữ nhảy bổ, nam hất lên–nữ xoay, nam xoay–nữ đâm, nam nhảy bổ–nữ quét thấp...).
- Khóa cứng kích thước nhân vật kiểu SpriteCast: chuẩn hóa theo chiều cao nhân vật cố định (đấu: cặp cao 310px ở 960×540, neo chân x=480, y=508), không co giãn theo khung cặp/kiếm.
- Ít nhưng chất: ít tư thế tốt, nhịp rõ, hơn nhiều tư thế nhanh không nhịp.

> **⚠ NĂM LỖI CẤM LẶP LẠI (Steven bắt lỗi cảnh hồ trúc v01, 2026-12-29 — kiểm từng lỗi này ở MỌI cảnh, trước khi giao):**
> 1. **CẢNH KHÔNG ĐƯỢC NGHIÊNG QUÁ MỨC.** Chân trời phải NGANG, mái nhà/công trình ngang, mặt sân không dốc nghiêng cả khung kiểu dutch angle. Chống bay chân bằng sân BẬC THANG NGANG từng tầng phẳng (bậc đá ngang, tầng sân phẳng) hoặc phố dốc vừa phải — TUYỆT ĐỐI không lấy mặt đất nghiêng ~20° làm giải pháp cho điểm chân cao. QC: nhìn mái nhà + chân trời trong nền chéo, nghiêng rõ là sinh lại, dù 4 điểm chân có nằm trên đất.
> 2. **HƯỚNG CHẠY PHẢI ĐÚNG CHIỀU DI CHUYỂN.** Nữ hậu cảnh trên-phải chạy XUỐNG-TRÁI VỀ PHÍA MÁY/ĐỐI THỦ: mặt ba phần tư nhìn về máy/dưới-trái, ngực hướng máy-trái, tóc/vạt áo bay ngược lên-phải. CẤM sheet nữ nghiêng ngang (side profile) chạy sang phải, và CẤM lật ngang sheet nghiêng để chữa hướng — lật chỉ đổi trái/phải, vẫn là chạy ngang, không thành chạy về phía máy. Sai hướng là VẼ LẠI sheet với prompt `running TOWARD THE CAMERA and toward lower-LEFT, front three-quarter, NOT side profile, NOT facing right`. Nam ngược lại: lưng ba phần tư chạy lên-phải vào sâu. QC từng sheet chạy: mặt/ngực/tóc có chỉ đúng chiều quỹ đạo tọa độ khóa không.
> 3. **NGHỈ GIỮA ĐỢT: HAI NGƯỜI LÙI VỀ HAI PHÍA KHÁC NHAU ĐỐI NGHỊCH.** Không lùi cùng hướng, không chỉ tách ngang vài chục px trên cùng một đường chân. Nam lùi xuống-trái về tiền cảnh (to dần, chân thấp dần), nữ lùi lên-phải về hậu cảnh (nhỏ dần, chân cao dần) — hai HƯỚNG DI CHUYỂN ngược nhau rõ rệt, nhưng GIỮ NGUYÊN HƯỚNG NHÌN/TƯ THẾ HƯỚNG VỀ ĐỐI THỦ khi lùi, CẤM quay hướng nhìn/người ra phía lùi (Steven chốt lại 16:25: "Vẫn giữ hướng nhìn lùi ra thôi chứ ko phải quay hướng nhìn... lật cả 2 người lại, giữ nguyên tư thế lùi ra xa"). Lao vào đi ngược đúng hai quỹ đạo, hướng nhìn vẫn về đối thủ. QC khung giữa đoạn nghỉ: hai người ở hai phía khác nhau của sân, khác cả độ sâu/kích thước.
> 4. **TAY CẦM KIẾM NHẤT QUÁN XUYÊN SUỐT.** Chạy cầm tay nào thì đấu, nghỉ, đấm/kết cầm đúng tay đó (mặc định tay phải cả hai người). Nam đấu ở trái phải lưng ba phần tư, vai phải hướng về đối thủ, kiếm chỉ ở tay phải phía phải thân, tay trái trống phía sau — cấm tay kiếm vươn qua thân đọc thành tay trái (Steven bắt sạn hồ trúc). Prompt mọi sheet đấu ghi rõ `sword ONLY in his RIGHT hand, right shoulder toward opponent, left hand empty behind`, QC tay kiếm từng sheet trước khi dựng.
> 5. **ĐẤM/THU KIẾM KHÔNG ĐƯỢC XOAY NHẦM BÊN.** Người thắng đứng phía nào thì mặt, nắm đấm và hướng thu kiếm phải quay VỀ PHÍA ĐỐI THỦ (nữ ở phải, nam ngã ở trái → đấm và mặt hướng TRÁI). Sheet tách riêng từng người rất dễ vẽ người thắng quay ra phía trống — QC ô giữ đấm + ô thu kiếm trước khi dựng, nhầm bên thì lật ngang hai ô đó (hoặc vẽ lại), kiểm lại khung cuối: người thắng nhìn về phía người nằm, không nhìn ra ngoài khung.

### Tay cầm kiếm — chi tiết bắt buộc (Steven: "Ghi chi tiết vào skill để ko sai nữa", 2026-12-29)
- **Canon tay kiếm chốt từ ảnh khóa, ghi vào LOG trước khi tạo sheet**: mặc định CẢ HAI người cầm kiếm **tay phải** ở mọi giai đoạn — chạy, giơ đòn, vung, chạm, thủ thế/lướt lùi-lướt lao, đấm, bay/ngã (kiếm rời đúng tay đó), thu kiếm (tay phải đưa kiếm vào bao bên hông trái). Không giai đoạn nào được đổi tay, kể cả khi đổi góc máy (chéo → dọc trục → chính diện xoay 90°).
- **Cách đọc tay đúng/sai trên hình 2D** (điểm hay sai nhất): người ở TRÁI đấu sang phải mà tay kiếm là tay phía người xem vươn ngang qua ngực/thân thì người xem đọc thành **tay trái** — SAI, dù prompt đã ghi right hand. Đúng là: lưng ba phần tư về phía máy, **vai phải quay về phía đối thủ**, tay phải nằm ở phía phải của thân (gần đối thủ), khuỷu/cẳng tay phải nối thẳng từ vai phải ra chuôi kiếm không cắt qua ngực; tay trái trống buông/vung phía sau lưng bên trái thân. Người ở PHẢI đấu sang trái thì ngược gương: vai phải hướng về đối thủ, tay phải phía trái của thân gần đối thủ, tay trái trống phía sau.
- **Prompt mẫu bắt buộc chép vào MỌI sheet có kiếm** (chạy/đòn/guard/đấm/kết): `CRITICAL RIGHT HAND: sword ONLY in his/her RIGHT hand, right shoulder toward the opponent, sword arm on the opponent side of the body, LEFT hand empty behind the back, NEVER left-hand sword, never sword arm crossing the chest`. Sheet chạy thêm: kiếm khóa hông phải 45° frozen (mục 5). Ảnh khóa cặp va chạm cũng phải đúng tay phải ngay từ đầu, vì mọi sheet lấy nó làm tham chiếu — ảnh khóa sai tay là sinh lại ảnh khóa, không sinh sheet tiếp.
- **QC tay kiếm từng sheet, trước khi dựng, không QC gộp qua loa**: mở montage full-size, kiểm từng ô: (1) chuôi kiếm nằm trong tay nào, lần theo cẳng tay về vai — vai đó có phải vai phải phía đối thủ không; (2) tay còn lại có trống và ở phía sau không; (3) có ô nào hai tay cùng cầm/kiếm nhảy tay giữa các ô không. Một ô sai tay = sheet đó vẽ lại riêng bằng chat mới, không lật ngang cả sheet chữa cháy (lật làm đổi phía hai người + hướng đòn), không chấp nhận "gần đúng".
- **QC clip sau dựng**: trích khung ở chạy, đòn đầu, đoạn lùi, đoạn lao, đấm, khung cuối — tay kiếm cùng một tay xuyên suốt, đoạn lùi quay người theo hướng lùi vẫn giữ kiếm tay phải, thu kiếm tay phải. Lệch tay ở bất kỳ khung nào là lỗi chặn giao, sửa sheet rồi dựng lại, ghi LOG/VERSIONS.

### Bảng tay + hướng từng động tác (Steven chốt 2026-12-29 16:27, ghi rõ từng động tác)
Canon: cả hai cầm kiếm **tay phải**; tay trái là tay đấm/cân bằng. **Cấm tuyệt đối dùng tay phải vừa cầm kiếm vừa đấm** (sạn hồ trúc: nữ kiếm tay phải lại đấm tay phải, kiếm biến mất/nhảy tay).
| Giai đoạn | Nam (trái, đấu sang phải) | Nữ (phải, đấu sang trái) | Hướng nhìn / di chuyển |
|---|---|---|---|
| Chạy vào | Kiếm tay phải khóa sát hông phải 45° chĩa xuống-sau, tay trái vung chạy | Kiếm tay phải khóa sát hông phải 45° chĩa xuống-sau, tay trái vung chạy | Nam lưng 3/4 chạy lên-phải vào sâu; nữ mặt 3/4 chạy xuống-trái về máy |
| Giơ đòn / vung / chạm / thu đòn | Kiếm tay phải, vai phải về phía nữ, tay trái trống phía sau cân bằng | Kiếm tay phải, vai phải về phía nam, tay trái trống phía sau cân bằng | Mặt nhìn đối thủ, kiếm chạm một điểm giữa hai người |
| Thủ thế nghỉ | Kiếm tay phải hướng về nữ, tay trái trống sau lưng | Kiếm tay phải hướng về nam, tay trái trống sau lưng | Mặt nhìn đối thủ |
| Lùi ra | Kiếm tay phải giữ hướng về nữ, tay trái trống | Kiếm tay phải giữ hướng về nam, tay trái trống | **Giữ hướng nhìn đối thủ**, nam lùi xuống-trái tiền cảnh, nữ lùi lên-phải hậu cảnh |
| Lao vào | Kiếm tay phải hướng về nữ | Kiếm tay phải hướng về nam | Mặt nhìn đối thủ, đi ngược quỹ đạo lùi vào nhau |
| Đấm cao trào (người thắng) | Nếu nam thắng: đấm tay TRÁI sang phải vào nữ, kiếm vẫn tay phải hạ thấp phía sau | Nữ thắng: đấm tay TRÁI sang trái vào ngực nam, **kiếm vẫn nguyên tay phải hạ thấp phía phải thân, không biến mất** | Mặt + nắm đấm trái hướng về đối thủ, giữ điểm đấm 1 giây |
| Bị đấm / bay / ngã (người thua) | Kiếm rời tay phải khi bay, rơi cạnh người nằm | Kiếm rời tay phải khi bay, rơi cạnh người nằm | Bay ra xa phía sau lưng mình, nằm im |
| Thu kiếm kết | **Tay PHẢI cầm chuôi đưa lưỡi vào bao ở hông TRÁI**, tay trái giữ miệng bao/buông, cấm thu bằng tay trái, cấm bao hông phải | **Tay PHẢI cầm chuôi đưa lưỡi vào bao ở hông TRÁI**, tay trái giữ miệng bao/buông, cấm thu bằng tay trái, cấm bao hông phải | Mặt nhìn về phía đối thủ nằm, không nhìn ra ngoài khung |
Bao kiếm canon ở **hông trái** cả hai người suốt cảnh (chạy/đấu thấy bao hông trái nếu vẽ bao). Prompt thu kiếm bắt buộc: `sheathing sword with RIGHT hand into scabbard at LEFT hip, left hand holding scabbard mouth, never sheathe with left hand`. QC ô thu kiếm: lần tay cầm chuôi về vai phải + bao nằm hông trái, sai một trong hai là vẽ lại (Steven bắt sạn thu kiếm sai tay 16:28).
Prompt sheet đấm bắt buộc: `she punches with her LEFT fist, sword stays in her RIGHT hand lowered at her right side, never punch with the sword hand, sword never disappears`. QC ô đấm: thấy đồng thời nắm đấm trái chạm ngực đối thủ VÀ kiếm trong tay phải; thiếu một trong hai là vẽ lại.

## 2. NỀN KHÓA CỨNG — một địa điểm, chỉ đổi góc máy (luật cứng nhất)
- Toàn cảnh chỉ có MỘT địa điểm duy nhất. Các góc máy là cùng nơi đó nhìn từ hướng khác nhau, TUYỆT ĐỐI không sinh nền độc lập cho từng góc — sinh độc lập sẽ thành hai nơi khác nhau.
- Quy trình khóa nền:
  1. Sinh nền góc chạy chéo trước (nền gốc của địa điểm).
  2. Mọi nền góc khác BẮT BUỘC sinh lấy nền gốc làm ảnh tham chiếu (`images=[nền gốc]`), prompt ghi rõ: cùng kiến trúc, cùng đèn/ánh sáng/trời, cùng chất liệu mặt đất.
  3. Địa lý phải khớp từng phía và ghi rõ trong prompt, không chỉ ghi "cùng địa điểm": nhà bên nào, vực/trống bên nào, cổng/công trình ở đâu. Ví dụ phố dốc: nhà CHỈ bên trái, vực lan can bên phải.
- Ba góc máy chuẩn của một cảnh:
  - **Góc chạy chéo chiều sâu** (mục 3): máy thấp gần, trục phố/sân lùi chéo lên-phải.
  - **Góc đấu đợt 1 — dọc trục**: nhìn dọc trục phố/sân, nhà một bên, vực/trống bên kia, cổng/công trình giữa phía xa.
  - **Góc đấu từ đợt 2 — chính diện xoay 90°**: máy xoay 90 độ so với trục phố, nhìn thẳng vào mặt tiền công trình (nhà/đình) làm phông ngang khung, sân phẳng nửa dưới, phía vực/trống ở sau lưng máy. Không phải nhìn dọc trục.
- Chuyển góc giữa đợt 1 và đợt 2 diễn ra trong đoạn lướt lùi–lướt lao (mục 6): lướt lùi giữ góc dọc trục, lướt lao vào hòa nền xoay sang chính diện.

## 3. GÓC CHẠY KHÓA CỨNG — chống bay lên không trung (luật cứng)
- Máy thấp, gần, chéo chiều sâu. Nam tiền cảnh dưới-trái, to, quay lưng ba phần tư, chạy chéo lên-phải vào sâu, nhỏ dần. Nữ hậu cảnh trên-phải, nhỏ, mặt ba phần tư, chạy chéo xuống-trái về phía máy, to dần. Không chính diện, không nghiêng ngang sân khấu. Xa thu nhỏ, gần phóng to (phối cảnh thật).
- Tọa độ chân + chiều cao Steven đặt tay trên ảnh nền 1152×640, GIỮ NGUYÊN mọi nhân vật/mọi cảnh, không tự đổi:
  - Nữ 1: (786, 292, cao 92) → Nữ 2: (713, 358, cao 126)
  - Nam 3: (461, 584, cao 274) → Nam 4: (631, 423, cao 144)
  - Quy đổi sang 960×540: x×0,8333, y và chiều cao ×0,84375.
- **Chống bay**: giữ tọa độ khóa thì nền chéo BẮT BUỘC có mặt đất đi qua đúng 4 điểm chân trên. Prompt nền phải đưa mặt đất qua đúng 4 điểm chân NHƯNG chân trời vẫn ngang, cảnh không nghiêng quá mức: ưu tiên sân bậc thang ngang từng tầng phẳng leo về phía sau-phải (mép tầng trên ở khoảng 38–46% chiều cao khung phía phải, nữ chạy xuống bậc đá), hoặc phố dốc vừa phải mái nhà vẫn ngang. CẤM mặt đất dốc nghiêng cả khung/dutch angle. Nền phẳng thông thường làm nhân vật hậu cảnh bay trên mái nhà/vực.
- **QC nền trước khi tạo sheet**: chấm 4 điểm chân lên ảnh nền, cả 4 điểm phải nằm trên mặt đất/bậc đá VÀ chân trời + mái nhà phải ngang, cảnh không nghiêng quá mức. Điểm lơ lửng thì sinh lại nền bậc thang cao hơn; cảnh nghiêng thì sinh lại nền ngang hơn — không sửa tọa độ, không chấp nhận nghiêng để đổi lấy điểm chân đúng.
- Bóng tiếp xúc ellipse mờ vẽ bằng code dưới chân mọi khung.

## 4. Tạo ảnh song song
- Trần cứng: tối đa 4 ảnh/lượt/chat. Tách nhiều chat mới chạy đồng thời, mỗi chat 2 sheet là nhịp tốt (9 chat × 2 sheet = 18 sheet xong ~3 phút). Chat đã tạo đủ 4 ảnh bị chặn trần: mỗi đợt cần chat MỚI.
- Số đo: 4 ảnh song song 1 chat 11,34–12,84s; 10 chat×4 = 40 ảnh trong 32,08s từ phát lệnh (0,80s/ảnh). Quota bền nhiều đợt chưa chứng minh.
- Trước tiên tạo 1 **ảnh khóa cặp va chạm** phông xanh (hai người kiếm chạm một điểm) làm tham chiếu trang phục/mặt; mọi sheet sau đều kèm ảnh này trong `images`.
- Mỗi sheet: 1152×640, lưới 2×2 = 4 khung, đọc trái→phải hàng trên rồi hàng dưới, phông xanh thuần, không cảnh/bóng/chữ, toàn thân, lề xanh quanh người, mỗi người đúng 1 kiếm.
- Bộ sheet một cảnh (19 sheet): chạy nam 3 + nữ 3, 9 đòn đối chiêu, thủ thế 1, đấm 1, tách riêng đoạn cuối 1 (mục 7), nền 3 góc. Sheet ngã/thu kiếm cặp cũ không cần nữa khi đã có sheet tách riêng.
- Sheet xong: QC montage có nhãn, xem full-size, nhận diện theo nội dung thật, loại sheet lỗi (2 kiếm, sai góc, kiếm chạy dao động) vẽ lại riêng bằng chat mới.

## 5. Động tác chạy
- **Hướng chạy (cấm sai)**: nam lưng ba phần tư chạy lên-phải vào sâu, nhỏ dần; nữ mặt ba phần tư chạy xuống-trái về phía máy/đối thủ, to dần, tóc/vạt bay ngược lên-phải. Prompt nữ bắt buộc `running TOWARD THE CAMERA and toward lower-LEFT, front three-quarter view, face visible, NOT side profile, NOT facing right`. Sheet nữ nghiêng ngang/sang phải là vẽ lại, cấm lật ngang chữa cháy.
- Chu kỳ chân theo bộ motion của Steven `Jog_Fwd_Loop` (UAL CC0, `~/workspace/user/files/mocap.zip`), 10 pha: chạm gót → hạ trọng tâm → qua người/gối nâng cao → bay → THU CHÂN dưới hông → lặp chân đối diện. 12 tư thế/người (3 sheet × 4), đổi tư thế mỗi 5 frame gốc, vị trí nội suy smoothstep theo tọa độ khóa.
- Kiếm khóa cứng: prompt dùng cụm `FROZEN in the exact same position copied panel to panel like a stamped layer`, tay phải cầm kiếm sát hông, lưỡi chĩa xuống-sau đúng 45°, không vung; chỉ chân, tay trái, tóc, vạt áo chuyển động.
- Chân lộ hoàn toàn: prompt ghi `hem flying up above the knees, both legs fully visible from thigh to shoe, knees and shoes never covered by cloth`.
- Tốc độ chạy 1,5x. **Cắt hẳn 1 giây cuối cảnh chạy** (bỏ giữ khung chờ), **hòa chuyển nhanh 2 frame** sang đòn đầu tiên, không cắt cứng, không chờ.

## 6. Nhịp đánh nhau (công thức chốt)
Mỗi đòn 3 khung dùng thật (bỏ khung bật ra/thế thủ thừa giữa đòn):
1. Giơ/lấy đà: 6 frame gốc
2. Vung mạnh có đường kiếm (nam vệt xanh-trắng, nữ vệt hồng-trắng): 3 frame gốc
3. Chạm nhau tia lửa: DỪNG 54 frame gốc (chỉ dừng lúc chạm), rung nhẹ đầu chạm
Chạm xong chuyển thẳng sang đòn tiếp theo. Crossfade 3 frame gốc giữa tư thế, cắt cứng vào điểm chạm.
Tốc độ đấu x4,5 bản gốc (chạm còn ~12 frame thật). Nhanh x6 là quá nhanh.

Chia nhịp toàn cảnh:
1. Cảnh chạy 1,5x, cắt 1s cuối, chuyển 2 frame vào đấu
2. **Đợt 1: 3 động tác** ở góc dọc trục
3. **Lướt lùi 1 giây + lướt lao vào 1 giây** (thay nghỉ thủ thế tĩnh): hai người lướt trượt kiểu khinh công tách xa gấp đôi rồi lao vào, KHÔNG nhún bước, KHÔNG cắt cảnh hai đầu — hòa mờ ~10 frame từ tư thế chạm sang lướt lùi và từ lướt vào sang đòn sau. Trong lúc lao vào, nền hòa xoay từ góc dọc trục sang chính diện mặt tiền.
4. **Đợt 2: 4 động tác** ở góc chính diện mặt tiền
5. Lướt lùi 1s + lướt lao vào 1s (giữ góc chính diện)
6. **Đợt cuối: 2 động tác đối** + cao trào đấm (mục 7)
Tổng 11 động tác: 9 đòn đối chiêu + đấm thắng + ngã/thu kiếm.
Cách làm lướt: tách ô thủ thế thành 2 lớp nam/nữ theo thành phần liên thông rồi GÁN ĐÚNG NGƯỜI THEO MÀU ÁO/ĐẶC ĐIỂM (cấm gán theo trái/phải: kiếm chéo nhau làm tâm thành phần lệch sang phía đối thủ, nam/nữ hoán phía trong đoạn lướt — lỗi hồ trúc v04), trượt smoothstep; cả đoạn lùi và lao dùng lớp gốc mặt hướng đối thủ, KHÔNG lật ngang lớp nào; chỉ quỹ đạo di chuyển ngược nhau. **Hai người lùi về hai phía khác nhau đối nghịch** (cấm lùi cùng hướng/cùng đường chân): nam xuống-trái tiền cảnh tâm ~385→205, chân 508→524, cao 305→332px; nữ lên-phải hậu cảnh tâm ~575→755, chân 508→476, cao 305→270px ở 960×540; lao vào đi ngược đúng hai quỹ đạo.

## 7. Cao trào kết (chốt cứng)
Cần 1 sheet tách riêng từng người, 4 ô: người thắng giữ tư thế đấm / người thua bay ngửa kiếm rời tay / người thua nằm im / người thắng thu kiếm. **Hướng người thắng (cấm xoay nhầm bên)**: mặt + nắm đấm + thu kiếm quay về phía đối thủ (thường nữ ở phải đấm hướng trái, nam bay/ngã phía trái); ô nào quay ra phía trống thì lật ngang ô đó trước khi dựng và QC khung cuối.
1. Đấm trúng ngực: **GIỮ nguyên điểm đấm 1 giây** (60 frame), rung nhẹ 3 frame đầu.
2. Người thua **BAY XA nhanh trong 0,5 giây** (30 frame, cung parabol, kiếm rời tay), người thắng đóng băng nguyên tư thế đấm.
3. Tiếp đất nảy nhẹ rồi **nằm im**; người thắng vẫn giữ tư thế đấm, chờ đối thủ nằm yên hẳn (~0,75 giây).
4. Người thắng mới **chậm rãi đổi tư thế thu kiếm** (~1,5 giây hòa mờ), giữ cảnh cuối ~1,25 giây.

## 8. Âm thanh
- Tiếng chạy: lá xào xạc + bước chân rất nhẹ, ÂM LƯỢNG NHỎ.
- Tiếng vung kiếm: rõ, mỗi đòn hai lớp vung nam/nữ lệch nhau một nhịp nhỏ.
- Tiếng chạm kiếm: NHỎ thôi. Lướt lùi: bước nhỏ; lướt lao: tiếng vung.
- Đấm trúng: trầm mạnh. Bay: vung gió. Ngã: trầm + kiếm rơi leng keng nhỏ. Thu kiếm: xoẹt dài chậm + cách vào bao.
- Âm thanh đặt theo mốc frame thật của bản cuối, chỉnh lại mỗi khi đổi tốc độ/nhịp/cắt cảnh.

## 9. Dựng và bàn giao
- Cắt phông xanh: key màu + despill; ô cặp giữ thành phần liên thông đủ lớn (≥800px, hoặc ≥150px không chạm biên ô) để giữ tia lửa/đường kiếm mà bỏ mảnh ô bên; ô đơn lấy thành phần lớn nhất.
- Lấy file sheet/nền mới nhất theo thời gian sửa (mtime), không theo tên file.
- Xuất MP4 960×540 60fps + GIF 480×270 15fps. Ghi LOG.md trong lúc làm, clip `vNN_mota` trong `clips/`, ghi VERSIONS.md.
- LUÔN báo fps, seed (ảnh Muse không seed), độ phân giải, thời gian dựng và tổng thời gian từ ra lệnh.
- Tự QC full-size trước khi giao, kiểm riêng 5 lỗi cấm ở đầu skill: cảnh có nghiêng quá mức không (chân trời/mái ngang chưa), hướng chạy nữ có về phía máy/đối thủ không, đoạn nghỉ hai người có lùi hai phía đối nghịch khác độ sâu không, đấm/thu kiếm có quay đúng phía đối thủ không; rồi mới tới 4 điểm chân trên đất, kiếm chạm thật, hai nền cùng địa điểm, địa lý từng phía, vị trí nhảy, kích thước khóa. Chấm 10 checkpoint (mặt, vũ khí, trang phục, hành động, nhịp, bối cảnh, hiệu ứng, lỗi lạ, khóa đầu-cuối, thông số), tổng lấy mục yếu nhất.

## Nâng cấp 5 cảnh giao đấu + góc chéo (Steven chốt 2026-12-29 16:53)
Cấu trúc chuẩn mới: **5 cảnh/đợt giao đấu** thay 3, xen kẽ góc máy, giữa mỗi đợt lùi hai hướng ngược giữ hướng nhìn rồi lao vào, nền hòa xoay theo góc đợt sau:
1. **Chéo nhìn ngang** (nền chéo, máy ngang tầm người): nam tiền cảnh dưới-trái lưng 3/4 to, nữ hậu cảnh trên-phải mặt 3/4 nhỏ, trục đấu chéo sâu, 3 đòn.
2. **Dọc trục** (nền dọc): 3 đòn.
3. **Chính diện** (nền chính diện xoay 90°): 4 đòn.
4. **Chéo từ dưới lên** (máy thấp sát đất nhìn lên, nhân vật cao sừng sững, nhiều trời phía sau, tiền cảnh chân to gần máy): 3 đòn khác đợt 1. Hai cảnh chéo phải khác loại máy: một ngang, một dưới lên (Steven chốt 16:54).
5. **Chính diện kết**: 2 đòn + đòn kết, snap tư thế cuối.
Sheet góc chéo vẽ nguyên bố cục trong ô: người tiền cảnh to ở dưới-trái, hậu cảnh nhỏ trên-phải, điểm chạm giữa khung, chân tiền cảnh thấp gần đáy, chân hậu cảnh cao hơn; dựng giữ nguyên tỉ lệ/vị trí tương đối trong ô, không chuẩn hóa hai người bằng nhau. Nguyên tắc đánh/tay chân/lùi-lao/QC giữ nguyên mọi góc.

## Bản chốt kiểm chứng 2026-12-29 17:11
Steven chốt bản hiện đại đấm đá 5 cảnh giao đấu (chéo ngang, dọc trục, chính diện, chéo dưới lên, chính diện kết), snap chuyển tư thế không bóng mờ, tư thế cuối snap 3 frame. File mẫu: `canh_dau_hien_dai_20261229/clips/v05_dau_hien_dai_960x540_60fps.mp4` (960×540, 60fps, 1168 frame, 19,47s, không seed, dựng 28,1s). Đây là chuẩn áp dụng cho cảnh sau, đổi canon nhân vật/bối cảnh/vũ khí theo mục 0.

## Muse v3 — tương tác môi trường (Steven chốt tên 2026-12-29 18:03, nâng cấp từ Muse v2 17:13)
Nâng cấp đặt tên **Muse v3**. Không chỉ đánh nhau: nhân vật tương tác môi trường xung quanh, vị trí đấu cạnh vật thể phá được (tường/góc tường, thùng, lan can...). Giữa cảnh một đòn trượt/trúng vật thể gây phá hủy thật: hiệu ứng vỡ mảnh bay + bụi mù + rung khung tại điểm va, và **trạng thái hư hại giữ nguyên tới hết clip** — mọi nền góc sau đó dùng bản đã vỡ cùng địa điểm, không tự lành. Cách làm: sinh nền nguyên + nền vỡ cùng góc (nền vỡ lấy nền nguyên tham chiếu, chỉ đổi vùng hư hại), khoảnh khắc va chạm cắt nền nguyên→vỡ đúng frame chạm, mảnh vỡ/bụi vẽ code theo vật lý rơi, QC khung trước/sau va và khung cuối còn vết vỡ.
- **Vị trí phá môi trường (Steven sửa 17:19):** nhân vật phải di chuyển lại gần vật thể trước đòn phá, nắm đấm/chân chạm vật thể ở khoảng cách thật, cấm đứng xa mà vật tự vỡ. Sau phá hủy **giữ nguyên nền đã vỡ đánh tiếp tại chỗ, không chuyển cảnh/góc nữa** tới hết clip.
- **Zoom vào vật thể (Steven sửa 17:21):** giữa lúc đánh, hai người chạy về sát tường/vật thể, máy **zoom/crop nền hiện có quanh vật thể làm nền mới (không vẽ lại)**, nhân vật phóng theo zoom, rồi mới đấm phá. Sau phá giữ nền zoom đã vỡ đánh tiếp.
- **Dàn cảnh tới vật thể (Steven sửa 17:25):** không zoom đơn thuần — người bị dồn quay đầu chạy vào gần tường, đối thủ đuổi theo, người chạy quay lại đánh tiếp tại tường, đòn trượt mới phá tường. Zoom đi theo hành động đuổi bắt.
- **Thứ tự zoom (Steven sửa 17:28):** cảnh đuổi bắt chưa zoom; chạy xong tới tường rồi mới zoom. Vị trí đuổi bắt để Steven xác định bằng tool kéo đặt khi anh yêu cầu.
- **Zoom trước phá (Steven sửa 17:54):** chạy xong tới tường là zoom nền ngay; cảnh đấm vỡ tường và toàn bộ chiến đấu sau đó đều lấy nền zoom đó, không đợi cảnh cuối mới zoom.
- **Chuyển nền vỡ giữ vị trí (Steven chốt 17:55):** đấm vỡ tường chỉ đổi nền nguyên→vỡ cùng khung zoom, vị trí/tỉ lệ hai người không đổi.

- **Tool gộp zoom + vị trí (Steven chốt 17:58):** một tool hai tab — tab trước đấm vỡ (nền nguyên, hai người thủ thế) và tab cảnh cuối (nền vỡ, người thắng đứng/người thua nằm) — dùng chung slider Zoom background + Pan ngang/dọc để khung zoom hai cảnh giống hệt nhau; vị trí từng tab kéo riêng, xuất một JSON gồm zoom chung + truoc_dam + canh_cuoi. Steven gửi JSON là áp đúng số, không tự đổi.
- **Bản kiểm chứng Muse v3:** `canh_dau_muse_v2_tuong_vo_20261229/clips/v09_muse_v2_tuong_vo_960x540_60fps.mp4` (960×540, 60fps, 1359 frame, 22,65s, có tiếng, không seed, dựng 34,7s). Tọa độ chốt: zoom 238 pan 81/45; trước đấm nữ 811,564 h374, nam 468,586 h385; cảnh cuối nữ đứng 861,570 h447, nam nằm 468,599 h116. Steven nói "Ok rồi tạo skill đi. Đặt tên là muse v3" 18:03.
- **Tool kéo vị trí:** phải giữ offset điểm bám chuột (grab offset) khi kéo, cấm gán tâm phần tử theo con trỏ làm nhảy vị trí; zoom chỉ bằng slider.
- **Khóa kích thước theo chiều cao:** mọi sheet cùng nhân vật chuẩn hóa theo chiều cao cố định, cấm chuẩn hóa theo chiều rộng khi tỉ lệ ô khác nhau (bắn cung to, hạ cung nhỏ lại).

## Nâng cấp xạ điêu (Steven chốt 2026-12-29 18:33)
- Cưỡi ngựa đuổi nhau góc chéo ngược xa trái lại gần; nhân vật khóa bằng sheet tham chiếu mọi sheet sau, cấm sai nhân vật.
- Ngựa phi tới **dừng hẳn đứng yên mới bắn cung**, bắn xong đứng nhìn; bụi mù mạnh sau vó lúc phi, tan khi dừng.
- Chỉ 1 chim trúng rơi nhanh 0,7s, con kia bay thoát.
- Tool vị trí: mọi phần tử có đầu + cuối (ngựa đầu/bắn, chim đầu/cuối lúc bắn, chim rơi); kéo giữ offset điểm bám, zoom slider.
- Khóa kích thước theo chiều cao cố định, cấm theo chiều rộng.
- Nền sống: mây trôi thật chậm, núi/đá/lều đứng yên; chỉ cỏ xanh đung đưa, đá dưới chân không di chuyển.
- Báo tổng thời gian cộng sinh ảnh.
