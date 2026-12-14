# P07 · Ma trận truy vết kiểm thử

Mốc đối chiếu là `09464cbebab84730401bec5c129ccd00597126a1`. Phạm vi là Rapid Prototype dùng 24 cấu hình SYNTHETIC. Bốn đầu vào, luật P03, thuật toán P04–P05 và giao diện đã duyệt là cơ sở đối chiếu. Các mẫu sửa dữ liệu dùng fixture riêng hoặc bản Git archive.

| Ca | Yêu cầu | Oracle và ca thử | Bằng chứng |
|---|---|---|---|
| P07-T01 | Trọng lượng và pin giữ giá trị thập phân qua ranh giới CSV. Giá VND là số nguyên. | So bằng `Decimal`. Thử hai phía quanh 1,15 kg, chuỗi có số 0 cuối, pin quanh 13 giờ, giá ±1 VND và 4.400 số 0 đầu. | `test_catalog_precision`, `test_precision_fails_closed_through_prolog` và Git archive API |
| P07-T02 | Snapshot chứa đúng trạng thái và lý do trước khi chấm điểm. | RAM 4 < 16 phải thất bại, RAM 32 ≥ 16 phải đạt. Thử lý do thiếu hoặc lặp, `bool`/chuỗi sai kiểu, đánh dấu sai điều kiện bỏ qua và yêu cầu lệch với trace hồ sơ. | `test_semantic_inconsistencies_stop_before_fuzzy` kiểm cả việc `evaluate` chưa chạy |
| P07-T03 | Dữ kiện hiệu năng nhất quán với cặp CPU/GPU giả lập. | Cặp SimC2/SimI2 có điểm 25 theo [P02](../P02-Knowledge-Acquisition/02-Domain-Knowledge.md). Giá trị sửa thành 100 phải chuyển SYN-002 vào `unscored` với `invalid_performance`. | `test_inconsistent_performance_is_unscored` |
| P07-T04 | Luật cứng, dữ kiện, trạng thái, Working Memory và vết thực thi nhất quán. | Đọc CSV bằng `Decimal`, suy tập điều kiện và thứ tự xung đột từ bảng [P03](../P03-Knowledge-Representation/02-Knowledge-Base.md) và [P04](../P04-Inference-Engine/01-Inference-Engine.md). So toàn bộ facts, ma trận đạt/loại, tập lý do, chứng cứ bước, kết luận thêm, phạm vi, nguồn và điểm dừng. | Oracle Codex, 56 phiên Prolog và 13 phiên API |
| P07-T05 | Mức thuộc, luật mờ, hợp MAX, centroid và xếp hạng theo điểm gốc. | Dựng riêng hàm đoạn thẳng và bảng [P05](../P05-Fuzzy-Logic/01-Fuzzy-Design.md), tích phân hình học trên lưới và so thêm xấp xỉ điểm giữa. Thử 81 luật, toàn bộ catalog theo tải, điểm ngẫu nhiên, ngoài miền và điểm chỉ hòa sau hiển thị. | Oracle Codex, seed 70827 |
| P07-T06 | Bản sao sạch chạy được trên môi trường D18 và báo lỗi theo hợp đồng. | Áp đúng diff sản phẩm lên Git archive tại đường dẫn Unicode, so nội dung với working tree sau khi chuẩn hóa xuống dòng. Chạy checklist README, kiểm phụ thuộc và khác CWD. Thử dữ liệu thiếu/sai, tệp UTF-8 lỗi, executable SWI thiếu và timeout. | Log validator, SWI, unittest và kiểm môi trường |
| P07-T07 | Bốn input native và giải thích bám kết quả mới trong hai phiên Chrome độc lập. | Oracle CSV/P03 và fuzzy P05 cho design 15 → 15,5 triệu ở 1,15 → 1,20 kg, đổi purpose/workload, so top và giải thích, refresh và giao diện sáng/tối. | Script Chrome Codex. Trạng thái và vị trí chặn ở báo cáo kết quả. |
| P07-T08 | Thiết kế có căn cứ trong 5 chương VKU. | Mở trực tiếp PDF gốc, chỉ số trang bắt đầu từ 1. So thuật ngữ và phương pháp với triển khai thực tế. | [Đối chiếu giáo trình](03-System-Evaluation.md) |

Bộ ca bổ sung ở [tests/test_system.py](../../tests/test_system.py). Lệnh kiểm tra ở [README](../../README.md). [Báo cáo kết quả](02-Test-Results.md) ghi chi tiết cỡ mẫu, lệnh, kết quả thực tế và giới hạn.
