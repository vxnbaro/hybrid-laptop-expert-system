# P06 · Kiểm chứng giao diện

Ngày 14/12/2026, baseline 5bea9f1. Mã chạy từ repo hiện hành, môi trường D18 có Python 3.12.10, Streamlit 1.68.0 và scikit-fuzzy 0.5.0. Playwright 1.64.1 dùng Python 3.13 riêng để điều khiển Google Chrome headless 158.0.8127.108.

## Kết quả

| Phép kiểm | Bằng chứng |
|---|---|
| python -B src/validate_dataset.py | PASS · 24 dòng, 0 lỗi, exit 0 |
| python -B -m unittest discover -s tests | PASS · 43/43, 114.188 giây, exit 0, không skip |
| [AppTest](../../tests/test_application.py) | PASS · 4 bài mới, đối chiếu API thật, chuyển trạng thái, hai phiên và lỗi giả lập |
| Playwright trên Chrome | PASS sau khi sửa cách chạy kiểm thử · exit 0, không có pageerror hoặc stException ở các màn hình đã kiểm |

Giữ đủ 39 bài trước P06. Trong [test_knowledge_base.py](../../tests/test_knowledge_base.py), chỉ thay hợp đồng test_d18_workload_choices. Kiểm cả ba nhãn và mặc định, giữ ba giá trị số lịch sử từ P03, kiểm thêm các đối số thực tế gửi recommend qua AppTest. Cảnh báo missing ScriptRunContext ở tiến trình điều khiển AppTest không phải ngoại lệ trên trang.

## Ma trận AppTest qua P05

ID lược tiền tố SYN-. Cột cuối ghi thứ tự UI so với API. Mỗi phiên kiểm đủ 24 ID qua nhóm đề xuất, ngoài top và bị loại. Bài kiểm tra đọc cấu trúc ứng dụng, đối chiếu điểm, vết phiên, thứ tự và phạm vi từng bước, tập xung đột, nguồn, bằng chứng, mức thuộc, luật kích hoạt, mức cắt, trọng tâm và các lý do loại.

| Mục đích | Triệu | kg | Tải | ID đề xuất |
|---|---:|---:|---|---|
| Lập trình | 26 | 1.60 | Nặng | 011, 012, 021 |
| Lập trình | 26 | 1.60 | Nhẹ | 010, 012, 019 |
| Lập trình | 20 | 1.85 | Nhẹ | 010, 019, 009 |
| Lập trình | 20 | 1.85 | Vừa | 010, 009, 008 |
| Lập trình | 20 | 1.85 | Nặng | 011, 016, 007 |
| Chơi game | 17 | 2.15 | Nặng | 014 |
| Chơi game | 17 | 2.10 | Nặng | Không có |
| Văn phòng | 10.5 | 1.45 | Nặng | 003 |
| Thiết kế | 15.5 | 1.20 | Nặng | 008 |
| Thiết kế | 15.5 | 1.15 | Nặng | Không có |
| Văn phòng | 10 | 1.00 | Nặng | Không có |
| Văn phòng | 50 | 2.80 | Nặng | Đối chiếu trực tiếp API ở hai trần |

Mặc định 9 máy đủ điều kiện, 15 bị loại, 9 có điểm, 0 chưa có điểm. Ba đề xuất cùng 67.17391304347825, hiển thị 67.17. Tải Nhẹ cùng ngân sách và trọng lượng cho bốn máy hòa 81.428571, 021 ngoài top theo ID. Ca thiết kế kiểm ngưỡng sRGB 95% và bỏ qua yêu cầu loại GPU.

## Trạng thái hiếm và lỗi

AppTest dùng bản sao phản hồi thật, bỏ performance của một hoặc tất cả máy đạt rồi gọi integrate để tạo partial và no_valid_score. Giả lập phản hồi lỗi invalid_schema, timeout, FileNotFoundError, p04_failure và invalid_json. Kiểm không còn thẻ cũ, không lộ chuỗi detail thử nghiệm, chạy lại API thật sau lỗi. Đây là kiểm thử trình bày, không làm hỏng môi trường hay CSV.

## Chrome và giới hạn

Chỉ dùng loopback 127.0.0.1 cổng 60819 sau khi kiểm tra trống, từng lần khởi chạy tách biệt, không chạy đồng thời. Hai lần đầu hết thời gian chờ khi tiến trình kiểm thử đọc stdin và NumPy bị chặn lúc nạp. Tái lập độc lập với luồng Python. Thay cơ chế chờ bằng thư mục tạm có thời hạn, không sửa app. Lần cuối kiểm tại 1440 × 1000 và 390 × 844. Xác nhận 2 combobox, 2 slider có nhãn, mở giải thích SYN-011 bằng Enter, đổi tải, đổi mục đích, chỉnh slider bằng bàn phím, thấy 014 đạt 52.06 rồi không còn đề xuất khi giảm trần cân nặng. Tải lại trang trở về mặc định. Không phát hiện cuộn ngang toàn trang hoặc cắt điểm ở hai kích thước đã kiểm. Đã đóng Chrome, tiến trình Streamlit trả 0 và xác nhận cổng không còn lắng nghe.

Ảnh bằng chứng lưu cục bộ trong hồ sơ bàn giao. Chưa thử trên điện thoại vật lý, trình đọc màn hình hoặc với người dùng cuối. Không suy rộng kết quả hai viewport thành chứng nhận khả năng tiếp cận. Các trường hợp phản hồi lỗi được thử bằng AppTest.
