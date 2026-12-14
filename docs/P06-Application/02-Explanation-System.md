# P06 · Hệ thống giải thích

## Cơ sở học thuật

Đối chiếu các trang PDF VKU do Owner cung cấp. Chapter 1 trang 11 liệt kê khả năng giải thích. Chapter 2 trang 18 liên hệ biểu diễn IF–THEN với việc giải thích tiền đề và kết luận. Chapter 5 trang 7 phân biệt Rapid Prototype với các giai đoạn kiểm chứng, thử nghiệm và bảo trì. Trang 16 nói về verification và validation trong mô hình thác nước. Nhóm dùng prototype để trình diễn và kiểm thử phần mềm. Các bài kiểm thử không thay thế thẩm định của chuyên gia phần cứng.

## Từ kết quả đến bằng chứng

- **Hồ sơ** lấy context.profile, requirements và trace phiên. Mỗi bước hiển thị mã luật, phạm vi, tập xung đột, bằng chứng, kết luận added, nguồn sources và mã tri thức knowledge.
- **Máy được chọn** lấy fact và trace từ eligible theo laptop_id. Bước pass cho biết điều kiện đạt. Bước skipped cho biết hồ sơ không yêu cầu thuộc tính đó. Đối chiếu giá trị thực với ngưỡng bằng ≤, ≥ hoặc = theo op.
- **Điểm** lấy trực tiếp memberships, active, cuts và score trong từng phần tử recommendations. Tên nhãn tiếng Anh theo P03. Máy có điểm bằng nhau xếp theo ID tăng, kể cả tại ranh giới vị trí thứ ba. Giá chỉ tham gia lọc. Giao diện không tự tính lại điểm hay xếp hạng.
- **Máy khác** lấy các phần tử scored ngoài danh sách đề xuất, unscored kèm mã lỗi đã chuyển sang tiếng Việt và rejected kèm toàn bộ reasons. Mã luật ở lý do loại chỉ nơi kiểm tra thất bại, không phải lần kích hoạt.

## Ví dụ từ API thật

Chơi game, 17 triệu, tối đa 2.15 kg, Nặng. r03 đặt RAM tối thiểu 16 GB, SSD tối thiểu 512 GB, GPU rời. SYN-014 đạt r05 tại đúng giá 17.000.000 VNĐ, r07 tại đúng 2.15 kg, sau đó r06 xác nhận đủ điều kiện. Tập xung đột lần lượt [r05,r07], [r07], [r06]. Điều kiện sRGB được bỏ qua. SYN-013 không đạt r06 vì RAM 8 GB dưới 16 GB.

| Biến | Mức thuộc theo thứ tự nhãn P05 |
|---|---|
| Hiệu năng | weak 0, medium 0.4, strong 1 |
| Trọng lượng | light 0, medium 0.833333, heavy 1 |
| Pin | poor 1, average 0.5, good 0 |

Có 8 luật mờ kích hoạt. Ví dụ heavy-220 dùng strong, heavy, poor và kết luận medium với mức MIN bằng 1. heavy-211 dùng strong, medium, average và kết luận high với MIN bằng 0.5. MAX theo low, medium, high lần lượt 0.4, 1, 0.5. Trọng tâm bằng 52.05632502308398, thẻ hiển thị 52.06/100. Đây là điểm phù hợp cho ngữ cảnh, không phải xác suất. Xem [thiết kế P05](../P05-Fuzzy-Logic/01-Fuzzy-Design.md) để tái lập các hàm thuộc.
