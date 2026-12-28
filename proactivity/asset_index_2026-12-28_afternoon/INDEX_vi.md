# Mục lục asset 83–98 — chiều 28/12/2026

Nối tiếp mục lục 01–82. 16 sheet sinh 13:12–13:53 ngày 28/12, gom từ các side chat riêng. File gốc giữ nguyên trong `imagine_media/`; bản sao đổi tên ở `sheets/`.

| Số | Sheet | Khổ | Điểm yếu nhất (QC lúc giao) |
|---|---|---|---|
| 83 | Mắt–mày nam 16 ô, góc 30° phải (`sheets/83_mat-may-nam-16.webp`) | 2048×1152 | Ô 16 mày mỏng/nhạt hơn các ô còn lại |
| 84 | Mắt–mày nữ 16 ô, góc 30° phải (`sheets/84_mat-may-nu-16.webp`) | 2048×1152 | Ô 4–5 mắt phình tròn quá to; ô 6≈7; ô 11 chưa rõ mày nhướng |
| 85 | Miệng nam 16 ô, góc 30° phải (`sheets/85_mieng-nam-16.webp`) | 2048×1152 | Ô 9 frown thành vòng cung; miệng há to hơn miệng khép, scale chưa khóa |
| 86 | Miệng nữ 16 ô, góc 30° phải (`sheets/86_mieng-nu-16.webp`) | 2048×1152 | Ô 3/4/7/13 to hơn hẳn; ô 7≈13; góc 30° chưa đều |
| 87 | Nắm đấm phải nam 8 góc (`sheets/87_nam-dam-nam-8-goc.webp`) | 2048×1152 | Ô 8 mất khớp ngón xa, cổ tay phình thang; ô 6≈2 |
| 88 | Nắm đấm phải nữ 8 góc (`sheets/88_nam-dam-nu-8-goc.webp`) | 2048×1152 | Ô 6≈2; ô 1/5 to bè, scale chưa khóa, tay chưa đủ thon |
| 89 | Bàn tay phải nam, lòng bàn tay, 12 dáng (`sheets/89_ban-tay-phai-nam-long.webp`) | 2048×1152 | Ô 4 đọc thành mu bàn tay; ô 11 ngón trỏ–cái chưa chạm |
| 90 | Bàn tay phải nam, mu bàn tay, 12 dáng (`sheets/90_ban-tay-phai-nam-mu.webp`) | 2048×1152 | Ô 10 và 12 lật sang lòng bàn tay; ô 6≈7 |
| 91 | Bàn tay phải nữ, lòng bàn tay, 12 dáng (`sheets/91_ban-tay-phai-nu-long.webp`) | 2048×1152 | Ô 11 ngón trỏ–cái chưa chạm; ô 1≈2; hàng cuối nhỏ hơn |
| 92 | Bàn tay phải nữ, mu bàn tay, 12 dáng (`sheets/92_ban-tay-phai-nu-mu.webp`) | 2048×1152 | Ô 10 và 12 lật sang lòng bàn tay; ô 1–3 gần trùng |
| 93 | Ấn tay nam 12 ô (2 tay) (`sheets/93_an-tay-nam-12.webp`) | 2048×1152 | Ô 4 mất ngón út móc; ô 12 chỉ 2 nắm đấm; scale ô 9/12 lệch |
| 94 | Ấn tay nam 8 ô (2 tay) (`sheets/94_an-tay-nam-8.webp`) | 2048×1152 | Ô 4 không ra đầu chó; ô 2 lật lòng bàn tay |
| 95 | Ấn tay nữ 12 ô (2 tay) (`sheets/95_an-tay-nu-12.webp`) | 2048×1152 | Ô 3 mất 2 ngón cái dựng; ô 8 chưa chồng trước–sau; hàng cuối to hơn |
| 96 | Ấn tay nữ 8 ô (2 tay) (`sheets/96_an-tay-nu-8.webp`) | 2048×1152 | Ô 4 không ra đầu chó; ô 6 ngón dựng sai ngón |
| 97 | Ninja đệ tử ~17t: 4 đầu + đầu sau + áo trước/sau (`sheets/97_ninja-de-tu-7-mon.webp`) | 1664×1376 | Búi tóc lệch bên, đầu sau thành búi thấp; sẹo chưa cắt mày; vai áo phồng như tay cụt |
| 98 | Thầy ninja ~42t: 4 đầu + đầu sau + áo trước/sau (`sheets/98_ninja-thay-7-mon.webp`) | 1664×1376 | Áo trước bị khoét lỗ tay trắng ở vai trái; cổ áo lộ lớp trong |

## Lỗi lặp hệ thống (thấy khi đặt cạnh nhau)

- **Mu bàn tay ô 10 và 12 lật sang lòng bàn tay ở cả nam (90) lẫn nữ (92)** — cùng một ô, cùng một lỗi, không phải ngẫu nhiên.
- **Ấn tay ô 4 "đầu chó" hỏng ở cả nam (94) lẫn nữ (96)**; ấn 12 ô cũng hỏng ô 3/4/8/10 ở cả hai bản (93/95).
- **Nắm đấm ô 6 trùng ô 2 ở cả nam (87) lẫn nữ (88)** — góc ba phần tư lòng–cái model không tách được.
- **Scale chưa khóa** là bệnh chung: miệng nữ, nắm đấm nữ, tay nữ hàng cuối, ấn tay hàng cuối.
- Sinh lại nguyên sheet nhiều khả năng lặp đúng các ô này; sửa từng ô yếu (cắt ô, sinh riêng) hoặc chấp nhận bỏ ô yếu khi cắt layer sẽ rẻ hơn.

## Còn thiếu để thành bộ dùng được

- Mặt: mới có mắt/mày + miệng góc 30° phải cho nam/nữ; chưa có chính diện và nghiêng trái/profile cùng hệ.
- Tay: mới tay phải; tay trái lật gương được nhưng ấn tay 2 tay thì không.
- Ninja đệ tử + thầy: mới đầu + áo thân; chưa có tay, phần dưới, giày cùng hệ.
