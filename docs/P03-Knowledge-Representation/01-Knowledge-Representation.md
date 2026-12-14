# P03 · Biểu diễn tri thức tư vấn laptop

P03 chuyển [tri thức đã duyệt ở P02](../P02-Knowledge-Acquisition/03-Knowledge-Classification.md) thành dữ liệu có thể truy vấn. Ví dụ, sinh viên có thể hỏi máy SYN-014 có bao nhiêu RAM, luật gaming yêu cầu gì và ngưỡng đó đến từ đâu. Việc suy ra kết luận cho một phiên người dùng thuộc P04.

## Căn cứ giáo trình VKU

Đối chiếu theo số trang PDF của [Chapter 2. Knowledge Representation](<../../../Chapter 2. Knowledge Representation-4.pdf>). Các tên trường và mã luật do dự án quy định.

| Trang | Khái niệm | Áp dụng |
|---|---|---|
| 13, 17, 23 | Tri thức khai báo mô tả điều có thể xác định đúng hoặc sai. Ví dụ Prolog trang 23 dùng facts. | Factual là nhãn phân loại K003–K004 từ P02. Phát biểu “SYN-014 có 16 GB RAM” đúng trong tập giả lập. |
| 19–20, 22 | Antecedent là vế điều kiện, consequent là vế kết luận. Có thể kết hợp nhiều tiền đề. | Lưu hai danh sách dữ liệu có cấu trúc. Ví dụ r03 liên kết mục đích gaming với ba yêu cầu. |
| 27 | Mạng ngữ nghĩa biểu diễn đối tượng và quan hệ bằng nút và cung. | Dùng mã tham chiếu giữa luật, tri thức và nguồn để truy ngược căn cứ. |
| 38, 44, 46, 50 | Khung lớp, khung thể hiện, thuộc tính và giá trị trong khung Prolog. | Sáu nhóm slot chung mô tả lớp laptop. Tạo một khung thể hiện từ mỗi dữ kiện khi truy vấn. |

[Chương 3, tr. 43](<../../../Chapter 3. Methods of Inference-3.pdf>) mô tả chu kỳ suy diễn tiến. P04 sẽ đọc luật và quản lý dữ kiện phát sinh. [Chương 4, tr. 53, 55, 70–71](<../../../Chapter 4. Uncertain & Inexact Reasoning-3.pdf>) cung cấp khái niệm độ thuộc và xử lý mờ. P03 chỉ ghi miền và nhãn cho bước sau.

## Từ một dữ kiện đến một khung

Class Frame là lược đồ chung do slot_group/2 mô tả. Laptop cụ thể SYN-014 tạo ra một Instance Frame. Slot là tên thuộc tính, chẳng hạn ram_gb. Filler là giá trị tương ứng, ở đây là 16. Cùng giá trị này nằm trong bản ghi nguồn và được đọc theo tên trường khi dựng khung. Việc nhóm theo phần cứng hoặc tính di động giúp người đọc tìm thông tin mà vẫn duy trì một CSV duy nhất.

## Bảy loại quan hệ

| Quan hệ | Cách truy xuất |
|---|---|
| Laptop có nhóm phần cứng | laptop_frame/3 → group(hardware, Slots) |
| Laptop có CPU | slot(cpu, Value) |
| Laptop có GPU | slot(gpu, Value) và slot(gpu_type, Type) |
| Mục đích có yêu cầu | purpose trong tiền đề → danh sách kết luận của r01–r04 |
| Luật biểu diễn tri thức | Tham số thứ tư của production_rule/6 |
| Tri thức có căn cứ | Tham số cuối của knowledge_item/4 → [mã nguồn P02](../P02-Knowledge-Acquisition/01-Knowledge-Sources.md) |
| Biến mờ dùng thuộc tính | Tham số thứ ba của fuzzy_variable/6 khi vai trò là input |

Ví dụ đường truy vết cho yêu cầu màu là design → r04 → K011 → A4. Mốc 95% thuộc giả định demo của nhóm. Xem [giao diện truy xuất](02-Knowledge-Base.md) và [kết quả kiểm chứng](03-Knowledge-Validation.md).
