import os
import csv
import unicodedata
from collections import Counter

import numpy as np
import matplotlib.pyplot as plt


# ------------------------------------------------------------
# تنظیمات اصلی
# ------------------------------------------------------------

INPUT_FILE = (
    r"C:\Users\Mohammad\Documents\GitHub\projects\Quran_Research"
    r"\data\quran_simple.txt"
)

OUTPUT_DIR = (
    r"C:\Users\Mohammad\Documents\GitHub\projects\data_mining"
    r"\data_minig\Quran_PDF_Analysis"
)

# تعداد صفحه‌های معادل برای قرآن
ASSUMED_PAGES = 604

# برای همهٔ اندازه‌ها، واحد پایه یک‌چهارم صفحه است.
SEGMENT_SIZES_IN_QUARTERS = {
    "20_pages": 80,
    "10_pages": 40,
    "5_pages": 20,
    "4_pages": 16,
    "3_pages": 12,
    "2_pages": 8,
    "1_page": 4,
    "half_page": 2,
    "quarter_page": 1,
}

# ترتیب ثابت حروف برای نمودارها
ARABIC_LETTER_ORDER = list("ابتثجحخدذرزسشصضطظعغفقكلمنهويء")


# ------------------------------------------------------------
# یکسان‌سازی و استخراج حروف
# ------------------------------------------------------------

def normalize_letter(char):
    """حروف هم‌شکل را یکسان می‌کند و نشانه‌ها را کنار می‌گذارد."""

    # حذف کشیده
    if char == "ـ":
        return ""

    # حذف اعراب و نشانه‌های ترکیبی
    if unicodedata.category(char).startswith("M"):
        return ""

    # یکسان‌سازی الف‌ها
    if char in "أإآٱ":
        return "ا"

    # یکسان‌سازی ی
    if char == "ى":
        return "ي"

    # یکسان‌سازی همزه‌های روی کرسی
    if char in "ؤئ":
        return "ء"

    # مهم: تاء مربوطه به هاء تبدیل می‌شود، نه اینکه حذف شود.
    if char == "ة":
        return "ه"

    # فقط حروف عربی/فارسی در محدودهٔ موردنظر
    if "\u0600" <= char <= "\u06FF" and unicodedata.category(char).startswith("L"):
        return char

    return ""


def extract_letters(file_path):
    letters = []

    with open(file_path, "r", encoding="utf-8-sig") as file:
        for line in file:
            parts = line.rstrip("\n").split("|", 2)

            # قالب فایل: شماره سوره | شماره آیه | متن آیه
            if len(parts) != 3:
                continue

            verse_text = parts[2]

            for char in verse_text:
                normalized = normalize_letter(char)
                if normalized:
                    letters.append(normalized)

    return letters


# ------------------------------------------------------------
# محاسبهٔ احتمال حروف
# ------------------------------------------------------------

def calculate_probabilities(text_letters, alphabet):
    counts = Counter(text_letters)
    total = len(text_letters)

    if total == 0:
        return {letter: 0.0 for letter in alphabet}

    return {
        letter: counts.get(letter, 0) / total
        for letter in alphabet
    }


def save_probability_csv(file_path, probability_rows, alphabet):
    with open(file_path, "w", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file)
        writer.writerow(["segment", "segment_number", "letter", "count", "probability"])

        for row in probability_rows:
            segment_name = row["segment"]
            segment_number = row["segment_number"]
            letters = row["letters"]
            counts = Counter(letters)
            total = len(letters)

            for letter in alphabet:
                count = counts.get(letter, 0)
                probability = count / total if total else 0.0
                writer.writerow([
                    segment_name,
                    segment_number,
                    letter,
                    count,
                    probability,
                ])


# ------------------------------------------------------------
# ساخت قطعه‌ها با اندازه‌های هم‌ارز صفحه
# ------------------------------------------------------------

def split_into_equal_units(letters, number_of_units):
    """متن را به تعداد مشخصی قطعهٔ تقریباً هم‌اندازه تقسیم می‌کند."""
    boundaries = np.linspace(0, len(letters), number_of_units + 1, dtype=int)
    return [
        letters[boundaries[i]:boundaries[i + 1]]
        for i in range(number_of_units)
    ]


def group_units(units, group_size):
    """واحدهای یک‌چهارم صفحه را در گروه‌های بزرگ‌تر جمع می‌کند."""
    return [
        units[i:i + group_size]
        for i in range(0, len(units), group_size)
    ]


def flatten_groups(groups):
    return [
        [letter for unit in group for letter in unit]
        for group in groups
    ]


# ------------------------------------------------------------
# نمودار توزیع احتمال هر حرف برای کل کتاب، نصف و یک‌چهارم
# ------------------------------------------------------------

def plot_whole_half_quarter(letters, alphabet, output_dir):
    total = len(letters)

    texts = {
        "کل قرآن": letters,
        "نصف نخست قرآن": letters[: total // 2],
        "یک‌چهارم نخست قرآن": letters[: total // 4],
    }

    plt.figure(figsize=(16, 7))

    for label, subset in texts.items():
        probabilities = calculate_probabilities(subset, alphabet)
        values = [probabilities[letter] for letter in alphabet]
        plt.plot(alphabet, values, marker="o", linewidth=2, markersize=4, label=label)

    plt.title("Probability Distribution of Individual Letters")
    plt.xlabel("Arabic letters")
    plt.ylabel("Probability")
    plt.grid(True, linestyle="--", alpha=0.35)
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "three_letter_distributions.png"), dpi=300)
    plt.close()

    with open(
        os.path.join(output_dir, "three_letter_distributions.csv"),
        "w",
        newline="",
        encoding="utf-8-sig",
    ) as file:
        writer = csv.writer(file)
        writer.writerow(["letter", "whole_quran", "first_half", "first_quarter"])

        all_probs = {
            name: calculate_probabilities(subset, alphabet)
            for name, subset in texts.items()
        }

        for letter in alphabet:
            writer.writerow([
                letter,
                all_probs["کل قرآن"][letter],
                all_probs["نصف نخست قرآن"][letter],
                all_probs["یک‌چهارم نخست قرآن"][letter],
            ])


# ------------------------------------------------------------
# نمودارهای هیستوگرام توزیع احتمال حروف در قطعه‌ها
# ------------------------------------------------------------

def plot_segment_histograms(segment_groups, alphabet, output_dir):
    colors = [
        "#3366CC", "#DC3912", "#109618", "#990099", "#FF9900",
        "#0099C6", "#DD4477", "#66AA00", "#B82E2E",
    ]

    summary_rows = []
    probability_rows = []

    for index, (segment_name, group_size) in enumerate(SEGMENT_SIZES_IN_QUARTERS.items()):
        groups = group_units(segment_groups, group_size)
        blocks = flatten_groups(groups)

        # تحلیل احتمال وقوع هر حرف در هر قطعه
        for block_number, block in enumerate(blocks, start=1):
            probability_map = calculate_probabilities(block, alphabet)
            for letter in alphabet:
                summary_rows.append({
                    "segment": segment_name,
                    "segment_number": block_number,
                    "letter": letter,
                    "count": Counter(block).get(letter, 0),
                    "probability": probability_map[letter],
                    "block_letters": len(block),
                })

        # در هیستوگرام، تمام احتمال‌های حروف در همهٔ قطعه‌های این اندازه
        # کنار هم قرار می‌گیرند تا پراکندگی احتمال‌ها دیده شود.
        all_probabilities = []
        for block in blocks:
            probability_map = calculate_probabilities(block, alphabet)
            all_probabilities.extend(probability_map.values())

        plt.figure(figsize=(10, 6))
        plt.hist(
            all_probabilities,
            bins=30,
            color=colors[index % len(colors)],
            edgecolor="black",
            alpha=0.82,
        )
        plt.title(f"Letter Probability Distribution Across {segment_name}")
        plt.xlabel("Probability of a letter within a segment")
        plt.ylabel("Frequency")
        plt.grid(axis="y", linestyle="--", alpha=0.3)
        plt.tight_layout()
        plt.savefig(
            os.path.join(output_dir, f"histogram_{segment_name}.png"),
            dpi=300,
        )
        plt.close()

        lengths = [len(block) for block in blocks]
        summary_rows.append({
            "segment": segment_name,
            "segment_number": "SUMMARY",
            "letter": "",
            "count": len(blocks),
            "probability": "",
            "block_letters": f"{min(lengths)}..{max(lengths)}",
        })

        print(
            f"{segment_name}: {len(blocks)} segments; "
            f"letters per segment: {min(lengths)}..{max(lengths)}"
        )

    # CSV تفصیلی احتمال حروف در تک‌تک قطعه‌ها
    with open(
        os.path.join(output_dir, "segment_letter_probabilities.csv"),
        "w",
        newline="",
        encoding="utf-8-sig",
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "segment", "segment_number", "letter",
                "count", "probability", "block_letters",
            ],
        )
        writer.writeheader()
        writer.writerows(summary_rows)

    # خلاصهٔ تعداد قطعه‌ها و طول آن‌ها
    with open(
        os.path.join(output_dir, "segment_summary.csv"),
        "w",
        newline="",
        encoding="utf-8-sig",
    ) as file:
        writer = csv.writer(file)
        writer.writerow(["segment", "number_of_segments", "min_letters", "max_letters"])

        for segment_name, group_size in SEGMENT_SIZES_IN_QUARTERS.items():
            blocks = flatten_groups(group_units(segment_groups, group_size))
            lengths = [len(block) for block in blocks]
            writer.writerow([segment_name, len(blocks), min(lengths), max(lengths)])


# ------------------------------------------------------------
# اجرای اصلی
# ------------------------------------------------------------

def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    letters = extract_letters(INPUT_FILE)

    if not letters:
        raise ValueError("No Arabic letters were extracted. Check the input file.")

    # الفبای واقعی داده، با ترتیب ثابت؛ ة به‌علت تبدیل به ه نباید دیده شود.
    alphabet = [letter for letter in ARABIC_LETTER_ORDER if letter in set(letters)]

    # اگر نویسهٔ حرفی دیگری در متن وجود داشت، آن را هم از قلم نینداز.
    extra_letters = sorted(set(letters) - set(alphabet))
    alphabet.extend(extra_letters)

    if "ة" in alphabet:
        raise ValueError("Normalization error: ة must be converted to ه.")

    print("Quran text successfully loaded.")
    print(f"Total letters: {len(letters):,}")
    print(f"Distinct letter categories: {len(alphabet)}")
    print("Normalization check: ة is converted to ه.")

    # سه اندازهٔ کل کتاب، نصف و یک‌چهارم
    total = len(letters)
    whole_half_quarter = {
        "Whole Quran": letters,
        "First half": letters[: total // 2],
        "First quarter": letters[: total // 4],
    }

    with open(
        os.path.join(OUTPUT_DIR, "whole_book_probabilities.csv"),
        "w",
        newline="",
        encoding="utf-8-sig",
    ) as file:
        writer = csv.writer(file)
        writer.writerow(["scope", "total_letters", "letter", "count", "probability"])

        for scope_name, subset in whole_half_quarter.items():
            counts = Counter(subset)
            for letter in alphabet:
                count = counts.get(letter, 0)
                probability = count / len(subset) if subset else 0
                writer.writerow([scope_name, len(subset), letter, count, probability])

    print("\nWhole-book calculations:")
    print(f"Whole Quran: {len(letters):,} letters")
    print(f"First half of Quran: {len(letters[: total // 2]):,} letters")
    print(f"First quarter of Quran: {len(letters[: total // 4]):,} letters")

    plot_whole_half_quarter(letters, alphabet, OUTPUT_DIR)

    # نه اندازهٔ صفحه‌ای: متن به 604*4 واحد یک‌چهارم صفحه تقسیم می‌شود.
    total_quarter_units = ASSUMED_PAGES * 4
    quarter_units = split_into_equal_units(letters, total_quarter_units)

    print("\nPage-based calculations:")
    plot_segment_histograms(quarter_units, alphabet, OUTPUT_DIR)

    # فایل مشخصات روش و نرمال‌سازی
    with open(
        os.path.join(OUTPUT_DIR, "analysis_method.txt"),
        "w",
        encoding="utf-8-sig",
    ) as file:
        file.write(
            "Normalization rules:\n"
            "- ة is converted to ه.\n"
            "- Alef variants أ إ آ ٱ are converted to ا.\n"
            "- ى is converted to ي.\n"
            "- ؤ and ئ are converted to ء.\n"
            "- Tatweel and Arabic combining marks are removed.\n"
            "- Page-based segments are equal-length page-equivalents, "
            "not actual printed page boundaries.\n"
            "- Final incomplete blocks are retained and their lengths "
            "are recorded separately.\n"
        )

    print("\nAnalysis completed successfully.")
    print(f"Total Quran letters: {len(letters):,}")
    print(f"Distinct letter categories: {len(alphabet)}")
    print("\nAll results saved in:")
    print(OUTPUT_DIR)


if __name__ == "__main__":
    main()
