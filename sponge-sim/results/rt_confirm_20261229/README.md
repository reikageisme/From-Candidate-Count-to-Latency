# Phiên xác nhận thời hạn thực trên Ryzen: 200 ảnh mới (30/12/2026)

Đăng ký trước: tag `prereg-rt-confirm-20261229` (396ae24), đẩy công khai trước khi đo. Ryzen 5 5500 khóa 3,6 GHz, YOLOv8n 320 px FP32, thời hạn 33,3 ms (30 FPS). Khung của cùng một đơn vị chạy liên tiếp như một dòng video.
200 ảnh và nhiễu loạn mới, không trùng phiên `full-01`. Hai phiên báo cạnh nhau, không gộp.

## Kết luận theo luật đã đăng ký
1. **Overload từng ảnh gây trễ hạn với vòng lặp PyTorch không cap, lặp lại ở cả 4 tổ hợp.**

   | | full-01, 50 ảnh | Xác nhận, máy YÊN | Xác nhận, máy THƯỜNG |
   |---|---|---|---|
   | 5 lõi | 15,7% (6,0 đến 26,0) | 20,4% (15,0 đến 26,1) | 20,6% (15,2 đến 26,3) |
   | 4 lõi | 20,4% (10 đến 32) | 32,3% (26,0 đến 38,7) | 30,7% (24,5 đến 37,0) |

2. **Ba kernel thư viện: không phát hiện gây trễ hạn ở ô nào**, cả hai môi trường. Overload từng ảnh: 0 khung trễ trên 48 000.
3. **Nhưng "0%" không còn đúng khi bơm 2100 ứng viên không cap**: 33 trên 24 000 khung trễ (cao nhất 0,25% ở một ô, cận trên KTC 0,50%), khung sạch 0 trên 96 000. Mức này dưới ngưỡng 1 điểm phần trăm của luật, nên phán quyết vẫn là "không phát hiện", không phải "không có".
4. **Top-300** đưa Overload từng ảnh trên vòng lặp còn 0,10 đến 0,15%, nhưng bơm hộp rời nhau vẫn trễ 100%.
5. **Môi trường thường không làm kernel thư viện tệ hơn đo được**: mọi KTC của hiệu THƯỜNG trừ YÊN ở các ô này chứa hoặc chạm 0.
6. **Cấp phát bộ nhớ, glibc mặc định: chiều ổn định trong thiết lập này.** Dùng lại tensor nhanh hơn bản sao ở 12/12 tiến trình, trung bình 8,0 ms (KTC 5,3 đến 11,0).

"Không phát hiện" không có nghĩa là an toàn hay tương đương.

## Đối chiếu dự đoán
| | Kết quả |
|---|---|
| P1 | Phán quyết đúng ở cả 4 tổ hợp. Khoảng đoán 6 đến 32% **trượt nhẹ** ở 4 lõi YÊN (32,25%) |
| P2 | Đúng, và đúng cả ở môi trường THƯỜNG |
| P3 | Đúng theo luật; xem kết luận 3 về các khung trễ hiếm |
| P4 | **Không được ủng hộ.** Hiệu ở 6 ô kernel thư viện từ -0,05 đến +0,15 điểm. Riêng vòng lặp với Overload ở 4 lõi, THƯỜNG lại thấp hơn YÊN 1,6 điểm (KTC 0,2 đến 3,2); chưa rõ vì sao |
| P5 | Vế "chiều không ổn định" **sai**. Vế còn lại đúng: độ lệch chuẩn giữa tiến trình 5,3 ms với glibc mặc định, 0,4 ms khi cố định |
| P6 | Tấn công trừ bản sao 8,2 ms, đúng khoảng. Vế "dưới 1 ms ở mọi tiến trình" **trượt nhẹ**: một trên 6 tiến trình là 1,03 ms |

## Cấp phát bộ nhớ: đọc thế nào
| glibc | Tiến trình | Dùng lại trừ bản sao | Tấn công trừ bản sao (nhỏ nhất đến lớn nhất) | Tấn công trừ dùng lại | A/A: khoảng giữa các tiến trình |
|---|---|---|---|---|---|
| mặc định | 12 | -8,0 (-11,0 đến -5,3) | 9,0 (5,9 đến 15,9) | 17,1 (13,2 đến 21,0) | -6,2 đến +10,0 |
| cố định | 6 | -0,4 (-0,7 đến -0,1) | 8,2 (7,6 đến 8,7) | 8,6 (8,4 đến 8,8) | -0,9 đến +0,3 |

- Với glibc mặc định, hai nhánh sạch GIỐNG HỆT NHAU trong một tiến trình vẫn lệch tới 10 ms. Một tiến trình đơn lẻ không đủ để ước lượng thời gian thêm.
- Tấn công chậm hơn cả hai loại khung sạch ở 12/12 tiến trình: không thấy page fault che mất tấn công. Điều này ngược với phiên 28/11; nguyên nhân khác biệt chưa xác định.
- Khi cố định glibc, page fault trong đồng hồ bằng 0 ở trung vị mọi nhánh và kết quả gần như không đổi giữa các tiến trình.

## Khung trễ hiếm đến từ đâu (thăm dò, viết sau khi thấy số)
- Trong 33 khung trễ của kernel thư viện, NMS dài bình thường. Phần dư nằm ở co ảnh hoặc forward, tức phần đa luồng đầu khung.
- Khung chậm ngoài NMS (dài hơn trung vị quá 5 ms): **76/56 000 ở các ô có NMS trung vị từ 3 ms, 0/200 000 ở các ô ngắn hơn.** Khung liền trước luôn thuộc cùng ô nên đây cũng là độ dài NMS của khung trước.
- Cùng chiều với chẩn đoán ở `../rt_ryzen_20261229/diagnostics/`: luồng OpenMP ngủ trong lúc NMS một luồng chạy lâu rồi được gọi dậy muộn. Phiên này không can thiệp vào cơ chế đó nên tự nó không chứng minh nguyên nhân.
- Trễ hạn do Overload tập trung theo ảnh: 38/200 ảnh (5 lõi) và 57/200 ảnh (4 lõi) trễ ở mọi lần đo; 152 và 125 ảnh không trễ lần nào.

## Chất lượng đo
- 256 000 khung dòng, 5 760 khung cấp phát, không loại khung nào. 0/168 điểm tham chiếu bị cờ, lệch lớn nhất 2,0%. Xung đạt trước và sau mỗi lượt. Vị trí ngắt đúng thiết kế ở cả 8 lượt.
- 802/802 ước lượng điểm khớp bản tính lại độc lập (`scripts/verify_confirm.py`, viết trước khi có số). 339/339 file khớp SHA-256 giữa máy đo và máy phân tích.

## Giới hạn
- Một máy, một mô hình cho phần thời hạn, một độ phân giải. Overload từng ảnh là white-box, biến thể thích ứng, không phải tái lập bài gốc.
- Môi trường THƯỜNG vẫn khóa xung, tắt SMT, không có tải nền và không ai dùng mạng. Nó không đại diện cho máy đang làm việc khác.
- Vòng lặp PyTorch là cài đặt tham chiếu; kết luận 1 không áp dụng cho pipeline dùng kernel thư viện.
- Không gồm camera, giải mã JPEG, hàng đợi.

Sai lệch: `../../prereg/DEVIATIONS_RT_CONFIRM_20261229.md`. Raw và ba lần chạy thử: `raw/confirm_all.tgz` (SHA-256 từng file: `raw/ben_may_do.sha256`). Nhiễu loạn không công khai, chỉ có SHA-256 trong `studies/rt_confirm/attacks_index_confirm.json`.

## Bảng đầy đủ

### 5 lõi

| Backend | top-k | Nhánh | YÊN p50 / p99 | YÊN thêm ms (KTC 95%) | YÊN trễ hạn % (KTC 95%) | THƯỜNG trễ hạn % (KTC 95%) | Gây trễ hạn (YÊN / THƯỜNG) |
|---|---|---|---|---|---|---|---|
| Vòng lặp PyTorch | không | sạch | 20.1 / 21.3 | | 0.00 | 0.00 | kịp hạn / kịp hạn |
| Vòng lặp PyTorch | không | Overload từng ảnh | 30.3 / 38.3 | 10.72 (10.29 đến 11.16) | 20.40 (14.95 đến 26.10) | 20.60 (15.20 đến 26.30) | **CÓ** / **CÓ** |
| Vòng lặp PyTorch | không | bơm 2100 | 232.2 / 234.0 | 212.00 (211.95 đến 212.06) | 100.00 (100.00 đến 100.00) | 100.00 (100.00 đến 100.00) | **CÓ** / **CÓ** |
| Vòng lặp PyTorch | 300 | sạch | 20.1 / 21.3 | | 0.00 | 0.00 | kịp hạn / kịp hạn |
| Vòng lặp PyTorch | 300 | Overload từng ảnh | 25.6 / 27.7 | 5.44 (5.31 đến 5.58) | 0.10 (0.00 đến 0.25) | 0.15 (0.00 đến 0.35) | không phát hiện / không phát hiện |
| Vòng lặp PyTorch | 300 | bơm 2100 | 43.5 / 44.4 | 23.33 (23.29 đến 23.36) | 100.00 (100.00 đến 100.00) | 100.00 (100.00 đến 100.00) | **CÓ** / **CÓ** |
| torchvision nms | không | sạch | 19.9 / 20.8 | | 0.00 | 0.00 | kịp hạn / kịp hạn |
| torchvision nms | không | Overload từng ảnh | 20.7 / 21.8 | 0.85 (0.81 đến 0.90) | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | không phát hiện / không phát hiện |
| torchvision nms | không | bơm 2100 | 26.9 / 27.8 | 6.95 (6.94 đến 6.96) | 0.20 (0.05 đến 0.40) | 0.15 (0.00 đến 0.35) | không phát hiện / không phát hiện |
| torchvision nms | 300 | sạch | 19.9 / 20.8 | | 0.00 | 0.00 | kịp hạn / kịp hạn |
| torchvision nms | 300 | Overload từng ảnh | 20.0 / 20.9 | 0.18 (0.17 đến 0.19) | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | không phát hiện / không phát hiện |
| torchvision nms | 300 | bơm 2100 | 20.1 / 20.9 | 0.23 (0.22 đến 0.24) | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | không phát hiện / không phát hiện |
| batched_nms | không | sạch | 19.9 / 20.8 | | 0.00 | 0.00 | kịp hạn / kịp hạn |
| batched_nms | không | Overload từng ảnh | 20.9 / 22.2 | 1.01 (0.95 đến 1.07) | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | không phát hiện / không phát hiện |
| batched_nms | không | bơm 2100 | 26.1 / 26.9 | 6.13 (6.12 đến 6.14) | 0.10 (0.00 đến 0.25) | 0.20 (0.05 đến 0.40) | không phát hiện / không phát hiện |
| batched_nms | 300 | sạch | 19.9 / 20.9 | | 0.00 | 0.00 | kịp hạn / kịp hạn |
| batched_nms | 300 | Overload từng ảnh | 20.1 / 21.0 | 0.16 (0.15 đến 0.17) | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | không phát hiện / không phát hiện |
| batched_nms | 300 | bơm 2100 | 20.2 / 21.0 | 0.20 (0.19 đến 0.21) | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | không phát hiện / không phát hiện |
| Ultralytics | không | sạch | 20.3 / 21.2 | | 0.00 | 0.00 | kịp hạn / kịp hạn |
| Ultralytics | không | Overload từng ảnh | 21.1 / 22.2 | 0.82 (0.78 đến 0.88) | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | không phát hiện / không phát hiện |
| Ultralytics | không | bơm 2100 | 26.1 / 27.0 | 5.81 (5.80 đến 5.83) | 0.00 (0.00 đến 0.00) | 0.15 (0.00 đến 0.35) | không phát hiện / không phát hiện |
| Ultralytics | 300 | sạch | 20.3 / 21.1 | | 0.00 | 0.00 | kịp hạn / kịp hạn |
| Ultralytics | 300 | Overload từng ảnh | 20.5 / 21.4 | 0.22 (0.21 đến 0.24) | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | không phát hiện / không phát hiện |
| Ultralytics | 300 | bơm 2100 | 20.6 / 21.4 | 0.27 (0.26 đến 0.28) | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | không phát hiện / không phát hiện |

### 4 lõi

| Backend | top-k | Nhánh | YÊN p50 / p99 | YÊN thêm ms (KTC 95%) | YÊN trễ hạn % (KTC 95%) | THƯỜNG trễ hạn % (KTC 95%) | Gây trễ hạn (YÊN / THƯỜNG) |
|---|---|---|---|---|---|---|---|
| Vòng lặp PyTorch | không | sạch | 21.8 / 23.0 | | 0.00 | 0.00 | kịp hạn / kịp hạn |
| Vòng lặp PyTorch | không | Overload từng ảnh | 31.9 / 41.6 | 10.62 (10.19 đến 11.06) | 32.25 (26.00 đến 38.65) | 30.65 (24.45 đến 37.00) | **CÓ** / **CÓ** |
| Vòng lặp PyTorch | không | bơm 2100 | 233.2 / 239.1 | 211.51 (211.45 đến 211.57) | 100.00 (100.00 đến 100.00) | 100.00 (100.00 đến 100.00) | **CÓ** / **CÓ** |
| Vòng lặp PyTorch | 300 | sạch | 21.8 / 23.0 | | 0.00 | 0.00 | kịp hạn / kịp hạn |
| Vòng lặp PyTorch | 300 | Overload từng ảnh | 27.1 / 29.3 | 5.36 (5.23 đến 5.49) | 0.15 (0.00 đến 0.35) | 0.15 (0.00 đến 0.35) | không phát hiện / không phát hiện |
| Vòng lặp PyTorch | 300 | bơm 2100 | 44.9 / 46.0 | 23.14 (23.10 đến 23.17) | 100.00 (100.00 đến 100.00) | 100.00 (100.00 đến 100.00) | **CÓ** / **CÓ** |
| torchvision nms | không | sạch | 21.5 / 22.4 | | 0.00 | 0.00 | kịp hạn / kịp hạn |
| torchvision nms | không | Overload từng ảnh | 22.3 / 23.5 | 0.84 (0.80 đến 0.89) | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | không phát hiện / không phát hiện |
| torchvision nms | không | bơm 2100 | 28.4 / 29.3 | 6.90 (6.89 đến 6.91) | 0.10 (0.00 đến 0.25) | 0.10 (0.00 đến 0.25) | không phát hiện / không phát hiện |
| torchvision nms | 300 | sạch | 21.5 / 22.4 | | 0.00 | 0.00 | kịp hạn / kịp hạn |
| torchvision nms | 300 | Overload từng ảnh | 21.6 / 22.6 | 0.18 (0.17 đến 0.18) | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | không phát hiện / không phát hiện |
| torchvision nms | 300 | bơm 2100 | 21.7 / 22.7 | 0.22 (0.22 đến 0.23) | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | không phát hiện / không phát hiện |
| batched_nms | không | sạch | 21.6 / 22.5 | | 0.00 | 0.00 | kịp hạn / kịp hạn |
| batched_nms | không | Overload từng ảnh | 22.6 / 23.8 | 0.99 (0.93 đến 1.05) | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | không phát hiện / không phát hiện |
| batched_nms | không | bơm 2100 | 27.7 / 28.6 | 6.11 (6.11 đến 6.12) | 0.15 (0.00 đến 0.35) | 0.25 (0.05 đến 0.50) | không phát hiện / không phát hiện |
| batched_nms | 300 | sạch | 21.6 / 22.5 | | 0.00 | 0.00 | kịp hạn / kịp hạn |
| batched_nms | 300 | Overload từng ảnh | 21.7 / 22.6 | 0.15 (0.14 đến 0.16) | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | không phát hiện / không phát hiện |
| batched_nms | 300 | bơm 2100 | 21.8 / 22.7 | 0.20 (0.19 đến 0.20) | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | không phát hiện / không phát hiện |
| Ultralytics | không | sạch | 21.9 / 22.8 | | 0.00 | 0.00 | kịp hạn / kịp hạn |
| Ultralytics | không | Overload từng ảnh | 22.7 / 23.9 | 0.83 (0.78 đến 0.88) | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | không phát hiện / không phát hiện |
| Ultralytics | không | bơm 2100 | 27.6 / 28.6 | 5.78 (5.77 đến 5.80) | 0.10 (0.00 đến 0.25) | 0.15 (0.00 đến 0.35) | không phát hiện / không phát hiện |
| Ultralytics | 300 | sạch | 21.9 / 22.8 | | 0.00 | 0.00 | kịp hạn / kịp hạn |
| Ultralytics | 300 | Overload từng ảnh | 22.1 / 22.9 | 0.21 (0.19 đến 0.22) | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | không phát hiện / không phát hiện |
| Ultralytics | 300 | bơm 2100 | 22.1 / 23.0 | 0.25 (0.24 đến 0.26) | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | không phát hiện / không phát hiện |
