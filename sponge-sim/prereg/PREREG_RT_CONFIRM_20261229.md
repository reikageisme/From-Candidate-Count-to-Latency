# Đăng ký trước: phiên xác nhận thời hạn thực trên Ryzen, 200 ảnh mới (29/12/2026)

**Trạng thái: NHÁP cho tới khi có tag `prereg-rt-confirm-20261229`; có hiệu lực từ tag đó.** Viết SAU khi đã thấy toàn bộ kết quả phiên `full-01` và chẩn đoán khung chậm, TRƯỚC mọi số đo độ trễ trên 200 ảnh mới với nhiễu loạn của chúng.
Tác giả giao trợ lý (Claude) tự quyết các bước trong đêm 29/12, miễn số liệu đúng và trung thực; bản này do Claude soạn và chốt.

## Vì sao cần
Phiên `full-01` (PREREG_RT_RYZEN_20261229) để lại ba chỗ yếu:
1. 50 ảnh; trễ hạn tập trung ở một số ảnh nên KTC rộng (6 đến 26% ở 5 lõi, 10 đến 32% ở 4 lõi).
2. Các backend xen kẽ trong một đơn vị, nên khung liền trước thuộc backend khác. 22/23 khung chậm không do NMS đứng ngay sau một NMS từ 3 ms. Máy cũng đã giảm nhiễu (ngắt dồn khỏi lõi đo);
   ở phiên 04/12 không dồn ngắt, `batched_nms` trễ 1 đến 5% số khung khi bơm từ 100 ứng viên. Vậy "kernel thư viện không trễ hạn" có thể chỉ đúng với thứ tự đo và máy yên của full-01.
3. Với glibc mặc định, chiều lệch giữa nhánh sạch bản sao và dùng lại tensor ngược với phiên 28/11. Mỗi phiên chỉ có MỘT tiến trình nên không biết đó là quy luật hay tình cờ của tiến trình.

**Chẩn đoán đã thấy trước khi chốt bản này** (`full-diag-01`, luật đọc viết trước ở `results/rt_ryzen_20261229/diagnostics/`): khung sạch bị kéo dài quá 5 ms ở 29/30000 lần khi ngay trước là NMS dài khoảng 7 ms, 0/30000 khi không có;
với `OMP_WAIT_POLICY=ACTIVE` còn 1/30000. Phần thời gian thêm xấp xỉ thời gian luồng xếp hàng chờ CPU (schedstat). Tỷ lệ khoảng 0,1% nên tự nó chưa đủ đẩy DMR qua 1%. Phiên này giữ chính sách OpenMP mặc định như full-01.

**Số ứng viên của 200 ảnh mới, đã thấy trước khi đo** (ghi lúc tạo nhiễu loạn, `attacks_index_confirm.json`; không có độ trễ): ngưỡng 0,25 trung vị sạch 20, bị tấn công 1173,5 (543 đến 1760); 50 ảnh cũ là 21 và 1089 (676 đến 1952).
Phiên thử nhỏ trên điện thoại A36 (PREREG_RT_A36_20261230) chạy cùng đêm; kết quả của nó không dùng để đổi gì trong bản này.

## Phần 1: dòng khung (`studies/rt_confirm/stream.py`)
- Máy, khóa xung 3,6 GHz, biến glibc cố định, đồng hồ, bốn backend × {không cap, top-300}, ngưỡng 0,25: như full-01. 5 lõi {1..5} và 4 lõi {2..5}.
- 200 ảnh val2017 mới, chọn bằng luật ghi trong `images_confirm.json` (không trùng 100 ảnh của các phiên đo trước). Không loại ảnh nào.
- Nhánh: clean_a, clean_b, overload_img (Overload riêng từng ảnh, cùng mã, 160 bước, L2 <= 35), inject_max (đúng bộ 2100 hộp rời nhau của full-01). Không đo lại hai nhiễu loạn chung: full-01 cho thấy chúng hầu như không tăng số ứng viên.
- Đơn vị = ảnh × nhánh × backend × cap, 2 lần khởi động bỏ đi rồi 5 lần đo LIÊN TIẾP; thứ tự đơn vị xáo trong mỗi ảnh.
- Môi trường YÊN (như full-01) và THƯỜNG (ngắt USB hệ thống ở CPU 1, Wi-Fi ở CPU 2, mạng dây ở CPU 3, đúng nơi kernel đặt khi máy khởi động; các timer fwupd / anacron / sysstat chạy; vẫn khóa xung, tắt SMT, tắt cập nhật apt). Mỗi mức lõi 4 lượt: 5 lõi Y T T Y, 4 lõi T Y Y T. Hai lượt cùng môi trường gộp thành 10 lần lặp.

**Endpoint chính:** DMR ở 33,3 ms và phán quyết "gây trễ hạn" theo đúng luật của full-01 (DMR sạch <= 1% và cận dưới 95% của mức tăng > 1 điểm phần trăm; bootstrap ảnh), cho từng ô backend × cap × mức lõi × môi trường.
**Phụ:** p50/p95/p99, p99,9; mức tăng DMR và thời gian thêm; hiệu DMR THƯỜNG trừ YÊN ghép cặp theo ảnh, KTC 95%; số khung chậm ngoài NMS (dài hơn trung vị cùng backend × cap quá 5 ms).

**Dự đoán (không mù):**
- P1. overload_img gây trễ hạn với vòng lặp PyTorch không cap ở cả 4 tổ hợp mức lõi × môi trường; DMR trong khoảng 6 đến 32%.
- P2. overload_img với top-300, và với ba kernel thư viện: không phát hiện gây trễ hạn ở môi trường YÊN.
- P3. inject_max gây trễ hạn 100% với vòng lặp ở cả hai cap; với kernel thư viện không cap ở môi trường YÊN: không phát hiện.
- P4. Môi trường THƯỜNG làm DMR của kernel thư viện ở inject_max không cap cao hơn YÊN. Không chắc có vượt 1 điểm hay không.
Sai dự đoán nào cũng báo. Nếu P2 hoặc P3 sai ở kernel thư viện thì câu "kernel thư viện không trễ hạn" của full-01 phải bị giới hạn lại theo kết quả này.

## Phần 2: cấp phát bộ nhớ giữa các tiến trình (`studies/rt_confirm/alloc_procs.py`)
- YOLOv5s 640 px, 1 lõi, `nms`, không cap, môi trường YÊN. 18 tiến trình độc lập, mỗi tiến trình một thứ tự nhánh: 12 với glibc mặc định (D), 6 với biến glibc cố định (F), chạy theo DDF lặp 6 lần.
- Mỗi tiến trình: 10 ảnh (cách 5 trong 50 ảnh của full-01), 8 nhánh (clean_a/b bản sao, reuse_a/b dùng lại tensor, Overload và Phantom seed 0, 1), 2 lần khởi động + 4 lần đo.
- Đơn vị phân tích là TIẾN TRÌNH. Endpoint: dùng lại trừ bản sao, tấn công trừ bản sao, tấn công trừ dùng lại (ms); trung bình, KTC 95% bootstrap tiến trình, độ lệch chuẩn giữa tiến trình, số tiến trình > 1 ms và < -1 ms; page fault.
- Luật đọc: "chiều lệch không ổn định" nếu trong 12 tiến trình D có ít nhất 2 tiến trình > 1 ms VÀ ít nhất 2 tiến trình < -1 ms ở đại lượng dùng lại trừ bản sao. "Chiều ổn định" nếu KTC 95% không chứa 0 và ít nhất 11/12 tiến trình cùng dấu. Còn lại: "chưa kết luận".
- Dự đoán: P5. D: chiều lệch không ổn định, hoặc độ lệch chuẩn giữa tiến trình lớn hơn nhiều so với F. P6. F: |dùng lại trừ bản sao| < 1 ms ở mọi tiến trình, tấn công trừ bản sao trung bình trong 6 đến 12 ms.

## Loại dữ liệu và trình tự
Tạo nhiễu loạn một lần (index SHA-256 commit trước tag) → e2e và smoke (chỉ xem mã thoát, số khung, số ứng viên, không xem độ trễ) → commit, tag, push công khai → phiên `confirm-01`. Không loại khung nào; điểm tham chiếu lệch quá 3% được gắn cờ và báo.
Phiên hỏng kỹ thuật được giữ, ghi `DEVIATIONS_RT_CONFIRM_20261229.md`, chạy lại với RUN_ID mới. Không đổi cấu hình, không tạo lại nhiễu loạn, không thêm ảnh sau khi thấy số. Trong lúc đo không SSH vào máy.
Kết quả của phiên này KHÔNG gộp với full-01; hai phiên báo cạnh nhau.

## Sửa trước tag
`smoke-1` (1 ảnh, không đọc độ trễ) cho thấy trả mặt nạ gốc không làm ngắt rời CPU 0, nên hai môi trường giống nhau. Đã sửa: đặt ngắt vào lõi lúc khởi động và kiểm vị trí trước, sau mỗi lượt; sai chỗ thì phiên dừng. `smoke-2` tự dừng ở chốt này vì kernel chỉ dời ngắt khi có ngắt kế tiếp; đã thêm bước chờ tối đa 90 giây trước khi bấm giờ. `smoke-3` chạy hết, hai môi trường khác nhau đúng như thiết kế. Ở mọi lần thử không đọc độ trễ. Trong lúc đo không ai dùng mạng, nên lượng ngắt ở THƯỜNG là của máy để không.

## Phân tích
`studies/rt_confirm/analyze_confirm.py` (dùng nguyên `analyse` của full-01), kiểm bằng `tests/test_rt_confirm_analysis.py`; commit trước tag.
