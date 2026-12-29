# Sai lệch của phiên xác nhận Ryzen (chỉ thêm, không sửa)

1. **SSH chồng với đầu lượt đo đầu tiên.** Bản đăng ký ghi "trong lúc đo không SSH vào máy". Lệnh khởi động phiên của trợ lý giữ kết nối thêm tới khoảng 18:21:50 UTC để xem phiên đã chạy chưa, còn khung đo đầu tiên bắt đầu lúc 18:21:27.
   Kết nối gần như chỉ chờ, cuối cùng đọc nhật ký một lần. 618/32 000 khung của lượt `cores5/1_yen` (4 ảnh) nằm trong đoạn này, không khung nào của kernel thư viện trễ hạn.
   Không loại khung nào. Độ nhạy: bỏ cả 4 ảnh thì ô vòng lặp không cap với Overload ở 5 lõi YÊN đổi từ 20,40% thành 20,51%; các ô khác giữ nguyên tới hai chữ số thập phân (`results/rt_confirm_20261229/scripts/ssh_chong.py`). Sau đó không có kết nối nào tới khi phiên xong.
2. **Phân tích thêm sau khi thấy số:** các mục ghi "thăm dò" trong README (khung chậm theo độ dài NMS, công đoạn của khung trễ, ảnh luôn trễ, page fault theo nhánh). Chúng không đổi phán quyết nào.

Không có sai lệch nào khác về cấu hình, ảnh, nhiễu loạn hay luật phân tích. Các sửa đổi trước tag đã ghi trong bản đăng ký.
