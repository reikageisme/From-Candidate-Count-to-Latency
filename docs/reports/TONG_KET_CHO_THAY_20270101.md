# Tổng kết số liệu để viết lại bài (01/01/2027)

Gửi thầy Nam. Bản này gộp các phiên đo mới từ 29/12/2026 đến 01/01/2027. Mỗi dòng có chỉ tới file nguồn trong `sponge-sim/results/`. Nhóm chưa sửa bản thảo.

## Kết luận ngắn
1. **Có cấu hình kịp hạn khi sạch, và tấn công làm nó trễ hạn**, trên cả Ryzen (30 FPS) và ARM (10 FPS), khi NMS là vòng lặp PyTorch không giới hạn số hộp.
2. **Cùng ảnh bị tấn công đó, dùng `nms` của torchvision thì không phát hiện trễ hạn** với YOLOv8n, trên cả hai máy. Nhưng với YOLOv5s ở 30 FPS, nơi khung sạch chỉ còn dư khoảng 4 ms, cả kernel thư viện cũng trễ 42 đến 72%.
3. **Số ứng viên không quyết định độ trễ.** Số hộp sống sót và số cặp phải so mới quyết định. Điều này đúng trên cả x86 và ARM.
4. **Giới hạn số hộp (cap) là cách phòng thủ có cơ sở tính trước**, nhưng top-300 mặc định không đủ cho vòng lặp PyTorch.
5. **Chưa có Raspberry Pi 5.** Máy ARM ở đây là điện thoại Galaxy A36, không khóa được xung và khá nhiễu.

## Đối chiếu yêu cầu của tạp chí
| Yêu cầu | Đã có | Còn thiếu |
|---|---|---|
| Kết quả chính trên ARM nhúng, ví dụ Pi 5 | 4/6 kết quả chính lặp lại trên Galaxy A36 | Bo mạch nhúng thật. Điện thoại có thể không được coi là đủ |
| Cấu hình kịp hạn khi sạch | Ryzen 30 FPS, 4 và 5 lõi; A36 10 FPS, 4 lõi | A36 chỉ có một lượt đo tốt |
| Độ trễ đuôi và tỷ lệ trễ hạn | p50, p95, p99, tỷ lệ trễ kèm khoảng tin cậy, cả hai máy | |
| Jetson | Chưa có | |

## Bảng chính có thể đưa vào bài
YOLOv8n 320 px, 200 ảnh, nhiễu loạn Overload tối ưu riêng từng ảnh. Số là tỷ lệ khung trễ hạn.

| | Ryzen 5 5500, 5 lõi, 33,3 ms | Ryzen, 4 lõi, 33,3 ms | A36, 4 lõi lớn, 100 ms |
|---|---|---|---|
| Khung sạch | 0% | 0% | 0,25 đến 0,50% |
| Vòng lặp PyTorch, không cap | **20,4%** (15,0 đến 26,1) | **32,3%** (26,0 đến 38,7) | **57,0%** (50,5 đến 63,4) |
| Vòng lặp PyTorch, top-300 | 0,10 đến 0,15% (cả hai mức lõi) | | 1,1% (0,1 đến 2,5), không phát hiện |
| torchvision `nms`, không cap | 0% | 0% | 0,7% (0,1 đến 1,6), không phát hiện |
| Vòng lặp, top-300, bơm hộp rời nhau | 100% | 100% | 100% |

Nguồn: `rt_confirm_20261229/README.md` (máy yên), `arm_a36_20261230/README.md`. Ryzen chạy forward bằng PyTorch, A36 bằng ONNX Runtime: **không so mili giây hay phần trăm giữa hai máy**, chỉ so chiều và phán quyết.

## Kết quả nào lặp lại trên ARM
| Kết quả | A36 |
|---|---|
| NMS chậm dần theo số ứng viên ở cả 12 tổ hợp | lặp lại |
| Mức chậm tùy cách cài và cách xếp hộp, chênh hơn 100 lần | lặp lại (853 lần; Ryzen 594 lần) |
| Top-300 giảm thời gian NMS ở cả 12 tổ hợp | lặp lại |
| Dồn hộp vào một lớp làm `batched_nms` chậm hơn | lặp lại (17,1 lần; Ryzen 17,0 lần) |
| Tấn công toàn ảnh làm chậm YOLOv5s 640 px (Ryzen: thêm 3,0 đến 4,1%) | **không lặp lại**: máy chỉ phát hiện được từ 4,4% trở lên. Riêng phần NMS vẫn tăng 8,8 đến 13,6 ms |
| Thêm lõi làm tấn công nặng hơn tương đối | **không đánh giá được**: Android dừng bước đo hai lần |

## Các kết quả mới khác trên Ryzen
- **YOLOv5s, 30 FPS, không cap:** trễ 68,2% với `nms`, 41,8% với `batched_nms`, 72,2% với NMS của Ultralytics. Top-300 đưa cả ba về 0%. (`ext_ryzen_20261230`)
- **Nhịp camera giả lập làm tấn công nặng hơn:** YOLOv8n, vòng lặp không cap, 20,4% thành 51,2% (5 lõi), 32,3% thành 89,7% (4 lõi), vì khung trễ kéo khung sau trễ theo. (`ext_ryzen_20261230`)
- **Ngưỡng cap tính trước được:** mô hình đoán mức cap làm trễ 50% là 176 và 156; đo được 179,2 và 159,3. (`cap_ryzen_20261230`)
- **Mô hình trên ARM chỉ đúng một phần:** đoán đúng chi phí NMS (R2 từ 0,99), nhưng tỷ lệ trễ của vòng lặp không cap đoán 43,8% trong khi đo 57,0%, không đạt luật đã đăng ký. (`arm_a36_20261230`)
- **Cấp phát bộ nhớ:** với glibc mặc định, kết quả một tiến trình đơn lẻ lệch tới 10 ms ngay cả giữa hai nhánh sạch. Câu cũ "page fault che mất tấn công" không phải quy luật và nên bỏ. (`rt_confirm_20261229`, `ext_ryzen_20261230`)

## Câu tiếng Anh thầy có thể dùng
- "On both platforms, a configuration that met its deadline on clean input missed it under per-image Overload perturbations when NMS was an uncapped Python-level PyTorch loop: 20.4% of frames on the Ryzen (5 cores, 30 FPS) and 57.0% on the Arm phone (4 cores, 10 FPS)."
- "With torchvision's compiled NMS, the same perturbed images caused no detected increase in deadline misses for YOLOv8n under our preregistered rule. This is not evidence of safety: for YOLOv5s at 30 FPS, where clean slack was about 4 ms, compiled kernels also missed 42–72% of deadlines when uncapped."
- "NMS cost was explained by the number of surviving boxes and pairwise comparisons, not by the candidate count alone (log R² of at least 0.99 versus 0.28–0.57 on the Arm phone)."
- "The end-to-end slowdown of image-wide attacks on YOLOv5s at 640 px was not replicated on the phone, whose minimum detectable effect (4.4–4.6%) exceeded the effect measured on the Ryzen (3.0–4.1%)."

## Không nên viết
- "An toàn", "miễn nhiễm" hay "tương đương" cho kernel thư viện. Chỉ viết "không phát hiện theo luật đã đăng ký".
- Gọi A36 là Raspberry Pi hay bo mạch nhúng. Viết: "a mobile Arm SoC (Snapdragon 6 Gen 3) running Ubuntu in proot on Android, without clock locking".
- "Tấn công không ảnh hưởng ARM" từ kết quả YOLOv5s 640 px. Phép đo ở đó không đủ nhạy.
- Kết luận ở nhịp camera trên A36. Khung sạch đã hỏng 6,0 đến 15,4% nên không phán quyết được.

## Hạn chế bắt buộc nêu cho phần ARM
Không khóa được xung; 20/21 điểm tham chiếu của phiên thời hạn lệch quá 3%, lớn nhất 19,3%; hai lượt đo khác bị loại theo luật chốt trước khi mở số, và trong cả hai lượt đó khung sạch cũng không kịp hạn; chỉ một lượt hợp lệ; một máy.

## Thông tin máy và phiên bản
| | Ryzen | ARM |
|---|---|---|
| CPU | Ryzen 5 5500, khóa 3,6 GHz | SM6475: 4 Cortex-A78 và 4 A55, xung do Android đặt (trung vị 2,05 đến 2,40 GHz trên CPU 7) |
| Hệ điều hành | Xubuntu 24.04 chạy từ USB | Android, Ubuntu proot trong Termux, glibc 2.43 |
| Thư viện | torch 2.13.0, torchvision 0.28.0, ultralytics 8.4.90, numpy 2.5.0 | như Ryzen, thêm ONNX Runtime 1.32.0 |
| Mã đo | tag `prereg-rt-confirm-20261229`, `prereg-ext-ryzen-20261230`, `prereg-cap-20261230` | tag `prereg-arm-a36-20261230` |
| Dữ liệu thô | `raw/` trong từng thư mục kết quả | `a36-full-01`, `-02`, `-03` (gồm cả phiên bị loại) |
| Sai lệch | `sponge-sim/prereg/DEVIATIONS_*` cùng tên | `DEVIATIONS_ARM_A36_20261230.md`, 9 mục |
