# Sai lệch của phiên ARM trên Galaxy A36 (tag `prereg-arm-a36-20261230`)

Chỉ thêm vào cuối, không sửa mục cũ.

## 1. Điện thoại có thể đã được dùng trong lúc `a36-full-01` đang đo (ghi 30/12/2026, trước khi mở bất kỳ kết quả nào của phiên)

- Phiên bắt đầu 08:52 (+07). Khoảng 11:28 có dấu hiệu máy đo có thể đang được dùng cho ứng dụng khác. Lúc ghi mục này chưa xác nhận được đó có phải đúng máy đo không. Chưa chép về và chưa xem số nào của phiên.
- Luật xử lý, chốt trước khi xem số:
  1. Nếu đúng là máy đo: toàn bộ `a36-full-01` bị coi là nhiễm, kể cả các bước đã xong, vì không có nhật ký cho biết chính xác lúc nào máy bị dùng. Dữ liệu thô giữ nguyên, không dùng cho kết luận chính. Đo lại từ đầu thành `a36-full-02`, cùng mã, cùng cấu hình, cùng thứ tự bước, khi máy cắm sạc và không ai dùng.
  2. Nếu không phải máy đo: `a36-full-01` là phiên chính như đăng ký.
- Việc chọn phiên chỉ dựa vào chuyện máy có bị dùng hay không, không dựa vào kết quả. Nếu có cả hai phiên thì báo cáo cả hai.

## 2. Xác nhận: `a36-full-01` bị nhiễm và dừng giữa chừng (ghi 30/12/2026, chưa mở số độ trễ nào)

- Đúng là máy đo đã bị dùng. Nhật ký xung và nhiệt độ của chính phiên cho thấy điều đó: lúc máy để yên CPU 7 đứng ở 1,90 GHz (aa320: 153/157 mẫu; e1: 211/217), còn trong khoảng 11:10 đến 11:50 (+07) xung nhảy lên tới 2,40 GHz ở 31 đến 47% số mẫu và CPU lên tới 86 °C.
- Phiên dừng khoảng 12:02 vì Termux bị đóng, đang ở bước `e10c`. Đã xong aa320, e1, e1nc1l, e9mc_1.
- Theo luật ở mục 1: bỏ cả phiên khỏi kết luận chính, giữ nguyên dữ liệu thô (46 file, SHA-256 khớp hai phía), đo lại từ đầu thành `a36-full-02`. Mục 1 nói không có nhật ký về lúc máy bị dùng; thực ra nhật ký xung có cho thấy một phần, nhưng luật đã chốt nên vẫn đo lại toàn bộ, kể cả các bước trông sạch.
- Thay đổi duy nhất: `a36-full-02` được khởi động bằng `studies/ext_20261230/do_a36.sh`, gọi nguyên `arm_phien.sh` đã gắn tag cho từng bước theo đúng thứ tự, và ghi trạng thái sạc giữa hai bước. Mã đo, cấu hình, số lặp không đổi.
- Tiêu chí máy có bị dùng hay không trong `a36-full-02`, chốt trước: một bước bị ghi là nghi nhiễm nếu quá 5% số mẫu của CPU 7 trên 1,95 GHz. Bước nghi nhiễm vẫn được báo cáo, kèm cờ.
- Giới hạn cần ghi trong bài: số ARM ứng với xung khoảng 1,90 GHz do Android tự đặt, không phải 2,40 GHz tối đa, và không khóa được xung vì máy không root.

## 3. Kiểm giữa phiên `a36-full-02`: hai lần kết nối, và cờ xung bật ở mọi bước (ghi 30/12/2026, chưa mở số độ trễ nào)

- Phiên bắt đầu 16:14 (+07). Đã kết nối SSH hai lần, lúc 15:12:52 đến 15:12:55 và 15:13:17 đến 15:13:18 UTC, đều trong bước `al_D01`, để đọc nhật ký phiên, pin, xung và nhiệt độ. Lúc đó 7 bước đã xong, rc=0.
- **Theo tiêu chí ở mục 2, cả 7 bước đã xong đều bị ghi là nghi nhiễm**: tỷ lệ mẫu CPU 7 trên 1,95 GHz là aa320 95,6%, e1 90,6%, e1nc1l 96,8%, e9mc_1 89,0%, e10c 82,9%, seq_1 31,0%, paced_1 52,3%. Cờ được giữ, không đổi ngưỡng.
- Tiêu chí này đặt theo `a36-full-01`, nơi xung lúc yên đứng ở 1,90 GHz. Ở phiên này xung đã ở 2,2 đến 2,4 GHz ngay từ bước đầu, trong khi lõi nhỏ vẫn thấp như lúc máy để yên. Vì vậy cờ này một mình không phân biệt được "máy bị dùng" với "chế độ xung của máy đã khác". Nguyên nhân chưa xác nhận.
- Dấu hiệu khác cần xét, chưa kết luận: từ khoảng 18:10, 19:30 đến 19:50 và 20:10 đến 21:40 (+07) lõi nhỏ chạy cao hơn (1,3 đến 1,65 GHz), CPU có lúc lên 93 °C.
- Câu "xung khoảng 1,90 GHz" ở mục 2 không đúng cho phiên này: xung thay đổi từ 1,65 đến 2,40 GHz, trong `seq_1` trung vị mỗi 10 phút đi từ 1,65 đến 2,11 GHz. Phải báo kèm mọi số tuyệt đối theo mili giây.
- Luật xử lý, chốt trước khi mở số: phiên chạy tiếp, không đổi cấu hình; mọi bước được báo cáo kèm cờ và phân bố xung. Bước nào được xác nhận là máy bị dùng thì không dùng cho kết luận chính.

## 4. Xác nhận: máy đo có bị dùng trong `a36-full-02` (ghi 30/12/2026, vẫn chưa mở số độ trễ nào)

- Máy đo đã được dùng trong lúc phiên chạy; không rõ chính xác giờ nào. Vì không loại trừ được bước nào, áp dụng luật ở mục 3 theo hướng chặt: 7 bước đã xong (aa320, e1, e1nc1l, e9mc_1, e10c, seq_1, paced_1) và `al_D01` không dùng cho kết luận chính. Dữ liệu thô giữ nguyên và vẫn được báo cáo kèm cờ.
- Phiên chạy tiếp. Một bước sau đó chỉ được dùng cho kết luận chính nếu nằm trọn trong khoảng thời gian được xác nhận là không ai chạm vào máy. Việc xác nhận phải có trước khi mở số.

## 5. Xác nhận máy được để yên trong đêm 30 rạng 31/12 (ghi 31/12/2026, chưa chép về và chưa mở số độ trễ nào)

- Đã có xác nhận: máy được để yên từ lúc đi ngủ tới sáng 31/12. Giờ bắt đầu và kết thúc cụ thể chưa có; phải được ghi thêm ở đây trước khi mở số.
- Theo luật ở mục 4, chỉ những bước nằm trọn trong khoảng giờ đó mới được dùng cho kết luận chính.
- Chiều 31/12 (16:41 +07) máy đo từ chối kết nối SSH, nên chưa biết phiên đã xong hay dừng giữa chừng.

## 6. `a36-full-02` đã chạy hết; bước cuối `e10c_4` lỗi (ghi 31/12/2026, sau khi chép về, chưa mở số độ trễ nào)

- Phiên kết thúc 04:40 (+07) ngày 31/12. 18/19 bước đạt. 183/183 file khớp SHA-256 giữa điện thoại và laptop. Lúc này chỉ xem mã thoát, số dòng, xung và nhiệt độ.
- `e10c_4` chết lúc 04:30 vì tín hiệu 35, còn thiếu 72/4320 dòng pipeline (ảnh cuối, 6460). Tín hiệu 35 là tín hiệu `debuggerd` của Android; tiến trình glibc không có bộ xử lý nên bị giết. Vì sao Android gửi tín hiệu lúc đó thì chưa biết. Theo đăng ký, bước lỗi được giữ nguyên và đo lại từ đầu; bản dở dang không dùng cho kết luận.
- **Cờ xung cũng bật ở mọi bước ban đêm**: từ 71,8% (seq_2) đến 96,7% (al_D05) số mẫu trên 1,95 GHz. Cờ vì vậy không phân biệt được máy bị dùng hay không trong phiên này. Cờ vẫn được báo cáo; việc dùng bước nào chỉ dựa vào giờ máy được xác nhận để yên (mục 4 và 5).
- Đo lại thành `a36-full-03`: aa320, e1, e1nc1l, e9mc_1, e10c, seq_1, paced_1, al_D01 (bị loại ở mục 4) và e10c_4 (lỗi). Cùng mã, cấu hình, hạt giống. Thay đổi duy nhất: môi trường Python bỏ qua tín hiệu 35, bằng một dòng `import signal; signal.signal(35, signal.SIG_IGN)` trong file `.pth`. Đã thử: không có dòng này tiến trình chết khi nhận tín hiệu 35, có thì sống.
- Bước đạt của `a36-full-03` nằm trọn trong giờ máy để yên sẽ thay bước cùng tên của `a36-full-02`. Cả hai bản đều được báo cáo.
