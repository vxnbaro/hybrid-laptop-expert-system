# P04 · Suy diễn tiến

[Module SWI-Prolog](../../src/inference_engine.pl) dùng trực tiếp [Knowledge Base P03](../../src/knowledge_base.pl). Đầu ra là các máy đạt cấu hình và những máy bị loại kèm lý do. Thứ tự ID giúp đối chiếu các phiên.

## Căn cứ VKU

[Chapter 3 — Methods of Inference](<../../../Chapter 3. Methods of Inference-3.pdf>), tr. 34–35 minh họa Working Memory, so khớp điều kiện và agenda trong ví dụ Rete. P04 quét lại tập luật nhỏ mỗi vòng. Tr. 42–45 mô tả suy diễn dựa trên dữ kiện, thêm kết luận và dừng khi hết luật khả dụng. Tr. 56–57 mô tả tập xung đột và ưu tiên theo thứ tự. Chọn ID tăng dần và chia phạm vi theo phiên/máy là quyết định triển khai của dự án.

## Truy vấn Prolog và JSON

Từ gốc repo, chạy `swipl -q -s src/inference_engine.pl`, sau đó:

```prolog
?- infer(lap_trinh_ai,26,1.6,heavy,R), length(R.eligible,N).
?- infer(gaming,17,2.15,heavy,R), R.eligible=[Machine], T=Machine.trace.
```

Dùng Python với thư mục làm việc là gốc repo. Lệnh cố định nhận một đối tượng JSON qua stdin rồi đọc tới EOF.

```python
import json
import subprocess

request = dict(purpose="gaming", budget=17, max_weight=2.15, workload="heavy")
proc = subprocess.run(
    ["swipl", "-q", "-s", "src/inference_engine.pl", "-g", "infer_json", "-t", "halt"],
    input=json.dumps(request), capture_output=True, encoding="utf-8", timeout=30,
)
if not proc.stdout:
    raise RuntimeError(proc.stderr)
result = json.loads(proc.stdout)
if proc.returncode:
    raise RuntimeError(result["error"])
print([item["fact"]["laptop_id"] for item in result["eligible"]])
```

| Khóa theo thứ tự infer/5 | Miền | Mặc định giao diện |
|---|---|---|
| purpose | van_phong, lap_trinh_ai, do_hoa, gaming | lap_trinh_ai |
| budget | 10–50 triệu VND, bước 0,5 | 26 |
| max_weight | 1–2,8 kg, bước 0,05 | 1,6 |
| workload | light, medium, heavy | heavy |

Cả bốn trường bắt buộc. Prolog nhận atom cho hai danh mục, JSON dùng chuỗi. input_contract/5, purpose_map/3, workload_map/3 và input_binding/3 của P03 cung cấp miền, hồ sơ, mức hợp lệ và hệ số VND. Ngân sách chuyển thành VND nguyên. Trần kg quy về số nguyên phần trăm kg trên lưới, rồi đổi về kg để so với số CSV. Chỉ chấp nhận sai số biểu diễn tối đa 4 lần epsilon của double nhân độ lớn đầu vào khi chuẩn hóa. Phép so sánh ≤ sau đó dùng trực tiếp giá trị đã chuẩn hóa. Workload chỉ nằm trong ngữ cảnh.

## Chu kỳ suy diễn

1. load_facts/1 đọc 24 facts tĩnh. production_rule/6 cung cấp tiền đề, kết luận và nguồn. Luật có tiền đề duy nhất purpose được xét ở phiên. Các luật khác được xét cho từng laptop.
2. Working Memory là dict wm có scope, values và derived. Trong phiên, values là ngữ cảnh chuẩn hóa. Khi luật hồ sơ được chọn, fire chuyển tất cả kết luận thành dict trong một lần, kiểm các khóa RAM và SSD rồi thêm profile_selected. Từng máy nhận bản giá trị này và fact laptop riêng, bắt đầu với danh sách activation đã chạy rỗng.
3. Mỗi vòng kiểm tra tất cả luật chưa chạy trong phạm vi. purpose so với hồ sơ đã ánh xạ. le, ge và eq đọc thuộc tính máy bên trái và yêu cầu bên phải. Cờ trạng thái chờ đến khi có giá trị true. when_required chỉ cho phép skipped sau profile_selected nếu hồ sơ thiếu tiêu chí tùy chọn. Thuộc tính cần dùng bị thiếu gây lỗi.
4. Conflict Set gồm các luật có tất cả bằng chứng pass hoặc skipped. Sắp ID tăng dần, lấy một luật đầu tiên, thêm kết luận và ghi ID vào Seen. Tính lại tập xung đột từ bộ nhớ mới. Không gian activation của một lượt là cặp (scope, rule) trong lần gọi đó. Với P03, tối đa một lần kích hoạt hồ sơ phù hợp và ba lần cho mỗi máy. Hết luật khả dụng là điểm dừng.
5. Cờ eligible xuất phát từ kết luận của r06. Nếu thiếu cờ này, đọc lại các so sánh thất bại để giải thích từng lý do. Trường rule trong reasons chỉ luật chứa điều kiện bị vi phạm. Chỉ trace ghi nhận lượt kích hoạt. Nếu không thể kết luận và cũng không có so sánh thất bại, báo lỗi unresolved_activation.

## Cấu trúc kết quả

- context gồm purpose, profile, budget (VND), max_weight_kg và workload. requirements chứa điều kiện của hồ sơ. trace cấp gốc ghi luật phiên. stop có giá trị fixed_point.
- eligible và rejected chứa các hàng gồm fact gốc 13 trường, status, trace riêng và reasons. Mỗi ID xuất hiện một lần. Mảng eligible rỗng với exit 0 là kết quả hợp lệ.
- Mỗi bước trace có scope, rule, conflict, evidence, added, knowledge và sources. Các so sánh ghi actual, op, expected, field và status. Bước bỏ qua có requirement. Các cờ ghi tên và trạng thái.
- Dữ liệu nguồn sai, toán tử lạ hoặc yêu cầu sai phát sinh ngoại lệ Prolog. CLI trả đối tượng error và exit 1. Đầu vào người dùng chỉ đi qua JSON. Mỗi lần gọi công khai nạp lại CSV bằng Python của P03.

P05 có thể dùng các fact trong eligible và context.workload. P06 có thể dùng trace và reasons để trình bày kết quả. Việc ánh xạ nhu cầu hiệu năng, vai trò pin và cân nặng sau lọc còn thuộc thiết kế P05. Xem [kết quả thử](02-Inference-Validation.md).
