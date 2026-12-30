# Sai lệch của phiên mở rộng trên Ryzen (tag `prereg-ext-ryzen-20261230`, phiên `ext-01`)

Chỉ thêm vào cuối, không sửa mục cũ.

## 1. Một lần kết nối SSH trong lúc bước cuối `v5s_2` đang đo (ghi 30/12/2026, trước khi mở bất kỳ kết quả nào của phiên)

- Lệnh chờ tự động ước lượng sai giờ kết thúc nên đã kết nối vào máy đo lúc 09:16:06 UTC, chỉ để đọc nhật ký phiên. Bước `v5s_2` bắt đầu lúc 08:42:41 UTC và vẫn đang chạy. Đăng ký ghi "trong lúc đo không SSH vào máy đo".
- Luật xử lý, chốt trước khi xem số: giữ nguyên mọi khung, kết quả chính vẫn gộp `v5s_1` và `v5s_2` như đăng ký. Báo thêm kết quả của riêng `v5s_1`, và đếm khung trễ trong cửa sổ từ 09:16:00 đến 09:16:15 UTC. Nếu kết luận đổi khi chỉ dùng `v5s_1` thì phải nêu rõ.

## 2. Sửa một lỗi đọc nhóm trong `phan_tich_alloc.py` (cùng lúc với mục 1, trước khi mở số)

- Phần A5 tìm các tiến trình `al_G01`, `al_G02` trong nhóm D nên không thấy gì. Sửa thành tìm trong đúng nhóm của tên bước. Ngưỡng, luật đọc và các phần khác không đổi.
- Kiểm bằng dữ liệu ngày 28/11 (cả 600 đơn vị) so với chính nó: khớp 600/600.

## 3. Kết quả kiểm của mục 1 (ghi sau khi mở số)

- 181 khung của `v5s_2` nằm trong cửa sổ SSH 15 giây. Chúng lệch từ -1,1 đến +0,8 ms so với trung vị cùng ô, cùng ảnh. Kết luận không đổi khi chỉ dùng `v5s_1`.
- USB của máy đo ghi chậm dần (cuối phiên khoảng 0,7 MB/giây), nên các bước cuối kéo dài hơn. Việc ghi file nằm ngoài đồng hồ đo; 0 điểm tham chiếu bị cờ ở mọi bước. `v5s_2` có p95 khung sạch cao hơn `v5s_1` 1,2 ms ở vòng lặp và 1,6 ms ở `nms` (đều không cap); nguyên nhân chưa xác định.

# Sai lệch của phiên kiểm cap (tag `prereg-cap-20261230`, phiên `cap-01`)

## 4. Kết nối SSH lúc khởi động `cap-01` không tự đóng (ghi 30/12/2026, trước khi mở số của phiên)

- Kết nối dùng để khởi động phiên mở từ 10:08:07 đến 10:10:24 UTC, chồng lên phần đầu của `cap5_1`. Trong lúc đó không có lệnh nào chạy qua kết nối, chỉ có gói giữ kết nối mỗi 15 giây.
- Chốt trước: không loại khung nào; báo số khung trong cửa sổ này và C50 của riêng lượt `cap5_2` bên cạnh kết quả gộp.

## 5. Kết quả kiểm của mục 4 (ghi sau khi mở số)

- 1018 trên 20.000 khung của `cap5_1` nằm trong cửa sổ SSH (đo bắt đầu sau khi khóa xung nên chỉ chồng khoảng một phút). So với trung vị cùng ô, cùng ảnh: trung vị lệch 0,000 ms, khoảng từ -0,29 đến +7,32 ms.
- 53 khung trễ trong cửa sổ đều thuộc hai ô bơm hộp vốn được dự báo là trễ: cap 190 là 50/50 (phần còn lại của lượt 939/950), cap 176 là 3/50 (phần còn lại 109/950). Không thấy dấu hiệu kết nối làm chậm phép đo.
- C50 ở 5 lõi: gộp 179,2; riêng `cap5_2` 174,4 (lệch -0,9% so với dự báo). Kết luận C1 không đổi.
