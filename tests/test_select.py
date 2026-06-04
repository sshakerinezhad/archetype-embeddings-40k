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
