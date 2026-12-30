# Đăng ký trước: phiên mở rộng trên Ryzen 5 5500 (30/12/2026)

**Hiệu lực từ tag `prereg-ext-ryzen-20261230`.** Do trợ lý lập trình soạn; tác giả giao làm nốt phần Ryzen còn thiếu. Máy, khóa xung 3,6 GHz, dồn ngắt về CPU 0, cổng kiểm trước và sau: như môi trường "yên" của `PREREG_RT_CONFIRM_20261229.md`.

## Phần A. Bộ cấp phát bộ nhớ: vì sao các phiên trước ngược chiều nhau?

**Đã thấy (phân tích sau khi có số, 30/12, chưa phải xác nhận).** Ở cả ba phiên glibc mặc định, thời gian toàn pipeline của nhánh sạch gần như là một đường thẳng theo số page fault của lần gọi:

| Phiên | ms trên 1000 page fault | Mức nền (ms) | r | Nhánh nhiều page fault hơn |
|---|---|---|---|---|
| 28/11 (dùng lại tensor) | 1,99 | 269,2 | 0,995 | sạch |
| 29/12 `allocv5` | 2,22 | 263,8 | 0,994 | tấn công và bản sao |
| 30/12, 12 tiến trình | 2,04 | 264,7 | 0,994 | thay đổi theo tiến trình |

Giả thuyết: cơ chế (page fault làm forward chậm) ổn định, còn nhánh nào chịu page fault phụ thuộc lịch sử cấp phát của tiến trình. Nếu đúng, câu "page fault rơi vào nhánh sạch và che mất tấn công" chỉ đúng cho MỘT lịch sử cấp phát, không phải quy luật.

**Thiết kế.** Mã đo ngày 28/11 (`e10r_reference_rerun`, không sửa), 1 lõi, YOLOv5s 640 px. Mỗi bước là một tiến trình mới, 3 ảnh × 12 nhánh × 3 backend, 3 lần khởi động + 20 lần đo.
- `al_D01..D10`: glibc mặc định; `al_F01..F05`: cố định; đổi chéo D D F. Mỗi tiến trình một thứ tự nhánh và ba ảnh khác nhau (D và F cùng số thì cùng thứ tự và ảnh).
- `al_G01`, `al_G02`: mặc định, ĐÚNG thứ tự nhánh và ba ảnh đầu của ngày 28/11 (36 đơn vị).

**Endpoint và luật đọc** (backend `nms`; `phan_tich_alloc.py`):
- A1. Hệ số trong nhánh sạch, gộp D: **ổn định** nếu nằm trong 1,7 đến 2,5 ms trên 1000 page fault và r > 0,95.
- A2. Chiều: đếm số tiến trình D mà nhánh tấn công có trung bình page fault cao hơn, và thấp hơn, nhánh sạch. **Phụ thuộc lịch sử** nếu mỗi chiều có ít nhất 2 trong 10.
- A3. Cố định glibc: dưới 1% số lần gọi có hơn 100 page fault, và tấn công chậm hơn ở 5/5 tiến trình.
- A4. Độ lệch chuẩn giữa các tiến trình của "tấn công trừ sạch": bản thô của D lớn hơn bản đã trừ phần page fault.
- A5. G so với 28/11: số đơn vị cùng mức (trên hay dưới 6000 page fault). Từ 32/36 trở lên ở cả hai tiến trình thì ghi là **tất định theo thứ tự cấp phát**; ngược lại ghi "không tất định".

Dự đoán: A1, A2, A3, A4 đúng; A5 không chắc, vì hệ điều hành đã cài lại từ đầu và vị trí nạp bộ nhớ ngẫu nhiên.
Nếu A2 không đạt thì giả thuyết không được ủng hộ và phải ghi như vậy.

## Phần B. Mô hình thứ hai kịp 30 FPS: YOLOv5s, 320 px, 5 lõi
- Thời hạn chọn từ khung sạch, 30 ảnh khác ảnh đo, xung khóa: 30 FPS đạt ở cả bốn backend (p50 28,8-29,1 ms; p99 30,2-30,6 ms; 0/1440 khung trễ). **Phần dư chỉ khoảng 4 ms, có lợi cho tấn công;** phải nêu điều này khi báo kết quả.
- 200 ảnh của phiên xác nhận. Nhiễu loạn Overload từng ảnh cho YOLOv5s tạo MỘT lần (`gen_img_v5s.py`: nguyên thuật toán, 160 bước, cận L2 35 của YOLOv8n), SHA-256 trong `attacks_index_v5s320.json`, commit trước tag. Không tạo lại vì thấy kết quả.
- Nhánh clean_a, clean_b, overload_img, inject_max = 6300 hộp rời nhau (mọi hộp của head). 4 backend × {không cap, top-300}. Hai lượt `v5s_1`, `v5s_2`, mỗi đơn vị 2 lần khởi động + 5 lần đo.
- Luật đọc như cũ: kịp hạn khi sạch nếu trễ <= 1%; **gây trễ hạn** nếu thêm điều kiện cận dưới 95% của mức tăng > 1 điểm phần trăm.
- **Đã biết trước khi chốt:** số ứng viên của cả 200 ảnh ở ngưỡng 0,25 (ghi trong lúc tạo nhiễu loạn): sạch trung vị 41, sau tấn công trung vị 4123 (từ 1669 đến 5464); L2 trung vị 26, lớn nhất 35. Ở lần thử công cụ, KHÔNG khóa xung, 2 ảnh, đã thấy thời gian: vòng lặp khoảng 48 ms khi bị Overload, `batched_nms` khoảng 30 ms (sạch 27) và khoảng 33 ms khi bơm 6300 hộp. Nên dự đoán dưới đây không mù. Dự đoán: vòng lặp không cap trễ 100%; kernel thư viện không cap CŨNG bị trễ hạn ở một phần đáng kể số khung; top-300 đưa về "không phát hiện" ở kernel thư viện.

## Phần C. Camera giả lập 30 FPS
Các phiên trước đo từng khung nối đuôi nhau. Hệ thống thật nhận khung theo nhịp camera, và một khung trễ kéo khung sau trễ theo hoặc bị bỏ.
- `p8_5`, `p8_4` (YOLOv8n, 5 và 4 lõi), `p5_5` (YOLOv5s, 5 lõi). Khung đến mỗi 33,33 ms, luôn lấy khung mới nhất. 10 vòng × 24 dòng (clean, overload_img, inject_max; 4 backend; có và không cap), mỗi dòng 100 khung.
- `p5_5_15`: YOLOv5s, 5 lõi, cùng thiết kế nhưng nhịp 15 FPS (66,7 ms), chạy bất kể `p5_5` ra sao. Lý do: ở lần thử công cụ có khóa xung, khung sạch của YOLOv5s theo nhịp camera mất 29 đến 31 ms chỉ riêng tiền xử lý và forward, nên ở 30 FPS nhánh sạch có thể vượt 1% khung hỏng.
  Nếu vượt thì ở 30 FPS ghi "không kết luận được" cho YOLOv5s theo nhịp camera, không đổi ngưỡng.
- Khung HỎNG = bị bỏ, hoặc xong muộn hơn một chu kỳ sau khi đến. Bootstrap theo vòng. Luật đọc: như phần B, áp cho tỷ lệ khung hỏng.
- Dự đoán: ở YOLOv8n vòng lặp không cap, tỷ lệ khung hỏng khi bị Overload CAO HƠN tỷ lệ trễ hạn đo nối đuôi (20,4% ở 5 lõi, 32,3% ở 4 lõi) vì trễ lan sang khung sau; kernel thư viện trên YOLOv8n: không phát hiện.

## Chất lượng
Không loại khung nào; điểm tham chiếu lệch quá 3% gắn cờ và báo. Phiên hỏng giữ lại, chạy lại bằng tên mới, ghi sai lệch. Trong lúc đo không SSH vào máy đo. Kiểm lại bằng một bản tính độc lập.
Thứ tự: v5s_1, p8_5, p5_5, p5_5_15, p8_4, al_G01, al_D01, al_D02, al_F01, al_D03, al_D04, al_F02, al_D05, al_D06, al_F03, al_D07, al_D08, al_F04, al_D09, al_D10, al_F05, al_G02, v5s_2.
