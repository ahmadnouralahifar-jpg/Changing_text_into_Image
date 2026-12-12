
from collections import Counter
import unicodedata
import numpy as np
import matplotlib.pyplot as plt
import json
import math

# مسیر فایل قرآن
file_path = (
    r"C:\Users\Mohammad\Documents\GitHub"
    r"\projects\Quran_Research\data\quran_simple.txt"
)

# خواندن فایل قرآن
with open(file_path, "r", encoding="utf-8") as file:
    lines = file.readlines()

quran_text = ""

for line in lines:
    parts = line.strip().split("|", 2)

    if len(parts) == 3:
        quran_text += parts[2]

# استخراج حروف
letters = [
    char for char in quran_text
    if unicodedata.category(char).startswith("L")
]

# حذف کشیده از فهرست حروف
letters = [char for char in letters if char != "ـ"]

# ساخت فهرست ثابت حروف متمایز
unique_letters = sorted(set(letters))

# اختصاص کد عددی به هر حرف
letter_to_code = {
    letter: index + 1
    for index, letter in enumerate(unique_letters)
}

# تبدیل حروف به کدهای عددی
encoded_letters = [
    letter_to_code[letter] for letter in letters
]

# تعیین تعداد ستون‌های ماتریس
columns = 256

# محاسبه تعداد ردیف‌ها
rows = math.ceil(len(encoded_letters) / columns)

# تکمیل انتهای داده با صفر
padding = rows * columns - len(encoded_letters)
encoded_letters.extend([0] * padding)

# تبدیل فهرست به ماتریس
matrix = np.array(encoded_letters).reshape(rows, columns)

# نمایش اطلاعات
print("تعداد کل حروف:", len(letters))
print("تعداد نمادهای متمایز:", len(unique_letters))
print("ابعاد ماتریس:", matrix.shape)
print("تعداد درایه‌های ماتریس:", matrix.size)

# ذخیره ماتریس
np.savetxt(
    "quran_matrix.csv",
    matrix,
    delimiter=",",
    fmt="%d"
)

# ذخیره جدول کدگذاری حروف
with open("letter_codes.json", "w", encoding="utf-8") as file:
    json.dump(
        letter_to_code,
        file,
        ensure_ascii=False,
        indent=4
    )

# تبدیل ماتریس به تصویر
plt.figure(figsize=(16, 10))

plt.imshow(
    matrix,
    cmap="gray",
    interpolation="nearest",
    aspect="auto",
    vmin=0,
    vmax=len(unique_letters)
)

plt.title("Quran Letter Matrix")
plt.xlabel("Columns")
plt.ylabel("Rows")

plt.colorbar(label="Letter Code")
plt.tight_layout()

plt.savefig(
    "quran_image.png",
    dpi=300
)

plt.show()

# شمارش فراوانی حروف
letter_counts = Counter(letters)

print("تعداد کل حروف:", len(letters))
print("تعداد حروف متمایز:", len(letter_counts))

print("\nفهرست حروف و فراوانی آنها:")

for letter, count in letter_counts.most_common():
    print(letter, ":", count)
