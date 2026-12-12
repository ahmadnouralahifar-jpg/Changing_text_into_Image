"""Empirical letter-probability distribution analysis for quran_simple.txt.

The source is a verse-per-line simple Quran text: surah|ayah|text.
Because the TXT file has no printed page boundaries, this script uses an
explicit approximation: 604 equal-length page-equivalents (Madinah mushaf
page count), then groups those page-equivalents into requested segment sizes.
This is not a reconstruction of the actual printed page layout.
"""
from pathlib import Path
import csv
import unicodedata
from collections import Counter

import numpy as np
import matplotlib.pyplot as plt

# Change this path if your quran_simple.txt is stored elsewhere.
INPUT_FILE = Path(r"C:\Users\Mohammad\Documents\GitHub\projects\Quran_Research\data\quran_simple.txt")
OUTPUT_DIR = Path("Quran_PDF_Analysis")
STANDARD_PAGE_COUNT = 604

# Keep hamza and ta marbuta as separate written-letter categories.
NORMALIZE = {
    "أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا",
    "ى": "ي", "ؤ": "ء", "ئ": "ء",
}


def extract_letters(path: Path) -> list[str]:
    letters = []
    with path.open("r", encoding="utf-8") as file:
        for line in file:
            parts = line.rstrip("\n").split("|", 2)
            if len(parts) != 3:
                continue
            for original in parts[2]:
                # Remove Arabic vowel marks and other combining marks.
                decomposed = unicodedata.normalize("NFD", original)
                for char in decomposed:
                    if char == "ـ":  # tatweel
                        continue
                    if unicodedata.category(char).startswith("M"):
                        continue
                    char = NORMALIZE.get(char, char)
                    if (unicodedata.category(char).startswith("L")
                            and "\u0600" <= char <= "\u06ff"):
                        letters.append(char)
    return letters


def make_equal_page_boundaries(total_letters: int, page_count: int) -> list[int]:
    # Integer boundaries avoid losing letters due to rounding.
    return np.linspace(0, total_letters, page_count + 1, dtype=int).tolist()


def main():
    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Quran text file not found: {INPUT_FILE}\n"
            "Edit INPUT_FILE at the top of this script to your actual file path."
        )

    OUTPUT_DIR.mkdir(exist_ok=True)
    letters = extract_letters(INPUT_FILE)
    if not letters:
        raise ValueError("No Arabic letters were extracted from the input file.")

    alphabet = sorted(set(letters))
    total_counts = Counter(letters)
    total = len(letters)
    boundaries = make_equal_page_boundaries(total, STANDARD_PAGE_COUNT)

    # Build quarter-page units first. Each unit is one quarter of an
    # equal-length page-equivalent; larger requested units combine these.
    quarter_boundaries = np.linspace(0, total, STANDARD_PAGE_COUNT * 4 + 1, dtype=int)
    quarter_segments = [
        letters[int(quarter_boundaries[i]):int(quarter_boundaries[i + 1])]
        for i in range(STANDARD_PAGE_COUNT * 4)
    ]

    # Requested segment lengths expressed as number of quarter-page units.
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

    summary_rows = []
    all_probability_rows = []

    # Global whole-Quran PMF.
    with (OUTPUT_DIR / "whole_quran_letter_pmf.csv").open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["letter", "count", "probability", "percentage"])
        for letter in alphabet:
            count = total_counts[letter]
            probability = count / total
            writer.writerow([letter, count, f"{probability:.12f}", f"{100*probability:.8f}"])

    probability_distributions = {}

    for key, quarter_units, label in requested:
        blocks = []
        for start in range(0, len(quarter_segments), quarter_units):
            group = quarter_segments[start:start + quarter_units]
            block_letters = [ch for segment in group for ch in segment]
            if block_letters:
                blocks.append(block_letters)

        histogram_values = []
        for block_number, block in enumerate(blocks, start=1):
            counts = Counter(block)
            block_total = len(block)
            for letter in alphabet:
                probability = counts[letter] / block_total
                histogram_values.append(probability)
                all_probability_rows.append([
                    key, label, block_number, letter, counts[letter],
                    block_total, f"{probability:.12f}"
                ])

        # One histogram per requested segment size: distribution of
        # per-letter probabilities across all blocks of that size.
        plt.figure(figsize=(10, 6))
        plt.hist(histogram_values, bins=30, edgecolor="black")
        probability_distributions[label] = histogram_values
        plt.title(f"Quran: Histogram of Letter Probabilities ({label})")
        plt.xlabel("Probability of a letter within a segment")
        plt.ylabel("Number of letter-segment observations")
        plt.grid(axis="y", alpha=0.25)
        plt.tight_layout()
        image_path = OUTPUT_DIR / f"histogram_{key}.png"
        plt.savefig(image_path, dpi=180)
        plt.close()

        summary_rows.append([
            key, label, len(blocks), min(map(len, blocks)),
            max(map(len, blocks)), len(histogram_values)
        ])


    # Combined histogram for all requested segment sizes
    plt.figure(figsize=(14, 8))

    max_probability = max(
        max(values) for values in probability_distributions.values()
    )

    common_bins = np.linspace(0, max_probability, 31)

    for label, values in probability_distributions.items():
        plt.hist(
            values,
            bins=common_bins,
            density=True,
            histtype="step",
            linewidth=1.8,
            label=label
        )

    plt.title("Quran: Combined Histogram of Letter Probability Distributions")
    plt.xlabel("Probability of a letter within a segment")
    plt.ylabel("Probability Density")
    plt.legend(title="Segment Size")
    plt.grid(axis="y", alpha=0.25)
    plt.tight_layout()

    plt.savefig(
        OUTPUT_DIR / "combined_histogram.png",
        dpi=300
    )
    plt.close()



    # Draw one combined histogram for all segment sizes
    plt.figure(figsize=(14, 8))

    for label, values in probability_distributions.items():
        plt.hist(
            values,
            bins=30,
            histtype="step",
            linewidth=2,
            density=True,
            label=label
        )

    plt.title("Combined Quran Letter Probability Distributions")
    plt.xlabel("Letter Probability")
    plt.ylabel("Probability Density")
    plt.legend(title="Segment Size")
    plt.grid(alpha=0.3)
    plt.tight_layout()

    output_file = OUTPUT_DIR / "combined_histogram.png"
    plt.savefig(output_file, dpi=300)
    plt.close()

    print(f"Combined histogram saved at: {output_file.resolve()}")


    with (OUTPUT_DIR / "segment_summary.csv").open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["segment_key", "segment_size", "number_of_segments",
                         "min_letters_in_segment", "max_letters_in_segment",
                         "number_of_probability_observations"])
        writer.writerows(summary_rows)

    with (OUTPUT_DIR / "segment_letter_probabilities.csv").open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["segment_key", "segment_size", "segment_number",
                         "letter", "letter_count", "total_letters_in_segment", "probability"])
        writer.writerows(all_probability_rows)

    print("Quran letter distribution analysis completed.")
    print(f"Total extracted letters: {total:,}")
    print(f"Distinct letter categories: {len(alphabet)}")
    print(f"Assumed page equivalents: {STANDARD_PAGE_COUNT}")
    print(f"Average letters per page-equivalent: {total / STANDARD_PAGE_COUNT:.2f}")
    print("\nSegments:")
    for row in summary_rows:
        print(f"{row[1]}: {row[2]} segments; letters per segment {row[3]}..{row[4]}")
    print(f"\nResults saved in: {OUTPUT_DIR.resolve()}")


if __name__ == "__main__":
    main()
