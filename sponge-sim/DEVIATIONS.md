# DEVIATIONS — sai lệch so với PREREG

Mỗi mục: ngày, PREREG nào, thay đổi gì, lý do, đã thấy dữ liệu đo chính chưa.

(chưa có)

## 2026-10-21 — E2a: phân tích A/A post-hoc
- PREREG: `prereg/PREREG_E2a.md` (tag `prereg-e2a-20261021`).
- Thêm `studies/e2_proxy/e2a_posthoc_aa.py` -> `results/e2a/20261021T145544/posthoc_aa.json`.
- Lý do: sau khi thấy `summary.json:attack_induced_share` (mean dương ở mọi case dù mean ΔN ≈ 0 hoặc âm) và
  `noise_vs_effect` (clean–clean p90 13,6 ms), nghi chỉ số bị chi phối bởi cú vọt thời gian và thứ tự đo; cần A/A cùng công thức.
- Đã thấy dữ liệu: CÓ. Gắn nhãn POST-HOC; không thay kết quả định trước.

## 2026-10-21 — E5 (run `results/e5/20261021T151412`), ghi SAU khi thấy dữ liệu
1. **Verify ghim E4 chỉ kiểm cận trên.** Tiêu chí PREREG_E5 (CPU-time/wall ≤ |allowed|+0,15 và ≥70% tải trên CPU được phép)
   cho E4 "passed" với effective_cores = 0,963 (`raw_E4.jsonl` dòng 1, `verify.effective_cores`), tức 4 thread KHÔNG chạy
   song song trong phiên đo (smoke trước đó: 3,78; kiểm lại sau phiên: 2,7–3,35). Forward E4 (trung vị 131,447 ms) gần bằng E1
   một core (138,442 ms). Hệ quả: E4 được gắn nhãn "ghim đúng tập CPU, song song không xác minh"; KHÔNG tự động dùng cho E1.
   Đề xuất cho các lần sau: thêm cận dưới effective_cores ≥ 0,7·|allowed| (chờ duyệt, chưa sửa PREREG đã tag).
2. **Cờ trôi 3% bị kích hoạt ở gần như mọi khối** (P1 11/11, E1 9/11, E4 11/11; max |Δ| 0,240 / 0,338 / 0,881).
   Phân tích độ nhạy "bỏ khối có cờ" vì vậy không thực hiện được (n_images = 0 → NaN ở P1, E4; E1 còn 20 ảnh).
   Thiết kế ABBA/BAAB trong ảnh làm trôi chậm triệt tiêu trong tỷ số A/A, nên endpoint chính vẫn tính được; nhưng
   ngưỡng 3% với benchmark tham chiếu hiện tại không phân biệt được khối tốt/xấu trên laptop này.
3. Trong phiên P1 (chạy đầu tiên), một lệnh Python ngắn (<1 s, sửa file script E1) đã chạy song song. Không loại dữ liệu.

## 2026-10-21 — Đổi profile chính P1 → P1_cpu2 (quyết định của nhóm, sau E5 và smoke E1)
- Lý do: smoke E1 cho verify CPU 0 effective_cores 0,394 (< cận dưới 0,5); CPU 0 thường gánh ngắt/tác vụ hệ thống.
- Thay đổi: `hw.profiles` thêm `P1_cpu2` = logical đầu của P-core thứ hai (logical 2). Tên `P1` giữ nghĩa CPU 0 cho lịch sử E5.
- `studies/e5_protocol/run.py` (đã tag prereg-e5) được sửa SAU tag: thêm `--profiles` và cận dưới verify 0,5 cho P1_cpu2.
  Giao thức đo (ảnh, số lần, ABBA, công đoạn, tham chiếu) KHÔNG đổi. Run A/A P1_cpu2 dùng để lấy MDE cho PREREG_E1.
- Đã thấy dữ liệu: có (E5 đầy đủ + smoke E1). Run A/A P1_cpu2 chưa chạy (máy đang bận lúc quyết định: CPU 2 ở 75%).

## 01/11/2026 — A/A P1_cpu2 (AA_P1cpu2_20261101)
- Toi (Claude) chay analyze.py tren file raw dang duoc ghi trong luc phep do dang chay (tuong tien trinh nen da ket thuc vi thong bao cua cong cu). Tao tai CPU ngan ngay khi do khoi 1. Co drift gan o khoi 1 va 3 (khoi 3 khong ro nguyen nhan). Giu moi du lieu; bao cao ca ket qua day du va ket qua loai 2 khoi co drift (xem PROGRESS). summary.json cuoi duoc tao lai sau khi do xong.

## 02/11/2026 — E6 lan 1 dung giua chung (ultra_native, N = 6); sua backend va chay lai tu dau
- Lan 1 (results/e6/E6_P1cpu2_20261101, 152015 dong raw) dung voi ValueError o backends.py (Ultra.run) khi mot don vi co dung N=6 ung vien: ultralytics coi tensor shape[-1]==6 la dau ra end-to-end va tra ve khong kem chi so. Du lieu lan 1 KHONG dung de bao cao (khong hoan tat, giu nguyen thu muc, khong xoa).
- Sua: Ultra.prepare them 1 cot diem 0 khi n==6 (bi loai boi nguong conf > 0.0 nen khong doi tap giu lai; kich thuoc tensor 6->7 cot, anh huong thoi gian khong dang ke nhung chua dinh luong). Test moi: tests/test_backends.py::test_small_n_including_six_keeps_same_set (N=0,1,5,6,7); 57 test nhanh pass.
- E6 chay lai tu dau vao results/e6/E6_P1cpu2_20261102 (cung PREREG_E6, cung patch SHA256). Loi nay chi xuat hien khi N=6 tren backend ultra_native; E1 (N danh theo luoi) khong gap loi.

## 02/11/2026 — E6: thiếu nhánh clean ở 640 px
PREREG_E6 (tag prereg-e6-20261101) chỉ có nhánh `clean` ở 320 px; C2 và C4 đo ở 640 px nên tỷ số toàn trình 3,5–3,6 là chi phí độ phân giải (results/e6/E6_P1cpu2_20261102/summary.json:arms.C2.total_tv_nms). Phát hiện sau khi đo. Không dùng C2/C4 để kết luận tác động patch ở 640 px. Đề xuất bổ sung: prereg/PREREG_E6_addendum_clean640.md (chưa tag, chờ duyệt).

## 02/11/2026 — A/A 640 px và E6-A1: drift tham chiếu rất cao
- A/A 640 px (`results/e5/AA640_P1cpu2_20261102`): ghim PASS (0,756) nhưng 8/11 điểm tham chiếu bị cờ, lệch tối đa 18%. MDE toàn trình 1,9%.
- E6-A1 (`results/e6/E6A1_P1cpu2_20261102`): ghim PASS (0,951) nhưng 9/11 điểm bị cờ. Khối 3 (09:55) benchmark tham chiếu chậm 12 lần (115,7 ms so với 9,75 ms lúc đầu); khối 3→4 kéo dài 27 phút (bình thường ~5 phút); các khối 4–9 chậm hơn 9–154%. Máy bị một tải khác chiếm trong khoảng 09:41–10:45; nguyên nhân chưa xác định. Trong thời gian này trợ lý có chạy các tác vụ đọc/ghi tệp và soạn văn bản (nhẹ) và người dùng có thể đã dùng máy; không loại trừ được.
- Xử lý theo PREREG: giữ trong phân tích chính, báo kèm. Kết quả chính: không tỷ số toàn trình nào của C2/C4 so với clean640 có cận dưới CI vượt 1 + MDE (1,9%); các CI rộng (ví dụ C4 torch_pure 1,131 [1,005; 1,317]). Không đủ tin cậy để kết luận về 640 px.
- Đề xuất (chờ người dùng duyệt): chạy lại E6-A1 (cùng mã, cùng tag prereg-e6a1-20261102, thư mục run mới) và nếu cần A/A 640 px, khi máy rảnh thật và trợ lý không chạy bất kỳ tác vụ nào song song. Run hiện tại giữ nguyên, không xóa.

## 02/11/2026 — Đo lại A/A 640 px và E6-A1 (người dùng yêu cầu, không chờ máy rảnh)
- Cùng mã, cùng tag `prereg-e6a1-20261102`, thư mục mới `results/e5/AA640_P1cpu2_20261102b`, `results/e6/E6A1_P1cpu2_20261102b`; lần đo đầu giữ nguyên. Trong lúc đo trợ lý không chạy việc gì khác (quy tắc 9).
- A/A 640 px lần 2: ghim 0,953; 3/11 điểm tham chiếu bị cờ, lệch tối đa 3,8%; MDE toàn trình 0,69% (lần 1: 1,9%, 8/11, 18%). E6-A1 lần 2: ghim 0,945; 7/11 điểm bị cờ nhưng lệch tối đa 7,9% (lần 1: 9/11, một khối chậm 12 lần).
- Bài báo dùng lần đo 2 làm số chính cho 640 px (sạch hơn rõ rệt), nêu lần 1 trong Bảng sai lệch. Đây là lựa chọn sau khi xem chất lượng (drift), KHÔNG dựa trên giá trị tỷ số; tỷ số N giống hệt nhau (tất định).
- E9: endpoint đăng ký dùng MDE 640 px của lần 1 (1,9%) và dữ liệu E6-A1 lần 1 cho Phần B; giữ nguyên làm kết quả chính. Phân tích độ nhạy (ngoài đăng ký): với MDE 0,69% của lần 2, N* ở 640 px không đổi trừ một ô (torchvision theo lô, hỗn hợp: 3000 -> 1000); Phần B trên E6-A1 lần 2 cùng chiều (PyTorch thuần Δ 0,69 [0,57; 0,81]; torchvision nms 0,03 [-0,11; 0,14]; hai cài đặt phân biệt lớp tệ hơn).

## 03/11/2026 — Bất đối xứng trong phép đo toàn trình của E6/E6-A1/E6-A2: bước chèn patch nằm trong vùng bấm giờ của nhánh có patch
- Phát hiện khi viết mục "ngưỡng Δt_NMS" theo góp ý GVHD: trong `studies/e6_remeasure/run.py` (hàm full()), nhánh có patch gọi `insert` bên trong vùng đo, nhánh sạch thì không. Mức tăng toàn trình 1,1–1,5% của mọi patch (kể cả patch không làm N đổi) vì vậy gồm chi phí chèn.
- Đo chẩn đoán riêng (post hoc, ghim lõi, `studies/diag_insert/run.py` -> `results/diag_insert/insert_cost_20261103.json`): insert 0,354 ms (320 px, patch 64), 1,658 ms (640 px, patch 128), 0,535 ms (640 px, patch 64).
- Hiệu chỉnh (post hoc, `studies/amdahl/threshold_check.py` -> `results/amdahl/threshold_check_posthoc.json`): R_corr = t_patched / (t_clean + t_insert). Sau hiệu chỉnh, tỷ số toàn trình torchvision của C1, C3, B1–B4, C2 có KTC chứa 1 hoặc sát 1 (vd C1 1,006 [0,999; 1,014], B4 1,001 [0,994; 1,007]); C4 640 px 1,009 [1,002; 1,016].
- Giới hạn của hiệu chỉnh: t_insert đo ở phiên khác. Không sửa mã E6 (giữ nguyên để tái lập); E9 (tiêm) và E10 (nhiễu loạn áp dụng ngoài vùng đo) không bị ảnh hưởng. Bài báo cáo cả số chưa hiệu chỉnh và đã hiệu chỉnh.

## 03/11/2026 — Sửa lỗi chèn patch: thí nghiệm E11 thay cột toàn trình của bảng patch
- GVHD không chấp nhận số hiệu chỉnh bằng phép trừ (t_insert từ phiên khác) làm kết quả chính. Mã đo mới `studies/e11_patch_remeasure/run.py`: ảnh đầu vào dựng ngoài vùng đo, mọi nhánh đo cùng `pipeline_fn`. Test hồi quy `tests/test_e11_symmetry.py` (3 test: cùng chuỗi thao tác trong vùng đo ở nhánh sạch và nhánh patch; hàm đo không tham chiếu insert; ảnh patch chỉ khác ảnh gốc ở vùng patch).
- Kiểm các phép đo khác: (1) E6 nhánh 640 px (E6-A1, `studies/e6_remeasure/run.py:199`, cùng hàm full()) có CÙNG lỗi: C2/C4 tính insert, clean640 không. (2) E9 tiêm toàn pipeline (`studies/e9_pipeline/run.py:102,116-122`): ảnh nạp một lần trước vòng ô, ứng viên tiêm dựng sẵn (`:92`); trong full() mọi ô cùng forward → tau_filter → prepare → run; không có thao tác riêng theo ô ngoài kích thước đầu vào NMS. Không bị lỗi. (3) E10 tấn công toàn ảnh (`studies/e10_reference/run.py:84`): nhiễu loạn cộng vào ảnh trước khi đo, full() (`:103-108`) giống hệt cho clean_a/clean_b và nhánh tấn công. Không bị lỗi. (4) E1/E5 không có bước chèn.
- Thiết kế E11 cân: mọi nhánh trên cùng 100 ảnh, seed 0–4; thêm hai nhánh sạch mỗi canvas để có sàn nhiễu trong phiên. Bỏ R_sg/R_tanh. Smoke 2 ảnh `results/e11/smoke_20261103` (chỉ kiểm chạy, không dùng số).
- Số hiệu chỉnh cũ (`results/amdahl/threshold_check_posthoc.json`) chuyển sang tài liệu bổ sung, nhãn "kiểm tra chéo, post hoc". Dữ liệu E6 cũ giữ nguyên.

## 03/11/2026 — Bảng sinh tự động: các số cũ làm tròn tay hoặc sai, phát hiện khi sinh lại từ tệp tóm tắt
- Mọi bảng số của paper_vi giờ sinh bởi `paper_vi/tables/make_tables.py`; `check_numbers.py` đối chiếu số trong phần Kết quả với nguồn. Khi sinh lại, phát hiện số cũ lệch nguồn (chi tiết cũ → mới trong `REPORT_Q3.md` mục b): lọc điểm có giới hạn 0,39 → 0,46 ms (sai); NMS nhân thư viện sau tấn công 4,6 → 4,5 ms; tương quan trong cùng ảnh 0,36–0,73 → 0,27–0,73; một số ô làm tròn tay lệch một đơn vị cuối (1,58 → 1,57; 0,90 → 0,89; 1360 → 1356). Câu "top-300 giảm 72 đến 650 lần" chỉ đúng cho hộp rời nhau; khoảng đủ 12 ô là 3,66–653.
- Mới công bố: N* "đo" trong phân tích Amdahl (trung bình log-tỷ số so với trung vị ba ô N=0) khác N* của bảng ngưỡng (trung bình tỷ số, theo E9 analyze) ở 3/48 ô; cả hai giữ nguyên, ghi chú trong bảng.
- Mô tả E10 (ms NMS và toàn trình) trước đây không có tệp nguồn: thêm `studies/e10_reference/stage_medians.py` (post hoc, chỉ đọc bản ghi thô) -> `results/e10/E10_P1cpu2_20261102/stage_medians_posthoc.json`.
- Ultralytics: không có log cảnh báo của thư viện; từ mã (`max_nms=30000`, `time_limit=2.0+0.05`) và thời gian NMS lớn nhất trong bản ghi thô (E1 183 ms, E9 139 ms, E10 92,6 ms) suy ra giới hạn không thể đã kích hoạt. Không đo lại.

## 03/11/2026 — Đổi tiêu đề và khung đặt vấn đề (GVHD duyệt)
- Tiêu đề mới "Tấn công cạn kiệt tài nguyên qua NMS có thực sự làm chậm bộ phát hiện? Một nghiên cứu đo lường trên CPU ghim lõi"; viết lại Giới thiệu, đóng góp, tóm tắt, từ khóa, Kết luận, thêm một đoạn giả thuyết trong Thảo luận. Chỉ đổi cách diễn đạt: KHÔNG đổi giả thuyết, endpoint hay quy tắc quyết định đã đăng ký, không đổi số. Chi tiết: REFRAME_REPORT.md.

## 03/11/2026 — E11 lần 1: drift rất cao, kết quả kém tin cậy theo quy tắc PREREG_E11
- Bằng chứng seed chọn trước: `git show prereg-e6-20261101:sponge-sim/prereg/PREREG_E6.md` dòng 20 "Seed patch 0–4 (5 trong 10 seed của E7; chọn cố định, không chọn theo kết quả)" (tag 01/11/2026 18:11 +0700) -> giữ seed 0–4.
- Tag `prereg-e11-20261103` (commit ff4f59b, 11:32 +0700) đặt trước khi đo. Run `results/e11/E11_P1cpu2_20261103` (11:35–13:47): ghim PASS (0,976) nhưng 11/11 điểm tham chiếu bị cờ; khối 0 đã chậm 18% so với tham chiếu đầu phiên, khối 7 và điểm cuối chậm 219% và 185%. Sàn nhiễu toàn trình trong phiên 7,49% (tv_nms) và 7,63% (torch_pure) ở 320 px, 4,79%/4,46% ở 640 px (A/A riêng trước đó: 0,55% và 0,69%); t_total sạch 59,7 ms ở 320 px (phiên E6: 50,8 ms). Trợ lý không chạy tác vụ nào trong lúc đo (chỉ khởi chạy và chờ thông báo); nguyên nhân không xác định (tải khác trên máy, nhiệt hoặc chế độ nguồn).
- Theo PREREG_E11 (> 3/11 điểm bị cờ): báo cả hai phân tích, coi kết quả chính là kém tin cậy, đề xuất đo lại. Phân tích độ nhạy định trước (bỏ khối bị cờ) không còn ảnh nào. Kết quả chính (chỉ để ghi nhận, KHÔNG đưa vào bài): không nhánh nào có cận dưới KTC vượt 1+MDE trong phiên; với MDE 7,5% điều này gần như không mang thông tin. Tỷ số N giống E6 (tất định). Bài giữ `\todo{chờ số Việc 1}`; `paper_vi/tables/make_tables.py` chỉ dùng một run E11 khi được ghi vào `E11_ACCEPTED` (hiện None).
- Không xoá run này.

## 03/11/2026 — Tách so sánh theo mô hình (YOLOv5s / YOLOv8n); ngưỡng N* chính = cách tính đăng ký trước
- Tóm tắt và Q3 trước đây so N của biến thể tấn công toàn ảnh (YOLOv5s) với ngưỡng N* của YOLOv8n. Sửa: kết luận YOLOv5s chỉ dùng t_total và MDE của chính phiên YOLOv5s; thêm cột post hoc Δt* = MDE × t_total (6,2–7,7 ms) và ΔNMS trung vị (4,3–7,4 ms) vào bảng tấn công. Mô hình Amdahl của E10 (đăng ký trước) vốn đã dùng t_total sạch của phiên YOLOv5s và đường cong NMS tiêm tổng hợp (chỉ phụ thuộc tập ứng viên); ghi rõ trong chú thích.
- Bảng N*: cột "Đo" (E9 analyze, đăng ký trước) là kết quả chính; N* "đo" trong bảng Amdahl (gộp log-tỷ số) ghi là phân tích độ nhạy.

## 03/11/2026 — Bảng patch: thay cột toàn trình đo bằng cột DỰ ĐOÁN (dừng mọi phép đo mới theo quyết định của người dùng)
- Kiểm mã E6 (`studies/e6_remeasure/run.py`): ảnh có patch dựng ở `:168` (trước forward), bộ đếm lọc điểm và NMS ở `:190-191` chỉ đo `pv.tau_filter` và `b.run` (prepare trong setup ngoài vùng đo); `insert` chỉ nằm trong `full()` ở `:199`, tức bộ đếm toàn trình. Vì vậy cột N_tau và tỷ số NMS của E6 hợp lệ; chỉ cột toàn trình bị lỗi.
- Lỗi chèn patch (E6/E6-A1/E6-A2): đã ghi ở mục 03/11 trước. E11 lần 1 bị loại vì drift (11/11 cờ, MDE trong phiên 7,5%).
- Quyết định: bảng patch giữ N_tau (τ 0,01 và 0,25) và tỷ số NMS từ E6; bỏ cột toàn trình đo; thêm cột dự đoán Amdahl R_pred = 1 + ΔNMS/t_total (ΔNMS đo vi mô theo cặp ảnh × seed, t_total ảnh sạch cùng phiên E6; `results/amdahl/threshold_check_posthoc.json:arms.*.r_pred`), so với 1 + MDE của A/A. Bảng tài liệu bổ sung chứa số toàn trình E6 (đo và hiệu chỉnh) bị bỏ khỏi bài; dữ liệu giữ trong kho. Hình 6 khung phải vẽ R_pred.
- YOLOv5s: phân rã post hoc từ bản ghi thô E10 (`studies/e10_reference/stage_decomp.py` -> `stage_decomp_posthoc.json`): NMS giải thích 50–68% mức tăng toàn trình; phần còn lại 3,3–5,3 ms, KTC loại 0 ở 4/6 ô, không tách được giữa lan truyền thuận, giải mã, lọc điểm, dựng đầu vào. Giả thuyết (chưa kiểm chứng) ghi ở Thảo luận.
- Chuẩn bị sẵn `prereg/PREREG_E11b.md` (chưa tag) kèm tiêu chí chất lượng định trước và checklist máy.

## 03/11/2026 — Thêm bảng số ứng viên của các YOLO mới hơn (X2, lịch sử, post hoc); bỏ các mục chờ điền
- Theo yêu cầu người dùng: thêm Bảng tab:x2 (YOLOv8n/v8s/YOLO11n/11s/YOLOv12n), tính lại từ outputs/x2_architecture_20261020 (chỉ đọc; script nguồn experiments/x2_architecture_boundary.py sha256 aebe1f5f…, khớp manifest) bằng studies/x2_counts/analyze.py -> results/x2_counts/summary_posthoc.json; KTC bootstrap hai tầng mới; tỷ số khớp pooled_mean_ratio đã lưu. Chỉ đếm ứng viên (tất định); không dùng nms_ms (chưa ghim lõi); loại Faster R-CNN/RetinaNet/SSDlite (đếm sau NMS). Lưu ý: GVHD từng yêu cầu cắt các nhóm lịch sử; bảng này ghi rõ nhãn lịch sử, post hoc, không đăng ký trước.
- Bỏ khỏi bài các mục chờ điền: ORCID, CRediT, DOI Zenodo (theo yêu cầu người dùng).

## 03/11/2026 — Tài liệu tham khảo: chỉ giữ tạp chí Q1/Q2 và hội nghị CORE A*/A/B, chuyển sang APA 7 (author-year)
- Bỏ 9 mục (arXiv, workshop, phần mềm); viết lại các câu dẫn liên quan. 31 mục còn lại sinh bằng paper_vi/tables/make_refs.py. Không đổi số liệu hay kết luận.

## M1 full (tag prereg-m1-20261104, run results/m1/M1_P1cpu2_20261104) — TRƯỢT cổng chất lượng, 04/11/2026
- Thời điểm: sau khi đo xong (52,1 phút). Đã thấy dữ liệu.
- Lý do: throttle nhiệt. Tham chiếu ổn định ±2–7% đến block 17 (~36 phút), rồi từ block 18 nhảy +20–42% và ở lì đến hết.
  15/26 điểm tham chiếu bị cờ (>3%), max 42,5%. Vi phạm tiêu chí PREREG_M1 (≤2/N cờ). pin_end effective tụt 0,983→0,827.
- Nguyên nhân: 52 phút tải liên tục 1 lõi (các ô retina=True K cao ~0,9 s/mask) làm i5-1335U throttle. KHÔNG do chạy song song
  (quy tắc 9 đã tuân: chỉ tiến trình đo chạy).
- Kiểm độ nhạy (phân tích, không đo mới): tỷ số TRONG-ẢNH trên 36 ảnh sạch (block 0–17) ~ y hệt toàn bộ 50 ảnh
  (vd retinaTrue K300 4,172 vs 4,166; retinaFalse K300 1,153 vs 1,152). Vì baseline và patched đo gần nhau trong cùng block,
  throttle triệt tiêu trong tỷ số. => KẾT LUẬN K* (retinaFalse 300, retinaTrue 50) VỮNG, nhưng run này KHÔNG dùng làm bảng chính.
- Xử lý: giữ nguyên run (quy tắc 1). Cần M1b sạch (thêm nghỉ giữa block để hạ nhiệt và/hoặc giảm số ảnh/chia phiên) để qua cổng;
  run này + kiểm độ nhạy làm bằng chứng phụ cho tính vững.

## M1b (tag prereg-m1b-20261104, run results/m1/M1b_P1cpu2_20261104) — CŨNG TRƯỢT cổng, cooldown phản tác dụng, 04/11/2026
- Đổi so với M1: 30 ảnh, nghỉ 25 s/block. Chạy 48,4 phút. Đã để máy nguội trước.
- Kết quả cổng: 7/16 điểm tham chiếu bị cờ, **max 182,5%** (tệ hơn M1 42%). MDE total phình: retinaTrue 5,46%, retinaFalse 7,63%
  (M1: 1,5/1,8%). TRƯỢT tiêu chí ≤2 cờ.
- Giả thuyết nguyên nhân: các cửa sổ nghỉ 25 s đưa lõi vào trạng thái idle sâu + có thể để Windows chạy tác vụ nền bị hoãn
  khi máy tải; reference ngay sau nghỉ bắt đúng lúc ramp-up/contention → spike. Tức cooldown dài phản tác dụng trên máy này.
  (Vẫn tuân quy tắc 9: trợ lý không chạy gì song song.)
- Dù vậy kết quả CHÍNH vững qua M0/M1/M1b: retinaTrue K*=50, tỷ số toàn trình K=300 ≈ 4,17–4,23 lần (detected dù MDE 5%).
  Mô hình ngân sách đạt cả 6 ô. Chỉ hiệu ứng retinaFalse (proto-res, ~8–15%) bị chìm vì MDE phình — không tách được ở phiên này.
- Kết luận vận hành: laptop i5-1335U KHÔNG ổn định cho phiên đo đơn-lõi ~40 phút (drift tái diễn, đã ghi ở quy tắc 9).
  Bảng chính sạch nên lấy từ môi trường ổn định (GPU/Linux thuê — vốn là trục thiết bị M2) hoặc phiên RẤT ngắn (≤15 ảnh) chạy
  trước khi throttle; KHÔNG dùng cooldown dài. Giữ nguyên cả hai run (quy tắc 1).

## GPU 06/11/2026 — SỬA: "16–20×" là biến động NMS của ultralytics, KHÔNG đáng tin làm số chốt
- Chẩn đoán (diag.py, GPU sạch, N_tau=3625): non_max_suppression của ultralytics trên ảnh tấn công = **162–175 ms lặp lại ổn định**.
  NHƯNG gpu_mechanism.py gọi HÀM Y HỆT, ~3000 ứng viên, lại ra **0,8 ms**. torchvision.ops.batched_nms cùng ứng viên = **0,45 ms**.
- Kết luận: chi phí NMS ultralytics trên cấu hình hộp đối kháng **cực kỳ biến động (0,8–175 ms)** và phụ thuộc cài đặt; torchvision nhanh ổn định.
  => Con số "toàn trình chậm 16–20×" (gpu_extra/gpu_decomp) là do bệnh lý NMS ultralytics ở một số cấu hình, KHÔNG phải tính chất thiết bị. BỎ khỏi claim chính.
- SỐ ĐÁNG TIN (lặp lại, CI hẹp): **chi phí MASK theo K** — M1-GPU full-res K=300 ~2,0× (tight CI); mask_full ~6,5 ms ở K=300 vs ~0,3 ms clean.
  Và **tấn công đẩy K tới trần** (3→300). Đây là phần nên dùng cho bài; phần NMS cần đo với backend cố định + nhiều ảnh trước khi kết luận.

## 06/11/2026 — M4 smoke prospective: khác biệt NMS có cơ chế chọn kernel theo import
- Tag prereg-m4-nms-dispatch-20261106 (e16f9ed) trước smoke; run mới results/m4_nms_dispatch/m4_smoke_20261106. Không sửa run cũ.
- Source Ultralytics thực chọn torchvision.ops.nms nếu torchvision có trong sys.modules, ngược lại TorchNMS.nms. diag/decomp cũ không import torchvision, mechanism có import. M4 ép cùng wrapper chỉ đổi kernel trên cùng prediction tensor: đầu ra khớp 4/4 clean/attacked records; attacked pure ~97–111 ms, tv ~0,83–0,91 ms trên 2 ảnh. Đây là SMOKE, không phải bằng chứng đa ảnh đầy đủ.
- Sửa cách diễn giải trước: chênh lệch giữa script có thể giải thích bởi backend ẩn khác nhau, không tiếp tục gọi là dao động ngẫu nhiên cùng backend. Chưa chứng minh mọi chênh lệch lịch sử đều do một nguyên nhân này.
- Reference 2 cờ, A/A MDE smoke rất lớn vì n=2 (25%/55%); không đưa số smoke vào paper hoặc thay CPU M1 trượt cổng. Chờ duyệt full 20 ảnh theo sponge-research §1.4. Báo cáo docs/reports/M4_NMS_DISPATCH_SMOKE_20261106.md.

## Codex 06/11/2026 — prospective full runs, native YOLO26 và COCO đầy đủ
- Người dùng duyệt chạy full mọi việc sau smoke. M4 full20 chạy dưới tag prereg-m4-nms-dispatch-20261106; 4 reference flags >2 => quality FAIL. Giữ nguyên; same-tensor kernel outputs khớp40/40. Import-dependent kernel selection được xác nhận từ source, không còn diễn giải như cùng backend biến động ngẫu nhiên.
- M2/M3 mới tag prereg-m2-m3-confirmation-20261106 (a15e14e) trước chạy. M3 smoke dừng ở assert end2end trước khi forward/tạo run-dir: checkpoint có one2one nhưng cờ unset. Amendment A (0f81289, tag prereg-m3-native-amendment-a-20261106) bật target.end2end=True trước kết quả; không đổi dataset/threshold/objective. Lượt full20: source K median2,5→270, native target2→3; target0/20 đạt50. Không suy immunity hoặc tấn công trực tiếp YOLO26.
- M2 CPU1 full20: pin/load pass nhưng10 flags => FAIL. CPU4: affinity2–5, verify~3,97 effective,0 flags=>PASS. GPU2 flags=>PASS. Full-res ratioK300/K10 CPU4=3,9505 [3,9141;3,9957], GPU=1,9256 [1,9188;1,9337]; K*=50 cả hai. Đây là workload mask TIÊM, không phải latency attack thật.
- M4B follow-up (b0839dd/tag prereg-m4b-fixed-pipeline-20261106) định trước sau biết M4 fail: replay cùng20 input M3, fixed-tv, tăng global warmup50 và reference15, bỏ slow pure schedule. Có3 flags=>FAIL; giữ làm diagnostic, không chạy lại tới khi pass. CHƯA có headline real-attack total đủ cổng.
- COCO tag prereg-coco-defense-20261106 trước setup/smoke. Amendment A dùng YAML của Ultralytics vì thiếu PyYAML; B lấy cùng labels URL bằng curl local TLS verified vì Python remote thiếu CA, resume ZIP byte-identical; C sau smoke baseline16 sửa truy cập validator instance (một baseline smoke đã thấy, chưa full/defense), không đổi metrics/caps. Full8 tổ hợp×5000 hoàn tất, metric arrays replay8/8 sai số0. Dữ liệu official val2017 images + polygon labels; báo Ultralytics metrics, không giả là official COCO API.
- Cap workload tag prereg-cap-workload-20261106 trước đếm: output50 vẫn1728–3744 kernel candidates; preNMS300 kernel=300/20ảnh, Kmedian98. Không gọi cap50 vô hiệu toàn bộ vì K*=50 vẫn có thể detect chi phí mask. Không kết luận latency phòng thủ từ count.
- Các source/receipt/manifest/raw/tensor đều backup ZIP183files có SHA/CRC và input/weight hashcheck. Không sửa outputs/**/run cũ, không đổi nguồn điện. Xem docs/reports/FULL_SEGMENTATION_CODEX_20261106.md và source selectors.

## 06/11/2026 — stability continuation và mở rộng COCO-val500
- User yêu cầu tiếp tục tối ưu và tăng ảnh; đã bật lại SSH. Campaign affinity controls-only một lần chọn all18 theo rule định trước. M6 full3 session sau exact lock/tag có14/14/10 flags (FAIL tất cả), giữ ratios1,925/1,976/1,960 làm diagnostic בלבד, không lên timing headline.
- Diagnostic matched-load mới có PREREG/tag trước chạy, w5/w50/w200 flags4/6/9, selected=null; tuân STOP, không chạy M7. NVML snapshots P1,mem13801MHz,SM2760–2775MHz chưa giải thích reference đổi mức. Không nới gate, không đổi điện/xung/driver.
- Mở rộng riêng COCO val500, seed20261106, uniform sample trước chạy, disjoint20 COCO128. Tag prereg-val500-20261106 trước smoke/full. V8n+11n tối ưu riêng mỗi ảnh,1000source cases,8.000 count records,4cap variants×clean/attack. PGD100steps eps16/255 giữ nguyên, batch4 là cấu hình prospectively fixed và có thể khác số học với batch1; không gọi bitwise replication. Target26 cùng nhiễu source8 native one-to-one, không NMS.
- K median source v8n4→300,11n3→300;500/500 đạt100 cả2;296/500 và434/500 chạm300. Target native median3→3,0/500≥50. Không suy immunity, không suy latency từ thời gian PGD. Không gộp cohort500 với20/30 cũ.
- QA tag qa-val500-replay-20261106 trước replay.375 NPZ hashes,1000source-case budgets,1000native count checks và8.000source count replay đều qua; mismatch0. Delta reconstruction roundoff được nêu trước QA, không sửa raw theo replay. Verifier local sửa chuẩn hóa path Windows→ZIP POSIX, không đổi data.
- Backup mới421files,1339270886bytes,SHA256c8e4e9613b98d652178e2db4c7e7f0de6af4e7c3708db83c2cd68f3c455203ad, kiểm CRC/hash/coverage/budget local. Không commit ZIP1,34GB vào Git; receipt/raw/summary/code/figures lưu riêng.
- Full mAP5000 trước đó dùng letterbox/conf0,001; count/attack500 dùng resizevuông/conf0,25. Không coi đây là accuracy–latency curve cùng preprocessing, chưa có AP trên attack500. Chi tiết VAL500_CODEX_20261106.md.

## 06/11/2026 — nested1500, five starts và phân biệt đường tấn công YOLO26
- User yêu cầu 1000/1500 ảnh và nhiều seed, xác nhận còn5–6 giờ. Thí nghiệm mới đặt trước toàn bộ cohort/64audit/start-key/budget/endpoint; 500 cũ được đo lại dưới engine đồng nhất, không tái dùng số cũ hoặc gọi hai prefix là tái lập độc lập.
- QA-only resource pilots trước tag khoa học, trên OLD4: unfused CUDAgraph batch4 vượt gate số học và nhanh nhất các batch eligible. Mọi cấu hình fused không đạt gate score/gradient nên loại, không nới tolerance. Source pilot/fusion JSON được giữ.
- Static+diagnostic tách lời giải0/500: gpu_extra partB cũ tự tối ưu target26-many;500 mới chuyển nhiễu từv8 vào native26. Installedhead detach chỉ khi training. Diagnostic riêng tag prereg-diag26-20261106 trước4 ảnh: finite/nonzero inputgradient cả2head; self-many nativeK105–300, transfer1–4. Không coi4ảnh là kết quả population.
- Tag prereg-nested1500-five-starts-20261106 trước smoke80cases; smoke hoàn tất. Amendment A sau smoke/trướcFULL: không so sánh float gradientcosine startup bằng equality khi resume; compare fixed provenance/config và append resume QA. Không đổi seed/cohort/objective/budget/analysis. Full dưới tag prereg-nested1500-resume-amendment-a-20261106.
- Exactadv prospective chỉ64audit IDs mọi task/start; all30k lưu detections/candidatevectors/nativeoutputs+inputSHA. Prior500 full deltas giữ nguyên. Không được gọi non-audit cases là fullinputreplay.
- Phân tích hai tầng triển khai cụ thể: lấy lại ảnh rồi năm start bên trong từng ảnh được lấy, cùng draw cho paired endpoints;20k RNG20261106. Wilson perstart/any-start dùng n=ảnh. Cap variants là descriptive,CI bootstrap chính cho ownK và native-transferK. Không mở timingcampaign mới trong khi countPGD đang chạy.

## 06/11 — kiểm độ nhạy bootstrap SAU khi xem summary1500
- Full30000case xong,không đổi/xóa/sửa raw. Native26-many median củaimage-mean5starts=287.8 nhưng CIpercentile hai tầng=[288.4,292.0],không chứa point. Giữ nguyên registered summary;không kéoCIđểđẹp hoặc đổi endpoint saukếtquả.
- Phân tích thăm dò mới bootstrap_sensitivity.py:reproduce chính xác registeredmedianCI cho6endpoints×2cohorts;reportbootstrapcenter/shift vàCIimage-only cùngouterdraws,conditionaltrên5starts đãthấy. Không gọiimage-onlyCI làthaythế độbấtđịnhimage×start. Chưa chạy sensitivity lúcghi mục này; đãbiếtprimaryoutcomes. Tag analysis-median-sensitivity-20261106 làanalysis,KHÔNG retroactivePREREG.
- Sensitivity đãchạy:12/12registeredmedianCIreproduceexact. N1500target-manybootstrapmedian290.2(shift+2.4),conditionalimage-onlyCI[286.5,289.6]. GiữregisteredCI[288.4,292.0],báocáotrõtrongpaper/report,khôngđiềuchỉnhsauquan sát.
- ArtifactQA: GitWindowscore.autocrlf=true làm2JSONcohort/lockruntimeCRLFkhácGitLF;semanticJSONexactmatch,archivegiữruntimebytes. Code/protocolbyte-exactvớitag. Bổsungrule-textchỉnewresults/large_seed_20261106 vànewnestedTeX/source-map;renormalizeINDEXđểGitgiữexactdownloadedrawbytes,khôngsửaworkingraw. ĐãkiểmGitHEADrawJSONL của2stagekhớpSHAreceipt. OriginalPREREGtagkhôngbịđổi.

## 07/11 — audit source/raw sau quan sát, không có timing mới
- M6 flags14/14/10 và MDE/completeness/rawSHA tái tính khớp summary cũ. Session2 có14reference nhanh hơn baseline >3%; không gọi mọi drift là nóng/chậm dần. Không thay cổng hoặc quyết định FAIL. Audit mới docs/reports/ARM_PREFLIGHT_AUDIT_20261107.json, script studies/arm_preflight_v2/audit_saved.py chỉ đọc run cũ.
- PinA36 cũ không có per-TID mask/ticks/state để chấm lại active-only; all4FAIL giữ nguyên. Main-only pin và lastCPU luồng ngủ là giả thuyết harness, không phải nguyên nhân lịch sử đã xác nhận. Source run.py worker pin trướcTorch khác với pin_verify cùngprocessđãwarmup. Không kết luận cảđiệnthoạikhôngghimđược.
- Rà triển khai E5phone soPREREG: chỉ kiểm nhiệt sauworker+rest, thiếubattery40/resume38/3consecutive/SOCcharging; baseline sauđợtđầu; thiếufreshness/timeout; resumezone dùng>55 nên chưa đúng<55. Đây là lỗi thực thi được phát hiện qua source; không tuyên bố đã có sự cố quá nhiệt hay có runfullmới.
- Newchecks parser/policy/own-child contract chỉ test giả lập local23PASS. KhôngAndroidadapter/triểnkhaiphone, không đo, khôngtagPREREG. Defaults6sfreshness/180scooldown/180sworker làDRAFT mới, không sửa protocolcũ. Draftamendment khóa cách đếm3stops/reset và active-onlysampler trước revalidation; không dùng unit tests đổiFAIL thànhPASS.
- User nhắc đã yêu cầu tận dụng CPUthuê: ghi rõ CPU1/4đãchạy M2; CPU4MASKPASS,CPU1FAIL. TimingattackCPUvẫnchưađóng,khônggọilàchưachạyCPU. Laptopi5-1335U chỉđọcmetadata, draftrevalidationUNRUN. Máythuêđãxóa,khôngtruycậpIPcũ.

## 07/11 — chuẩn bị CPU laptop smoke theo yêu cầu mới
- User yêu cầu code+thử phép đo, cho phép lệnh xử lý giới hạn hiệu năng. Ngoại lệ này áp dụng thao tác hiệu năng chuẩn đã cho phép, không đổi bảo vệ nhiệt. Readback configuredAC đãBestPerformance nhưngeffectiveoverlaykhác. ReapplyCÙNGBestPerformance bằngAPI Microsoft return0, effective không đổi. Không đổi baseBalanced/turbo/min/max; không coi thao tác này đã giải quyết nguyên nhân timingfail cũ. Receipt mới power_mode_before.json,power_reapply.json,powercfg_details.txt. Không root/cài gói/truy cập máy thuê.
- Trước timing mới: runner/analysis/tests mới ởstudies/laptop_seg, protocolPREREG_LAPTOP_SEG_SMOKE_20261107. P1_cpu2[2],P2[0,2] theoWindowsAPIphysicaltopology,2cleaninputs đầuM3fixed,8repeats/arm/stage,4references/profile,0flags cho feasibility. Đây làsmokeONLY,noattack/noPGD/noinjection;MDE2images chỉdiagnostic.7unit testsPASS;chưa cótiminglúcghimlock. Bộraw/config/sourcebyteidentitiesđượcgiữ-text scopednewfiles,khôngsửaruncũ.

## 07/11 — kết quả smoke laptop và chuẩn bị AA20 sau quan sát
- Userduyệtchạythử;smoke_01P1/P2DONEtuầntự,0exits,khôngassistantworksonưgsong.P10/4flagsfeasibilityPASS,P21/4flagsFAIL,endnhanhhơn5.076463%. Pinđầu/cuốiPASScả2;raw+source/taghashverified. Giữnguyênmọikếtquả. Chưađotấn công/lượtfull;khôngdùngsmokePASSsuyDoS/power/ổnđịnhdài.
- A/AMDEtotaln2:48.668560%/74.441009%,đãbáođúngdiagnostic,khônggọiA/Bgần1làequivalence. KhôngnớigateđểP2PASS.Khôngkếtluậnnguyênnhânnhiệt,xung,threadpoolhoặcoverlaytừsmokenày.
- SAUcampaignDONE,mởrộngrun/analyze.py đểcómodecontrols20vàgateMDE;khôngđổisourcegiữađo. Codeoldlockpreservedtag9cafdd8;newsourcecầnnewlock/tag,oldlockkhôngtựthíchnghingầm. Recomputesmokesummarycũkhớp,tấtcảrawgiữnguyên;9newunit testsPASS.
- NewprospectiveAA20protocolviếtSAUbiếtsmoke,P1selectedtheofeasibilityclean,khôngattackedoutcome.20cleanimagesM3fixed,1session/22refs<=2flags/MDE<=1%/samepower,noadditionalQoS/turbovote. Chuẩnbịcodelockđủreview,CHƯATAG/chưađo/chờduyệtfulltheoskill§1.4. Khôngretrospectivelyápfullgatelênsmoke.

## 07/11 — A/A20 thực thi đúng protocol, quality FAIL
- User duyệt; tag `prereg-laptop-aa20-20261107`/66f675d trước run. Một session P1,20clean,640timings,22refs, pin start/endPASS, workerDONE/exit0. Không có công việc trợ lý khác khi đo.
- 3flags>max2 và MDEforward2.359771%/total3.089161%>1%: FAIL. Giữ tất cả ảnh/trials/spikes, không thay endpoints/ngưỡng hoặc chạy lặp đểPASS. Đây là cleanA/A, không có attack effect/DoS để suy. Smoke cũ vàfullfail tách riêng.
- Audit/figure viếtSAUDONE, thăm dò mô tả và kiểm nguồn, không thêm endpoint confirmatory. Recompute raw flags/medians/MDE/exactIDs khớp, source+inputs+tagbytes/hashPASS. Không xác định nguyên nhân vật lý; không coi allowedCPUload100% làworker độc chiếmCPU hoặc psutil1300MHz làxung thực dưới tải. Chưa ápQoS/turbo/powerchange trong campaign. Report LAPTOP_AA20_20261107.md; campaign đóng đúng quy tắcSTOP.

## 07/11 — user cho tiếp tục; HighQoS là điều kiện mới, không tìm lại PASS
- User “Cứ việc làm tiếp tới khi có số liệu đẹp...” được thực thi theo hướng giảm nhiễu có kiểm chứng; không lặp đếnPASS/chọn lọc/bỏFAIL. Giữ campaignAA20 đóng. Protocol mới PREREG_LAPTOP_HIGHQOS_20261107 khai đã thấy mọi failures; một smoke2 và tối đa một full20 nếu smokePASS. Standing authorization cho phép tiếp tục full đã khóa sau khi báo smoke, không cần thêm vòngduyệt; không bỏ technical/scientific gates.
- Thay đúng một process-local policy: Win32SetProcessInformation/HighQoS ControlMask1/StateMask0, chỉ ownworker; priority không đổi, không globalplan/turbo/thermalchange. API QA riêng khônginference/timing đọc0/0→1/0, priority32→32; receiptresults/laptop_highqos_20261107/api_qa.json. Không gọi probe là thực nghiệm hiệu năng hoặc xác nhận nguyên nhân cũ.
- Source đo mới thêm process_time_ns bracketing OUTSIDE wall interval và CPU samples mỗireference. Instrumentation là thay đổi có thể ảnh hưởng timing, không pool vớioldAA20 hoặc suy nhân quả QoS duy nhất. Không giữ output tensors giữa samples. EndpointsCPU/wall/1.5×median highwall/.75CPU fraction descriptive đăng ký trước data mới. Code/locks mới trước tag,11testsPASS; oldsource/raw giữ theo tags và artifact.

## 07/11 — HighQoS smoke đã FAIL, không chạy full; PDH là câu hỏi mới
- Tag1a2c156 trướcsmoke;processHighQoSreadback/pin/prioritygiữnguyênnhưng2/4refsflags→FAIL. Hủyfull20,khôngrerunHQ. CPU/wallmedian~.983/.957 và3highwallCPUfractions>.75 khônghỗtrợquy tấtcảnhiễuchooffCPUwait;khôngcausalcomparisonvớioldAA20.
- DiagnosticPDH đăng kýSAUbiếtHQfail:one2image/16reps,đọc5nativecountersđúngCPU2 sau mỗi trial,bênngoàiwall/cpuinterval,khôngbiếnthànhđợtqualificationmới. Null+statusdenied,khôngclip>100;timerateintervalkhôngtrùngkhítfunction,observercostbáo. Mộtphiênfinite,câu hỏimớiperformancecovariation,noclockproof,populationCIhayDoS. Oldraw/QoSFAILgiữ,sourceđổisausmokeDONE/newtagtrướcdatanew;13testsPASS. Khôngcài/enablecounterservice/driver/đổihypervisor/thermal.

## 07/11 — PDH hoàn tất, mới đặt giả thuyết priority trước data tiếp
- PDHtag192484f trước128timings,all5countersvalid,performance~246–248%reported,khôngđổipsutil1300MHzthànhclockthực.3highwallforward cóCPU218.75ms nhưngwall436.8–583.6ms;reference1.531sCPU.219s. Bằngchứngchờngoàithờigianthựcthi ởcácmẫu,khôngxácđịnhtaskcause.0/4flags/n2MDEkhôngđượcmởfullHQđãhủyhoặccoiPDHlàqualificationPASS.
- ProtocolAboveNormalviếtSAUdataPDH,trướcoutcomesmới,finiteinterventionownworkerpriority32768/HighQoS,samePDH16reps,noregistry/thermal/HighRealtime. APIQAreadbackđúng,14testsPASS. Một smoke rồi tốiđaone20fullnếusmokePASS;nhánhFAILSTOPkhôngtiếptụcprioritygrid. OldAA20là8reps nênkhôngsoold-newđểquynhânquảduynhấtchopriority. Standinguserauthorizationcho phépsequenceđãkhóanày,khôngthaygates.

## 07/11 — Above-normal FAIL, đổi môi trường app thay vì sweep priority
- AboveNormal9ce44tag trướcsmoke128timings,priority/HQ/pinđúng nhưng3/4flags→FAIL/fullhủy. Cóstall1.242691sCPU.203125s,khôngxácđịnhtaskcause. KhôngthửHighRealtime/coregridđểcứu.
- NewprotocolAppAffinitysaukhithấydata:externalenvironmentchangeownChatGPTtreeCPUallocation,kernel/otherappsnotisolated. Parentchainxácđịnhownroot,boundedapplymaskoldminus2,3vàrestorejournaltheoPID/createTimetrongfinally. Khôngterminateapps/đổipower/thermal/priorityngoàiworker. Dùngstandingauthorizationchoreversibleperformancetuning,khôngđổiskillgates.Smoke/fulloneeachconditional,invalidnếuapply/restoreerror;16testsPASS. Khôngxóa/overwriteoldraw;tagmớitrướcđo,khôngcoihistoricalcomparisonlàcausalproof.

## 07/11 — AppAffinity clean A/A20 PASS và đăng ký attack replay mới
- Tag5e8df4f trướcappsmoke/full. Smoke0/4flags→fullđãkhóa,full20/1280trials1/22flags,MDEfwd.596518%/total.507288%PASS. Cả2stage48applied/48restored/noerrors;affinityappkhôiphụctrướcphântích. Raw/tag/lock/sourcebytesverificationđãghi. Onechanged-conditioncleanresult,khôngcausalproof/norealattacktimetableyet;tails1.45svẫngiữ.
- AttacktimingprotocolviếtSAUcontrolPASS,trướcCPUadvlatency. Frozenwhole-imagePGD20sourceM3,nothiếtkếPGDmới.12repsLatin6stages2arms+AAeacharm;global20matchedclean+advfullwarmup(thaycleanforwardwarm);bothclockcloneoutside,CPU/Pdhdescriptorperarm. Đây làmixedloadnewprotocol,khôngdùngcleanPASSthaygates,counter18testsPASS,no newtimingoutcomeslúcđăngký. Smokeone/fulloneconditional,AAA-MDE1%/refsmax2khôngnới,effectsignkhôngthamgiagates. NếuFAILkeepsdiagnosticonly,khônghuntingeffect/PASS.

## 07/11 — attack mixed-stage FAIL và đăng ký một confirmation độ chính xác
- Mixed2dabsmokePASS0/4flags→full20DONE2880timings,refs2/22PASS,pin/envPASS,AAattacked.734110%PASS nhưngAAclean1.888700%FAIL. OverallFAILgiữnguyên,khôngheadline. Diagnostic4.1104xkhôngđượcđưaheadlinehợp lệ. Allappaffinities48/48restore/source/tag/rawreceiptsPASS;rawSHAfull6ab89a383a51ffae2f022f4011ffb10530b2f76a21e7f9feec50d9623d867478.
- NewconfirmationprotocolviếtSAUkhibiếttấtcảoutcomes:total-onlyđểkhôngxenisolatedprofiling,48reps/twoadjacentAAcopies. Budget12*(log1p(cleanMDE)/log1p(.01))²=42.432→48chỉtừcontrolnoise,kôtheoeffectsize/signCI. PlanningheuristickhôngguaranteePass,norecalculateafternewdata. Primarypool96trials/arm/imagekhácold12total,AA48labels,cadencekhác;đãkhaiestimator/observerchange vàadjacentAAkhôngboundallbetween-armbias.20testsPASStrướctag. Mộtnewmeasurement20sameknownimagesnotindependentimagereplication;fullgates1%/max2giữ,oneconfirmationthenSTOPifFAIL. Khôngxóa/bỏ/relabelbấtkỳoldFAIL.

## 07/11 — confirmation48 FAIL, source/schedule audit finds distinct harness issue
- Full6748tagDONE3840timings,3/22flags,cleanMDE1.925799%FAIL/attacked.435005%PASS. KeepoverallFAIL;4.0583xCI[3.8595,4.2585] diagnosticONLY. No extra48/72/96reps. Raw/tag/source/journal48restoredchecksPASS;noassistantextra workintrun.
- Posthoc2000balancedcounterfactuallabelassignmentsdescriptive,NOTvalidrandomizedtestornewdata,norawrelabelling. OldschedulerbalancedpositionsbutNOTpreviousarmcontexts:cleanAA_Aafterattack12vsB24evenimages,reversedodd;rawhistoryassociation.84288descriptive. Caller`_`holdsoldmaskwhilecomputingnext,resultlifetimeambiguityconfirmedwithweakrefunit. Đây lànewindependentharnessmechanism,cócode-levelevidence,khôngđổiprecisiongatesđểPASS.
- Beforeanynewdata,PREREGcarryoverfixedonecampaign:releaseoutputAFTERbothclockstopsBEFOREnextfn;samecallableA/B;randomlabelassignmentexactlybalancedby(arm,pairposition,previousarm),unmeasuredburnalignsinitialstate. Same48reps/frozen20/qualitygates/process/appsettings;23testsPASS. Bundlechangecannotuniquelyassigncausation;oldretentionprotocolstaysdocumentedandFAIL. RuntimeUltralyticsopsmatcheswheelRECORD,notlocallypatched;noinstallorpackageedit.

## 07/11 — Carryover result and explicit prospective confirmation
- Carryover a576 full reached all original gates (1/22 refs; clean MDE .00996621759496496 <=.01, attacked .0021343183695886384). Clean is close to gate; retain exact value, all tails and all previous FAILs. One-session result only. App restore45 plus3 exited; no unresolved masks. No modifications during timing and no raw exclusions.
- Offline tag audit found legacy shared hw.py working CRLF vs tag LF. Exact executed working bytes match the prospectively committed lock SHA, code differs only line endings; both hashes recorded in verification_receipt.json. No retroactive lock/tag/source alteration. New source/protocol/lock byte comparisons passed.
- With all existing outcomes disclosed, prepare one prospectively registered repeated-session assessment, unchanged production math/config/schedule/20 inputs/repeats/1% gates. Different process and time do not create independent images/device. Eligibility cannot depend on attack effect. Do not pool a failed session, substitute results, or keep repeating until both pass.

## 07/11 — Session-confirm launch failed before any measurements
- First invocation failed opening the exclusive app-affinity journal because the new result parent directory did not exist. No journal, affinity mutation, worker or timing was created. Preserved error in `results/laptop_session_confirm_20261107/launch_preflight_failure.json`; created only the missing parent. Reinvoke the identical tagged smoke command as an infrastructure recovery, not a retry of an observed smoke result. Source/config/endpoint/tag unchanged.

## 07/11 — Repeated-session result and paper integration
- Tag17f2cd6 smoke then full both met fixed gates; full0/22flags/MDEclean.008293578335047918/adv.0016818171205488994. No changes in production code, repeats, inputs, schedule, gates or environment. Full/journal45restored verified and allraw retained. Session-confirm finite protocol closed with no extra trials.
- Two same-image/same-device sessions reported separately, not pooled or treated as independent image samples. Older failed campaigns remain diagnostic. Paper supplement added with exact-value source map; main.tex dirty userwork untouched; no fullTeXbuild available. Total-only evidence cannot identify stage-specific causation or serviceDoS.

## 07/11 — New prospective defense comparison after two accepted sessions
- New optional defense path pairs baseline and a cap on the SAME attacked tensor, instead of clean vs attacked. Baseline is newly measured within each block. This changes the comparison/warmup workload, so no causal cross-protocol absolute-time comparison. Two predetermined interventions pre300 and out50, no cap/core/repeat search. Source changed only after prior campaigns ended; historical tags/locks/runs preserved.
- Actual compiled-NMS input probe is untimed and restored before any measurement. Caps and same prediction bytes checked, A/Acallableidentity/context-balanced schedule/output-lifetime retained. Analyzer names arms explicitly and emits exclusive defense_summary. Four prior full saved analyses recomputed unchanged,28unit tests passed before registration; no new defense model/timing observations yet.
- Per comparison one smoke and conditional one full with unchanged1%/3%gates; next distinct predeclared comparison may proceed even if previous fails, never replaces failure. Exact image signflip plus Holm over two contrasts prespecified; CIpointwise, no adaptive-defense/cleanAP/service claims. Standing authorization covers conditional full; all new sources/protocol/locks tagged before timing.

## 07/11 — Defense finite sequence completed as registered
- pre300smokePASS→onefullPASS(1/22flags,bothAA_MDE<1%). out50smokeFAIL(1/4referenceflag,ratio1.0376245029873103)→fullCANCELLED, no rerun/gatechange. Allthreecompletedruns45/45appmasks restored; nosimultaneousassistantwork. Oldraw/FAILsretained and sources/inputs/schedule/counts/env verified. Probeactualkernelcounts restored before timing.
- Registered image-unit signflip/Holm uses eligiblepre300 and missingout50testingplaceholder1, no false no-effectclaim. Resultfamily, four-section report andpaper supplement explicitly distinguish acceptedfull andfailedsmoke, pointwiseCI/withincohort inference/adaptive-defense and accuracyprotocol limits. No power/thermal/package changes or phone/rentedhost access. Protocol CLOSED; further measurements need a distinct scientific preregistration, not a retry to obtainPASS.

## 07/11 — Offline ARM adapter implementation and local Linux engineering checks
- No new phone experiment/registration claimed. New own-TID observation/pinning and typed sensor functions, bounded helper/owned-PGID adapters, and supervisor poll-error cleanup fix were developed after all historical FAILs. Four original A36 FAILs and little1 upperCPU failure remain unchanged. 52ARMmocktests+28CPUregressiontests passed.
- Local Ubuntu/WSL engineering check uses sensor fixture files, own-process readback and sleeping-child termination only; no Torch/model/load benchmark or ARM sensor/readout. Receipt records exact source hashes and explicitly rejects device qualification. It is software integration evidence, not a prospectively registered scientific timing observation; no measured reaction-time endpoint reported.
- Current candidates still lack complete per-frame stream/session coordinator, actual Android/proot descendant/permission QA, CPU-accounting qualification and field-state approval. Draft deadlines and existing thermal thresholds have not been relaxed or promoted to measured/registered device parameters. No deployment, package installation, global setting or rentedhost/phone access.

## 07/11 — Offline coordinator, durable telemetry and proposed pin accounting
- Implemented stream/exclusive ACK per complete frame, poisoned reader on any failure, fixed burst ledger and observedstablepower/pre-loadper-sensorbaseline/rest60..180/safetycooldown. Pin battery adds ownbaseline+1C ordinaryrestcondition BEFORE new phone data; existing70/40 and55/38/SOC thresholds unchanged. Session control completion explicitly does not assess study quality; partial/not-started bursts retained and neverretried.
- LocalWSL native_02 tested fixture files/sleepingworker/controlrest only;9engineeringchecks/55frames/11events. Source snapshots match prerecord SHA exactly. Fresh-guardreuseprotection was added AFTER that native check; source difference declared and host-tested, no oldcheck reassignment. Pinanalysis is new proposed endpoint usingactiveobs/accounting+tolerance, not a rescore of oldA36raw. 104hosttests passed; no actual phone/load/performanceexperiment.
- Accounting slack fraction, stable window,cadence and deadlines remain DRAFT requiring prospective lock/devicecontrols. No new ARM profile qualifies from synthetic or WSL checks. Next missing component is actual own fresh Torchworker/matched clocks; devicepermission/descendants/sensors/overhead and actualsessionstate remain unverified. No source/raw/tag retroactivechange or oldCPUFAILpromotion.

## 07/11 — Worker code, DRAFT export and explicit Tailscale read-only A0
- FreshTorchQAworker implementation has fake-runtime/unit validation only; WSL has no Torch and no package was installed. q2-on-oneCPU is a NEWmechanism diagnostic, not reproduction of oldq8 or qualification of futureq1segmentation. Snapshot/logging overhead remains insideQA clocks. DRAFT export rejects unresolvedCPU/runtime cells and provides no load launcher;121unit/regressiontests passed.
- User steered SSH route to Tailscale and explicitly enabledTermuxsshd. Read-only network inventory/handshake found100.85.153.4,oldphonehostkeystrictlymatched;initialrefusedthenconnected. This supersedes oldLANroute only, NOT the phoneidle/charging/mobile-off gate. No rentedhost access, no Torchimport/matrix/phoneaffinitychange.
- Read-onlyA0 protocol/lock prepared prospectively for one source-hashed runtime/sysfsRAW inspection under approvedA0scope, before any suchreadout. Metadata-only scope explicitly permits held/non-idlephone for thislow-load observation, no loadqualification or inferredsafetyregistry. Requiresnewtagbeforetransfer/read; oldFAILs untouched. Laterload needs separatecompleteguards/config/state/registration.

## 07/11 — A0/A0B readouts complete; no phone load authorized by them
- A0tag143be48 before3sourcecopy/hash/read; A0rawbyteSHA2778ddc2d66e70f17b7150df302c918d7c03ab401975c15f0b33650507ddbad0verifiedremote/local. Readable58thermalnodes,butpower_supplylistingdenied,CPUraw71800 andambiguousscales/sentinels. No conversions/formalregistry; DISTversionnotimportedruntimeversion. Command-vTermuxbattery/APIclientsabsent,noinstall.
- WithA0outcomesdisclosed,A0Bnewtagf72125c beforeonce-eachknownfile ordinaryread(nochangedpermissions). All4pathsENOENTinproot;rawSHA904abc10b05631c41a0a0b788f4370f1b06124ea5709af8031f05721f5cdd119verified. Keepallerrors,notno-battery-sourceuniversalclaim. Nofallback0/nohotnodeexclusion, no repeats/cooldownsearchforPASS. PhonegateCLOSED;userSSHreadyauthorizedrouteonly,notidle/SOC/charging/mobileoff.
- Phonereadstageclosed:backup/source/bytecheckscomplete,sshdstoprequestedandpostprobeConnectionRefused. NoTorchimport/pinning/warm/matrix/model happened;noARMperformanceor4oldFAILrescore. Furtherloadrequiresindependentcompleteguards/registry/state/registration. Report/sourcecopies/receiptsandDRAFTworkerbundlepreservealloldartifacts;localresearchcontinueswithoutphonegatewaiver.

## 07/11 — New prepared CPU component controls after all earlier outcomes
- Source/protocol for fixedNMS64cachedcallblock and nativeMASK1preparedcall registered BEFORE new observations. This separates endpoints/cadences instead of mixing sixstages into total-AA again. NMS includesfacade/loop/indexcleanup and excludeswrapperprep; MASK excludesforward/NMS and outputcleanup. Do not add medians or attribute all fullpipeline difference uniquely from these controls. Exactcapturedkernelinput/immutability guards prevent repeated-wrapper mutation, original restored before timing.
- Same48reps/carryoverlabels/AA/1%MDE/3%refs/pin/env/apprestore gates retained;two predeclaredblocks eachsmoke/fullconditional/noretry. NMScallnormalization64 is prospective, not chosen after thisdata; no64/128/256grid. Six previoussaved analyses recompute unchanged and allfailedcampaigns remainfailed. 33synthetic/regressiontests passed; no newmodelstage data yet. Newtag/source/config/inputlock beforemeasurements, exclusivewait whiletiming, no phone/rentedhost access.

### 07/11 — Component NMS full DONE/FAIL, giữ nguyên và không chạy lại
- NMS full20 at prereg-laptop-components-20261107/0b468db completed exit0,3840 trials,all inputs/count/prediction/coverage/source checks valid,45/45 app masks restored/no errors before analysis. Raw SHA9a0e61f462cf7e054993e70783c32f8c6a29401bc97be8489cf4d89a29311ba8. Registered full quality FAIL:20/22 reference flags exceeds2; clean A/A MDE0.003407300540545993 and attacked0.0009585090875208305 fractions individually below1% do NOT override reference failure. Apparent attack/clean ratio71.12901792781503 is diagnostic only,not eligible primary family inference. No causal explanation established for drift. All observations retained,no rerun or call/repetition/core change.
- Next distinct prespecified mask_native ONE smoke2; iff feasibility PASS ONE full20. Source/config frozen, same tag0b468db. No other work while timings active. No phone/rentedhost access.

### 07/11 — Component campaign CLOSED: NMS full FAIL, MASK smoke FAIL/full cancelled
- MASK smoke complete exit0,384trials,1/4flags(final ratio1.0328367896175703),feasibility false;full cancelled/no retry. Source/input/count/prediction/carryover/immutable checks passed;45/45 app masks restored before analysis. RawSHA9b1e76ffad18100c6b722b03dcb17035029dc1d643a3e771609f18aefe72bc98. NMS full priorFAIL remains20/22flags despite bothAAMDE<1%. Offline direction check19faster/1slower,not simple progressive slowing/thermalcausality. All3runs raw+summaries+receipts preserved.
- Closed family_analysis.json has NO eligible primary contrasts;bothp1 values are family placeholders,not null findings/no exactsignflip done. make_components.py validated source/raw/receipt binding and generated family/source map(onebasedrawlineindices)/Englishsupplement/PNG+PDF. PNG visually checked;extension.tex includes newfailure subsection;main.tex userdirty untouched/noTeXengine/fullPDFnotbuilt. Reportdocs/reports/LAPTOP_COMPONENTS_20261107.md has foursections and limits. No additional model/timing afterbothblocks;protocol explicitlySTOP.
- Overallgoalcontinueswithoffline drift/measurement-design investigation or ARMguardpreparation;do not invent newcampaign to rerun failedcomponent with changedwarmups/repeats/core. A36metadataonly/loadCLOSED/SSHstopped,no rentedhost. No active benchmark or running toolcell.

### 07/11 — Offline component drift audit: missing PDH aggregation identified, no new timing
- Prior goal turn PROGRESS: closed finite component runs with preserved raw/failure report/paper. Revalidated current worktree/process inventory: no timing worker. New finding: frozen analyze_pdh.py loops only forward/total, but stage analyzer supplies nms_kernel/mask_native; all3saved stage summaries have empty per-arm PDH stages. Raw counters remain complete; reference/MDE/FAIL decisions unaffected. Old frozen analyzers/locks untouched.
- New analyze_stage_drift.py extracts actual counter/status/interval data directly to NEW offline_drift_01/{nms_smoke,nms_full,mask_smoke}.json,raw SHA tied to old summary,exclusive output,onebasedline selectors; pooled/raw64block units and quantizedCPU limits explicit. 36CPUtestsPASS3.00s incl3new coverage/units/invalid-counter tests; receipt binds current analyzer/test/outputSHA. No model/counter collection/phone/OSchanges/new measurements.
- NMS full raw1920clean:1808zeroCPU/112CPUwall>1;1920attacked:0zeroCPU/907CPUwall>1. Keepall;not offCPUattribution. PDHreference-counter absent,so postNMS interval counters cannot directly explain forward-reference drift. Cached-stage vs forward-reference warmup/cadence mismatch is source-observed hypothesis,not established cause. No baseline/gate/warmup changes/no retry. ReportLAPTOP_COMPONENT_DRIFT_20261107.md fourheadings;originalreportlinks correction. Overallgoalactive;next prospective reference-validation design or ARMguardwork,notdeclareQ1/DoS/ARMcomplete.

### 07/11 — Prospective finite forward-reference control prepared, UNRUN before tag
- Newquestion aftersavedoffline audit: what reference-only wall/CPU/PDH trajectories occur without NMS/MASK? Newreference_trace.py importsunchangedboundhelpers,ONEfreshworkerpercontinuous/pause2cadence,orderfixedseed20261107,each12blocks x3warm+15timed=180samples,360total;onecleanfirstknownimage,CPU2/1thread/AboveNormal/HighQoS/lockedACpower. PDHaftereachforward plusblockinitial,outputafterbothclocks,originalpinload3sstart/end,settle60s/worker600timeout,appseparation/restoration. No oldcomponentrerun,noadaptivewarmup/newprimaryattackfull. STOPaftertwo,noinferentialcadencetest/CI/AAMDE/DoSclaim. Infra/environmentfailureendssequence,partialsmissingretained.
- 38CPUtestsPASS3.28s,including2newfake-workfinitecoverage/observeroutsideclock/no-retryfixtures. No realTorch/model/pinload/timingperformedfornewtrace. FreshreadACTrue/powerGUIDsunchanged;noOSchanges. lock_reference_trace.json bindsconfig/model/oneinput/runtime/newsource+unchangedhelpers+protocolSHA. Emptyresults/laptop_reference_trace_20261107parentcreated. Needcommit+tagprereg-forward-reference-20261107BEFORErun_01. Standingcontinuousauthorizationcoversfinitecontrol;whiletimingONLYwaitcompletion,restoreauditfirstthenallrawanalysis. ExistingcomponentFAIL/acceptedtotalsunchanged;phoneSSHclosed/loadclosed.

### 07/11 — Finite forward-reference trace DONE, drift observed WITHOUT NMS/MASK
- Tagprereg-forward-reference-20261107/e9dda8a90752c7ff0dd311f4f0db19c519a96b30 beforeactualmodel/pin/timing;registration_checksource8/input2/lockbc2773454401385a16e6aed2ea5d68c46d81bed3f0537bf9f386e6e8deff4786. Bothfixedfreshworkerscontinuous thenpause2exit0;each12x15timings=180,total360. 45/45apprestored/noerrorsBEFOREanalysis. Source/tag/input/config/pin/AC/power/QoS/priority/order/completecoverageaudited. Onlybenchmarkduringtiming,waitcellg3:313DONE,nootherwork/logpoll.
- Continuous4/12diagnosticflags,allfaster;pause2 2/12,allfaster. Initial→lastmedians214.0099→212.2552ms and213.1007→204.4556ms. Minimumratios.9609508718989168/.9594318554561294. PDHperblockperformancemedians247.136..247.591/247.336..247.607 reportedpercent(notactualGHz/thermalproof). Thisobserves>3%forwarddriftwithoutNMS/MASK;notuniquephysicalcause,nocadencecausality(n1/process+fixedorder),noCI/pvalue/AAMDE/attackPASS/oldFAILpromotion. STOPaftertwo,noretry.
- RawSHAc897e4903944c07c64ded321bbce6faacbbd2173b37c27bee58faa8b770399b6continuous;368862d88ee3873d4b0376553476d22f74cb9a5a1e4dee9fa0cdda9f4067e02epause2. Newanalyze_reference_trace.py writtenAFTERtrace,registereddescriptiveendpointsunchanged;analysis.json bindsraw/sourceSHAs+onebasedlines,referenceflagsrecomputedexact,verification_receipt/exportbytecheck. PlotPNGvisuallychecked,PDF+PNGpaperexport/source map/Englishsubsectionincluded. FullpaperPDFnotbuilt(noTeX);main.texuserworkuntouched. ReportFORWARD_REFERENCE_TRACE_20261107.md fourheadings. Existingcomponentreportlinksnewdiagnostic;allpreviousaccepted/failedresultsunchanged. Noactiveworker/phonecontact;A36loadstillclosed.

### 07/11 — Requirement/paper readiness audit, generator negative-evidence regression fixed
- PriorgoalturnPROGRESS:newfiniteforwardtraces/raw/controlanalysiscompleted. Currentnoactiveworkers. Newaudit11requirements stillINCOMPLETE: qualifiedCPU20totals andsyntheticCPU4/GPU exist;realmulticoresegattacktiming,qualifiedGPUrealpipeline,matchedaccuracy-latency/adaptivecaps,ARMguards/devicequalification,localizedpatchseg/DoS andfullpaperbuild remainunverified. LegacyE7manifestALREADY100trainingimages(10patchseeds);do notconfusethatwith1500x5startcountstudy ordeclare100trainmissingagain. No newmeasurements/network/phoneaccess.
- Foundmake_extension.pywouldsilentlydrop2newfailure/diagnosticsections onregeneration. Replaced3optionalbrancheswithfixedmandatory5sectionloop,missingnegativesectionfailsBEFOREwrite. Temp-regenerationbyteMATCHcurrentextension(all5),no oldfigure/rawrewrites. Updatedroot source-map2newsectionSHAs. AddedmissingEnglishcheck_numbers_en.py:12tables/815numeric-sourceentriesmatchfreshin-memorybuild;registrycorruptiondetected,NOTevery-narrative/statistical/layoutproof.
- 41CPU+paperintegrationtestsPASS5.02s;existingmanuscriptstructurecheck31used/31bib/nomissinglabelsrefs;37localdependencieshashbound,13graphics/0missinginputs. Initial14untrackedbuilddeps(12tables+registry+BST) verifiedunchangedandstagedEXACTbytes;main.tex/references/dirtyfiguresNOTstagedorchanged. NoTeXenginesfoundonPATH/fullPDFnotbuilt. Needpostcommittrackingreceipt.
- DirectE1/E9rawcutoffaudit3690/3540ultra_nmsrecords,max183.0205/139.1663ms,0recordedNMSinterval>2.05s,inputs<=10000/8400;internalcutoffbranch/warningsnotlogged. ExactrawSHAs+line/sourcefilterscutoff_saved_raw.json. Sixscopeclarificationsreadyasmanuscript_scope_proposal.patch/gitapply--checkPASS,NOTAPPLIEDandmainSHAunchanged;title/authorsuntouched. Ledger/reportRESEARCH_READINESS_20261107.md/currentworkingartifactssnapshot/localtagrefs. No Q1readiness/DoSclaim,goalactive;nextunblockedtrueCPU-multicorestudyisdistinctnewprospectivedesign,notretrycomponentforPASS.

### 07/11 — New real-input P2 core-axis protocol/source prepared, UNRUN
- Newquestion withinfixed2physicalPcoreprofile[0,2] afterknownoldP2smokeFAILandcorrectedP1PASS;notrescueclosedcomponent. WAPItopologyfreshreadPpairs[0,1]/[2,3],E4..11;ACTrue/lockedpowerunchanged. Own-appPcoreSeparation extendsoldtransactiontoexclude0,1,2,3/readbackALL4,inheritoldownedrestore;oldrun/separateapp/sourcefilesunchanged. Reusescorrected48carryover/outputlifetime/wholepipeline,2intra+1interop,FP32unfused640fixedTVNMSnativeMASK/same20knownwholeimagePGDpairs.
- 44CPU+paperintegrationtestsPASS5.04s incl3newtopology/full-P-exclusion/partialfailure-own-rootrestore/profile-gatefixtures(noactualmodel/pinload). Newanalyze_pcores retainsfrozenprimaryestimator/gates,labelsCPUwallaseffectivecoresnotcapacityfraction,PDHCPU0onlydiagnostic. Newaudit_pcores source/tag/input/schedule/count/pin/env/restore/rawlinebindings;P1prediction/countdifferencesdescriptiveonly(numericalthreadsallowed).
- PREREG_LAPTOP_PCORES_20261107:ONEsmoke2(384trials/0flags4refs)→iffPASSONEfull20(3840trials/<=2of22refs/bothAAMDE<=1%unrounded),no retries/othercores/warmupgrid;STOPafterfullorfailedsmoke. Same20globalpipelinewarmuppairs/2warmjobs/ref3+15/pin3/settle60/timeout1800or7200. Imagebootstrap20kRNG20261107/onewithinprofileprimaryCI,noinferentialcrosscorep/speedup/DoS/ARM/physicalclaim. Standingauthorizationcoversreportedconditionalfull;exclusivecompletionwait/restoreauditfirst.
- Newlocks beforetag:smokece19ed53b62c6c6138896c576befa4af2144a91333fc3fc3548ce1d20c793f22/fullacccb6615bcbb91f56c27820aee260806ad22c84d031e6bce75f2a4f4c8b1243. AllsourcecurrentSHAs/model20input/runtime/topology/powerbound. Emptyresults/laptop_pcores_20261107parentcreated. Needcommit+tagprereg-laptop-pcores-20261107BEFOREsmoke. No newP2model/timing/pinloadyet. Sourcefrozenuntilfiniteprotocolclosed;noactivebenchmark/no phone/rentedhost.
