"""Giao diện P06. Mọi kết luận và thứ hạng do API P05 cung cấp."""
from pathlib import Path

import streamlit as st

from src.recommendation import recommend


PURPOSE_MAP = {
    "Văn phòng / Học tập": "van_phong",
    "Lập trình / Trí tuệ nhân tạo (AI)": "lap_trinh_ai",
    "Thiết kế đồ họa / Dựng phim": "do_hoa",
    "Chơi game (Gaming)": "gaming",
}
WORKLOAD_MAP = {"Nhẹ": "light", "Vừa": "medium", "Nặng": "heavy"}
FIELDS = {
    "price_vnd": "Giá", "weight_kg": "Trọng lượng", "ram_gb": "RAM",
    "ssd_gb": "SSD", "gpu_type": "Loại GPU", "srgb_pct": "Độ phủ sRGB",
    "performance": "Hiệu năng", "battery_hours": "Pin", "purpose": "Hồ sơ",
    "profile_selected": "Đã chọn hồ sơ", "budget_ok": "Trong ngân sách",
    "weight_ok": "Đạt giới hạn trọng lượng", "eligible": "Đủ điều kiện",
    "min_ram_gb": "RAM tối thiểu", "min_ssd_gb": "SSD tối thiểu",
    "required_gpu_type": "GPU yêu cầu", "min_srgb_pct": "sRGB tối thiểu",
}
ERRORS = {
    "timeout": "Quá thời gian chờ suy diễn. Hãy thử lại.",
    "FileNotFoundError": "Không tìm thấy SWI-Prolog. Hãy kiểm tra lệnh swipl.",
    "invalid_schema": "Dữ liệu phản hồi không đúng cấu trúc hoặc không khớp yêu cầu.",
    "p04_failure": "Không thể suy diễn. Hãy kiểm tra dữ liệu và SWI-Prolog.",
}
UNSCORED = {
    "invalid_performance": "Thiếu hoặc sai dữ liệu hiệu năng",
    "invalid_battery_hours": "Thiếu hoặc sai dữ liệu pin",
    "invalid_rule_base": "Bộ luật mờ không hợp lệ",
    "no_activation": "Không có luật mờ kích hoạt",
    "invalid_centroid": "Trọng tâm không hợp lệ",
}


def value(field, number):
    if field == "price_vnd":
        return f"{number:,} VNĐ".replace(",", ".")
    if field in ("gpu_type", "required_gpu_type"):
        return {"dedicated": "rời", "integrated": "tích hợp"}[number]
    if field == "weight_kg":
        whole, _, fraction = str(number).partition(".")
        return f"{whole}.{fraction.ljust(2, '0')} kg"
    if field in ("ram_gb", "ssd_gb", "min_ram_gb", "min_ssd_gb"):
        return f"{number} GB"
    if field in ("srgb_pct", "min_srgb_pct"):
        return f"{number}%"
    return "Có" if number is True else str(number)


def evidence(item):
    field = item["field"]
    name = FIELDS[field]
    if item["status"] == "skipped":
        return f"{name} · Bỏ qua (hồ sơ không yêu cầu)"
    status = "Đạt" if item["status"] == "pass" else "Không đạt"
    if "actual" not in item:
        return f"{name} · {status}"
    op = {"ge": "≥", "le": "≤", "eq": "="}[item["op"]]
    actual = value(field, item["actual"])
    expected = value(field, item["expected"])
    return f"{name} · {actual} · yêu cầu {op} {expected} · {status}"


def conclusions(added):
    return " · ".join(f"{FIELDS[k]}: {value(k, v)}" for k, v in added.items())


def show_trace(events):
    for event in events:
        st.markdown(f"**{event['rule']}** · {event['scope']} · "
                    f"Tập xung đột: {', '.join(event['conflict'])}")
        st.markdown("\n".join("- " + evidence(e) for e in event["evidence"]))
        st.markdown("**Kết luận** · " + conclusions(event["added"]))
        st.caption("Nguồn: " + ", ".join(event["sources"]) +
                   " · Tri thức: " + (", ".join(event["knowledge"]) or "—"))


def degrees(items):
    return " · ".join(f"{name} {mu:.4f}" for name, mu in items.items())


def show_fuzzy(item):
    st.markdown("**Mức thuộc của từng thuộc tính**")
    for field, terms in item["memberships"].items():
        st.markdown(f"{FIELDS[field]} · {degrees(terms)}")
    st.markdown(f"**Luật mờ kích hoạt** · Ngữ cảnh {item['workload']}")
    st.caption("Theo thứ tự hiệu năng, trọng lượng, pin. MIN lấy mức thuộc nhỏ nhất của ba điều kiện.")
    for rule in item["active"]:
        labels = rule["antecedents"]
        st.markdown(f"`{rule['id']}` · {labels['performance']} ∧ {labels['weight_kg']} ∧ "
                    f"{labels['battery_hours']} → **{rule['consequent']}** · MIN {rule['strength']:.4f}")
    st.markdown("**Mức cắt MAX theo kết luận** · " + degrees(item["cuts"]))
    st.markdown(f"**Trọng tâm (centroid)** · {item['score']:.6f}/100")
    st.caption("Hợp các tập đã cắt bằng MAX rồi lấy trọng tâm. Các số hiển thị được làm tròn.")


def laptop_card(rank, item, fact):
    st.badge(f"Hạng {rank}  ·  {item['laptop_id']}", color="blue")
    st.subheader(fact["model"], anchor=False)
    st.markdown(f"**{value('price_vnd', fact['price_vnd'])}** · {value('weight_kg', fact['weight_kg'])}")
    st.markdown(f"RAM **{fact['ram_gb']} GB** · SSD **{fact['ssd_gb']} GB**  \n"
                f"CPU {fact['cpu']} · GPU {fact['gpu']} ({value('gpu_type', fact['gpu_type'])})  \n"
                f"sRGB {fact['srgb_pct']}% · Pin {fact['battery_hours']:g} giờ  \n"
                f"Hiệu năng {fact['performance']:g}/100")
    st.metric("Điểm phù hợp", f"{item['score']:.2f}/100")


def show_result(result):
    status = result["status"]
    if status == "error":
        st.error(ERRORS.get(result.get("error"), "Không thể xử lý yêu cầu. Hãy thử lại."))
        return
    eligible = {row["fact"]["laptop_id"]: row for row in result["eligible"]}
    rejected = result["rejected"]
    top = result["recommendations"]
    scored, unscored = result["scored"], result["unscored"]
    with st.container(key="overview"):
        st.markdown(f"**{len(eligible)+len(rejected)} máy** · {len(eligible)} đủ điều kiện · "
                    f"{len(rejected)} bị loại · {len(scored)} có điểm · {len(unscored)} chưa có điểm")
    if status == "no_eligible":
        st.info("Không có máy đủ điều kiện. Xem lý do loại bên dưới. Nếu phù hợp, "
                "hãy tăng ngân sách hoặc giới hạn trọng lượng.")
    elif status == "no_valid_score":
        st.warning("Có máy đủ điều kiện nhưng không có điểm hợp lệ để xếp hạng.")
    elif status == "partial":
        st.warning("Kết quả một phần. Chỉ những máy có điểm hợp lệ được xếp hạng.")

    if top:
        st.header(f"{len(top)} laptop đề xuất", anchor=False)
        for rank, (column, item) in enumerate(zip(st.columns(len(top)), top), 1):
            with column, st.container(border=True):
                laptop_card(rank, item, eligible[item["laptop_id"]]["fact"])
        st.caption("Điểm phù hợp không phải xác suất. Giá chỉ dùng để lọc theo ngân sách.")
        if len({item["score"] for item in scored}) < len(scored):
            st.caption("Có máy bằng điểm gốc. Khi hòa điểm, ID nhỏ hơn đứng trước. "
                       "Điểm hiển thị giống nhau có thể do làm tròn.")

    st.header("Giải thích kết quả", anchor="giai-thich")
    with st.expander("Hồ sơ và điều kiện bắt buộc"):
        st.markdown("**" + result["context"]["profile"] + "** · " + conclusions(result["requirements"]))
        show_trace(result["trace"])
    for item in top:
        key = item["laptop_id"]
        with st.expander(f"Vì sao đề xuất {key} · {eligible[key]['fact']['model']}?"):
            show_trace(eligible[key]["trace"])
            st.divider()
            show_fuzzy(item)
    selected = {item["laptop_id"] for item in top}
    others = [item for item in scored if item["laptop_id"] not in selected]
    if others:
        with st.expander(f"Đủ điều kiện nhưng ngoài 3 vị trí đầu ({len(others)})"):
            for item in others:
                key = item["laptop_id"]
                st.markdown(f"{key} · {eligible[key]['fact']['model']} · {item['score']:.2f}/100")
    if unscored:
        with st.expander(f"Đủ điều kiện nhưng chưa có điểm ({len(unscored)})", expanded=True):
            for item in unscored:
                reason = UNSCORED.get(item["error"], "Không tính được điểm phù hợp")
                st.markdown(f"{item['laptop_id']} · {reason}")
    if rejected:
        with st.expander(f"Máy bị loại và lý do ({len(rejected)})"):
            st.caption("Mã luật bên dưới chỉ điều kiện không đạt. Đây không phải các luật đã kích hoạt.")
            for row in rejected:
                fact = row["fact"]
                st.markdown(f"**{fact['laptop_id']} · {fact['model']}**")
                st.markdown("\n".join(f"- {r['rule']} · {evidence(r)}" for r in row["reasons"]))


st.set_page_config(page_title="Tư vấn laptop", page_icon=":material/laptop:", layout="wide")
st.html(Path(__file__).resolve().parent / "assets" / "style.css")
st.html("""
    <header id="nhu-cau" class="advisor">
        <h1>Hệ thống tư vấn laptop</h1>
        <p>Lọc theo ngân sách và trọng lượng, rồi so sánh cấu hình theo nhu cầu</p>
        <nav aria-label="Điều hướng tư vấn">
            <a href="#nhu-cau" target="_self">Nhu cầu</a>
            <a href="#ket-qua" target="_self">Kết quả</a>
            <a href="#giai-thich" target="_self">Giải thích</a>
        </nav>
    </header>
""")

with st.container(key="preferences"):
    st.header("Tư vấn laptop nhanh", anchor=False)
    st.caption("Kết quả cập nhật theo tiêu chí bạn chọn")
    left, right = st.columns(2, gap="medium")
    with left:
        purpose_label = st.selectbox("Mục đích chính", list(PURPOSE_MAP.keys()), index=1)
        budget = st.slider("Ngân sách tối đa (triệu VNĐ)", 10.0, 50.0, 26.0, 0.5)
    with right:
        workload_label = st.selectbox("Cường độ tác vụ", list(WORKLOAD_MAP.keys()), index=2)
        portability = st.slider("Trọng lượng tối đa (kg)", 1.0, 2.8, 1.6, 0.05)
    st.html('<a class="view-results" href="#ket-qua" target="_self">Xem laptop phù hợp</a>')

purpose = PURPOSE_MAP[purpose_label]
workload = WORKLOAD_MAP[workload_label]
st.html('<div id="ket-qua"></div>')
panel = st.empty()
with st.spinner("Đang đối chiếu cấu hình…"):
    result = recommend(purpose, budget, portability, workload)
with panel.container():
    show_result(result)
st.caption("24 cấu hình giả lập (SYNTHETIC) · Giá, pin và hiệu năng chỉ để minh họa. "
           "Đây không phải giá thị trường hay khuyến nghị mua hàng.")
