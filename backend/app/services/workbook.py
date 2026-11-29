"""
Printable workbook builder for ColorFocus.

Builds a US Letter workbook as HTML and converts it to PDF with WeasyPrint.
The workbook is meant to be done by the reader alone:

- A cover page with instructions in every language of the workbook.
- For each language, counting puzzles of increasing size (same task as the
  web app): count the tiles of each ink color and write the numbers down.
- An answer key and a score log at the back.

Every page is written in its own language; nothing but the product name is
left in English on a non-English page.

Usage:
    from backend.app.services.workbook import build_workbook_html, write_pdf

    html = build_workbook_html(["zh-TW", "english"], seed=7, name="Mom")
    write_pdf(html, "mom.pdf")
"""

import html
import random
from collections import Counter
from typing import Dict, List, Optional, Sequence, Tuple

from backend.app.constants.color_labels import COLOR_LABELS, Language
from backend.app.constants.colors import COLORS, ColorToken
from backend.app.models.puzzle import PuzzleCell
from backend.app.services.puzzle_generator import PuzzleGenerator

# Counting puzzles, easiest first: (grid size, color count, congruence)
COUNTING_LEVELS: Dict[str, List[Tuple[int, int, float]]] = {
    "standard": [(3, 3, 0.5), (4, 4, 0.5), (5, 4, 0.25), (6, 5, 0.25)],
    # Larger grids, more colors, and few or no matching words
    "challenge": [(4, 4, 0.25), (5, 5, 0.25), (6, 6, 0.0), (7, 7, 0.0)],
}

LANGUAGE_NAMES = {
    Language.ZH_TW: "繁體中文",
    Language.ENGLISH: "English",
    Language.SPANISH: "Español",
    Language.VIETNAMESE: "Tiếng Việt",
    Language.JAPANESE: "日本語",
}

# Print-only labels. shared/color_labels.json keeps ASCII-only spellings for the
# web app; on paper we use the proper spelling. NEEDS NATIVE-SPEAKER CHECK.
PRINT_LABEL_OVERRIDES: Dict[Language, Dict[ColorToken, str]] = {
    Language.VIETNAMESE: {
        ColorToken.BLACK: "Đen",
        ColorToken.BROWN: "Nâu",
        ColorToken.PURPLE: "Tím",
        ColorToken.GRAY: "Xám",
        ColorToken.PINK: "Hồng",
        ColorToken.YELLOW: "Vàng",
    },
    Language.SPANISH: {ColorToken.BROWN: "Café"},
}

# All reader-facing text. NEEDS NATIVE-SPEAKER CHECK (non-English).
TEXT: Dict[Language, Dict[str, str]] = {
    Language.ENGLISH: {
        "title": "ColorFocus Workbook",
        "how1": "Each tile shows a color word printed in colored ink. Ignore what the word says. Look only at the ink color.",
        "how2": "Count how many tiles are printed in each ink color and write the numbers in the boxes.",
        "how3": "Take your time. There is no time limit. When you finish, check your answers at the back.",
        "note": "This workbook is a home exercise, not a medical test. If the puzzles are unexpectedly hard, "
        "or get harder over time, tell your doctor or therapist.",
        "puzzle": "Puzzle",
        "count": "Count the tiles of each INK color and write the numbers below.",
        "key": "Answer key",
        "log": "My progress",
        "date": "Date",
        "correct": "Correct",
        "welcome": "Welcome! A little practice every day goes a long way.",
        "start": "A gentle warm-up. Take your time.",
        "keep": "Nice work! Keep going.",
        "done": "Well done! You finished this section.",
        "feel": "How did it feel?",
        "finish": "You did it! Great work today.",
        "notes": "Notes",
    },
    Language.ZH_TW: {
        "title": "ColorFocus 練習本",
        "how1": "每個方塊裡有一個表示顏色的字，用彩色墨水印出。不要管字的意思，只看墨水的顏色。",
        "how2": "數一數每種墨水顏色有幾個方塊，把數字寫在格子裡。",
        "how3": "慢慢來，沒有時間限制。做完後，翻到後面對答案。",
        "note": "這本練習本是居家練習，不是醫學檢查。如果覺得題目特別困難，或越來越難，請告訴醫生或治療師。",
        "puzzle": "練習",
        "count": "數一數每種「墨水顏色」有幾個，把數字寫在下面。",
        "key": "答案",
        "log": "我的進步",
        "date": "日期",
        "correct": "答對",
        "welcome": "歡迎！每天練習一點點，就會有進步。",
        "start": "先暖身一下，慢慢來。",
        "keep": "做得好！繼續加油。",
        "done": "太棒了！這一部分完成了。",
        "feel": "感覺如何？",
        "finish": "完成了！今天做得很好。",
        "notes": "備註",
    },
    Language.SPANISH: {
        "title": "Cuaderno de ejercicios ColorFocus",
        "how1": "Cada casilla muestra el nombre de un color impreso con tinta de color. No hagas caso de lo que "
        "dice la palabra. Fíjate solo en el color de la tinta.",
        "how2": "Cuenta cuántas casillas hay de cada color de tinta y escribe los números en los recuadros.",
        "how3": "Tómate tu tiempo. No hay límite de tiempo. Al terminar, revisa tus respuestas al final.",
        "note": "Este cuaderno es un ejercicio para hacer en casa, no una prueba médica. Si los ejercicios te "
        "resultan inesperadamente difíciles, o cada vez más difíciles, coméntalo con tu médico o terapeuta.",
        "puzzle": "Ejercicio",
        "count": "Cuenta las casillas de cada color de TINTA y escribe los números abajo.",
        "key": "Respuestas",
        "log": "Mi progreso",
        "date": "Fecha",
        "correct": "Aciertos",
        "welcome": "¡Bienvenido! Un poco de práctica cada día ayuda mucho.",
        "start": "Un calentamiento suave. Tómate tu tiempo.",
        "keep": "¡Buen trabajo! Sigue así.",
        "done": "¡Muy bien! Terminaste esta sección.",
        "feel": "¿Cómo te sentiste?",
        "finish": "¡Lo lograste! Excelente trabajo hoy.",
        "notes": "Notas",
    },
    Language.VIETNAMESE: {
        "title": "Sách bài tập ColorFocus",
        "how1": "Mỗi ô có một từ chỉ màu, được in bằng mực màu. Đừng để ý nghĩa của từ. Chỉ nhìn màu mực.",
        "how2": "Đếm xem mỗi màu mực có bao nhiêu ô và viết số vào các ô trống.",
        "how3": "Cứ thong thả. Không giới hạn thời gian. Làm xong, hãy xem đáp án ở cuối sách.",
        "note": "Sách này là bài tập tại nhà, không phải xét nghiệm y khoa. Nếu thấy bài khó bất thường, "
        "hoặc ngày càng khó, hãy nói với bác sĩ hoặc chuyên viên trị liệu.",
        "puzzle": "Bài",
        "count": "Đếm số ô của từng màu MỰC và viết số vào bên dưới.",
        "key": "Đáp án",
        "log": "Tiến bộ của tôi",
        "date": "Ngày",
        "correct": "Số câu đúng",
        "welcome": "Chào mừng! Mỗi ngày luyện một chút sẽ tiến bộ nhiều.",
        "start": "Khởi động nhẹ nhàng. Cứ thong thả.",
        "keep": "Làm tốt lắm! Tiếp tục nhé.",
        "done": "Giỏi lắm! Bạn đã xong phần này.",
        "feel": "Bạn thấy thế nào?",
        "finish": "Bạn đã làm được! Hôm nay làm rất tốt.",
        "notes": "Ghi chú",
    },
    Language.JAPANESE: {
        "title": "ColorFocus 練習帳",
        "how1": "それぞれのマスには、色の名前が色のついたインクで書かれています。文字の意味は気にせず、インクの色だけを見てください。",
        "how2": "それぞれのインクの色のマスがいくつあるか数えて、数字を枠に書きましょう。",
        "how3": "あわてなくて大丈夫です。時間制限はありません。終わったら、後ろのページで答え合わせをしましょう。",
        "note": "この練習帳は家庭での練習用で、医学的な検査ではありません。問題が思ったより難しい場合や、"
        "だんだん難しく感じるようになった場合は、医師やセラピストに伝えてください。",
        "puzzle": "問題",
        "count": "それぞれの「インクの色」のマスを数えて、下に数字を書きましょう。",
        "key": "解答",
        "log": "わたしの記録",
        "date": "日付",
        "correct": "正解数",
        "welcome": "ようこそ！毎日少しずつの練習が大きな力になります。",
        "start": "まずは軽い準備運動です。ゆっくりどうぞ。",
        "keep": "いい調子です！その調子で続けましょう。",
        "done": "よくできました！この章はおしまいです。",
        "feel": "どうでしたか？",
        "finish": "やりました！今日もよくがんばりました。",
        "notes": "メモ",
    },
}

CSS = """
@page { size: Letter; margin: 0.6in;
  @bottom-center { content: counter(page); font-family: "DejaVu Sans", sans-serif; font-size: 9pt; color: #666; } }
body { font-family: "Noto Sans CJK TC", "DejaVu Sans", sans-serif; color: #1A1A1A; font-size: 12pt; }
section { page-break-after: always; }
section:last-child { page-break-after: auto; }
/* Noto Sans CJK lacks Vietnamese accents; use one font for the whole word */
.vietnamese { font-family: "DejaVu Sans", sans-serif; }
/* Japanese glyph forms for kanji shared with Chinese */
.japanese { font-family: "Noto Sans CJK JP", "DejaVu Sans", sans-serif; }
h1 { font-size: 28pt; margin: 0 0 4pt; color: #0B6E70; }
h2 { font-size: 18pt; margin: 0 0 4pt; }
/* Teal accent is deliberately not one of the puzzle ink colors */
.band { background: #0B6E70; color: white; border-radius: 12pt; padding: 9pt 16pt; margin-bottom: 10pt; }
.band h2 { display: inline; margin: 0; }
.band .stars { float: right; font-size: 18pt; letter-spacing: 3pt; font-family: "DejaVu Sans", sans-serif; }
.cheer { font-size: 13pt; color: #0B6E70; font-weight: bold; margin: 0 0 4pt; }
.card { background: #FFFDF6; border: 2pt solid #E3DCC8; border-radius: 14pt; padding: 12pt 8pt; }
.feel { margin-top: 14pt; text-align: center; font-size: 13pt; color: #444; }
.feel svg { width: 34pt; height: 34pt; vertical-align: middle; margin-left: 10pt; }
.tiles { margin: 0 0 10pt; }
.tiles span { display: inline-block; width: 30pt; height: 30pt; border-radius: 7pt; margin-right: 6pt; }
.welcome { font-size: 15pt; font-weight: bold; margin: 2pt 0 0; }
.hooray { background: #E6F4F1; border: 2pt solid #0B6E70; border-radius: 14pt; padding: 12pt 16pt;
  margin-bottom: 14pt; font-size: 15pt; font-weight: bold; color: #0B6E70; text-align: center; line-height: 1.6; }
.tag { font-size: 9pt; color: #777; margin: 0 0 10pt; }
.reader { font-size: 16pt; font-weight: bold; margin: 0 0 12pt; }
.how { margin: 0 0 9pt; padding: 8pt 12pt; background: #FFFDF6; border: 1.5pt solid #E3DCC8; border-radius: 10pt; }
.how h2 { font-size: 14pt; color: #0B6E70; }
.how ol { margin: 4pt 0; padding-left: 18pt; }
.how li { margin-bottom: 3pt; }
.how .note { font-size: 10pt; color: #444; margin: 4pt 0 0; }
/* Three or more languages: two columns so the cover stays on one page */
.cols .how { display: inline-block; box-sizing: border-box; width: 49%; vertical-align: top; margin: 0 0.4% 8pt; font-size: 10.5pt; }
.cols .welcome { font-size: 12.5pt; }
.cols .how .note { font-size: 8.5pt; }
table.grid { border-collapse: separate; border-spacing: 5pt; margin: 0 auto; }
table.grid td { background: #EDEDED; border: 1pt solid #999; border-radius: 8pt; text-align: center;
  vertical-align: middle; font-weight: bold; padding: 0; line-height: 1; }
.swatch { display: inline-block; width: 16pt; height: 16pt; border: 1pt solid #444; vertical-align: middle; }
.answers { margin-top: 10pt; text-align: center; }
.ans { display: inline-block; margin: 4pt 8pt; font-size: 14pt; text-align: center; white-space: nowrap; }
.blank { display: inline-block; width: 54pt; height: 34pt; background: white; border: 1.5pt solid #444; border-radius: 8pt; margin-top: 5pt; }
table.log, table.key { border-collapse: collapse; width: 100%; margin-top: 8pt; }
table.log th, table.log td, table.key td { border: 1pt solid #666; padding: 6pt 8pt; font-size: 11pt; text-align: left; }
table.log td { height: 22pt; }
table.key td { padding: 4pt 8pt; font-size: 10.5pt; }
table.key .swatch { width: 11pt; height: 11pt; }
"""


def print_label(token: ColorToken, language: Language) -> str:
    """Color word as printed in the workbook."""
    return PRINT_LABEL_OVERRIDES.get(language, {}).get(token) or COLOR_LABELS[token][language]


def _grid_html(cells: Sequence[PuzzleCell], cols: int, language: Language) -> str:
    """Render cells as a table of gray tiles with colored words."""
    # Tile width in inches; the font shrinks for longer words
    tile = min(1.5, 6.8 / cols)
    # Flatter tiles on bigger grids keep the grid, answer boxes and faces on one page
    ratio = 0.8 if cols <= 4 else 0.68 if cols <= 6 else 0.5
    labels = [print_label(c.word, language) for c in cells]
    longest = max(len(label) for label in labels)
    font_pt = tile * 72 * (0.6 if longest == 1 else 1.45 / max(longest, 4))
    if language == Language.VIETNAMESE:
        font_pt *= 0.88  # DejaVu Sans is wider than Noto Sans
    if language == Language.JAPANESE:
        font_pt = tile * 72 * min(0.6, 0.8 / longest)  # Full-width characters, up to 4 (オレンジ)
    rows = []
    for start in range(0, len(cells), cols):
        tds = "".join(
            f'<td style="width:{tile:.2f}in;height:{tile * ratio:.2f}in;'
            f'font-size:{font_pt:.1f}pt;color:{COLORS[cells[i].ink_color]}">{html.escape(labels[i])}</td>'
            for i in range(start, min(start + cols, len(cells)))
        )
        rows.append(f"<tr>{tds}</tr>")
    return f'<table class="grid">{"".join(rows)}</table>'


def _swatch(token: ColorToken) -> str:
    return f'<span class="swatch" style="background:{COLORS[token]}"></span>'


def _faces() -> str:
    """Three simple faces (happy, okay, hard) for the reader to circle."""
    mouths = ["M11 21 Q17 28 23 21", "M11 23 L23 23", "M11 25 Q17 19 23 25"]
    return "".join(
        f'<svg viewBox="0 0 34 34"><circle cx="17" cy="17" r="15" fill="#FFF6D6" stroke="#444" stroke-width="1.5"/>'
        f'<circle cx="12" cy="13" r="1.8" fill="#444"/><circle cx="22" cy="13" r="1.8" fill="#444"/>'
        f'<path d="{mouth}" fill="none" stroke="#444" stroke-width="1.8" stroke-linecap="round"/></svg>'
        for mouth in mouths
    )


def build_workbook_html(
    languages: Sequence[str],
    seed: int = 1,
    name: Optional[str] = None,
    level: str = "standard",
    puzzles: Optional[int] = None,
) -> str:
    """
    Build the full workbook as an HTML string.

    Args:
        languages: Language codes (zh-TW, english, spanish, vietnamese, japanese), one section each.
        seed: Seed for reproducible workbooks; a different seed gives new pages.
        name: Optional reader name printed on the cover.
        level: "standard" or "challenge" (larger grids, more colors, fewer matching words).
        puzzles: Puzzles per language, taken from the easy end of the level (default: all 4).

    Returns:
        A complete HTML document ready for PDF conversion.
    """
    langs = [Language(code) for code in languages]
    puzzle_specs = COUNTING_LEVELS[level][: max(1, puzzles)] if puzzles else COUNTING_LEVELS[level]
    rng = random.Random(seed)
    pages: List[str] = []
    key_rows: List[str] = []

    def css_class(lang: Language) -> str:
        return lang.name.lower()

    def in_all(key: str, separator: str) -> str:
        """The same piece of text in every language of the workbook."""
        return separator.join(f'<span class="{css_class(lang)}">{TEXT[lang][key]}</span>' for lang in langs)

    # Cover: instructions in every language of the workbook
    how_blocks = "".join(
        f"""<div class="how {css_class(lang)}">
<h2>{LANGUAGE_NAMES[lang]}</h2>
<p class="welcome">{TEXT[lang]["welcome"]}</p>
<ol><li>{TEXT[lang]["how1"]}</li><li>{TEXT[lang]["how2"]}</li><li>{TEXT[lang]["how3"]}</li></ol>
<p class="note">{TEXT[lang]["note"]}</p>
</div>"""
        for lang in langs
    )
    title = TEXT[langs[0]]["title"] + (f" — {html.escape(name)}" if name else "")
    tiles = "".join(f'<span style="background:{COLORS[token]}"></span>' for token in ColorToken)
    pages.append(f"""<section class="{css_class(langs[0])}">
<div class="tiles">{tiles}</div>
<h1>{title}</h1>
<p class="tag">#{seed}-{level[0].upper()}{len(puzzle_specs)}</p>
<div class="{'cols' if len(langs) > 2 else ''}">{how_blocks}</div>
</section>""")

    # Counting puzzles, easiest first, one section per language
    for lang in langs:
        text = TEXT[lang]
        for number, (size, color_count, congruence) in enumerate(puzzle_specs, start=1):
            generator = PuzzleGenerator(
                seed=rng.randrange(2**31),
                congruence_percentage=congruence,
                language=lang,
                color_count=color_count,
                grid_size=size,
            )
            cells = [cell for row in generator.generate().cells for cell in row]
            colors = PuzzleGenerator.DEFAULT_COLOR_SUBSETS[color_count]
            counts = Counter(cell.ink_color for cell in cells)
            heading = f"{text['puzzle']} {number} · {LANGUAGE_NAMES[lang]}"
            boxes = "".join(
                f'<span class="ans">{_swatch(c)} {html.escape(print_label(c, lang))}<br><span class="blank"></span></span>'
                for c in colors
            )
            # Stars show progress through the section; the message changes as the reader advances
            stars = "★" * number + "☆" * (len(puzzle_specs) - number)
            cheer = text["start"] if number == 1 else text["done"] if number == len(puzzle_specs) else text["keep"]
            pages.append(f"""<section class="{css_class(lang)}">
<div class="band"><span class="stars">{stars}</span><h2>{heading}</h2></div>
<p class="cheer">{cheer}</p>
<p class="reader">{text["count"]}</p>
<div class="card">
{_grid_html(cells, size, lang)}
<div class="answers">{boxes}</div>
</div>
<p class="feel">{text["feel"]} {_faces()}</p>
</section>""")
            answers = " &nbsp; ".join(
                f"{_swatch(c)} {html.escape(print_label(c, lang))}: <b>{counts[c]}</b>" for c in colors
            )
            key_rows.append(f'<tr class="{css_class(lang)}"><td>{heading}</td><td>{answers}</td></tr>')

    # Answer key and score log, headed in every language of the workbook
    pages.append(f"""<section>
<div class="hooray">{in_all("finish", "<br>")}</div>
<h2>{in_all("key", " · ")}</h2>
<table class="key">{"".join(key_rows)}</table>
</section>""")
    log_rows = "<tr>" + "<td></td>" * 4 + "</tr>"
    pages.append(f"""<section>
<h2>{in_all("log", " · ")}</h2>
<table class="log"><tr><th>{in_all("date", "<br>")}</th><th>{in_all("puzzle", "<br>")}</th>
<th>{in_all("correct", "<br>")}</th><th style="width:45%">{in_all("notes", "<br>")}</th></tr>{log_rows * (18 - len(langs))}</table>
</section>""")

    return (
        f'<!DOCTYPE html><html><head><meta charset="utf-8"><title>{title}</title>'
        f"<style>{CSS}</style></head><body>{''.join(pages)}</body></html>"
    )


def write_pdf(html_text: str, output_path: str) -> None:
    """Convert workbook HTML to a PDF file."""
    from weasyprint import HTML  # Imported here so HTML building works without it

    HTML(string=html_text).write_pdf(output_path)
