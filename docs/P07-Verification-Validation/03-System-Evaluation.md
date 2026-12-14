# P07 · Đánh giá hệ thống

Trong mẫu kiểm chứng, hai tầng xử lý có vai trò quan sát được. Tầng Prolog quyết định tư cách ứng viên theo giá, trọng lượng và yêu cầu hồ sơ. Tầng mờ dùng hiệu năng, pin và khối lượng để xếp hạng trong nhóm đạt. Cùng cặp giới hạn giá và trọng lượng cho từng hồ sơ trong bảng thử API, cả ba mức tải có cùng tập đạt theo oracle. Mức tải có thể đổi điểm và thứ tự. Vết P04 gắn kết luận với phạm vi phiên hoặc ID máy, còn P05 giải thích theo mức thuộc và luật thực sự kích hoạt.

Mẫu kiểm chứng dùng 24 cấu hình SYNTHETIC và các cấu hình số được tạo thêm để thử hàm mờ. Giá, hiệu năng và pin trong bộ dữ liệu là giả định minh họa. Mức phù hợp là kết quả mô hình mờ trên thang 100. Việc so centroid với phép tích phân riêng đo độ nhất quán số học. Nó không đo chất lượng của khuyến nghị mua hàng. Mẫu runtime là kiểm thử cục bộ, chưa đo tải lớn, đa người dùng kéo dài hoặc thiết bị thật.

## Căn cứ VKU

Các trang dưới đây là chỉ số PDF 1-based. Codex mở năm PDF gốc do Owner cung cấp ở thư mục cha, đọc nội dung các trang liệt kê và xem một ảnh render mỗi chương. Tài liệu và ảnh học tập giữ ở máy cục bộ.

| Chương và trang PDF | Nội dung đã đối chiếu | Áp dụng trong đồ án |
|---|---|---|
| 1 · Introduction to ES, 7–8, 11–12 | Thành phần Knowledge Base và Inference Engine, facts, Explanation và giới hạn khả năng khái quát. | Kho dữ kiện và luật tách khỏi suy diễn. Phần giải thích dùng lý do và vết của phiên tư vấn. |
| 2 · Knowledge Representation, 13, 17, 19–20, 38, 44, 46 | Tri thức khai báo, facts kích hoạt luật, production rules IF–THEN, frames và instance frames. | Dữ kiện laptop, các nhóm slot, luật điều kiện và kết luận, liên hệ mã tri thức và nguồn. |
| 3 · Methods of Inference, 34, 42–43, 55–57 | Working Memory và agenda trong ví dụ Rete ở trang 34, Forward Chaining theo dữ liệu, conflict set và ưu tiên luật. | Prolog tái lập tập xung đột sau mỗi lần kích hoạt, theo thứ tự ID luật, lưu trạng thái phiên và từng máy đến fixed point. Cách triển khai hiện hành dùng quét luật, trang 34 chỉ minh họa khái niệm. |
| 4 · Uncertain & Inexact Reasoning, 53–56, 59–60, 67, 70–75 | Tập mờ, hàm thuộc, giao MIN và hợp MAX, biến ngôn ngữ, luật mờ, mờ hóa, phối hợp kết quả và giải mờ trọng tâm. | Mốc, hình thang, 81 luật, ba ngữ cảnh tải, lưới 0,1 và quy tắc hòa theo ID do nhóm chọn cho tập dữ liệu demo. |
| 5 · ES Development, 7, 16 | Rapid Prototype là một mức phát triển. Verification và Validation được nhắc trong mô hình Waterfall. | P07 dùng kiểm thử, oracle và hồ sơ giới hạn để kiểm chứng bản demo. Chưa thẩm định đầu ra với chuyên gia phần cứng hoặc người dùng thật. |

## Giới hạn của hai sửa lỗi

- `Decimal(str(float(x))) == Decimal(x)` là hợp đồng round-trip theo biểu diễn thập phân ngắn của Python. Một giá trị thập phân có thể là số xấp xỉ trong nhị phân nhưng vẫn giữ đúng biểu diễn thập phân khi đi qua snapshot. Các chữ số làm thay đổi giá trị mà float không giữ được bị từ chối ngay khi kiểm CSV. Số 0 cuối tương đương được chấp nhận. Giá VND được kiểm dạng số nguyên và giới hạn trước khi nạp. Quy tắc chuẩn hóa nhiễu slider hiện hành vẫn áp dụng cho đầu vào giao diện.
- Adapter kiểm toán tử và giá trị đã khai báo trong snapshot để đối chiếu kết quả, toàn bộ lý do, kiểu dữ liệu và vết kết luận. Ngưỡng hồ sơ đến từ phản hồi P04. Kiểm dữ kiện hiệu năng dùng bảng cặp CPU/GPU đã tồn tại. Các phép kiểm này xác nhận tính nhất quán nội tại. Chúng không chứng thực nguồn dữ liệu hoặc chữ ký của snapshot.
- Chrome thật và cài mới dependency trong venv Windows đã có bằng chứng bổ sung sau D33; xem [kết quả kiểm thử](02-Test-Results.md). Chưa kiểm trên điện thoại vật lý, trình đọc màn hình, hệ điều hành khác hoặc môi trường tải lớn.
- Bản sửa giao diện giữ biểu diễn round-trip của trọng lượng ở card và vết suy diễn. Điểm mờ/mức thuộc vẫn được làm tròn khi trình bày và có ghi chú. Không thay đổi độ chính xác của bộ lọc hay giá trị dùng để xếp hạng.

- Review tái lập trên eb5970e sửa lỗi ghi nhận của script PM (không phải sản phẩm), chạy đủ các kiểm tra Chrome trong một lượt; số liệu chỉ tính khi assertion đã đạt. Ca giá ±1 VND và CSV bị thiếu mở rộng mẫu kiểm chứng tính nhất quán hiển thị và khả năng phục hồi, không mở rộng nghiệp vụ hoặc phương pháp học thuật. Script, log và ảnh là bằng chứng local theo quy tắc repo, không có trong checkout GitHub; chạy Chrome cần công cụ kiểm thử riêng ngoài runtime requirements. B07 đã được đóng bằng bằng chứng cài sạch trước đó.
