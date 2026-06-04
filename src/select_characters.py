import json
import argparse
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO, format="%(message)s")
log = logging.getLogger(__name__)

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
