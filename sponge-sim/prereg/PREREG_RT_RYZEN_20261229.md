# Đăng ký trước: phiên thời hạn thực trên máy Ryzen (soạn 29/12/2026)

**Trạng thái: CÓ HIỆU LỰC từ tag `prereg-rt-ryzen-20261229`.** Tác giả duyệt trong phiên chat ngày 29/12/2026, TRƯỚC mọi số đo độ trễ của phiên này: "duyệt hết, thêm nhánh
từng ảnh rồi chạy luôn đi", trả lời bốn câu hỏi: thêm nhánh tấn công từng ảnh; cận L2 = 35, luật 1%, tính cả khâu co ảnh vào 33,3 ms; push nhánh và tag trước khi đo; smoke đạt thì chạy
phiên chính không hỏi lại. Bản này do Claude (trợ lý lập trình) soạn theo bản nháp của tác giả. [đã lược khi công khai: lý do nội bộ]

## Lý do
Mọi cấu hình đã đo đều trễ hạn 30 FPS ngay cả khi sạch, nên không kết luận được tấn công có làm hỏng tính thời gian thực. Phiên này đo ở
cấu hình KỊP HẠN khi sạch, báo độ trễ đuôi và tỷ lệ khung trễ hạn (DMR).

## Đã thấy dữ liệu gì trước khi viết (dự đoán KHÔNG mù)
Phiên nhiều lõi 04/12 (`results/rt_posthoc_20261229/deadline_existing.json`): YOLOv8n 320 px sạch, từ tensor đã dựng, p50 18,4-18,5 ms (4 lõi) và
16,9-17,0 ms (5 lõi). Bơm 2100 ứng viên rời nhau, không cap: kernel thư viện p50 23-26 ms, vòng lặp PyTorch 233-235 ms. Co ảnh khoảng 5 ms (A/A).
Ở 4-5 lõi một số lần gọi của kernel thư viện dài 30-119 ms dù NMS đo riêng chỉ 0,2-7 ms, phần lớn ở `batched_nms`; chưa rõ nguyên nhân.
CHƯA có: mọi số đo tấn công toàn ảnh trên YOLOv8n 320 px.

## Cấu hình
- Máy, hệ, khóa xung: như `PREREG_AMD_MULTICORE_20261204.md` (Ryzen 5 5500, 3,6 GHz, boost tắt, luồng SMT anh em tắt, `lock_env_multi.py`).
- YOLOv8n, 320 px, FP32, 5 lõi {1..5} rồi 4 lõi {2..5}, số luồng torch = số lõi. 50 ảnh val2017 đầu danh sách của E10-C.
- 4 backend (vòng lặp PyTorch, `nms`, `batched_nms`, Ultralytics) × {không cap, top-300}, xen kẽ theo khối Latin trong cùng đơn vị.
- Ngưỡng điểm 0,25 (chính, 20 lần lặp) và 0,01 (phụ, 10 lần lặp). 3 lần khởi động bỏ đi.
- Biến glibc cố định như E10-C.
- Khác phiên 04/12 (đặt trước khi thấy bất kỳ số đo độ trễ nào của phiên này; mục đích là giảm nhiễu nền): script phiên dồn ngắt phần cứng về CPU 0 (trên
  máy này ngắt USB / Wi-Fi / mạng dây nằm ở CPU 1 / 2 / 3, là các lõi đo), dừng các timer `fwupd-refresh`, `anacron`, `sysstat`, chặn máy ngủ; trả lại khi
  xong. Bản đồ ngắt trước, trong và sau phiên được lưu cùng dữ liệu. Hệ điều hành cài lại từ đầu trên USB 8 GB (29/12): cùng kernel 7.0.0-31-generic, cùng
  phiên bản mọi gói Python của `requirements_pi5.txt`, dư gói `nvidia-ml-py` (không dùng). Vì vậy số tuyệt đối không gộp với phiên 04/12.
- Đồng hồ: từ khung RGB đã giải mã (co ảnh, tensor, forward, giải mã, lọc, NMS). Không gồm đọc camera, giải mã JPEG, hàng đợi.

## Nhánh
clean_a, clean_b (bản sao tensor, cùng cấp phát với nhánh tấn công); Overload và Phantom Sponges, mỗi loại 5 seed (0-4); inject_max = 2100 ứng viên rời
nhau (mọi anchor của head 320 px, cận trên theo số lượng). Thêm
**overload_img** = Overload tối ưu riêng cho từng ảnh đo (white-box, một nhiễu loạn cho một ảnh như mô hình đe dọa của Overload gốc), 160 bước, cùng cận L2 = 35. Số bước chọn trên
24 ảnh HUẤN LUYỆN (trung vị ứng viên: sạch 18; 10 bước 203; 40 bước 598; 80 bước 917; 160 bước 1194; `diagnostics/steps_train.log`). Nhánh này CÓ nhìn ảnh đo khi tối ưu,
KHÔNG nhìn độ trễ; đã tạo một lần ngày 29/12 (50 ảnh; ứng viên ở ngưỡng 0,25: trung vị sạch 21, bị tấn công 1089, thấp nhất 676, cao nhất 1952; L2 lớn nhất 33,1), SHA-256 trong `attacks_index_img.json`, commit trước tag. Chỉ có ở rt25 và rt01. KTC của nhánh này rút lại ảnh (không có seed).
Mười nhiễu loạn chung (Overload, Phantom Sponges, seed 0-4) tạo bởi `studies/rt_deadline/gen_attacks.py` trên coco128, KHÔNG xem ảnh đo;
SHA-256 nằm trong `attacks_index.json`, commit trước tag. Là biến thể thích ứng, không phải tái lập bài gốc (khác biệt khai ở đầu file).
Không tạo lại nhiễu loạn sau khi thấy độ trễ, kể cả khi tấn công yếu.

**Đã biết về nhiễu loạn trước khi đo (chỉ từ ảnh HUẤN LUYỆN coco128, 29/12/2026):** tấn công YẾU. Trung vị số ứng viên ở ngưỡng 0,25: sạch 18; Overload 20-21;
Phantom Sponges 11-16,5 (giảm). Ở ngưỡng 0,01: sạch 77; Overload 94,5-105,5; Phantom 115-163. Chẩn đoán (không tạo ra nhiễu loạn nào được dùng): cùng mã đó, khi tối ưu
riêng cho MỘT ảnh, đưa 11-58 ứng viên lên 693-1135, nên bộ tối ưu hoạt động; cái không đạt là một nhiễu loạn chung cho mọi ảnh. Với Phantom Sponges trên YOLOv8,
gradient của số hạng diện tích lớn hơn số hạng tăng ứng viên khoảng 10^5 lần (YOLOv8 không có objectness), nên bước dấu gần như chỉ thu nhỏ hộp.
Hệ quả khi đọc kết quả: nếu hai nhánh này không gây trễ hạn thì đó là kết quả về HAI NHIỄU LOẠN NÀY, không phải bằng chứng rằng cấu hình chịu được tấn công
mạnh hơn; cận trên theo số lượng là nhánh inject_max.

## Endpoint
**Chính** (mỗi ô phương pháp × backend × cap × số lõi, ngưỡng 0,25): thời hạn 33,3 ms.
1. DMR sạch và DMR tấn công, KTC 95% (bootstrap ảnh; ảnh × seed). 2. Mức tăng DMR, KTC 95% hai tầng.

Luật đọc: cấu hình **kịp hạn khi sạch** nếu DMR sạch <= 1%. Tấn công **gây trễ hạn** nếu cấu hình kịp hạn khi sạch VÀ cận dưới 95% của mức tăng DMR
> 1 điểm phần trăm. Ngược lại viết "không phát hiện tấn công gây trễ hạn", không viết "an toàn" hay "tương đương".

**Phụ:** p50, p95, p99 (KTC 95%); thời gian thêm; DMR ở 60, 30, 25, 20, 15, 10, 5 FPS (báo đủ mọi mức); ngưỡng 0,01; công đoạn gây trễ của từng khung trễ;
so không cap với top-300; số ứng viên và số lớp vào NMS; inject_max.

## Kiểm allocator, biến glibc MẶC ĐỊNH
Trong cùng phiên: clean_a/b (bản sao) và reuse_a/b (dùng lại tensor, cách cũ), cùng 10 nhánh tấn công.
- `allocv5`: YOLOv5s 640 px, 1 lõi, `nms`, 50 ảnh × 20 lần (cấu hình đã thấy sai lệch ngày 28/11). `allocv8`: YOLOv8n 320 px, 5 lõi, 4 backend, không cap.
- Endpoint: số page fault mỗi lần gọi và thời gian thêm của tấn công, so với từng kiểu nhánh sạch.
- Dự đoán: nhánh dùng lại tensor nhiều page fault và chậm hơn nhánh bản sao; so với bản sao, thời gian thêm gần với phiên cố định glibc (7,1-10,0 ms).
  Nếu hai kiểu nhánh sạch như nhau thì giải thích "do lịch sử cấp phát" trong bài là SAI và phải sửa bài.

## Dự đoán phần chính
Kernel thư viện: tăng dưới 10 ms, không gây trễ hạn 33,3 ms ở đa số ô. Vòng lặp PyTorch không cap: gây trễ hạn nếu tấn công đưa được vài trăm ứng viên trở
lên vào NMS. Top-300 giảm DMR của vòng lặp nhưng chưa chắc về 0.
Hai nhiễu loạn chung: số ứng viên gần như ảnh sạch nên không phát hiện gây trễ hạn ở mọi ô. overload_img (dự đoán theo số ứng viên trên ảnh huấn luyện và phiên bơm 04/12, KHÔNG mù): vòng lặp
PyTorch không cap gây trễ hạn ở cả 4 và 5 lõi; kernel thư viện tăng vài ms và không gây trễ hạn ở đa số ô.

## Trình tự và loại dữ liệu
Tạo nhiễu loạn → thử công cụ (`rt_session.sh smoke`, chỉ kiểm chạy hết, không đọc số đo) → commit → tag → mốc công khai → smoke → phiên chính `full-01`, thứ tự mức 5, 4, 1.
Mốc công khai trước khi đo: nhánh `prereg-commitment-20261229` trên GitHub chỉ chứa SHA-256 của file này, của mã đo và mã phân tích, và mã commit của tag; nội dung đầy đủ công bố sau.
Cổng trước/sau mỗi thí nghiệm như phiên 04/12. Không loại khung nào; điểm tham chiếu lệch quá 3% được gắn cờ và báo. Phiên hỏng kỹ thuật được giữ lại, ghi
`DEVIATIONS_RT_RYZEN`, chạy lại với RUN_ID mới. Tấn công không gây trễ hạn là kết quả hợp lệ, giữ nguyên, không đổi cấu hình.

## Phân tích
`studies/rt_deadline/analyze.py` (kiểm bằng `tests/test_rt_deadline_analysis.py`), commit trước tag. Kiểm thêm 29/12: 112 000 khung giả cỡ phiên chính, DMR, mức tăng, p99 và phán quyết khớp hoàn toàn với một bản tính độc lập.

## Đã chốt (tác giả duyệt 29/12/2026)
1. Cận L2 của nhiễu loạn = 35 (cùng năng lượng mỗi điểm ảnh với 70 ở 640 px). 2. Luật 1%. 3. Tính cả khâu co ảnh vào 33,3 ms. 4. Thêm nhánh overload_img, giữ nguyên và
báo cáo cả hai nhánh nhiễu loạn chung dù yếu.
