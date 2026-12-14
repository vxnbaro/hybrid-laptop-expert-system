# P02.02 · Nhu cầu và yêu cầu cấu hình

Người dùng chọn một mục đích và nhập ngân sách dương theo VND. Máy được xét khi giá nhỏ hơn hoặc bằng ngân sách **và** đạt mọi điều kiện trong hàng tương ứng. Một máy có thể phục vụ nhiều mục đích. Mọi ngưỡng trong cột điều kiện là quy ước của demo. [Nguồn và mức tối thiểu của hãng](01-Knowledge-Sources.md)

## Ma trận đối chiếu

| Mã và mục đích | Công việc đại diện | Điều kiện bắt buộc của demo ngoài giá | Ưu tiên gợi ý nếu người dùng quan tâm | Cơ sở lựa chọn |
|---|---|---|---|---|
| A1 · office | Dùng Writer để ghi chép khi học trực tuyến và tra tài liệu trên trình duyệt | RAM ≥ 8 GB và SSD ≥ 256 GB | Nhẹ, pin lâu khi mang đến lớp | SW1 chỉ mô tả LibreOffice. Nhóm dành thêm RAM cho cuộc gọi và trình duyệt, chọn ổ nhỏ nhất trong mẫu cho tài liệu. |
| A2 · programming | Biên dịch dự án C# trong Visual Studio 2022, chạy thử ứng dụng và mở tài liệu | RAM ≥ 16 GB và SSD ≥ 512 GB | Hiệu năng khi biên dịch, pin khi học ngoài lớp | Chọn mức RAM khuyến nghị SW2 làm ngưỡng demo. 512 GB là giả định dành chỗ cho SDK, mã nguồn và nhiều bản dựng. |
| A3 · gaming | Chơi Fortnite trên PC ở 1080p, thiết lập trung bình | RAM ≥ 16 GB, SSD ≥ 512 GB và GPU rời | Hiệu năng khi chơi, trọng lượng khi mang đi | Theo mốc RAM khuyến nghị SW3. Nhóm đặt thêm dung lượng cho trò chơi và cập nhật, dùng GPU rời làm điều kiện đơn giản để minh họa lọc. |
| A4 · design | Chỉnh ảnh nhiều lớp trong Photoshop 27.x, xuất ảnh sRGB cho web | RAM ≥ 16 GB, SSD ≥ 512 GB và độ phủ sRGB ≥ 95% | Hiệu năng khi xử lý ảnh, trọng lượng khi gặp khách hàng | Dùng mức RAM khuyến nghị SW4. Nhóm chọn ổ lớn cho ảnh nguồn và tệp tạm, đặt mốc phủ màu cho đầu ra web. |

Mức SSD trong ma trận là **tổng dung lượng lắp đặt**. Độ phủ sRGB mô tả phạm vi màu, độ chính xác màu còn phụ thuộc hiệu chuẩn. Các hồ sơ giả lập chỉ dùng để sàng lọc. Tốc độ khung hình và tính tương thích phần mềm thực tế nằm ngoài phép kiểm tra này.

## Thuộc tính và cách dùng

| Mã | Thuộc tính | Vai trò trong tư vấn |
|---|---|---|
| HW01 | CPU | Mã bộ xử lý hư cấu tham gia xác định hồ sơ hiệu năng A5. |
| HW02 | GPU | Mã đồ họa và loại tích hợp hoặc rời. A3 kiểm tra loại. |
| HW03 | RAM | GB lắp đặt cho các ứng dụng chạy đồng thời. |
| HW04 | SSD | GB danh định để lưu hệ điều hành, ứng dụng và tệp công việc. |
| HW05 | Màn hình | Cả bộ mẫu giả định cùng độ phân giải 1920 × 1080. Chỉ so sánh độ phủ màu. |
| HW06 | sRGB | Phần trăm không gian màu sRGB mà màn hình bao phủ. Kiểm tra ở A4. |
| HW07 | Trọng lượng | kg của thân máy, bỏ qua bộ sạc. Sở thích di chuyển. |
| HW08 | Pin | Giờ sử dụng mô phỏng trong cùng kịch bản nhẹ theo A5. |
| HW09 | Hiệu năng | Chỉ số thứ tự 0–100 từ bảng hồ sơ A5. Người dùng có thể ưu tiên máy mạnh. |
| HW10 | Giá | Giá nguyên VND mô phỏng. So sánh trực tiếp với ngân sách kể cả tại điểm bằng nhau. |

## Dữ kiện cần giữ cho lời giải thích

Ví dụ với A3 và 17 triệu VND, SYN-013 giá 16 triệu, có SSD 512 GB và GPU rời nhưng RAM chỉ 8 GB. Lý do loại có thể kiểm tra được là thiếu 8 GB RAM so với ngưỡng demo. SYN-014 giá đúng 17 triệu và đủ 16 GB RAM. Kết quả kỳ vọng là một ứng viên trước đánh giá mờ.

Khi thiếu giá hoặc một thuộc tính bắt buộc, ghi rõ trường còn thiếu và tạm dừng xét máy đó. Nếu chỉ thiếu một đầu vào mờ, giữ lại kết quả kiểm tra cấu hình và báo thiếu dữ liệu để tính điểm. Phân biệt cả hai tình huống này với trường hợp tất cả máy đều vi phạm điều kiện đã biết.
