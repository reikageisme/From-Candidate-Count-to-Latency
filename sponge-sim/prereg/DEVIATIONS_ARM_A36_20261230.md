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
