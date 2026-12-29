# Kế hoạch chẩn đoán khung chậm không do NMS (viết 29/12/2026 trước khi chạy bản đầy đủ)

Khám phá, sau khi đã thấy kết quả full-01; không thuộc PREREG và không đổi kết luận nào của phiên chính. Bản thử (n = 60 mỗi điều kiện) không có khung chậm nào.

- Đo: co ảnh + forward YOLOv8n 320 px, một ảnh. Trước mỗi lần đo, xen kẽ ngẫu nhiên: không làm gì (`ngan`) hoặc NMS thư viện trên 2100 hộp rời nhau, một luồng, khoảng 7 ms (`dai`).
- 4 lõi (2-5) và 5 lõi (1-5). Hai chính sách OpenMP: mặc định, và `OMP_WAIT_POLICY=ACTIVE` (luồng phụ quay chờ, không ngủ). Thứ tự khối ở mỗi mức: mặc định, ACTIVE, ACTIVE, mặc định; mỗi khối 7500 lần cho mỗi điều kiện.
- Khung chậm: dài hơn trung vị của khối quá 5 ms (cùng ngưỡng với `spikes2.py`).
- Đọc kết quả: giả thuyết được ỦNG HỘ nếu ở chính sách mặc định tỷ lệ chậm của `dai` cao hơn `ngan` (Fisher hai phía p < 0,05, gộp hai mức lõi) VÀ dưới ACTIVE tỷ lệ chậm của `dai` thấp hơn mặc định (Fisher p < 0,05).
  Nếu chỉ có vế đầu: thứ tự có ảnh hưởng nhưng cơ chế chưa rõ. Nếu không có vế nào: không tái hiện được, ghi đúng như vậy.
- Ghi thêm schedstat từng luồng để xem luồng chậm vì xếp hàng chờ CPU hay vì lý do khác.
