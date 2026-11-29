"""Tests for the two-hand mirror tracing workbook."""

import pytest

from backend.app.constants.color_labels import Language
from backend.app.services.tracing import (
    REPEATS,
    STEPS,
    TEXT,
    WIDTH,
    _shape_points,
    build_tracing_html,
    mirror,
)


def test_steps_never_get_wider_or_bigger():
    """Progression only gets harder: path width and size never increase."""
    widths = [width for _, _, width in STEPS]
    sizes = [size for _, size, _ in STEPS]
    assert widths == sorted(widths, reverse=True)
    assert sizes == sorted(sizes, reverse=True)


def test_one_change_per_step():
    """Each step changes at most one of shape, size or width."""
    for before, after in zip(STEPS, STEPS[1:]):
        assert sum(a != b for a, b in zip(before, after)) == 1


@pytest.mark.parametrize("shape", sorted({shape for shape, _, _ in STEPS}))
def test_left_path_stays_in_left_half(shape):
    for size in (1.0, 0.7):
        points = _shape_points(shape, size)
        assert all(0 < x < WIDTH / 2 for x, _ in points)


def test_mirror_reflects_across_center():
    points = _shape_points("curve", 1.0)
    mirrored = mirror(points)
    assert all(abs(x + mx - WIDTH) < 1e-9 and y == my for (x, y), (mx, my) in zip(points, mirrored))
    assert all(x > WIDTH / 2 for x, _ in mirrored)


def test_every_step_printed_twice():
    html = build_tracing_html(["english"])
    assert html.count('class="trace"') == len(STEPS) * REPEATS
    for step in range(1, len(STEPS) + 1):
        assert html.count(f'data-step="{step}"') == REPEATS


def test_steps_and_start_limit_pages():
    html = build_tracing_html(["english"], steps=4, start=2)
    assert html.count('class="trace"') == 3 * REPEATS
    assert 'data-step="1"' not in html and 'data-step="5"' not in html


def test_pages_use_first_language_and_cover_shows_all():
    html = build_tracing_html(["vietnamese", "english"], name="Bố")
    assert TEXT[Language.VIETNAMESE]["start"] in html
    assert TEXT[Language.ENGLISH]["why"] in html
    assert TEXT[Language.ENGLISH]["start"] not in html
    assert "Bố" in html


def test_same_text_keys_in_every_language():
    keys = [set(text) for text in TEXT.values()]
    assert all(k == keys[0] for k in keys)


def test_no_steps_selected_raises():
    with pytest.raises(ValueError):
        build_tracing_html(["english"], start=len(STEPS) + 1)
