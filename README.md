# Hệ chuyên gia lai tư vấn lựa chọn laptop

## P06 · Chạy ứng dụng hiện tại

Mở terminal ở gốc repo với Python có các thư viện trong `requirements.txt` và SWI-Prolog (`swipl`). Chọn cổng loopback còn trống được phép sử dụng, ví dụ 8606. Dừng phiên của mình bằng Ctrl+C.

```powershell
python -B -m streamlit run app.py --server.address=127.0.0.1 --server.port=8606 --server.headless=true --browser.gatherUsageStats=false
```

Mở [giao diện cục bộ](http://127.0.0.1:8606). Chọn mục đích, ngân sách, giới hạn trọng lượng và cường độ tác vụ. Mở **Giải thích kết quả** để xem điều kiện, luật và lý do loại. Giao diện gọi P05 trên 24 máy giả lập. Các phần mô tả giao diện cũ ở P05 và mục MVP bên dưới là hồ sơ lịch sử.

[Hướng dẫn demo](docs/P06-Application/01-Application.md) · [Cách đọc giải thích](docs/P06-Application/02-Explanation-System.md) · [Kiểm thử](docs/P06-Application/03-Application-Validation.md)

## P05 · Tư vấn qua Python

Chạy ở gốc repo với SWI-Prolog trên PATH và Python có NumPy, SciPy, scikit-fuzzy. Ví dụ lập trình, 20 triệu, tối đa 1.85 kg, tải Nặng.

```powershell
python -B -c "from src.recommendation import recommend; r=recommend('lap_trinh_ai',20,1.85,'heavy'); print(r['status'],r.get('error'),[(x['laptop_id'],x['score']) for x in r.get('recommendations',[])])"
python -B src/validate_dataset.py
python -B -m unittest discover -s tests
```

[Thiết kế](docs/P05-Fuzzy-Logic/01-Fuzzy-Design.md) · [API và vết chạy](docs/P05-Fuzzy-Logic/02-Hybrid-Integration.md) · [Kiểm chứng và giới hạn](docs/P05-Fuzzy-Logic/03-Fuzzy-Validation.md)

P04 chọn ứng viên trước khi P05 tính điểm trên dữ liệu tổng hợp. Giao diện Streamlit MVP chưa kết nối API này.

## P04 · Suy diễn tiến bằng SWI-Prolog

Chạy tại gốc dự án trong PowerShell. Lệnh đầu in số ứng viên mặc định (9). Lệnh sau xuất JSON gồm cả dữ kiện, vết suy diễn và lý do loại.

```powershell
swipl -q -s src/inference_engine.pl -g "infer(lap_trinh_ai,26,1.6,heavy,R),get_dict(eligible,R,E),length(E,N),writeln(N)" -t halt
'{"purpose":"gaming","budget":17,"max_weight":2.15,"workload":"heavy"}' | swipl -q -s src/inference_engine.pl -g infer_json -t halt
```

Xem [thuật toán và API](docs/P04-Inference-Engine/01-Inference-Engine.md) và [kết quả kiểm thử](docs/P04-Inference-Engine/02-Inference-Validation.md).

## P03 · Cơ sở tri thức cho dữ liệu giả lập

[Module Prolog](src/knowledge_p03.pl) đọc 24 máy từ [CSV](data/laptops.csv) qua [cầu đọc Python](src/read_facts.py) dùng validator P02. Cần lệnh `python` và `swipl` trong PATH. Từ thư mục gốc, kiểm tra bằng PowerShell:

```powershell
python -B src/validate_dataset.py
python -B -m unittest discover -s tests -v
swipl -q -s src/knowledge_p03.pl -g "load_facts(F),length(F,N),writeln(N)" -t halt
```

Lệnh cuối in 24. Xem [biểu diễn tri thức](docs/P03-Knowledge-Representation/01-Knowledge-Representation.md), [truy vấn và ma trận K001–K015](docs/P03-Knowledge-Representation/02-Knowledge-Base.md) và [kiểm chứng](docs/P03-Knowledge-Representation/03-Knowledge-Validation.md).

## Ứng dụng MVP

> **Hồ sơ lịch sử** · Phần dưới ghi lại MVP 12 máy. Để xem mã tương ứng, dùng mốc Git `e7e14a7`. Để chạy hệ 24 máy hiện tại, xem mục P06 ở đầu trang.

**Hybrid Laptop Expert System — MVP v1.0**

**Cấu trúc hiện hành:** P02 đã nghiệm thu ngày 14/12/2026. Bộ dữ liệu synthetic 24 máy tại `data/laptops.csv` phục vụ các phase tiếp theo, chưa thay thế 12 facts của MVP. Các mô tả kết quả và môi trường nghiệm thu MVP bên dưới là hồ sơ lịch sử; đường dẫn đã cập nhật theo TASK-REFACTOR-01.

Ứng dụng kết hợp logic mờ để xác định phân khúc cấu hình phù hợp với nhu cầu và luật chuyên gia để phân loại laptop. Người dùng thấy cả **vì sao một mẫu máy được đề xuất** và **vì sao một mẫu khác bị loại**.

MVP v1.0 đã được người dùng chấp nhận về chức năng ngày **11 tháng 12 năm 2026 (2026-12-11)**. Gói 01–03 đã nghiệm thu; Gói 04 đang thực hiện Nhóm 02 để áp dụng tài liệu. Nhóm 01 đã nghiệm thu; Nhóm 02 chưa nghiệm thu.

## 1. Phạm vi và chức năng

- Tư vấn theo ngân sách, giới hạn trọng lượng, cường độ tác vụ và một trong bốn mục đích: Văn phòng/Học tập, Lập trình/AI, Đồ họa/Dựng phim, Gaming.
- Tính điểm giải mờ, bốn mức thuộc và phân khúc ưu thế.
- Phân loại 12 mẫu laptop thành nhóm được đề xuất và nhóm bị loại.
- Hiển thị thông số, vết suy diễn của máy phù hợp và lý do đầu tiên khiến mỗi máy bị loại.
- Vẫn hiển thị lý do loại trừ khi không có đề xuất. Phân biệt trường hợp đó với lỗi gọi SWI-Prolog hoặc lỗi dữ liệu trả về.

Giá và thông số là **dữ kiện của đồ án**, không phải giá bán hoặc cấu hình thị trường đã được xác minh. Ứng dụng không sử dụng MySQL, XAMPP hay `pyswip`.

## 2. Kiến trúc

```text
User Input
  → Streamlit
  → Fuzzy Inference Engine
  → Fuzzy Score / Memberships / Tier
  → Python subprocess
  → SWI-Prolog Inference Engine
  → RESULT / REJECT
  → Python Parser
  → Streamlit Results & Explainability
```

Fuzzy nhận **ngân sách, giới hạn trọng lượng và workload**, dùng hệ suy diễn kiểu Mamdani với **9 luật**, một biến đầu ra và phương pháp centroid theo mặc định thư viện của cấu hình đã nghiệm thu. Mã không đặt phương pháp giải mờ tường minh. Mục đích sử dụng **không phải** đầu vào Fuzzy; Python chuyển mục đích cùng ngân sách, giới hạn trọng lượng và tier sang Prolog.

Prolog kiểm tra mục đích, ngân sách, trọng lượng, phần cứng và phân khúc. Giá và trọng lượng **bằng ngưỡng** vẫn đạt. Đồ họa và Gaming có thể được xét cho truy vấn AI, không xét chéo theo chiều ngược lại. Tier trùng hoặc lệch đúng một bậc được chấp nhận nếu các luật khác đạt; lệch từ hai bậc thì không.

| Nhánh phần cứng | Điều kiện |
|---|---|
| `HR3_VP` | RAM ≥ 8 GB. |
| `HR3_AI_COBAN` | Tier Phổ thông/Tầm trung, RAM ≥ 16 GB; không bắt buộc GPU rời. |
| `HR3_AI_NANG` | Tier Hiệu năng cao/Chuyên nghiệp, RAM ≥ 16 GB và GPU rời theo KB. |
| `HR3_DOHOA` | RAM ≥ 16 GB, GPU rời và màn 100% sRGB. |
| `HR3_GAMING` | RAM ≥ 16 GB và GPU rời; không bắt buộc màn 100% sRGB. |

## 3. Cấu trúc project

Chạy từ thư mục gốc của repository.

| File hoặc thư mục | Vai trò |
|---|---|
| `app.py` — 148 dòng | Streamlit, điều phối Fuzzy–Prolog, phân tích đầu ra và hiển thị giải thích. |
| `src/knowledge_base.pl` — 130 dòng | 12 facts `laptop/9` (`l01`–`l12`), luật suy diễn và xuất `RESULT`/`REJECT`. |
| `src/fuzzy_module.py` — 75 dòng | Ba đầu vào, một đầu ra, chín luật mờ, bốn phân khúc. |
| `src/validate_dataset.py` | Validator chỉ đọc dữ liệu P02. |
| `data/laptops.csv` | 24 cấu hình synthetic đã nghiệm thu P02. |
| `tests/test_dataset.py` | Kiểm thử P02, độc lập với ứng dụng MVP. |
| `requirements.txt` — 5 dòng | Khai báo các gói Python. |
| `docs/P02-Knowledge-Acquisition/` | Năm tài liệu tri thức, từ điển và kiểm chứng P02. |
| `docs/history/` | TEST_REPORT.md và project_context_handoff.md nguyên bản; các đường dẫn cũ bên trong phản ánh thời điểm nghiệm thu MVP. |

Kiểm chứng dataset từ gốc repository (Python standard library):

```powershell
python -B src/validate_dataset.py
python -B -m unittest discover -s tests -v
```

## 4. Môi trường và cài đặt

**Máy đã nghiệm thu:** Windows, Python **3.14.2**, SWI-Prolog **11.0.0** có lệnh `swipl` trong PATH; đã có `streamlit`, `scikit-fuzzy`, `numpy`, `scipy`, `networkx`. Không cần cài lại gói, nâng cấp Python, khởi tạo virtual environment hoặc dùng VS Code/Cline để demo.

**Máy mới:** Chuẩn bị Python và SWI-Prolog, ưu tiên đối chiếu phiên bản với máy đã nghiệm thu. Đảm bảo `python` và `swipl` gọi được từ Windows PowerShell và giữ nguyên cấu trúc repository khi sao chép. Từ thư mục project, dùng hướng dẫn cài dưới đây **chỉ khi được phép cài đặt trên máy mới**:

```powershell
python -m pip install -r requirements.txt
```

Các gói chưa ghim phiên bản; không bảo đảm máy mới tương thích trước khi kiểm tra. Môi trường cô lập có thể giúp tái lập trong tương lai, nhưng không phải bước thay đổi máy demo hiện tại. Lệnh cài đặt chỉ là hướng dẫn và không được thực thi trong Nhóm 02.

## 5. Khởi chạy khi đi thi — Windows PowerShell

**A. Streamlit đang chạy:** Chỉ mở <http://127.0.0.1:8502> và xác nhận tiêu đề **Hệ chuyên gia lai tư vấn lựa chọn laptop**. Không mở thêm tiến trình.

**B. Streamlit chưa chạy:** Mở **Windows PowerShell độc lập tại thư mục gốc repository**. Khối dưới đây kiểm tra thư mục, các file cần thiết, Python **3.14.2**, SWI-Prolog **11.0.0**, khả năng tìm thấy các gói và cổng 8502. Đối chiếu phiên bản với baseline không có nghĩa mọi phiên bản khác đều lỗi. Nếu cổng bận, xác định ứng dụng hiện tại trong trình duyệt. Nếu không xác định được, báo người vận hành; không tự dừng tiến trình, giải phóng cổng, sửa PATH, cài package, đổi sang 8501 hoặc tác động CHURN AI.

Khối tiền kiểm sử dụng ASCII here-string truyền mã Python qua stdin để tránh rủi ro truyền dấu nháy lồng nhau qua đối số native trên Windows PowerShell 5.1.

Khối tiền kiểm được rà soát tĩnh, chưa được thực thi toàn bộ.

Việc tìm thấy dependency bằng `find_spec()` không bảo đảm mọi module có thể import và hoạt động bình thường.

Lệnh khởi chạy Streamlit đã có bằng chứng thực thi lịch sử.

```powershell
& {
    $ErrorActionPreference = 'Stop'

    $root = (Get-Location).ProviderPath

    if (-not (Test-Path -LiteralPath $root -PathType Container)) {
        Write-Output "BLOCKED: Khong tim thay workspace $root"
        return
    }

    Push-Location -LiteralPath $root

    try {
        if ((Get-Location).ProviderPath -ne $root) {
            Write-Output 'BLOCKED: Sai workspace'
            return
        }

        foreach ($name in 'app.py','src/knowledge_base.pl','src/fuzzy_module.py','src/__init__.py','requirements.txt') {
            $path = Join-Path $root $name

            if (-not (Test-Path -LiteralPath $path -PathType Leaf)) {
                Write-Output "BLOCKED: Thieu $name"
                return
            }
        }

        $py = Get-Command python -CommandType Application -ErrorAction SilentlyContinue |
            Select-Object -First 1

        $pl = Get-Command swipl -CommandType Application -ErrorAction SilentlyContinue |
            Select-Object -First 1

        if (-not $py -or -not $pl) {
            Write-Output 'BLOCKED: Khong tim thay python hoac swipl'
            return
        }

        $pythonCheck = @'
import sys
import importlib.util as u

print("Python:", sys.version.split()[0])

modules = ("streamlit", "skfuzzy", "numpy", "scipy", "networkx")
missing = [m for m in modules if u.find_spec(m) is None]

print("Missing dependencies:", missing)

sys.exit(0 if sys.version_info[:3] == (3, 14, 2) and not missing else 2)
'@

        $pythonCheck | & $py.Source -B -

        $pythonExitCode = $LASTEXITCODE

        if ($pythonExitCode -ne 0) {
            Write-Output 'BLOCKED: Kiem tra Python va dependency'
            return
        }

        $prologVersion = & $pl.Source --version
        $prologExitCode = $LASTEXITCODE

        Write-Output $prologVersion

        if ($prologExitCode -ne 0) {
            Write-Output 'BLOCKED: Khong chay duoc swipl'
            return
        }

        if (($prologVersion -join ' ') -notmatch '\b11\.0\.0\b') {
            Write-Output 'BLOCKED: SWI-Prolog khong khop baseline 11.0.0'
            return
        }

        $listeners = [System.Net.NetworkInformation.IPGlobalProperties]::GetIPGlobalProperties().GetActiveTcpListeners()

        if (@($listeners | Where-Object { $_.Port -eq 8502 }).Count -gt 0) {
            Write-Output 'BLOCKED: Cong 8502 dang duoc su dung'
            Write-Output 'Kiem tra http://127.0.0.1:8502'
            Write-Output 'Khong tu dung tien trinh hoac doi cong'
            return
        }

        Write-Output 'PREFLIGHT=PASS'
        Write-Output 'STARTING HYBRID LAPTOP EXPERT SYSTEM'
        Write-Output 'URL=http://127.0.0.1:8502'

        python -B -m streamlit run app.py --server.address=127.0.0.1 --server.port=8502 --server.headless=true --server.fileWatcherType=none --server.runOnSave=false --server.baseUrlPath="" --browser.serverAddress=127.0.0.1 --browser.serverPort=8502 --browser.gatherUsageStats=false

    } finally {
        Pop-Location
    }
}
```

Khi server báo lắng nghe, mở <http://127.0.0.1:8502> và giữ PowerShell phục vụ ứng dụng. Cổng chỉ được xác nhận rảnh tại thời điểm tiền kiểm; nếu server báo lỗi bind, ghi nhận và báo người vận hành, không tự chạy lại hoặc chuyển cổng.

## 6. Sử dụng và đọc kết quả

| Widget | Phạm vi | Mặc định |
|---|---|---|
| Mục đích chính | Văn phòng/Học tập, Lập trình/AI, Đồ họa/Dựng phim, Gaming | Lập trình/AI |
| Ngân sách tối đa | 10–50 triệu đồng; bước 0.5 | 26.0 triệu |
| Trọng lượng tối đa | 1.0–2.8 kg; bước 0.05 | 1.60 kg |
| Cường độ tác vụ | Nhẹ / Vừa / Nặng | Nặng |

Giao diện D18 dùng ba lựa chọn thay thanh trượt. Fuzzy MVP vẫn nhận giá trị đại diện 3.0 / 5.5 / 8.0 tương ứng; không đổi luật và hàm thuộc. Các giá trị workload dạng số trong hồ sơ kiểm thử lịch sử là đầu vào nội bộ.

**Fuzzy Score** là điểm cấu hình giải mờ trên thang 0–100, không phải xác suất, độ chính xác hay điểm chất lượng của từng laptop. Điểm được làm tròn trước khi nội suy mức thuộc ở bốn phân khúc: `pho_thong`, `tam_trung`, `hieu_nang_cao`, `chuyen_nghiep`. Hệ thống chọn tier có mức thuộc cao nhất sau làm tròn. Các mức thuộc không phải xác suất và không cần cộng thành 1.

**Trace** của máy phù hợp liệt kê các điều kiện đã đạt: HR1, HR2, nhánh HR3, Purpose trực tiếp hoặc xét chéo, và tương thích tier. Đây không phải nhật ký tuần tự của mọi phép suy diễn. **Reason** chỉ hiển thị vi phạm đầu tiên theo thứ tự **Purpose → HR1 → HR2 → HR3 → R_FUZZY**. Mở **Xem lý do loại trừ các mẫu máy khác** để đọc đầy đủ, kể cả khi không có đề xuất.

## 7. Kịch bản demo ngắn

Dùng các ca đã PASS trước D18; điểm dưới đây là kết quả lịch sử, không phải phép đo mới. Khi thao tác trên giao diện hiện hành, chọn Nhẹ thay workload 3 hoặc Nặng thay workload 8.

| Demo | Mục đích / ngân sách / kg / workload | Score / tier | Kết quả và nội dung minh họa |
|---|---|---|---|
| GUI-A | AI / 26 / 1.60 / 8 | 81.11 / Hiệu năng cao | `l06`; mở trace AI nặng. |
| GUI-B | AI / 26 / 1.80 / 8 | 81.11 / Hiệu năng cao | `l06`, `l08`; minh họa thay đổi HR2 và Đồ họa → AI. |
| FQG03 | AI / 19.5 / 2.10 / 3 | 45.00 / Tầm trung | `l05`, `l10`; AI cơ bản không bắt buộc GPU rời, và Gaming → AI. |
| GUI-C | AI / 10 / 1.60 / 8 | 71.67 / Hiệu năng cao | 0 đề xuất, 12 máy bị loại; mở expander để xem 4 Purpose và 8 HR1. |

Demo bổ sung: **FQG01** (Gaming, `l10`), **FQG02** (Đồ họa, `l08`), **FQG04-D** (tier Chuyên nghiệp, `l04`).

## 8. Xử lý sự cố

- **Không vào được cổng 8502:** Kiểm tra đúng địa chỉ, đọc startup output và xác định app đang phục vụ. Không khởi chạy trùng hoặc tự đổi cổng.
- **Thiếu `python`, `swipl` hoặc package:** Dừng và kiểm tra môi trường. Không nâng cấp/cài lại trên máy demo chỉ để thử khắc phục.
- **Có thông báo lỗi Prolog, UTF-8 hoặc giao thức:** Giữ nguyên thông báo để đối chiếu; không coi đó là kết quả “không có laptop phù hợp”.
- **Không có laptop phù hợp nhưng có lý do:** Đây là kết quả hợp lệ. Đọc Reason trước khi đổi ngân sách, trọng lượng hoặc nhu cầu.
- **Trang chờ lâu:** Subprocess chưa có timeout. Ghi lại đầu vào và thông báo quan sát được; không dừng tiến trình khác để xử lý.

## 9. Kiểm thử và giới hạn MVP

**PREVIOUSLY VERIFIED:** Hồi quy KB 2/2; backend TC01–TC10 10/10; tích hợp 3/3; mock 23/23; GUI01–GUI10 10/10; 15 ca GUI chính thức PASS. Trong 15 ca có **180 lượt phân loại của cùng 12 facts**, gồm **16 accepted và 164 rejected**. Riêng Gói 02 có **25/25 mục Trace** và **43/43 Reason** đạt đối chiếu. Các thống kê có phạm vi chồng lấn, không cộng thành một tổng số ca độc lập hay gọi là Accuracy.

**Giới hạn đã chấp nhận:** QG-01 xử lý lỗi Fuzzy chưa đầy đủ; QG-02 chưa có timeout; QG-03 parser không phát hiện mọi dòng bị thiếu; QG-06 coi stderr không rỗng là lỗi; QG-07 trace xét chéo phụ thuộc đặc tính facts hiện tại; QG-08 dependency chưa ghim; QG-09 dấu phân cách chưa có escape đầy đủ và mô tả HR3 phụ thuộc cấu hình tham chiếu. QG-04 và QG-05 đã được xử lý trong phạm vi FQG01–05. **FQG06–07: NOT EXECUTED** theo quyết định của người dùng. Không tuyên bố phủ hết miền Fuzzy, mọi ca âm HR3 hoặc code coverage 100%.

**SHA-256 theo byte lịch sử cuối Gói 02, 4/4 PASS; chưa tính lại sau Gói 03:**

| File | SHA-256 |
|---|---|
| `app.py` | `541f308050aaf72214267f2b7f9fddf6242a81e204f7fd26a3dcaec9c8829da7` |
| `knowledge_base.pl` | `bb49380e144b4b85cdf974bef00656fd3e2d8dab067351ea210c001468374ee7` |
| `fuzzy_module.py` | `c28a09a7bf38121d19b5b71e08b41701ae0b778ec53d0c5ef34626d3f825a867` |
| `requirements.txt` | `46ff4a7f58b1684cc53fc621f6e34a6981b109d7db098d3f5c4518f400d24f9c` |

Xem [TEST_REPORT.md](docs/history/TEST_REPORT.md) để đọc 15 ca đầy đủ, bằng chứng bao phủ và Issue Register.
