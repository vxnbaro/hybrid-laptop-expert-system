# P03 · Kiểm chứng và bàn giao

Ngày 14/12/2026, Windows, Python 3.12.10 và SWI-Prolog 10.1.13. Mốc đối chiếu main e7e14a7287611803d23eeba583cdab15daeacd3d. Kỳ vọng lấy từ CSV và ma trận A1–A4 của P02 trước khi đối chiếu đầu ra Prolog.

## Chạy lại tại thư mục gốc

```powershell
python -B src/validate_dataset.py
python -B -m unittest discover -s tests -v
swipl -q -s src/knowledge_base.pl -g "load_facts(F),length(F,N),writeln(N)" -t halt
swipl -q -s legacy/mvp/knowledge_base.pl -g "use_module(src/knowledge_base),load_facts(F),length(F,24),findall(I,laptop(I,_,_,_,_,_,_,_,_),L),length(L,12),production_rule(r04,A,B,_,_,_),writeln(A-B)" -t halt
```

Trước R01, bốn lệnh trả 0 với 24 dòng hợp lệ, 11/11 bài đạt, 24 facts và hai tập 24/12 cùng tồn tại.

## R01 · Kiểm tra D16 ngày 14/12/2026

Validator trả 24 dòng và 0 lỗi. Unittest đạt 13/13 (4 P02, 9 P03), gồm 11 bài cũ với kỳ vọng cập nhật theo D16 và 2 bài mới. Cả hai lệnh Python và `git diff --check` trả 0.

- test_d16_contract_against_mvp đọc AST của app.py, đối chiếu nhãn, mã, thứ tự, mặc định, ba thanh trượt, hệ số tiền tệ và ánh xạ của bốn đầu vào.
- test_rules kiểm r07 dùng phép ≤, nguồn d16 và weight_ok bắt buộc trong r06. test_trace_and_sources đối chiếu 15 K. test_fuzzy kiểm workload là ngữ cảnh hiệu năng.
- test_d16_csv_oracles đọc CSV độc lập, so trọng lượng bằng Decimal và so cả tập ID. Các ca này dành cho đối chiếu khi có bộ suy diễn.

| Hồ sơ | Triệu VND | Trần kg | Kỳ vọng và thực tế |
|---|---:|---:|---|
| programming | 26 | 1,60 | 16 trước lọc kg, còn 9 máy SYN-006 đến SYN-012, SYN-019, SYN-021 |
| gaming | 17 | 2,15 | Chỉ SYN-014, bằng cả hai trần |
| gaming | 17 | 2,10 | 0 máy, SYN-014 vượt 0,05 kg |

Các ca hồi quy P02 bên dưới dùng quy ước gốc của P02, trước khi áp trần trọng lượng D16.

## R02 · Thay đổi workload theo D18

Sau nghiệm thu R01, Owner yêu cầu ba lựa chọn Nhẹ/Vừa/Nặng, mặc định Nặng. Ánh xạ đại diện cho Fuzzy MVP là 3.0/5.5/8.0. Test contract đã cập nhật cho hai thanh trượt còn lại và workload dạng lựa chọn; test_d18_workload_choices đối chiếu AST của app.py với workload_map/3. Validator 24 dòng, 0 lỗi; unittest 14/14 (11.011s), exit 0; git diff --check exit 0. Kiểm tra mô phỏng lời gọi Fuzzy với cả ba lựa chọn khớp giá trị dự kiến. Runtime Streamlit và Fuzzy thật chưa kiểm thử. Bằng chứng R01 phía trên vẫn là kết quả lịch sử trước D18.

Kiểm nghiệm runtime bổ sung: sử dụng môi trường ảo có sẵn (Python 3.12.10, Streamlit 1.68.0, scikit-fuzzy 0.5.0, SciPy 1.18.1) để chạy app.py hiện tại tại 127.0.0.1:8502. Chrome thật qua Playwright xác nhận chính xác ba lựa chọn, mặc định Nặng, hai combobox và hai thanh trượt. Tại ngân sách 26 triệu và trần 1,6 kg, điểm Fuzzy hiển thị lần lượt 45.0, 60.15 và 81.11 cho Nhẹ, Vừa và Nặng, khớp evaluate_fuzzy thật; 3/3 PASS, exit 0. Khu vực lý do loại trừ hiển thị; không thấy stException hoặc pageerror. Không kiểm thử toàn bộ tổ hợp đầu vào. Phiên thử đã đóng, không cài thêm dependency; Python mặc định vẫn thiếu thư viện. Đây là kiểm nghiệm ứng dụng MVP, không phải tích hợp P04/P05.

## Bằng chứng đối chiếu

| Ca | Kỳ vọng | Quan sát | Kết quả |
|---|---|---|---|
| FB01–03 | Mỗi ID SYN-001…024 đúng một lần, mỗi bản ghi đủ 13 trường | 24 ID, 24 dict ground | PASS |
| FB04–05 | Đúng giá trị, kiểu và nhãn từ CSV | Python đọc CSV trực tiếp, khớp 312/312 giá trị từ SWI, đủ 24 SYNTHETIC | PASS |
| FB06–08 | Tìm đúng 014, thất bại với 999, hai lượt nạp giống nhau | SongDo C2, 17.000.000 VND, ID lạ thất bại, hai danh sách bằng nhau | PASS |
| FB09–10 | Báo lỗi cả lượt khi sai đầu vào | Bắt được dataset_error khi thiếu tệp, sai header, thiếu trường, trùng ID, sai loại GPU, thiếu nhãn, ID ngoài bộ | PASS |
| B | Khung theo ID, đủ sáu nhóm và 13 slot | Dựng lại 24 dict từ slot, đối chiếu đủ 312 giá trị và nhãn, ID 999 thất bại | PASS |
| C | Bốn hồ sơ đúng ngưỡng, giá và cân nặng ≤ trần, sRGB ≥ 95 khi áp dụng | Bảy ID khác nhau, tiền đề và kết luận khớp danh mục, nguồn và mô tả đầy đủ | PASS |
| D | K001–K015, kiểu, nguồn, liên kết và bốn miền mờ | 15 mục đúng loại và đích, 3 input khớp slot, 1 output, đủ đơn vị và nhãn | PASS |
| F | Nạp từ thư mục khác, phát hiện tham chiếu lỗi | Thư mục tạm có dấu và khoảng trắng. Hai bản sao tạm bỏ nguồn r01 hoặc đổi đích K003 sang SYN-999 đều làm truy vấn kiểm tra trả 1, bản gốc trả 0 | PASS |

Lần thử đầu của FB01–08 dùng cú pháp dấu chấm trong mục tiêu dòng lệnh và trả 1. Sau khi chuyển sang get_dict/3, chạy lại ca đó rồi toàn bộ bộ thử đều đạt. Kiểm tra C xác nhận cấu trúc các định nghĩa đã biết, không phải chứng minh mọi kết quả suy diễn tương lai.

## Hồi quy và kiểm thử khám phá

- [P02](../P02-Knowledge-Acquisition/05-Knowledge-Validation.md) đạt 13/13 tập ID và 23/23 ca CLI. Ngân sách 40 triệu cho office, programming, gaming, design lần lượt ra 23, 18, 9, 13. Gaming với 16.999.999, 17.000.000, 18.500.000 và 20.000.000 VND ra 0, 1, 2, 3.
- Chạy cùng mục tiêu dưới đây qua Python subprocess trên legacy/mvp/knowledge_base.pl và bản lấy bằng git show 6ebdad4:knowledge_base.pl vào tệp tạm. Hai tiến trình SWI trả 0 và đầu ra khớp từng byte. Mỗi tổ hợp đủ 12 ID l01–l12, tổng cộng 1.728 dòng.

```powershell
swipl -q -s legacy/mvp/knowledge_base.pl -g "forall((member(B,[10,26,50]),member(W,[1,1.6,2.8]),member(P,[van_phong,lap_trinh_ai,gaming,do_hoa]),member(T,[pho_thong,tam_trung,hieu_nang_cao,chuyen_nghiep])),run_query(B,W,P,T))" -t halt
```

SHA-256 stdout thô qua subprocess của cả hai bản là `3712ce3f42841a3786e88e3cd18d35ccd250879ba1fe4b01785e5b821a1ef14b`. Mã lịch sử `b5f2a0934a80499de861da25ea7ab40db3d86d09322e8f2dd2d197edae7062af` chưa tái lập được. Kiểm tra đổi thứ tự xuất và định dạng số chưa xác định được nguyên nhân. Kết luận hồi quy dựa trên so sánh trực tiếp hai phiên bản cùng tham số.

## Giới hạn và đầu vào cho P04

- Lược đồ giữ ràng buộc 24 ID của P02. Mỗi lần nạp khởi chạy một tiến trình Python. Nên truyền lại cùng danh sách cho các truy vấn trong phiên.
- Runtime giao diện và fuzzy MVP ở trạng thái NOT_TESTED. Python mặc định thiếu streamlit, skfuzzy và scipy.
- [Giao diện đọc](02-Knowledge-Base.md) đã cung cấp dữ kiện, khung, luật, nguồn và ngữ nghĩa cho P04. Bước tiếp theo cần gắn dữ kiện theo máy và phiên, xử lý hồ sơ chưa đủ và xác định thứ tự kích hoạt cùng điều kiện dừng. ChatGPT review và giao nhiệm vụ riêng trước khi triển khai.
