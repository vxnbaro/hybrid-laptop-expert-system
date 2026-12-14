# P05 · Kết nối P04

```text
recommend(purpose, budget, max_weight, workload)
  → JSON stdin → SWI-Prolog infer_json → kiểm tra cấu trúc
  → rejected giữ nguyên
  → eligible → evaluate từng fact → unscored hoặc scored
  → sắp xếp scored → recommendations[0:3]
```

API Python trong [recommendation.py](../../src/recommendation.py) nhận đúng bốn giá trị theo [P04](../P04-Inference-Engine/01-Inference-Engine.md). JSON mẫu gửi từ thư mục gốc qua lệnh trong [README](../../README.md).

```json
{"purpose":"lap_trinh_ai","budget":20,"max_weight":1.85,"workload":"heavy"}
```

purpose thuộc van_phong, lap_trinh_ai, gaming, do_hoa. Ngân sách 10–50 triệu bước 0.5 và trần cân nặng 1–2.8 kg bước 0.05. Nhẹ/Vừa/Nặng tương ứng light/medium/heavy. Phiên mặc định dùng lap_trinh_ai, 26, 1.6, heavy. P04 chuẩn hóa ngân sách sang VND, quyết định toàn bộ điều kiện bắt buộc. Python dùng argv cố định, cwd theo tệp nguồn, UTF-8 và timeout 45 giây.

Kết quả thành công giữ context, requirements, trace, stop, eligible và rejected gồm fact, status, trace và reasons gốc. Nối kết quả mờ với fact qua laptop_id. Trường scored và recommendations có score, workload, memberships, active (id, antecedents, strength, consequent), cuts và centroid (lưới). Dùng cuts và [hàm đầu ra](01-Fuzzy-Design.md) để tái lập đường hợp. K015 chọn tối đa ba điểm hữu hạn trong [0,100], giảm dần theo điểm gốc, hòa theo ID tăng. Không loại điểm 0 hợp lệ. Không bổ sung ứng viên bị loại.

| status | Diễn giải |
|---|---|
| ok | Có điểm cho mọi ứng viên |
| partial | Có cả scored và unscored |
| no_eligible | Không qua lọc cứng |
| no_valid_score | Có ứng viên nhưng tất cả thiếu điểm hợp lệ |
| error | Kiểm tra error trước khi truy cập các danh sách |

unscored mang score null và error theo trường hoặc lỗi suy luận. integrate cho phép thử fact thiếu biến mờ trên bản sao phiên P04. CSV thật sai bị loader P03 chặn toàn bộ trước bước này. Lỗi P04 trả p04_failure kèm code và detail, có thể do input hoặc dataset. Lỗi vận chuyển gồm timeout, FileNotFoundError, invalid_encoding, invalid_json, invalid_schema. Khi tích hợp giao diện về sau chỉ hiển thị thông báo phù hợp, không in nguyên văn lỗi hệ thống.

## Kiểm tra phản hồi R01

recommend chuyển cả yêu cầu gốc cho integrate(data, request). Kiểm tra số nguyên VND, lưới kg, ánh xạ purpose/profile và workload so với yêu cầu sau khi chuẩn hóa như P04. integrate(data) chỉ dành cho bản chụp kiểm thử khi không có yêu cầu gốc. Chế độ này vẫn kiểm miền và cấu trúc nhưng không thể phát hiện việc đổi sang một yêu cầu khác hợp lệ.

Trước khi chấm bất kỳ máy nào, kiểm tra stop, schema, đủ 24 ID SYN-001…024 duy nhất qua hai danh sách, các kiểu, miền và cặp CPU/GPU theo P02. weight_kg là dữ kiện bắt buộc. Chỉ performance và battery_hours được phép thiếu hoặc sai để chuyển riêng máy đủ điều kiện sang unscored. JSON lỗi, trùng khóa, số không hữu hạn bị từ chối toàn phiên ngay khi giải mã.

Đối chiếu r01–r04 với hồ sơ và requirements, scope session, cập nhật và bằng chứng. Với mỗi máy kiểm scope theo ID, thứ tự, conflict, sources, knowledge, added và evidence. Các so sánh trích đúng actual/expected từ fact và context hoặc requirements. Máy đạt cần r05, r07, r06 và không có lý do loại. Máy loại phải có lý do failed đúng trường, luật, nguồn, không lặp. Khi cả giá và cân nặng đều có lý do loại, trace cục bộ có thể rỗng. Không có lượt evaluate nào nếu schema sai.

Đây là kiểm tra tính nhất quán thông điệp. Python không chạy lại điều kiện cứng hay đối chiếu từng giá trị với CSV. Nếu đồng thời thay đổi nhiều trường để tạo một thông điệp giả nhưng nhất quán, kiểm tra cấu trúc không xác thực được nguồn. Khi hợp đồng trace P04 thay đổi cần cập nhật các mẫu trong adapter và kiểm thử.

## Vết chạy thật của phiên mẫu

P04 chọn programming qua r02, RAM tối thiểu 16 GB, SSD tối thiểu 512 GB. 8 máy qua, 16 bị loại. Ví dụ SYN-001 trượt r06 vì RAM 4 < 16 GB. Chỉ chấm 8 máy qua lọc.

SYN-016 (76, 1.85, 7) có mức thuộc theo thứ tự bảng thiết kế lần lượt (0,0.4,1), (0,1,1/6), (0.5,1,0). Các luật heavy kích hoạt như sau.

| Hậu tố ID | Mức | Kết luận |
|---|---:|---|
| 110 | 0.4 | low |
| 111 | 0.4 | medium |
| 120, 121 | 1/6 | low |
| 210 | 0.5 | medium |
| 211 | 1 | high |
| 220, 221 | 1/6 | medium |

MAX cho ba nhãn là (0.4, 0.5, 1). Điểm centroid 60.01821192052974. Đây là điểm phù hợp giả lập theo phiên. Giao diện MVP vẫn dùng mã cũ.
