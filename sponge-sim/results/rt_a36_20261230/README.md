# Phiên thử nhỏ trên Galaxy A36 (30/12/2026)

Đăng ký trước: tag `prereg-rt-a36-20261230`. Một điện thoại (SM6475), Ubuntu proot trên Termux, YOLOv8n 320 px FP32 gộp lớp, 50 ảnh của phiên Ryzen với đúng các nhiễu loạn đã có. **Thời hạn 200 ms (5 FPS)**, chốt từ khung sạch của 20 ảnh khác trước khi đo tấn công.

## Chất lượng đo, đọc trước
- **Cấu hình chính (1 lõi lớn): 10/10 đợt bị cờ trôi, lệch lớn nhất 6,3%.** Mọi điểm được so với điểm đầu phiên, và điểm đó đo lúc máy còn ấm (57 °C) nên chậm hơn; 19 điểm sau nằm trong -0,3 đến +2,8% quanh trung vị (nhận xét thêm sau).
  Vì mọi đợt đều bị cờ, phân tích độ nhạy "bỏ đợt bị cờ" đã đăng ký KHÔNG làm được. Xung đọc được ở mọi điểm tham chiếu là 1,9 GHz.
- Cấu hình phụ (4 lõi lớn): 2/10 đợt bị cờ, lệch lớn nhất 9,2%; xung đọc được phần lớn là 691 MHz lúc nghỉ giữa các đơn vị; A/A lệch tới 3,4%. Đọc dè dặt.
- Không lần nào phải dừng vì nhiệt (CPU cao nhất 57 °C, pin 30 °C). Ghim lõi đạt ở đầu và cuối. 112/112 ước lượng điểm khớp bản tính lại độc lập.

## Kết quả ở 200 ms, 1 lõi lớn (chính)

| Backend | top-k | Nhánh | p50 | p99 | Thêm ms (KTC 95%) | Trễ hạn % (KTC 95%) | Gây trễ hạn |
|---|---|---|---|---|---|---|---|
| Vòng lặp PyTorch | không | sạch | 131,6 | 154,3 | | 0,0 | kịp hạn |
| Vòng lặp PyTorch | không | Overload từng ảnh | 159,8 | 196,5 | 28,8 (26,1 đến 31,8) | 0,0 (0,0 đến 0,0) | không phát hiện |
| Vòng lặp PyTorch | không | bơm 2100 | 710,9 | 822,7 | 579,9 (578,5 đến 581,5) | 100 | **CÓ** |
| Vòng lặp PyTorch | 300 | sạch | 131,5 | 161,3 | | 0,2 | kịp hạn |
| Vòng lặp PyTorch | 300 | Overload từng ảnh | 144,3 | 154,8 | 11,9 (10,4 đến 13,1) | 0,0 (0,0 đến 0,0) | không phát hiện |
| Vòng lặp PyTorch | 300 | bơm 2100 | 194,2 | 233,7 | 62,6 (61,5 đến 63,6) | 6,8 (1,2 đến 14,0) | **CÓ** |
| torchvision nms | không | sạch | 130,9 | 146,1 | | 0,0 | kịp hạn |
| torchvision nms | không | Overload từng ảnh | 131,6 | 163,9 | 0,9 (0,1 đến 2,1) | 0,0 (0,0 đến 0,0) | không phát hiện |
| torchvision nms | không | bơm 2100 | 147,2 | 155,9 | 16,1 (15,7 đến 16,5) | 0,0 (0,0 đến 0,0) | không phát hiện |
| torchvision nms | 300 | sạch | 130,8 | 149,0 | | 0,0 | kịp hạn |
| torchvision nms | 300 | Overload từng ảnh | 131,1 | 156,0 | 0,7 (0,0 đến 1,7) | 0,0 (0,0 đến 0,0) | không phát hiện |
| torchvision nms | 300 | bơm 2100 | 131,4 | 141,5 | 0,4 (-0,2 đến 1,0) | 0,0 (0,0 đến 0,0) | không phát hiện |

4 lõi lớn (phụ), đủ ở `lon4.json`: chỉ bơm 2100 trên vòng lặp không cap gây trễ hạn (100%). Ô đó cho Overload từng ảnh trễ 1,6% (0,0 đến 4,8), không phát hiện.

## So với dự đoán
A1 đúng (bơm 2100 trễ 100% trên vòng lặp không cap). A2 đúng (nms thư viện). **A3 sai**: đoán Overload từng ảnh gây trễ ở một phần ảnh trên vòng lặp, thực tế 0/250 khung. A4 đúng (top-300 giảm thời gian thêm từ 28,8 còn 11,9 ms).

## Ý nghĩa và giới hạn
- Cùng chiều với Ryzen: chi phí do số ứng viên tập trung ở vòng lặp PyTorch. NMS trung vị khi bị Overload từng ảnh: 24,4 ms ở vòng lặp, 0,9 ms ở torchvision.
- Không trễ hạn ở đây chủ yếu vì thời hạn 5 FPS còn dư khoảng 68 ms khi sạch. Máy này không kịp 10 FPS trở lên ngay cả khi sạch, nên không trả lời được câu hỏi 30 FPS.
- Với 0/50 ảnh trễ, cận trên 95% một phía của tỷ lệ ảnh trễ vẫn khoảng 5,8%. Không phát hiện không có nghĩa là an toàn.
- Khác Ryzen về cài đặt mô hình (gộp lớp, channels_last) và phiên bản thư viện: không so ms giữa hai máy. Không kiểm soát được xung, mức pin, trạng thái màn hình và tác vụ nền.

## Sai lệch
1. `a36-01` do trợ lý tự dừng trong 90 giây chờ đầu, chưa đo khung nào: mã chép sang bằng `git archive` trên Windows bị đổi kiểu xuống dòng nên mã băm lệch. Đã chép lại đúng byte của tag và chạy `a36-02`.
2. Phân tích độ nhạy không làm được, như đã nêu trên.

Raw: `a36-02.raw.tgz` (SHA-256 từng file: `a36-02.sha256`). Hiệu chuẩn: `calib_01.tgz`, `deadline_lon*.json`.
