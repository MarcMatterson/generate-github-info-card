import sys
from pathlib import Path

from lxml import etree

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE_PATHS = [ROOT / "ascii_art" / "templates" / "dark.svg", ROOT / "ascii_art" / "templates" / "light.svg"]
OUTPUT_DIR = ROOT / "output"


def validate_svgs(paths):
    """Checks that each given SVG file is well-formed XML.

    Args:
        paths: Iterable of file paths to check.

    Returns:
        True if every file parsed successfully, False otherwise. Failures
        are printed as they're found.
    """
    ok = True
    for path in paths:
        try:
            etree.parse(str(path))
            print(f"OK: {path.name}")
        except (etree.XMLSyntaxError, OSError) as e:
            print(f"INVALID: {path.name}: {e}")
            ok = False
    return ok


def main():
    """Validates the templates plus every generated card in output/, exiting non-zero on failure."""
    cards = sorted(OUTPUT_DIR.glob("*_card.svg"))
    if not validate_svgs(TEMPLATE_PATHS + cards):
        sys.exit(1)


if __name__ == "__main__":
    main()
