"""
Tests for the printable workbook builder and CLI.
"""

import re
from collections import Counter

import pytest

from backend.app.cli import main
from backend.app.constants.color_labels import Language
from backend.app.constants.colors import ColorToken
from backend.app.services.puzzle_generator import PuzzleGenerator
from backend.app.services.workbook import COUNTING_LEVELS, TEXT, build_workbook_html, print_label


class TestGridSize:
    """PuzzleGenerator grid_size option used by the workbook."""

    @pytest.mark.parametrize("size,colors", [(3, 3), (4, 4), (5, 4), (6, 5), (8, 8)])
    def test_grid_has_requested_size_and_every_color(self, size, colors):
        puzzle = PuzzleGenerator(seed=5, color_count=colors, grid_size=size).generate()
        assert len(puzzle.cells) == size
        assert all(len(row) == size for row in puzzle.cells)
        assert puzzle.metadata.rows == puzzle.metadata.cols == size
        counts = Counter(cell.ink_color for row in puzzle.cells for cell in row)
        assert len(counts) == colors
        assert max(counts.values()) - min(counts.values()) <= 1

    def test_default_is_still_8x8(self):
        puzzle = PuzzleGenerator(seed=5).generate()
        assert len(puzzle.cells) == 8 and len(puzzle.cells[0]) == 8


class TestWorkbookHtml:
    """Workbook HTML structure."""

    def test_same_seed_gives_same_workbook(self):
        assert build_workbook_html(["english"], seed=3) == build_workbook_html(["english"], seed=3)
        assert build_workbook_html(["english"], seed=3) != build_workbook_html(["english"], seed=4)

    def test_one_section_per_page(self):
        html = build_workbook_html(["zh-TW", "english"], seed=3, name="Mom")
        puzzles = len(COUNTING_LEVELS["standard"])
        # cover + puzzles per language + answer key + score log
        assert html.count("<section") == 1 + 2 * puzzles + 2
        assert "Mom" in html

    def test_challenge_level_uses_larger_grids(self):
        html = build_workbook_html(["english"], seed=3, level="challenge")
        size = COUNTING_LEVELS["challenge"][-1][0]
        assert html.count("<tr>") >= size  # largest grid has `size` rows
        assert html != build_workbook_html(["english"], seed=3)

    def test_puzzles_option_shortens_workbook(self):
        html = build_workbook_html(["zh-TW", "english"], seed=3, puzzles=2)
        assert html.count("<section") == 1 + 2 * 2 + 2

    def test_non_english_workbook_has_no_english_text(self):
        """Pages must be written in their own language, not English."""
        html = build_workbook_html(["zh-TW"], seed=3)
        # Visible text only: drop the stylesheet, tags, and the product name
        body = re.sub(r"<[^>]+>", " ", html.split("</style>")[1]).replace("ColorFocus", "").replace("&nbsp;", " ")
        assert not re.search(r"[A-Za-z]{3,}", body), re.findall(r"[A-Za-z]{3,}", body)
        assert TEXT[Language.ZH_TW]["count"] in body

    def test_every_language_has_all_text(self):
        keys = set(TEXT[Language.ENGLISH])
        assert all(set(TEXT[lang]) == keys for lang in Language)

    def test_american_spelling(self):
        html = build_workbook_html(["english"], seed=3)
        assert "colour" not in html and "grey" not in html

    def test_name_is_escaped(self):
        assert "<script>" not in build_workbook_html(["english"], name="<script>")

    def test_vietnamese_print_labels_use_diacritics(self):
        assert print_label(ColorToken.BLACK, Language.VIETNAMESE) == "Đen"
        assert print_label(ColorToken.BLUE, Language.VIETNAMESE) == "Xanh"
        assert print_label(ColorToken.BLUE, Language.ZH_TW) == "藍"


class TestCli:
    """Command-line entry point."""

    def test_workbook_command_writes_pdf(self, tmp_path):
        out = tmp_path / "wb.pdf"
        main(["workbook", "--languages", "zh-TW,english", "--seed", "2", "-o", str(out)])
        assert out.read_bytes().startswith(b"%PDF")

    def test_unknown_language_is_rejected(self, tmp_path):
        with pytest.raises(SystemExit):
            main(["workbook", "--languages", "klingon", "-o", str(tmp_path / "x.pdf")])
