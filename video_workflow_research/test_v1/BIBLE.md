# Canon Bible — Anh hùng xạ điêu (test v1)

Style lock (dán nguyên văn mọi prompt):
`Detailed Chinese wuxia anime, clean cel shading with painterly backgrounds, warm daylight, no text, no speech bubbles, no watermark.`

## REF-CHAR-SHEET
`workspace/model_alternatives_research/assets/media-generation-anime-character-sheet-three-ch-0-178a39cc-3cee-445a-a2bb-054761629cda.webp`

## C01 Quách Tĩnh
Locked phrase: `Guo Jing, honest young man, long black hair in a topknot with loose strands, thick brows, brown rough Mongolian cloth robe, dark brown belt, leather wrist guards, brown boots`
Cấm: áo đen/xám/xanh dương, mặt mỹ nam mảnh, tóc ngắn.

## C02 Hoàng Dung
Locked phrase: `Huang Rong, clever young woman, very long black hair with a green ribbon and small green floral hairpin, layered green hanfu dress with pale green wide sleeves`
Cấm: áo vàng/hồng/trắng, tóc ngắn, trang phục hiện đại.

## C03 Hồng Thất Công
Locked phrase: `Hong Qigong, cheerful old beggar master, long white hair and long white beard, tattered patched beige-grey beggar robe, brown wine gourd at his waist`
Cấm: áo sạch sang trọng, râu đen, trẻ hóa.

## Luật cứng
- Mỗi reference một việc: character sheet = danh tính/trang phục; keyframe = bố cục/blocking; location = không gian.
- Đếm người trong khung trước khi duyệt. Người ngoài danh sách = reject.
- Hiệu ứng có vòng đời: xuất hiện → tác động → tan hết → không xuất hiện lại.
- Shot xa không giao danh tính; mặt phải nhận diện ở medium/close hoặc tiền cảnh.
- Steven chốt khóa mới render.
