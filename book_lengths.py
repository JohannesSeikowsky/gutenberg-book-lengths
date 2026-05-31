# Converts the per-book word counts in word_counts.csv into reader-friendly
# length estimates and writes them to book_lengths.csv. Each book gets a page
# count (words / 275), a reading-time estimate in hours (words / 15,000), and
# a genre-neutral length band from "very short" up through "massive".

import csv
from pathlib import Path

WORDS_PER_PAGE = 275
WORDS_PER_HOUR = 15000

IN_CSV = Path(__file__).parent / 'word_counts.csv'
OUT_CSV = Path(__file__).parent / 'book_lengths.csv'


def size_band(words: int) -> str:
    """Map a word count to a genre-neutral length label from 'very short' to 'massive'."""
    if words < 7_500:
        return 'very short'
    if words < 40_000:
        return 'short'
    if words < 80_000:
        return 'medium'
    if words < 110_000:
        return 'long'
    if words < 200_000:
        return 'very long'
    return 'massive'


def main() -> None:
    """Read word_counts.csv and write page, reading-time, and length-band estimates to book_lengths.csv."""
    with IN_CSV.open(encoding='utf-8') as f:
        rows = list(csv.DictReader(f))

    with OUT_CSV.open('w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['file', 'words', 'pages', 'reading_hours', 'size_band'])
        for r in rows:
            words = int(r['words'])
            pages = round(words / WORDS_PER_PAGE)
            hours = round(words / WORDS_PER_HOUR, 1)
            w.writerow([r['file'], words, pages, hours, size_band(words)])


if __name__ == '__main__':
    main()
