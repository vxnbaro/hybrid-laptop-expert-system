# P05 · Thiết kế suy luận mờ

## Căn cứ và giới hạn

Đã đối chiếu Chapter 4. Uncertain & Inexact Reasoning-3.pdf (VKU), trang PDF 53–56 về tập mờ và mức thuộc, 59–60 về hợp MAX và giao MIN, 70–74 về luật IF–THEN, mờ hóa và kết hợp kết quả, 75 về trọng tâm. Việc cắt bằng MIN, các mốc, bảng luật và lưới số dưới đây là lựa chọn triển khai của nhóm. Không dùng xác suất, điểm trọng số hoặc dữ liệu thị trường.

Các miền theo [P03](../P03-Knowledge-Representation/02-Knowledge-Base.md). [A5/A6](../P02-Knowledge-Acquisition/01-Knowledge-Sources.md) quy định dữ liệu tổng hợp và giả định sở thích. Mọi luật dưới đây cùng ánh xạ tới [K012–K014](../P02-Knowledge-Acquisition/03-Knowledge-Classification.md) về khối lượng, pin và hiệu năng, D18 về đầu vào và D22 về ưu tiên workload. Chưa có thẩm định chuyên gia phần cứng.

## 12 hàm thuộc

| Biến và trường | Miền | a, b, c | Ba nhãn theo thứ tự |
|---|---|---|---|
| Performance · performance | 0–100 | 30, 60, 80 | weak, medium, strong |
| Weight · weight_kg | 0.9–3 kg | 1.2, 1.8, 2.4 | light, medium, heavy |
| Battery · battery_hours | 2–16 h | 4, 8, 12 | poor, average, good |
| Suitability · đầu ra | 0–100 | 20, 50, 80 | low, medium, high |

R01 giữ các mốc và 81 kết luận. Với mỗi đầu vào trên [u,v], đặt d = (a+b)/2 và e = (b+c)/2. Ba hàm hình thang theo thứ tự là (u,u,d,b), (a,d,e,c), (b,e,v,v). Các cặp (d,e) tương ứng là (45,70), (1.5,2.1), (6,10). Mỗi mức thuộc nằm trong [0,1]. Hai vùng lõi kề nhau chạm tại d hoặc e nên có ít nhất một nhãn đạt 1 tại mọi giá trị hợp lệ. Tổng mức thuộc có thể lớn hơn 1.

Ở bản đầu, giữa hai đỉnh, hai nhãn cùng có mức 0.5. Ngay cả khi các luật cùng kết luận high, MAX chỉ đạt 0.5, làm trọng tâm vai phải dịch vào giữa. R01 sửa tại đầu vào nên luôn có ít nhất một luật đạt 1. Nếu mọi luật kích hoạt đồng ý, tập kết quả giữ nguyên độ cao. Khi có nhiều kết luận, các nhãn còn lại vẫn có thể đóng góp mức trung gian. Đổi lại, một số máy hòa điểm nhiều hơn.

Suitability giữ hình thang (0,0,20,50), tam giác (20,50,80) và hình thang (50,80,100,100). Giá trị ngoài miền bị từ chối. Giá chỉ dùng trong điều kiện bắt buộc P04.

24 máy có hiệu năng 25–96, các cụm 45, 60, 70–76 và 86–96. Chọn 60 làm tâm và 80 làm đầu vai mạnh giữa 76 và 86. Khối lượng 1.15–2.48 kg, hai vai gần hai cực và tâm gần khoảng trống 1.62–1.82. Pin 5–14 giờ, tâm 8 giờ và hai vùng chuyển tiếp dài 4 giờ. Pin chỉ là thuộc tính giả lập chung. Đầu ra có hai vai đối xứng quanh 50.

## 81 luật

Workload rời rạc chọn bảng, không mờ hóa. Với mỗi hàng, ba ô tương ứng Weight light, medium, heavy. Trong một ô, ba ký tự lần lượt ứng với Battery poor, average, good. L, M, H lần lượt chỉ low, medium, high của Suitability.

| Workload | Performance | light | medium | heavy |
|---|---|---|---|---|
| light | weak | LMM | LLM | LLL |
| light | medium | MHH | MMH | LLM |
| light | strong | MHH | MMH | LMM |
| medium | weak | LLM | LLM | LLL |
| medium | medium | MMH | MMM | LLM |
| medium | strong | MHH | MHH | MMH |
| heavy | weak | LLL | LLL | LLL |
| heavy | medium | MMM | LMM | LLM |
| heavy | strong | HHH | MHH | MMH |

ID dạng workload-ijk, i/j/k là chỉ số từ 0 của Performance/Weight/Battery. Ví dụ heavy-211 áp dụng trong tải Nặng, IF strong AND medium AND average THEN high. Nhẹ ưu tiên cơ động và pin, Vừa cân bằng, Nặng ưu tiên hiệu năng. Mỗi tổ hợp có đúng một kết luận. Vì mỗi đầu vào có ít nhất một mức dương, luôn có luật kích hoạt trong bảng hợp lệ. Tại các đỉnh nhãn, cải thiện một thuộc tính không làm giảm nhãn đầu ra. Giới hạn giữa các đỉnh được đo trong [kiểm chứng](03-Fuzzy-Validation.md).

## Cách tính và ví dụ bằng tay

Mỗi luật có độ kích hoạt α = min(μP, μW, μB). Độ cao cắt h của một nhãn là max các α cùng kết luận, bằng 0 nếu không có luật. Tại y, μ(y) = max theo nhãn t của min(hₜ, μₜ(y)). Việc lấy max cùng nhãn trước khi cắt tương đương hợp các tập đã cắt. Điểm = ∫ yμ(y)dy / ∫ μ(y)dy trên [0,100]. scikit-fuzzy tính centroid trên 1.001 mẫu cách 0.1, nối tuyến tính. Nếu hai vai có cùng độ cao cắt, tập đối xứng có trọng tâm đúng 50, dùng giá trị giải tích để tránh nhiễu số. Không làm tròn trước xếp hạng.

Với Nhẹ, (45, 1.2, 8), Performance có mức (1,1,0), Weight (1,0,0), Battery (0,1,0). light-001 và light-101 cùng kích hoạt 1 cho medium và high. Hợp MAX từ 20 đến 50 là tam giác diện tích 15, tâm 40. Từ 50 đến 80 đường hợp giảm từ 1 xuống 0.5 tại 65 rồi tăng lên 1, diện tích 22.5, tâm 65. Đoạn 80–100 có diện tích 20, tâm 90. Trọng tâm (15 × 40 + 22.5 × 65 + 20 × 90) / 57.5 = 67.1739130435.
