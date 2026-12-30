from lxml import etree

from ascii_art.qr import ROW_HEIGHT, add_qr_row

COLORS = {
    "dark": {"bg": "#2e3440", "fg": "#eceff4"},
    "light": {"bg": "#eceff4", "fg": "#2e3440"},
}

LINE_HEIGHT = 20
FONT_SIZE = 16
CHAR_WIDTH = 9.6
X = 15
Y_START = 30
PADDING = 15
GUTTER = 40
PANEL_WIDTH = 595


def compute_panel_x(max_cols):
    """Computes the absolute x position for the text column given an ascii art width.

    Args:
        max_cols: The widest row of the ascii art, in characters.

    Returns:
        The x coordinate, in px, where the text column should start.
    """
    return round(X + max_cols * CHAR_WIDTH + GUTTER)


def render_standalone_svg(lines, mode="dark"):
    """Builds a new, self-contained SVG card sized to exactly fit the given ASCII art.

    Args:
        lines: ASCII art as a list of strings, one per row.
        mode: "dark" or "light" -- selects the background/foreground colors.

    Returns:
        The rendered SVG document as a string.
    """
    colors = COLORS[mode]
    max_len = max((len(line) for line in lines), default=0)
    width = int(X * 2 + max_len * CHAR_WIDTH)
    height = int(Y_START + PADDING + len(lines) * LINE_HEIGHT)

    tspans = "\n".join(
        f'<tspan x="{X}" y="{Y_START + i * LINE_HEIGHT}">{escape(line)}</tspan>'
        for i, line in enumerate(lines)
    )

    return (
        "<?xml version='1.0' encoding='UTF-8'?>\n"
        f'<svg xmlns="http://www.w3.org/2000/svg" font-family="ConsolasFallback,Consolas,monospace" '
        f'width="{width}px" height="{height}px" font-size="{FONT_SIZE}px">\n'
        "<style>\ntext, tspan {white-space: pre;}\n</style>\n"
        f'<rect width="{width}px" height="{height}px" fill="{colors["bg"]}" rx="15"/>\n'
        f'<text id="ascii_art" x="{X}" y="{Y_START}" fill="{colors["fg"]}" class="ascii">\n'
        f"{tspans}\n"
        "</text>\n"
        "</svg>\n"
    )


def escape(text):
    """Escapes the characters XML text content can't contain literally.

    Args:
        text: Raw text to escape.

    Returns:
        `text` with `&`, `<`, and `>` replaced by their XML entities.
    """
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )


def inject_into_card(lines, card_path, panel_x=None, links=()):
    """Replaces the ascii_art block inside an existing card SVG with new ASCII art.

    Resizes the canvas and shifts the text column right, leaving a
    GUTTER-wide gap so it never touches or overlaps the art, regardless
    of how wide or tall the new art is. The canvas height is the taller
    of the ascii art and the panel's own last row, so adding rows to a
    template's text panel doesn't get clipped even if that run's ascii
    art happens to be short.

    Args:
        lines: ASCII art as a list of strings, one per row.
        card_path: Path to the card SVG to patch in place (e.g.
            output/dark_mode.svg or output/light_mode.svg).
        panel_x: Absolute x position for the text column. If omitted,
            it's derived from `lines`' own width. Pass the same explicit
            value when patching a dark/light pair from art of differing
            widths, so the gap and panel position match between them
            instead of each card computing its own independently.
        links: Optional {"label", "url"} dicts to draw as a row of QR codes
            under the text column.

    Raises:
        ValueError: If `card_path` has no element with id="ascii_art".
    """
    tree = etree.parse(card_path)
    root = tree.getroot()
    text_el = root.find(".//*[@id='ascii_art']")
    if text_el is None:
        raise ValueError(f"No element with id='ascii_art' found in {card_path}")

    for child in list(text_el):
        text_el.remove(child)
    text_el.text = "\n"

    tag = text_el.tag
    tspan_tag = tag.rsplit("}", 1)[0] + "}tspan" if "}" in tag else "tspan"

    for i, line in enumerate(lines):
        tspan = etree.SubElement(text_el, tspan_tag)
        tspan.set("x", str(X))
        tspan.set("y", str(Y_START + i * LINE_HEIGHT))
        tspan.text = line
        tspan.tail = "\n"

    max_cols = max((len(line) for line in lines), default=0)
    if panel_x is None:
        panel_x = compute_panel_x(max_cols)
    new_width = panel_x + PANEL_WIDTH

    panel_text = next(t for t in root.findall(".//{*}text") if t is not text_el)
    panel_ys = [int(t.get("y")) for t in panel_text.findall(".//{*}tspan") if t.get("y")]
    ascii_height = Y_START + PADDING + len(lines) * LINE_HEIGHT
    text_bottom = max(panel_ys) if panel_ys else Y_START
    panel_height = text_bottom + PADDING + LINE_HEIGHT + (ROW_HEIGHT if links else 0)
    new_height = max(ascii_height, panel_height)

    root.set("width", f"{new_width}px")
    root.set("height", f"{new_height}px")
    root.find(".//{*}rect").set("width", f"{new_width}px")
    root.find(".//{*}rect").set("height", f"{new_height}px")

    old_panel_x = panel_text.get("x")
    panel_text.set("x", str(panel_x))
    for tspan in panel_text.findall(".//{*}tspan"):
        if tspan.get("x") == old_panel_x:
            tspan.set("x", str(panel_x))

    if links:
        add_qr_row(root, links, panel_x, text_bottom)

    tree.write(card_path, encoding="utf-8", xml_declaration=True)
