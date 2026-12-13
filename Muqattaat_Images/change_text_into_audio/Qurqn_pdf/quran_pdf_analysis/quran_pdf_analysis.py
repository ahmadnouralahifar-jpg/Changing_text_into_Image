
"""Letter probability analysis for the Holy Quran.

The text file format is:
surah|ayah|text

The script calculates:
1. Whole Quran
2. First half of the Quran
3. First quarter of the Quran
4. Quarter-page, half-page, 1, 2, 3, 4, 5, 10 and 20-page segments.

Page-based calculations use 604 equal-length page-equivalents.
They do not reconstruct the actual printed page boundaries.
"""

from pathlib import Path
import csv
import unicodedata
from collections import Counter

import numpy as np
import matplotlib.pyplot as plt


# Change this path if your Quran text file is stored elsewhere.
INPUT_FILE = Path(
    r"C:\Users\Mohammad\Documents\GitHub\projects\Quran_Research\data\quran_simple.txt"
)

OUTPUT_DIR = Path("Quran_PDF_Analysis")
STANDARD_PAGE_COUNT = 604

# Normalize some Arabic letter forms.
NORMALIZE = {
    "أ": "ا",
    "إ": "ا",
    "آ": "ا",
    "ٱ": "ا",
    "ى": "ي",
    "ؤ": "ء",
    "ئ": "ء",
}


def extract_letters(path):
    """Read the Quran text and extract normalized Arabic letters."""

    letters = []

    with path.open("r", encoding="utf-8") as file:
        for line in file:
            parts = line.rstrip("\n").split("|", 2)

            if len(parts) != 3:
                continue

            text = parts[2]

            for original in text:
                decomposed = unicodedata.normalize("NFD", original)

                for char in decomposed:

                    # Remove tatweel.
                    if char == "ـ":
                        continue

                    # Remove vowel marks and combining marks.
                    if unicodedata.category(char).startswith("M"):
                        continue

                    char = NORMALIZE.get(char, char)

                    # Keep Arabic letters only.
                    if (
                        unicodedata.category(char).startswith("L")
                        and "\u0600" <= char <= "\u06ff"
                    ):
                        letters.append(char)

    return letters


def calculate_probabilities(block, alphabet):
    """Calculate the probability of every letter in a text block."""

    counts = Counter(block)
    total = len(block)

    if total == 0:
        raise ValueError("The selected text section is empty.")

    probabilities = []

    for letter in alphabet:
        probability = counts[letter] / total

        probabilities.append({
            "letter": letter,
            "count": counts[letter],
            "total": total,
            "probability": probability,
            "percentage": probability * 100
        })

    return probabilities


def save_probability_csv(filename, probabilities):
    """Save letter counts and probabilities to a CSV file."""

    output_file = OUTPUT_DIR / filename

    with output_file.open(
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        writer = csv.writer(file)

        writer.writerow([
            "letter",
            "count",
            "total_letters",
            "probability",
            "percentage"
        ])

        for item in probabilities:
            writer.writerow([
                item["letter"],
                item["count"],
                item["total"],
                f'{item["probability"]:.12f}',
                f'{item["percentage"]:.8f}'
            ])


def main():

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Quran text file not found:\n{INPUT_FILE}\n"
            "Please check INPUT_FILE at the beginning of the script."
        )

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # -------------------------------------------------
    # 1. Extract Quran letters
    # -------------------------------------------------

    letters = extract_letters(INPUT_FILE)

    if not letters:
        raise ValueError("No Arabic letters were extracted.")

    total = len(letters)
    alphabet = sorted(set(letters))

    print("Quran text successfully loaded.")
    print(f"Total letters: {total:,}")
    print(f"Distinct letter categories: {len(alphabet)}")

    # -------------------------------------------------
    # 2. Whole Quran, first half and first quarter
    # -------------------------------------------------

    quarter_end = total // 4
    half_end = total // 2

    book_sections = [
        (
            "whole_quran",
            "Whole Quran",
            letters
        ),
        (
            "first_half",
            "First half of Quran",
            letters[:half_end]
        ),
        (
            "first_quarter",
            "First quarter of Quran",
            letters[:quarter_end]
        ),
    ]

    probability_distributions = {}
    summary_rows = []
    all_probability_rows = []

    for key, label, section_letters in book_sections:

        probabilities = calculate_probabilities(
            section_letters,
            alphabet
        )

        # Save a separate CSV file for each book section.
        save_probability_csv(
            f"{key}_letter_pmf.csv",
            probabilities
        )

        values = [
            item["probability"]
            for item in probabilities
        ]

        probability_distributions[label] = values

        # Add these results to the general CSV data.
        for item in probabilities:
            all_probability_rows.append([
                key,
                label,
                1,
                item["letter"],
                item["count"],
                item["total"],
                f'{item["probability"]:.12f}'
            ])

        summary_rows.append([
            key,
            label,
            1,
            len(section_letters),
            len(section_letters),
            len(alphabet)
        ])

    # -------------------------------------------------
    # 3. Divide the Quran into 604 equal page-equivalents
    # -------------------------------------------------

    quarter_count = STANDARD_PAGE_COUNT * 4

    quarter_boundaries = np.linspace(
        0,
        total,
        quarter_count + 1,
        dtype=int
    )

    quarter_segments = [
        letters[
            int(quarter_boundaries[i]):
            int(quarter_boundaries[i + 1])
        ]
        for i in range(quarter_count)
    ]

    # -------------------------------------------------
    # 4. Requested page-based segment sizes
    # -------------------------------------------------

    requested = [
        ("quarter_page", 1, "1/4 page"),
        ("half_page", 2, "1/2 page"),
        ("20_pages", 80, "20 pages"),
        ("10_pages", 40, "10 pages"),
        ("5_pages", 20, "5 pages"),
        ("4_pages", 16, "4 pages"),
        ("3_pages", 12, "3 pages"),
        ("2_pages", 8, "2 pages"),
        ("1_page", 4, "1 page"),
    ]

    # -------------------------------------------------
    # 5. Calculate probabilities for each segment size
    # -------------------------------------------------

    for key, quarter_units, label in requested:

        blocks = []

        for start in range(
            0,
            len(quarter_segments),
            quarter_units
        ):

            group = quarter_segments[
                start:start + quarter_units
            ]

            block_letters = [
                char
                for segment in group
                for char in segment
            ]

            if block_letters:
                blocks.append(block_letters)

        histogram_values = []

        for block_number, block in enumerate(blocks, start=1):

            probabilities = calculate_probabilities(
                block,
                alphabet
            )

            for item in probabilities:

                probability = item["probability"]

                histogram_values.append(probability)

                all_probability_rows.append([
                    key,
                    label,
                    block_number,
                    item["letter"],
                    item["count"],
                    item["total"],
                    f"{probability:.12f}"
                ])

        probability_distributions[label] = histogram_values

        # Save individual histogram.
        plt.figure(figsize=(10, 6))

        plt.hist(
            histogram_values,
            bins=30,
            edgecolor="black"
        )

        plt.title(
            f"Quran: Letter Probability Distribution ({label})"
        )

        plt.xlabel("Probability of a letter")
        plt.ylabel("Number of observations")
        plt.grid(axis="y", alpha=0.25)
        plt.tight_layout()

        plt.savefig(
            OUTPUT_DIR / f"histogram_{key}.png",
            dpi=180
        )

        plt.close()

        summary_rows.append([
            key,
            label,
            len(blocks),
            min(map(len, blocks)),
            max(map(len, blocks)),
            len(histogram_values)
        ])

    # -------------------------------------------------
    # 6. One combined histogram for all 12 conditions
    # -------------------------------------------------

    max_probability = max(
        max(values)
        for values in probability_distributions.values()
    )

    common_bins = np.linspace(
        0,
        max_probability,
        31
    )

    plt.figure(figsize=(15, 9))

    for label, values in probability_distributions.items():

        plt.hist(
            values,
            bins=common_bins,
            density=True,
            histtype="step",
            linewidth=1.8,
            label=label
        )

    plt.title(
        "Quran: Combined Letter Probability Distributions"
    )

    plt.xlabel("Probability of a letter")
    plt.ylabel("Probability Density")

    plt.legend(
        title="Analyzed section",
        fontsize=8
    )

    plt.grid(axis="y", alpha=0.25)
    plt.tight_layout()

    combined_file = OUTPUT_DIR / "combined_histogram.png"

    plt.savefig(
        combined_file,
        dpi=300
    )

    plt.close()

    # -------------------------------------------------
    # 7. Save summary CSV
    # -------------------------------------------------

    with (
        OUTPUT_DIR / "segment_summary.csv"
    ).open(
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        writer = csv.writer(file)

        writer.writerow([
            "segment_key",
            "segment_size",
            "number_of_segments",
            "min_letters_in_segment",
            "max_letters_in_segment",
            "number_of_probability_observations"
        ])

        writer.writerows(summary_rows)

    # -------------------------------------------------
    # 8. Save all letter probabilities in one CSV
    # -------------------------------------------------

    with (
        OUTPUT_DIR / "all_letter_probabilities.csv"
    ).open(
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        writer = csv.writer(file)

        writer.writerow([
            "segment_key",
            "segment_size",
            "segment_number",
            "letter",
            "letter_count",
            "total_letters_in_segment",
            "probability"
        ])

        writer.writerows(all_probability_rows)

    # -------------------------------------------------
    # 9. Print final report
    # -------------------------------------------------

    print("\nAnalysis completed successfully.")

    print(f"Total Quran letters: {total:,}")
    print(f"Distinct letter categories: {len(alphabet)}")

    print("\nWhole-book calculations:")

    for key, label, section_letters in book_sections:
        print(
            f"{label}: "
            f"{len(section_letters):,} letters"
        )

    print("\nPage-based calculations:")

    for row in summary_rows[3:]:
        print(
            f"{row[1]}: "
            f"{row[2]} segments; "
            f"letters per segment: "
            f"{row[3]}..{row[4]}"
        )

    print("\nCombined histogram saved at:")
    print(combined_file.resolve())

    print("\nAll results saved in:")
    print(OUTPUT_DIR.resolve())


if __name__ == "__main__":
    main()
