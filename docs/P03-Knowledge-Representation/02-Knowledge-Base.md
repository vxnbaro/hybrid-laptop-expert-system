# P03 · Giao diện cơ sở tri thức

## Nạp và truy vấn

Từ gốc repo, chạy `swipl -q -s src/knowledge_base.pl`. Các truy vấn sau dùng cú pháp SWI-Prolog. Mỗi lượt nạp trả một danh sách tĩnh, có thể truyền lại cho mọi truy vấn trong cùng lượt.

```prolog
?- load_facts(F), length(F,N), laptop_frame(F,"SYN-014",X).
?- production_rule(r04,A,B,_,_,_).
?- knowledge_item(k011,Kind,Ref,Sources).
?- fuzzy_variable(weight,input,Field,Domain,Unit,Labels).
```

Kết quả đầu có N = 24. Dưới đây là X trình bày theo nhóm và hai danh sách A, B của r04.

```prolog
frame(laptop,"SYN-014",[
 group(identity,[slot(laptop_id,"SYN-014"),slot(model,"SongDo C2"),slot(data_origin,"SYNTHETIC")]),
 group(hardware,[slot(cpu,"SimC6"),slot(gpu,"SimD4"),slot(gpu_type,"dedicated"),slot(ram_gb,16),slot(ssd_gb,512)]),
 group(display,[slot(srgb_pct,72)]),
 group(portability,[slot(weight_kg,2.15),slot(battery_hours,5.0)]),
 group(performance,[slot(performance,76)]),
 group(financial,[slot(price_vnd,17000000)])]).
A = [purpose(design)]
B = [min_ram_gb(16),min_ssd_gb(512),min_srgb_pct(95)]
```

## Hợp đồng dữ liệu

[knowledge_base.pl](../../src/knowledge_base.pl) tìm [read_facts.py](../../src/read_facts.py) và [CSV](../../data/laptops.csv) theo vị trí module. Máy cần SWI-Prolog và lệnh python trong PATH. Mỗi load_facts/1 gọi Python một lần. Python đọc UTF-8 vào bộ nhớ, chạy validate của P02 trên cùng nội dung, kiểm bộ ID SYN-001…024 rồi gửi JSON qua stdout. Dùng load_facts(Path,Facts) với đường dẫn cụ thể để thử tệp khác. Đường dẫn tương đối do người gọi cung cấp tính từ thư mục làm việc.

Thiếu tệp, sai cấu trúc, thiếu trường, trùng ID, sai bộ ID hoặc vi phạm validator làm hỏng cả lượt nạp. Bắt lỗi bằng `catch(load_facts(Path,F),error(dataset_error(Path,M),_),writeln(M))`. Lỗi môi trường khởi chạy Python có thể phát sinh ngoại lệ hệ thống riêng. Đọc lại sau khi sửa nguồn. Cần cập nhật hợp đồng ID nếu mở rộng bộ mẫu.

Mỗi fact là dict Prolog nhãn laptop với khóa atom. Các trường laptop_id, model, data_origin, cpu, gpu, gpu_type là string. price_vnd, ram_gb, ssd_gb, srgb_pct, performance là integer. weight_kg và battery_hours là float, giữ đơn vị kg và giờ. Giá tính bằng VND. Xem [từ điển](../P02-Knowledge-Acquisition/04-Data-Dictionary.md).

- laptop_fact(Facts,Id,Fact) trả bản ghi theo ID string. Để Id tự do để duyệt. ID lạ làm truy vấn thất bại.
- laptop_frame(Facts,Id,Frame) nhóm 13 giá trị theo slot_group(Group,Keys). Tên nhóm, slot và kiểu khung là atom. Giá trị lấy trực tiếp từ fact.
- knowledge_item(K,Kind,Ref,Sources) lưu loại và liên kết. Trong Prolog, các mã tra cứu viết thường.

## Bốn đầu vào MVP theo D16 và D18

Quyết định D16 của chủ đồ án giữ bốn đầu vào; D18 thay thanh trượt cường độ bằng ba lựa chọn. Đối chiếu [app.py](../../app.py) với input_contract(Key, Unit, Domain, Default, Step) và input_binding(Key, Target, Mapping).

| Đầu vào | Phạm vi | Bước | Mặc định | Đích |
|---|---|---|---|---|
| purpose | Một trong bốn lựa chọn dưới đây | Theo danh sách | lap_trinh_ai | Hồ sơ qua purpose_map/3 |
| budget | 10–50 triệu VND | 0,5 | 26 | budget trong r05, số nguyên VND |
| max_weight | 1,0–2,8 kg | 0,05 | 1,60 | Biến portability của giao diện tương ứng max_weight_kg trong r07 |
| workload | Nhẹ, Vừa, Nặng (light, medium, heavy) | Theo danh sách | Nặng | Ngữ cảnh nhu cầu hiệu năng cho P05 |

workload_map(Level,Label,Value) khai báo Nhẹ = 3,0; Vừa = 5,5; Nặng = 8,0 trên thang nội bộ 1–10 của Fuzzy MVP. Các giá trị đại diện nằm tại mức thuộc 1 của tập tương ứng; mặc định Nặng giữ giá trị 8 trước D18. Không đổi hàm thuộc hoặc luật mờ hiện có. P05 sẽ xác định cách dùng ba mức trong mô hình mới.

Ngân sách trên lưới nửa triệu được nhân chính xác với 1.000.000 trước khi so với price_vnd. Ví dụ 26,5 → 26.500.000 VND. Cả ngân sách và trọng lượng đều xét cả giá trị bằng giới hạn.

| Nhãn MVP | Mã MVP | Hồ sơ P02 |
|---|---|---|
| Văn phòng / Học tập | van_phong | office |
| Lập trình / Trí tuệ nhân tạo (AI) | lap_trinh_ai | programming |
| Thiết kế đồ họa / Dựng phim | do_hoa | design |
| Chơi game (Gaming) | gaming | gaming |

purpose_map(Mã, Nhãn, Hồ_sơ) giữ thứ tự của giao diện. A2 đại diện biên dịch dự án C# và A4 đại diện chỉnh ảnh 2D. Khả năng chạy AI hay dựng phim chuyên sâu cần kiểm chứng riêng.

## Danh mục luật

production_rule(Id,Antecedent,Consequent,KnowledgeIds,SourceIds,Description) chứa các term ground. Danh sách tiền đề có nghĩa AND, danh sách kết luận biểu diễn toàn bộ yêu cầu đồng thời. Các tiền đề r05–r07 phải gắn với cùng máy và cùng phiên.

| ID | Tiền đề | Kết luận dữ liệu | Nguồn |
|---|---|---|---|
| r01 | office | RAM ≥ 8 GB, SSD ≥ 256 GB | A1 |
| r02 | programming | RAM ≥ 16 GB, SSD ≥ 512 GB | A2 |
| r03 | gaming | RAM ≥ 16 GB, SSD ≥ 512 GB, GPU dedicated | A3 |
| r04 | design | RAM ≥ 16 GB, SSD ≥ 512 GB, sRGB ≥ 95% | A4 |
| r05 | le(price_vnd,budget) | budget_ok | BR1 |
| r06 | profile_selected, budget_ok, weight_ok, RAM và SSD đạt ngưỡng, các yêu cầu bổ sung đạt | eligible | BR1, A1–A4, D16 |
| r07 | le(weight_kg,max_weight_kg) | weight_ok | D16 |

r07 lấy căn cứ trực tiếp từ D16 nên KnowledgeIds là danh sách rỗng và SourceIds là [d16]. K012 vẫn mô tả kinh nghiệm về di chuyển của P02. Giới hạn bắt buộc đến từ D16.

profile_selected đòi hỏi đã chọn đúng một mục đích và có đủ kết luận của hồ sơ tương ứng. le nghĩa là ≤, ge là ≥, eq là bằng nhau. when_required chỉ miễn kiểm tra khi hồ sơ hoàn chỉnh không quy định trường đó. Thiếu dữ liệu cần kiểm tra thì chưa thể kết luận đạt. GPU áp dụng riêng gaming và sRGB riêng design. eligible là tư cách ứng viên trước đánh giá mờ. P04 cần quản lý liên kết máy, phiên, hồ sơ và trạng thái áp dụng. P03 chỉ cung cấp định nghĩa.

## Ma trận truy vết

| Mã | Biểu diễn | Tham chiếu | Căn cứ | Giai đoạn dùng |
|---|---|---|---|---|
| K001 | Crisp | single_purpose, r06 | BR1 | P04 |
| K002 | Crisp | r05, r06 | BR1 | P04 |
| K003 | Factual | SYN-013, hardware | BR2, A5 | P03–04 |
| K004 | Factual | SYN-014, hardware và financial | BR2, A5 | P03–04 |
| K005 | Crisp | r01, r06 | A1, SW1 | P04 |
| K006 | Crisp | r02, r06 | A2, SW2 | P04 |
| K007 | Crisp | r02–r04, r06 | A2–A4 | P04 |
| K008 | Crisp | r03, r06 | A3, SW3 | P04 |
| K009 | Crisp | r03, r06 | A3 | P04 |
| K010 | Crisp | r04, r06 | A4, SW4 | P04 |
| K011 | Crisp | r04, r06 | A4 | P04 |
| K012 | Heuristic, fuzzy | weight | A6, VK4 | P05 |
| K013 | Heuristic, fuzzy | battery | A6, VK4 | P05 |
| K014 | Heuristic, fuzzy | performance | A6, VK4 | P05 |
| K015 | Crisp | output_limit, tối đa 3 ứng viên có điểm hợp lệ | BR1, VK4 | P05–06 |

## Khai báo mờ

fuzzy_variable(Name,Role,Field,Range,Unit,Labels) mô tả thuộc tính của máy và đầu ra dự kiến. Ba dòng input lấy từ CSV. D16 thay các trường sở thích riêng bằng bốn đầu vào MVP ở trên.

| Tên | Vai trò | Trường | Miền | Nhãn |
|---|---|---|---|---|
| performance | input | performance | 0–100 points | weak, medium, strong |
| weight | input | weight_kg | 0,9–3 kg | light, medium, heavy |
| battery | input | battery_hours | 2–16 hours | poor, average, good |
| suitability | output | none | 0–100 points | low, medium, high |

Suitability biểu thị mức phù hợp tương đối trong phiên. Workload mô tả nhu cầu hiệu năng, còn performance mô tả máy. Pin lấy từ battery_hours. Sau khi áp dụng trần kg, P05 cần quyết định cách liên hệ workload với performance, vai trò của pin và cách xử lý cân nặng trong nhóm máy đạt điều kiện.
