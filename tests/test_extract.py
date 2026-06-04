import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from extract import (
    html_to_text,
    sanitize_title,
    parse_character_line,
    is_faction_heading,
    parse_dramatis_personae,
    find_dramatis_personae_text,
    extract_chapters,
)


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
