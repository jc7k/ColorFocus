"""
Printable two-hand mirror tracing workbook for ColorFocus.

Each landscape page shows a path on the left half and its mirror image on the
right half. The reader traces both at the same time, one hand on each side, so
the stronger hand can help guide the weaker one. Steps get harder very slowly:
only one thing changes per step (shape, size or path width), and every step is
printed twice so the reader meets the same path again before moving on.

Usage:
    from backend.app.services.tracing import build_tracing_html
    from backend.app.services.workbook import write_pdf

    write_pdf(build_tracing_html(["vietnamese", "english"], name="Bố"), "trace.pdf")
"""

import html
import math
from typing import Dict, List, Optional, Sequence, Tuple

from backend.app.constants.color_labels import Language
from backend.app.services.workbook import CSS, LANGUAGE_NAMES, _faces

# Steps, easiest first: (shape, size, path width). Width is in 1/100 inch.
STEPS: List[Tuple[str, float, int]] = [
    ("down", 1.0, 60),
    ("out", 1.0, 60),
    ("diagonal", 1.0, 60),
    ("curve", 1.0, 60),
    ("curve", 1.0, 46),
    ("wave2", 1.0, 46),
    ("circle", 1.0, 46),
    ("circle", 1.0, 34),
    ("zigzag", 1.0, 34),
    ("wave3", 1.0, 34),
    ("wave3", 0.75, 34),
    ("circle", 0.75, 34),
]
REPEATS = 2  # Each step is printed this many times

# Drawing area: 1000 x 500 units (1 unit = 1/100 inch). The left half is 0-500.
WIDTH, HEIGHT, CENTER = 1000, 500, 500

# All reader-facing text. Vietnamese NEEDS NATIVE-SPEAKER CHECK.
TEXT: Dict[Language, Dict[str, str]] = {
    Language.ENGLISH: {
        "title": "ColorFocus Two-Hand Tracing",
        "why_h": "Why this helps",
        "why": "When both hands move together in a mirror image, your stronger hand helps guide your weaker "
        "hand. Each time you practice, you give your brain a chance to strengthen the connections that move "
        "your hand. Slow, steady practice is what counts. Neatness does not.",
        "how_h": "How to do it",
        "how1": "Sit at a table. Tape the page down so it does not slide.",
        "how2": "Hold a thick marker in each hand. Wrapping foam or tape around it makes it easier to hold. "
        "If holding a marker is hard, use your fingers. That counts too.",
        "how3": "Put each hand on its green dot. Move both hands at the same time, slowly, to the stars.",
        "how4": "Rest whenever you like. A few minutes at a time is plenty. Doing a page again is just as good "
        "as doing a new one.",
        "success": "You succeed on a page when both hands reach the star. Going outside the path is normal and fine.",
        "note": "This is a home exercise, not a medical treatment. Ask your therapist before you start. "
        "If anything hurts, stop.",
        "page": "Page",
        "left": "Left hand",
        "right": "Right hand",
        "start": "A gentle warm-up. Take your time.",
        "again": "The same path again. It often feels easier the second time.",
        "keep": "Nice work! Keep going.",
        "done": "Well done! You finished every page.",
        "feel": "How did it feel?",
        "log": "My practice",
        "date": "Date",
        "notes": "Notes",
        "helper_h": "For the helper",
        "helper": "Sit beside the reader. If the left hand often drifts off its path, or the left side of the "
        "page gets skipped, tell the therapist. Keep sessions short and stop before tiredness sets in.",
    },
    Language.VIETNAMESE: {
        "title": "ColorFocus – Tập đồ hình bằng hai tay",
        "why_h": "Vì sao bài tập này có ích",
        "why": "Khi hai tay cùng di chuyển đối xứng như soi gương, tay khỏe hơn sẽ giúp dẫn dắt tay yếu hơn. "
        "Mỗi lần luyện tập là một cơ hội để não củng cố các kết nối điều khiển bàn tay. Điều quan trọng là "
        "luyện tập chậm rãi và đều đặn, không cần phải đẹp.",
        "how_h": "Cách làm",
        "how1": "Ngồi tại bàn. Dán băng keo giữ tờ giấy để giấy không bị trượt.",
        "how2": "Mỗi tay cầm một cây bút lông to. Quấn mút xốp hoặc băng keo quanh bút sẽ dễ cầm hơn. "
        "Nếu khó cầm bút, hãy dùng ngón tay. Như vậy cũng rất tốt.",
        "how3": "Đặt mỗi tay lên chấm xanh lá của nó. Di chuyển cả hai tay cùng lúc, thật chậm, đến ngôi sao.",
        "how4": "Nghỉ bất cứ lúc nào bạn muốn. Mỗi lần vài phút là đủ. Làm lại một trang cũng tốt như làm trang mới.",
        "success": "Bạn đã thành công khi cả hai tay đến được ngôi sao. Đi ra ngoài đường kẻ là chuyện bình thường.",
        "note": "Đây là bài tập tại nhà, không phải phương pháp điều trị y khoa. Hãy hỏi chuyên viên trị liệu "
        "trước khi bắt đầu. Nếu thấy đau, hãy dừng lại.",
        "page": "Trang",
        "left": "Tay trái",
        "right": "Tay phải",
        "start": "Khởi động nhẹ nhàng. Cứ thong thả.",
        "again": "Lại đường này một lần nữa. Lần thứ hai thường thấy dễ hơn.",
        "keep": "Làm tốt lắm! Tiếp tục nhé.",
        "done": "Giỏi lắm! Bạn đã làm xong tất cả các trang.",
        "feel": "Bạn thấy thế nào?",
        "log": "Nhật ký luyện tập",
        "date": "Ngày",
        "notes": "Ghi chú",
        "helper_h": "Dành cho người hỗ trợ",
        "helper": "Ngồi bên cạnh người tập. Nếu tay trái thường đi lệch khỏi đường kẻ, hoặc phía bên trái của "
        "trang bị bỏ qua, hãy báo cho chuyên viên trị liệu. Mỗi lần tập nên ngắn và dừng lại trước khi thấy mệt.",
    },
}
TRACING_LANGUAGES = [lang.value for lang in TEXT]

TRACE_CSS = """
@page { size: Letter landscape; }
.intro { display: inline-block; box-sizing: border-box; width: 49%; vertical-align: top; margin: 0 0.4%;
  padding: 8pt 12pt; background: #FFFDF6; border: 1.5pt solid #E3DCC8; border-radius: 10pt; font-size: 13pt; }
.intro h2 { font-size: 15pt; color: #0B6E70; margin-top: 6pt; }
.intro ol { margin: 3pt 0; padding-left: 16pt; }
.intro .success { font-weight: bold; color: #0B6E70; }
.intro .note { font-size: 9.5pt; color: #444; }
svg.trace { width: 9.8in; height: 4.9in; display: block; margin: 0 auto; }
table.hands { width: 9.8in; margin: 0 auto; border-collapse: collapse; }
table.hands td { width: 50%; text-align: center; font-size: 14pt; font-weight: bold; color: #444; }
.feel { margin-top: 6pt; }
"""


def _shape_points(shape: str, size: float) -> List[Tuple[float, float]]:
    """Points of the left-half path, from start to finish."""
    if shape == "zigzag":
        points = [(350, 60), (150, 155), (350, 250), (150, 345), (350, 440)]
    else:
        points = []
        for i in range(61):
            t = i / 60
            if shape == "down":
                points.append((250, 60 + 380 * t))
            elif shape == "out":
                points.append((440 - 380 * t, 250))  # From near the center line toward the edge
            elif shape == "diagonal":
                points.append((380 - 260 * t, 60 + 380 * t))
            elif shape == "curve":
                points.append((380 - 260 * math.sin(math.pi * t), 60 + 380 * t))
            elif shape in ("wave2", "wave3"):
                bumps = int(shape[-1])
                points.append((250 + 110 * math.sin(math.pi * bumps * t), 60 + 380 * t))
            elif shape == "circle":
                # Start at the top, move outward first, stop short of closing so the star sits apart
                angle = 2 * math.pi * 0.88 * t
                points.append((250 - 180 * math.sin(angle), 250 - 180 * math.cos(angle)))
            else:
                raise ValueError(f"Unknown shape: {shape}")
    # Shrink toward the middle of the left half
    return [(250 + (x - 250) * size, 250 + (y - 250) * size) for x, y in points]


def mirror(points: Sequence[Tuple[float, float]]) -> List[Tuple[float, float]]:
    """Mirror points across the center line onto the right half."""
    return [(WIDTH - x, y) for x, y in points]


def _star(x: float, y: float, r: float) -> str:
    corners = []
    for i in range(10):
        radius = r if i % 2 == 0 else r * 0.45
        angle = math.pi / 5 * i - math.pi / 2
        corners.append(f"{x + radius * math.cos(angle):.1f},{y + radius * math.sin(angle):.1f}")
    return f'<polygon points="{" ".join(corners)}" fill="#F2B705" stroke="#5A4500" stroke-width="2.5"/>'


def _path_svg(points: Sequence[Tuple[float, float]], width: int) -> str:
    """One traceable path: wide soft band, dashed center line, green start dot, star at the finish."""
    d = "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in points)
    (sx, sy), (fx, fy) = points[0], points[-1]
    dot = max(22, width * 0.55)
    return (
        f'<path d="{d}" fill="none" stroke="#CFE8E6" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"/>'
        f'<path d="{d}" fill="none" stroke="#0B6E70" stroke-width="3" stroke-dasharray="12 10" stroke-linejoin="round"/>'
        f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{dot:.1f}" fill="#2E9E4F" stroke="#1D5E30" stroke-width="2.5"/>'
        f"{_star(fx, fy, dot * 1.25)}"
    )


def page_svg(shape: str, size: float, width: int) -> str:
    """The full drawing for one page: the left path, its mirror, and a dashed center line."""
    left = _shape_points(shape, size)
    return (
        f'<svg class="trace" viewBox="0 0 {WIDTH} {HEIGHT}" xmlns="http://www.w3.org/2000/svg">'
        f'<line x1="{CENTER}" y1="10" x2="{CENTER}" y2="{HEIGHT - 10}" stroke="#BBBBBB" stroke-width="2" stroke-dasharray="6 8"/>'
        f"{_path_svg(left, width)}{_path_svg(mirror(left), width)}</svg>"
    )


def build_tracing_html(
    languages: Sequence[str],
    name: Optional[str] = None,
    steps: Optional[int] = None,
    start: int = 1,
) -> str:
    """
    Build the tracing workbook as an HTML string.

    Args:
        languages: Language codes (vietnamese, english). The cover shows every language;
            practice pages use the first one.
        name: Optional reader name printed on the cover.
        steps: Print only steps start..steps (default: through the last step).
        start: First step to print (1-based), for readers who found the early steps easy.
    """
    langs = [Language(code) for code in languages]
    first = langs[0]
    text = TEXT[first]
    chosen = list(enumerate(STEPS, start=1))[max(1, start) - 1 : steps]
    if not chosen:
        raise ValueError("No steps selected")

    def css_class(lang: Language) -> str:
        return lang.name.lower()

    def in_all(key: str, separator: str) -> str:
        return separator.join(f'<span class="{css_class(lang)}">{TEXT[lang][key]}</span>' for lang in langs)

    pages: List[str] = []
    title = text["title"] + (f" — {html.escape(name)}" if name else "")
    intros = "".join(
        f"""<div class="intro {css_class(lang)}">
<h2>{LANGUAGE_NAMES[lang]} · {TEXT[lang]["why_h"]}</h2><p>{TEXT[lang]["why"]}</p>
<h2>{TEXT[lang]["how_h"]}</h2>
<ol><li>{TEXT[lang]["how1"]}</li><li>{TEXT[lang]["how2"]}</li><li>{TEXT[lang]["how3"]}</li><li>{TEXT[lang]["how4"]}</li></ol>
<p class="success">{TEXT[lang]["success"]}</p>
<p class="note">{TEXT[lang]["note"]}</p>
</div>"""
        for lang in langs
    )
    pages.append(f"""<section class="{css_class(first)}">
<h1>{title}</h1>
<div>{intros}</div>
</section>""")

    total = len(chosen) * REPEATS
    page_number = 0
    for step_index, (step, (shape, size, width)) in enumerate(chosen, start=1):
        for repeat in range(REPEATS):
            page_number += 1
            stars = "★" * step_index + "☆" * (len(chosen) - step_index)
            if page_number == 1:
                cheer = text["start"]
            elif page_number == total:
                cheer = text["done"]
            elif repeat > 0:
                cheer = text["again"]
            else:
                cheer = text["keep"]
            pages.append(f"""<section class="{css_class(first)}" data-step="{step}">
<div class="band"><span class="stars">{stars}</span><h2>{text["page"]} {page_number} / {total}</h2></div>
<p class="cheer">{cheer}</p>
<table class="hands"><tr><td>{text["left"]}</td><td>{text["right"]}</td></tr></table>
{page_svg(shape, size, width)}
<p class="feel">{text["feel"]} {_faces()}</p>
</section>""")

    log_rows = "<tr>" + "<td></td>" * 3 + "</tr>"
    helper = "".join(
        f'<p class="note {css_class(lang)}"><b>{TEXT[lang]["helper_h"]}:</b> {TEXT[lang]["helper"]}</p>' for lang in langs
    )
    pages.append(f"""<section>
<h2>{in_all("log", " · ")}</h2>
<table class="log"><tr><th>{in_all("date", "<br>")}</th><th>{in_all("page", "<br>")}</th>
<th style="width:60%">{in_all("notes", "<br>")}</th></tr>{log_rows * 10}</table>
<div class="how">{helper}</div>
</section>""")

    return (
        f'<!DOCTYPE html><html><head><meta charset="utf-8"><title>{title}</title>'
        f"<style>{CSS}{TRACE_CSS}</style></head><body>{''.join(pages)}</body></html>"
    )
