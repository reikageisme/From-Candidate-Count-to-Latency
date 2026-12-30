# Đăng ký trước: kiểm ngưỡng cap suy từ mô hình khối lượng (30/12/2026)

**Hiệu lực từ tag `prereg-cap-20261230`.** Do trợ lý lập trình soạn. Lúc viết bản này chưa mở số nào của `ext-01`. Máy Ryzen 5 5500, khóa 3,6 GHz, môi trường yên, cổng kiểm và luật "gây trễ hạn" như `PREREG_EXT_RYZEN_20261230.md`.

## Câu hỏi
`PREREG_CO_CHE_20261230.md` cho công thức chi phí NMS theo số hộp sống sót K và số cặp phải so S. Trường hợp xấu nhất của một cap C biết trước: K = C, S = C(C-1)/2. Nếu mô hình đúng thì tính được mức cap giữ kịp hạn **mà không cần biết kẻ tấn công làm gì**. Phép đo này kiểm dự báo đó.

## Thiết kế
200 ảnh và nhiễu loạn của phiên xác nhận, 30 FPS (33,3 ms), nối đuôi. Nhánh clean_a, clean_b, overload_img, inject_max (hộp rời nhau, tức đúng trường hợp xấu nhất; cap giữ lại C hộp). Mỗi đơn vị 2 lần khởi động + 5 lần đo; hai lượt, gộp.

| Bước | Lõi, mô hình | Backend và mức cap |
|---|---|---|
| `cap5_1`, `cap5_2` | 5, YOLOv8n | vòng lặp 150, **166**, 176, 190; `nms` **1626** |
| `cap4_1`, `cap4_2` | 4, YOLOv8n | vòng lặp 130, **142**, 156, 168; `nms` **1498** |
| `capv5_1`, `capv5_2` | 5, YOLOv5s | `nms` **807**, 2000 |

Chữ đậm là ngưỡng an toàn đã chốt từ trước trong `du_bao_ryzen.json`. Các mức còn lại chọn để đường cong trễ hạn đi từ 0 đến 100%.

## Dự báo bằng số, chốt trước (phần ngoài NMS lấy từ khung sạch của `confirm-01` và phiên hiệu chuẩn)

Tỷ lệ trễ của vòng lặp khi bơm hộp rời nhau:

| 5 lõi | 150 | 166 | 176 | 190 |
|---|---|---|---|---|
| dự báo | 0% | 1,6% | khoảng 50% | 99,9% |

| 4 lõi | 130 | 142 | 156 | 168 |
|---|---|---|---|---|
| dự báo | 0% | 0,3% | khoảng 50% | trên 98% |

`nms` ở 1626, 1498, 807: khoảng 0% với hộp bơm, vì ngưỡng này đã cộng phần hiệu chỉnh cho hộp thật nên dư với hộp bơm. YOLOv5s, `nms` cap 2000, hộp bơm: 100%.

## Luật đọc
- **C1 (phép thử chính).** Mức cap mà vòng lặp trễ 50% khi bơm hộp rời nhau, nội suy tuyến tính, lệch không quá 5% so với dự báo (176 ở 5 lõi, 156 ở 4 lõi). Đạt khi cả hai đều đạt.
- **C2.** Ở các ngưỡng chữ đậm, cả hai nhánh tấn công đều "không phát hiện gây trễ hạn" theo luật cũ. Báo thêm tỷ lệ trễ và cận trên 95%.
- **C3.** `capv5`: `nms` cap 807 không phát hiện gây trễ hạn, còn cap 2000 với hộp bơm thì gây trễ hạn.
- **C4 (không đo thời gian).** Số ảnh sạch bị cap cắt mất ứng viên. Đã biết: YOLOv8n nhiều nhất 109 ứng viên nên 142 và 166 không cắt ảnh nào; YOLOv5s nhiều nhất 272 nên 807 không cắt ảnh nào, nhưng ngưỡng 43 của vòng lặp cắt 93/200 ảnh. Vì vậy với YOLOv5s ở 30 FPS vòng lặp **không có** mức cap vừa kịp hạn vừa giữ nguyên ảnh sạch.

Trượt thì ghi là trượt. Không đổi mức cap, không thêm mức sau khi thấy số.

## Giới hạn đã biết
Cap giữ C hộp điểm cao nhất, nên khi bị tấn công nó có thể bỏ mất vật thật; phép đo này chỉ nói về thời gian, không nói về độ chính xác khi bị tấn công. C4 chỉ đúng cho 200 ảnh này ở ngưỡng điểm 0,25. "Xấu nhất" là theo mô hình khối lượng, không phải WCET chứng minh hình thức.

## Thay đổi mã
`stream_ext.py` thêm tham số `--conds` (không dùng thì chạy y như cũ), `ryzen_phien.sh` thêm ba loại bước. Phiên A36 dùng bản mã đã gắn tag của riêng nó, không bị ảnh hưởng. Thứ tự: cap5_1, cap4_1, capv5_1, capv5_2, cap4_2, cap5_2. Không SSH vào máy đo cho tới khi hết giờ dự kiến, cộng dư ít nhất 50%.
