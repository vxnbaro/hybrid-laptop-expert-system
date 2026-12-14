# Context bàn giao — Hệ chuyên gia lai tư vấn lựa chọn laptop

**Tên tiếng Anh:** Hybrid Laptop Expert System  
**Project:** `hybrid-laptop-expert-system`  
**Workspace:** `D:\Hệ chuyên gia\hybrid-laptop-expert-system`  
**Phiên bản:** MVP v1.0 — **FUNCTIONALLY ACCEPTED**  
**Ngày nghiệm thu:** 11 tháng 12 năm 2026 (2026-12-11).

Đây là ngữ cảnh để tiếp tục đúng project trong một phiên ChatGPT hoặc Cline mới, không tự cấp quyền hành động. Context này được xây dựng mới dựa trên toàn bộ bằng chứng nghiệm thu hiện có, theo quyết định của người dùng. Chưa đối chiếu được Context cũ; giới hạn này đã được người dùng chấp nhận. Tài liệu không thay thế file quy tắc.

## 1. Mục tiêu và trạng thái chức năng

Tư vấn laptop dựa trên ngân sách, trọng lượng, workload và mục đích. Hệ Fuzzy quyết định tier cấu hình; Prolog quyết định từng mẫu đạt hay loại. Streamlit hiển thị thông số, các điều kiện đã đạt và vi phạm đầu tiên. **Chức năng MVP đã chốt; không phát triển thêm tính năng.**

Phiên Streamlit hiện tại được người dùng thông báo đang phục vụ tại <http://127.0.0.1:8502>. Việc áp dụng tài liệu không kiểm tra lại, không dừng, không khởi chạy trùng và không thao tác cổng.

## 2. Kiến trúc, môi trường và file

```text
User Input → Streamlit → Fuzzy Inference Engine
→ Fuzzy Score / Memberships / Tier → Python subprocess
→ SWI-Prolog Inference Engine → RESULT / REJECT
→ Python Parser → Streamlit Results & Explainability
```

Môi trường **PREVIOUSLY VERIFIED**: Windows, Python **3.14.2**, SWI-Prolog **11.0.0** có trong PATH, Streamlit, Scikit-fuzzy, NumPy, SciPy, NetworkX. Các gói Python chưa ghim phiên bản; phiên bản cụ thể của từng gói chưa được xác minh trong tài liệu này. Không dùng `pyswip`, MySQL hoặc XAMPP. Giữ Python hiện tại trên máy demo; không tự chuyển sang virtual environment hoặc cài/nâng cấp gói.

| File tại workspace | Số dòng | Vai trò |
|---|---:|---|
| `app.py` | 148 | Giao diện Streamlit, `query_prolog()`, giao thức UTF-8, parser và giải thích. |
| `knowledge_base.pl` | 130 | 12 facts `laptop/9`, `l01`–`l12`; luật và giao thức CLI. |
| `fuzzy_module.py` | 75 | `_build_fuzzy_system()` và `evaluate_fuzzy()`; ba đầu vào, một đầu ra, chín luật. |
| `requirements.txt` | 5 | Danh sách gói Python: `streamlit`, `scikit-fuzzy`, `numpy`, `scipy`, `networkx`. |

## 3. Fuzzy, luật và Explainability

**Fuzzy:** Ngân sách 10–50 triệu, giới hạn trọng lượng 1.0–2.8 kg, workload 1–10. Suy diễn kiểu Mamdani, giải mờ centroid theo mặc định thư viện của cấu hình đã nghiệm thu; không đặt `defuzzify_method` tường minh trong mã. `evaluate_fuzzy()` làm tròn score, nội suy mức thuộc của score vào bốn tập đầu ra, làm tròn các mức thuộc rồi chọn tier có mức thuộc lớn nhất. Score không phải xác suất, độ chính xác hoặc điểm laptop; các memberships không cần cộng bằng 1. Tier gồm `pho_thong`, `tam_trung`, `hieu_nang_cao`, `chuyen_nghiep`. Mục đích chỉ truyền cho Prolog, không đi vào Fuzzy.

**Knowledge Base:** `laptop/9` lưu ID, tên, giá, trọng lượng, RAM, GPU, chuẩn màu màn hình, tier và mục đích. Các giá/con số là dữ kiện nội bộ, không phải thông số thị trường đã xác minh.

- `check_hard_rules/10`: HR1 giá ≤ ngân sách; HR2 trọng lượng ≤ giới hạn; HR3 gọi `check_hardware_rule/6`.
- `check_hardware_rule/6`: `HR3_VP` RAM ≥ 8 GB; `HR3_AI_COBAN` tier Phổ thông/Tầm trung và RAM ≥ 16 GB, không bắt buộc GPU rời; `HR3_AI_NANG` tier Hiệu năng cao/Chuyên nghiệp, RAM ≥ 16 GB và GPU rời theo KB; `HR3_DOHOA` RAM ≥ 16 GB, GPU rời, màn 100% sRGB; `HR3_GAMING` RAM ≥ 16 GB, GPU rời, không bắt buộc 100% sRGB.
- `match_purpose/3`: Khớp trực tiếp cho bốn mục đích `van_phong`, `lap_trinh_ai`, `do_hoa`, `gaming`. Chỉ xét chéo **Đồ họa → AI** và **Gaming → AI**, không có chiều ngược lại.
- `match_fuzzy_tier/3`: `R_FUZZY_EXACT` nếu trùng, `R_FUZZY_ADJ` nếu lệch đúng một bậc; từ hai bậc không tương thích.
- `recommend/12`: Trả mẫu thỏa tất cả điều kiện và Trace. Trace hiển thị HR1 → HR2 → HR3 → Purpose/Cross → Fuzzy; là danh sách điều kiện đã đạt, không phải nhật ký mọi phép suy diễn.
- `reject_reason/12`: Trả vi phạm đầu tiên theo **Purpose → HR1 → HR2 → HR3 → R_FUZZY**.
- `run_query/4`: Duyệt facts, xuất một bản ghi cho mỗi fact ở truy vấn hợp lệ; nếu không phân loại được thì báo `classification_inconsistency(ID)`.

```text
RESULT|ID|Ten|Gia|TrongLuong|RAM|GPU|MauSac|TraceStr
REJECT|ID|Ten|Gia|TrongLuong|Reason
```

`query_prolog()` trả `(accepted, rejected)`, nhận bản ghi xen kẽ, kiểm tra trường rỗng, kiểu dữ liệu và ID trùng. `RESULT` có 9 trường, `REJECT` có 6 trường; Trace tách bằng ` ; `. Giao diện giữ nguyên Reason trong expander, kể cả khi `accepted` rỗng. Bốn widget mặc định: AI, 26 triệu, 1.60 kg và workload 8.

## 4. Tiến độ và kết quả nghiệm thu

- **Gói 01 — COMPLETED AND ACCEPTED:** Nâng cấp Knowledge Base, bổ sung Negative Explainability. Hồi quy **2/2 PASS**. Ca 01 `26.0 / 1.6 / AI / hieu_nang_cao`: `l06`, 11 rejected; Purpose 4, HR1 4, HR2 3; `R_FUZZY_EXACT`. Ca 02 `26.0 / 1.8 / AI / chuyen_nghiep`: `l06`, 11 rejected; Purpose 4, HR1 4, HR2 1, HR3 1 (`l05`), R_FUZZY 1 (`l08`); `R_FUZZY_ADJ`.
- **Gói 02 — COMPLETED AND ACCEPTED:** Tích hợp Negative Explainability vào Streamlit. Backend **10/10**, tích hợp thật **3/3**, mock **23/23**. Ca thật thứ ba `10.0 / 1.6 / AI / hieu_nang_cao`: 0 accepted, 12 rejected, Purpose 4 và HR1 8. Ba ca thật: 36 bản ghi, 2 accepted, 34 rejected, UTF-8 đạt, exit code SWI-Prolog `0`, stderr rỗng. Bộ kiểm thử Python trả `0`. GUI01–GUI10 **10/10**, GUI-A–D **4/4**, bản ghi **48/48**, **25/25 mục Trace**, **43/43 Reason**. SHA-256 cuối Gói 02 **4/4 PASS**.
- **Gói 03 — COMPLETED AND ACCEPTED:** Nhóm 01 rà soát, Nhóm 02 FQG01–05 **11/11 bộ đầu vào PASS**, Nhóm 03 chốt chất lượng. **FQG06–07 NOT EXECUTED** theo quyết định người dùng. Không mở lại kiểm thử có điều kiện nếu không có yêu cầu mới.

## 5. Bảng 15 ca GUI — PREVIOUSLY VERIFIED

Budget: triệu đồng. Trọng lượng: kg. Workload: 1–10. Tất cả các ca dưới đây đã nghiệm thu PASS; mỗi ca phân loại đủ 12 facts.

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

**Tổng:** GUI-A–D: 48 lượt, 5 accepted, 43 rejected. FQG01–05: 132 lượt, 11 accepted, 121 rejected. Cả 15 ca: **180 lượt phân loại của 12 facts, 16 accepted, 164 rejected**. Không gọi số này là Accuracy, không cộng các nhóm kiểm chứng chồng lấn.

**Bao phủ đã xác nhận:** mục đích 4/4, nhánh dương HR3 5/5, tier Fuzzy 4/4, xét chéo 2/2 và nhóm Reason 5/5. GUI-D có `HR3_VP`; GUI-A/B và FQG05-B/C có `HR3_AI_NANG`; FQG01 có `HR3_GAMING`; FQG02 có `HR3_DOHOA`; FQG03 và FQG05-A có `HR3_AI_COBAN`. GUI-B cho Đồ họa → AI, FQG03 cho Gaming → AI. FQG04 kiểm tra đầu mút, FQG05 lấy mẫu vùng chồng lấn. Không suy rộng sang toàn miền, từng mức kích hoạt của chín luật Fuzzy, mọi ca âm HR3, code coverage 100%, không có lỗi hoặc toàn bộ tiêu chí giảng viên. Chi tiết phân bổ xem `D:\Hệ chuyên gia\hybrid-laptop-expert-system\TEST_REPORT.md`.

## 6. Baseline SHA-256 — chỉ dùng làm bằng chứng lịch sử

| File | SHA-256 theo byte cuối Gói 02 |
|---|---|
| `app.py` | `541f308050aaf72214267f2b7f9fddf6242a81e204f7fd26a3dcaec9c8829da7` |
| `knowledge_base.pl` | `bb49380e144b4b85cdf974bef00656fd3e2d8dab067351ea210c001468374ee7` |
| `fuzzy_module.py` | `c28a09a7bf38121d19b5b71e08b41701ae0b778ec53d0c5ef34626d3f825a867` |
| `requirements.txt` | `46ff4a7f58b1684cc53fc621f6e34a6981b109d7db098d3f5c4518f400d24f9c` |

Lịch sử: `TOTAL_FILES=4`, `PASSED=4`, `FAILED=0`, `UNVERIFIED=0`, `SOURCE_INTEGRITY=PASS`, `ALL_4_FILES_BYTE_IDENTICAL`. **Chưa tính lại sau Gói 03.** Đọc thấy nội dung phù hợp baseline không thay thế đối chiếu hash theo byte.

## 7. Issue Register và quyết định

| ID | Nội dung | Trạng thái |
|---|---|---|
| QG-01 | Chưa xử lý đầy đủ lỗi riêng của Fuzzy `compute`/output; chưa quan sát lỗi ở ca GUI hợp lệ. | **ACCEPTED LIMITATION** |
| QG-02 | Chưa có subprocess timeout. | **ACCEPTED LIMITATION** |
| QG-03 | Parser không phát hiện mọi dòng thiếu nếu phần còn lại hợp lệ. | **ACCEPTED LIMITATION** |
| QG-04 | Khoảng trống bằng chứng nhánh nghiệp vụ. | Đã xử lý qua **FQG01–03**, không phủ hết ca âm HR3. |
| QG-05 | Khoảng trống biên và vùng chồng lấn Fuzzy. | Đã xử lý qua **FQG04–05**, không phủ toàn miền. |
| QG-06 | Stderr khác rỗng được coi là lỗi. | **ACCEPTED LIMITATION** |
| QG-07 | `R_CROSS` có thể mô tả sai GPU nếu mở rộng facts Đồ họa/Gaming. | **ACCEPTED WITH CURRENT KNOWLEDGE BASE** |
| QG-08 | Dependency chưa ghim, chưa xác minh đầy đủ tái lập máy khác. | **ACCEPTED LIMITATION** |
| QG-09 | Giao thức dấu `\|` chưa escape đầy đủ, mô tả HR3 dùng cấu hình tham chiếu. | **ACCEPTED WITH CURRENT KNOWLEDGE BASE** |

Có **9 mục, 2 khoảng trống đã xử lý, 7 mục còn ghi nhận, 0 blocker P0/P1 đã xác nhận**. Không tự mở lại để sửa hoặc mở rộng kiến trúc.

## 8. Khởi chạy khi đi thi — Windows PowerShell

**A. Đang chạy:** Mở <http://127.0.0.1:8502>, kiểm tra đúng tiêu đề ứng dụng và không khởi chạy thêm. Không cần VS Code hay Cline.

**B. Chưa chạy:** Mở Windows PowerShell độc lập. Quy trình dưới đây kiểm tra đúng thư mục, bốn file, Python 3.14.2, SWI-Prolog 11.0.0, khả năng tìm thấy dependency và cổng 8502. Đối chiếu phiên bản với baseline không có nghĩa mọi phiên bản khác đều lỗi. Nếu cổng bận, kiểm tra trình duyệt có đúng app hay không; nếu không rõ, báo người dùng. Nếu tiền kiểm bị chặn, không giành cổng, không tự dừng tiến trình, sửa PATH, cài package, chuyển sang 8501 hoặc tác động CHURN AI.

Khối tiền kiểm sử dụng ASCII here-string truyền mã Python qua stdin để tránh rủi ro truyền dấu nháy lồng nhau qua đối số native trên Windows PowerShell 5.1.

Khối tiền kiểm được rà soát tĩnh, chưa được thực thi toàn bộ.

Việc tìm thấy dependency bằng `find_spec()` không bảo đảm mọi module có thể import và hoạt động bình thường.

Lệnh khởi chạy Streamlit đã có bằng chứng thực thi lịch sử.

```powershell
& {
    $ErrorActionPreference = 'Stop'

    $root = 'D:\Hệ chuyên gia\hybrid-laptop-expert-system'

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

        foreach ($name in 'app.py','knowledge_base.pl','fuzzy_module.py','requirements.txt') {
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

Khi server báo lắng nghe, giữ PowerShell mở và truy cập URL. Cổng rảnh lúc tiền kiểm không bảo đảm vẫn rảnh lúc bind. Nếu thiếu thành phần hoặc gặp lỗi bind, ghi nhận và báo người vận hành; không tự cài package, đổi cấu hình hoặc khởi chạy lại. Máy mới phải xác minh tương thích riêng vì dependency chưa ghim; không áp quy trình cài máy mới lên phiên demo đã nghiệm thu.

## 9. Kịch bản demo đã có bằng chứng

1. **GUI-A — AI nâng cao:** 26 triệu, 1.60 kg, workload 8 → 81.11, Hiệu năng cao, `l06`. Mở Trace.
2. **GUI-B — Nới trọng lượng:** 26 triệu, 1.80 kg, workload 8 → 81.11, Hiệu năng cao, `l06`, `l08`. Chỉ ra HR2 và Đồ họa → AI.
3. **FQG03 — AI cơ bản:** 19.5 triệu, 2.10 kg, workload 3 → 45.00, Tầm trung, `l05`, `l10`. Chỉ ra `HR3_AI_COBAN` và Gaming → AI.
4. **GUI-C — Không có đề xuất:** AI, 10 triệu, 1.60 kg, workload 8 → 71.67, Hiệu năng cao, 0 accepted, 12 rejected. Mở Negative Explainability.
5. **Bổ sung nếu cần:** FQG01 Gaming, FQG02 Đồ họa, FQG04-D tier Chuyên nghiệp; dùng đúng bộ đầu vào trong bảng.

## 10. Phối hợp AI–Cline và bảo vệ project

- **Người dùng** vận hành, phê duyệt phạm vi và quyết định nghiệm thu. **ChatGPT** phân tích, lập kế hoạch, soạn prompt, kiểm duyệt và hỗ trợ nghiệm thu. **Cline** đọc, phân tích, soạn nháp hoặc triển khai đúng quyền đã cấp.
- Bản quy tắc được ChatGPT tìm thấy trong thư viện ChatGPT có tên `HeChuyenGia_QuyTac_LamViec_AI_Cline(1).md`, **phiên bản 1.0 — 10/12/2026**. Đây là tên bản trong thư viện, không phải đường dẫn Windows đã xác minh. Không tạo lại hoặc sửa file quy tắc.
- Cline sử dụng **Act Mode**, với **Auto-approve: Read**. Khi gửi prompt, chỉ hướng dẫn sao chép, dán vào Cline rồi gửi; không mô phỏng giao diện nhập hoặc lựa chọn Plan/Act không cần thiết.
- Khi phù hợp, minh họa **🟢 Run Command** nếu lệnh đạt hoặc **🔴 Reject** nếu không đạt; khi kiểm duyệt nội dung lưu file, minh họa **🟢 Save** nếu đạt. Hướng dẫn người dùng nhấn nút thực tế trong Cline; minh họa không phải hành động đã thực hiện. Khi cần PowerShell, cung cấp toàn bộ mã trong một khối code.
- Áp dụng Think Before Coding, Simplicity First, Surgical Changes, Evidence-based Verification, Human-in-the-loop, tăng tốc có kiểm soát và MVP-first. Gom công việc trong phạm vi được duyệt, không xin lại quyền nghiệp vụ với thao tác đã duyệt, nhưng không bỏ qua cổng Save/Run thực tế. Quyền sửa file, thực thi lệnh, đổi môi trường hoặc tạo backup phải có phê duyệt phù hợp. Nếu baseline lệch hoặc thiếu bằng chứng, báo rõ và dừng khi cần; không tự sửa, hoàn tác hoặc chạy lại. Không mở rộng phần mềm đã nghiệm thu khi chưa có yêu cầu mới được duyệt.
- Chỉ tác động đúng project. Không thay đổi mã/dependency của MVP đã chốt, không chỉnh PATH, Python global, SWI-Prolog hoặc encoding, không thao tác CHURN AI/CustomerChurnPrediction, cổng 8501, MySQL84, XAMPP hay dùng `D3_PowerShell_Base64`. Không dừng phiên 8502 hoặc đóng Terminal đang phục vụ. Không chỉnh file quy tắc bằng Context này.
- Nhóm 01 đã nghiệm thu. Trong Nhóm 02 chỉ áp dụng và đọc lại ba tài liệu được duyệt. Lệnh trong tài liệu không phải phê duyệt thực thi; không tạo script, file log, backup, commit hoặc tag.

## 11. Trạng thái bàn giao và bước tiếp theo

```text
PACKAGE_01 = COMPLETED AND ACCEPTED
PACKAGE_02 = COMPLETED AND ACCEPTED
PACKAGE_03 = COMPLETED AND ACCEPTED

MVP_VERSION = v1.0
MVP_STATUS = FUNCTIONALLY ACCEPTED
MVP_ACCEPTANCE_DATE = 2026-12-11

PACKAGE_04 = IN PROGRESS
GROUP_01 = COMPLETED AND ACCEPTED
GROUP_02 = IN PROGRESS
GROUP_03 = NOT STARTED

PACKAGE_05 = NOT STARTED
PACKAGE_06 = NOT STARTED

DOCUMENTATION_VERIFICATION = PENDING
FINAL_POST_PACKAGE_03_HASH = NOT VERIFIED
BACKUP = NOT CREATED IN THIS PACKAGE

FQG06 = NOT EXECUTED
FQG07 = NOT EXECUTED
```

Nhóm 02 đang áp dụng tài liệu và chờ kiểm duyệt readback; chưa nghiệm thu Nhóm 02. Báo cáo trạng thái sau readback trong chat, không cập nhật lại file chỉ để đánh dấu Nhóm 02 hoàn thành. Nhóm 03 sẽ hậu kiểm và sao lưu **nếu được phê duyệt**; chưa hậu kiểm SHA-256 và chưa tạo backup trong gói này. Không tự đổi hash sang PASS hoặc đánh dấu hoàn thành Gói 04. Gói 05 và Gói 06 chưa được triển khai; không suy đoán phạm vi.