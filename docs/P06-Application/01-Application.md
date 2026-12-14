# P06 · Ứng dụng tư vấn laptop

## Khởi chạy

Chạy theo [README](../../README.md) ở gốc repo với Python có Streamlit, NumPy, SciPy, scikit-fuzzy và SWI-Prolog có thể gọi qua swipl. P03 cũng cần gọi được lệnh python. Dùng cổng loopback còn trống được phép sử dụng. Khi mở giao diện trên màn hình nhỏ, mở thanh bên để điều chỉnh nhu cầu.

| Đầu vào | Lựa chọn hoặc khoảng | Mặc định |
|---|---|---|
| Mục đích chính | Văn phòng / Học tập, Lập trình / Trí tuệ nhân tạo (AI), Thiết kế đồ họa / Dựng phim, Chơi game (Gaming) | Lập trình / Trí tuệ nhân tạo (AI) |
| Ngân sách tối đa (triệu VNĐ) | 10–50, bước 0.5 | 26 |
| Trọng lượng tối đa (kg) | 1–2.8, bước 0.05 | 1.6 |
| Cường độ tác vụ | Nhẹ, Vừa, Nặng | Nặng |

## Luồng chạy

```text
app.py → recommend(purpose, budget, max_weight, workload)
       → P04 dùng 24 fact P03, suy diễn điều kiện bắt buộc
       → P05 chấm ứng viên, trả danh sách và bằng chứng
       → app.py nối dữ kiện theo laptop_id, trình bày đúng thứ tự API
```

Bốn mã mục đích theo thứ tự bảng là van_phong, lap_trinh_ai, do_hoa, gaming. Nhẹ, Vừa, Nặng chuyển thành light, medium, heavy. Ba số 3, 5.5, 8 thuộc MVP lịch sử. Không có nhánh quay lại 12 fact cũ. App gọi API một lần mỗi lần chạy, thay vùng kết quả khi đổi đầu vào. Không cache, không lưu kết quả trong trạng thái chung. Các mục chi tiết có sẵn trong giao diện, thao tác mở không yêu cầu chạy lại engine.

## Demo ngắn

1. Mở mặc định. Có 9 máy đủ điều kiện. Đối chiếu ba thẻ đầu với nhóm ngoài top và quy tắc hòa điểm.
2. Chọn chơi game, 17 triệu, 2.15 kg, Nặng. Mở hồ sơ, giải thích SYN-014 và lý do loại SYN-013. Hạ giới hạn xuống 2.10 kg để minh họa khi không có máy.
3. Chọn lập trình, 20 triệu, 1.85 kg. Đổi Nhẹ sang Nặng, so sánh SYN-010 với SYN-016 kể cả trong danh sách ngoài ba vị trí đầu.

## Trạng thái

| API | Giao diện |
|---|---|
| ok | Tối đa ba máy có điểm, thông số và giải thích |
| no_eligible | Không có máy qua lọc, gợi ý xem lý do và cân nhắc nới giới hạn |
| no_valid_score | Có máy đạt nhưng chưa thể xếp hạng, nêu lý do từng máy |
| partial | Cảnh báo, giữ đề xuất có điểm và tách máy chưa có điểm |
| error | Chỉ thông báo an toàn bằng tiếng Việt, không hiển thị detail hay kết quả trước |

Dữ liệu SYNTHETIC phục vụ học tập. Thông số pin, giá và hiệu năng đều là giả lập. Hệ thống không xác nhận giá thị trường hoặc dự đoán thời lượng pin thực.
