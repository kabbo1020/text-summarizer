# Text Summarizer

**By Abdullah Tools** — summarize long articles, class notes, or reports
completely offline. No API key, no account, no internet, and no
third-party packages: just Python 3.10+ standard library.

It uses extractive summarization: sentences are scored by word
frequency (a classic TF-style signal) plus a small lead-position bonus,
and the best sentences are returned in their original order. Because it
only ever quotes the source text, it cannot invent facts.

## Features

- Summarize a file or piped stdin text
- Choose summary length in sentences (`-n`)
- Keyword extraction (`-k`)
- Word count, sentence count, and estimated reading time
- Machine-readable `--json` output for scripts
- Works fully offline; your text never leaves your computer

## Setup

```bash
git clone https://github.com/kabbo1020/text-summarizer.git
cd text-summarizer
```

No installation step is needed. Python 3.10 or newer is enough.

## Usage

```bash
# Summarize a file into at most 3 sentences
python3 summarizer.py examples/sample.txt

# Shorter summary, more keywords
python3 summarizer.py article.txt -n 2 -k 15

# Pipe text in
cat notes.txt | python3 summarizer.py -n 5

# JSON output for other tools
python3 summarizer.py article.txt --json
```

Example output:

```text
Solar power is growing quickly in rural villages. Solar panels give families light at night and power for phones. The cost of solar panels has fallen every year.

Keywords: solar, panels, power, villages, light, growing, quickly, rural, give, families
Words: 77 | Sentences: 8 | Reading time: 0.39 min
```

## Use as a library

```python
import summarizer

print(summarizer.summarize(long_text, max_sentences=3))
print(summarizer.keywords(long_text, limit=5))
print(summarizer.analyze(long_text))  # dict with summary + stats
```

## Tests

```bash
python3 -m unittest -v
```

## Limitations

Extractive summaries quote the original wording, so they read best on
factual articles and notes. Very short texts are returned unchanged.

## License

MIT — see [LICENSE](LICENSE).
