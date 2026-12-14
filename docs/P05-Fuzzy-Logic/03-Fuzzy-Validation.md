# P05 · Kiểm chứng ngày 14/12/2026

## R01 · Môi trường và kết quả

Tại gốc repo, dùng Python 3.12.10 của venv D18, scikit-fuzzy 0.5.0, NumPy 2.5.5, SciPy 1.18.1 và SWI-Prolog. Chạy mã của checkout hiện hành.

| Lệnh hoặc phép kiểm | Kết quả |
|---|---|
| python -B src/validate_dataset.py | PASS · rows=24 issues=0, exit 0 |
| python -B -m unittest discover -s tests | PASS · 39/39 trong 76.462 s, exit 0, 32 bài trước R01 + 7 mới, không skip |
| [test_fuzzy_suitability.py](../../tests/test_fuzzy_suitability.py) | PASS · 7 bài, 81 luật, cặp trội, lưới kề, biên, giao nhau, kiểm tra sai kiểu, thiếu và ngoài miền, hướng tại các đỉnh |
| [test_recommendation.py](../../tests/test_recommendation.py) | PASS · 11 bài, P04 thật, so nguyên kết quả, theo dõi lời gọi, lỗi giao tiếp, fixture thiếu thuộc tính, tie, điểm 0, cwd có dấu |
| Lệnh ví dụ README | PASS · ok, SYN-011, SYN-016, SYN-007 |

7 phiên P04 gốc có lần lượt 9/1/0/1/1/0/1 máy hợp lệ. Kiểm thêm 4 mục đích × 3 mức tải. So sánh từng phiên với JSON trực tiếp, gồm lý do loại và vết luật. Đổi workload giữ nguyên eligible và rejected. Phiên lặp lại cho kết quả giống nhau. Fixture xóa dần performance chỉ trên bản sao trong bộ nhớ cho partial rồi no_valid_score. Dùng kiểm thử sắp xếp riêng cho điểm 0, đồng điểm và điểm cách nhau 0.0001.

## Đối chứng số

R01 cập nhật kỳ vọng cùng ví dụ (45, 1.2, 8) từ hai mức cắt 0.5 thành 1 do hai lõi tiếp giáp. Oracle giữ nguyên 81 kết luận và công thức tích phân. Với đầu vào, tính độc lập bằng cách nhân đôi từng đoạn tuyến tính cũ rồi giới hạn mức thuộc ở 1. Mã thực thi dùng hình thang trực tiếp. Ngưỡng sai lệch định trước 0.1 điểm. Hàm oracle trong test dùng đoạn thẳng độc lập và bảng ký tự kỳ vọng, hợp riêng từng luật rồi lấy tổng hình thang trên 10.001 mẫu. Ví dụ tính tay ở [thiết kế](01-Fuzzy-Design.md) cho 67.1739130435, sai khác dưới 0.001 trên cả 1.001 và 10.001 mẫu.

72 lượt đánh giá thuần trên 24 fact × 3 workload và 1.029 điểm lưới đều có activation dương và điểm hữu hạn. Đây là thử bộ mờ riêng, không thay đổi eligibility trong phiên thật. Sai lệch lớn nhất so với oracle trên lưới dưới 0.000001 điểm. Lưới gồm tích Descartes của ba dãy sau cho từng workload.

- Performance 0, 30, 45, 60, 70, 80, 100.
- Weight 0.9, 1.2, 1.5, 1.8, 2.1, 2.4, 3.
- Battery 2, 4, 6, 8, 10, 12, 16.

## Độ nhạy thực tế

Lập trình, 20 triệu, 1.85 kg. Bảng ghi phần số của SYN-xxx. Chỉ làm tròn khi trình bày.

| Tải | 010 | 016 | Ba đề xuất theo thứ tự và điểm |
|---|---:|---:|---|
| Nhẹ | 81.429 | 45.700 | 010 (81.429), 019 (81.429), 009 (73.535) |
| Vừa | 81.429 | 65.672 | 010 (81.429), 009 (69.750), 008 (67.174) |
| Nặng | 50.000 | 60.018 | 011 (67.174), 016 (60.018), 007 (50.000) |

Kỳ vọng đảo thứ tự đạt. Với tải Nặng, 007 hòa 009, 010 và 019 tại 50 nên được chọn theo ID. Giá chỉ dùng để lọc cứng.

## Đối chiếu trước và sau R01

So sánh toàn bộ cặp có performance không thấp hơn, weight_kg không cao hơn và battery_hours không thấp hơn, với ít nhất một thuộc tính tốt hơn. Có 83 cặp trong 24 máy. Kiểm tra điểm gốc không dùng sai số cho các cặp này, kể cả máy bị P04 loại ở một số phiên.

| Tải | Số cặp đảo trước → sau | Cặp từng bị đảo |
|---|---:|---|
| Nhẹ | 2 → 0 | 012/019 và 021/019 |
| Vừa | 1 → 0 | 002/001 |
| Nặng | 1 → 0 | 002/001 |

Tổng 4/249 → 0/249. Phiên lập trình 26 triệu, 1.6 kg, tải Nhẹ có 9 máy đạt. Trước sửa, 010 (81.429), 019 (79.066), 012 (78.529) dẫn đầu, 021 (78.529) đứng thứ tư. Sau sửa 010, 012, 019, 021 đều đạt 81.428571 và xếp theo ID. Do đó 021 vẫn ngoài top 3 dù trội hơn 019. Đây là hệ quả của quy tắc hòa điểm D22.

Kiểm tra độc lập từng cặp kề nhau trên lưới bảy mốc mỗi trục, giữ nguyên hai trục khác. Mỗi cột có 6 × 7 × 7 = 294 bước mỗi tải. Đếm mức giảm lớn hơn 10⁻⁹ điểm.

| Tải | Tăng performance | Giảm weight | Tăng battery |
|---|---:|---:|---:|
| Nhẹ | 18 → 0 | 16 → 0 | 18 → 0 |
| Vừa | 10 → 0 | 22 → 0 | 22 → 0 |
| Nặng | 8 → 0 | 32 → 0 | 32 → 0 |

Tổng 178/2.646 → 0/2.646. Trước sửa, mức giảm lớn nhất khoảng 2.89916 điểm. Ví dụ Nhẹ, 0.9 kg, 8 giờ, tăng performance từ 60 lên 70 từng làm điểm từ 81.42857 về 78.52941. Sau sửa cả hai là 81.42857. [Thiết kế](01-Fuzzy-Design.md) giải thích cách giữ độ cao khi các luật cùng kết luận.

Thăm dò bổ sung ngoài unittest bằng cách chèn trung điểm mỗi khoảng, làm tròn tọa độ đến 5 chữ số thập phân. Với 13 mốc mỗi trục, 3 tải, kiểm 6.591 điểm và 18.252 bước kề nhau. Không có bước giảm vượt 10⁻⁹, nhiễu giảm lớn nhất khoảng 1.05 × 10⁻¹². Không suy rộng thành đơn điệu toàn miền. Chưa thẩm định phần cứng, chưa kết nối giao diện.

## R01 · Từ chối phản hồi lỗi

Dùng phiên gaming 17 triệu, 2.15 kg, Nặng từ SWI-Prolog thật với một máy đạt SYN-014. Thay đổi độc lập trên từng bản sao.

| Thay đổi | Trước | Sau |
|---|---|---|
| Bỏ một máy bị loại | ok | invalid_schema |
| ID máy đạt thành UNKNOWN | ok | invalid_schema |
| Xóa các bước trong trace máy đạt | ok | invalid_schema |
| Budget và kg bằng 0, purpose không hợp lệ | ok | invalid_schema |
| RAM là chuỗi bad | ok | invalid_schema |

Cả năm ca đều dừng trước lượt evaluate đầu tiên. Regression bổ sung kiểm tra thừa hoặc trùng ID, thiếu weight, sai scope, rule, evidence, conflict, sources, reasons, miền trường, JSON trùng khóa, số không hữu hạn và phản hồi đúng cấu trúc nhưng lệch từng input yêu cầu. Thiếu hoặc sai performance/battery riêng lẻ cho unscored có lý do. Đã chạy bổ sung bản sao P03/P04 trong thư mục tạm với CSV thiếu SYN-024. SWI trả dataset_error, exit 1, adapter trả error/p04_failure và không có danh sách đề xuất. Dataset gốc giữ nguyên.
