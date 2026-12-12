
import os
import math
import unicodedata
import numpy as np
import matplotlib.pyplot as plt

# مسیر فایل قرآن
file_path = (
    r"C:\Users\Mohammad\Documents\GitHub"
    r"\projects\Quran_Research\data\quran_simple.txt"
)

# پوشه ذخیره تصاویر
output_folder = "Muqattaat_Images"
os.makedirs(output_folder, exist_ok=True)

# حروف مقطعه هر سوره
muqattaat = {
    2: "الم",
    3: "الم",
    7: "المص",
    10: "الر",
    11: "الر",
    12: "الر",
    13: "المر",
    14: "الر",
    15: "الر",
    19: "كهيعص",
    20: "طه",
    26: "طسم",
    27: "طس",
    28: "طسم",
    29: "الم",
    30: "الم",
    31: "الم",
    32: "الم",
    36: "يس",
    38: "ص",
    40: "حم",
    41: "حم",
    42: "حم عسق",
    43: "حم",
    44: "حم",
    45: "حم",
    46: "حم",
    50: "ق",
    68: "ن"
}


# استخراج حروف عربی
def extract_letters(text):
    return [
        char for char in text
        if unicodedata.category(char).startswith("L")
        and char != "ـ"
    ]


# خواندن فایل قرآن
surah_verses = {}

with open(file_path, "r", encoding="utf-8") as file:
    for line in file:

        parts = line.strip().split("|", 2)

        if len(parts) == 3:
            surah_number = int(parts[0])
            ayah_number = int(parts[1])
            ayah_text = parts[2]

            if surah_number in muqattaat:
                surah_verses.setdefault(
                    surah_number, []
                ).append((ayah_number, ayah_text))


# یافتن تمام ابعاد صحیح ممکن
def get_dimensions(number):

    dimensions = []

    for rows in range(1, math.isqrt(number) + 1):

        if number % rows == 0:

            columns = number // rows

            dimensions.append((rows, columns))

            if rows != columns:
                dimensions.append((columns, rows))

    return dimensions


# تولید تصویر از ماتریس دودویی
def create_image(matrix, filename, title):

    rows, columns = matrix.shape

    fig, ax = plt.subplots(
        figsize=(
            max(6, min(18, columns / 40)),
            max(4, min(18, rows / 40))
        )
    )

    ax.imshow(
        matrix,
        cmap="gray",
        interpolation="nearest",
        aspect="equal",
        vmin=0,
        vmax=1
    )

    ax.set_title(title)
    ax.set_xlabel("Columns")
    ax.set_ylabel("Rows")

    plt.tight_layout()

    plt.savefig(
        filename,
        dpi=200,
        bbox_inches="tight"
    )

    plt.close()


# پردازش ۲۹ سوره
for surah_number, muqattaat_letters in muqattaat.items():

    if surah_number not in surah_verses:
        print("سوره پیدا نشد:", surah_number)
        continue

    # مرتب‌سازی آیات
    verses = sorted(
        surah_verses[surah_number],
        key=lambda item: item[0]
    )

    # اتصال تمام حروف آیات
    all_letters = []

    for ayah_number, ayah_text in verses:
        all_letters.extend(extract_letters(ayah_text))

    total_letters = len(all_letters)

    if total_letters == 0:
        continue

    # مجموعه حروف مقطعه
    selected_letters = set(muqattaat_letters)

    # رشته اول:
    # حروف مقطعه = 1
    # سایر حروف = 0
    binary_1 = [
        1 if letter in selected_letters else 0
        for letter in all_letters
    ]

    # رشته دوم:
    # حروف مقطعه = 0
    # سایر حروف = 1
    binary_2 = [
        0 if letter in selected_letters else 1
        for letter in all_letters
    ]

    # پوشه اختصاصی هر سوره
    surah_folder = os.path.join(
        output_folder,
        f"Surah_{surah_number}"
    )

    os.makedirs(surah_folder, exist_ok=True)

    # تمام ابعاد ممکن
    dimensions = get_dimensions(total_letters)

    print("\n" + "=" * 50)
    print("شماره سوره:", surah_number)
    print("حروف مقطعه:", muqattaat_letters)
    print("تعداد آیات:", len(verses))
    print("تعداد کل حروف:", total_letters)
    print("تعداد ابعاد قابل بررسی:", len(dimensions))

    # تولید تصاویر
    for rows, columns in dimensions:

        matrix_1 = np.array(binary_1).reshape(
            rows, columns
        )

        matrix_2 = np.array(binary_2).reshape(
            rows, columns
        )

        # تصویر اول
        filename_1 = os.path.join(
            surah_folder,
            f"Matrix_{rows}x{columns}_Type1.png"
        )

        create_image(
            matrix_1,
            filename_1,
            f"Surah {surah_number} - Type 1 - {rows}x{columns}"
        )

        # تصویر دوم
        filename_2 = os.path.join(
            surah_folder,
            f"Matrix_{rows}x{columns}_Type2.png"
        )

        create_image(
            matrix_2,
            filename_2,
            f"Surah {surah_number} - Type 2 - {rows}x{columns}"
        )

        print(f"تصاویر ساخته شدند: {rows} x {columns}")

print("\nپردازش تمام شد.")
print("محل ذخیره تصاویر:", output_folder)
