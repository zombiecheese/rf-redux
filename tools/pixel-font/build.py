"""Builds the classic menus' pixel font (packages/client/src/fonts/rf-pixel.woff) from the game's own 5 x 7 font.

The capitals, digits and signs are read from packages/client/src/font.ts, the font drawn into the 320 x 240 frame, so
the menus and the match share one alphabet. The lower case and the few extra signs the menus use are drawn here, on
the same 5-wide grid with two rows below the line for descenders. Each lit pixel becomes a square in the outline.

    pip install fonttools
    python3 tools/pixel-font/build.py
"""
import re
import sys
from pathlib import Path

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / 'packages/client/src/font.ts'
OUT = ROOT / 'packages/client/src/fonts/rf-pixel.woff'

# One glyph per line of font.ts. Flat on purpose: the previous form nested a quantifier inside the quoted-key
# branch (`(?:\\\\.|[^'])*`), which backtracks polynomially. Keys are single characters and font.ts has no escaped
# quotes, so `[^']*` matches them exactly.
GLYPH_LINE = re.compile(r"\s*(?:'([^']*)'|\"([^\"]*)\"|([A-Z0-9]))\s*:\s*\[([^\]]*)\]")

PX = 100          # font units a pixel
ROWS_UP = 7       # cap height in pixels
ROWS_DOWN = 2     # descender rows
ADVANCE = 6       # pixels from one letter to the next

# Lower case and extra signs: 9 rows (7 above the line, 2 below), '#' lit.
EXTRA = {
    'a': ['.....', '.....', '.###.', '....#', '.####', '#...#', '.####', '.....', '.....'],
    'b': ['#....', '#....', '#.##.', '##..#', '#...#', '#...#', '####.', '.....', '.....'],
    'c': ['.....', '.....', '.###.', '#....', '#....', '#...#', '.###.', '.....', '.....'],
    'd': ['....#', '....#', '.##.#', '#..##', '#...#', '#...#', '.####', '.....', '.....'],
    'e': ['.....', '.....', '.###.', '#...#', '#####', '#....', '.###.', '.....', '.....'],
    'f': ['..##.', '.#..#', '.#...', '###..', '.#...', '.#...', '.#...', '.....', '.....'],
    'g': ['.....', '.....', '.####', '#...#', '#...#', '.####', '....#', '#...#', '.###.'],
    'h': ['#....', '#....', '#.##.', '##..#', '#...#', '#...#', '#...#', '.....', '.....'],
    'i': ['..#..', '.....', '.##..', '..#..', '..#..', '..#..', '.###.', '.....', '.....'],
    'j': ['...#.', '.....', '..##.', '...#.', '...#.', '...#.', '...#.', '#..#.', '.##..'],
    'k': ['#....', '#....', '#..#.', '#.#..', '##...', '#.#..', '#..#.', '.....', '.....'],
    'l': ['.##..', '..#..', '..#..', '..#..', '..#..', '..#..', '.###.', '.....', '.....'],
    'm': ['.....', '.....', '##.#.', '#.#.#', '#.#.#', '#...#', '#...#', '.....', '.....'],
    'n': ['.....', '.....', '#.##.', '##..#', '#...#', '#...#', '#...#', '.....', '.....'],
    'o': ['.....', '.....', '.###.', '#...#', '#...#', '#...#', '.###.', '.....', '.....'],
    'p': ['.....', '.....', '####.', '#...#', '#...#', '####.', '#....', '#....', '#....'],
    'q': ['.....', '.....', '.####', '#...#', '#...#', '.####', '....#', '....#', '....#'],
    'r': ['.....', '.....', '#.##.', '##..#', '#....', '#....', '#....', '.....', '.....'],
    's': ['.....', '.....', '.####', '#....', '.###.', '....#', '####.', '.....', '.....'],
    't': ['.#...', '.#...', '###..', '.#...', '.#...', '.#..#', '..##.', '.....', '.....'],
    'u': ['.....', '.....', '#...#', '#...#', '#...#', '#..##', '.##.#', '.....', '.....'],
    'v': ['.....', '.....', '#...#', '#...#', '#...#', '.#.#.', '..#..', '.....', '.....'],
    'w': ['.....', '.....', '#...#', '#...#', '#.#.#', '#.#.#', '.#.#.', '.....', '.....'],
    'x': ['.....', '.....', '#...#', '.#.#.', '..#..', '.#.#.', '#...#', '.....', '.....'],
    'y': ['.....', '.....', '#...#', '#...#', '#...#', '.####', '....#', '#...#', '.###.'],
    'z': ['.....', '.....', '#####', '...#.', '..#..', '.#...', '#####', '.....', '.....'],
    '›': ['.....', '.#...', '..#..', '...#.', '..#..', '.#...', '.....', '.....', '.....'],  # ›
    '‹': ['.....', '...#.', '..#..', '.#...', '..#..', '...#.', '.....', '.....', '.....'],  # ‹
    '·': ['.....', '.....', '.....', '..#..', '.....', '.....', '.....', '.....', '.....'],  # ·
    '×': ['.....', '.....', '#...#', '.#.#.', '..#..', '.#.#.', '#...#', '.....', '.....'],  # ×
    '…': ['.....', '.....', '.....', '.....', '.....', '.....', '#.#.#', '.....', '.....'],  # …
    '–': ['.....', '.....', '.....', '#####', '.....', '.....', '.....', '.....', '.....'],  # –
    '—': ['.....', '.....', '.....', '#####', '.....', '.....', '.....', '.....', '.....'],  # —
    '’': ['.##..', '..#..', '.#...', '.....', '.....', '.....', '.....', '.....', '.....'],  # ’
    '“': ['.#.#.', '.#.#.', '.....', '.....', '.....', '.....', '.....', '.....', '.....'],  # “
    '”': ['.#.#.', '.#.#.', '.....', '.....', '.....', '.....', '.....', '.....', '.....'],  # ”
    '←': ['.....', '..#..', '.#...', '#####', '.#...', '..#..', '.....', '.....', '.....'],  # ←
    '→': ['.....', '..#..', '...#.', '#####', '...#.', '..#..', '.....', '.....', '.....'],  # →
    '↑': ['..#..', '.###.', '#.#.#', '..#..', '..#..', '..#..', '.....', '.....', '.....'],  # ↑
    '↓': ['..#..', '..#..', '..#..', '#.#.#', '.###.', '..#..', '.....', '.....', '.....'],  # ↓
    '▶': ['.#...', '.##..', '.###.', '.####', '.###.', '.##..', '.#...', '.....', '.....'],  # ▶
    '◀': ['...#.', '..##.', '.###.', '####.', '.###.', '..##.', '...#.', '.....', '.....'],  # ◀
    '●': ['.....', '.###.', '#####', '#####', '#####', '.###.', '.....', '.....', '.....'],  # ●
    '✕': ['.....', '.....', '#...#', '.#.#.', '..#..', '.#.#.', '#...#', '.....', '.....'],  # ✕
    '✓': ['.....', '....#', '....#', '...#.', '#.#..', '.#...', '.....', '.....', '.....'],  # ✓
    '°': ['.##..', '#..#.', '.##..', '.....', '.....', '.....', '.....', '.....', '.....'],  # °
    '|': ['..#..', '..#..', '..#..', '..#..', '..#..', '..#..', '..#..', '..#..', '.....'],
    '~': ['.....', '.....', '.#...', '#.#.#', '...#.', '.....', '.....', '.....', '.....'],
    '$': ['..#..', '.####', '#.#..', '.###.', '..#.#', '####.', '..#..', '.....', '.....'],
    '^': ['..#..', '.#.#.', '#...#', '.....', '.....', '.....', '.....', '.....', '.....'],
    '{': ['..##.', '.#...', '.#...', '#....', '.#...', '.#...', '..##.', '.....', '.....'],
    '}': ['.##..', '...#.', '...#.', '....#', '...#.', '...#.', '.##..', '.....', '.....'],
    '\\': ['.....', '#....', '.#...', '..#..', '...#.', '....#', '.....', '.....', '.....'],
    '`': ['.#...', '..#..', '.....', '.....', '.....', '.....', '.....', '.....', '.....'],
}


def caps() -> dict[str, list[str]]:
    """The 5 x 7 glyphs of font.ts as rows of '#' and '.'."""
    text = SRC.read_text()
    body = text[text.index('const GLYPHS'):text.index('};', text.index('const GLYPHS'))]
    out = {}
    # One glyph per line, matched with a flat pattern: the old form nested a quantifier inside the quoted-key
    # alternation (`(?:\\\\.|[^'])*`), which is polynomial on adversarial input. Keys here are single characters and
    # font.ts contains no escaped quotes, so `[^']*` covers them exactly.
    for line in body.splitlines():
        m = GLYPH_LINE.match(line)
        if not m:
            continue
        ch = m.group(1) if m.group(1) is not None else m.group(2) if m.group(2) is not None else m.group(3)
        ch = ch.replace("\\'", "'").replace('\\\\', '\\')
        rows = [int(v.strip(), 0) for v in m.group(4).split(',') if v.strip()]
        out[ch] = [''.join('#' if r & (0x10 >> i) else '.' for i in range(5)) for r in rows] + ['.....'] * ROWS_DOWN
    return out


def glyph(rows: list[str]):
    pen = TTGlyphPen(None)
    for j, row in enumerate(rows):
        y = (ROWS_UP - 1 - j) * PX
        i = 0
        while i < len(row):
            if row[i] != '#':
                i += 1
                continue
            k = i
            while k < len(row) and row[k] == '#':
                k += 1
            x0, x1 = i * PX, k * PX
            pen.moveTo((x0, y))
            pen.lineTo((x0, y + PX))
            pen.lineTo((x1, y + PX))
            pen.lineTo((x1, y))
            pen.closePath()
            i = k
    return pen.glyph()


def main() -> None:
    table = {**caps(), **EXTRA}
    if 'A' not in table or 'a' not in table:
        sys.exit('font.ts glyphs not found')
    names = ['.notdef', 'space'] + [f'uni{ord(c):04X}' for c in table]
    fb = FontBuilder(PX * (ROWS_UP + ROWS_DOWN), isTTF=True)
    fb.setupGlyphOrder(names)
    cmap = {32: 'space', 0xA0: 'space'}
    glyphs = {'.notdef': glyph(['#####', '#...#', '#...#', '#...#', '#...#', '#...#', '#####']), 'space': TTGlyphPen(None).glyph()}
    metrics = {'.notdef': (ADVANCE * PX, 0), 'space': (ADVANCE * PX, 0)}
    for c, rows in table.items():
        n = f'uni{ord(c):04X}'
        cmap[ord(c)] = n
        glyphs[n] = glyph(rows)
        metrics[n] = (ADVANCE * PX, 0)
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=(ROWS_UP + 1) * PX, descent=-ROWS_DOWN * PX)
    fb.setupNameTable({'familyName': 'RF Pixel', 'styleName': 'Regular', 'copyright': 'Return Fire: Redux', 'version': 'Version 1.0'})
    fb.setupOS2(sTypoAscender=(ROWS_UP + 1) * PX, sTypoDescender=-ROWS_DOWN * PX, sTypoLineGap=0,
                usWinAscent=(ROWS_UP + 1) * PX, usWinDescent=ROWS_DOWN * PX, sxHeight=5 * PX, sCapHeight=ROWS_UP * PX)
    fb.setupPost()
    fb.font.flavor = 'woff'
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fb.save(str(OUT))
    print(f'{OUT.relative_to(ROOT)}: {len(table)} glyphs')


if __name__ == '__main__':
    main()
