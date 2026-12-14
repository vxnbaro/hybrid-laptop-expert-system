import subprocess
from math import isfinite
from pathlib import Path
import streamlit as st
from src.fuzzy_module import evaluate_fuzzy

KB_PATH = Path(__file__).resolve().parent / "src" / "knowledge_base.pl"

PURPOSE_MAP = {
    "Văn phòng / Học tập": "van_phong",
    "Lập trình / Trí tuệ nhân tạo (AI)": "lap_trinh_ai",
    "Thiết kế đồ họa / Dựng phim": "do_hoa",
    "Chơi game (Gaming)": "gaming",
}

# D18: representative values within the existing fuzzy membership functions.
WORKLOAD_MAP = {"Nhẹ": 3.0, "Vừa": 5.5, "Nặng": 8.0}

TIER_LABELS = {
    "pho_thong": "Phổ thông",
    "tam_trung": "Tầm trung",
    "hieu_nang_cao": "Hiệu năng cao",
    "chuyen_nghiep": "Chuyên nghiệp",
}


def query_prolog(
    max_budget: float, max_weight: float, purpose: str, fuzzy_tier: str
) -> tuple[list[dict], list[dict]]:
    goal = f"run_query({max_budget}, {max_weight}, {purpose}, {fuzzy_tier}), halt."
    cmd = ["swipl", "-q", "-s", str(KB_PATH), "-g", goal]
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", check=True)
    if proc.stderr:
        raise RuntimeError(f"SWI-Prolog ghi chẩn đoán vào stderr: {proc.stderr}")

    accepted = []
    rejected = []
    seen_ids = set()
    for line_no, line in enumerate(proc.stdout.splitlines(), start=1):
        parts = line.split("|")
        prefix = parts[0]
        expected_fields = {"RESULT": 9, "REJECT": 6}.get(prefix)
        if expected_fields is None or len(parts) != expected_fields:
            raise ValueError(f"Dòng {line_no}: prefix hoặc số trường không hợp lệ.")
        if any(not part.strip() for part in parts[1:]) or parts[1] != parts[1].strip():
            raise ValueError(f"Dòng {line_no}: có trường rỗng hoặc ID có khoảng trắng ở hai đầu.")
        lid, name, price, weight = parts[1:5]
        if lid in seen_ids:
            raise ValueError(f"Dòng {line_no}: ID trùng '{lid}'.")

        try:
            price_value, weight_value = float(price), float(weight)
            ram_value = int(parts[5]) if prefix == "RESULT" else None
        except ValueError as exc:
            raise ValueError(f"Dòng {line_no}: giá, trọng lượng hoặc RAM không hợp lệ.") from exc
        if not (isfinite(price_value) and isfinite(weight_value)):
            raise ValueError(f"Dòng {line_no}: giá hoặc trọng lượng không hữu hạn.")

        item = {"id": lid, "name": name, "price": price_value, "weight": weight_value}
        if prefix == "RESULT":
            _, gpu, color, trace = parts[5:]
            rules = trace.split(" ; ")
            if any(not rule.strip() for rule in rules):
                raise ValueError(f"Dòng {line_no}: vết suy diễn có mục rỗng.")
            if gpu not in {"co", "khong"} or color not in {"srgb_100", "tieu_chuan"}:
                raise ValueError(f"Dòng {line_no}: mã GPU hoặc chuẩn màu không hợp lệ.")
            item.update({
                "ram": ram_value,
                "gpu": "Card rời" if gpu == "co" else "Card tích hợp",
                "color": "100% sRGB" if color == "srgb_100" else "Tiêu chuẩn",
                "rules": rules,
            })
            accepted.append(item)
        else:
            item["reason"] = parts[5]
            rejected.append(item)
        seen_ids.add(lid)
    return accepted, rejected


st.set_page_config(page_title="Hệ chuyên gia tư vấn Laptop", layout="wide")
st.title("Hệ chuyên gia lai tư vấn lựa chọn laptop")
st.caption("Kiến trúc kết hợp Logic mờ (Python scikit-fuzzy) & Tập luật suy diễn (SWI-Prolog)")

with st.sidebar:
    st.header("Nhập nhu cầu sử dụng")
    purpose_label = st.selectbox("Mục đích chính", list(PURPOSE_MAP.keys()), index=1)
    budget = st.slider("Ngân sách tối đa (triệu VNĐ)", 10.0, 50.0, 26.0, 0.5)
    portability = st.slider("Trọng lượng tối đa (kg)", 1.0, 2.8, 1.6, 0.05)
    workload_label = st.selectbox("Cường độ tác vụ", list(WORKLOAD_MAP.keys()), index=2)
    workload = WORKLOAD_MAP[workload_label]

fuzzy_res = evaluate_fuzzy(budget, portability, workload)
purpose_atom = PURPOSE_MAP[purpose_label]

st.subheader("1. Kết quả tầng suy diễn mờ (Fuzzy Logic)")
col1, col2 = st.columns([1, 2])
with col1:
    st.metric("Điểm cấu hình giải mờ", f"{fuzzy_res['score']} / 100")
    st.info(f"Phân khúc ưu thế: **{TIER_LABELS[fuzzy_res['tier']]}** (`{fuzzy_res['tier']}`)")
with col2:
    st.write("**Mức độ thuộc mờ của từng phân khúc:**")
    st.json({TIER_LABELS[k]: v for k, v in fuzzy_res["memberships"].items()})

st.subheader("2. Kết quả suy diễn luật & Giải thích (SWI-Prolog)")
try:
    accepted, rejected = query_prolog(budget, portability, purpose_atom, fuzzy_res["tier"])
except FileNotFoundError:
    st.error("Không tìm thấy SWI-Prolog (swipl) để thực hiện suy diễn.")
    st.stop()
except subprocess.CalledProcessError as exc:
    st.error(f"Suy diễn SWI-Prolog thất bại (mã thoát {exc.returncode}).")
    if exc.stderr:
        st.text(exc.stderr)
    st.stop()
except UnicodeDecodeError:
    st.error("Không thể giải mã đầu ra của SWI-Prolog bằng UTF-8.")
    st.stop()
except (OSError, RuntimeError, ValueError) as exc:
    st.error(f"Không thể sử dụng kết quả suy diễn: {exc}")
    st.stop()

if not accepted and not rejected:
    st.info("Cơ sở tri thức không trả về dữ kiện laptop để tư vấn.")
elif not accepted:
    st.warning(
        "Không có mẫu laptop nào phù hợp với các điều kiện tư vấn hiện tại. "
        "Hãy thử tăng trần ngân sách hoặc nới lỏng giới hạn trọng lượng."
    )
else:
    for item in accepted:
        with st.container(border=True):
            st.markdown(f"### {item['name']} (`{item['id']}`)")
            c1, c2, c3, c4, c5 = st.columns(5)
            c1.metric("Giá bán", f"{item['price']} triệu")
            c2.metric("Trọng lượng", f"{item['weight']} kg")
            c3.metric("RAM", f"{item['ram']} GB")
            c4.metric("Đồ họa", item["gpu"])
            c5.metric("Màn hình", item["color"])

            with st.expander("Xem vết suy diễn & quy tắc đã kích hoạt (Explainability)", expanded=True):
                for rule in item["rules"]:
                    st.write(f"- `{rule}`")


if rejected:
    with st.expander("Xem lý do loại trừ các mẫu máy khác", expanded=False):
        st.caption(f"{len(rejected)} mẫu máy bị loại trừ")
        for item in rejected:
            st.markdown(f"**{item['name']}** (`{item['id']}`)")
            st.write(f"Giá bán: {item['price']} triệu · Trọng lượng: {item['weight']} kg")
            st.text(item["reason"])
