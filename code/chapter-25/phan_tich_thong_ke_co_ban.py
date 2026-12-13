"""Module statistics: đủ cho phần lớn câu hỏi "trung bình, trung vị, dao động bao nhiêu?".

Doanh thu ngày của cửa hàng HM01 trong 4 tháng cuối 2026 (dữ liệu hư cấu, seed cố định).
"""
import statistics as st

from _du_lieu_hoa_mai import daily_sales

rows = daily_sales()
hm01 = [amount for store, day, amount in rows if store == "HM01"]
print("Số ngày:", len(hm01))


def vnd(x: float) -> str:
    return f"{x:,.0f}".replace(",", ".")


print("Trung bình  (mean)  :", vnd(st.mean(hm01)))
print("Trung vị    (median):", vnd(st.median(hm01)))
print("Độ lệch chuẩn mẫu   :", vnd(st.stdev(hm01)))
q1, q2, q3 = st.quantiles(hm01, n=4)
print("Tứ phân vị Q1/Q3    :", vnd(q1), "/", vnd(q3))

# Cuối tuần có bán nhiều hơn không? Tương quan giữa "là cuối tuần" (0/1) và doanh thu.
weekend = [1 if day.weekday() >= 5 else 0 for store, day, _ in rows if store == "HM01"]
print("Hệ số tương quan Pearson cuối tuần ~ doanh thu:", round(st.correlation(weekend, hm01), 2))

# Xu hướng tháng 10-11 (bỏ mùa tựu trường và cao điểm cuối năm): hồi quy tuyến tính.
calm = [(i, a) for i, (store, day, a) in enumerate(r for r in rows if r[0] == "HM01")
        if day.month in (10, 11)]
slope, intercept = st.linear_regression([i for i, _ in calm], [a for _, a in calm])
print("Độ dốc xu hướng tháng 10-11:", vnd(slope), "VND/ngày")

# statistics làm việc được với Fraction/Decimal, nhưng chậm: nó cộng chính xác từng phần tử.
print("fmean (float, nhanh) bằng mean?", round(st.fmean(hm01)) == round(st.mean(hm01)))
