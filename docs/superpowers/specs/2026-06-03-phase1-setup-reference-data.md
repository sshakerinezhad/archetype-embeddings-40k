# Legion Sort — Phase 1 Implementation Plan

## Context

This is the first code written for the project. The repo currently has only planning docs (`IDEA.md`, `.claude/masterplan.md`, `.claude/workplan.md`, `.claude/scratchpad.md`) and a stub `README.md`.

Phase 1 creates the project scaffolding, reference data schemas, an epub extraction tool, and an interactive character selection CLI — everything the user needs before Phase 2 (dialogue extraction + LLM attribution) can begin.

**User's workflow after Phase 1:**
```
Drop epubs in data/raw/
  → python src/extract.py
    → chapters written to data/extracted/{book}/
    → dramatis personae parsed into reference/books.json
  → python src/select_characters.py
    → pick characters/factions from each book
    → reference/characters.json populated
  → Ready for Phase 2
```

---

## Files to Create

```
archetype-embeddings-40k/        (repo root)
├── data/
│   ├── raw/.gitkeep
│   ├── extracted/.gitkeep
│   ├── tagged/.gitkeep
│   └── embeddings/.gitkeep
├── src/
│   ├── extract.py               ← epub parser + dramatis personae extractor
│   └── select_characters.py     ← interactive character selection CLI
├── reference/
│   ├── characters.json          ← empty schema (populated by select tool)
│   └── books.json               ← empty schema (populated by extract.py)
├── results/
│   ├── plots/.gitkeep
│   └── metrics/.gitkeep
├── requirements.txt
└── README.md                    ← rewrite (currently a stub)
```

Placeholder files for Phase 2+ (`attribute.py`, `enrich.py`, `embed.py`, `analyze.py`) are NOT created now — they'll be written when those phases begin.

---

## Implementation Details

### 1. `requirements.txt`

All phases included so the user installs once:

```
ebooklib>=0.18
beautifulsoup4>=4.12
lxml>=5.0
anthropic>=0.40
openai>=1.50
numpy>=1.26
umap-learn>=0.5
scikit-learn>=1.4
matplotlib>=3.8
```

### 2. `reference/books.json` — Empty Schema

```json
{
  "books": []
}
```

Each entry (added by `extract.py`) follows this structure:

```json
{
  "title": "Angel Exterminatus",
  "file": "angel_exterminatus.epub",
  "dramatis_personae": {
    "The Iron Warriors": [
      {"name": "Perturabo", "description": "Primarch of the IV Legion"}
    ],
    "The Emperor's Children": [
      {"name": "Fulgrim", "description": "Primarch of the III Legion"}
    ]
  },
  "chapters_extracted": 24
}
```

The `dramatis_personae` dict preserves faction groupings from the book. Keys are faction headings, values are lists of `{name, description}` pairs.

### 3. `reference/characters.json` — Empty Schema

```json
{
  "characters": []
}
```

Each entry (added by `select_characters.py`) follows:

```json
{
  "name": "Perturabo",
  "aliases": ["Lord of Iron", "Hammer of Olympia"],
  "legion": "Iron Warriors",
  "loyalty": "traitor",
  "era_by_book": {
    "Angel Exterminatus": "mid_heresy"
  }
}
```

### 4. `src/extract.py` — The Tricky One

This is the most complex file. Two jobs: chapter extraction and dramatis personae parsing.

**Chapter extraction (straightforward):**
- Use `ebooklib.epub.read_epub()` to open the file
- Iterate spine items via `book.get_items_of_type(ebooklib.ITEM_DOCUMENT)`
- For each item, parse HTML with BeautifulSoup, extract text via `.get_text(separator='\n')`
- Strip excessive whitespace, skip items with negligible text (<100 chars — these are title pages, copyright, etc.)
- Detect chapter items: look for content containing chapter headings (`r'(?i)^(chapter|part)\s+[IVXLC\d]'` in the first few lines). Items without chapter headings that appear after the dramatis personae and before the first chapter get merged with the first chapter. 
- Write to `data/extracted/{sanitized_book_title}/chapter_{n:02d}.txt`
- Simpler heuristic is fine: most HH epubs structure one chapter per spine item. If heading detection fails, treat each substantial spine item (>500 chars) after the dramatis personae as a chapter.

**Dramatis personae parsing (the hard part):**

HH novels almost always have a "DRAMATIS PERSONAE" section in the front matter. The format is fairly consistent:

```
DRAMATIS PERSONAE

The Iron Warriors
Perturabo         Primarch of the IV Legion
Forrix            Triarch and First Captain
Kroeger           Captain of the Grand Company

The Emperor's Children  
Fulgrim           Primarch of the III Legion
Lucius            Lord Commander, the Eternal
```

Parsing strategy:
1. Scan early spine items (first 5) for text containing "DRAMATIS PERSONAE" (case-insensitive)
2. Extract text from that point until the first chapter heading or next major section
3. Split into lines, strip whitespace
4. Classify each non-empty line:
   - **Faction heading:** A line that does NOT contain a character-description separator. These are typically shorter, often all-caps or title-case group names like "The Iron Warriors" or "IMPERIAL PERSONAE". Heuristic: if the line has no comma/dash/tab separating a name from a description, and it's not excessively long, treat it as a faction heading.
   - **Character entry:** A line with a name followed by a description. Separators vary: multiple spaces, tab, comma+space, dash/en-dash. Try regex: `r'^([A-Z][a-z]+(?:\s+[a-z']+)*(?:\s+[A-Z][a-z]+)*)\s{2,}(.+)$'` for space-separated, then fallback patterns for comma/dash.
5. Build the faction-grouped dict. Characters before any faction heading go under "Ungrouped".

**Edge cases to handle gracefully:**
- No dramatis personae found → log warning, set `dramatis_personae` to `{}`, extraction still succeeds
- Unparseable lines → skip with warning (user can manually edit `books.json`)
- txt files → same logic but chapter detection via blank-line-surrounded headings
- Book already in `books.json` → skip (don't re-extract unless `--force` flag)

**CLI interface:**
```
python src/extract.py                    # process all files in data/raw/
python src/extract.py --force            # re-extract even if already in books.json
python src/extract.py path/to/file.epub  # process a single file
```

Use `argparse`. Print progress: which file is being processed, how many chapters found, how many characters parsed.

### 5. `src/select_characters.py`

Interactive CLI. No external TUI library — just `input()` and `print()`.

**Flow:**
1. Load `reference/books.json` and `reference/characters.json`
2. For each book in books.json that has a non-empty `dramatis_personae`:
   - Display faction-grouped character list with numbered groups
   - Prompt: select group numbers (comma-separated), `all`, `skip`, or individual character names
   - For each selected character not already in characters.json:
     - Auto-detect legion from faction group name (fuzzy match against the 4 target legions)
     - Prompt for: legion (with auto-detected default), loyalty, era for this book, aliases
   - For characters already in characters.json: just add the `era_by_book` entry for this book
3. Write updated `reference/characters.json`

**Smart defaults to reduce input friction:**
- Legion auto-detected from group name ("The Iron Warriors" → "Iron Warriors")
- If only 2 loyalty options, accept 't'/'l' shorthand
- Era accepts shorthand: 'gc', 'is', 'mh', 'lh'
- Aliases accept comma-separated list or empty to skip

**CLI:**
```
python src/select_characters.py              # walk through all books
python src/select_characters.py --book "Angel Exterminatus"  # single book
```

### 6. `README.md`

Rewrite the stub. Cover: what the project does (1 paragraph), how to set up (install deps), how to run Phase 1 (drop epubs, extract, select characters), and a pointer to `.claude/masterplan.md` for full architecture.

---

## Implementation Order

Steps 1-3 are independent and can execute in parallel. Steps 4-5 depend on 1-3 being done.

1. **Create directory structure** — all folders with `.gitkeep` for empty dirs
2. **Write `requirements.txt` + empty JSON schemas** — `reference/characters.json` and `reference/books.json`
3. **Write `README.md`**
4. **Write `src/extract.py`** — epub parsing + chapter splitting + dramatis personae extraction
5. **Write `src/select_characters.py`** — interactive character selection (depends on extract.py's output format)

---

## Verification

1. `python src/extract.py --help` runs without import errors
2. `python src/select_characters.py --help` runs without import errors
3. Drop a test epub in `data/raw/`, run `python src/extract.py`:
   - Chapters appear in `data/extracted/{book}/`
   - `reference/books.json` has an entry with dramatis personae
4. Run `python src/select_characters.py`:
   - Shows faction-grouped characters from the extracted book
   - Selecting groups populates `reference/characters.json`
   - Running again on same book shows existing characters as already tracked
5. JSON files are valid and match the schemas defined above

Note: verification step 3-4 requires the user to provide an actual epub file. Steps 1-2 can be verified immediately.
