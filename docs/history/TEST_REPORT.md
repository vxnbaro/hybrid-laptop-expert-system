# Báo cáo kiểm thử — Hệ chuyên gia lai tư vấn lựa chọn laptop

**Hybrid Laptop Expert System — MVP v1.0**  
**Workspace:** `D:\Hệ chuyên gia\hybrid-laptop-expert-system`  
**Ngày nghiệm thu MVP:** 11 tháng 12 năm 2026 (2026-12-11).  
**Trạng thái:** `FUNCTIONALLY ACCEPTED`. Gói 01–03 đã nghiệm thu; Gói 04 đang áp dụng tài liệu trong Nhóm 02. Nhóm 01 đã nghiệm thu; Nhóm 02 chưa nghiệm thu.

## 1. Mục tiêu, phạm vi và nguồn bằng chứng

Xác minh hệ thống phân loại đúng theo các luật của KB, truyền dữ liệu Fuzzy–Prolog đúng hợp đồng, giải thích được kết quả và hiển thị hợp lệ khi không có đề xuất. Phạm vi gồm hồi quy Prolog, compile Python trong bộ nhớ, tích hợp thật, mock parser/subprocess, GUI và kiểm tra toàn vẹn bốn file cuối Gói 02.

- **PREVIOUSLY VERIFIED:** Kết quả lịch sử từ đầu ra kiểm thử trong cuộc trao đổi và hồ sơ nghiệm thu người dùng cung cấp. Các ca GUI được ghi theo tổng hợp báo cáo và ảnh lịch sử, không viện dẫn đường dẫn ảnh chưa xác minh.
- **STATICALLY REVIEWED:** Nội dung bốn file được đọc trong Gói 04/Nhóm 01. Không kiểm thử lại.
- **NOT EXECUTED:** FQG06–07 theo quyết định đã nghiệm thu. Không soạn hoặc thực thi kiểm thử mới khi áp dụng tài liệu trong Nhóm 02.

## 2. Môi trường và baseline

Windows, Python **3.14.2**, SWI-Prolog **11.0.0** có trong PATH; Streamlit, Scikit-fuzzy, NumPy, SciPy và NetworkX. Không ghi phiên bản các gói vì không có bằng chứng tương ứng. Ứng dụng chạy qua `subprocess`, không dùng `pyswip`, MySQL hay XAMPP. Địa chỉ GUI đã nghiệm thu: <http://127.0.0.1:8502>.

| File tại workspace | Baseline |
|---|---|
| `app.py` | 148 dòng; `query_prolog()` trả `(accepted, rejected)`. |
| `knowledge_base.pl` | 130 dòng, 12 facts `laptop/9`, ID `l01`–`l12`; bốn mục đích và bốn tier. |
| `fuzzy_module.py` | 75 dòng; ba đầu vào, một đầu ra, 9 luật, 4 tier. |
| `requirements.txt` | 5 dòng; không ghim dependency. |

## 3. Gói 01 — Hồi quy Knowledge Base

**2/2 PASS**, 12 bản ghi và 12 ID duy nhất mỗi ca. Tier truyền trực tiếp; đây không phải hai ca Fuzzy–GUI.

| Ca | Budget / kg / mục đích / tier | Accepted | Rejected | Phân bố Reason và trace cuối |
|---|---|---|---:|---|
| 01 | 26.0 / 1.6 / `lap_trinh_ai` / `hieu_nang_cao` | `l06` | 11 | Purpose 4; HR1 4; HR2 3. Trace `R_FUZZY_EXACT`. |
| 02 | 26.0 / 1.8 / `lap_trinh_ai` / `chuyen_nghiep` | `l06` | 11 | Purpose 4; HR1 4; HR2 1; HR3 1 (`l05`); R_FUZZY 1 (`l08`). Trace `R_FUZZY_ADJ`. |

Cả hai ca có exit code SWI-Prolog `0`, stderr rỗng, dữ liệu UTF-8 hợp lệ. Bằng chứng stdout ca 01 được bổ sung bằng một lần thực thi riêng đã duyệt trong Gói 01; không tính lần thu hồi này là một ca chức năng độc lập.

## 4. Gói 02 — Backend, parser và tích hợp

Backend **TC01–TC10: 10/10 PASS**. Bảng mô tả phép kiểm theo đầu ra bộ chạy đã có, không đặt tên mới cho các ca.

| Tiêu chí | Phạm vi kiểm chứng | Kết quả lịch sử |
|---|---|---|
| TC01 | Compile toàn bộ `app.py` trong bộ nhớ, không thực thi GUI | PASS |
| TC02 | Tích hợp thật cho bộ đầu vào hồi quy 01 | PASS |
| TC03 | Tích hợp thật cho bộ đầu vào hồi quy 02 | PASS |
| TC04 | Tích hợp thật: AI, 10 triệu, 1.6 kg, `hieu_nang_cao` | PASS |
| TC05 | Đủ 12 ID duy nhất ở từng ca tích hợp | PASS |
| TC06 | Các trường `RESULT` và đủ năm mục Trace khớp | PASS |
| TC07 | Các trường `REJECT` và Reason khớp nguyên văn | PASS |
| TC08 | Giải mã UTF-8 nghiêm ngặt, tiếng Việt chính xác | PASS |
| TC09 | 15 đầu ra sai giao thức và 3 trường hợp hợp lệ | PASS |
| TC10 | 5 tình huống lỗi thực thi/giải mã mô phỏng | PASS |

**Tích hợp 3/3 PASS:** TC02 và TC03 mỗi ca có `l06`, 11 máy bị loại; TC04 có 0 accepted, 12 rejected gồm 4 Purpose và 8 HR1. Cả ba có exit code SWI-Prolog `0`, stderr rỗng, và đã đối chiếu stdout với cấu trúc parser. Tổng **36 bản ghi, 2 accepted, 34 rejected**. Bộ kiểm thử Python trả mã thoát `0`.

**Mock 23/23 PASS:** 15 tình huống sai giao thức gồm prefix lạ, sai số trường, ID rỗng, Reason rỗng, sai kiểu số, NaN, Infinity, RAM không hợp lệ, GPU không hợp lệ, chuẩn màu không hợp lệ, mục Trace rỗng, ID trùng cùng nhóm, ID trùng giữa hai nhóm, dòng rỗng ngoài giao thức và bản ghi thiếu trường. Ba tình huống hợp lệ: hai danh sách rỗng, chỉ accepted, chỉ rejected. Năm lỗi mô phỏng: `FileNotFoundError`, `OSError`, `CalledProcessError` có `classification_inconsistency(l01)` trong stderr, `UnicodeDecodeError`, và stderr có nội dung dù exit code `0`. Kết quả mock chỉ xác minh `query_prolog()` và parser, không xác minh cách Streamlit hiển thị lỗi.

## 5. Gói 02 — GUI01–GUI10

| Tiêu chí | Phạm vi nghiệm thu lịch sử | Kết quả |
|---|---|---|
| GUI01 | Mở đúng ứng dụng tại cổng 8502 | PASS |
| GUI02 | Bốn widget hoạt động, đổi đầu vào cập nhật kết quả | PASS |
| GUI03 | Score, tier và bốn mức thuộc được hiển thị | PASS |
| GUI04 | Kết quả Prolog phù hợp tier Fuzzy thực tế | PASS |
| GUI05 | Thẻ laptop đề xuất đủ ID, tên, giá, trọng lượng, RAM, GPU và màn hình | PASS |
| GUI06 | Positive Explainability hiển thị Trace | PASS |
| GUI07 | Negative Explainability hiển thị mẫu bị loại và Reason | PASS |
| GUI08 | Expander loại trừ mặc định đóng, mở và thu gọn được | PASS |
| GUI09 | Ngân sách thấp không có đề xuất nhưng vẫn hiện lý do | PASS |
| GUI10 | Tiếng Việt và cập nhật giao diện ổn định trong các ca đã thử | PASS |

GUI-A–D: **4/4 PASS, 48/48 bản ghi**, 5 accepted, 43 rejected. Positive Explainability **25/25 mục Trace** trên 5 đề xuất. Negative Explainability **43/43 Reason**. Hai số đo giải thích này **chỉ thuộc Gói 02**, không gán cho Gói 03.

## 6. Bảng 15 ca GUI chính thức — PREVIOUSLY VERIFIED

Budget tính bằng triệu đồng, trọng lượng tính bằng kg, workload theo thang 1–10. Mỗi ca phân loại đủ 12 facts. Tất cả các hàng đã được nghiệm thu PASS.

| ID | Mục đích | Budget | Kg | Workload | Score | Tier | Accepted | Rejected | Accepted IDs |
|---|---|---:|---:|---:|---:|---|---:|---:|---|
| GUI-A | AI | 26 | 1.60 | 8 | 81.11 | `hieu_nang_cao` | 1 | 11 | `l06` |
| GUI-B | AI | 26 | 1.80 | 8 | 81.11 | `hieu_nang_cao` | 2 | 10 | `l06`, `l08` |
| GUI-C | AI | 10 | 1.60 | 8 | 71.67 | `hieu_nang_cao` | 0 | 12 | Không có |
| GUI-D | Văn phòng | 20 | 1.80 | 3 | 45.00 | `tam_trung` | 2 | 10 | `l01`, `l02` |
| FQG01 | Gaming | 19.5 | 2.10 | 5.5 | 45.00 | `tam_trung` | 1 | 11 | `l10` |
| FQG02 | Đồ họa | 23 | 1.80 | 8 | 71.64 | `hieu_nang_cao` | 1 | 11 | `l08` |
| FQG03 | AI | 19.5 | 2.10 | 3 | 45.00 | `tam_trung` | 2 | 10 | `l05`, `l10` |
| FQG04-A | Văn phòng | 10 | 1.00 | 1 | 14.09 | `pho_thong` | 0 | 12 | Không có |
| FQG04-B | Văn phòng | 10 | 2.80 | 5.5 | 14.09 | `pho_thong` | 0 | 12 | Không có |
| FQG04-C | Văn phòng | 50 | 1.00 | 1 | 65.24 | `hieu_nang_cao` | 0 | 12 | Không có |
| FQG04-D | Văn phòng | 50 | 2.80 | 10 | 92.22 | `chuyen_nghiep` | 1 | 11 | `l04` |
| FQG04-E | Văn phòng | 50 | 1.75 | 5.5 | 71.67 | `hieu_nang_cao` | 3 | 9 | `l02`, `l03`, `l04` |
| FQG05-A | AI | 25.5 | 1.50 | 6.5 | 51.96 | `tam_trung` | 1 | 11 | `l06` |
| FQG05-B | AI | 25.5 | 1.50 | 7 | 62.06 | `hieu_nang_cao` | 1 | 11 | `l06` |
| FQG05-C | AI | 25.5 | 1.50 | 7.5 | 75.30 | `hieu_nang_cao` | 1 | 11 | `l06` |

| Phạm vi | Ca GUI | Lượt phân loại | Accepted | Rejected |
|---|---:|---:|---:|---:|
| Gói 02 — GUI-A–D | 4 | 48 | 5 | 43 |
| Gói 03 — FQG01–05 | 11 | 132 | 11 | 121 |
| **Tổng** | **15** | **180** | **16** | **164** |

180 là số lượt phân loại lặp lại trên 12 facts, không phải 180 laptop khác nhau. Accepted/Rejected là phân loại theo luật, không phải Accuracy. Không cộng GUI01–GUI10, ca tích hợp, mock, lần đối chiếu Trace/Reason và số bản ghi thành một tổng số ca độc lập.

## 7. Gói 03 — Final Quality Gate và độ bao phủ

Nhóm 01 rà soát, Nhóm 02 kiểm thử FQG01–05 (**11/11 bộ đầu vào**) và Nhóm 03 đều **COMPLETED AND ACCEPTED**. FQG06–07 **NOT EXECUTED**: không tiến hành ca âm HR3 bổ sung trong bộ thử riêng hoặc ca ngoài hợp đồng, đồng hạng và lỗi GUI cô lập.

| Phạm vi quan sát | Bằng chứng đã nghiệm thu |
|---|---|
| Mục đích **4/4** | Văn phòng GUI-D; AI GUI-A; Đồ họa FQG02; Gaming FQG01. |
| Nhánh dương HR3 **5/5** | `HR3_VP`: GUI-D; `HR3_AI_NANG`: GUI-A/B, FQG05-B/C; `HR3_GAMING`: FQG01; `HR3_DOHOA`: FQG02; `HR3_AI_COBAN`: FQG03, FQG05-A. |
| Tương thích chéo **2/2** | Đồ họa → AI: GUI-B (`l08`); Gaming → AI: FQG03 (`l10`). |
| Tier Fuzzy **4/4** | Phổ thông: FQG04-A/B. Tầm trung: GUI-D, FQG01, FQG03, FQG05-A. Hiệu năng cao: GUI-A/B/C, FQG02, FQG04-C/E, FQG05-B/C. Chuyên nghiệp: FQG04-D. |
| Nhóm Reason **5/5** | Purpose, HR1, HR2 có ở hồi quy 01; HR3 và R_FUZZY có thêm ở hồi quy 02. Lý do là vi phạm đầu tiên, không phải tất cả vi phạm. |
| Ngưỡng cứng và tier | Giá và trọng lượng bằng ngưỡng: FQG01 (`l10`), FQG02 (`l08`). RAM đúng ngưỡng: ví dụ GUI-D (`l01`) và FQG01/FQG02. Tier trùng/lệch một bậc: hai hồi quy; lệch hai bậc: `l08` ở hồi quy 02. |
| Cực trị Fuzzy | FQG04 lấy mẫu budget 10/50, trọng lượng 1.00/2.80, workload 1/10 ở những tổ hợp đã chọn. |
| Vùng chồng lấn Fuzzy | FQG05 giữ 25.5 triệu và 1.50 kg, thay workload 6.5 → 7.0 → 7.5; quan sát chuyển từ Tầm trung sang Hiệu năng cao, `l06` được đề xuất xuyên suốt. |

Không đo riêng mức kích hoạt từng luật mờ. Không kiểm chứng toàn bộ miền hoặc mọi tổ hợp, mọi ca âm HR3, tất cả nhánh lỗi giao diện, khả năng tái lập trên máy khác hoặc toàn bộ tiêu chí chấm điểm của giảng viên. Không có số liệu code coverage; không suy rộng thành không tồn tại lỗi.

## 8. Issue Register

| ID | Vấn đề hoặc khoảng trống | Quyết định đã nghiệm thu |
|---|---|---|
| QG-01 | Chưa xử lý riêng đầy đủ lỗi Fuzzy `compute` hoặc thiếu output. | **ACCEPTED LIMITATION**; chưa quan sát lỗi ở ca GUI hợp lệ. |
| QG-02 | `subprocess` chưa có timeout. | **ACCEPTED LIMITATION**. |
| QG-03 | Parser không phát hiện mọi bản ghi bị thiếu khi phần còn lại hợp lệ. | **ACCEPTED LIMITATION**. |
| QG-04 | Thiếu bằng chứng một số nhánh nghiệp vụ. | Đã xử lý trong phạm vi **FQG01–03**; không suy rộng sang mọi ca âm HR3. |
| QG-05 | Thiếu bằng chứng biên và vùng chồng lấn Fuzzy. | Đã xử lý trong phạm vi **FQG04–05**; không phủ toàn miền. |
| QG-06 | Stderr khác rỗng bị coi là lỗi. | **ACCEPTED LIMITATION**. |
| QG-07 | Trace `R_CROSS` có thể không đúng nếu thêm máy Đồ họa/Gaming không GPU rời. | **ACCEPTED WITH CURRENT KNOWLEDGE BASE**. |
| QG-08 | Dependency chưa ghim; tái lập trên máy khác chưa xác minh đầy đủ. | **ACCEPTED LIMITATION**. |
| QG-09 | Dấu `\|` chưa có escape đầy đủ; mô tả HR3 dựa vào cấu hình tham chiếu. | **ACCEPTED WITH CURRENT KNOWLEDGE BASE**. |

**9 mục:** 2 khoảng trống đã xử lý trong phạm vi duyệt, 7 mục còn ghi nhận, **0 blocker P0/P1 đã xác nhận**. Đây không phải danh sách lỗi runtime đã tái hiện.

## 9. SHA-256 theo byte — cuối Gói 02

| File | SHA-256 lịch sử |
|---|---|
| `app.py` | `541f308050aaf72214267f2b7f9fddf6242a81e204f7fd26a3dcaec9c8829da7` |
| `knowledge_base.pl` | `bb49380e144b4b85cdf974bef00656fd3e2d8dab067351ea210c001468374ee7` |
| `fuzzy_module.py` | `c28a09a7bf38121d19b5b71e08b41701ae0b778ec53d0c5ef34626d3f825a867` |
| `requirements.txt` | `46ff4a7f58b1684cc53fc621f6e34a6981b109d7db098d3f5c4518f400d24f9c` |

Kết quả lịch sử được người dùng xác nhận: `TOTAL_FILES=4`, `PASSED=4`, `FAILED=0`, `UNVERIFIED=0`, `SOURCE_INTEGRITY=PASS`, `ALL_4_FILES_BYTE_IDENTICAL`. Không chuẩn hóa CRLF/LF hoặc BOM cho đối chiếu này. Chưa tính lại sau Gói 03; không phải kết quả mới của Gói 04.

## 10. Kết luận

MVP v1.0 đã được người dùng chấp nhận về chức năng, với phạm vi và các hạn chế nêu trên. Không mở thêm chức năng và không tự chạy lại Gói 01–03 để lập báo cáo. Báo cáo này được áp dụng trong Gói 04/Nhóm 02; việc nghiệm thu Nhóm 02 thuộc quyết định của người dùng sau khi kiểm duyệt nội dung đọc lại.