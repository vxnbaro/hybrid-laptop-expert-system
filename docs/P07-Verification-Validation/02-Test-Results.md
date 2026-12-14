# P07 · Kết quả kiểm thử

Codex thực hiện trên Windows với Python 3.12.10 từ venv D18, SWI-Prolog 10.1.13 x64, Streamlit 1.68.0, scikit-fuzzy 0.5.0, NumPy 2.5.5, SciPy 1.18.1 và NetworkX 3.7. Các số đo dưới đây lấy từ lượt kiểm Codex. Mốc đối chiếu là `09464cbebab84730401bec5c129ccd00597126a1`.

## Lỗi và hồi quy

| ID | Tái lập trước sửa | Nguyên nhân và thay đổi | Kỳ vọng sau sửa |
|---|---|---|---|
| P07-BUG-01 | Trong archive baseline, sửa cân nặng SYN-010 thành `1.15000000000000000000000000001`. Validator exit 0, 24 dòng/0 lỗi. API lập trình 18 triệu, 1,15 kg, tải Nhẹ trả `ok` và SYN-010 đạt với fact 1,15 kg. | Kiểm miền bằng Decimal chưa bắt việc chuyển float làm mất chữ số có nghĩa tại giới hạn của người dùng. Validator kiểm vòng chuyển đổi thập phân cho cả kg và pin trước khi nạp. | Tệp vượt khả năng biểu diễn bị báo lỗi ở trường liên quan. Giá trị biểu diễn được ở trên ngưỡng bị loại đúng lý do. Giá trị dưới và bằng ngưỡng đủ điều kiện khi các ràng buộc khác đạt. |
| P07-BUG-01b | Thêm 4.400 số 0 trước giá SYN-010. Validator exit 0, loader exit 1 vì vượt giới hạn 4.300 chữ số của Python. | Bỏ số 0 đầu sau khi đã kiểm dạng và miền trước khi gọi `int`. | Giá trị số nguyên tương đương vẫn là 18.000.000 VND qua cả hai công cụ. Giá thập phân vẫn bị từ chối. |
| P07-BUG-02 | Từ phiên lập trình 26 triệu, 1,6 kg, tải Nặng, sửa RAM SYN-011 từ 32 xuống 4 ở fact và vết pass r06. Adapter trả `ok`, SYN-011 đứng đầu. Ca đảo lại và ca bỏ một lý do cũng trả `ok`. | Adapter trước đó khớp hình dạng vết với giá trị được gửi nhưng chưa tính kết quả so sánh. Bản sửa đối chiếu toán tử với cặp giá trị và đòi đủ đúng một reason cho mỗi điều kiện sai. | Snapshot mâu thuẫn trả `invalid_schema` trước fuzzy. Yêu cầu hồ sơ vẫn lấy từ P04. |
| P07-BUG-02b | Trong snapshot văn phòng 26 triệu, 1,6 kg, tải Nặng, sửa hiệu năng SYN-002 từ 25 lên 100. Adapter vẫn trả `ok`. | Đầu vào mờ được kiểm miền nhưng thiếu đối chiếu cặp CPU/GPU với bảng synthetic đã có. Adapter giữ nhánh `invalid_performance` cho điểm thiếu, sai kiểu hoặc mâu thuẫn với bảng. | SYN-002 có trạng thái chưa có điểm, các ứng viên hợp lệ còn lại tiếp tục được chấm. |

Lệnh hồi quy `python -B -X utf8 -m unittest discover -s tests -p test_system.py -v`. Baseline với cùng tệp test chạy 4 phương thức trong 12,398 giây, exit 1 với 10 ca con thất bại theo kỳ vọng. Bản ứng viên đạt 4/4 trong 36,453 giây, exit 0. Tất cả biến thể chỉ sửa fixture.

Lệnh đầy đủ `python -B -X utf8 -m unittest discover -s tests -v` trên archive đã xác minh chạy 50 phương thức trong 170,155 giây, exit 1. Có 44 phương thức PASS, gồm 4 AppTest và 4 hồi quy P07. Sáu phương thức baseline có tổng 12 lỗi quyền thư mục tạm và không có assertion failure. Cùng sáu phương thức đã cho 12 lỗi quyền trên archive baseline. Phần hồi quy toàn bộ vì vậy là **PARTIAL**.

| Phương thức baseline có lỗi quyền | Số lỗi runner |
|---|---:|
| `test_modified_rule_fixture` | 1 |
| `test_broken_references` | 2 |
| `test_fb01_to_fb08_and_frames` | 1 |
| `test_fb09_missing` | 1 |
| `test_fb10_invalid` | 6 |
| `test_other_cwd` | 1 |

## Đối chứng khám phá

- P07-T04 dùng 16 tổ hợp định trước và 40 tổ hợp lấy mẫu bằng seed 70827. So 1.344 phân loại, 5.904 phép kiểm bắt buộc và 2.158 lượt kích hoạt cục bộ trên 56 phiên Prolog. Bảng API bổ sung 13 phiên qua đủ bốn hồ sơ và ba workload, thêm 312 phân loại, 1.416 phép kiểm và 380 lượt kích hoạt. Tổng cộng 69 phiên, 1.656 phân loại, 7.320 phép kiểm và 2.538 lượt kích hoạt. Hai nhóm trả đúng facts, requirements, reasons, scope, thứ tự, kết luận và `fixed_point` theo oracle.
- P07-T05 chạy 375 lượt đối chiếu điểm và giải thích. Mẫu gồm 42 kết quả API, 72 cặp máy và tải, 81 ca mỗi ca kích hoạt riêng một luật, và 180 điểm lấy mẫu trên miền ba thuộc tính. Sai lệch tuyệt đối lớn nhất so với tích phân đoạn thẳng trên lưới 0,1 là `1.1866063687193673e-12` điểm. So với xấp xỉ tích phân liên tục bằng 20.000 điểm giữa, sai lệch lớn nhất là `3.344557590878594e-05` điểm. Kiểm thêm chín đầu vào bất thường và ca xếp hạng điểm hiển thị như nhau với hai nhóm điểm gốc `52.00002` và `52.00001`. Oracle yêu cầu thứ tự B, D, A, C. Hai ngưỡng so cho phép là `1e-11` và `2e-4` điểm tương ứng.
- Oracle được dựng từ các bảng P03–P05, đọc số CSV bằng `Decimal` và tính trọng tâm bằng diện tích cùng moment bậc một riêng. `evaluate` chỉ là đối tượng được kiểm. Bảng API so toàn bộ xếp hạng và tối đa ba đề xuất. Gaming 19 triệu/1,65 kg/tải Vừa cho tập đạt rỗng và `no_eligible`. Tại lập trình 28,5 triệu/1,70 kg, cả ba tải giữ 10 máy đạt và lần lượt cho top 010/012/019, 010/012/020 và 020/011/012.
- Lượt oracle cuối exit 0 sau 28,927 giây. Batch Prolog mất 3,842 giây. Với 13 lệnh gọi API riêng, trung vị 1,320 giây và lớn nhất 2,828 giây. Đây là thời gian của một lượt chạy cục bộ, có tính thời gian tạo tiến trình.

## Kiểm trên Git archive

Tạo Git archive của baseline và áp patch cho đúng ba tệp nguồn, chép tệp test mới. Lượt đầu `git apply` bỏ qua các đường dẫn vì archive nằm dưới repo chính. Lượt chính thức giới hạn Git chỉ dò đến thư mục cha của archive, dùng `git apply --verbose --check` rồi `git apply --verbose` và so bốn tệp với working tree sau khi chuẩn hóa LF/CRLF. Kết quả P07 chỉ dùng archive đã xác minh cho các số đo sau sửa. Bản sao thử dữ liệu lỗi tách riêng khỏi archive chạy hồi quy.

| Kiểm tra | Kỳ vọng và thực tế | Trạng thái |
|---|---|---|
| `python -m pip check` | Exit 0. Không có dependency đang cài bị lỗi theo pip. | PASS |
| `python -B src/validate_dataset.py` | Exit 0, `rows=24 issues=0`. | PASS |
| `swipl -q -s src/knowledge_base.pl -g "load_facts(F),length(F,N),writeln(N)" -t halt` | Exit 0, `24`. CSV chính giữ SHA-256 `dace93f153b779fd2371337baf8709433b902e7ac69f53aacd460ca034673a4f`. | PASS |
| CWD và Unicode | Từ CWD khác có dấu, API văn phòng 13 triệu/1,40 kg/tải Vừa trả SYN-005. Model Unicode có dấu và ký tự `•` đi qua CSV, SWI JSON và Python trong fixture. | PASS |
| Dataset thiếu hoặc hỏng | Năm ca gồm thiếu tệp, header hỏng, GPU mâu thuẫn, mất chính xác cân nặng và UTF-8 lỗi. Cả năm trả `p04_failure`, có chi tiết tương ứng và không có top. | PASS |
| SWI vắng mặt và timeout | Đường dẫn executable không tồn tại trả `FileNotFoundError`. Process thử chờ 60 giây bị API chặn sau 45,028 giây và trả `timeout`. Ca timeout đo cơ chế thời hạn subprocess, không mô phỏng nguyên nhân SWI treo. Script môi trường tổng 54,466 giây, exit 0. | PASS |
| Cài mới dependency | Kiểm trên venv D18 có sẵn. Cài đặt mới từ `requirements.txt` chưa được Codex chạy. | NOT_TESTED |

## Chrome và giới hạn môi trường

Bắt đầu kiểm bằng `py -3.13 -B -X utf8 .agent/P07-Codex-browser.py <python-D18> <archive>`. Streamlit trả health HTTP 200 trên loopback 57781. Windows từ chối `CreateFile` khi Playwright tạo named pipe, `PermissionError: [WinError 5] Access is denied`. Lỗi xảy ra trước khi Chrome khởi chạy. Lệnh exit 1 và tiến trình Streamlit do Codex tạo đã đóng. Hai browser context, thay liên tiếp bốn input, ranh giới, mở/đóng trace, refresh, trạng thái cũ, responsive sáng/tối và ảnh Chrome đều **BLOCKED**. Log này chỉ chứng minh tình trạng môi trường của lần thử đầu, trước khi xác minh patch archive.

`TemporaryDirectory` cũng gặp `PermissionError` khi tạo nội dung và dọn fixture. Các ca cũ giữ nguyên. Ca mới dùng tệp fixture đơn lẻ, còn kiểm môi trường độc lập dùng Git archive riêng trong workspace. Hai thư mục fixture thử đầu ở gốc repo vẫn báo access denied khi dọn. Không đổi quyền hệ thống.

## Kiểm chứng độc lập cuối của PM (D33)

PM tạo bản archive độc lập ngoài repo chính, chép đúng ba module nguồn và tests/test_system.py cuối cùng, xác minh SHA-256. Bộ unittest đầy đủ đạt 50/50 trong 237,848 giây, exit 0, không sửa bài baseline. Chrome thực tế chạy kịch bản Codex trên bản sao với CSS D31; hai context 1280×902 sáng và 375×824 tối, 13 lượt đối chiếu, sát biên 15/15,5 triệu và 1,15/1,20 kg, chuyển workload/purpose, mở/đóng trace, refresh, không tràn ngang, exit 0 (86,449 giây). Lỗi quyền chỉ thuộc môi trường sandbox Codex; PM kiểm lại trên môi trường máy chủ được Owner cho phép. Hai thư mục fixture rỗng do P07 tạo đã được PM dọn bằng thao tác không đệ quy, không sửa quyền hệ thống.

PM trước sửa kiểm 75 phiên/1.800 phân loại/8.088 điều kiện và oracle fuzzy 432 ca (72 cấu hình theo workload + 360 điểm ngẫu nhiên), sai lệch lớn nhất 1,6697754290362354e-12, cùng 12 phiên API xếp hạng. Trên bản sửa kiểm thêm bốn lỗi và biến thể, pass giả với RAM/SSD/cân nặng/giá, lý do thiếu và hiệu năng sai bảng. Dữ liệu chuẩn không sửa. PM thử cài dependency mới trong venv tạm từ PyPI chính thức, bị timeout 180 giây: BLOCKED; không đồng nhất với việc kiểm venv có sẵn. Xem quyết định [nghiệm thu cuối](04-Final-Acceptance.md).
