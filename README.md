# gutenberg_book_lengths

Generates reader-friendly length estimates (page count, reading time, length band) for Project Gutenberg books so the website can show visitors how large a book is before they commit to reading it. `count_words.py` walks every `pg*.txt` file in `gutenberg_texts/`, strips Gutenberg's standard header/footer boilerplate, and counts the body words; `book_lengths.py` then converts each word count into pages (at 275 words/page), reading hours (at 15,000 words/hour), and a length label from `very short` through `massive`.

The word counter is built to scale to ~80k files: a process pool fans work across CPU cores, results stream to `word_counts.csv` as each file finishes, files already in the CSV are skipped on restart, and per-file failures (bad encoding, missing boilerplate markers) are logged to stderr without aborting the run. Redirect stderr to capture them, e.g. `python count_words.py 2> run.log`.
