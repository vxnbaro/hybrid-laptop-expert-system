# P07 · Hồ sơ nghiệm thu cuối cùng

**Trạng thái hiện hành: ACCEPTED — D34 và D35, phiên bản tích hợp cuối đã tái lập.** Quyết định và bằng chứng bổ sung ở cuối tài liệu. Các trạng thái PARTIAL/BLOCKED bên dưới thuộc các lượt lịch sử, không phải cổng còn mở.

**Trạng thái Codex: PARTIAL.** Hai finding và các biến thể đã tái lập có kiểm hồi quy trên mốc `09464cbebab84730401bec5c129ccd00597126a1` và trên bản sửa. Project Manager thực hiện review và quyết định nghiệm thu.

| Cổng kiểm tra | Trạng thái ứng viên | Bằng chứng đối chiếu |
|---|---|---|
| Hai finding và biến thể đã tái lập | PASS | 4/4 hồi quy mới, gồm CSV sát giới hạn, phản hồi mâu thuẫn và hiệu năng synthetic. |
| Baseline 46 phương thức, giữ nguyên test | PARTIAL | 40/46 đạt. Sáu phương thức baseline gặp 12 lỗi quyền thư mục tạm. |
| Luật cứng, vết và xếp hạng theo oracle độc lập | PASS | So facts, eligibility, reasons, Working Memory, thứ tự, mức thuộc, luật, centroid và top trong tập mẫu P07. |
| Git archive, venv D18, CWD Unicode và xử lý lỗi | PASS | Diff nguồn đã áp và rà lại, validator 24/0, SWI 24 facts, pip check và các ca lỗi đã chạy. |
| Chrome thật trên bản ứng viên | BLOCKED | Named pipe Playwright bị từ chối quyền trước khi Chrome chạy. |
| Cài mới dependency | NOT_TESTED | Bằng chứng cài đặt giới hạn ở venv D18 đã có. |
| Đối chiếu giáo trình và giới hạn sử dụng | PASS | Năm PDF VKU đã đọc trực tiếp theo trang. Thẩm định bằng chuyên gia và người dùng thật chưa thực hiện. |

Bản bàn giao gồm ba tệp nguồn sửa lỗi, một tệp hồi quy, liên kết README và bốn tài liệu P07. Repo đang có thay đổi giao diện riêng ở `assets/style.css` và `.streamlit/config.toml`. Archive của P07 dùng cả hai tệp này ở baseline D31. Hồ sơ local, ảnh học tập và log kiểm thử nằm ngoài bộ tài liệu có thể công bố.

PM có thể dùng [ma trận ca kiểm](01-Test-Cases.md), [kết quả](02-Test-Results.md) và [đánh giá hệ thống](03-System-Evaluation.md) để đối chiếu. Các cổng còn thiếu bằng chứng runtime là sáu phương thức baseline có lỗi quyền và phiên Chrome đầu cuối. Phạm vi đánh giá là nguyên mẫu học thuật dùng dữ liệu mô phỏng.

## Quyết định Project Manager — D33, 14/12/2026

**ACCEPTED trong phạm vi Rapid Prototype trên môi trường đã kiểm chứng.** PM đóng hai cổng runtime còn thiếu của lượt Codex bằng kiểm thử độc lập trên Git archive 09464cb với đúng ba module sửa lỗi và tệp hồi quy cuối cùng, không dùng CSS hoặc cấu hình Streamlit đang thay đổi ngoài phạm vi. Không thay đổi các bài baseline để vượt lỗi quyền.

| Cổng cuối | Trạng thái PM | Bằng chứng |
|---|---|---|
| Bộ unittest đầy đủ | PASS | 50/50, 237,848 giây, exit 0; 46 bài cũ và 4 bài mới. |
| Chrome đầu cuối trên bản sửa | PASS | Chrome 158, hai context, 1280×902 và 375×824, sáng/tối; 13 lượt đối chiếu trạng thái; thay giá/cân nặng sát biên, workload, giải thích, reload, không tràn ngang; exit 0. |
| Bốn lỗi và biến thể | PASS | PM kiểm trực tiếp giá trị thập phân sát ngưỡng, giá có 4.400 số 0 đầu, bằng chứng pass giả RAM/SSD/giá/cân nặng và điểm hiệu năng sai cặp CPU/GPU. |
| Kiểm chứng dữ liệu và suy diễn | PASS | PM trước sửa: 75 phiên/1.800 phân loại/8.088 điều kiện; 432 ca fuzzy và 12 phiên xếp hạng trên archive độc lập. Codex trên bản sửa: 69 phiên/1.656 phân loại/7.320 phép kiểm, 375 ca fuzzy, đủ 81 luật. |
| Checkout độc lập và môi trường D18 | PASS | pip check, validator 24/0, SWI 24 facts, API và Chrome chạy từ archive, đường dẫn Unicode và khác CWD. |
| Cài dependency mới hoàn toàn | BLOCKED | PM thử venv tạm và pip install từ PyPI chính thức; quá thời hạn 180 giây. Không xác nhận cài mới thành công. |
| Chuyên gia thực tế, người dùng thật, thiết bị thật, tải lớn | NOT_TESTED | Không thuộc bằng chứng nguyên mẫu hiện có. |

Kết luận giới hạn: chấp nhận bản demo đã kiểm trên Windows, Python 3.12.10 và venv D18. Không suy ra toàn bộ miền đầu vào đều đúng, dữ liệu thị trường đã xác thực, hệ thống hết lỗi hoặc sẵn sàng production. Giữ nguyên 24 facts synthetic, 7 luật cứng, 81 luật mờ, kiến trúc P03–P06 và giao diện baseline D31. Các sửa UI riêng cần nghiệm thu riêng.

Danh sách công bố theo D20: README, ba module sửa lỗi, tests/test_system.py và bốn tài liệu P07. Log, ảnh, các PDF gốc, thư mục học tập và harness local không công bố. Bằng chứng PM local: .agent/P07-PM-final-unittest.log, .agent/P07-PM-candidate-regression.log và .agent/P07-PM-candidate-chrome.log.

## Quyết định Project Manager — D34, 14/12/2026

**TASK-UI-01 và phiên bản tích hợp P07: ACCEPTED** trong phạm vi Rapid Prototype. Không mở lại các nội dung đã được D33 chứng minh. Baseline bd24ed9 cộng CSS mới và bản sửa formatter trọng lượng đã kiểm thử độc lập.

| Cổng còn lại | Trạng thái | Bằng chứng |
|---|---|---|
| B07 · cài mới dependency | PASS · CLOSED | Venv mới Python 3.12.10; uv online PyPI exit 0; pip check, validator 24/0, SWI 24 facts, API mặc định và Streamlit health PASS. Không đổi requirements. |
| P07-UI-BUG-01 | PASS | Codex tái lập 2 subtest FAIL trước sửa, 3/3 PASS sau sửa; PM kiểm Chrome cả hai phía và đúng ngưỡng. Giữ độ chính xác ở card và lý do. |
| Toàn bộ hồi quy trên bản tích hợp | PASS | 51/51, 499,789 giây, exit 0. Lượt Codex 45/51 do quyền temp và lượt PM đồng thời timeout 420 giây là bằng chứng lịch sử, không phải PASS. |
| Chrome tích hợp, tương tác mới, lỗi và phục hồi | PASS | 22 lượt đối chiếu trạng thái thành công qua các lượt trên ứng viên, 10 quan sát responsive/theme, hai context, trace, reload, CSV lỗi và khôi phục. Lượt cuối kiểm phần còn thiếu exit 0. Xem chi tiết [kết quả](02-Test-Results.md). |
| Bảo toàn phạm vi và tài liệu | PASS | 4 input không đổi, 24 synthetic, KB/Prolog/fuzzy/requirements/config không đổi; bốn test AppTest cũ giữ nguyên, chỉ thêm hồi quy; 39 liên kết README/P07 hợp lệ. |
| Chuyên gia, người dùng cuối, thiết bị vật lý, screen reader, browser/OS khác, tải lớn | NOT_TESTED | Không suy rộng các mẫu Chrome Windows và venv mới sang mọi môi trường. |

PM chấp nhận bản demo sau khi kiểm đủ các cổng bổ sung. Không khẳng định hệ thống hết mọi lỗi, dữ liệu thị trường được thẩm định hoặc sẵn sàng thương mại. UI giữ Minimal Dashboard. Chỉ công bố app.py, assets/style.css, tests/test_application.py và bốn Markdown P07 theo D20. Không đưa các thư mục học tập, script/log/ảnh cục bộ hoặc Agent Harness vào Git.

## Quyết định Project Manager — D35, 14/12/2026

**ACCEPTED — đóng review khả năng tái lập D34 và xác nhận P07/TASK-UI-01 trên commit eb5970e.** Reviewer xác nhận dòng tổng kết script kiểm precision/reload cũ ghi cả ca layout/fault chưa chạy trong chính lượt đó. Kiểm lại log D34 xác nhận bằng chứng layout/fault đã có từ lượt trước; không dùng dòng tổng kết sai làm căn cứ. PM sửa script kiểm chứng độc lập local, giữ nguyên log lịch sử và khôi phục một lượt đầy đủ trên Git archive của bản công bố.

| Cổng bổ sung | Trạng thái | Bằng chứng |
|---|---|---|
| Review finding về script | PASS · CLOSED | Tổng kết đếm quan sát thành công thực tế, đối chiếu đủ tập ca bắt buộc; hash và log khớp; Python -O bị từ chối. |
| Regression 51 bài | PASS | 51/51, 202,832 giây, exit 0 trên archive eb5970e; không sửa test. |
| Chrome đầy đủ | PASS | Một lượt exit 0, 74,563 giây; 18 quan sát trạng thái, 10 layout, 2 fault recovery, 5 boundary, 7 trace; kiểm độc lập CSV và bảng luật. |
| P07-UI-BUG-01 và ca mới | PASS | Hai phía và đúng ngưỡng 1.15 kg; giá ±1 VND; CSV hỏng/thiếu và phục hồi; thẻ, kết luận và lời giải thích khớp. Không xác nhận thêm lỗi sản phẩm trong mẫu. |
| B07 và phạm vi học thuật | PASS (kế thừa) | Cài sạch uv/PyPI đã xác minh; giữ 4 input, 24 synthetic, 7 luật cứng, 81 luật mờ, kiến trúc và CSS, không đổi requirements. Không mở lại nội dung năm chương VKU đã kiểm chứng. |
| Thiết bị vật lý, browser/OS khác, chuyên gia/người dùng thật, tải lớn | NOT_TESTED | Giới hạn của Rapid Prototype như D34. |

Không còn cổng bắt buộc đang mở trong phạm vi đồ án. D35 chỉ cập nhật bốn tài liệu nghiệm thu đã công bố; không sửa mã sản phẩm hay hồi quy. Hồ sơ chạy lại, script PM và ảnh/log local giữ ngoài Git theo D20. Xem [kết quả và cách tái lập](02-Test-Results.md). Chấp nhận phiên bản demo đã kiểm trên Windows, không tuyên bố hết mọi lỗi hoặc đã thẩm định dữ liệu thị trường.
