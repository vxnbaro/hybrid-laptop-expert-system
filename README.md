# Hệ chuyên gia lai tư vấn laptop

Ứng dụng Streamlit lọc **24 laptop giả lập** bằng luật Prolog, sau đó dùng logic mờ để xếp hạng tối đa ba máy phù hợp. Mỗi đề xuất đi kèm các điều kiện đã đạt và cách tính điểm. Bạn cũng có thể xem lý do từng máy bị loại.

Giá, pin và hiệu năng chỉ phục vụ đồ án. Điểm phù hợp trên thang 100 không phải xác suất hay khuyến nghị mua hàng.

## Chạy demo

Mở terminal tại thư mục gốc. Cần Python và SWI-Prolog. Đảm bảo cả hai lệnh `python` và `swipl` đều gọi được trong cùng terminal vì Prolog gọi lại Python để đọc CSV.

Nếu chưa có môi trường riêng, tạo và kích hoạt trong PowerShell trên Windows.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Chạy ứng dụng trên cổng trống, ví dụ 8606.

```powershell
python -B -m streamlit run app.py --server.address=127.0.0.1 --server.port=8606 --server.headless=true --browser.gatherUsageStats=false
```

Mở [giao diện cục bộ](http://127.0.0.1:8606). Chọn mục đích, ngân sách, trọng lượng tối đa và cường độ tác vụ trong khung **Tư vấn laptop nhanh**. Kết quả tự cập nhật. Chọn **Xem laptop phù hợp** để đến danh sách đề xuất hoặc **Giải thích** để xem từng bước. Dừng phiên của mình bằng Ctrl+C.

## Ba tình huống để trình diễn

| Mục đích | Ngân sách | Tối đa | Tải | Kết quả kỳ vọng |
|---|---:|---:|---|---|
| Lập trình, mặc định | 26 triệu | 1,60 kg | Nặng | 9 máy đạt. SYN-011, SYN-012, SYN-021 cùng 67,17 điểm |
| Chơi game | 17 triệu | 2,15 kg | Nặng | Chỉ SYN-014 đạt, 52,06 điểm |
| Chơi game | 17 triệu | 2,10 kg | Nặng | Không có máy đạt. Mở danh sách lý do loại |

Để xem ảnh hưởng của tải, chọn lập trình, 20 triệu và 1,85 kg. Ở tải Nhẹ, SYN-010 xếp trên SYN-016. Ở tải Nặng, thứ tự đảo lại. Hai máy vẫn đáp ứng cùng các điều kiện bắt buộc.

## Luồng tư vấn

```mermaid
flowchart TD
    UI["Streamlit · app.py"] --> API["recommendation.py"]
    API -->|JSON| FC["inference_engine.pl · Suy diễn tiến"]
    CSV["data/laptops.csv"] --> Reader["read_facts.py + validate_dataset.py"]
    Reader --> KB["knowledge_base.pl · Dữ kiện và luật"]
    KB --> FC
    FC -->|Máy đủ điều kiện| Fuzzy["fuzzy_suitability.py · MIN, MAX, centroid"]
    Fuzzy --> Rank["recommendation.py · Xếp hạng"]
    Rank --> Result["app.py · Đề xuất và giải thích"]
    FC -->|Vết suy diễn và lý do loại| Result
    Fuzzy -->|Mức thuộc và luật kích hoạt| Result
```

Ngân sách và giới hạn trọng lượng là điều kiện bắt buộc. Mỗi mục đích có thêm yêu cầu cấu hình riêng. Chỉ máy đạt mới được chấm theo hiệu năng, trọng lượng và pin. Cường độ tác vụ chọn nhóm luật mờ. Giá không tham gia tính điểm. Khi điểm gốc bằng nhau, ID tăng dần quyết định thứ tự.

## Kiểm tra tại thư mục gốc

```powershell
python -B src/validate_dataset.py
swipl -q -s src/knowledge_base.pl -g "load_facts(F),length(F,N),writeln(N)" -t halt
python -B -m unittest discover -s tests -v
```

Hai lệnh đầu lần lượt cho `rows=24 issues=0` và `24`. Bộ [kiểm thử](tests/) bao gồm Streamlit AppTest. Môi trường đã kiểm chứng trên Windows dùng Python 3.12.10, SWI-Prolog 10.1.13, Streamlit 1.68.0, scikit-fuzzy 0.5.0, NumPy 2.5.5, SciPy 1.18.1 và NetworkX 3.7. [requirements.txt](requirements.txt) liệt kê gói cần thiết, không khóa phiên bản.

## Đọc mã và tài liệu

| Giai đoạn | Mã nguồn và dữ liệu | Tài liệu |
|---|---|---|
| P02 · Thu thập tri thức | [CSV](data/laptops.csv), [kiểm tra dữ liệu](src/validate_dataset.py) | [Nguồn](docs/P02-Knowledge-Acquisition/01-Knowledge-Sources.md) · [Từ điển dữ liệu](docs/P02-Knowledge-Acquisition/04-Data-Dictionary.md) |
| P03 · Biểu diễn tri thức | [Knowledge Base](src/knowledge_base.pl), [nạp dữ kiện](src/read_facts.py) | [Truy vấn và 15 mục tri thức](docs/P03-Knowledge-Representation/02-Knowledge-Base.md) |
| P04 · Suy diễn tiến | [Inference Engine](src/inference_engine.pl) | [Luật, bộ nhớ làm việc và JSON API](docs/P04-Inference-Engine/01-Inference-Engine.md) |
| P05 · Logic mờ | [Bộ mờ](src/fuzzy_suitability.py), [điều phối và xếp hạng](src/recommendation.py) | [81 luật mờ](docs/P05-Fuzzy-Logic/01-Fuzzy-Design.md) · [API Python](docs/P05-Fuzzy-Logic/02-Hybrid-Integration.md) |
| P06 · Giao diện | [Ứng dụng](app.py) | [Demo](docs/P06-Application/01-Application.md) · [Giải thích](docs/P06-Application/02-Explanation-System.md) · [Kiểm thử](docs/P06-Application/03-Application-Validation.md) |
| P07 · Kiểm chứng | [Hồi quy hệ thống](tests/test_system.py) | [Ma trận ca kiểm](docs/P07-Verification-Validation/01-Test-Cases.md) · [Kết quả](docs/P07-Verification-Validation/02-Test-Results.md) · [Đánh giá](docs/P07-Verification-Validation/03-System-Evaluation.md) · [Hồ sơ nghiệm thu](docs/P07-Verification-Validation/04-Final-Acceptance.md) |

Các tài liệu theo giai đoạn ghi nhận trạng thái tại thời điểm kiểm chứng. Một số liên kết giáo trình VKU trỏ tới PDF bên ngoài repo. Ứng dụng không cần PDF để chạy.
