# Sai lệch của phiên mở rộng trên Ryzen (tag `prereg-ext-ryzen-20261230`, phiên `ext-01`)

Chỉ thêm vào cuối, không sửa mục cũ.

## 1. Một lần kết nối SSH trong lúc bước cuối `v5s_2` đang đo (ghi 30/12/2026, trước khi mở bất kỳ kết quả nào của phiên)

- Lệnh chờ tự động ước lượng sai giờ kết thúc nên đã kết nối vào máy đo lúc 09:16:06 UTC, chỉ để đọc nhật ký phiên. Bước `v5s_2` bắt đầu lúc 08:42:41 UTC và vẫn đang chạy. Đăng ký ghi "trong lúc đo không SSH vào máy đo".
- Luật xử lý, chốt trước khi xem số: giữ nguyên mọi khung, kết quả chính vẫn gộp `v5s_1` và `v5s_2` như đăng ký. Báo thêm kết quả của riêng `v5s_1`, và đếm khung trễ trong cửa sổ từ 09:16:00 đến 09:16:15 UTC. Nếu kết luận đổi khi chỉ dùng `v5s_1` thì phải nêu rõ.

## 2. Sửa một lỗi đọc nhóm trong `phan_tich_alloc.py` (cùng lúc với mục 1, trước khi mở số)

- Phần A5 tìm các tiến trình `al_G01`, `al_G02` trong nhóm D nên không thấy gì. Sửa thành tìm trong đúng nhóm của tên bước. Ngưỡng, luật đọc và các phần khác không đổi.
- Kiểm bằng dữ liệu ngày 28/11 (cả 600 đơn vị) so với chính nó: khớp 600/600.
