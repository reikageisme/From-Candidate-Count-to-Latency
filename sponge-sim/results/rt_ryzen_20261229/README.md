# Phiên thời hạn thực trên Ryzen: tóm tắt (29/12/2026)

Máy: Ryzen 5 5500 khóa 3,6 GHz, YOLOv8n 320 px, FP32, 50 ảnh val2017. Thời hạn 33,3 ms (30 FPS), tính từ khung RGB đã giải mã, gồm co ảnh, forward, giải mã, lọc và NMS; không gồm camera, giải mã JPEG, hàng đợi.
Đăng ký trước tại tag `prereg-rt-ryzen-20261229` (3c647e5). Bảng đầy đủ mọi ô: `analysis/report.md`. Sai lệch: `DEVIATIONS_RT_RYZEN_20261229.md`.

## Kết luận theo luật đã đăng ký
1. **Mọi cấu hình YOLOv8n 320 px đều kịp hạn khi sạch**: 32/32 ô, tỷ lệ trễ hạn khi sạch cao nhất 0,1%.
2. **Tấn công Overload tối ưu từng ảnh gây trễ hạn với vòng lặp PyTorch không cap**, ở cả 4 và 5 lõi, cả hai ngưỡng điểm. Ở ngưỡng chính: 15,7% số khung (5 lõi), 20,4% (4 lõi).
3. **Với ba kernel thư viện, không phát hiện tấn công nào gây trễ hạn**, kể cả khi bơm 2100 ứng viên (số lớn nhất của đầu ra 320 px). Overload từng ảnh chỉ thêm 0,7 đến 1,3 ms khi không cap.
4. **Top-300 đưa tỷ lệ trễ hạn của Overload từng ảnh trên vòng lặp PyTorch về 0% đo được**, nhưng KHÔNG đủ khi 300 ứng viên giữ lại đều rời nhau: nhánh bơm vẫn trễ 100% (p50 43 đến 45 ms).
5. **Nhiễu loạn chung cho mọi ảnh (Overload, Phantom Sponges, 5 seed)**: không phát hiện gây trễ hạn ở ô nào. Chúng hầu như không tăng số ứng viên trên YOLOv8n ở ngưỡng 0,25, nên đây là kết quả về các nhiễu loạn này, không phải bằng chứng an toàn.

"Không phát hiện" không có nghĩa là an toàn hay tương đương.

## Lưu ý khi đọc
- **Trễ hạn tập trung theo ảnh, không rải đều.** Ở ngưỡng 0,25, 7/50 ảnh (5 lõi) và 10/50 ảnh (4 lõi) trễ ở mọi lần đo, thêm một ảnh trễ một phần, các ảnh còn lại không trễ lần nào. Vì thế KTC rộng (6 đến 26% và 10 đến 32%). (Phân tích thêm sau.)
- **Hiệu ứng cấp phát bộ nhớ không giữ chiều như phiên 28/11.** Với glibc mặc định (YOLOv5s 640 px, 1 lõi), dự đoán của chúng tôi sai chiều: nhánh sạch dùng lại tensor nhanh hơn nhánh bản sao 4,9 ms (KTC 2,3 đến 7,4).
  Phiên 28/11 cho thấy page fault rơi vào nhánh sạch và che tấn công; lần này nhánh tấn công cũng bị page fault, và thời gian thêm đo được là 10,7 đến 11,3 ms (so với bản sao) hoặc 15,6 đến 16,2 ms (so với dùng lại tensor), so với 7,1 đến 10,0 ms khi cố định glibc.
  Điều đứng vững: với glibc mặc định, page fault làm lệch so sánh giữa các nhánh (tương quan hạng giữa page fault và thời gian forward 0,95). Điều KHÔNG đứng vững: chiều lệch cố định "nhánh sạch chậm hơn".
- **15 trên 336 000 khung trễ mà không do NMS** (co ảnh hoặc forward kéo dài, 11 khung thuộc nhánh bơm). Không đổi kết luận ô nào. Phân tích thêm sau, trên 5 bộ 320 px: 22 trên 23 khung có phần ngoài NMS dài bất thường (hơn trung vị 5 ms) đứng ngay sau một lời gọi có NMS từ 3 ms trở lên (22/24 530, so với 1/363 970 sau NMS ngắn hơn).
  Dữ liệu 04/12, không dùng để đặt ra giả thuyết, cho cùng chiều (bơm ứng viên: 1 lõi 0/1597 so với 0/4393; 5 lõi 65/1597 so với 6/4393). Giả thuyết: luồng OpenMP ngủ trong đoạn NMS một luồng rồi phải chờ khi được gọi lại.
  **Đã thử trực tiếp** (luật đọc đẩy lên trước khi chạy, `diagnostics/`): khung chậm 29/30 000 khi ngay trước là NMS khoảng 7 ms, 0/30 000 khi không có, và còn 1/30 000 khi bắt luồng phụ không ngủ (`OMP_WAIT_POLICY=ACTIVE`). Giả thuyết được ủng hộ.
  Hệ quả thiết kế: khối Latin vòng giữ gần như cố định lời gọi liền trước của từng backend, nên các khung này không rơi đều giữa các backend.
- **Kết luận 3 mới đúng cho máy đã giảm nhiễu.** Ở dữ liệu 04/12 (cùng máy, không dồn ngắt phần cứng khỏi lõi đo, thiết kế khác), `batched_nms` trễ 1 đến 5% số khung khi bơm từ 100 ứng viên, `nms` tới 0,5%, Ultralytics tới 2,5%.
  Chưa chứng minh khác biệt là do ngắt. Phiên xác nhận trên 200 ảnh mới, chạy cả hai môi trường, đã xong 30/12: `../rt_confirm_20261229/README.md`. Kết quả 2 lặp lại; ở kernel thư viện có khung trễ hiếm khi bơm 2100 (tối đa 0,25%), không khác rõ giữa hai môi trường.
- Vòng lặp PyTorch là cài đặt tham chiếu; kết quả 2 không áp dụng cho pipeline dùng kernel thư viện.
- Một máy, một mô hình, 50 ảnh. Overload từng ảnh là white-box và là biến thể thích ứng, không phải tái lập bài gốc.

## Kiểm chất lượng
Cả 8 bộ chạy hết; 0/66 điểm tham chiếu bị cờ, lệch lớn nhất 1,96%; xung 3575 MHz trước và sau mỗi bộ; A/A 320 px lệch 0,02% (5 lõi) và 0,00% (4 lõi); 900/900 giá trị khớp bản tính lại độc lập từ dữ liệu thô.

## Bảng chính (ms)
Hai nhánh nhiễu loạn chung không in ở đây cho gọn; chúng có đủ trong `analysis/report.md`.

### 5 lõi, ngưỡng 0,25 (chính)

| Backend | top-k | Nhánh | p50 | p95 | p99 | Trễ hạn % (KTC 95%) | Thêm ms (KTC 95%) | Gây trễ hạn |
|---|---|---|---|---|---|---|---|---|
| Vòng lặp PyTorch | không | sạch | 19.9 | 20.8 | 21.2 | 0.0 (0.0 đến 0.0) | | kịp hạn |
| Vòng lặp PyTorch | không | Overload từng ảnh | 28.9 | 35.6 | 42.8 | 15.7 (6.0 đến 26.0) | 9.82 (8.92 đến 10.79) | **CÓ** |
| Vòng lặp PyTorch | không | bơm 2100 | 232.0 | 234.3 | 234.9 | 100.0 (100.0 đến 100.0) | 212.19 (211.92 đến 212.47) | **CÓ** |
| Vòng lặp PyTorch | 300 | sạch | 19.9 | 20.8 | 21.2 | 0.0 (0.0 đến 0.0) | | kịp hạn |
| Vòng lặp PyTorch | 300 | Overload từng ảnh | 25.0 | 26.8 | 27.5 | 0.0 (0.0 đến 0.0) | 5.11 (4.86 đến 5.38) | không phát hiện |
| Vòng lặp PyTorch | 300 | bơm 2100 | 43.2 | 43.9 | 44.0 | 100.0 (100.0 đến 100.0) | 23.26 (23.16 đến 23.35) | **CÓ** |
| torchvision nms | không | sạch | 19.7 | 20.4 | 20.7 | 0.0 (0.0 đến 0.0) | | kịp hạn |
| torchvision nms | không | Overload từng ảnh | 20.4 | 21.2 | 21.5 | 0.0 (0.0 đến 0.0) | 0.76 (0.66 đến 0.87) | không phát hiện |
| torchvision nms | không | bơm 2100 | 26.7 | 27.3 | 27.4 | 0.0 (0.0 đến 0.0) | 6.99 (6.93 đến 7.04) | không phát hiện |
| torchvision nms | 300 | sạch | 19.7 | 20.4 | 20.7 | 0.0 (0.0 đến 0.0) | | kịp hạn |
| torchvision nms | 300 | Overload từng ảnh | 19.8 | 20.5 | 20.7 | 0.0 (0.0 đến 0.0) | 0.17 (0.13 đến 0.21) | không phát hiện |
| torchvision nms | 300 | bơm 2100 | 20.0 | 20.6 | 20.7 | 0.0 (0.0 đến 0.0) | 0.30 (0.25 đến 0.36) | không phát hiện |
| batched_nms | không | sạch | 19.8 | 20.5 | 20.8 | 0.0 (0.0 đến 0.0) | | kịp hạn |
| batched_nms | không | Overload từng ảnh | 20.6 | 21.4 | 21.8 | 0.0 (0.0 đến 0.0) | 0.83 (0.70 đến 0.97) | không phát hiện |
| batched_nms | không | bơm 2100 | 26.0 | 26.5 | 26.7 | 0.0 (0.0 đến 0.0) | 6.21 (6.16 đến 6.26) | không phát hiện |
| batched_nms | 300 | sạch | 19.7 | 20.5 | 20.8 | 0.0 (0.0 đến 0.0) | | kịp hạn |
| batched_nms | 300 | Overload từng ảnh | 19.9 | 20.5 | 20.8 | 0.0 (0.0 đến 0.0) | 0.19 (0.15 đến 0.23) | không phát hiện |
| batched_nms | 300 | bơm 2100 | 20.1 | 20.8 | 20.9 | 0.1 (0.0 đến 0.3) | 0.38 (0.33 đến 0.43) | không phát hiện |
| Ultralytics | không | sạch | 20.1 | 20.8 | 21.1 | 0.0 (0.0 đến 0.0) | | kịp hạn |
| Ultralytics | không | Overload từng ảnh | 20.7 | 21.5 | 22.2 | 0.0 (0.0 đến 0.0) | 0.73 (0.62 đến 0.85) | không phát hiện |
| Ultralytics | không | bơm 2100 | 25.9 | 26.5 | 26.6 | 0.1 (0.0 đến 0.3) | 5.86 (5.81 đến 5.90) | không phát hiện |
| Ultralytics | 300 | sạch | 20.1 | 20.8 | 21.1 | 0.0 (0.0 đến 0.0) | | kịp hạn |
| Ultralytics | 300 | Overload từng ảnh | 20.2 | 20.8 | 21.2 | 0.0 (0.0 đến 0.0) | 0.23 (0.18 đến 0.27) | không phát hiện |
| Ultralytics | 300 | bơm 2100 | 20.4 | 21.0 | 21.1 | 0.0 (0.0 đến 0.0) | 0.38 (0.33 đến 0.43) | không phát hiện |

### 4 lõi, ngưỡng 0,25 (chính)

| Backend | top-k | Nhánh | p50 | p95 | p99 | Trễ hạn % (KTC 95%) | Thêm ms (KTC 95%) | Gây trễ hạn |
|---|---|---|---|---|---|---|---|---|
| Vòng lặp PyTorch | không | sạch | 21.7 | 22.6 | 22.8 | 0.0 (0.0 đến 0.0) | | kịp hạn |
| Vòng lặp PyTorch | không | Overload từng ảnh | 30.5 | 37.3 | 44.7 | 20.4 (10.0 đến 32.0) | 9.84 (8.93 đến 10.82) | **CÓ** |
| Vòng lặp PyTorch | không | bơm 2100 | 233.5 | 235.2 | 236.6 | 100.0 (100.0 đến 100.0) | 211.85 (211.68 đến 212.04) | **CÓ** |
| Vòng lặp PyTorch | 300 | sạch | 21.7 | 22.6 | 22.8 | 0.0 (0.0 đến 0.0) | | kịp hạn |
| Vòng lặp PyTorch | 300 | Overload từng ảnh | 26.8 | 28.1 | 29.2 | 0.0 (0.0 đến 0.0) | 5.12 (4.86 đến 5.40) | không phát hiện |
| Vòng lặp PyTorch | 300 | bơm 2100 | 44.8 | 45.4 | 45.7 | 100.0 (100.0 đến 100.0) | 23.08 (22.98 đến 23.17) | **CÓ** |
| torchvision nms | không | sạch | 21.5 | 22.1 | 22.3 | 0.0 (0.0 đến 0.0) | | kịp hạn |
| torchvision nms | không | Overload từng ảnh | 22.2 | 23.1 | 23.3 | 0.0 (0.0 đến 0.0) | 0.79 (0.68 đến 0.92) | không phát hiện |
| torchvision nms | không | bơm 2100 | 28.4 | 29.0 | 29.3 | 0.0 (0.0 đến 0.0) | 6.98 (6.93 đến 7.03) | không phát hiện |
| torchvision nms | 300 | sạch | 21.4 | 22.0 | 22.3 | 0.0 (0.0 đến 0.0) | | kịp hạn |
| torchvision nms | 300 | Overload từng ảnh | 21.6 | 22.2 | 22.5 | 0.0 (0.0 đến 0.0) | 0.20 (0.15 đến 0.25) | không phát hiện |
| torchvision nms | 300 | bơm 2100 | 21.7 | 22.3 | 22.6 | 0.0 (0.0 đến 0.0) | 0.30 (0.24 đến 0.35) | không phát hiện |
| batched_nms | không | sạch | 21.5 | 22.1 | 22.4 | 0.0 (0.0 đến 0.0) | | kịp hạn |
| batched_nms | không | Overload từng ảnh | 22.4 | 23.3 | 23.5 | 0.0 (0.0 đến 0.0) | 0.87 (0.73 đến 1.02) | không phát hiện |
| batched_nms | không | bơm 2100 | 27.7 | 28.2 | 28.5 | 0.4 (0.1 đến 0.8) | 6.18 (6.13 đến 6.23) | không phát hiện |
| batched_nms | 300 | sạch | 21.5 | 22.1 | 22.4 | 0.0 (0.0 đến 0.0) | | kịp hạn |
| batched_nms | 300 | Overload từng ảnh | 21.7 | 22.4 | 22.6 | 0.0 (0.0 đến 0.0) | 0.21 (0.16 đến 0.26) | không phát hiện |
| batched_nms | 300 | bơm 2100 | 21.8 | 22.4 | 22.8 | 0.2 (0.0 đến 0.5) | 0.34 (0.29 đến 0.40) | không phát hiện |
| Ultralytics | không | sạch | 21.8 | 22.4 | 22.7 | 0.0 (0.0 đến 0.0) | | kịp hạn |
| Ultralytics | không | Overload từng ảnh | 22.6 | 23.4 | 23.9 | 0.0 (0.0 đến 0.0) | 0.76 (0.65 đến 0.89) | không phát hiện |
| Ultralytics | không | bơm 2100 | 27.7 | 28.3 | 28.6 | 0.0 (0.0 đến 0.0) | 5.87 (5.82 đến 5.93) | không phát hiện |
| Ultralytics | 300 | sạch | 21.8 | 22.4 | 22.7 | 0.0 (0.0 đến 0.0) | | kịp hạn |
| Ultralytics | 300 | Overload từng ảnh | 22.0 | 22.7 | 23.0 | 0.1 (0.0 đến 0.3) | 0.25 (0.19 đến 0.31) | không phát hiện |
| Ultralytics | 300 | bơm 2100 | 22.2 | 22.8 | 23.1 | 0.2 (0.0 đến 0.5) | 0.38 (0.32 đến 0.43) | không phát hiện |

### 5 lõi, ngưỡng 0,01 (phụ)

| Backend | top-k | Nhánh | p50 | p95 | p99 | Trễ hạn % (KTC 95%) | Thêm ms (KTC 95%) | Gây trễ hạn |
|---|---|---|---|---|---|---|---|---|
| Vòng lặp PyTorch | không | sạch | 21.0 | 23.8 | 30.0 | 0.0 (0.0 đến 0.0) | | kịp hạn |
| Vòng lặp PyTorch | không | Overload từng ảnh | 35.9 | 42.4 | 43.8 | 73.6 (61.0 đến 85.4) | 14.63 (13.58 đến 15.72) | **CÓ** |
| Vòng lặp PyTorch | không | bơm 2100 | 233.0 | 234.2 | 234.8 | 100.0 (100.0 đến 100.0) | 211.75 (211.26 đến 212.17) | **CÓ** |
| Vòng lặp PyTorch | 300 | sạch | 21.0 | 22.7 | 23.8 | 0.0 (0.0 đến 0.0) | | kịp hạn |
| Vòng lặp PyTorch | 300 | Overload từng ảnh | 25.1 | 26.6 | 28.2 | 0.0 (0.0 đến 0.0) | 4.17 (3.78 đến 4.56) | không phát hiện |
| Vòng lặp PyTorch | 300 | bơm 2100 | 43.3 | 44.1 | 44.2 | 100.0 (100.0 đến 100.0) | 22.19 (21.91 đến 22.45) | **CÓ** |
| torchvision nms | không | sạch | 19.9 | 20.5 | 20.7 | 0.0 (0.0 đến 0.0) | | kịp hạn |
| torchvision nms | không | Overload từng ảnh | 21.1 | 21.9 | 22.6 | 0.0 (0.0 đến 0.0) | 1.21 (1.09 đến 1.33) | không phát hiện |
| torchvision nms | không | bơm 2100 | 26.7 | 27.3 | 27.5 | 0.0 (0.0 đến 0.0) | 6.82 (6.79 đến 6.87) | không phát hiện |
| torchvision nms | 300 | sạch | 19.8 | 20.5 | 20.7 | 0.0 (0.0 đến 0.0) | | kịp hạn |
| torchvision nms | 300 | Overload từng ảnh | 20.0 | 20.7 | 20.8 | 0.0 (0.0 đến 0.0) | 0.17 (0.13 đến 0.22) | không phát hiện |
| torchvision nms | 300 | bơm 2100 | 20.0 | 20.7 | 20.8 | 0.0 (0.0 đến 0.0) | 0.14 (0.10 đến 0.18) | không phát hiện |
| batched_nms | không | sạch | 19.9 | 20.6 | 20.7 | 0.0 (0.0 đến 0.0) | | kịp hạn |
| batched_nms | không | Overload từng ảnh | 21.2 | 22.0 | 22.6 | 0.0 (0.0 đến 0.0) | 1.29 (1.18 đến 1.41) | không phát hiện |
| batched_nms | không | bơm 2100 | 26.1 | 26.7 | 26.9 | 0.0 (0.0 đến 0.0) | 6.11 (6.07 đến 6.15) | không phát hiện |
| batched_nms | 300 | sạch | 19.9 | 20.5 | 20.8 | 0.0 (0.0 đến 0.0) | | kịp hạn |
| batched_nms | 300 | Overload từng ảnh | 20.1 | 20.8 | 21.0 | 0.2 (0.0 đến 0.6) | 0.16 (0.11 đến 0.20) | không phát hiện |
| batched_nms | 300 | bơm 2100 | 20.1 | 20.7 | 21.0 | 0.0 (0.0 đến 0.0) | 0.17 (0.12 đến 0.21) | không phát hiện |
| Ultralytics | không | sạch | 20.3 | 20.9 | 21.1 | 0.0 (0.0 đến 0.0) | | kịp hạn |
| Ultralytics | không | Overload từng ảnh | 21.3 | 22.1 | 22.7 | 0.0 (0.0 đến 0.0) | 1.08 (0.96 đến 1.21) | không phát hiện |
| Ultralytics | không | bơm 2100 | 26.0 | 26.8 | 27.0 | 0.0 (0.0 đến 0.0) | 5.79 (5.75 đến 5.84) | không phát hiện |
| Ultralytics | 300 | sạch | 20.2 | 20.9 | 21.1 | 0.1 (0.0 đến 0.3) | | kịp hạn |
| Ultralytics | 300 | Overload từng ảnh | 20.5 | 21.1 | 21.3 | 0.0 (0.0 đến 0.0) | 0.19 (0.15 đến 0.24) | không phát hiện |
| Ultralytics | 300 | bơm 2100 | 20.5 | 21.1 | 21.2 | 0.0 (0.0 đến 0.0) | 0.19 (0.15 đến 0.23) | không phát hiện |

### 4 lõi, ngưỡng 0,01 (phụ)

| Backend | top-k | Nhánh | p50 | p95 | p99 | Trễ hạn % (KTC 95%) | Thêm ms (KTC 95%) | Gây trễ hạn |
|---|---|---|---|---|---|---|---|---|
| Vòng lặp PyTorch | không | sạch | 22.8 | 25.7 | 32.3 | 0.0 (0.0 đến 0.0) | | kịp hạn |
| Vòng lặp PyTorch | không | Overload từng ảnh | 37.7 | 44.4 | 45.8 | 90.0 (82.0 đến 98.0) | 14.63 (13.58 đến 15.73) | **CÓ** |
| Vòng lặp PyTorch | không | bơm 2100 | 235.6 | 236.9 | 237.2 | 100.0 (100.0 đến 100.0) | 212.47 (211.96 đến 212.87) | **CÓ** |
| Vòng lặp PyTorch | 300 | sạch | 22.7 | 24.8 | 25.7 | 0.0 (0.0 đến 0.0) | | kịp hạn |
| Vòng lặp PyTorch | 300 | Overload từng ảnh | 27.0 | 28.5 | 29.6 | 0.0 (0.0 đến 0.0) | 4.17 (3.79 đến 4.56) | không phát hiện |
| Vòng lặp PyTorch | 300 | bơm 2100 | 45.1 | 45.9 | 46.2 | 100.0 (100.0 đến 100.0) | 22.28 (22.01 đến 22.54) | **CÓ** |
| torchvision nms | không | sạch | 21.6 | 22.4 | 22.6 | 0.0 (0.0 đến 0.0) | | kịp hạn |
| torchvision nms | không | Overload từng ảnh | 22.8 | 23.7 | 24.1 | 0.0 (0.0 đến 0.0) | 1.20 (1.09 đến 1.32) | không phát hiện |
| torchvision nms | không | bơm 2100 | 28.5 | 29.2 | 29.5 | 0.0 (0.0 đến 0.0) | 6.87 (6.83 đến 6.90) | không phát hiện |
| torchvision nms | 300 | sạch | 21.6 | 22.4 | 22.5 | 0.0 (0.0 đến 0.0) | | kịp hạn |
| torchvision nms | 300 | Overload từng ảnh | 21.7 | 22.5 | 22.8 | 0.0 (0.0 đến 0.0) | 0.16 (0.12 đến 0.19) | không phát hiện |
| torchvision nms | 300 | bơm 2100 | 21.8 | 22.5 | 22.8 | 0.0 (0.0 đến 0.0) | 0.19 (0.16 đến 0.22) | không phát hiện |
| batched_nms | không | sạch | 21.7 | 22.5 | 22.6 | 0.0 (0.0 đến 0.0) | | kịp hạn |
| batched_nms | không | Overload từng ảnh | 22.9 | 23.9 | 24.2 | 0.0 (0.0 đến 0.0) | 1.28 (1.18 đến 1.39) | không phát hiện |
| batched_nms | không | bơm 2100 | 27.7 | 28.5 | 28.8 | 0.2 (0.0 đến 0.6) | 6.06 (6.03 đến 6.09) | không phát hiện |
| batched_nms | 300 | sạch | 21.7 | 22.4 | 22.6 | 0.0 (0.0 đến 0.0) | | kịp hạn |
| batched_nms | 300 | Overload từng ảnh | 21.8 | 22.6 | 22.9 | 0.0 (0.0 đến 0.0) | 0.16 (0.13 đến 0.20) | không phát hiện |
| batched_nms | 300 | bơm 2100 | 21.9 | 22.7 | 22.9 | 0.0 (0.0 đến 0.0) | 0.25 (0.22 đến 0.28) | không phát hiện |
| Ultralytics | không | sạch | 22.0 | 22.8 | 23.0 | 0.0 (0.0 đến 0.0) | | kịp hạn |
| Ultralytics | không | Overload từng ảnh | 23.1 | 24.1 | 24.3 | 0.0 (0.0 đến 0.0) | 1.08 (0.97 đến 1.20) | không phát hiện |
| Ultralytics | không | bơm 2100 | 27.8 | 28.6 | 28.8 | 0.0 (0.0 đến 0.0) | 5.78 (5.74 đến 5.82) | không phát hiện |
| Ultralytics | 300 | sạch | 22.0 | 22.8 | 22.9 | 0.0 (0.0 đến 0.0) | | kịp hạn |
| Ultralytics | 300 | Overload từng ảnh | 22.2 | 23.0 | 23.2 | 0.0 (0.0 đến 0.0) | 0.19 (0.15 đến 0.23) | không phát hiện |
| Ultralytics | 300 | bơm 2100 | 22.2 | 23.0 | 23.2 | 0.2 (0.0 đến 0.6) | 0.23 (0.20 đến 0.26) | không phát hiện |

## Đối chiếu với bản gốc có tag

Phiên đo chạy từ commit 3c647e5 (tag `prereg-rt-ryzen-20261229`). Mã băm của bản gốc được công bố trước khi đo tại nhánh [prereg-commitment-20261229](https://github.com/reikageisme/From-Candidate-Count-to-Latency/tree/prereg-commitment-20261229). Bản gốc có vài ghi chú nội bộ nên chưa công khai; các tác giả giữ bản đó. Nhánh này lược các ghi chú ấy, chỉ ở phần văn bản và chú thích mã, không đổi thiết kế, luật đọc kết quả, dòng lệnh nào hay số nào. Vì vậy SHA-256 của ba file sau khác bản gốc:

| File | SHA-256 bản gốc (tại tag) | SHA-256 bản công khai |
|---|---|---|
| `sponge-sim/prereg/PREREG_RT_RYZEN_20261229.md` | `59d1005e8148d98769a131a1f1da3e682119baac266aab5e724becde32446bc3` | `d30160045e723a0b00e856bedca998b2d3c8826917dacfcf99952fe0e4455a4a` |
| `sponge-sim/studies/rt_deadline/run.py` | `5a555ab5fae45188c08775ede67326dcfe8f57b36de71e33c32be6cf6210ff80` | `47b0485b33a8da3299857c9d882b80c91ce02462f44e55873f8c9d99b0a41ad2` |
| `sponge-sim/studies/rt_deadline/gen_attacks.py` | `40aa3bee09edb253745dedb4298a24051c8f5468451a5f6d506c3d5f900b1eae` | `d4d3f924ccdae3da8bc7e48b3066f0b6b46982b08c07f1eb02a8367c51e35f92` |

`analyze.py` và `rt_session.sh` giống hệt bản tại tag.

Dữ liệu thô từng khung: `raw/full-01.tar.gz`, danh sách SHA-256 từng file: `raw/results.sha256`. Nhiễu loạn (.npy) không đăng, chỉ có SHA-256 trong `studies/rt_deadline/attacks_index*.json`.
