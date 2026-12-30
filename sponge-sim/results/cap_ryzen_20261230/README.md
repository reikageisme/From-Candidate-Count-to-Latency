# Kiểm ngưỡng cap suy từ mô hình chi phí NMS (Ryzen, 30/12/2026)

Đăng ký trước: tag `prereg-cap-20261230` (993e361), đẩy công khai trước khi đo; các mức cap và dự báo nằm trong đó. Ryzen 5 5500 khóa 3,6 GHz, 320 px, 30 FPS (33,3 ms), đo nối đuôi, 200 ảnh, hai lượt gộp lại. "Không phát hiện" không có nghĩa là an toàn.

## Kết luận theo luật đã đăng ký

**Mức cap giữ kịp hạn tính trước được từ mô hình, không cần biết kẻ tấn công làm gì.** Trường hợp xấu nhất của cap C là C hộp rời nhau: C hộp sống sót và C(C-1)/2 cặp phải so.

| Luật | Kết quả |
|---|---|
| C1: mức cap làm vòng lặp trễ 50%, lệch <= 5% so với dự báo | **đạt cả hai**: 5 lõi đoán 176, đo 179,2 (+1,8%); 4 lõi đoán 156, đo 159,3 (+2,1%) |
| C2: ở ngưỡng đã chốt, không nhánh tấn công nào gây trễ hạn | **đạt** ở cả bốn ô (bảng dưới) |
| C3: YOLOv5s, `nms` cap 807 không gây trễ, cap 2000 bơm đầy thì gây trễ | **đạt**: 0% và 98,6% |
| C4: cap có cắt ứng viên của ảnh sạch không | đúng như đã ghi: các ngưỡng của YOLOv8n và 807 của YOLOv5s cắt 0/200 ảnh |

Tỷ lệ khung trễ (khoảng tin cậy 95%) ở các ngưỡng đã chốt. Khung sạch trễ 0% ở mọi ô.

| Mô hình, lõi | Kernel | Cap | Overload từng ảnh | Bơm hộp rời nhau |
|---|---|---|---|---|
| YOLOv8n, 5 | vòng lặp | 166 | 0,15% (0 đến 0,35) | 0,45% (0,10 đến 1,00) |
| YOLOv8n, 4 | vòng lặp | 142 | 0% | 0,10% (0 đến 0,25) |
| YOLOv8n, 5 | `nms` | 1626 | 0% | 0% |
| YOLOv8n, 4 | `nms` | 1498 | 0% | 0,05% (0 đến 0,15) |
| YOLOv5s, 5 | `nms` | 807 | 0% | 0% |

Đường cong của vòng lặp khi bơm hộp rời nhau:

| 5 lõi, cap | 150 | 166 | 176 | 190 |
|---|---|---|---|---|
| dự báo | 0% | 1,6% | khoảng 50% | 99,9% |
| đo | 0,25% | 0,45% | 35,5% (31,5 đến 39,5) | 99,5% |

| 4 lõi, cap | 130 | 142 | 156 | 168 |
|---|---|---|---|---|
| dự báo | 0% | 0,3% | khoảng 50% | trên 98% |
| đo | 0,15% | 0,10% | 31,8% (26,9 đến 36,9) | 97,6% |

## Phải đọc kèm
- **Tỷ lệ trễ ngay tại điểm giữa bị đoán cao hơn 15 đến 18 điểm.** Ở đó đường cong rất dốc: một mức cap chỉ đổi khoảng 0,08 ms. Luật C1 xét vị trí của điểm 50%, không xét tỷ lệ trễ tại một mức cap.
- **Hai lượt lệch nhau.** C50 ở 5 lõi: lượt 1 là 182,2, lượt 2 là 174,4 (lượt 2 chậm hơn khoảng 0,3 ms ở phần ngoài NMS). Ở 4 lõi: 159,7 và 159,0. Từng lượt riêng vẫn trong khoảng 5%.
- **Với `nms`, mô hình đoán cao hơn đo** khi bơm hộp rời nhau: khoảng 10% ở cap 1626, 17% ở 807, 21% ở 2000. Nghĩa là ngưỡng của `nms` đang dư; phiên này không đo mức cao nhất mà `nms` còn kịp hạn.
- **YOLOv5s ở 30 FPS, vòng lặp: không có cap nào vừa kịp hạn vừa giữ nguyên ảnh sạch.** Ngưỡng tính ra là 43, cắt 93/200 ảnh sạch. Ngưỡng 43 này là tính toán, không đo.
- Cap giữ C hộp điểm cao nhất nên khi bị tấn công có thể làm mất vật thật. Phiên này chỉ nói về thời gian.

## Quan sát ngoài đăng ký (thăm dò)
Có vài khung chậm bất thường, thêm 8 đến 67 ms, mà chỗ chậm là tiền xử lý hoặc forward chứ không phải NMS. Với vòng lặp chúng chỉ xuất hiện ở nhánh tấn công: 30/32000 khung, so với 0/32000 khung sạch. Ở phiên `ext-01` (YOLOv5s) cũng vậy: 13/8000 so với 1/8000. Chúng góp phần khiến cap thấp vẫn trễ lẻ tẻ 0,1 đến 0,3% thay vì 0%.

Chiều này khớp với phép chẩn đoán đã đăng ký ngày 29/12 (`../rt_ryzen_20261229/diagnostics/`): sau một lần NMS dài chạy trên một luồng, các luồng phụ của OpenMP đã ngủ và thỉnh thoảng dậy trễ ở khung kế tiếp (29/30000 khung; còn 1/30000 khi bắt luồng phụ không ngủ). Phiên này không thử lại điều kiện đó, và tiêu chí "8 ms" đặt sau khi đã thấy số.

## Chất lượng đo
- 6 bước, 96.000 khung, 0/126 điểm tham chiếu bị cờ (lệch lớn nhất 2,5%). 60/60 file khớp SHA-256 giữa hai máy.
- Tính lại độc lập bằng `studies/ext_20261230/kiem_doc_lap.py seq`: 72 số, lệch 0.
- Sai lệch: một kết nối SSH mở trong khoảng một phút đầu của `cap5_1`. Mục 4 và 5 của `../../prereg/DEVIATIONS_EXT_RYZEN_20261230.md`.

## Giới hạn
Một máy x86, một độ phân giải, 200 ảnh ở ngưỡng điểm 0,25. "Xấu nhất" là theo mô hình khối lượng, không phải WCET chứng minh hình thức. Ngưỡng phụ thuộc máy và mô hình; đổi máy thì phải hiệu chuẩn lại hai con số: thời gian ngoài NMS và hệ số chi phí.

## Tái lập
`raw/cap-01.tgz` là toàn bộ phiên. `python studies/ext_20261230/phan_tich_cap.py <cap-01> cap.json` và `python scripts/kiem_cap.py <cap-01> <ext-01>`.
