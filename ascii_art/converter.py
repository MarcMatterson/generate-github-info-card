from PIL import Image, ImageFilter, ImageOps

RAMP = "@#+:. "


def image_to_ascii(image, cols=39, char_aspect=0.5, invert=False, alpha_threshold=128, contrast_cutoff=2):
    """Converts an image into a list of ASCII text lines.

    Applies autocontrast and sharpening before downsampling, since raw
    photo tones (especially skin) only span a narrow, noisy gray range;
    without that, the downsampled art looks like muddy static instead of
    the clean, separated regions that actually read as facial features.
    Maps onto a bold, mostly-bimodal density ramp (dense ink or blank)
    rather than a smooth photographic one, since that reads much closer
    to a graphic illustration at ascii-art resolutions -- which is what
    makes a small ascii portrait actually read as a face.

    Args:
        image: A file path, or an already-open PIL.Image (e.g. the output
            of `ascii_art.background.remove_background`).
        cols: Number of character columns to render.
        char_aspect: Width/height ratio of a single monospace character,
            used to keep the art from looking squashed since terminal/SVG
            characters are taller than they are wide.
        invert: Which photo tones become dense characters. If False
            (default), dark pixels become dense characters and light
            pixels become space -- this reads correctly as dark ink on a
            light background. If True, light pixels become dense and dark
            pixels become space, so the rendered foreground color "glows"
            out of a dark background instead of looking like an inverted
            negative.
        alpha_threshold: Pixels with alpha below this are always rendered
            as a space, regardless of invert. This is what lets a single
            transparent-background source image produce a clean
            background in both the dark and light renderings -- a flat
            fill color can't do this, since dark/light invert which raw
            tone maps to "space". Images with no alpha channel are
            treated as fully opaque, so this is a no-op for them.
        contrast_cutoff: Percent of the tonal range clipped and stretched
            to full black/white before downsampling.

    Returns:
        A list of strings, one per row, all the same length (`cols`).
    """
    if not isinstance(image, Image.Image):
        image = Image.open(image)
    image = image.convert("RGBA")
    alpha = image.getchannel("A")
    gray = image.convert("L")
    gray = ImageOps.autocontrast(gray, cutoff=contrast_cutoff)
    gray = gray.filter(ImageFilter.UnsharpMask(radius=2, percent=100, threshold=2))
    width, height = image.size

    cell_width = width / cols
    cell_height = cell_width / char_aspect
    rows = max(1, round(height / cell_height))

    gray = gray.resize((cols, rows), Image.LANCZOS)
    alpha = alpha.resize((cols, rows), Image.LANCZOS)
    gray_pixels = list(gray.getdata())
    alpha_pixels = list(alpha.getdata())

    lines = []
    for row in range(rows):
        chars = []
        for col in range(cols):
            i = row * cols + col
            if alpha_pixels[i] < alpha_threshold:
                chars.append(" ")
                continue
            pixel = 255 - gray_pixels[i] if invert else gray_pixels[i]
            chars.append(RAMP[pixel * (len(RAMP) - 1) // 255])
        lines.append("".join(chars))
    return lines
