# Legion Sort

Personality sorting system that matches users to Warhammer 40K Space Marine legions using embedding similarity. Tests whether modern embedding models can discover personality structure from fictional character dialogue — clustering by psychology/values rather than by topic.

See `.claude/masterplan.md` for full architecture and project plan.

## Setup

```bash
pip install -r requirements.txt
```

## Phase 1: Extract + Select Characters

### 1. Add novels

Drop epub files into `data/raw/`.

### 2. Extract text and dramatis personae

```bash
python src/extract.py
```

This extracts chapter text to `data/extracted/{book}/` and parses the dramatis personae into `reference/books.json`.

Options:
- `python src/extract.py --force` — re-extract books already processed
- `python src/extract.py path/to/file.epub` — process a specific file

### 3. Select characters to track

```bash
python src/select_characters.py
```

Walks through each book's dramatis personae. Select faction groups or individual characters to track. Selected characters are saved to `reference/characters.json` with legion, loyalty, and era metadata.

Options:
- `python src/select_characters.py --book "Angel Exterminatus"` — process a single book

## Project Structure

```
data/raw/           — source epub/txt files
data/extracted/     — extracted chapter text (per book)
data/tagged/        — attributed quotes + metadata (Phase 2)
data/embeddings/    — embedding vectors (Phase 3)
reference/          — characters.json + books.json
results/            — UMAP plots + clustering metrics
src/                — pipeline scripts
tests/              — pytest test suite
```

## Running Tests

```bash
python -m pytest tests/ -v
```
