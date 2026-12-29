# Sai lệch và ghi chú so với PREREG_RT_RYZEN_20261229.md (chỉ thêm mục, không sửa mục cũ)

1. (29/12/2026, trước phiên chính) Mốc công khai trước khi đo là nhánh `prereg-commitment-20261229` (commit 121a560, 16:27:57 +07) chỉ chứa mã băm, không phải toàn bộ nhánh mã: kho GitHub công khai
   và các commit có ghi chú nội bộ. Tag `prereg-rt-ryzen-20261229` = 3c647e5 nằm trên máy đo và bản sao ở laptop; tác giả sẽ quyết việc push đầy đủ.
2. (29/12/2026, trước phiên chính) Trước tag đã chạy thử công cụ các phiên `tooltest`, `tooltest2`, `failtest` (cố ý hỏng), `soak_1`, `tooltest5` và e2e; `tooltest4` bị từ chối vì cây mã bẩn (file biên dịch
   `__pycache__` bị commit nhầm, đã gỡ). Smoke tại tag: 8/8 rc=0. Ở mọi lần chỉ xem mã thoát, số khung, cổng xung, số ứng viên, thời gian chạy; không đọc độ trễ. Raw của các lần này được giữ.
3. (29/12/2026, sau phiên chính) Phiên `full-01` chạy 16:37 đến 21:18 (+07), 4 giờ 41 phút (ước tính trước: 5,7 giờ), cả 8 bộ rc=0, đủ số khung. Nhật ký hệ thống: không có kết nối SSH nào từ 09:38 đến 14:18 UTC.
   Chép về laptop lúc 22:36: SHA-256 của tar và của 86/86 file khớp hai phía. Laptop mất điện khoảng 22:14, bật lại 22:33, tức sau khi phiên đã xong; máy đo không khởi động lại, dữ liệu không bị ảnh hưởng.
4. (sau khi thấy kết quả) DỰ ĐOÁN ALLOCATOR SAI CHIỀU. Dự đoán: nhánh dùng lại tensor nhiều page fault và chậm hơn nhánh bản sao. Đo được ở `allocv5`: ngược lại, nhánh dùng lại ít page fault hơn (trung bình 15 583 so với 17 838)
   và nhanh hơn 4,86 ms (KTC 95% 2,33 đến 7,38). Cũng khác phiên 28/11: khi đó trung vị page fault của nhánh tấn công là 0, lần này không đơn vị nào về 0 và nhánh tấn công chậm hơn ở cả bước forward.
   Hai kiểu nhánh sạch KHÔNG như nhau nên điều kiện "giải thích SAI" ghi trong PREREG không xảy ra, nhưng chiều lệch không ổn định giữa các phiên. Ở `allocv8` (320 px) gần như không có page fault.
5. (sau khi thấy kết quả) Các phân tích thêm sau, KHÔNG nằm trong PREREG: `verify_full.py` (tính lại độc lập, 900/900 giá trị khớp), `alloc_posthoc.py` (page fault theo đơn vị), `spikes.py` (khung trễ không do NMS), DMR theo từng ảnh.
6. `report_rt.py` (chỉ in bảng, không tính) nằm ngoài tag. Sau khi thấy bảng đã sửa một nhãn: cột N của nhánh sạch ở bộ rt01 trước đó in số ứng viên theo ngưỡng 0,25, nay in theo 0,01. Không số đo nào đổi.
7. Ở `allocv5`, `total_ns` lớn hơn tổng năm công đoạn khoảng 1 đến 2 ms mỗi khung (đơn vị trung bình; nhiều khả năng là lúc trả bộ nhớ khi hàm kết thúc, chưa kiểm). Phần này có trong tổng, không thuộc công đoạn nào. Các bộ khác: lệch dưới 0,05 ms.
8. (30/12/2026) Đính chính mục 3: chữ "mất điện" là suy đoán. Điều biết chắc: laptop tắt đột ngột khoảng 22:14 (nhật ký Windows ghi lần tắt trước không bình thường), bật lại 22:33; nguyên nhân chưa rõ. Phiên đã xong từ 21:18.
9. (30/12/2026) Giải đáp mục 7, chạy thử sau trên máy đo (480 khung mỗi cách): phần chênh trong `total_ns` là lúc trả bộ nhớ tensor khi hàm kết thúc. Để nguyên: trung bình 1,88 ms, 306/480 khung hơn 0,5 ms;
   giữ tensor sống rồi trả ngoài đồng hồ: 0/480 khung hơn 0,5 ms trong đồng hồ, và việc trả bộ nhớ tốn 1,88 ms ở ngoài. Chi phí này là thật, vẫn tính trong tổng.
10. (30/12/2026) Chẩn đoán khung chậm không do NMS, `full-diag-01`, luật đọc và mã đẩy công khai trước khi chạy (commit 7c84e3a). Khung chậm (hơn trung vị khối quá 5 ms): ngay sau NMS một luồng khoảng 7 ms 29/30000, không có NMS phía trước 0/30000
   (Fisher p = 3,7e-9); với `OMP_WAIT_POLICY=ACTIVE` còn 1/30000 (p = 5,7e-8 so với mặc định). Cả 4 lõi và 5 lõi đều cùng chiều. Theo luật: giả thuyết được ỦNG HỘ. Ở cả 30 khung chậm, thời gian thêm chỉ lệch tối đa 2,6 ms so với tổng thời gian
   các luồng xếp hàng chờ CPU, tức luồng phụ thức dậy rồi phải chờ tới lượt. Chưa ghi luồng nào nằm ở lõi nào nên chưa nói được vì sao phải chờ.
11. (30/12/2026) GIỚI HẠN CỦA KẾT LUẬN VỀ KERNEL THƯ VIỆN. Ở dữ liệu 04/12 (cùng máy, không dồn ngắt, thiết kế khác), `batched_nms` trễ 1 đến 5% số khung khi bơm từ 100 ứng viên, `nms` tới 0,5%, Ultralytics tới 2,5%, so với 0 đến 0,3% khi không bơm.
   Vậy "không phát hiện kernel thư viện trễ hạn" của full-01 mới đúng cho máy đã giảm nhiễu và thứ tự đo của phiên đó. Chưa chứng minh khác biệt là do ngắt. Phiên xác nhận (PREREG_RT_CONFIRM_20261229) kiểm trực tiếp điều này.
