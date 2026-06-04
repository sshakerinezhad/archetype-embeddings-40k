# Phase 1: Setup + Reference Data — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Create project scaffolding, epub extraction tool, and interactive character selection CLI for the Legion Sort personality-embedding project.

**Architecture:** Two CLI tools — `extract.py` reads epub files and outputs chapter text + auto-parsed dramatis personae, `select_characters.py` lets the user interactively pick characters from extracted books. Both operate on shared JSON reference files. Pure functions are tested with pytest; CLI orchestration is verified manually.

**Tech Stack:** Python 3.11+, ebooklib, BeautifulSoup4, pytest

**Spec:** `docs/superpowers/specs/2026-06-03-phase1-setup-reference-data.md`

---

## File Map

```
CREATE  data/raw/.gitkeep
CREATE  data/extracted/.gitkeep
CREATE  data/tagged/.gitkeep
CREATE  data/embeddings/.gitkeep
CREATE  results/plots/.gitkeep
CREATE  results/metrics/.gitkeep
CREATE  reference/books.json              — empty schema {"books": []}
CREATE  reference/characters.json         — empty schema {"characters": []}
CREATE  requirements.txt                  — all project deps
CREATE  src/extract.py                    — epub parser + dramatis personae extractor
CREATE  src/select_characters.py          — interactive character selection CLI
CREATE  tests/test_extract.py             — unit tests for extract.py parsing logic
CREATE  tests/test_select.py              — unit tests for select_characters.py data logic
MODIFY  README.md                         — rewrite stub with project overview + usage
```

---

### Task 1: Project Scaffolding

**Files:**
- Create: `data/raw/.gitkeep`, `data/extracted/.gitkeep`, `data/tagged/.gitkeep`, `data/embeddings/.gitkeep`, `results/plots/.gitkeep`, `results/metrics/.gitkeep`, `reference/books.json`, `reference/characters.json`, `requirements.txt`

- [ ] **Step 1: Create directory structure**

Create all data directories with `.gitkeep` files:
```
data/raw/.gitkeep
data/extracted/.gitkeep
data/tagged/.gitkeep
data/embeddings/.gitkeep
results/plots/.gitkeep
results/metrics/.gitkeep
```

Each `.gitkeep` is an empty file.

- [ ] **Step 2: Write empty JSON schemas**

`reference/books.json`:
```json
{
  "books": []
}
```

`reference/characters.json`:
```json
{
  "characters": []
}
```

- [ ] **Step 3: Write requirements.txt**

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
pytest>=8.0
```

- [ ] **Step 4: Install dependencies**

Run: `pip install -r requirements.txt`
Expected: all packages install successfully

- [ ] **Step 5: Commit**

```bash
git add data/ results/ reference/ requirements.txt
git commit -m "scaffold project structure and dependencies"
```

---

### Task 2: Text Extraction Utilities (TDD)

**Files:**
- Create: `src/extract.py`
- Create: `tests/test_extract.py`

- [ ] **Step 1: Write failing tests for utility functions**

`tests/test_extract.py`:
```python
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from extract import html_to_text, sanitize_title


class TestHtmlToText:
    def test_strips_tags(self):
        assert html_to_text("<p>Hello <b>world</b></p>") == "Hello world"

    def test_preserves_line_breaks(self):
        result = html_to_text("<p>Line one</p><p>Line two</p>")
        assert "Line one" in result
        assert "Line two" in result

    def test_collapses_whitespace(self):
        result = html_to_text("<p>Too   many    spaces</p>")
        assert "  " not in result

    def test_empty_html(self):
        assert html_to_text("") == ""


class TestSanitizeTitle:
    def test_basic_title(self):
        assert sanitize_title("Angel Exterminatus") == "angel_exterminatus"

    def test_strips_punctuation(self):
        assert sanitize_title("Perturabo: The Hammer of Olympia") == "perturabo_the_hammer_of_olympia"

    def test_collapses_spaces(self):
        assert sanitize_title("The   Solar   War") == "the_solar_war"

    def test_strips_leading_trailing(self):
        assert sanitize_title("  Fulgrim  ") == "fulgrim"
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `python -m pytest tests/test_extract.py -v`
Expected: FAIL — `ModuleNotFoundError: No module named 'extract'`

- [ ] **Step 3: Implement utility functions**

`src/extract.py` (initial version — just utilities):
```python
import re
from bs4 import BeautifulSoup


def html_to_text(html: str) -> str:
    if not html:
        return ""
    soup = BeautifulSoup(html, "lxml")
    text = soup.get_text(separator="\n")
    text = re.sub(r"[^\S\n]+", " ", text)
    text = re.sub(r"\n\s*\n+", "\n\n", text)
    return text.strip()


def sanitize_title(title: str) -> str:
    title = title.lower().strip()
    title = re.sub(r"[^\w\s]", "", title)
    title = re.sub(r"\s+", "_", title)
    return title
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `python -m pytest tests/test_extract.py -v`
Expected: all 8 tests PASS

- [ ] **Step 5: Commit**

```bash
git add src/extract.py tests/test_extract.py
git commit -m "add text extraction utilities with tests"
```

---

### Task 3: Dramatis Personae Parser (TDD)

**Files:**
- Modify: `src/extract.py`
- Modify: `tests/test_extract.py`

- [ ] **Step 1: Write failing tests for DP parsing**

Append to `tests/test_extract.py`:
```python
from extract import parse_character_line, is_faction_heading, parse_dramatis_personae


class TestParseCharacterLine:
    def test_space_separated(self):
        name, desc = parse_character_line("Perturabo         Primarch of the IV Legion")
        assert name == "Perturabo"
        assert desc == "Primarch of the IV Legion"

    def test_comma_separated(self):
        name, desc = parse_character_line("Perturabo, Primarch of the IV Legion")
        assert name == "Perturabo"
        assert desc == "Primarch of the IV Legion"

    def test_dash_separated(self):
        name, desc = parse_character_line("Perturabo – Primarch of the IV Legion")
        assert name == "Perturabo"
        assert desc == "Primarch of the IV Legion"

    def test_multi_word_name(self):
        name, desc = parse_character_line("Saul Tarvitz      Captain of the Emperor's Children")
        assert name == "Saul Tarvitz"
        assert desc == "Captain of the Emperor's Children"

    def test_unparseable_returns_none(self):
        assert parse_character_line("") is None
        assert parse_character_line("   ") is None


class TestIsFactionHeading:
    def test_recognizes_faction(self):
        assert is_faction_heading("The Iron Warriors") is True
        assert is_faction_heading("IMPERIAL PERSONAE") is True
        assert is_faction_heading("The Emperor's Children") is True

    def test_rejects_character_line(self):
        assert is_faction_heading("Perturabo         Primarch of the IV Legion") is False

    def test_rejects_empty(self):
        assert is_faction_heading("") is False


class TestParseDramatisPersonae:
    def test_basic_parsing(self):
        text = """The Iron Warriors
Perturabo         Primarch of the IV Legion
Forrix            Triarch and First Captain

The Emperor's Children
Fulgrim           Primarch of the III Legion
Lucius            Lord Commander, the Eternal"""

        result = parse_dramatis_personae(text)
        assert "The Iron Warriors" in result
        assert "The Emperor's Children" in result
        assert len(result["The Iron Warriors"]) == 2
        assert result["The Iron Warriors"][0]["name"] == "Perturabo"
        assert result["The Emperor's Children"][1]["name"] == "Lucius"

    def test_characters_before_any_faction(self):
        text = """Malcador         Regent of Terra
The Imperial Fists
Rogal Dorn       Primarch of the VII Legion"""

        result = parse_dramatis_personae(text)
        assert "Ungrouped" in result
        assert result["Ungrouped"][0]["name"] == "Malcador"

    def test_empty_text(self):
        assert parse_dramatis_personae("") == {}

    def test_unparseable_lines_skipped(self):
        text = """The Iron Warriors
Perturabo         Primarch of the IV Legion
somejunkline
Forrix            Triarch"""

        result = parse_dramatis_personae(text)
        assert len(result["The Iron Warriors"]) == 2
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `python -m pytest tests/test_extract.py -v -k "Dramatis or CharacterLine or FactionHeading"`
Expected: FAIL — `ImportError: cannot import name 'parse_character_line'`

- [ ] **Step 3: Implement DP parsing functions**

Append to `src/extract.py`:
```python
def parse_character_line(line: str) -> tuple[str, str] | None:
    line = line.strip()
    if not line:
        return None

    patterns = [
        r"^(.+?)\s{2,}(.+)$",
        r"^(.+?)\s*[–—-]\s*(.+)$",
        r"^(.+?),\s+(.+)$",
    ]
    for pattern in patterns:
        m = re.match(pattern, line)
        if m:
            name, desc = m.group(1).strip(), m.group(2).strip()
            if name and desc and len(name) < 60:
                return name, desc
    return None


def is_faction_heading(line: str) -> bool:
    line = line.strip()
    if not line or len(line) > 80:
        return False
    if parse_character_line(line) is not None:
        return False
    if len(line.split()) > 8:
        return False
    return True


def parse_dramatis_personae(text: str) -> dict[str, list[dict]]:
    if not text.strip():
        return {}

    result = {}
    current_faction = None

    for line in text.split("\n"):
        line = line.strip()
        if not line:
            continue

        if is_faction_heading(line):
            current_faction = line
            if current_faction not in result:
                result[current_faction] = []
            continue

        parsed = parse_character_line(line)
        if parsed:
            name, desc = parsed
            faction_key = current_faction or "Ungrouped"
            if faction_key not in result:
                result[faction_key] = []
            result[faction_key].append({"name": name, "description": desc})

    return result
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `python -m pytest tests/test_extract.py -v`
Expected: all tests PASS

- [ ] **Step 5: Commit**

```bash
git add src/extract.py tests/test_extract.py
git commit -m "add dramatis personae parser with tests"
```

---

### Task 4: Chapter Extraction + DP Detection from Epub

**Files:**
- Modify: `src/extract.py`
- Modify: `tests/test_extract.py`

- [ ] **Step 1: Write failing tests for DP detection and chapter extraction**

Append to `tests/test_extract.py`:
```python
from extract import find_dramatis_personae_text, extract_chapters


class TestFindDramatisPersonaeText:
    def test_finds_dp_section(self):
        items = [
            ("title", "Some Book Title"),
            ("dp", "DRAMATIS PERSONAE\n\nThe Iron Warriors\nPerturabo   Primarch"),
            ("ch1", "Chapter One\n\nThe fortress loomed..."),
        ]
        dp_text, dp_idx = find_dramatis_personae_text(items)
        assert "Perturabo" in dp_text
        assert dp_idx == 1

    def test_case_insensitive(self):
        items = [("dp", "Dramatis Personae\n\nFulgrim   Primarch")]
        dp_text, dp_idx = find_dramatis_personae_text(items)
        assert "Fulgrim" in dp_text

    def test_no_dp_returns_none(self):
        items = [("ch1", "Chapter One\n\nText here")]
        dp_text, dp_idx = find_dramatis_personae_text(items)
        assert dp_text is None
        assert dp_idx is None


class TestExtractChapters:
    def test_extracts_substantial_items(self):
        items = [
            ("title", "Short"),
            ("dp", "DRAMATIS PERSONAE\nStuff"),
            ("ch1", "A" * 600),
            ("ch2", "B" * 600),
        ]
        chapters = extract_chapters(items, dp_item_idx=1)
        assert len(chapters) == 2
        assert "A" * 100 in chapters[0]

    def test_skips_small_items(self):
        items = [
            ("dp", "DRAMATIS PERSONAE\nStuff"),
            ("small", "tiny"),
            ("ch1", "C" * 600),
        ]
        chapters = extract_chapters(items, dp_item_idx=0)
        assert len(chapters) == 1

    def test_no_dp_index_uses_all(self):
        items = [("ch1", "D" * 600), ("ch2", "E" * 600)]
        chapters = extract_chapters(items, dp_item_idx=None)
        assert len(chapters) == 2
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `python -m pytest tests/test_extract.py -v -k "FindDramatis or ExtractChapters"`
Expected: FAIL — `ImportError`

- [ ] **Step 3: Implement detection and chapter extraction**

Append to `src/extract.py`:
```python
def find_dramatis_personae_text(
    text_items: list[tuple[str, str]],
) -> tuple[str | None, int | None]:
    for idx, (item_id, text) in enumerate(text_items[:5]):
        if re.search(r"dramatis\s+personae", text, re.IGNORECASE):
            dp_match = re.split(r"(?i)dramatis\s+personae", text, maxsplit=1)
            dp_text = dp_match[1] if len(dp_match) > 1 else text
            dp_text = re.split(
                r"(?im)^(chapter|part|prologue)\s+[IVXLC\d]", dp_text
            )[0]
            return dp_text.strip(), idx
    return None, None


MIN_CHAPTER_LENGTH = 500


def extract_chapters(
    text_items: list[tuple[str, str]], dp_item_idx: int | None
) -> list[str]:
    start_idx = (dp_item_idx + 1) if dp_item_idx is not None else 0
    chapters = []
    for item_id, text in text_items[start_idx:]:
        if len(text.strip()) >= MIN_CHAPTER_LENGTH:
            chapters.append(text.strip())
    return chapters
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `python -m pytest tests/test_extract.py -v`
Expected: all tests PASS

- [ ] **Step 5: Commit**

```bash
git add src/extract.py tests/test_extract.py
git commit -m "add chapter extraction and DP detection logic"
```

---

### Task 5: extract.py CLI + Epub Orchestration

**Files:**
- Modify: `src/extract.py`

- [ ] **Step 1: Add epub processing and CLI**

Append to `src/extract.py`:
```python
import json
import argparse
import logging
from pathlib import Path

import ebooklib
from ebooklib import epub

logging.basicConfig(level=logging.INFO, format="%(message)s")
log = logging.getLogger(__name__)

REPO_ROOT = Path(__file__).parent.parent
DATA_RAW = REPO_ROOT / "data" / "raw"
DATA_EXTRACTED = REPO_ROOT / "data" / "extracted"
BOOKS_JSON = REPO_ROOT / "reference" / "books.json"


def read_epub_items(filepath: Path) -> list[tuple[str, str]]:
    book = epub.read_epub(str(filepath), options={"ignore_ncx": True})
    items = []
    for item in book.get_items_of_type(ebooklib.ITEM_DOCUMENT):
        raw_html = item.get_content().decode("utf-8", errors="replace")
        text = html_to_text(raw_html)
        if text:
            items.append((item.get_name(), text))
    return items


def load_books_json() -> dict:
    if BOOKS_JSON.exists():
        return json.loads(BOOKS_JSON.read_text(encoding="utf-8"))
    return {"books": []}


def save_books_json(data: dict) -> None:
    BOOKS_JSON.write_text(
        json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8"
    )


def book_already_processed(books_data: dict, filename: str) -> bool:
    return any(b["file"] == filename for b in books_data["books"])


def process_epub(filepath: Path, force: bool = False) -> None:
    filename = filepath.name
    books_data = load_books_json()

    if not force and book_already_processed(books_data, filename):
        log.info(f"Skipping {filename} (already processed, use --force to re-extract)")
        return

    log.info(f"Processing: {filename}")
    text_items = read_epub_items(filepath)
    log.info(f"  Found {len(text_items)} spine items")

    dp_text, dp_idx = find_dramatis_personae_text(text_items)
    dramatis = {}
    if dp_text:
        dramatis = parse_dramatis_personae(dp_text)
        char_count = sum(len(v) for v in dramatis.values())
        log.info(f"  Dramatis personae: {char_count} characters in {len(dramatis)} factions")
    else:
        log.warning(f"  No dramatis personae found")

    chapters = extract_chapters(text_items, dp_idx)
    log.info(f"  Chapters extracted: {len(chapters)}")

    title = filepath.stem
    book_dir = DATA_EXTRACTED / sanitize_title(title)
    book_dir.mkdir(parents=True, exist_ok=True)

    for i, chapter_text in enumerate(chapters):
        chapter_path = book_dir / f"chapter_{i + 1:02d}.txt"
        chapter_path.write_text(chapter_text, encoding="utf-8")

    books_data["books"] = [
        b for b in books_data["books"] if b["file"] != filename
    ]
    books_data["books"].append({
        "title": title,
        "file": filename,
        "dramatis_personae": dramatis,
        "chapters_extracted": len(chapters),
    })
    save_books_json(books_data)
    log.info(f"  Saved to {book_dir}")


def main():
    parser = argparse.ArgumentParser(
        description="Extract chapters and dramatis personae from epub/txt files."
    )
    parser.add_argument(
        "files", nargs="*", help="Specific files to process (default: all in data/raw/)"
    )
    parser.add_argument(
        "--force", action="store_true", help="Re-extract even if already processed"
    )
    args = parser.parse_args()

    if args.files:
        paths = [Path(f) for f in args.files]
    else:
        paths = sorted(DATA_RAW.glob("*.epub")) + sorted(DATA_RAW.glob("*.txt"))

    if not paths:
        log.info("No epub/txt files found. Drop files in data/raw/ and run again.")
        return

    for filepath in paths:
        if not filepath.exists():
            log.error(f"File not found: {filepath}")
            continue
        process_epub(filepath, force=args.force)

    log.info("Done.")


if __name__ == "__main__":
    main()
```

- [ ] **Step 2: Move imports to top of file**

Reorganize `src/extract.py` so all imports are at the top:
```python
import re
import json
import argparse
import logging
from pathlib import Path

import ebooklib
from ebooklib import epub
from bs4 import BeautifulSoup
```

Remove duplicate `import re` and `from bs4 import BeautifulSoup` from earlier in the file.

- [ ] **Step 3: Verify CLI runs**

Run: `python src/extract.py --help`
Expected: prints help text with `files`, `--force` arguments, no errors.

Run: `python src/extract.py`
Expected: prints "No epub/txt files found. Drop files in data/raw/ and run again."

- [ ] **Step 4: Run full test suite**

Run: `python -m pytest tests/test_extract.py -v`
Expected: all tests PASS

- [ ] **Step 5: Commit**

```bash
git add src/extract.py
git commit -m "add extract.py CLI with epub processing pipeline"
```

---

### Task 6: Character Selection Data Logic (TDD)

**Files:**
- Create: `src/select_characters.py`
- Create: `tests/test_select.py`

- [ ] **Step 1: Write failing tests**

`tests/test_select.py`:
```python
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from select_characters import detect_legion, find_character, ERA_SHORTCUTS, LEGIONS


class TestDetectLegion:
    def test_exact_match(self):
        assert detect_legion("Iron Warriors") == "Iron Warriors"

    def test_with_the_prefix(self):
        assert detect_legion("The Iron Warriors") == "Iron Warriors"

    def test_case_insensitive(self):
        assert detect_legion("the emperor's children") == "Emperor's Children"

    def test_partial_match(self):
        assert detect_legion("Iron Warriors Legion") == "Iron Warriors"

    def test_no_match(self):
        assert detect_legion("Imperial Personae") is None
        assert detect_legion("Remembrancers") is None


class TestFindCharacter:
    def test_finds_by_name(self):
        chars = [
            {"name": "Perturabo", "legion": "Iron Warriors"},
            {"name": "Fulgrim", "legion": "Emperor's Children"},
        ]
        result = find_character(chars, "Perturabo")
        assert result is not None
        assert result["legion"] == "Iron Warriors"

    def test_case_insensitive(self):
        chars = [{"name": "Perturabo", "legion": "Iron Warriors"}]
        assert find_character(chars, "perturabo") is not None

    def test_not_found(self):
        chars = [{"name": "Perturabo", "legion": "Iron Warriors"}]
        assert find_character(chars, "Fulgrim") is None

    def test_empty_list(self):
        assert find_character([], "Perturabo") is None


class TestConstants:
    def test_four_legions(self):
        assert len(LEGIONS) == 4
        assert "Iron Warriors" in LEGIONS
        assert "Imperial Fists" in LEGIONS
        assert "Emperor's Children" in LEGIONS
        assert "Salamanders" in LEGIONS

    def test_era_shortcuts(self):
        assert ERA_SHORTCUTS["gc"] == "great_crusade"
        assert ERA_SHORTCUTS["is"] == "isstvan"
        assert ERA_SHORTCUTS["mh"] == "mid_heresy"
        assert ERA_SHORTCUTS["lh"] == "late_heresy"
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `python -m pytest tests/test_select.py -v`
Expected: FAIL — `ModuleNotFoundError`

- [ ] **Step 3: Implement data logic**

`src/select_characters.py` (initial — data functions only):
```python
import json
from pathlib import Path

REPO_ROOT = Path(__file__).parent.parent
BOOKS_JSON = REPO_ROOT / "reference" / "books.json"
CHARACTERS_JSON = REPO_ROOT / "reference" / "characters.json"

LEGIONS = ["Iron Warriors", "Imperial Fists", "Emperor's Children", "Salamanders"]

ERA_SHORTCUTS = {
    "gc": "great_crusade",
    "is": "isstvan",
    "mh": "mid_heresy",
    "lh": "late_heresy",
}

ERA_VALUES = list(ERA_SHORTCUTS.values())


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def save_json(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def detect_legion(faction_name: str) -> str | None:
    normalized = faction_name.lower().strip()
    for legion in LEGIONS:
        if legion.lower() in normalized:
            return legion
    return None


def find_character(characters: list[dict], name: str) -> dict | None:
    name_lower = name.lower()
    for char in characters:
        if char["name"].lower() == name_lower:
            return char
    return None
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `python -m pytest tests/test_select.py -v`
Expected: all tests PASS

- [ ] **Step 5: Commit**

```bash
git add src/select_characters.py tests/test_select.py
git commit -m "add character selection data logic with tests"
```

---

### Task 7: select_characters.py Interactive CLI

**Files:**
- Modify: `src/select_characters.py`

- [ ] **Step 1: Add interactive display and prompts**

Append to `src/select_characters.py`:
```python
import argparse
import logging

logging.basicConfig(level=logging.INFO, format="%(message)s")
log = logging.getLogger(__name__)


def resolve_era(raw: str) -> str | None:
    raw = raw.strip().lower()
    if raw in ERA_SHORTCUTS:
        return ERA_SHORTCUTS[raw]
    if raw in ERA_VALUES:
        return raw
    return None


def display_book(book: dict) -> dict[int, tuple[str, list[dict]]]:
    print(f"\n{'=' * 60}")
    print(f"  {book['title']}")
    print(f"{'=' * 60}")

    group_map = {}
    idx = 1
    for faction, characters in book["dramatis_personae"].items():
        print(f"\n  [{idx}] {faction}")
        for char in characters:
            print(f"      - {char['name']} ({char['description']})")
        group_map[idx] = (faction, characters)
        idx += 1

    print()
    return group_map


def prompt_character_details(
    name: str, description: str, faction: str, book_title: str
) -> dict:
    detected_legion = detect_legion(faction)
    default_legion = detected_legion or ""

    print(f"\n  --- New character: {name} ---")

    legion = input(f"    Legion [{default_legion}]: ").strip()
    if not legion:
        legion = default_legion
    if legion not in LEGIONS:
        print(f"    Warning: '{legion}' is not one of the 4 target legions.")

    loyalty = ""
    while loyalty not in ("loyalist", "traitor"):
        raw = input("    Loyalty (l=loyalist / t=traitor): ").strip().lower()
        if raw in ("l", "loyalist"):
            loyalty = "loyalist"
        elif raw in ("t", "traitor"):
            loyalty = "traitor"

    era = None
    while era is None:
        raw = input("    Era (gc/is/mh/lh): ").strip()
        era = resolve_era(raw)
        if era is None:
            print("    Invalid. Use: gc (great_crusade), is (isstvan), mh (mid_heresy), lh (late_heresy)")

    aliases_raw = input("    Aliases (comma-separated, or Enter to skip): ").strip()
    aliases = [a.strip() for a in aliases_raw.split(",") if a.strip()] if aliases_raw else []

    return {
        "name": name,
        "aliases": aliases,
        "legion": legion,
        "loyalty": loyalty,
        "era_by_book": {book_title: era},
    }


def process_book(book: dict, characters_data: dict) -> None:
    if not book.get("dramatis_personae"):
        log.info(f"Skipping {book['title']} (no dramatis personae)")
        return

    group_map = display_book(book)

    selection = input("  Select groups (numbers, 'all', or 'skip'): ").strip().lower()

    if selection == "skip":
        return

    if selection == "all":
        selected_groups = list(group_map.keys())
    else:
        try:
            selected_groups = [int(x.strip()) for x in selection.split(",")]
        except ValueError:
            log.error("Invalid selection. Skipping book.")
            return

    characters = characters_data["characters"]

    for group_idx in selected_groups:
        if group_idx not in group_map:
            log.warning(f"  Invalid group number: {group_idx}")
            continue

        faction, chars = group_map[group_idx]
        for char in chars:
            existing = find_character(characters, char["name"])
            if existing:
                if book["title"] not in existing.get("era_by_book", {}):
                    era = None
                    while era is None:
                        raw = input(
                            f"    {char['name']} already tracked. Era for {book['title']} (gc/is/mh/lh): "
                        ).strip()
                        era = resolve_era(raw)
                    existing["era_by_book"][book["title"]] = era
                    print(f"    Updated {char['name']} with era for {book['title']}")
                else:
                    print(f"    {char['name']} already tracked for this book")
            else:
                details = prompt_character_details(
                    char["name"], char["description"], faction, book["title"]
                )
                characters.append(details)
                print(f"    Added {char['name']}")


def main():
    parser = argparse.ArgumentParser(
        description="Interactively select characters from extracted books."
    )
    parser.add_argument(
        "--book", help="Process only this book title"
    )
    args = parser.parse_args()

    books_data = load_json(BOOKS_JSON)
    characters_data = load_json(CHARACTERS_JSON)

    if not books_data["books"]:
        print("No books in reference/books.json. Run extract.py first.")
        return

    for book in books_data["books"]:
        if args.book and book["title"] != args.book:
            continue
        process_book(book, characters_data)

    save_json(CHARACTERS_JSON, characters_data)
    char_count = len(characters_data["characters"])
    print(f"\nDone. {char_count} characters in reference/characters.json")


if __name__ == "__main__":
    main()
```

- [ ] **Step 2: Verify CLI runs**

Run: `python src/select_characters.py --help`
Expected: prints help text with `--book` argument, no errors.

Run: `python src/select_characters.py`
Expected: prints "No books in reference/books.json. Run extract.py first."

- [ ] **Step 3: Run full test suite**

Run: `python -m pytest tests/ -v`
Expected: all tests PASS

- [ ] **Step 4: Commit**

```bash
git add src/select_characters.py
git commit -m "add interactive character selection CLI"
```

---

### Task 8: README + Final Verification

**Files:**
- Modify: `README.md`

- [ ] **Step 1: Rewrite README**

`README.md`:
```markdown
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
```

- [ ] **Step 2: Run full test suite one final time**

Run: `python -m pytest tests/ -v`
Expected: all tests PASS

- [ ] **Step 3: Verify extract.py --help and select_characters.py --help**

Run: `python src/extract.py --help && python src/select_characters.py --help`
Expected: both print help text without errors

- [ ] **Step 4: Commit**

```bash
git add README.md
git commit -m "add project README with setup and usage instructions"
```

---

## Post-Implementation: Manual Verification with Real Epub

After all tasks are complete, the user should:

1. Drop a real HH epub in `data/raw/`
2. Run `python src/extract.py`
3. Check `reference/books.json` — verify dramatis personae parsed correctly with faction groupings
4. Check `data/extracted/{book}/` — verify chapter files contain readable text
5. Run `python src/select_characters.py` — verify interactive selection works
6. Check `reference/characters.json` — verify selected characters have correct schema

If the dramatis personae parsing misses characters or groups them wrong, manually edit `reference/books.json` — the format is simple enough to fix by hand.
