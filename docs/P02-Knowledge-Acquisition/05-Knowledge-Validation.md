# P02.05 · Báo cáo kiểm chứng

**READY_FOR_REVIEW · 14/12/2026 (trạng thái lúc bàn giao)** · Python 3.12.10 trên Windows. Đối tượng kiểm tra là [24 cấu hình tổng hợp](../../data/laptops.csv), [15 mục tri thức](03-Knowledge-Classification.md) và các ca đối chứng P02. P02 đã được nghiệm thu theo D13; đường dẫn được cập nhật khi tái tổ chức repository.

## Kết quả theo công việc

Tại trần 40.000.000 VND, mọi giá trong mẫu đều nằm trong ngân sách. So sánh đúng tập ID thỏa [ma trận A1–A4](02-Domain-Knowledge.md) trước khi xét sở thích. Ký hiệu 002 là SYN-002. Một máy có thể xuất hiện trong nhiều nhóm.

| Hồ sơ | ID kỳ vọng | Quan sát | Đối chiếu ID |
|---|---|---:|---|
| Office | 002–024 | 23 | PASS |
| Programming | 006–012, 014–024 | 18 | PASS |
| Gaming | 014–018, 020, 022–024 | 9 | PASS |
| Design | 008–012, 016, 018–024 | 13 | PASS |

**24/24** có đủ giá, RAM, SSD, loại GPU và sRGB để kiểm tra mọi điều kiện cứng. **24/24** có đủ ba đầu vào mờ hợp lệ và **23/24** qua ít nhất một hồ sơ ở mức trần. SYN-001 có RAM 4 GB nên trượt cả bốn hồ sơ, là mẫu đối chứng cho trường hợp có đủ thông tin nhưng thiếu cấu hình.

## Ca đối chứng ở ngân sách cụ thể

Các ID dưới đây được xác định trước khi chạy thử. [test_dataset.py](../../tests/test_dataset.py) dùng CSV trực tiếp để đối chiếu từng tập ID. Thứ tự liệt kê theo ID. Đây là tập ứng viên đầu vào của bước mờ về sau.

| Mục đích | Ngân sách VND | ID kỳ vọng | Quan sát và kiểm chứng |
|---|---:|---|---|
| Office | 9.000.000 | 002 | 1 · PASS, 001 rẻ hơn nhưng chỉ có 4 GB RAM |
| Office | 15.000.000 | 002–007 | 6 · PASS, 007 chạm trần |
| Programming | 13.500.000 | 006 | 1 · PASS, 005 đạt RAM nhưng SSD chỉ 256 GB |
| Programming | 20.000.000 | 006–012, 014–016, 019 | 10 · PASS, có thể so sánh 010 và 016 |
| Gaming | 16.999.999 | ∅ | 0 · PASS, 013 thiếu RAM và 014 vượt 1 VND |
| Gaming | 17.000.000 | 014 | 1 · PASS, 014 bằng trần, 009 có GPU tích hợp |
| Gaming | 18.500.000 | 014, 015 | 2 · PASS |
| Gaming | 20.000.000 | 014–016 | 3 · PASS |
| Design | 18.500.000 | 008–010, 019 | 4 · PASS, 008 đạt đúng 95%, 015 chỉ 94% |

**Đối chiếu thủ công.** Đã lọc riêng bằng Import-Csv trong PowerShell. Ở mức 17 triệu, hai máy GPU rời là 013 và 014. Cả hai có SSD 512 GB, RAM lần lượt 8 và 16 GB. Chỉ 014 đạt A3, giảm ngân sách 1 VND thì máy này bị loại. Trong nhóm giá đến 18,5 triệu, các máy có sRGB từ 95% là 008, 009, 010, 019. Cả bốn đều có RAM từ 16 GB và SSD từ 512 GB.

**Đánh đổi khi di chuyển.** Trong ca lập trình 20 triệu, 010 có 60 điểm hiệu năng, 1,15 kg và 13 giờ pin. 016 có 76 điểm, 1,85 kg và 7 giờ. Kiểm thử xác nhận cả hai qua lọc, 010 nhẹ hơn và pin lâu hơn, 016 mạnh hơn. Khi đổi sở thích, kiểm tra hướng thay đổi mức phù hợp theo K012–K014 ở P05. Cần giải thích tiêu chí nào làm từng máy được ưu tiên.

## Chạy lại từ thư mục gốc

```powershell
python -B src/validate_dataset.py
python -B tests/test_dataset.py
```

Lệnh thứ nhất trả `rows=24 issues=0`, exit **0**. Lệnh thứ hai trả `Ran 4 tests`, `OK`, exit **0**. Bốn bài gồm kiểm kê, đối chiếu ID trên 13 tình huống, so sánh một cặp máy và thử CLI trên 23 ca có kiểm soát. Các kỳ vọng nằm trong tệp kiểm thử trước khi gọi CLI. Tập dữ liệu gốc chỉ được đọc.

| Nhóm kiểm thử CLI | Số ca | Exit dự kiến | Exit thực tế |
|---|---:|---:|---:|
| Một hàng hợp lệ | 1 | 0 | 0 |
| ID trùng và SYN-000 | 2 | 1 | 1 |
| Thiếu nhãn hoặc nhãn REAL | 2 | 1 | 1 |
| Giá âm hoặc bằng 0 | 2 | 1 | 1 |
| Thiếu giờ pin, NaN hoặc trọng lượng quá lớn | 3 | 1 | 1 |
| GPU sai loại hoặc mã lạ | 2 | 1 | 1 |
| Điểm ngoài miền hoặc trái hồ sơ | 2 | 1 | 1 |
| RAM sai danh mục, sRGB quá lớn, tên trắng | 3 | 1 | 1 |
| Thiếu hoặc trùng cột, sai chiều dài dòng, chỉ có tiêu đề, tệp rỗng | 5 | 1 | 1 |
| Đường dẫn tệp không mở được | 1 | 2 | 2 |

Với dữ liệu sai, bài thử kiểm tra thêm thông báo chứa dòng, ID và trường liên quan khi có thể xác định bản ghi. Lỗi cấu trúc dùng tên cột hoặc số dòng. Chạy validator với đường dẫn CSV tùy chọn hoặc dấu `-` để đọc stdin.

## Kiểm tra tri thức và giới hạn

| Hạng mục | Kết quả | Bằng chứng |
|---|---|---|
| KV01 · Nguồn | PASS trong phạm vi trích dẫn | [VK1–VK5 và SW1–SW4](01-Knowledge-Sources.md) có chương/trang hoặc liên kết, ngày truy cập, phạm vi phần mềm và thông số đối chiếu. |
| KV02 · Nhất quán | PASS | 24 hàng khớp 7 cặp CPU/GPU, loại GPU và điểm mô phỏng. Đã đối chiếu khoảng giá, kg, giờ pin theo bốn họ máy với [A5](04-Data-Dictionary.md). |
| KV03 · Đầy đủ | PASS | 24 × 13 ô có giá trị. Bốn nhóm có ứng viên. Các ca ngân sách bao phủ 0, 1, 2, 3 và trên 3 máy. |
| KV04 · Trùng lặp | PASS | 24 ID, 24 tên và 24 cấu hình khác nhau khi bỏ ID, tên, giá. |
| KV05 · Liên quan | PASS | HW01–HW10 phục vụ hồ sơ hiệu năng, điều kiện cứng hoặc sở thích của bốn tác vụ. |
| KV06 · Truy vết | PASS | K001–K015 có nguồn, dòng CSV hoặc giả định. BR2 xác định nhãn dữ liệu. A1–A4 giải thích ngưỡng nhiệm vụ, A5–A6 mô tả dữ liệu và hướng ưu tiên. |
| KV07 · Đầu vào cho hệ lai | PASS về dữ liệu | Có mẫu qua/trượt từng nhóm, dữ kiện để giải thích và cặp máy để kiểm tra thay đổi sở thích. |

**Giới hạn và quyết định tiếp theo.** Chuyên gia phần cứng chưa thẩm định ngưỡng A1–A4. Mô hình một chỉ số hiệu năng, GPU rời cho gaming và sRGB 95% cho thiết kế là các giả định cần xem xét khi duyệt P02. Điểm hiệu năng áp dụng chung cho bốn nhóm, chưa mô tả khác biệt giữa tốc độ biên dịch và tốc độ dựng hình. Mọi giá và số giờ pin chỉ phục vụ demo. Trạng thái kiểm thử suy diễn, giải mờ và xếp hạng là NOT_TESTED, thuộc các phase sau.

**Bàn giao P03.** Dùng CSV và từ điển làm đầu vào cho facts và frames. Dùng ma trận, danh mục K và các ca ID để kiểm tra biểu diễn điều kiện, quan hệ và kết luận. P03 chỉ bắt đầu khi ChatGPT giao nhiệm vụ cho Codex theo phân vai hiện hành.
