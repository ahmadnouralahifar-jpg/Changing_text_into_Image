
import os
import wave
import unicodedata

import numpy as np
import matplotlib.pyplot as plt


# مسیر فایل متن قرآن
quran_path = (
    r"C:\Users\Mohammad\Documents\GitHub"
    r"\projects\Quran_Research\data\quran_simple.txt"
)

# حروف مورد استفاده در پروژه
arabic_alphabet = [
    'ا', 'ب', 'ج', 'د', 'ه', 'و', 'ز', 'ح', 'ط',
    'ي', 'ك', 'ل', 'م', 'ن', 'س', 'ع', 'ف', 'ص',
    'ق', 'ر', 'ش', 'ت', 'ث', 'خ', 'ذ', 'ض', 'ظ',
    'غ', 'ء'
]

# یک فرکانس مشخص برای هر حرف
frequencies = {
    letter: 220 + index * 20
    for index, letter in enumerate(arabic_alphabet)
}


# یکسان‌سازی شکل‌های مختلف حروف

def normalize_letter(char):

    char = unicodedata.normalize("NFD", char)

    # حذف اعراب و نشانه‌های ترکیبی
    char = "".join(
        c for c in char
        if unicodedata.category(c) != "Mn"
    )

    replacements = {
        'أ': 'ا',
        'إ': 'ا',
        'آ': 'ا',
        'ٱ': 'ا',
        'ة': 'ه',
        'ى': 'ي',
        'ؤ': 'ء',
        'ئ': 'ء'
    }

    result = ""

    for c in char:
        c = replacements.get(c, c)

        if c in arabic_alphabet:
            result += c

    return result

# خواندن حروف سوره حمد
letters = []

with open(quran_path, "r", encoding="utf-8") as file:

    for line in file:

        parts = line.strip().split("|", 2)

        if len(parts) != 3:
            continue

        surah_number = parts[0]
        text = parts[2]

        if surah_number == "1":

            for char in text:

                letter = normalize_letter(char)

                if letter:
                    letters.append(letter)


print("تعداد حروف استخراج‌شده:", len(letters))


# تنظیمات صوت
sample_rate = 44100
total_duration = 30

duration_per_letter = total_duration / len(letters)

audio_parts = []

# تولید موج صوتی برای هر حرف
for letter in letters:

    frequency = frequencies[letter]

    number_of_samples = int(
        sample_rate * duration_per_letter
    )

    t = np.arange(number_of_samples) / sample_rate

    signal = np.sin(2 * np.pi * frequency * t)

    # کاهش صدای ابتدا و انتهای هر بخش
    fade_length = min(
        int(sample_rate * 0.005),
        number_of_samples // 2
    )

    if fade_length > 0:

        fade = np.linspace(0, 1, fade_length)

        signal[:fade_length] *= fade
        signal[-fade_length:] *= fade[::-1]

    audio_parts.append(signal)


# اتصال صداهای حروف
audio = np.concatenate(audio_parts)

# تبدیل به داده صوتی 16 بیتی
audio = audio / np.max(np.abs(audio))
audio = (audio * 32767).astype(np.int16)


# ذخیره فایل صوتی
output_path = "fatiha_audio.wav"

with wave.open(output_path, "wb") as wav_file:

    wav_file.setnchannels(1)
    wav_file.setsampwidth(2)
    wav_file.setframerate(sample_rate)

    wav_file.writeframes(audio.tobytes())


print("فایل صوتی ساخته شد:", output_path)
print("مدت صوت:", len(audio) / sample_rate, "ثانیه")


# رسم شکل موج
time = np.arange(len(audio)) / sample_rate

plt.figure(figsize=(14, 4))
plt.plot(time[:sample_rate], audio[:sample_rate])
plt.title("Audio Waveform - First Second")
plt.xlabel("Time (seconds)")
plt.ylabel("Amplitude")
plt.grid()
plt.show()


# رسم طیف‌نگار
plt.specgram(
    audio,
    NFFT=2048,
    Fs=sample_rate,
    noverlap=1536,
    vmin=-100
)

plt.title("Spectrogram of Quran Letter Frequencies")
plt.xlabel("Time (seconds)")
plt.ylabel("Frequency (Hz)")
plt.colorbar(label="Intensity")
plt.show()
