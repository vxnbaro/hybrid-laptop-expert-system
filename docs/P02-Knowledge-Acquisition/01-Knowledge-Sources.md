# P02.01 · Nguồn tri thức

Phạm vi do chủ đồ án giao trực tiếp trong TASK-P02 ngày 14/12/2026. Bộ dữ liệu chính gồm 24 cấu hình hư cấu. Để kiểm tra một ngưỡng, tìm mã K trong [danh mục tri thức](03-Knowledge-Classification.md), rồi tra mã nguồn hoặc giả định ở đây.

## Giáo trình VKU

Đã đối chiếu số trang PDF với nội dung slide ngày 14/12/2026. Các tài liệu nằm ở thư mục cha của repo.

| Mã | Tài liệu và trang | Cách dùng |
|---|---|---|
| VK1 | [Chapter 1. Introduction to ES](<../../../Chapter 1. Introduction to ES-1.pdf>), tr. 9, 22 | Khoanh miền tri thức tư vấn laptop và nhận diện dữ kiện dùng trong luật. |
| VK2 | [Chapter 2. Knowledge Representation](<../../../Chapter 2. Knowledge Representation-4.pdf>), tr. 20, 44 | Phân biệt tiền đề, kết luận và thuộc tính chung của khung đối tượng. |
| VK3 | [Chapter 3. Methods of Inference](<../../../Chapter 3. Methods of Inference-3.pdf>), tr. 43 | Suy diễn tiến bắt đầu từ dữ kiện đã biết, có thể sinh dữ kiện mới và dừng khi hết luật có thể kích hoạt. |
| VK4 | [Chapter 4. Uncertain & Inexact Reasoning](<../../../Chapter 4. Uncertain & Inexact Reasoning-3.pdf>), tr. 53, 55, 70–71, 75 | Độ thuộc trong [0, 1], luật mờ, kết hợp kết quả và giải mờ bằng trọng tâm. |
| VK5 | [Chapter 5. ES Development](<../../../Chapter 5. ES Development-1.pdf>), tr. 7 | Chọn Rapid Prototype để trình diễn ý tưởng với các tình huống có thể kiểm tra. |

## Yêu cầu kỹ thuật do nhà cung cấp công bố

Ngày truy cập cả bốn trang là **14/12/2026**. Bảng trích các thông số liên quan tới phạm vi demo trên Windows. Với trang cập nhật liên tục, ngày truy cập định danh bản tham chiếu khi nhà phát hành bỏ trống số phiên bản.

| Mã | Nguồn và phiên bản | Tối thiểu công bố | Khuyến nghị và giới hạn áp dụng |
|---|---|---|---|
| SW1 | [LibreOffice cho Windows](https://www.libreoffice.org/system-requirements/), trang chung, không ghi số bản | RAM 256 MB, dung lượng trống cần tới 1,5 GB | Hãng đề xuất RAM 512 MB cho bộ ứng dụng. Trình duyệt và cuộc gọi đồng thời thuộc kịch bản của nhóm. |
| SW2 | [Microsoft Visual Studio 2022](https://learn.microsoft.com/en-us/visualstudio/releases/2022/system-requirements), mục Hardware | RAM 4 GB | Microsoft đề xuất RAM 16 GB cho dự án chuyên nghiệp điển hình và dùng SSD. Dung lượng trống phụ thuộc thành phần cài đặt. |
| SW3 | [Epic Games, Fortnite Battle Royale trên PC](https://www.epicgames.com/help/c-34254770/c-37371353/a16548002?lang=en-US), trang hỗ trợ trực tuyến, không ghi số build | RAM 8 GB. Có Intel HD 4000 trong danh sách đồ họa tối thiểu. | Khuyến nghị RAM 16 GB trở lên, VRAM 2 GB và SSD NVMe. Nguồn mô tả GPU cụ thể hoặc tương đương. Nhãn GPU rời chỉ là tiêu chí mô phỏng của nhóm. |
| SW4 | [Adobe Photoshop desktop 27.x](https://helpx.adobe.com/photoshop/desktop/get-started/technical-requirements-installation/adobe-photoshop-on-desktop-technical-requirements.html), Windows x64 | RAM 8 GB, bộ nhớ GPU 1,5 GB, dung lượng trống 10 GB | Hãng khuyến nghị RAM từ 16 GB, dung lượng trống 100 GB. Mốc sRGB của demo do nhóm đặt. |

Các thông số trên hỗ trợ lựa chọn tình huống. Việc xác nhận một máy chạy được phần mềm còn cần phiên bản hệ điều hành, tập lệnh CPU, API đồ họa, VRAM và dung lượng trống thực tế. Dữ liệu demo chỉ mô hình hóa các trường trong từ điển.

## Quyết định và giả định có thể truy vết

| Mã | Căn cứ | Phạm vi |
|---|---|---|
| BR1 | Chủ đồ án, TASK-P02, mục Demo scope | Một mục đích chính, giá tối đa theo VND, lọc trước, ba sở thích mờ và tối đa ba gợi ý có giải thích. |
| BR2 | Chủ đồ án, TASK-P02, mục Assignment và Synthetic dataset requirements | Dùng cấu hình hư cấu, gắn nhãn SYNTHETIC, lưu riêng với dữ kiện MVP. |
| A1–A4 | Nhóm thiết kế, [ma trận bốn tình huống](02-Domain-Knowledge.md) | Ngưỡng lọc phục vụ demo. Nguồn SW1–SW4 cung cấp mốc tham khảo cho RAM và loại tác vụ. |
| A5 | Nhóm thiết kế, [quy ước tạo dữ liệu](04-Laptop-Dataset/Data-Dictionary.md) | Toàn bộ tên, miền giá trị, cặp CPU/GPU, điểm, cân nặng, thời lượng và giá được gán thủ công để tạo ca đối chứng. |
| A6 | Nhóm thiết kế, [sở thích tương đối](03-Knowledge-Classification.md) | Giả thuyết về hướng ưu tiên khi chỉ thay đổi một tiêu chí. Cần kiểm tra khi triển khai logic mờ. |

Dữ liệu tổng hợp có thể kiểm tra về tính nhất quán. Các ngưỡng và ưu tiên đang ở mức giả định học thuật, chưa qua đánh giá của chuyên gia phần cứng.
