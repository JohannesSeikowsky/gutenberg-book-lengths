# Counts words in each Project Gutenberg text in gutenberg_texts/ and writes
# results to word_counts.csv. Designed for ~80k files: a process pool fans out
# work across CPU cores, results stream to the CSV as they complete, files
# already recorded in the CSV are skipped on restart, and per-file failures
# (decode errors, missing markers) are logged to stderr without aborting the run.

import csv
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

MARKER_RE = re.compile(
    r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG E(?:BOOK|TEXT).*?\*\*\*(.*?)\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG',
    re.DOTALL,
)

SRC_DIR = Path(__file__).parent / 'gutenberg_texts'
OUT_CSV = Path(__file__).parent / 'word_counts.csv'
PROGRESS_EVERY = 1000


def extract_body(text: str) -> tuple[str, bool]:
    """Return (body, markers_found) — falls back to the full text if START/END markers are missing."""
    m = MARKER_RE.search(text)
    if m:
        return m.group(1), True
    return text, False


def count_words(body: str) -> int:
    """Count whitespace-split tokens, excluding any that contain no letters or digits."""
    return sum(1 for tok in body.split() if any(c.isalnum() for c in tok))


def process_file(path: Path) -> tuple[str, int | None, str]:
    """Worker: read and count one file, returning (filename, word_count_or_None, status) for the main process to log."""
    try:
        raw = path.read_bytes()
        try:
            text = raw.decode('utf-8-sig')
            status = 'ok'
        except UnicodeDecodeError:
            text = raw.decode('utf-8', errors='replace')
            status = 'decode_replaced'
        body, found = extract_body(text)
        if not found:
            status = 'no_markers' if status == 'ok' else f'{status}+no_markers'
        return path.name, count_words(body), status
    except Exception as e:
        return path.name, None, f'error:{type(e).__name__}:{e}'


def load_done(csv_path: Path) -> set[str]:
    """Return the set of filenames already recorded in csv_path so a resumed run can skip them."""
    if not csv_path.exists():
        return set()
    with csv_path.open(encoding='utf-8') as f:
        return {row['file'] for row in csv.DictReader(f) if row.get('file')}


def main() -> None:
    """Process every pg*.txt under SRC_DIR in parallel, streaming results to OUT_CSV and skipping files already recorded there."""
    done = load_done(OUT_CSV)
    todo = sorted(p for p in SRC_DIR.glob('pg*.txt') if p.name not in done)
    print(f'{len(done)} already done, {len(todo)} to process', file=sys.stderr)
    if not todo:
        return

    write_header = not OUT_CSV.exists()
    with OUT_CSV.open('a', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        if write_header:
            w.writerow(['file', 'words'])
        with ProcessPoolExecutor() as pool:
            for i, (name, words, status) in enumerate(pool.map(process_file, todo, chunksize=32), 1):
                if words is None:
                    print(f'SKIP {name}: {status}', file=sys.stderr)
                else:
                    if status != 'ok':
                        print(f'NOTE {name}: {status}', file=sys.stderr)
                    w.writerow([name, words])
                if i % PROGRESS_EVERY == 0:
                    f.flush()
                    print(f'{i}/{len(todo)}', file=sys.stderr)


if __name__ == '__main__':
    main()
