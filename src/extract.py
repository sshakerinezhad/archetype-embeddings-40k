import re
import json
import argparse
import logging
from pathlib import Path

import ebooklib
from ebooklib import epub
from bs4 import BeautifulSoup

logging.basicConfig(level=logging.INFO, format="%(message)s")
log = logging.getLogger(__name__)


BLOCK_TAGS = {"p", "div", "br", "h1", "h2", "h3", "h4", "h5", "h6",
              "li", "tr", "blockquote", "section", "article"}


def html_to_text(html: str) -> str:
    if not html:
        return ""
    soup = BeautifulSoup(html, "lxml")
    for tag in soup.find_all(BLOCK_TAGS):
        tag.insert_before("\n")
    text = soup.get_text()
    text = re.sub(r"[^\S\n]+", " ", text)
    text = re.sub(r"\n\s*\n+", "\n\n", text)
    return text.strip()


def sanitize_title(title: str) -> str:
    title = title.lower().strip()
    title = re.sub(r"[^\w\s]", "", title)
    title = re.sub(r"\s+", "_", title)
    return title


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
    if not line[0].isupper():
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


def find_dramatis_personae_text(
    text_items: list[tuple[str, str]],
) -> tuple[str | None, int | None]:
    for idx, (_, text) in enumerate(text_items[:5]):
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
    for _, text in text_items[start_idx:]:
        if len(text.strip()) >= MIN_CHAPTER_LENGTH:
            chapters.append(text.strip())
    return chapters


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
