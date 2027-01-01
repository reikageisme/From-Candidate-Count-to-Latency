# Lặp lại kết quả chính trên ARM và thời hạn 10 FPS: Galaxy A36 (đo 30/12/2026 đến 01/01/2027)

Đăng ký trước: tag `prereg-arm-a36-20261230` và `prereg-co-che-20261230`. Snapdragon 6 Gen 3 (SM6475), Ubuntu proot trên Termux, không root nên **không khóa được xung**. Đây là SoC di động, không phải bo mạch nhúng. "Không phát hiện" không có nghĩa là an toàn.

Kết luận chính chỉ dùng bước đo lúc máy được xác nhận để yên: tám bước của `a36-full-03` và `e9mc_4` của `a36-full-02`. Luật này commit trước khi mở số (4c95bd6, DEVIATIONS mục 7 và 8).

## Kết quả theo luật đã đăng ký

| Luật | Ryzen | A36 |
|---|---|---|
| P1. NMS chậm dần theo số ứng viên, đủ 12 tổ hợp cách cài và hình học | đạt 12/12 | **lặp lại**, 12/12 |
| P2. Cách cài và hình học quyết định mức tăng (chênh ít nhất 100 lần) | 594 lần | **lặp lại**, 853 lần (từ 2,3 đến 1931 lần) |
| P3. Top-300 giảm thời gian NMS | đạt 12/12 | **lặp lại**, 12/12 |
| P4. Dồn một lớp làm `batched_nms` chậm hơn 2 lần | 17,0 lần | **lặp lại**, 17,1 lần |
| P5. Tấn công toàn ảnh, YOLOv5s 640 px, 1 lõi: chậm vượt mức nhiễu ở ít nhất 5/6 ô | 6/6 ô, thêm 3,0 đến 4,1% | **không lặp lại**, 0/6 ô. Mức phát hiện được là 4,4 đến 4,6%, lớn hơn hiệu ứng ở Ryzen |
| P6. Từ 1 lên 4 lõi, mức tăng tương đối lớn hơn | 6/6 ô | **không đánh giá được**: bước đo bị Android dừng hai lần |
| M1. Khối lượng công việc giải thích chi phí NMS, số ứng viên thì không | | **đạt**: R2 0,999 và 0,994; chỉ dùng số ứng viên 0,28 và 0,57 |
| M2. Đoán thời gian NMS từng ảnh của vòng lặp, sai <= 10% | đạt | **đạt**: 7,0% |
| M3. Đoán tỷ lệ trễ của vòng lặp, lệch <= 5 điểm và đúng >= 95% ảnh | đạt | **không đạt**: không cap đoán 43,8%, đo 57,0%, đúng 165/200 ảnh. Top-300 thì đạt (0,9% so với 1,1%; 198/200) |
| M4. Đoán tỷ lệ trễ của `nms`, lệch <= 10 điểm | đạt | **đạt** nhưng ít thông tin: gần như không có khung trễ (0,5% so với 0,7%), và sai số NMS từng ảnh tới 51,5% |
| M5. Overload dưới 10% trường hợp xấu nhất | đạt | **đạt**: số cặp 2,6%; thời gian NMS 4,9% (vòng lặp), 6,5% (`nms`) |

Trên 492 ô chung của lưới NMS, thứ hạng hai máy gần trùng (Spearman 0,986); A36 chậm hơn 2,8 lần ở trung vị.

## Thời hạn thực: YOLOv8n 320 px, ONNX Runtime, 4 lõi lớn, 10 FPS (100 ms), 200 ảnh

Đo nối đuôi (`seq_1`, 16 000 khung):

| NMS | Cap | Nhánh | p50 | p95 | p99 | Trễ hạn (KTC 95%) | Phán quyết |
|---|---|---|---|---|---|---|---|
| Vòng lặp PyTorch | không | sạch | 68,7 | 75,2 | 82,0 | 0,25% | kịp hạn |
| | | Overload từng ảnh | 102,4 | 122,3 | 131,9 | **57,0%** (50,5 đến 63,4) | **gây trễ hạn** |
| | | bơm 2100 hộp | 736,9 | 794,7 | 823,9 | **100%** | **gây trễ hạn** |
| Vòng lặp PyTorch | 300 | sạch | 68,6 | 75,9 | 81,1 | 0,25% | kịp hạn |
| | | Overload từng ảnh | 86,9 | 95,2 | 100,7 | 1,1% (0,1 đến 2,5) | không phát hiện |
| | | bơm 2100 hộp | 143,1 | 156,0 | 167,6 | **100%** | **gây trễ hạn** |
| torchvision `nms` | không | sạch | 67,9 | 75,2 | 85,0 | 0,50% | kịp hạn |
| | | Overload từng ảnh | 68,6 | 75,7 | 88,7 | 0,7% (0,1 đến 1,6) | không phát hiện |
| | | bơm 2100 hộp | 84,1 | 92,8 | 102,9 | 1,5% (0,5 đến 2,9) | không phát hiện |
| torchvision `nms` | 300 | sạch | 68,1 | 74,8 | 81,7 | 0,35% | kịp hạn |
| | | Overload từng ảnh | 68,1 | 75,8 | 86,4 | 0,7% (0 đến 1,8) | không phát hiện |
| | | bơm 2100 hộp | 68,4 | 75,3 | 84,9 | 0,8% (0,1 đến 2,0) | không phát hiện |

- Trễ hạn tập trung theo ảnh: 103/200 ảnh trễ ở cả 5 lần đo, 67/200 ảnh không trễ lần nào (vòng lặp không cap, Overload).
- **Đổi cách cài NMS quan trọng hơn số ứng viên**: cùng những ảnh bị tấn công đó, trung vị 1174 ứng viên, thời gian thêm là 34,6 ms ở vòng lặp và 0,6 ms ở `nms`.

**Nhịp camera 10 FPS (`paced_1`): không kết luận được.** Khung sạch đã hỏng 6,0 đến 15,4%, vượt ngưỡng 1%, nên luật không cho phán quyết về tấn công. Cấu hình kịp hạn khi chạy nối đuôi nhưng không kịp ở nhịp camera: forward trung vị dài ra từ 62 lên 74 đến 75 ms. Có thể do máy hạ xung trong lúc chờ khung, chưa kiểm. Ở vòng lặp không cap, tỷ lệ hỏng là 10,5% khi sạch và 91,1% khi bị Overload; chỉ đọc như mô tả.

## Phần không có kết luận
- **Page fault (Phần 2):** chỉ một tiến trình hợp lệ. Chín tiến trình ở `alloc_mota.json` chỉ là mô tả. Đáng chú ý: cố định glibc KHÔNG đưa page fault về gần 0 trên máy này, khác Ryzen. Vì vậy các ô "glibc cố định" trên A36 không tương đương về điều kiện với Ryzen.
- **P6, thăm dò trên 19 ảnh đủ dòng:** mức tăng ở 4 lõi lớn hơn ở 3/6 ô, cả hai lần chạy. Trên máy này PyTorch 4 lõi còn chậm hơn 1 lõi khi bơm 0 ứng viên (192 so với 133 ms ở 320 px, hai phiên khác đêm), nên giả định "thêm lõi làm forward ngắn lại" không đúng ở đây.
- **P5:** phần NMS đo riêng vẫn tăng 8,8 đến 13,6 ms khi bị tấn công, cùng cỡ với Ryzen (7,4 đến 11,0 ms). Cái mất đi là khả năng thấy nó trong tổng 841 đến 843 ms của một máy nhiễu. Không được đọc là "tấn công vô hại trên ARM".

## Bơm ứng viên vào cả pipeline (E9, mô tả, trung bình 20 ảnh, hộp rời, không cap)
Tỷ số so với 0 ứng viên khi bơm 2100 hộp: vòng lặp 5,95 lần (A36, 1 lõi) và 6,50 lần (Ryzen, 1 lõi); `nms` 1,09 và 1,18 lần. Với top-300, vòng lặp còn 1,55 và 1,61 lần.

## Độ nhạy: các bước bị loại của `a36-full-02`
- P1 đến P5 và M1 cho cùng phán quyết.
- `seq_1` và `seq_2` bị loại: khung sạch trễ 19,4 đến 23,6% và 3,8 đến 6,3%, nên theo luật không phán quyết được. `seq_2` chỉ bắt đầu sớm hơn mốc giờ vài phút và chạy vào đêm, nhưng vẫn kém xa `seq_1` hợp lệ. **Kết luận kịp hạn 10 FPS vì vậy chỉ dựa trên một lượt đo tốt**, cùng phiên hiệu chuẩn (0/480 khung trễ). Hướng của tấn công thì giống nhau ở cả ba lượt.

## Chất lượng đo, phải nêu trong bài
- **Trôi nhiều:** 20/21 điểm tham chiếu của `seq_1` lệch quá 3% so với điểm đầu, lớn nhất 19,3%. Các bước khác cũng trôi; riêng e1nc1l ổn định (0,5%). So với Ryzen: 0 điểm bị cờ.
- Cờ xung bật ở mọi bước. Xung trung vị 2,05 đến 2,40 GHz, CPU cao nhất 79,7 °C ở các bước của `a36-full-03`. Không so mili giây tuyệt đối giữa hai máy.
- Phần đoạn sạch so với sạch của `seq_1` lệch dưới 0,2% ở trung vị, vì hai nhánh chạy xen kẽ.
- Tính lại độc lập: 55 số (P1 đến P5), 24 số (thời hạn), 12 số (camera), 29 số (cấp phát), 16 số (M2 đến M4); lệch 0.
- 316/316 file khớp SHA-256 giữa điện thoại và máy phân tích.

## Tái lập
Giải nén `a36-full-0{1,2,3}.raw.tgz`, rồi từ thư mục đó:
```
python <repo>/sponge-sim/studies/ext_20261230/tong_hop_a36.py . <repo>/sponge-sim/results <ra>
python <repo>/sponge-sim/studies/rt_deadline/analyze.py a36-full-03/seq_1/run <ra>/seq_1_hople.json --deadline-ms 100
python <repo>/sponge-sim/studies/ext_20261230/phan_tich_paced.py <ra>/paced_hople.json a36-full-03/paced_1/run
```
`analysis/*_hople.json`, `chinh.json` là kết quả chính; `*_loai.json`, `do_nhay.json`, `alloc_mota.json` là các bước bị loại. Sai lệch: `../../prereg/DEVIATIONS_ARM_A36_20261230.md`.
