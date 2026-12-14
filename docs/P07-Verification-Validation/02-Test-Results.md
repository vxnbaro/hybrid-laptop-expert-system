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

## Review tích hợp sau D33 — bằng chứng bổ sung

- Baseline đã công bố là bd24ed9. UI mới chỉ thay CSS; cấu hình Streamlit giống HEAD. Archive baseline cộng CSS đạt 50/50 unittest trong 240,224 giây, exit 0, nhưng kiểm khám phá phát hiện lỗi hiển thị trọng lượng dưới đây. Không dùng kết quả này thay cho hồi quy của bản sửa.
- B07: tạo venv Python 3.12.10 mới, không dùng site-packages của D18. uv offline không có scikit-fuzzy trong cache (exit 1); uv online với PyPI chính thức, `uv --no-config pip install --python <venv-python> --index-url https://pypi.org/simple -r requirements.txt` exit 0. `pip check`, validator 24/0, SWI 24 facts, API mặc định 9 máy đạt và Top 011/012/021, Streamlit health HTTP 200 đều PASS. Phiên bản năm gói trùng môi trường đã ghi ở đầu báo cáo. Không đổi requirements, Python toàn hệ thống hay SWI. Server và venv tạm đã đóng/dọn. B07 được đóng cho môi trường Windows này; không đảm bảo cài ở mọi máy hoặc mọi phiên bản không khóa.

| Finding tích hợp | Bằng chứng và khắc phục |
|---|---|
| P07-UI-BUG-01 | PM dùng archive riêng, đặt cân nặng SYN-010 là 1.1500000000000001 kg, lọc lập trình 18 triệu, tối đa 1.15 kg, tải Nhẹ. API loại đúng; AppTest hiện "1.15 kg · yêu cầu ≤ 1.15 kg · Không đạt". Nguyên nhân `.2f` ở cả value() và card. Codex dùng chuỗi round-trip, đệm ít nhất hai chữ số thập phân, dùng chung formatter cho thẻ và evidence. Không đổi engine, dữ liệu chuẩn hay ngưỡng. |
| Hồi quy mới | `test_weight_precision_in_explanations_and_cards` thực hiện SWI trên fixture CSV riêng qua API thật, kiểm 1.1500000000000001 (loại), 1.1499999999999997 (đạt), 1.15 với ngưỡng 1.60 (đạt). Trước sửa 2/3 subtest FAIL; sau sửa 3/3 PASS, 24,783 giây, exit 0. Full suite Codex 45/51, sáu bài baseline bị quyền thư mục tạm (12 lỗi runner), không có assertion failure. |

Các bằng chứng trên là lịch sử của từng lượt kiểm, không thay thế quyết định nghiệm thu ứng viên tích hợp cuối.

## Nghiệm thu bản tích hợp — D34

PM kiểm archive bd24ed9 cộng đúng app.py, assets/style.css và tests/test_application.py sau sửa; .streamlit/config.toml trùng HEAD. AST xác nhận bốn AppTest cũ không đổi, chỉ thêm một phương thức; trong app chỉ đổi value() và laptop_card(), bốn đầu vào và phần điều phối giữ nguyên. 39 liên kết README/P07 hợp lệ. Hash SHA-256 của app, CSS, test và config được ghi ở log local, khớp ứng viên.

| Kiểm chứng | Kết quả cuối |
|---|---|
| Full suite `python -B -X utf8 -m unittest discover -s tests -v` | PASS 51/51, 499,789 giây, exit 0; gồm 5 AppTest. Sáu phương thức bị quyền sandbox Codex đều PASS khi PM chạy độc lập. Lượt chạy song song trước đó timeout 420 giây; không tính là PASS. |
| Chrome 158 · oracle dữ liệu và luật độc lập | 22 lượt trạng thái thành công (7 + 7 + 8 qua ba lượt kiểm, gồm ca lặp để xác nhận trạng thái phiên, không phải 22 tổ hợp duy nhất). Gaming 24,5 triệu/2,20 kg/Nhẹ: 5 đạt, 020/016/015. Văn phòng 11 triệu/1,50 kg/Vừa: 2 đạt, 003/002. Đồ họa 23,5 triệu/1,40 kg/Nặng: 5 đạt, 012/021/009. Văn phòng 26 triệu/1,60 kg/Nhẹ: 12 đạt, 010/012/019. Đổi liên tiếp input, mở trace theo điểm oracle và workload, giữ trạng thái hai context độc lập. |
| CSS sáng/tối | PASS 10/10 quan sát 320, 420, 677, 980, 1380 px mỗi theme; không tràn ngang tài liệu/vùng chính/cột; ở 320/420 px xếp dọc; computed color đúng theme. PM xem ảnh desktop, mobile, lỗi và ca sát ngưỡng. |
| Lỗi runtime và phục hồi | CSV fixture SYN-010 mất precision bị từ chối; Chrome hiển thị lỗi suy diễn, không còn metric/expander cũ, không lộ traceback. Khôi phục CSV và đổi workload trả đúng top 010/012/019. Không sửa CSV chính. |
| Hiển thị sát ngưỡng | Chrome xác nhận 1.1500000000000001 bị loại tại 1.15 và lý do có đủ chữ số; 1.1499999999999997 đạt, card và trace cùng dữ kiện; khôi phục 1.15 đạt. Tải lại về mặc định và phiên khác giữ trạng thái. Lượt kiểm phần cuối exit 0, 56,219 giây, server đã đóng. |

Hai lượt Chrome đầu của ứng viên cuối dừng vì kịch bản kiểm thử: sidebar mobile phủ expander và đọc nội dung DOM trước khi reason hiển thị. Đã đóng sidebar đúng thao tác, chờ reason hiển thị thực và kiểm tiếp phần còn thiếu trên cùng ứng viên; không biến exit 1 thành PASS toàn lượt. Lượt kiểm trước bản sửa cũng có lỗi mã hóa tiếng Việt của PowerShell, đã chạy script UTF-8 trên đĩa. Không phát hiện finding sản phẩm khác trong các mẫu kiểm. Log local: P07-integrated-final-unittest-retry.log, P07-integrated-final-chrome.log, P07-integrated-final-chrome-retry.log, P07-integrated-final-precision-chrome.log. Các ảnh, script, log và hồ sơ agent không công bố.

## Tái lập D34 trên bản công bố eb5970e — review bổ sung

Reviewer phát hiện script PM local ở dòng 176 của bản trước chỉ thực hiện kiểm precision/reload nhưng thông báo tổng kết còn ghi cứng 10 layout và fault recovery. Đây là lỗi kịch bản/báo cáo kiểm thử, không phải lỗi thuật toán. Không dùng dòng tổng kết đó để suy ra các assertion chưa chạy. Log D34 `P07-integrated-final-chrome-retry.log` vẫn có 10 dòng layout sau assertion, lỗi CSV xóa kết quả cũ và lượt tư vấn phục hồi; log precision riêng có các ca cân nặng. Giữ nguyên bằng chứng lịch sử và quyết định D34.

PM khôi phục toàn bộ kịch bản trong script kiểm chứng độc lập do PM sở hữu; không sửa test hoặc mã sản phẩm của Codex. Script lấy nguyên Git archive từ commit chỉ định, ghi SHA-256 và tiền tố bằng chứng riêng, không chép working tree. Chỉ thêm quan sát sau khi assertion đạt, đòi đúng tập layout/fault/boundary trước tổng kết, từ chối `-O` để không bỏ assertion. Đối chiếu đếm log thực tế, hash sáu file archive (so nội dung với Git blob sau chuẩn hóa CRLF/LF), hash script, và thử `-O` đều PASS. Không sửa các log D34.

| Kiểm chứng độc lập trên eb5970e | Kết quả |
|---|---|
| Regression toàn bộ trên archive eb5970e | PASS, 51/51 phương thức trong 202,832 giây, exit 0; giữ nguyên toàn bộ 51 test, gồm 5 AppTest và hồi quy P07-UI-BUG-01. Không dùng log D34 thay cho lần chạy này. |
| Chrome 158.0.8127.108, một lượt đầy đủ | PASS, exit 0, 74,563 giây; 18 quan sát trạng thái theo oracle (có lặp để kiểm cách ly phiên/reload), 7 lượt trace. Kiểm chính xác bốn input, số đạt, ID, điểm và thứ hạng; hai context, bốn nhu cầu, ba workload. |
| Layout và theme | 10/10 PASS: 320, 420, 677, 980, 1380 px ở mỗi theme; không tràn ngang vùng chính/cột, màu đúng theme, thẻ xếp dọc ở 320/420 và cùng hàng ở 1380 px. |
| Fault recovery | 2/2 PASS: CSV mất precision và tệp CSV bị thiếu. Cả hai hiển thị lỗi, xóa metric/expander cũ, không lộ traceback; phục hồi dữ liệu và rerun đúng oracle. Chỉ thao tác trên archive tạm. |
| Giá trị biên | 5/5 PASS: 1.1500000000000001 > 1.15 kg bị loại, 1.1499999999999997 < 1.15 kg đạt, 1.15 kg đạt tại giới hạn; giá 18.000.001 VND bị loại và 17.999.999 VND đạt tại 18 triệu. Kiểm nội dung thẻ/lý do chính xác, không chỉ số lượng đạt. |
| Kiểm báo cáo PASS | PASS: đếm 18 dòng trạng thái, 10 layout, 2 fault recovery và danh sách đủ 5 boundary khớp tổng kết; script chạy với `-O` dừng nonzero trước Chrome, không in FINAL CHROME PASS. |

Tái lập tại máy có hồ sơ local: `python -B -X utf8 .agent/P07-integrated-final-browser.py eb5970e <python-venv>` (Python runner có Playwright, NumPy, Chrome cài sẵn; app-python có requirements và SWI-Prolog trên PATH). Không cần cài lại dependency đã chứng minh ở B07. Log local `P07-D35-20261214-125855-chrome.log`, SHA-256 `10cc74b2892a2eb3de15eba6eaeb2416dcb915db2e48b9b55eeeb66653a451b0`; script SHA-256 `5a6b5e01f37cbf34b91815f0a2261cded7458290dc2340e1535775831908b1a4`. Ảnh và server log có tiền tố `P07-repro-eb5970e-20261214-125857`; server do PM tạo đã đóng. Không có finding sản phẩm mới trong mẫu này.

Log regression local `P07-D35-20261214-125855-unittest.log`, SHA-256 `bae75ffe9699cb04291e6b0436e364644c5440db5fb2f2233635e99a26ec9c20`. Hai lệnh chạy tuần tự từ archive riêng của cùng commit trả exit 0/0. Không đổi mã nguồn/test/CSS/config/dataset/requirements ở lượt bổ sung; không cần assignment sửa sản phẩm mới cho Codex. B07 và phạm vi năm chương VKU kế thừa bằng chứng đã xác minh, không mở lại.
