# P04 · Bằng chứng kiểm thử

Ngày 14/12/2026 trên main e7e14a7, với P03 và R02 trong working tree. [Bộ thử P04](../../tests/test_inference_engine.py) gọi SWI-Prolog thật. Kỳ vọng được lập từ ma trận A1–A4, D16 và CSV bằng Python Decimal độc lập với mã Prolog.

## Review R02 trước triển khai

PASS về hợp đồng. Đã đọc app.py, knowledge_p03.pl và test_d18_workload_choices, chạy lại test D18, đối chiếu ánh xạ Nhẹ/light/3.0, Vừa/medium/5.5, Nặng/heavy/8.0. Ảnh Chrome D18 trong harness cho thấy Nặng được chọn, 26 triệu, 1,60 kg và điểm MVP 81,11. Điểm 45,0 và 60,15 của hai mức còn lại thuộc biên bản Chrome trước đó. Review này kiểm mã và bằng chứng có sẵn. Runtime UI chưa được chạy lại trong P04.

## Kết quả chạy lại tại thư mục gốc

| Lệnh | Quan sát | Exit |
|---|---|---:|
| python -B src/validate_dataset.py | 24 dòng, 0 lỗi | 0 |
| python -B -m unittest discover -s tests -k d18 -v | 1 bài D18 đạt | 0 |
| python -B -m unittest discover -s tests -v | 21/21, gồm 14 hồi quy và 7 bài P04 | 0 |
| git diff --check | Sạch | 0 |

## Đối chiếu qua infer_json

Cả bảy ca dùng heavy. Kiểm cả tập ID, thuộc tính, các lý do thực tế, hồ sơ, thứ tự xung đột, kết luận và nguồn cho từng máy. ID rút gọn bỏ tiền tố SYN-.

| Mục đích | Triệu VND | kg | ID kỳ vọng | Thực tế |
|---|---:|---:|---|---|
| lap_trinh_ai | 26 | 1,60 | 006–012, 019, 021 | Khớp 9 |
| gaming | 17 | 2,15 | 014 | Khớp 1 |
| gaming | 17 | 2,10 | ∅ | Khớp 0 |
| van_phong | 10,5 | 1,45 | 003 | Khớp 1 |
| do_hoa | 15,5 | 1,20 | 008 | Khớp 1 |
| do_hoa | 15,5 | 1,15 | ∅ | Khớp 0 |
| gaming | 20,5 | 1,65 | 020 | Khớp 1 |

## Trace thực của gaming, 17 triệu, 2,15 kg, heavy

Trích từ lệnh JSON trong README. Phiên kích hoạt r03 với nguồn a3 và k007–k009, thêm min_ram_gb=16, min_ssd_gb=512, required_gpu_type=dedicated và profile_selected. Đối với SYN-014, bước đầu tiên là:

```json
{
  "scope": "SYN-014",
  "rule": "r05",
  "conflict": ["r05", "r07"],
  "evidence": [{"actual":17000000,"expected":17000000,"field":"price_vnd","op":"le","status":"pass"}],
  "added": {"budget_ok":true},
  "knowledge":["k002"],
  "sources":["br1"]
}
```

Sau r05, chỉ còn r07 khả dụng. Trọng lượng 2,15 bằng trần nên thêm weight_ok. Tập tiếp theo là [r06]. Máy đạt RAM 16, SSD 512 và GPU dedicated. Điều kiện sRGB được bỏ qua vì hồ sơ gaming đã hoàn chỉnh và không quy định mốc màu. r06 thêm eligible và chu kỳ dừng. SYN-013 ghi lý do ram_gb 8 < 16 với nguồn điều kiện r06. Vết kích hoạt của máy này chỉ có r05 và r07.

## Kiểm thử mở rộng

- 360 phiên trong một tiến trình SWI dùng chung snapshot tĩnh, tạo WM mới mỗi lần. Lưới gồm 4 mục đích × 5 ngân sách (10, 15,5, 17, 26, 50) × 6 trần kg (1, 1,2, 1,6, 2,1, 2,15, 2,8) × 3 workload. Hai danh sách đã sắp khớp ở 360/360 phiên, tương ứng 8.640 lượt phân loại. Đổi workload giữ tập ID.
- 2.997 cặp nấc của slider (81 × 37) qua bước chuẩn hóa. Gọi gaming, design rồi gaming với sai số máy cho kết quả gaming trùng toàn bộ. Ca thử này sử dụng infer/5 công khai.
- JSON kiểm sai miền, sai bước, sai kiểu, danh mục lạ, thiếu hoặc thừa trường. Khi thăm dò, phát hiện dữ liệu dư sau JSON từng được chấp nhận. Đã bổ sung kiểm tra phần cuối và ca hồi quy. Prolog kiểm thêm vô cực, NaN, toán tử lạ, hồ sơ chưa chọn và thiếu sRGB khi design cần.
- Bản sao tạm của r04 đổi 95 thành 96 làm SYN-008 (95%) bị loại ở 15,5 triệu và 1,2 kg. Truy vấn trả ngưỡng mới 96. Làm hỏng header trong bản sao cho lỗi JSON và exit 1. Đây là kiểm tra engine thực sự đọc kết luận P03.

Giới hạn kiểm thử gồm bảy trường hợp đầy đủ qua CLI và lưới mở rộng qua cùng lõi suy diễn. Kiểm tra mọi nấc slider chỉ bao phủ chuẩn hóa. Engine hỗ trợ cú pháp và cấu trúc hồ sơ hiện có trong P03. Cần cập nhật kiểm thử khi mở rộng ngôn ngữ luật.
