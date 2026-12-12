import re
from collections import Counter
import matplotlib.pyplot as plt
import numpy as np

# ========== ۱. خواندن متن ==========
# متن حافظ را در فایل hafez.txt قرار دهید (هر صفحه با یک خط جداکننده)
with open('hafez.txt', 'r', encoding='utf-8') as f:
    full_text = f.read()

# ========== ۲. تعریف حروف فارسی ==========
persian_letters = list('ءآابپتثجچحخدذرزژسشصضطظعغفقکگلمنوهی')

# ========== ۳. تابع شمارش حروف ==========
def count_letters(text):
    # فقط حروف فارسی را نگه می‌داریم
    letters_only = [ch for ch in text if ch in persian_letters]
    return Counter(letters_only)

# ========== ۴. تقسیم‌بندی به صفحات ==========
# فرض: هر صفحه با یک نشانه مثل '\n---PAGE---\n' جدا شده است
pages = full_text.split('\n---PAGE---\n')
# اگر جداکننده ندارید، می‌توانید بر اساس تعداد خطوط تقسیم کنید

# ========== ۵. محاسبه فراوانی برای بازه‌ها ==========
def get_freq_for_range(start_page, end_page):
    text_range = '\n'.join(pages[start_page-1:end_page])
    return count_letters(text_range)

ranges = {
    '1 صفحه': (1, 1),
    '2 صفحه': (1, 2),
    '3 صفحه': (1, 3),
    '4 صفحه': (1, 4),
    '5 صفحه': (1, 5),
    '10 صفحه': (1, 10),
    '20 صفحه': (1, 20),
}

freqs = {}
for name, (start, end) in ranges.items():
    freqs[name] = get_freq_for_range(start, end)

# ========== ۶. رسم هیستوگرام یکتا (Grouped Bar Chart) ==========
# برای خوانایی، فقط ۱۰ حرف پرتکرار را نمایش می‌دهیم
all_counts = Counter()
for f in freqs.values():
    all_counts.update(f)
top_letters = [letter for letter, _ in all_counts.most_common(10)]

x = np.arange(len(top_letters))
width = 0.1
fig, ax = plt.subplots(figsize=(14, 6))

for i, (name, freq) in enumerate(freqs.items()):
    counts = [freq.get(letter, 0) for letter in top_letters]
    ax.bar(x + i*width, counts, width, label=name)

ax.set_xlabel('حرف')
ax.set_ylabel('فراوانی')
ax.set_title('توزیع فراوانی حروف در بازه‌های مختلف - دیوان حافظ')
ax.set_xticks(x + width*3)
ax.set_xticklabels(top_letters)
ax.legend()
plt.tight_layout()
plt.savefig('hafez_grouped_hist.png')
plt.show()

# ========== ۷. هیستوگرام جداگانه برای کل کتاب ==========
freq_total = freqs['20 صفحه']
letters = [l for l in persian_letters if freq_total.get(l, 0) > 0]
counts = [freq_total[l] for l in letters]

plt.figure(figsize=(14, 6))
plt.bar(letters, counts, color='steelblue')
plt.xlabel('حرف')
plt.ylabel('فراوانی')
plt.title('توزیع فراوانی حروف در کل دیوان حافظ (۲۰ صفحه)')
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig('hafez_total_hist.png')
plt.show()