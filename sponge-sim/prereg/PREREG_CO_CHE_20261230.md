# Đăng ký trước: mô hình cơ chế của tấn công làm cạn tài nguyên NMS (30/12/2026)

**Hiệu lực từ tag `prereg-co-che-20261230`.** Lúc chốt bản này, hai phiên `ext-01` (Ryzen) và `a36-full-01` (ARM) ĐANG đo; chưa ai mở, chép hay xem dữ liệu của chúng. Hai phiên đó giữ nguyên đăng ký trước riêng; ở đây chỉ thêm cách phân tích.

## Câu hỏi khoa học
Tấn công làm cạn tài nguyên NMS thật ra vắt kiệt CÁI GÌ, và từ đó có đoán trước được khi nào hệ thống trễ hạn hay không? Đây là câu hỏi về cơ chế, không phải so tốc độ các CPU.

## Giả thuyết
- **H1. Số ứng viên N không quyết định chi phí.** Cái quyết định là số hộp SỐNG SÓT K và số cặp phải so S (cộng số vị trí phải duyệt V). N chỉ là cận trên: K <= N, S <= N(N-1)/2.
- **H2. Tấn công tối đa hóa N không tối đa hóa chi phí,** vì hộp nó tạo ra chồng lấn nhau nên phần lớn bị loại sớm.
- **H3. Trễ hạn đoán được** từ ba thứ đo riêng: hệ số chi phí của máy (khớp trên hộp tổng hợp), phần ngoài NMS của khung sạch, khối lượng (K, S, V) của ảnh. Không cần đo ảnh bị tấn công.

## Đã thấy gì trước khi chốt (phần PHÁT TRIỂN, không phải xác nhận)
Hệ số khớp trên lưới hộp tổng hợp E1 ngày 24/11 (1 lõi), rồi thử trên `confirm-01` ngày 30/12 (YOLOv8n 320 px, 200 ảnh, bốn lượt yên):
- Vòng lặp PyTorch: t = 0,049 + 0,0746 K + 2,48e-5 S + 7,4e-5 N (ms); sai số trung vị 1,6% trên lưới. Chỉ dùng N: sai số 79%, R2 (log) 0,32.
- Trên ảnh bị tấn công thật: sai số từng ảnh 0,6-2,1%; tỷ lệ trễ dự báo so với đo: 18,8/20,5; 18,6/20,3; 32,8/34,1; 29,3/30,4 (%); xếp đúng 197 đến 199 trên 200 ảnh.
- Khối lượng: Overload từng ảnh cho trung vị N = 1174, K = 117, S = 5,6e4. Trường hợp xấu nhất của head (2100 hộp rời nhau) có K = 2100, S = 2,2e6: tấn công chỉ đạt 5,5% số hộp sống sót và 2,6% số cặp.
- **Chỗ mô hình sai:** `nms` của torchvision trên hộp thật chậm gấp 1,93 lần dự báo. Phần dư tỷ lệ với S (R2 0,99). Đã thử và BÁC hai cách giải thích: thêm số cặp chồng lấn (hệ số bằng 0 trên Ryzen) và việc đo lặp làm bộ đoán rẽ nhánh học thuộc (cùng bộ hộp tổng hợp đo trong pipeline ra 0,88-1,00 lần). Nguyên nhân chưa rõ. Dùng hiệu chỉnh thực nghiệm `HOP_THAT` = thêm 2,15 c S, khớp trên một lượt của `confirm-01`; luôn báo cả bản không hiệu chỉnh.
- Lần thử công cụ YOLOv5s (2 ảnh, không khóa xung) đã thấy: vòng lặp khoảng 48 ms, `batched_nms` khoảng 30 ms.

## Phép thử xác nhận, trên dữ liệu chưa ai xem
Mã `studies/co_che_20261230/` (`khoi_luong.py` đếm khối lượng, không bấm giờ; `du_bao.py`; `du_bao_truoc.py`). Hai phép thử khác nhau về bản chất:
1. **Mô hình khác:** YOLOv5s 320 px, Ryzen 5 lõi, 30 FPS (`ext-01/v5s_1`, `v5s_2`). Dùng nguyên hệ số ở trên.
2. **Kiến trúc CPU khác:** A36 (ARM), YOLOv8n, 4 lõi, 10 FPS (`a36-full-01/seq_1`, `seq_2`). Hệ số khớp lại trên `e1` và `e1nc1l` của chính phiên A36; `HOP_THAT` giữ nguyên của Ryzen.

Dự báo bằng số cho phép thử 1 (`du_bao_ryzen.json`; phần ngoài NMS lấy từ khung sạch của phiên hiệu chuẩn):

| YOLOv5s, 33,3 ms | NMS trung vị (ms) | Tỷ lệ trễ | p99 (ms) |
|---|---|---|---|
| vòng lặp, không cap, Overload | 31,2 | 100% | 98,6 |
| vòng lặp, top-300, Overload | 5,9 | 91,1% | 36,6 |
| vòng lặp, không cap, bơm 6300 | 963 | 100% | 993 |
| `nms`, không cap, Overload, có hiệu chỉnh | 5,5 | 68,1% | 41,7 |
| `nms`, không cap, Overload, KHÔNG hiệu chỉnh | 2,8 | 7,6% | 35,0 |
| `nms`, không cap, bơm 6300 | 61,1 | 100% | 91,2 |
| `nms`, top-300, Overload | 0,17 | 0% | 30,3 |

**Luật đọc:**
- M1 (H1): trên lưới E1 của A36, mô hình khối lượng đạt R2 (log) >= 0,98 VÀ chỉ dùng N đạt < 0,90, ở cả hai backend.
- M2 (H3): vòng lặp PyTorch, không cap, Overload: sai số NMS từng ảnh trung vị <= 10% ở cả hai phép thử.
- M3 (H3): tỷ lệ trễ của vòng lặp (không cap và top-300, Overload), dự báo bằng khung sạch CÙNG phiên, lệch <= 5 điểm phần trăm; xếp đúng >= 95% số ảnh.
- M4: `nms` không cap, Overload, có hiệu chỉnh: lệch <= 10 điểm phần trăm. Đây là phép thử dễ trượt nhất, vì phần dư chỉ khoảng 4 ms.
- M5 (H2): ở cả hai phép thử, S trung vị của Overload dưới 10% trường hợp xấu nhất (đã biết đúng cho khối lượng trên Ryzen: YOLOv5s 2,0%), và thời gian NMS đo được cũng dưới 10% thời gian khi bơm đầy.

Mỗi luật ghi **đạt / không đạt**. Không sửa mô hình sau khi mở dữ liệu; nếu trượt, giữ kết quả trượt, mọi sửa đổi sau đó ghi là phân tích sau khi có số.

## Hệ quả cho phòng thủ
Vì trường hợp xấu nhất của C hộp là biết trước (K = C, S = C(C-1)/2), chọn được C lớn nhất sao cho p99 phần ngoài NMS cộng chi phí xấu nhất vẫn trong hạn, KHÔNG cần biết kẻ tấn công làm gì. Giá trị chốt từ dữ liệu cũ, YOLOv8n, 33,3 ms:

| | Vòng lặp | `nms` |
|---|---|---|
| 5 lõi | C = 166 | C = 1626 |
| 4 lõi | C = 142 | C = 1498 |

Top-300 thường dùng KHÔNG đủ cho vòng lặp (dự báo 44 ms, đã đo 100% trễ khi bơm hộp rời) và là quá chặt với `nms`. Phép đo kiểm các giá trị C này sẽ có bản đăng ký riêng.

## Giới hạn
"Xấu nhất" là xấu nhất theo mô hình khối lượng, không phải WCET chứng minh hình thức. Hai backend; `batched_nms` và NMS của Ultralytics chưa có mô hình. Khớp một lõi, áp cho nhiều lõi vì NMS chạy đơn luồng.
