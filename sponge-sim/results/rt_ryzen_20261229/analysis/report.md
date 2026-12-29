# Phiên thời hạn Ryzen: bảng đầy đủ

Thời hạn 33,3 ms. DMR = tỷ lệ khung trễ hạn (%). Mọi ô đều được in, kể cả ô không có hiệu ứng.

## Tổng quan

| Bộ | Khung | Điểm tham chiếu bị cờ | Lệch lớn nhất (%) | Khung có page fault | Ô kịp hạn khi sạch | Ô tấn công gây trễ hạn |
|---|---|---|---|---|---|---|
| cores5_allocv8 | 56000 | 0/11 | 1.19 | 1 | 4/4 | 0/12 |
| cores5_rt01 | 56000 | 0/11 | 1.96 | 6 | 8/8 | 3/32 |
| cores5_rt25 | 112000 | 0/11 | 0.81 | 4 | 8/8 | 3/32 |
| cores1_allocv5 | 14000 | 0/11 | 0.32 | 14000 | 0/1 | 0/3 |
| cores4_rt01 | 56000 | 0/11 | 1.69 | 1 | 8/8 | 3/32 |
| cores4_rt25 | 112000 | 0/11 | 1.29 | 0 | 8/8 | 3/32 |

## cores5_allocv8

| Backend | top-k | Nhánh | N vào NMS | p50 | p95 | p99 | Lớn nhất | DMR (KTC 95%) | Tăng DMR (KTC 95%) | Thêm ms (KTC 95%) | Thêm ở NMS | Gây trễ hạn |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| PyTorch loop | không | sạch | 21* | 20.26 | 21.23 | 21.55 | 21.73 | 0.00 (0.00 đến 0.00) | | | | kịp hạn |
| PyTorch loop | không | Overload chung | 21 | 20.25 | 21.20 | 21.42 | 21.75 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | -0.04 (-0.08 đến 0.00) | -0.03 | không phát hiện |
| PyTorch loop | không | Phantom chung | 17 | 20.22 | 21.03 | 21.18 | 21.33 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | -0.10 (-0.16 đến -0.05) | -0.11 | không phát hiện |
| PyTorch loop | không | sạch, dùng lại tensor | 21 | 20.21 | 21.15 | 21.36 | 21.72 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | -0.09 (-0.14 đến -0.05) | -0.00 | không phát hiện |
| batched_nms | không | sạch | 21* | 20.11 | 20.93 | 21.19 | 21.30 | 0.00 (0.00 đến 0.00) | | | | kịp hạn |
| batched_nms | không | Overload chung | 21 | 20.15 | 20.79 | 21.11 | 21.32 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | -0.01 (-0.05 đến 0.02) | -0.00 | không phát hiện |
| batched_nms | không | Phantom chung | 17 | 20.14 | 20.80 | 21.12 | 21.20 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 0.00 (-0.04 đến 0.04) | -0.01 | không phát hiện |
| batched_nms | không | sạch, dùng lại tensor | 21 | 20.07 | 20.72 | 21.09 | 21.19 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | -0.08 (-0.13 đến -0.04) | -0.00 | không phát hiện |
| torchvision nms | không | sạch | 21* | 20.01 | 20.85 | 21.11 | 21.51 | 0.00 (0.00 đến 0.00) | | | | kịp hạn |
| torchvision nms | không | Overload chung | 21 | 20.04 | 20.75 | 21.05 | 21.18 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | -0.01 (-0.04 đến 0.02) | -0.00 | không phát hiện |
| torchvision nms | không | Phantom chung | 17 | 20.05 | 20.76 | 21.03 | 21.46 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 0.00 (-0.03 đến 0.04) | -0.01 | không phát hiện |
| torchvision nms | không | sạch, dùng lại tensor | 21 | 19.98 | 20.66 | 20.95 | 21.06 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | -0.08 (-0.12 đến -0.04) | -0.00 | không phát hiện |
| Ultralytics | không | sạch | 21* | 20.39 | 21.22 | 21.50 | 21.87 | 0.00 (0.00 đến 0.00) | | | | kịp hạn |
| Ultralytics | không | Overload chung | 21 | 20.36 | 21.14 | 21.35 | 21.68 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | -0.03 (-0.08 đến 0.01) | -0.02 | không phát hiện |
| Ultralytics | không | Phantom chung | 17 | 20.36 | 21.15 | 21.32 | 23.42 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | -0.03 (-0.08 đến 0.02) | -0.04 | không phát hiện |
| Ultralytics | không | sạch, dùng lại tensor | 21 | 20.34 | 21.04 | 21.35 | 21.49 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | -0.08 (-0.12 đến -0.05) | -0.00 | không phát hiện |

| Backend | Nhánh | Page fault trung vị / trung bình | Thêm so với sạch bản sao (ms) | Thêm so với sạch dùng lại tensor (ms) |
|---|---|---|---|---|
| PyTorch loop | sạch bản sao | 0 / 0 | | |
| PyTorch loop | Overload chung | 0 / 0 | -0.04 (-0.08 đến 0.00) | 0.05 (0.01 đến 0.10) |
| PyTorch loop | Phantom chung | 0 / 0 | -0.10 (-0.16 đến -0.05) | -0.01 (-0.07 đến 0.05) |
| PyTorch loop | sạch, dùng lại tensor | 0 / 0 | -0.09 (-0.14 đến -0.05) |  |
| batched_nms | sạch bản sao | 0 / 0 | | |
| batched_nms | Overload chung | 0 / 0 | -0.01 (-0.05 đến 0.02) | 0.07 (0.03 đến 0.11) |
| batched_nms | Phantom chung | 0 / 0 | 0.00 (-0.04 đến 0.04) | 0.08 (0.04 đến 0.13) |
| batched_nms | sạch, dùng lại tensor | 0 / 0 | -0.08 (-0.13 đến -0.04) |  |
| torchvision nms | sạch bản sao | 0 / 0 | | |
| torchvision nms | Overload chung | 0 / 0 | -0.01 (-0.04 đến 0.02) | 0.07 (0.03 đến 0.11) |
| torchvision nms | Phantom chung | 0 / 0 | 0.00 (-0.03 đến 0.04) | 0.08 (0.04 đến 0.13) |
| torchvision nms | sạch, dùng lại tensor | 0 / 0 | -0.08 (-0.12 đến -0.04) |  |
| Ultralytics | sạch bản sao | 0 / 0 | | |
| Ultralytics | Overload chung | 0 / 0 | -0.03 (-0.08 đến 0.01) | 0.05 (0.00 đến 0.10) |
| Ultralytics | Phantom chung | 0 / 0 | -0.03 (-0.08 đến 0.02) | 0.06 (0.00 đến 0.11) |
| Ultralytics | sạch, dùng lại tensor | 0 / 0 | -0.08 (-0.12 đến -0.05) |  |

DMR theo tốc độ khung (%): PyTorch loop/None sạch 60FPS=100.00 30FPS=0.00 25FPS=0.00 20FPS=0.00 15FPS=0.00 10FPS=0.00 5FPS=0.00; batched_nms/None sạch 60FPS=100.00 30FPS=0.00 25FPS=0.00 20FPS=0.00 15FPS=0.00 10FPS=0.00 5FPS=0.00; torchvision nms/None sạch 60FPS=100.00 30FPS=0.00 25FPS=0.00 20FPS=0.00 15FPS=0.00 10FPS=0.00 5FPS=0.00; Ultralytics/None sạch 60FPS=100.00 30FPS=0.00 25FPS=0.00 20FPS=0.00 15FPS=0.00 10FPS=0.00 5FPS=0.00

Công đoạn gây trễ của các khung trễ hạn: không có khung trễ

## cores5_rt01

| Backend | top-k | Nhánh | N vào NMS | p50 | p95 | p99 | Lớn nhất | DMR (KTC 95%) | Tăng DMR (KTC 95%) | Thêm ms (KTC 95%) | Thêm ở NMS | Gây trễ hạn |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| PyTorch loop | 300 | sạch | 93* | 20.98 | 22.74 | 23.76 | 24.38 | 0.00 (0.00 đến 0.00) | | | | kịp hạn |
| PyTorch loop | 300 | Overload chung | 99 | 21.03 | 23.26 | 23.94 | 24.19 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 0.08 (0.01 đến 0.16) | 0.06 | không phát hiện |
| PyTorch loop | 300 | Overload từng ảnh | 300 | 25.13 | 26.58 | 28.21 | 28.39 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 4.17 (3.78 đến 4.56) | 4.10 | không phát hiện |
| PyTorch loop | 300 | Phantom chung | 135 | 21.31 | 23.43 | 23.96 | 24.20 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 0.41 (0.22 đến 0.62) | 0.39 | không phát hiện |
| PyTorch loop | 300 | bơm 2100 (cận trên) | 300 | 43.30 | 44.05 | 44.24 | 44.34 | 100.00 (100.00 đến 100.00) | 100.00 (100.00 đến 100.00) | 22.19 (21.91 đến 22.45) | 22.14 | CÓ |
| PyTorch loop | không | sạch | 93* | 21.03 | 23.85 | 30.03 | 30.15 | 0.00 (0.00 đến 0.00) | | | | kịp hạn |
| PyTorch loop | không | Overload chung | 99 | 21.05 | 23.55 | 29.86 | 30.61 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 0.05 (-0.03 đến 0.14) | 0.04 | không phát hiện |
| PyTorch loop | không | Overload từng ảnh | 1508 | 35.91 | 42.37 | 43.80 | 43.88 | 73.60 (61.00 đến 85.40) | 73.60 (61.39 đến 85.40) | 14.63 (13.58 đến 15.72) | 14.63 | CÓ |
| PyTorch loop | không | Phantom chung | 135 | 21.34 | 24.22 | 27.77 | 30.20 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 0.39 (0.12 đến 0.68) | 0.38 | không phát hiện |
| PyTorch loop | không | bơm 2100 (cận trên) | 2100 | 233.05 | 234.17 | 234.76 | 267.80 | 100.00 (100.00 đến 100.00) | 100.00 (100.00 đến 100.00) | 211.75 (211.26 đến 212.17) | 211.71 | CÓ |
| batched_nms | 300 | sạch | 93* | 19.94 | 20.54 | 20.77 | 20.97 | 0.00 (0.00 đến 0.00) | | | | kịp hạn |
| batched_nms | 300 | Overload chung | 99 | 19.95 | 20.58 | 20.71 | 24.10 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 0.02 (-0.02 đến 0.05) | 0.00 | không phát hiện |
| batched_nms | 300 | Overload từng ảnh | 300 | 20.13 | 20.78 | 20.95 | 49.29 | 0.20 (0.00 đến 0.60) | 0.20 (0.00 đến 0.60) | 0.16 (0.11 đến 0.20) | 0.07 | không phát hiện |
| batched_nms | 300 | Phantom chung | 135 | 19.98 | 20.60 | 20.82 | 21.34 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 0.02 (-0.01 đến 0.06) | 0.01 | không phát hiện |
| batched_nms | 300 | bơm 2100 (cận trên) | 300 | 20.11 | 20.75 | 20.97 | 22.28 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 0.17 (0.12 đến 0.21) | 0.09 | không phát hiện |
| batched_nms | không | sạch | 93* | 19.94 | 20.55 | 20.75 | 20.94 | 0.00 (0.00 đến 0.00) | | | | kịp hạn |
| batched_nms | không | Overload chung | 99 | 19.93 | 20.59 | 20.74 | 21.02 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 0.02 (-0.01 đến 0.05) | 0.00 | không phát hiện |
| batched_nms | không | Overload từng ảnh | 1508 | 21.19 | 22.02 | 22.56 | 22.71 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 1.29 (1.18 đến 1.41) | 1.28 | không phát hiện |
| batched_nms | không | Phantom chung | 135 | 19.95 | 20.62 | 20.80 | 21.22 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 0.01 (-0.02 đến 0.05) | 0.01 | không phát hiện |
| batched_nms | không | bơm 2100 (cận trên) | 2100 | 26.06 | 26.73 | 26.87 | 26.94 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 6.11 (6.07 đến 6.15) | 6.07 | không phát hiện |
| torchvision nms | 300 | sạch | 93* | 19.84 | 20.51 | 20.68 | 20.82 | 0.00 (0.00 đến 0.00) | | | | kịp hạn |
| torchvision nms | 300 | Overload chung | 99 | 19.87 | 20.51 | 20.66 | 21.00 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 0.01 (-0.02 đến 0.04) | 0.00 | không phát hiện |
| torchvision nms | 300 | Overload từng ảnh | 300 | 20.02 | 20.69 | 20.80 | 20.87 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 0.17 (0.13 đến 0.22) | 0.09 | không phát hiện |
| torchvision nms | 300 | Phantom chung | 135 | 19.89 | 20.55 | 20.74 | 21.10 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 0.02 (-0.01 đến 0.06) | 0.01 | không phát hiện |
| torchvision nms | 300 | bơm 2100 (cận trên) | 300 | 19.98 | 20.71 | 20.83 | 20.87 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 0.14 (0.10 đến 0.18) | 0.11 | không phát hiện |
| torchvision nms | không | sạch | 93* | 19.88 | 20.50 | 20.68 | 20.87 | 0.00 (0.00 đến 0.00) | | | | kịp hạn |
| torchvision nms | không | Overload chung | 99 | 19.88 | 20.51 | 20.61 | 20.99 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 0.02 (-0.01 đến 0.05) | 0.00 | không phát hiện |
| torchvision nms | không | Overload từng ảnh | 1508 | 21.11 | 21.89 | 22.55 | 22.71 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 1.21 (1.09 đến 1.33) | 1.19 | không phát hiện |
| torchvision nms | không | Phantom chung | 135 | 19.90 | 20.55 | 20.74 | 21.13 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 0.02 (-0.01 đến 0.06) | 0.01 | không phát hiện |
| torchvision nms | không | bơm 2100 (cận trên) | 2100 | 26.70 | 27.33 | 27.50 | 27.62 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 6.82 (6.79 đến 6.87) | 6.83 | không phát hiện |
| Ultralytics | 300 | sạch | 93* | 20.24 | 20.90 | 21.07 | 54.67 | 0.10 (0.00 đến 0.30) | | | | kịp hạn |
| Ultralytics | 300 | Overload chung | 99 | 20.29 | 20.91 | 21.05 | 21.36 | 0.00 (0.00 đến 0.00) | -0.10 (-0.30 đến 0.00) | 0.02 (-0.02 đến 0.05) | 0.00 | không phát hiện |
| Ultralytics | 300 | Overload từng ảnh | 300 | 20.50 | 21.12 | 21.28 | 21.34 | 0.00 (0.00 đến 0.00) | -0.10 (-0.30 đến 0.00) | 0.19 (0.15 đến 0.24) | 0.10 | không phát hiện |
| Ultralytics | 300 | Phantom chung | 135 | 20.30 | 20.96 | 21.18 | 21.62 | 0.00 (0.00 đến 0.00) | -0.10 (-0.30 đến 0.00) | 0.02 (-0.02 đến 0.06) | 0.01 | không phát hiện |
| Ultralytics | 300 | bơm 2100 (cận trên) | 300 | 20.48 | 21.14 | 21.24 | 21.43 | 0.00 (0.00 đến 0.00) | -0.10 (-0.30 đến 0.00) | 0.19 (0.15 đến 0.23) | 0.12 | không phát hiện |
| Ultralytics | không | sạch | 93* | 20.26 | 20.88 | 21.08 | 21.31 | 0.00 (0.00 đến 0.00) | | | | kịp hạn |
| Ultralytics | không | Overload chung | 99 | 20.27 | 20.89 | 21.08 | 21.73 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 0.02 (-0.01 đến 0.05) | 0.00 | không phát hiện |
| Ultralytics | không | Overload từng ảnh | 1508 | 21.32 | 22.15 | 22.72 | 22.94 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 1.08 (0.96 đến 1.21) | 1.04 | không phát hiện |
| Ultralytics | không | Phantom chung | 135 | 20.29 | 20.92 | 21.16 | 21.44 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 0.03 (-0.01 đến 0.06) | 0.01 | không phát hiện |
| Ultralytics | không | bơm 2100 (cận trên) | 2100 | 26.04 | 26.82 | 26.99 | 27.30 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 5.79 (5.75 đến 5.84) | 5.71 | không phát hiện |

DMR theo tốc độ khung (%): PyTorch loop/300 sạch 60FPS=100.00 30FPS=0.00 25FPS=0.00 20FPS=0.00 15FPS=0.00 10FPS=0.00 5FPS=0.00; PyTorch loop/None sạch 60FPS=100.00 30FPS=0.00 25FPS=0.00 20FPS=0.00 15FPS=0.00 10FPS=0.00 5FPS=0.00; batched_nms/300 sạch 60FPS=100.00 30FPS=0.00 25FPS=0.00 20FPS=0.00 15FPS=0.00 10FPS=0.00 5FPS=0.00; batched_nms/None sạch 60FPS=100.00 30FPS=0.00 25FPS=0.00 20FPS=0.00 15FPS=0.00 10FPS=0.00 5FPS=0.00; torchvision nms/300 sạch 60FPS=100.00 30FPS=0.00 25FPS=0.00 20FPS=0.00 15FPS=0.00 10FPS=0.00 5FPS=0.00; torchvision nms/None sạch 60FPS=100.00 30FPS=0.00 25FPS=0.00 20FPS=0.00 15FPS=0.00 10FPS=0.00 5FPS=0.00; Ultralytics/300 sạch 60FPS=100.00 30FPS=0.10 25FPS=0.10 20FPS=0.10 15FPS=0.00 10FPS=0.00 5FPS=0.00; Ultralytics/None sạch 60FPS=100.00 30FPS=0.00 25FPS=0.00 20FPS=0.00 15FPS=0.00 10FPS=0.00 5FPS=0.00

Công đoạn gây trễ của các khung trễ hạn: torch_pure|300 bơm 2100 (cận trên): {'nms': 500}; torch_pure|None Overload từng ảnh: {'nms': 368}; torch_pure|None bơm 2100 (cận trên): {'nms': 500}; tv_batched|300 Overload từng ảnh: {'fwd': 1}; ultra_native|300 sạch: {'fwd': 1}

## cores5_rt25

| Backend | top-k | Nhánh | N vào NMS | p50 | p95 | p99 | Lớn nhất | DMR (KTC 95%) | Tăng DMR (KTC 95%) | Thêm ms (KTC 95%) | Thêm ở NMS | Gây trễ hạn |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| PyTorch loop | 300 | sạch | 21* | 19.93 | 20.83 | 21.17 | 21.67 | 0.00 (0.00 đến 0.00) | | | | kịp hạn |
| PyTorch loop | 300 | Overload chung | 21 | 19.88 | 20.70 | 21.00 | 21.37 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | -0.06 (-0.10 đến -0.01) | -0.03 | không phát hiện |
| PyTorch loop | 300 | Overload từng ảnh | 300 | 24.97 | 26.76 | 27.51 | 27.61 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 5.11 (4.86 đến 5.38) | 5.07 | không phát hiện |
| PyTorch loop | 300 | Phantom chung | 17 | 19.84 | 20.56 | 20.99 | 21.30 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | -0.12 (-0.19 đến -0.06) | -0.11 | không phát hiện |
| PyTorch loop | 300 | bơm 2100 (cận trên) | 300 | 43.21 | 43.87 | 44.00 | 44.15 | 100.00 (100.00 đến 100.00) | 100.00 (100.00 đến 100.00) | 23.26 (23.16 đến 23.35) | 23.11 | CÓ |
| PyTorch loop | không | sạch | 21* | 19.93 | 20.83 | 21.16 | 21.28 | 0.00 (0.00 đến 0.00) | | | | kịp hạn |
| PyTorch loop | không | Overload chung | 21 | 19.87 | 20.71 | 21.06 | 21.43 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | -0.05 (-0.10 đến -0.01) | -0.03 | không phát hiện |
| PyTorch loop | không | Overload từng ảnh | 1089 | 28.87 | 35.57 | 42.80 | 43.06 | 15.70 (6.00 đến 26.00) | 15.70 (6.00 đến 26.00) | 9.82 (8.92 đến 10.79) | 9.83 | CÓ |
| PyTorch loop | không | Phantom chung | 17 | 19.83 | 20.58 | 20.96 | 21.11 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | -0.13 (-0.19 đến -0.07) | -0.11 | không phát hiện |
| PyTorch loop | không | bơm 2100 (cận trên) | 2100 | 231.97 | 234.30 | 234.90 | 236.21 | 100.00 (100.00 đến 100.00) | 100.00 (100.00 đến 100.00) | 212.19 (211.92 đến 212.47) | 212.12 | CÓ |
| batched_nms | 300 | sạch | 21* | 19.74 | 20.50 | 20.76 | 20.82 | 0.00 (0.00 đến 0.00) | | | | kịp hạn |
| batched_nms | 300 | Overload chung | 21 | 19.70 | 20.35 | 20.67 | 20.84 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | -0.03 (-0.07 đến 0.01) | -0.01 | không phát hiện |
| batched_nms | 300 | Overload từng ảnh | 300 | 19.88 | 20.52 | 20.79 | 30.75 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 0.19 (0.15 đến 0.23) | 0.09 | không phát hiện |
| batched_nms | 300 | Phantom chung | 17 | 19.70 | 20.40 | 20.77 | 20.99 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | -0.02 (-0.06 đến 0.01) | -0.01 | không phát hiện |
| batched_nms | 300 | bơm 2100 (cận trên) | 300 | 20.11 | 20.75 | 20.87 | 38.56 | 0.10 (0.00 đến 0.30) | 0.10 (0.00 đến 0.30) | 0.38 (0.33 đến 0.43) | 0.11 | không phát hiện |
| batched_nms | không | sạch | 21* | 19.76 | 20.50 | 20.80 | 20.92 | 0.00 (0.00 đến 0.00) | | | | kịp hạn |
| batched_nms | không | Overload chung | 21 | 19.71 | 20.32 | 20.68 | 20.87 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | -0.04 (-0.08 đến -0.00) | -0.01 | không phát hiện |
| batched_nms | không | Overload từng ảnh | 1089 | 20.56 | 21.37 | 21.77 | 22.03 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 0.83 (0.70 đến 0.97) | 0.85 | không phát hiện |
| batched_nms | không | Phantom chung | 17 | 19.70 | 20.38 | 20.81 | 23.29 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | -0.03 (-0.06 đến 0.01) | -0.01 | không phát hiện |
| batched_nms | không | bơm 2100 (cận trên) | 2100 | 25.96 | 26.51 | 26.65 | 30.37 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 6.21 (6.16 đến 6.26) | 6.10 | không phát hiện |
| torchvision nms | 300 | sạch | 21* | 19.69 | 20.43 | 20.71 | 20.80 | 0.00 (0.00 đến 0.00) | | | | kịp hạn |
| torchvision nms | 300 | Overload chung | 21 | 19.65 | 20.29 | 20.63 | 20.93 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | -0.02 (-0.06 đến 0.02) | -0.00 | không phát hiện |
| torchvision nms | 300 | Overload từng ảnh | 300 | 19.80 | 20.49 | 20.74 | 20.83 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 0.17 (0.13 đến 0.21) | 0.11 | không phát hiện |
| torchvision nms | 300 | Phantom chung | 17 | 19.65 | 20.35 | 20.75 | 20.93 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | -0.01 (-0.05 đến 0.02) | -0.01 | không phát hiện |
| torchvision nms | 300 | bơm 2100 (cận trên) | 300 | 19.96 | 20.61 | 20.73 | 21.02 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 0.30 (0.25 đến 0.36) | 0.13 | không phát hiện |
| torchvision nms | không | sạch | 21* | 19.66 | 20.42 | 20.67 | 20.85 | 0.00 (0.00 đến 0.00) | | | | kịp hạn |
| torchvision nms | không | Overload chung | 21 | 19.62 | 20.31 | 20.58 | 20.77 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | -0.03 (-0.07 đến 0.01) | -0.00 | không phát hiện |
| torchvision nms | không | Overload từng ảnh | 1089 | 20.38 | 21.20 | 21.51 | 21.62 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 0.76 (0.66 đến 0.87) | 0.76 | không phát hiện |
| torchvision nms | không | Phantom chung | 17 | 19.62 | 20.37 | 20.70 | 21.03 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | -0.02 (-0.06 đến 0.02) | -0.01 | không phát hiện |
| torchvision nms | không | bơm 2100 (cận trên) | 2100 | 26.67 | 27.26 | 27.42 | 27.62 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 6.99 (6.93 đến 7.04) | 6.88 | không phát hiện |
| Ultralytics | 300 | sạch | 21* | 20.06 | 20.82 | 21.10 | 21.22 | 0.00 (0.00 đến 0.00) | | | | kịp hạn |
| Ultralytics | 300 | Overload chung | 21 | 19.97 | 20.68 | 20.95 | 21.53 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | -0.04 (-0.08 đến 0.01) | -0.02 | không phát hiện |
| Ultralytics | 300 | Overload từng ảnh | 300 | 20.25 | 20.85 | 21.15 | 26.98 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 0.23 (0.18 đến 0.27) | 0.14 | không phát hiện |
| Ultralytics | 300 | Phantom chung | 17 | 19.97 | 20.74 | 21.14 | 21.30 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | -0.05 (-0.10 đến 0.00) | -0.04 | không phát hiện |
| Ultralytics | 300 | bơm 2100 (cận trên) | 300 | 20.40 | 21.02 | 21.12 | 21.20 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 0.38 (0.33 đến 0.43) | 0.16 | không phát hiện |
| Ultralytics | không | sạch | 21* | 20.10 | 20.81 | 21.13 | 21.21 | 0.00 (0.00 đến 0.00) | | | | kịp hạn |
| Ultralytics | không | Overload chung | 21 | 19.99 | 20.68 | 21.02 | 21.21 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | -0.04 (-0.09 đến 0.01) | -0.02 | không phát hiện |
| Ultralytics | không | Overload từng ảnh | 1089 | 20.75 | 21.53 | 22.16 | 22.25 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 0.73 (0.62 đến 0.85) | 0.72 | không phát hiện |
| Ultralytics | không | Phantom chung | 17 | 19.97 | 20.75 | 21.17 | 29.15 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | -0.05 (-0.10 đến 0.00) | -0.04 | không phát hiện |
| Ultralytics | không | bơm 2100 (cận trên) | 2100 | 25.91 | 26.54 | 26.63 | 43.96 | 0.10 (0.00 đến 0.30) | 0.10 (0.00 đến 0.30) | 5.86 (5.81 đến 5.90) | 5.75 | không phát hiện |

DMR theo tốc độ khung (%): PyTorch loop/300 sạch 60FPS=100.00 30FPS=0.00 25FPS=0.00 20FPS=0.00 15FPS=0.00 10FPS=0.00 5FPS=0.00; PyTorch loop/None sạch 60FPS=100.00 30FPS=0.00 25FPS=0.00 20FPS=0.00 15FPS=0.00 10FPS=0.00 5FPS=0.00; batched_nms/300 sạch 60FPS=100.00 30FPS=0.00 25FPS=0.00 20FPS=0.00 15FPS=0.00 10FPS=0.00 5FPS=0.00; batched_nms/None sạch 60FPS=100.00 30FPS=0.00 25FPS=0.00 20FPS=0.00 15FPS=0.00 10FPS=0.00 5FPS=0.00; torchvision nms/300 sạch 60FPS=100.00 30FPS=0.00 25FPS=0.00 20FPS=0.00 15FPS=0.00 10FPS=0.00 5FPS=0.00; torchvision nms/None sạch 60FPS=100.00 30FPS=0.00 25FPS=0.00 20FPS=0.00 15FPS=0.00 10FPS=0.00 5FPS=0.00; Ultralytics/300 sạch 60FPS=100.00 30FPS=0.00 25FPS=0.00 20FPS=0.00 15FPS=0.00 10FPS=0.00 5FPS=0.00; Ultralytics/None sạch 60FPS=100.00 30FPS=0.00 25FPS=0.00 20FPS=0.00 15FPS=0.00 10FPS=0.00 5FPS=0.00

Công đoạn gây trễ của các khung trễ hạn: torch_pure|300 bơm 2100 (cận trên): {'nms': 1000}; torch_pure|None Overload từng ảnh: {'nms': 157}; torch_pure|None bơm 2100 (cận trên): {'nms': 1000}; tv_batched|300 bơm 2100 (cận trên): {'pre': 1}; ultra_native|None bơm 2100 (cận trên): {'fwd': 1}

## cores1_allocv5

| Backend | top-k | Nhánh | N vào NMS | p50 | p95 | p99 | Lớn nhất | DMR (KTC 95%) | Tăng DMR (KTC 95%) | Thêm ms (KTC 95%) | Thêm ở NMS | Gây trễ hạn |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| torchvision nms | không | sạch | 45* | 307.83 | 317.51 | 325.51 | 326.58 | 100.00 (100.00 đến 100.00) | | | | KHÔNG kịp hạn |
| torchvision nms | không | Overload chung | 5578 | 316.65 | 331.53 | 338.10 | 341.11 | 100.00 (100.00 đến 100.00) | 0.00 (0.00 đến 0.00) | 11.34 (8.47 đến 14.38) | 8.36 | không phát hiện |
| torchvision nms | không | Phantom chung | 4812 | 315.63 | 330.57 | 339.01 | 342.69 | 100.00 (100.00 đến 100.00) | 0.00 (0.00 đến 0.00) | 10.74 (7.50 đến 13.93) | 8.77 | không phát hiện |
| torchvision nms | không | sạch, dùng lại tensor | 45 | 293.12 | 311.65 | 312.44 | 313.62 | 100.00 (100.00 đến 100.00) | 0.00 (0.00 đến 0.00) | -4.86 (-7.38 đến -2.33) | 0.00 | không phát hiện |

| Backend | Nhánh | Page fault trung vị / trung bình | Thêm so với sạch bản sao (ms) | Thêm so với sạch dùng lại tensor (ms) |
|---|---|---|---|---|
| torchvision nms | sạch bản sao | 20384 / 17838 | | |
| torchvision nms | Overload chung | 21171 / 19096 | 11.34 (8.47 đến 14.38) | 16.20 (13.05 đến 19.31) |
| torchvision nms | Phantom chung | 20384 / 18692 | 10.74 (7.50 đến 13.93) | 15.60 (12.06 đến 18.97) |
| torchvision nms | sạch, dùng lại tensor | 12736 / 15583 | -4.86 (-7.38 đến -2.33) |  |

DMR theo tốc độ khung (%): torchvision nms/None sạch 60FPS=100.00 30FPS=100.00 25FPS=100.00 20FPS=100.00 15FPS=100.00 10FPS=100.00 5FPS=100.00

Công đoạn gây trễ của các khung trễ hạn: tv_nms|None sạch: {'fwd': 994, 'dec': 508, 'nms': 258, 'pre': 148, 'flt': 92}; tv_nms|None Overload chung: {'nms': 4180, 'fwd': 762, 'dec': 57, 'pre': 1}; tv_nms|None Phantom chung: {'nms': 4010, 'fwd': 885, 'dec': 94, 'pre': 11}; tv_nms|None sạch, dùng lại tensor: {'fwd': 635, 'dec': 431, 'nms': 424, 'pre': 309, 'flt': 201}

## cores4_rt01

| Backend | top-k | Nhánh | N vào NMS | p50 | p95 | p99 | Lớn nhất | DMR (KTC 95%) | Tăng DMR (KTC 95%) | Thêm ms (KTC 95%) | Thêm ở NMS | Gây trễ hạn |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| PyTorch loop | 300 | sạch | 93* | 22.74 | 24.82 | 25.72 | 25.83 | 0.00 (0.00 đến 0.00) | | | | kịp hạn |
| PyTorch loop | 300 | Overload chung | 99 | 22.84 | 24.96 | 25.94 | 26.41 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 0.05 (-0.01 đến 0.13) | 0.07 | không phát hiện |
| PyTorch loop | 300 | Overload từng ảnh | 300 | 26.96 | 28.52 | 29.63 | 29.70 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 4.17 (3.79 đến 4.56) | 4.11 | không phát hiện |
| PyTorch loop | 300 | Phantom chung | 135 | 23.10 | 25.28 | 25.99 | 26.27 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 0.39 (0.20 đến 0.60) | 0.40 | không phát hiện |
| PyTorch loop | 300 | bơm 2100 (cận trên) | 300 | 45.10 | 45.94 | 46.20 | 46.29 | 100.00 (100.00 đến 100.00) | 100.00 (100.00 đến 100.00) | 22.28 (22.01 đến 22.54) | 22.21 | CÓ |
| PyTorch loop | không | sạch | 93* | 22.76 | 25.66 | 32.32 | 32.46 | 0.00 (0.00 đến 0.00) | | | | kịp hạn |
| PyTorch loop | không | Overload chung | 99 | 22.86 | 25.23 | 32.24 | 32.63 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 0.03 (-0.05 đến 0.11) | 0.04 | không phát hiện |
| PyTorch loop | không | Overload từng ảnh | 1508 | 37.68 | 44.37 | 45.84 | 45.94 | 90.00 (82.00 đến 98.00) | 90.00 (80.00 đến 98.00) | 14.63 (13.58 đến 15.73) | 14.64 | CÓ |
| PyTorch loop | không | Phantom chung | 135 | 23.13 | 26.07 | 29.94 | 32.26 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 0.38 (0.11 đến 0.68) | 0.39 | không phát hiện |
| PyTorch loop | không | bơm 2100 (cận trên) | 2100 | 235.60 | 236.90 | 237.24 | 237.86 | 100.00 (100.00 đến 100.00) | 100.00 (100.00 đến 100.00) | 212.47 (211.96 đến 212.87) | 212.44 | CÓ |
| batched_nms | 300 | sạch | 93* | 21.66 | 22.44 | 22.59 | 22.83 | 0.00 (0.00 đến 0.00) | | | | kịp hạn |
| batched_nms | 300 | Overload chung | 99 | 21.65 | 22.46 | 22.66 | 22.77 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | -0.02 (-0.04 đến 0.01) | 0.00 | không phát hiện |
| batched_nms | 300 | Overload từng ảnh | 300 | 21.82 | 22.61 | 22.86 | 22.90 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 0.16 (0.13 đến 0.20) | 0.07 | không phát hiện |
| batched_nms | 300 | Phantom chung | 135 | 21.66 | 22.45 | 22.61 | 40.96 | 0.04 (0.00 đến 0.24) | 0.04 (0.00 đến 0.24) | 0.00 (-0.02 đến 0.03) | 0.01 | không phát hiện |
| batched_nms | 300 | bơm 2100 (cận trên) | 300 | 21.90 | 22.73 | 22.94 | 23.07 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 0.25 (0.22 đến 0.28) | 0.09 | không phát hiện |
| batched_nms | không | sạch | 93* | 21.66 | 22.45 | 22.57 | 22.69 | 0.00 (0.00 đến 0.00) | | | | kịp hạn |
| batched_nms | không | Overload chung | 99 | 21.64 | 22.49 | 22.67 | 23.67 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | -0.01 (-0.04 đến 0.01) | 0.00 | không phát hiện |
| batched_nms | không | Overload từng ảnh | 1508 | 22.87 | 23.93 | 24.19 | 24.25 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 1.28 (1.18 đến 1.39) | 1.28 | không phát hiện |
| batched_nms | không | Phantom chung | 135 | 21.65 | 22.45 | 22.62 | 22.79 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 0.00 (-0.03 đến 0.03) | 0.01 | không phát hiện |
| batched_nms | không | bơm 2100 (cận trên) | 2100 | 27.70 | 28.49 | 28.78 | 41.15 | 0.20 (0.00 đến 0.60) | 0.20 (0.00 đến 0.60) | 6.06 (6.03 đến 6.09) | 6.03 | không phát hiện |
| torchvision nms | 300 | sạch | 93* | 21.59 | 22.38 | 22.51 | 22.81 | 0.00 (0.00 đến 0.00) | | | | kịp hạn |
| torchvision nms | 300 | Overload chung | 99 | 21.59 | 22.38 | 22.62 | 22.98 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | -0.01 (-0.04 đến 0.01) | 0.00 | không phát hiện |
| torchvision nms | 300 | Overload từng ảnh | 300 | 21.75 | 22.53 | 22.75 | 22.90 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 0.16 (0.12 đến 0.19) | 0.09 | không phát hiện |
| torchvision nms | 300 | Phantom chung | 135 | 21.59 | 22.39 | 22.56 | 22.71 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 0.00 (-0.03 đến 0.03) | 0.01 | không phát hiện |
| torchvision nms | 300 | bơm 2100 (cận trên) | 300 | 21.77 | 22.52 | 22.79 | 22.92 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 0.19 (0.16 đến 0.22) | 0.11 | không phát hiện |
| torchvision nms | không | sạch | 93* | 21.60 | 22.43 | 22.58 | 22.65 | 0.00 (0.00 đến 0.00) | | | | kịp hạn |
| torchvision nms | không | Overload chung | 99 | 21.59 | 22.45 | 22.64 | 22.77 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | -0.01 (-0.03 đến 0.01) | 0.00 | không phát hiện |
| torchvision nms | không | Overload từng ảnh | 1508 | 22.79 | 23.68 | 24.10 | 24.15 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 1.20 (1.09 đến 1.32) | 1.19 | không phát hiện |
| torchvision nms | không | Phantom chung | 135 | 21.60 | 22.44 | 22.57 | 22.73 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 0.00 (-0.03 đến 0.03) | 0.01 | không phát hiện |
| torchvision nms | không | bơm 2100 (cận trên) | 2100 | 28.45 | 29.22 | 29.51 | 29.67 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 6.87 (6.83 đến 6.90) | 6.85 | không phát hiện |
| Ultralytics | 300 | sạch | 93* | 21.98 | 22.78 | 22.90 | 22.99 | 0.00 (0.00 đến 0.00) | | | | kịp hạn |
| Ultralytics | 300 | Overload chung | 99 | 21.98 | 22.79 | 23.01 | 23.43 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | -0.01 (-0.04 đến 0.01) | 0.00 | không phát hiện |
| Ultralytics | 300 | Overload từng ảnh | 300 | 22.18 | 22.97 | 23.21 | 25.46 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 0.19 (0.15 đến 0.23) | 0.10 | không phát hiện |
| Ultralytics | 300 | Phantom chung | 135 | 21.99 | 22.80 | 22.95 | 23.11 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 0.01 (-0.02 đến 0.04) | 0.01 | không phát hiện |
| Ultralytics | 300 | bơm 2100 (cận trên) | 300 | 22.18 | 22.96 | 23.23 | 35.03 | 0.20 (0.00 đến 0.60) | 0.20 (0.00 đến 0.60) | 0.23 (0.20 đến 0.26) | 0.12 | không phát hiện |
| Ultralytics | không | sạch | 93* | 21.99 | 22.80 | 22.96 | 23.12 | 0.00 (0.00 đến 0.00) | | | | kịp hạn |
| Ultralytics | không | Overload chung | 99 | 21.98 | 22.83 | 23.01 | 23.40 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | -0.01 (-0.04 đến 0.01) | 0.00 | không phát hiện |
| Ultralytics | không | Overload từng ảnh | 1508 | 23.09 | 24.14 | 24.33 | 24.44 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 1.08 (0.97 đến 1.20) | 1.06 | không phát hiện |
| Ultralytics | không | Phantom chung | 135 | 21.98 | 22.82 | 22.94 | 23.34 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 0.00 (-0.03 đến 0.03) | 0.01 | không phát hiện |
| Ultralytics | không | bơm 2100 (cận trên) | 2100 | 27.76 | 28.59 | 28.81 | 29.00 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 5.78 (5.74 đến 5.82) | 5.73 | không phát hiện |

DMR theo tốc độ khung (%): PyTorch loop/300 sạch 60FPS=100.00 30FPS=0.00 25FPS=0.00 20FPS=0.00 15FPS=0.00 10FPS=0.00 5FPS=0.00; PyTorch loop/None sạch 60FPS=100.00 30FPS=0.00 25FPS=0.00 20FPS=0.00 15FPS=0.00 10FPS=0.00 5FPS=0.00; batched_nms/300 sạch 60FPS=100.00 30FPS=0.00 25FPS=0.00 20FPS=0.00 15FPS=0.00 10FPS=0.00 5FPS=0.00; batched_nms/None sạch 60FPS=100.00 30FPS=0.00 25FPS=0.00 20FPS=0.00 15FPS=0.00 10FPS=0.00 5FPS=0.00; torchvision nms/300 sạch 60FPS=100.00 30FPS=0.00 25FPS=0.00 20FPS=0.00 15FPS=0.00 10FPS=0.00 5FPS=0.00; torchvision nms/None sạch 60FPS=100.00 30FPS=0.00 25FPS=0.00 20FPS=0.00 15FPS=0.00 10FPS=0.00 5FPS=0.00; Ultralytics/300 sạch 60FPS=100.00 30FPS=0.00 25FPS=0.00 20FPS=0.00 15FPS=0.00 10FPS=0.00 5FPS=0.00; Ultralytics/None sạch 60FPS=100.00 30FPS=0.00 25FPS=0.00 20FPS=0.00 15FPS=0.00 10FPS=0.00 5FPS=0.00

Công đoạn gây trễ của các khung trễ hạn: torch_pure|300 bơm 2100 (cận trên): {'nms': 500}; torch_pure|None Overload từng ảnh: {'nms': 450}; torch_pure|None bơm 2100 (cận trên): {'nms': 500}; tv_batched|300 Phantom chung: {'pre': 1}; tv_batched|None bơm 2100 (cận trên): {'pre': 1}; ultra_native|300 bơm 2100 (cận trên): {'pre': 1}

## cores4_rt25

| Backend | top-k | Nhánh | N vào NMS | p50 | p95 | p99 | Lớn nhất | DMR (KTC 95%) | Tăng DMR (KTC 95%) | Thêm ms (KTC 95%) | Thêm ở NMS | Gây trễ hạn |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| PyTorch loop | 300 | sạch | 21* | 21.73 | 22.62 | 22.79 | 23.18 | 0.00 (0.00 đến 0.00) | | | | kịp hạn |
| PyTorch loop | 300 | Overload chung | 21 | 21.69 | 22.61 | 22.73 | 23.01 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | -0.02 (-0.07 đến 0.02) | -0.03 | không phát hiện |
| PyTorch loop | 300 | Overload từng ảnh | 300 | 26.84 | 28.12 | 29.22 | 29.37 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 5.12 (4.86 đến 5.40) | 5.04 | không phát hiện |
| PyTorch loop | 300 | Phantom chung | 17 | 21.63 | 22.43 | 22.59 | 23.22 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | -0.08 (-0.14 đến -0.02) | -0.11 | không phát hiện |
| PyTorch loop | 300 | bơm 2100 (cận trên) | 300 | 44.79 | 45.43 | 45.68 | 47.64 | 100.00 (100.00 đến 100.00) | 100.00 (100.00 đến 100.00) | 23.08 (22.98 đến 23.17) | 22.93 | CÓ |
| PyTorch loop | không | sạch | 21* | 21.73 | 22.64 | 22.80 | 22.89 | 0.00 (0.00 đến 0.00) | | | | kịp hạn |
| PyTorch loop | không | Overload chung | 21 | 21.70 | 22.64 | 22.75 | 23.26 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | -0.02 (-0.07 đến 0.02) | -0.03 | không phát hiện |
| PyTorch loop | không | Overload từng ảnh | 1089 | 30.54 | 37.26 | 44.69 | 44.83 | 20.40 (10.00 đến 32.00) | 20.40 (10.00 đến 32.00) | 9.84 (8.93 đến 10.82) | 9.81 | CÓ |
| PyTorch loop | không | Phantom chung | 17 | 21.64 | 22.46 | 22.62 | 22.95 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | -0.08 (-0.15 đến -0.02) | -0.11 | không phát hiện |
| PyTorch loop | không | bơm 2100 (cận trên) | 2100 | 233.48 | 235.24 | 236.58 | 237.59 | 100.00 (100.00 đến 100.00) | 100.00 (100.00 đến 100.00) | 211.85 (211.68 đến 212.04) | 211.77 | CÓ |
| batched_nms | 300 | sạch | 21* | 21.51 | 22.11 | 22.38 | 22.48 | 0.00 (0.00 đến 0.00) | | | | kịp hạn |
| batched_nms | 300 | Overload chung | 21 | 21.49 | 22.15 | 22.41 | 22.80 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | -0.00 (-0.04 đến 0.04) | -0.01 | không phát hiện |
| batched_nms | 300 | Overload từng ảnh | 300 | 21.69 | 22.35 | 22.60 | 27.88 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 0.21 (0.16 đến 0.26) | 0.09 | không phát hiện |
| batched_nms | 300 | Phantom chung | 17 | 21.52 | 22.17 | 22.47 | 22.90 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 0.02 (-0.03 đến 0.06) | -0.01 | không phát hiện |
| batched_nms | 300 | bơm 2100 (cận trên) | 300 | 21.82 | 22.45 | 22.79 | 62.79 | 0.20 (0.00 đến 0.50) | 0.20 (0.00 đến 0.50) | 0.34 (0.29 đến 0.40) | 0.11 | không phát hiện |
| batched_nms | không | sạch | 21* | 21.49 | 22.11 | 22.36 | 22.49 | 0.00 (0.00 đến 0.00) | | | | kịp hạn |
| batched_nms | không | Overload chung | 21 | 21.48 | 22.13 | 22.39 | 22.62 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 0.00 (-0.04 đến 0.04) | -0.01 | không phát hiện |
| batched_nms | không | Overload từng ảnh | 1089 | 22.37 | 23.26 | 23.51 | 23.81 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 0.87 (0.73 đến 1.02) | 0.85 | không phát hiện |
| batched_nms | không | Phantom chung | 17 | 21.50 | 22.16 | 22.46 | 22.64 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 0.02 (-0.02 đến 0.06) | -0.01 | không phát hiện |
| batched_nms | không | bơm 2100 (cận trên) | 2100 | 27.66 | 28.24 | 28.54 | 57.51 | 0.40 (0.10 đến 0.80) | 0.40 (0.10 đến 0.80) | 6.18 (6.13 đến 6.23) | 6.07 | không phát hiện |
| torchvision nms | 300 | sạch | 21* | 21.42 | 22.05 | 22.30 | 22.51 | 0.00 (0.00 đến 0.00) | | | | kịp hạn |
| torchvision nms | 300 | Overload chung | 21 | 21.42 | 22.08 | 22.34 | 22.90 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 0.01 (-0.03 đến 0.04) | -0.00 | không phát hiện |
| torchvision nms | 300 | Overload từng ảnh | 300 | 21.61 | 22.24 | 22.51 | 22.61 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 0.20 (0.15 đến 0.25) | 0.11 | không phát hiện |
| torchvision nms | 300 | Phantom chung | 17 | 21.45 | 22.10 | 22.38 | 22.62 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 0.03 (-0.01 đến 0.07) | -0.01 | không phát hiện |
| torchvision nms | 300 | bơm 2100 (cận trên) | 300 | 21.69 | 22.31 | 22.57 | 22.80 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 0.30 (0.24 đến 0.35) | 0.14 | không phát hiện |
| torchvision nms | không | sạch | 21* | 21.45 | 22.06 | 22.31 | 22.42 | 0.00 (0.00 đến 0.00) | | | | kịp hạn |
| torchvision nms | không | Overload chung | 21 | 21.44 | 22.11 | 22.33 | 22.57 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 0.00 (-0.03 đến 0.04) | -0.00 | không phát hiện |
| torchvision nms | không | Overload từng ảnh | 1089 | 22.25 | 23.10 | 23.34 | 23.66 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 0.79 (0.68 đến 0.92) | 0.76 | không phát hiện |
| torchvision nms | không | Phantom chung | 17 | 21.46 | 22.11 | 22.41 | 22.61 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 0.02 (-0.02 đến 0.06) | -0.01 | không phát hiện |
| torchvision nms | không | bơm 2100 (cận trên) | 2100 | 28.39 | 29.04 | 29.25 | 29.36 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 6.98 (6.93 đến 7.03) | 6.88 | không phát hiện |
| Ultralytics | 300 | sạch | 21* | 21.82 | 22.43 | 22.67 | 22.90 | 0.00 (0.00 đến 0.00) | | | | kịp hạn |
| Ultralytics | 300 | Overload chung | 21 | 21.79 | 22.47 | 22.71 | 23.03 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | -0.01 (-0.06 đến 0.03) | -0.02 | không phát hiện |
| Ultralytics | 300 | Overload từng ảnh | 300 | 22.05 | 22.70 | 22.95 | 53.87 | 0.10 (0.00 đến 0.30) | 0.10 (0.00 đến 0.30) | 0.25 (0.19 đến 0.31) | 0.14 | không phát hiện |
| Ultralytics | 300 | Phantom chung | 17 | 21.81 | 22.48 | 22.78 | 22.98 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | -0.01 (-0.06 đến 0.05) | -0.04 | không phát hiện |
| Ultralytics | 300 | bơm 2100 (cận trên) | 300 | 22.16 | 22.78 | 23.06 | 66.02 | 0.20 (0.00 đến 0.50) | 0.20 (0.00 đến 0.50) | 0.38 (0.32 đến 0.43) | 0.17 | không phát hiện |
| Ultralytics | không | sạch | 21* | 21.81 | 22.42 | 22.69 | 22.80 | 0.00 (0.00 đến 0.00) | | | | kịp hạn |
| Ultralytics | không | Overload chung | 21 | 21.78 | 22.46 | 22.72 | 23.24 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | -0.01 (-0.06 đến 0.04) | -0.02 | không phát hiện |
| Ultralytics | không | Overload từng ảnh | 1089 | 22.58 | 23.41 | 23.90 | 24.17 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 0.76 (0.65 đến 0.89) | 0.73 | không phát hiện |
| Ultralytics | không | Phantom chung | 17 | 21.80 | 22.48 | 22.78 | 22.96 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | -0.01 (-0.06 đến 0.05) | -0.04 | không phát hiện |
| Ultralytics | không | bơm 2100 (cận trên) | 2100 | 27.68 | 28.35 | 28.58 | 28.77 | 0.00 (0.00 đến 0.00) | 0.00 (0.00 đến 0.00) | 5.87 (5.82 đến 5.93) | 5.78 | không phát hiện |

DMR theo tốc độ khung (%): PyTorch loop/300 sạch 60FPS=100.00 30FPS=0.00 25FPS=0.00 20FPS=0.00 15FPS=0.00 10FPS=0.00 5FPS=0.00; PyTorch loop/None sạch 60FPS=100.00 30FPS=0.00 25FPS=0.00 20FPS=0.00 15FPS=0.00 10FPS=0.00 5FPS=0.00; batched_nms/300 sạch 60FPS=100.00 30FPS=0.00 25FPS=0.00 20FPS=0.00 15FPS=0.00 10FPS=0.00 5FPS=0.00; batched_nms/None sạch 60FPS=100.00 30FPS=0.00 25FPS=0.00 20FPS=0.00 15FPS=0.00 10FPS=0.00 5FPS=0.00; torchvision nms/300 sạch 60FPS=100.00 30FPS=0.00 25FPS=0.00 20FPS=0.00 15FPS=0.00 10FPS=0.00 5FPS=0.00; torchvision nms/None sạch 60FPS=100.00 30FPS=0.00 25FPS=0.00 20FPS=0.00 15FPS=0.00 10FPS=0.00 5FPS=0.00; Ultralytics/300 sạch 60FPS=100.00 30FPS=0.00 25FPS=0.00 20FPS=0.00 15FPS=0.00 10FPS=0.00 5FPS=0.00; Ultralytics/None sạch 60FPS=100.00 30FPS=0.00 25FPS=0.00 20FPS=0.00 15FPS=0.00 10FPS=0.00 5FPS=0.00

Công đoạn gây trễ của các khung trễ hạn: torch_pure|300 bơm 2100 (cận trên): {'nms': 1000}; torch_pure|None Overload từng ảnh: {'nms': 204}; torch_pure|None bơm 2100 (cận trên): {'nms': 1000}; tv_batched|300 bơm 2100 (cận trên): {'fwd': 2}; tv_batched|None bơm 2100 (cận trên): {'pre': 4}; ultra_native|300 Overload từng ảnh: {'fwd': 1}; ultra_native|300 bơm 2100 (cận trên): {'fwd': 2}

\* nhánh sạch: trung vị số ứng viên vượt ngưỡng của bộ đó (0,25; riêng rt01 là 0,01) trước top-k.
"Không phát hiện" không có nghĩa là an toàn hay tương đương (PREREG).
