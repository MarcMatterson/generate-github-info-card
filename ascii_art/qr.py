import segno
from lxml import etree

SVG_NS = "http://www.w3.org/2000/svg"
TILE_SIZE = 96
TILE_GAP = 26
PANEL_TEXT_WIDTH = 578
ROW_OFFSET = 47
LABEL_OFFSET = 20
LABEL_FONT_SIZE = 14
ROW_HEIGHT = ROW_OFFSET + TILE_SIZE + LABEL_OFFSET
QUIET_ZONE = 4
TILE_COLOR = "#eceff4"
MODULE_COLOR = "#2e3440"


def _module_path(matrix):
    """Builds SVG path data covering every dark module, one run per subpath."""
    parts = []
    for y, row in enumerate(matrix):
        x = 0
        while x < len(row):
            start = x
            while x < len(row) and row[x]:
                x += 1
            if x > start:
                parts.append(f"M{start + QUIET_ZONE} {y + QUIET_ZONE}h{x - start}v1h-{x - start}z")
            x += 1
    return "".join(parts)


def add_qr_row(root, links, x, text_bottom):
    """Appends a row of labelled QR codes, centered under the text column.

    Codes are always dark-on-light, in both color schemes, because many
    scanners can't read inverted ones.

    Args:
        root: The card's root <svg> element, modified in place.
        links: Dicts with "label" and "url" keys, in left-to-right order.
        x: Left edge of the text column, in px.
        text_bottom: Baseline of the text column's last row, in px.
    """
    codes = [segno.make(link["url"], error="m", micro=False) for link in links]
    version = max(code.version for code in codes)
    row_width = TILE_SIZE * len(links) + TILE_GAP * (len(links) - 1)
    row_x = x + (PANEL_TEXT_WIDTH - row_width) / 2
    tile_y = text_bottom + ROW_OFFSET
    label_y = tile_y + TILE_SIZE + LABEL_OFFSET

    for i, link in enumerate(links):
        code = segno.make(link["url"], error="m", version=version)
        matrix = [list(row) for row in code.matrix]
        modules = len(matrix) + QUIET_ZONE * 2
        tile_x = round(row_x + i * (TILE_SIZE + TILE_GAP), 1)

        tile = etree.SubElement(root, f"{{{SVG_NS}}}svg", {
            "x": str(tile_x), "y": str(tile_y),
            "width": str(TILE_SIZE), "height": str(TILE_SIZE),
            "viewBox": f"0 0 {modules} {modules}",
        })
        etree.SubElement(tile, f"{{{SVG_NS}}}rect", {
            "width": str(modules), "height": str(modules), "rx": "2", "fill": TILE_COLOR,
        })
        etree.SubElement(tile, f"{{{SVG_NS}}}path", {
            "d": _module_path(matrix), "fill": MODULE_COLOR, "shape-rendering": "crispEdges",
        })
        label = etree.SubElement(root, f"{{{SVG_NS}}}text", {
            "x": str(round(tile_x + TILE_SIZE / 2, 1)), "y": str(label_y),
            "text-anchor": "middle", "class": "key", "font-size": f"{LABEL_FONT_SIZE}px",
        })
        label.text = link["label"]
        tile.tail = label.tail = "\n"
