import argparse
import datetime
import os
import shutil
import tomllib

from ascii_art.converter import image_to_ascii
from ascii_art.svg import render_standalone_svg, inject_into_card, compute_panel_x

ROOT = os.path.dirname(__file__)
PACKAGE_DIR = os.path.join(ROOT, "ascii_art")
PROFILE_IMAGE_PATH = os.path.join(ROOT, "images", "profile.png")
SAMPLE_IMAGE_PATH = os.path.join(ROOT, "images", "sample.png")
CONFIG_PATH = os.path.join(ROOT, "ascii.toml")
OUTPUT_DIR = os.path.join(ROOT, "output")
TEMPLATE_PATHS = {
    "dark": os.path.join(PACKAGE_DIR, "templates", "dark.svg"),
    "light": os.path.join(PACKAGE_DIR, "templates", "light.svg"),
}
TEXT_PATHS = {
    "dark": os.path.join(PACKAGE_DIR, "text", "dark.txt"),
    "light": os.path.join(PACKAGE_DIR, "text", "light.txt"),
}
INVERT_BY_MODE = {"dark": True, "light": False}


def load_config():
    """Reads the [generate] table from ascii.toml, if present.

    This is a layer of defaults between the CLI's hardcoded defaults and
    whatever flags are actually passed on the command line, so repeat
    settings (image path, width, ...) don't need to be retyped every run.

    Returns:
        A dict of config values, empty if ascii.toml doesn't exist or has
        no [generate] table.
    """
    if not os.path.exists(CONFIG_PATH):
        return {}
    with open(CONFIG_PATH, "rb") as f:
        data = tomllib.load(f)
    return data.get("generate", {})


def load_links():
    """Reads the [[links]] entries from ascii.toml, drawn as QR codes on each card.

    Returns:
        A list of {"label", "url"} dicts, empty if none are configured.
    """
    if not os.path.exists(CONFIG_PATH):
        return []
    with open(CONFIG_PATH, "rb") as f:
        return tomllib.load(f).get("links", [])


def default_image_path():
    """Picks the source image to use when --image isn't given.

    Returns:
        images/profile.png if it exists, otherwise the bundled
        images/sample.png placeholder (with a note printed to say so).
    """
    if os.path.exists(PROFILE_IMAGE_PATH):
        return PROFILE_IMAGE_PATH
    print(f"No {PROFILE_IMAGE_PATH} found -- using the bundled sample photo instead.")
    return SAMPLE_IMAGE_PATH


def timestamp():
    """Returns the current date as a sortable, filename-safe string."""
    return datetime.datetime.now().strftime("%Y%m%d")


def write_card(lines, mode, source_name, panel_x):
    """Renders one mode's card by copying its template and patching in the ascii art.

    The template (ascii_art/templates/<mode>.svg) defines the layout and
    color scheme and is never modified; each run copies it to a dated
    file in output/ and patches that copy, so every run's card is its
    own new file rather than an edit to a shared one.

    Args:
        lines: ASCII art as a list of strings, one per row.
        mode: "dark" or "light".
        source_name: Short label for what was converted (e.g. an image
            filename stem, or "text"), used in the saved filename.
        panel_x: Absolute x position for the text column (see
            ascii_art.svg.compute_panel_x) -- shared across modes so
            dark and light cards line up with each other.

    Returns:
        The path the card was written to.
    """
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    path = os.path.join(OUTPUT_DIR, f"{timestamp()}_{mode}_{source_name}_card.svg")
    shutil.copyfile(TEMPLATE_PATHS[mode], path)
    inject_into_card(lines, path, panel_x=panel_x, links=load_links())
    return path


def build_arg_parser():
    """Builds the CLI argument parser, layering ascii.toml over the hardcoded defaults.

    Returns:
        A configured argparse.ArgumentParser.
    """
    parser = argparse.ArgumentParser(
        description="Generate ASCII art and render it into an SVG card."
    )
    parser.add_argument(
        "--source", choices=["photo", "text"], default="photo",
        help="convert the photo, or rebuild from ascii_art/text/",
    )
    parser.add_argument(
        "--image", default=default_image_path(),
        help="photo to convert",
    )
    parser.add_argument(
        "--remove-background", action="store_true",
        help="cut out the subject first",
    )
    parser.add_argument(
        "--width", type=int, default=45,
        help="portrait width in characters",
    )
    parser.add_argument(
        "--mode", choices=["dark", "light", "both"], default="both",
        help="colour scheme to render",
    )
    parser.add_argument(
        "--target", choices=["card", "standalone"], default="card",
        help="full card, or just the ascii art",
    )
    parser.add_argument(
        "--output",
        help="output path for --target standalone",
    )
    parser.set_defaults(**load_config())
    return parser


def run(args):
    """Runs one generation pass for each requested mode.

    A --source photo run only overwrites the stored, hand-editable
    ascii_art/text/<mode>.txt when --target is "card" -- a --target
    standalone run is treated as exploratory and never clobbers it.

    The text column's position is derived from the widest ascii art
    across all requested modes, not each mode's own width -- otherwise
    dark and light art of differing widths (e.g. after a hand edit to
    just one of the two ascii_art/text/<mode>.txt files) would each
    compute a different gap/panel position, so the two cards would no
    longer line up with each other.

    Args:
        args: Parsed CLI arguments (see build_arg_parser).
    """
    modes = ["dark", "light"] if args.mode == "both" else [args.mode]

    source_image = args.image
    if args.source == "photo" and args.remove_background:
        from ascii_art.background import remove_background
        source_image = remove_background(args.image)
        print(f"Removed background from {args.image}")

    runs = []
    for mode in modes:
        if args.source == "text":
            with open(TEXT_PATHS[mode], encoding="utf-8") as f:
                lines = f.read().splitlines()
            source_name = "text"
        else:
            lines = image_to_ascii(source_image, cols=args.width, invert=INVERT_BY_MODE[mode])
            source_name = os.path.splitext(os.path.basename(args.image))[0]
            if args.target == "card":
                with open(TEXT_PATHS[mode], "w", encoding="utf-8") as f:
                    f.write("\n".join(lines) + "\n")
        runs.append((mode, lines, source_name))

    shared_panel_x = compute_panel_x(max(len(line) for _, lines, _ in runs for line in lines))

    for mode, lines, source_name in runs:
        if args.target == "card":
            print(f"Wrote {write_card(lines, mode, source_name, shared_panel_x)}")
        elif args.output:
            with open(args.output, "w", encoding="utf-8") as f:
                f.write(render_standalone_svg(lines, mode=mode))
            print(f"Wrote {args.output}")
        else:
            os.makedirs(OUTPUT_DIR, exist_ok=True)
            path = os.path.join(OUTPUT_DIR, f"{timestamp()}_{mode}_{source_name}_ascii.svg")
            with open(path, "w", encoding="utf-8") as f:
                f.write(render_standalone_svg(lines, mode=mode))
            print(f"Wrote {path}")


def main():
    """CLI entry point: parses arguments and runs the generation pass."""
    run(build_arg_parser().parse_args())


if __name__ == "__main__":
    main()
