# Phiên mở rộng trên Ryzen: mô hình thứ hai, camera giả lập, bộ cấp phát (30/12/2026)

Đăng ký trước: tag `prereg-ext-ryzen-20261230` (71335a1); mô hình cơ chế: tag `prereg-co-che-20261230` (21d9899). Cả hai đẩy công khai trước khi mở số. Ryzen 5 5500 khóa 3,6 GHz. "Không phát hiện" không có nghĩa là an toàn.

## Kết luận theo luật đã đăng ký

1. **YOLOv5s ở 30 FPS: cả ba kernel thư viện cũng bị trễ hạn khi không cap.** Đây là điểm khác với YOLOv8n, nơi kernel thư viện không bị. Khung sạch kịp hạn ở mọi ô (nhiều nhất 0,03% trễ).

   | YOLOv5s 320 px, 5 lõi, hạn 33,3 ms | Overload từng ảnh, không cap | Overload, top-300 | Bơm 6300 hộp, không cap |
   |---|---|---|---|
   | Vòng lặp PyTorch | **100%** | **95,4%** (92,6 đến 97,7) | **100%** |
   | torchvision `nms` | **68,2%** (62,2 đến 74,2) | 0% | **100%** |
   | `batched_nms` | **41,8%** (35,4 đến 48,3) | 0% | **100%** |
   | NMS của Ultralytics | **72,2%** (66,3 đến 77,8) | 0% | **100%** |

   Phải nêu kèm: khung sạch đã mất khoảng 29 ms nên chỉ còn dư khoảng 4 ms. Tấn công chỉ thêm 4,1 đến 5,1 ms ở kernel thư viện.

2. **Trễ hạn đoán được từ khối lượng công việc.** Con số viết ra trước khi mở dữ liệu cho `nms` là 68,1% trễ; đo được 68,2%. Trùng sát như vậy có phần may mắn: khi dùng khung sạch cùng phiên, mô hình đoán cao hơn 6 đến 7 điểm.

   | Luật | Kết quả |
   |---|---|
   | M2: vòng lặp, sai số NMS từng ảnh <= 10% | **đạt**: 1,4% và 0,9% |
   | M3: tỷ lệ trễ của vòng lặp lệch <= 5 điểm, đúng >= 95% số ảnh | **đạt**: không cap 100/100%; top-300 đoán 90,8 và 94,2%, đo 94,4 và 96,3%; đúng 193 và 196/200 ảnh |
   | M4: `nms`, có hiệu chỉnh, lệch <= 10 điểm | **đạt**: đoán 72,7 và 76,9%, đo 65,4 và 71,1% |
   | M4, KHÔNG hiệu chỉnh | đoán 8,6 và 18,2%: sai xa. Phần hiệu chỉnh là thực nghiệm, nguyên nhân chưa rõ |
   | M5: Overload dưới 10% trường hợp xấu nhất | **đạt**: số cặp 2,0%; thời gian NMS 3,5% (vòng lặp), 7,6 đến 7,9% (`nms`) |
   | M1 (kiến trúc ARM) | chưa có, chờ phiên trên điện thoại |

   Chỗ mô hình kém: bơm 6300 hộp trên vòng lặp đoán cao hơn đo khoảng 9%; NMS của ảnh sạch bị đoán thấp hơn (dưới 0,1 ms, không ảnh hưởng hạn).
   M5 không áp dụng cho `batched_nms`: ở đó Overload đạt khoảng 45% thời gian khi bơm đầy, vì hộp bơm được chia đều cho 80 lớp.

3. **Theo nhịp camera thật, tấn công nặng hơn so với đo nối đuôi,** vì một khung trễ kéo khung sau trễ theo.

   | Khung hỏng khi bị Overload, không cap | Đo nối đuôi | Nhịp camera | Trong đó: khung tự nó kịp nhưng bị khung trước kéo trễ |
   |---|---|---|---|
   | YOLOv8n, 5 lõi, vòng lặp | 20,4% | **51,2%** (45,9 đến 55,9) | 22,1% |
   | YOLOv8n, 4 lõi, vòng lặp | 32,3% | **89,7%** (84,6 đến 94,4) | 39,7% |
   | YOLOv8n, kernel thư viện | 0% | không phát hiện (0 đến 0,3%) | |
   | YOLOv5s, 5 lõi, `nms` | 68,2% | **99,9%** (99,7 đến 100) | 9,3% |

   Cột cuối tính trên số khung đã xử lý (không gồm khung bị bỏ), thăm dò sau khi có số. Thời gian của chính khung ở nhịp camera cũng dài hơn đo nối đuôi (29,1% so với 20,4% khung tự nó trễ ở YOLOv8n, 5 lõi); có thể vì máy vừa ngủ chờ khung, chưa kiểm.
   YOLOv5s ở 30 FPS: vòng lặp và `batched_nms` không cap, NMS của Ultralytics top-300 có nhánh sạch vượt 1% (1,2 đến 2,7%) nên theo luật ghi **không kết luận được** cho ba cấu hình này. Vòng lặp top-300 thì kết luận được: 100% khung hỏng khi bị Overload, khung sạch 0,2%.
   Hạ xuống 15 FPS (66,7 ms): Overload không còn gây hỏng khung ở kernel thư viện (0%), nhưng vòng lặp vẫn hỏng 67,0% (56,0 đến 78,3), và bơm 6300 hộp vẫn làm hỏng 100% ở `nms` và Ultralytics.

4. **Bộ cấp phát bộ nhớ: page fault làm chậm forward, còn nhánh nào chịu thì tùy lịch sử của từng tiến trình.** Cả năm luật đọc:

   | | Kết quả |
   |---|---|
   | A1. Hệ số ổn định | **đạt**: 2,22 ms trên 1000 page fault, r = 0,987 |
   | A2. Chiều phụ thuộc lịch sử | **đạt**: nhánh tấn công nhiều page fault hơn ở 4/10 tiến trình, ít hơn ở 6/10 |
   | A3. Cố định glibc | **đạt**: 0% lần gọi có page fault, tấn công chậm hơn ở 5/5 tiến trình (6,0 đến 12,5 ms) |
   | A4. Trừ phần page fault thì các tiến trình đồng đều hơn | **đạt**: độ lệch chuẩn từ 5,1 xuống 3,1 ms |
   | A5. Lặp lại đúng thứ tự ngày 28/11 | **không tất định**: chỉ 22/36 và 21/36 đơn vị cùng mức |

   Với glibc mặc định, thời gian thêm đo được dao động từ 0,4 đến 14,3 ms tùy tiến trình. Vì vậy câu "page fault rơi vào nhánh sạch và che mất tấn công" chỉ mô tả một tiến trình, **không phải quy luật**. Đo nghiêm túc phải cố định glibc hoặc chạy nhiều tiến trình.

## Đối chiếu dự đoán
- Phần B đúng cả ba vế. Dự đoán này không mù, vì đã thấy thời gian ở lần thử công cụ.
- Phần C đúng: tỷ lệ hỏng ở YOLOv8n cao hơn 20,4% và 32,3%; kernel thư viện trên YOLOv8n không phát hiện. Ô cao nhất là `nms` với 2100 hộp bơm, 4 lõi: 1,5% (0,3 đến 3,2), chưa vượt ngưỡng của luật.
- Phần A: A1 đến A4 đúng; A5 đã ghi trước là không chắc.

## Chất lượng đo
- 23 bước, 0 điểm tham chiếu bị cờ (lệch lớn nhất 2,7%), xung và vị trí ngắt đạt trước và sau mỗi bước. 213/213 file khớp SHA-256 giữa hai máy.
- Kiểm lại độc lập: `studies/ext_20261230/kiem_doc_lap.py` 293 số, `studies/co_che_20261230/kiem_du_bao.py` 32 số, lệch 0.
- Hai lượt YOLOv5s: `v5s_1` 65,4%, `v5s_2` 71,1% cho `nms` không cap. Lượt sau chậm hơn nhẹ; nguyên nhân chưa xác định.
- Sai lệch: `../../prereg/DEVIATIONS_EXT_RYZEN_20261230.md`.

## Giới hạn
Một máy x86; nhiễu loạn white-box tạo riêng cho từng ảnh; camera là giả lập, không gồm giải mã hình và truyền dữ liệu; YOLOv5s ở 30 FPS vốn đã sát hạn. Nhiễu loạn không công khai, chỉ có SHA-256.

## Tái lập
`raw/ext-01.tgz` là toàn bộ phiên. Lệnh ở đầu mỗi file trong `studies/ext_20261230/` và `studies/co_che_20261230/`.
