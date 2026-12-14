# P02.03 · Phân loại tri thức

Dữ kiện (factual) mô tả giá trị quan sát trong bộ mẫu. Kinh nghiệm (heuristic) là giả thuyết tư vấn cần kiểm chứng. Điều kiện rõ (crisp) có kết quả đạt hoặc trượt khi đủ dữ kiện. Khái niệm mờ (fuzzy) cho phép nhiều mức độ đáp ứng. Một nhận định có thể mang nhiều nhãn. Các mã dẫn tới [nguồn và giả định](01-Knowledge-Sources.md) và [ma trận nhu cầu](02-Domain-Knowledge.md).

| ID | Phát biểu | Phân loại | Áp dụng và vai trò | Căn cứ |
|---|---|---|---|---|
| K001 | Mỗi phiên có một mục đích chính để chọn hồ sơ yêu cầu. | Crisp | Chung · đầu vào | BR1 |
| K002 | Chấp nhận giá bằng ngân sách và loại giá cao hơn. | Crisp | Chung · bắt buộc | BR1 |
| K003 | SYN-013 có 8 GB RAM, SSD 512 GB và GPU rời. | Factual | Gaming · ca thiếu RAM | BR2, A5, dòng SYN-013 |
| K004 | SYN-014 có 16 GB RAM và giá 17 triệu VND. | Factual | Gaming · ca bằng ngân sách | BR2, A5, dòng SYN-014 |
| K005 | Học trực tuyến đồng thời soạn bài cần RAM từ 8 GB và SSD từ 256 GB theo hồ sơ A1. | Crisp | Office · bắt buộc | A1, SW1 |
| K006 | Hồ sơ lập trình chọn RAM từ 16 GB để chạy IDE và ứng dụng thử. | Crisp | Programming · bắt buộc | A2, SW2 |
| K007 | Các hồ sơ có SDK, game hoặc tệp ảnh nhiều lớp chọn SSD từ 512 GB. | Crisp | Programming, gaming, design · bắt buộc | A2–A4 |
| K008 | Hồ sơ Fortnite đặt ngưỡng RAM 16 GB. | Crisp | Gaming · bắt buộc | A3, SW3 |
| K009 | Hồ sơ Fortnite yêu cầu loại GPU rời. | Crisp | Gaming · bắt buộc | A3 |
| K010 | Hồ sơ chỉnh ảnh nhiều lớp đặt ngưỡng RAM 16 GB. | Crisp | Design · bắt buộc | A4, SW4 |
| K011 | Ảnh đầu ra sRGB dùng ngưỡng phủ màu từ 95%, tính cả 95%. | Crisp | Design · bắt buộc | A4 |
| K012 | Khi thường xuyên di chuyển, máy nhẹ hơn có lợi nếu các tiêu chí khác tương đương. | Heuristic, fuzzy | Chung · sở thích | A6, VK4 |
| K013 | Người ít có cơ hội sạc thường thích thời lượng pin dài hơn với cùng tải. | Heuristic, fuzzy | Chung · sở thích | A6, VK4 |
| K014 | Khi ưu tiên hiệu năng, hồ sơ mạnh hơn được ưu tiên nếu các mặt còn lại tương đương. | Heuristic, fuzzy | Chung · sở thích | A6, VK4 |
| K015 | Chỉ xét tối đa ba máy có đủ dữ liệu, đạt điều kiện cứng và có điểm phù hợp hợp lệ. | Crisp | Chung · đầu ra dự kiến | BR1, VK4 |

## Ba đầu vào và một đầu ra mờ

Các miền và nhãn do nhóm chọn theo A5–A6. VK4 cung cấp cơ sở cho khái niệm độ thuộc, phép kết hợp và giải mờ.

| Biến | Nguồn, miền và đơn vị | Nhãn dự kiến | Diễn giải theo sở thích |
|---|---|---|---|
| Performance | performance, 0–100 điểm mô phỏng | Weak, Medium, Strong | Mức ưu tiên cao làm hồ sơ mạnh có lợi hơn. |
| Weight | weight_kg, 0,9–3 kg | Light, Medium, Heavy | Ưu tiên mang đi làm tăng lợi thế của máy nhẹ. |
| Battery | battery_hours, 2–16 giờ | Poor, Average, Good | Nhu cầu làm việc xa ổ cắm làm tăng lợi thế của pin lâu. |
| Suitability | Kết quả dự kiến, 0–100 điểm phù hợp | Low, Medium, High | So sánh các máy đủ điều kiện trong cùng lượt tư vấn. Điểm cao hơn biểu thị phù hợp hơn. |

Mỗi sở thích có thể chọn mức thấp, vừa hoặc cao. Mức thấp giảm tầm quan trọng của tiêu chí. Ví dụ, ít quan tâm đến trọng lượng vẫn cho phép chọn cả máy nhẹ và máy nặng. Các mức sở thích là ngữ cảnh khi đánh giá ba thuộc tính của máy. Chúng không thay đổi tập máy đạt điều kiện cứng.

**Ca kiểm tra cho giai đoạn sau.** Chọn programming với 20 triệu VND và chỉ so sánh SYN-010 với SYN-016. Máy 010 nhẹ hơn, pin lâu hơn. Máy 016 mạnh hơn. Đổi từ ưu tiên di chuyển sang ưu tiên hiệu năng phải làm thay đổi lợi thế tương đối theo hướng của K012–K014. Dùng cặp này để kiểm tra độ nhạy sau khi có hàm thuộc và luật mờ.

Thang 0–100 của Suitability diễn tả mức phù hợp trong phiên tư vấn. Độ thuộc từng tập mờ nằm trong [0, 1]. Các điểm này không có ý nghĩa xác suất. Kết quả P02 chỉ gồm dữ kiện và kỳ vọng để đối chiếu.
