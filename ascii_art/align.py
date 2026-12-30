"""Right-aligns every card template row to a single fixed-width column.

The fixed width is the length of the title line -- "<name> <dashes>" --
which is also the length of each section header's "- <Section> <dashes>"
line. Every key/value row is then padded with dots so that

    len(". ") + len(key) + len(": ") + dots + len(" ") + len(value)

equals that same fixed width for every row in the panel, in every
section -- so all values' right edges land on the same column as the
white dash lines, regardless of which section they're in.

If a row's key + value is too long to fit the current fixed width (even
with the minimum dot leader), the fixed width is grown to fit it, and
the title/header dash lines are lengthened to match -- the fixed width
is never derived from the longest row by default, but it also never
lets a row overflow it silently.

Run after editing any key/value text, or the title/header text, in a
template:

    uv run python -m ascii_art.align ascii_art/templates/dark.svg ascii_art/templates/light.svg
"""

import re
import sys

MIN_DOTS = 4

TITLE_RE = re.compile(
    r'^(?P<open><tspan x="\d+" y="\d+">)(?P<name>[^<]*)(?P<close></tspan> )'
    r'(?P<dashes>[-—]+)$'
)
HEADER_RE = re.compile(
    r'^(?P<open><tspan x="\d+" y="\d+" fill="[^"]*">- )(?P<section>[^<]*)(?P<close></tspan> )'
    r'(?P<dashes>[-—]+)$'
)
ROW_RE = re.compile(
    r'^(?P<prefix><tspan x="\d+" y="\d+" class="cc">\. </tspan>'
    r'<tspan class="key">(?P<key>.*?)</tspan>:<tspan class="cc"> )'
    r'(?P<dots>\.*)'
    r'(?P<suffix> </tspan><tspan class="value">(?P<value>.*?)</tspan>)$'
)

DASH_CHAR = "—"


def _visible_len(text):
    """Approximates the rendered character count of XML-escaped text."""
    return len(
        text.replace("&amp;", "&")
        .replace("&lt;", "<")
        .replace("&gt;", ">")
    )


def align_text(text):
    """Recomputes dot leaders and dash-line lengths to a single fixed width.

    Args:
        text: The full contents of a template SVG file.

    Returns:
        The same content with every row's dot leader, and the title/header
        dash lines, recomputed to a shared fixed width.
    """
    lines = text.splitlines()

    title_i = next(i for i, l in enumerate(lines) if TITLE_RE.match(l))
    title_m = TITLE_RE.match(lines[title_i])
    fixed_width = _visible_len(title_m["name"]) + 1 + len(title_m["dashes"])

    header_idxs = [i for i, l in enumerate(lines) if HEADER_RE.match(l)]
    row_idxs = [i for i, l in enumerate(lines) if ROW_RE.match(l)]

    min_required = max(
        (
            2 + _visible_len((m := ROW_RE.match(lines[i]))["key"]) + 3
            + _visible_len(m["value"]) + MIN_DOTS
            for i in row_idxs
        ),
        default=0,
    )
    fixed_width = max(fixed_width, min_required)

    name_prefix_len = _visible_len(title_m["name"]) + 1
    new_dashes = DASH_CHAR * (fixed_width - name_prefix_len)
    lines[title_i] = title_m["open"] + title_m["name"] + title_m["close"] + new_dashes

    for i in header_idxs:
        m = HEADER_RE.match(lines[i])
        section_prefix_len = 2 + _visible_len(m["section"]) + 1
        new_dashes = DASH_CHAR * (fixed_width - section_prefix_len)
        lines[i] = m["open"] + m["section"] + m["close"] + new_dashes

    for i in row_idxs:
        m = ROW_RE.match(lines[i])
        ndots = fixed_width - 2 - _visible_len(m["key"]) - 3 - _visible_len(m["value"])
        lines[i] = m["prefix"] + "." * ndots + m["suffix"]

    return "\n".join(lines) + "\n"


def align_file(path):
    """Rewrites `path` in place with recalculated dot leaders and dash lines."""
    with open(path, encoding="utf-8") as f:
        original = f.read()
    aligned = align_text(original)
    if aligned != original:
        with open(path, "w", encoding="utf-8") as f:
            f.write(aligned)
    return aligned != original


if __name__ == "__main__":
    for path in sys.argv[1:]:
        changed = align_file(path)
        print(f"{'Aligned' if changed else 'Already aligned'}: {path}")
