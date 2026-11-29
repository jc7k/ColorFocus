"""
Japanese language support tests for ColorFocus.

These tests verify that Japanese ("japanese") is correctly implemented
in the shared JSON, backend modules, frontend modules, puzzle.html and the
printable workbook.

Japanese color words use common everyday forms: kanji for BLACK, BROWN,
PURPLE, BLUE, GRAY, YELLOW and katakana for PINK and ORANGE.
NEEDS NATIVE-SPEAKER CHECK.
"""

import json
import re
from pathlib import Path

from conftest import load_puzzle_html, load_puzzle_js

# Paths relative to project root
PROJECT_ROOT = Path(__file__).parent.parent
COLOR_LABELS_JSON_PATH = PROJECT_ROOT / "shared" / "color_labels.json"
UI_TEXT_JSON_PATH = PROJECT_ROOT / "shared" / "ui_text.json"

EXPECTED_JAPANESE_LABELS = {
    "BLACK": "黒",
    "BROWN": "茶色",
    "PURPLE": "紫",
    "BLUE": "青",
    "GRAY": "灰色",
    "PINK": "ピンク",
    "ORANGE": "オレンジ",
    "YELLOW": "黄色",
}

# Hiragana, katakana (incl. long-vowel mark) and CJK ideographs
JAPANESE_SCRIPT = re.compile(r"[぀-ヿ一-鿿]")


def load_json(path: Path) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


class TestJapaneseLanguageData:
    """Japanese labels in shared JSON and the backend Language enum."""

    def test_color_labels_json_contains_japanese_key_for_all_colors(self):
        color_labels = load_json(COLOR_LABELS_JSON_PATH)

        for token in EXPECTED_JAPANESE_LABELS:
            assert token in color_labels, f"Missing color token: {token}"
            assert "japanese" in color_labels[token], f"Color {token} missing 'japanese' key"

    def test_japanese_labels_match_expected_words(self):
        color_labels = load_json(COLOR_LABELS_JSON_PATH)

        for token, expected_label in EXPECTED_JAPANESE_LABELS.items():
            actual_label = color_labels[token]["japanese"]
            assert actual_label == expected_label, f"{token} should be '{expected_label}', got '{actual_label}'"

    def test_japanese_labels_are_unique(self):
        """Every color needs a distinct word or the puzzle cannot be solved."""
        color_labels = load_json(COLOR_LABELS_JSON_PATH)
        labels = [color_labels[token]["japanese"] for token in color_labels]
        assert len(set(labels)) == len(labels), f"Duplicate Japanese labels: {labels}"

    def test_backend_language_enum_includes_japanese(self):
        from backend.app.constants.color_labels import Language

        assert hasattr(Language, "JAPANESE"), "Language enum should have JAPANESE member"
        assert Language.JAPANESE.value == "japanese", (
            f"Language.JAPANESE should have value 'japanese', got '{Language.JAPANESE.value}'"
        )

    def test_get_color_label_works_with_japanese(self):
        from backend.app.constants.color_labels import Language, get_color_label
        from backend.app.constants.colors import ColorToken

        for token in ColorToken:
            label = get_color_label(token, Language.JAPANESE)
            expected = EXPECTED_JAPANESE_LABELS[token.value]
            assert label == expected, f"get_color_label({token}, JAPANESE) expected '{expected}', got '{label}'"


class TestJapaneseUIText:
    """Japanese strings in shared/ui_text.json."""

    def test_every_ui_text_key_has_japanese_text(self):
        ui_text = load_json(UI_TEXT_JSON_PATH)

        for key, translations in ui_text.items():
            assert "japanese" in translations, f"ui_text key '{key}' missing 'japanese'"
            assert translations["japanese"].strip(), f"ui_text key '{key}' has empty Japanese text"

    def test_japanese_text_is_translated_not_copied(self):
        """Japanese text must be written in Japanese script, not copied from English."""
        ui_text = load_json(UI_TEXT_JSON_PATH)

        for key, translations in ui_text.items():
            japanese = translations["japanese"]
            assert JAPANESE_SCRIPT.search(japanese), f"'{key}' Japanese text has no Japanese characters: {japanese!r}"
            assert japanese != translations["english"], f"'{key}' Japanese text is a copy of English"

    def test_japanese_text_keeps_placeholders(self):
        ui_text = load_json(UI_TEXT_JSON_PATH)

        for key, translations in ui_text.items():
            expected = set(re.findall(r"\{\w+\}", translations["english"]))
            actual = set(re.findall(r"\{\w+\}", translations["japanese"]))
            assert actual == expected, f"'{key}' placeholders {actual} should be {expected}"

    def test_japanese_language_descriptor_in_all_languages(self):
        ui_text = load_json(UI_TEXT_JSON_PATH)

        descriptor = ui_text["language_descriptor_japanese"]
        assert set(descriptor) == {"zh-TW", "english", "spanish", "vietnamese", "japanese"}
        assert descriptor["english"] == "Japanese word"
        assert descriptor["japanese"] == "日本語の単語"

    def test_backend_get_ui_text_works_with_japanese(self):
        from backend.app.constants.color_labels import Language
        from backend.app.constants.ui_text import get_ui_text

        assert get_ui_text("page_title", Language.JAPANESE) == "ColorFocus ストループパズル"


class TestJapaneseFrontend:
    """Japanese in puzzle.html and the frontend JavaScript modules."""

    def test_both_language_selectors_have_japanese_option(self):
        html_content = load_puzzle_html()

        assert html_content.count('<option value="japanese">Japanese</option>') == 2, (
            "Both #language and #modalLanguage should have a Japanese option"
        )

    def test_valid_languages_includes_japanese(self):
        js_content = load_puzzle_js()

        match = re.search(r"VALID_LANGUAGES\s*=\s*\[([^\]]*)\]", js_content)
        assert match, "VALID_LANGUAGES array not found"
        assert "'japanese'" in match.group(1), "VALID_LANGUAGES should include 'japanese'"

    def test_width_multiplier_defined_for_japanese(self):
        js_content = load_puzzle_js()

        match = re.search(r"widthMultipliers\s*=\s*\{([^}]*)\}", js_content)
        assert match, "widthMultipliers object not found"
        multiplier = re.search(r"japanese:\s*([\d.]+)", match.group(1))
        assert multiplier, "widthMultipliers should define japanese"
        assert float(multiplier.group(1)) == 4.6


class TestJapaneseWorkbook:
    """Japanese in the printable workbook."""

    def test_workbook_text_has_all_keys_in_japanese(self):
        from backend.app.constants.color_labels import Language
        from backend.app.services.workbook import LANGUAGE_NAMES, TEXT

        assert set(TEXT[Language.JAPANESE]) == set(TEXT[Language.ENGLISH])
        for key, value in TEXT[Language.JAPANESE].items():
            assert JAPANESE_SCRIPT.search(value), f"Workbook text '{key}' is not in Japanese: {value!r}"
        assert LANGUAGE_NAMES[Language.JAPANESE] == "日本語"

    def test_workbook_html_uses_japanese_words_and_font(self):
        from backend.app.services.workbook import CSS, build_workbook_html

        html = build_workbook_html(["japanese"], seed=3, puzzles=1)

        assert 'class="japanese"' in html
        assert "ColorFocus 練習帳" in html
        # Standard level puzzle 1 uses BLACK, BLUE and YELLOW
        for word in ("黒", "青", "黄色"):
            assert word in html, f"Workbook should print '{word}'"
        assert '.japanese { font-family: "Noto Sans CJK JP"' in CSS

    def test_workbook_japanese_tiles_fit_four_character_words(self):
        """オレンジ (4 full-width characters) must fit inside its tile."""
        from backend.app.constants.color_labels import Language
        from backend.app.models.puzzle import PuzzleCell
        from backend.app.constants.colors import ColorToken
        from backend.app.services.workbook import _grid_html

        cells = [PuzzleCell(word=ColorToken.ORANGE, ink_color=ColorToken.BLUE)] * 4
        html = _grid_html(cells, 2, Language.JAPANESE)
        tile_in = float(re.search(r"width:([\d.]+)in", html).group(1))
        font_pt = float(re.search(r"font-size:([\d.]+)pt", html).group(1))
        # Full-width characters are about 1em wide each
        assert 4 * font_pt <= tile_in * 72 * 0.85
