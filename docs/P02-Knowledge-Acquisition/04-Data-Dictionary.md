# Từ điển dữ liệu · 24 laptop giả lập

[laptops.csv](../../data/laptops.csv) dùng UTF-8, dấu phẩy phân cột, dấu chấm thập phân và một hàng tiêu đề. Mỗi dòng là một cấu hình độc lập. Tất cả 13 trường đều bắt buộc. Giá, thời lượng, độ phủ màu và hiệu năng đều do nhóm mô phỏng theo [BR2 và A5](01-Knowledge-Sources.md).

## Quy ước kiểm tra

| Trường | Kiểu và đơn vị | Miền hợp lệ | Ý nghĩa |
|---|---|---|---|
| laptop_id | Chuỗi | SYN-001 đến SYN-999, duy nhất | Khóa ổn định kể cả khi sắp xếp lại CSV |
| model | Chuỗi in được | Tên hư cấu, khác rỗng | Tên hiển thị, kiểm tra thủ công theo bốn họ mẫu dưới đây |
| data_origin | Nhãn | SYNTHETIC | Phân biệt với dữ liệu hàng hóa |
| price_vnd | Số nguyên VND | 5.000.000–40.000.000 | Giá tham chiếu mô phỏng, ghi liền chữ số |
| cpu | Mã | SimC2, SimC4, SimC6, SimC8 | Nhóm xử lý giả lập |
| gpu | Mã | SimI2, SimI4, SimI6, SimI8, SimD4, SimD6, SimD8 | Nhóm đồ họa giả lập |
| gpu_type | Nhãn | integrated, dedicated | Tích hợp hoặc rời, khớp với mã GPU |
| ram_gb | Số nguyên GB | 4, 8, 16, 32 | RAM đã lắp |
| ssd_gb | Số nguyên GB | 256, 512, 1024, 2048 | Dung lượng SSD danh định |
| srgb_pct | Số nguyên % | 50–100 | Phần trăm phủ sRGB |
| weight_kg | Số thập phân kg | 0,9–3 | Khối lượng thân máy |
| battery_hours | Số thập phân giờ | 2–16 | Pin mô phỏng cho công việc nhẹ |
| performance | Số nguyên điểm | 0–100, khớp hồ sơ bên dưới | Chỉ số hiệu năng tổng quát giả lập |

Các khoảng gồm cả hai đầu. Thiếu cột, trùng tên cột, cột lạ, ô trống, ký hiệu thay thế, số âm, NaN, vô cực hoặc khoảng trắng đầu/cuối đều cần sửa tại nguồn. Giữ mã lỗi cùng trường và dòng dữ liệu khi kiểm tra. Không tự điền giá trị 0. Một hàng lỗi làm cả lượt kiểm tra CSV trả về mã 1.

## Cách dựng và rà soát từng dòng

1. Tạo thủ công bốn họ, mỗi họ sáu cấu hình. Đặt ID tăng dần. Chọn các mức giá đủ để có tình huống vừa chạm và vượt ngân sách.
2. Chọn một cặp CPU/GPU trong bảng A5. Hậu tố mã là ký hiệu nội bộ. Nhóm SimI ứng với integrated và SimD ứng với dedicated. Gán trực tiếp điểm của hồ sơ. 0 và 100 là hai đầu thang từ thấp đến cao. Chênh lệch điểm chỉ biểu thị thứ tự tương đối, không quy đổi ra tốc độ thực tế.
3. Chọn RAM, SSD và màn hình để có máy sát ngưỡng từng công việc. So sánh 005 với 006 về SSD, 013 với 014 về RAM, 015 với 008 về sRGB. Các cặp này minh họa ngưỡng khi kiểm tra riêng từng điều kiện.
4. Gán khối lượng và thời lượng theo dạng thân máy. Mọi giá trị pin cùng giả định đọc tài liệu và duyệt web qua Wi-Fi, độ sáng 50%. Thời lượng chơi game là tình huống khác. Giá và số giờ là lựa chọn của người dựng mẫu.
5. Đối chiếu từng dòng với các bảng dưới đây và kiểm tra các ca biên trong [báo cáo](05-Knowledge-Validation.md). CSV là bản gốc của 24 mẫu cố định. Quy trình thủ công cho phép kiểm tra lại từng lựa chọn.

| ID rút gọn | Họ máy và chủ đích | Giá (triệu VND) | Khối lượng (kg) | Pin (giờ) |
|---|---|---|---|---|
| 001–006 | MocLam A1–A6, máy cơ bản và các ngưỡng RAM/SSD | 7,5–13,5 | 1,38–1,62 | 6–9,5 |
| 007–012 | GioMay B1–B6, máy gọn, pin lâu | 15–21 | 1,15–1,48 | 9–14 |
| 013–018 | SongDo C1–C6, GPU rời với RAM và màn hình khác nhau | 16–24,5 | 1,85–2,30 | 5–7 |
| 019–024 | TrucAnh D1–D6, màn hình phủ màu rộng, cấu hình đa dạng | 17,5–35 | 1,36–2,48 | 6–12 |

### A5 · Hồ sơ hiệu năng

| CPU | GPU | Loại | Điểm | Số mẫu |
|---|---|---|---:|---:|
| SimC2 | SimI2 | integrated | 25 | 2 |
| SimC4 | SimI4 | integrated | 45 | 5 |
| SimC6 | SimI6 | integrated | 60 | 4 |
| SimC8 | SimI8 | integrated | 70 | 3 |
| SimC6 | SimD4 | dedicated | 76 | 5 |
| SimC8 | SimD6 | dedicated | 86 | 3 |
| SimC8 | SimD8 | dedicated | 96 | 2 |

Thang này đơn giản hóa nhiều loại tác vụ thành một trật tự giả định. Máy cùng cặp CPU/GPU nhận cùng điểm kể cả khi khác RAM hoặc SSD. Bước lọc dùng RAM và SSD độc lập. Chỉ số này không đại diện cho benchmark thương mại.
