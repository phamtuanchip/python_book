"""Biến trong Python là cái tên gắn vào đối tượng, không phải cái hộp.

Hai tên có thể cùng gắn vào một list; sửa qua tên này thì tên kia "thấy".
Gán lại một tên chỉ đổi chỗ tên đó gắn vào, không đụng tới đối tượng cũ.
"""
store_17 = [45_000, 25_000]
report = store_17              # không sao chép: thêm một cái tên nữa
report.append(30_000)
print("store_17:", store_17)
print("report is store_17:", report is store_17)

backup = store_17.copy()       # sao chép nông: đối tượng list mới
backup.append(99_000)
print("store_17 sau khi sửa backup:", store_17)
print("backup == store_17:", backup == store_17, "| backup is store_17:", backup is store_17)

total = 70_000
alias = total
total += 30_000                # int bất biến: += tạo đối tượng mới, gắn lại tên total
print("total =", total, "| alias =", alias)

# type() và isinstance(): kiểu thuộc về đối tượng, không thuộc về tên.
thing = 45_000
print(type(thing).__name__, end=" -> ")
thing = "45.000"
print(type(thing).__name__, end=" -> ")
thing = None
print(type(thing).__name__)
