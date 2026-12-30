import cv2
import numpy as np
from PIL import Image


def remove_background(image_path, margin=0.06):
    """Segments the subject out of a photo using GrabCut.

    Works best on portrait-style photos where the subject fills most of
    the frame. A busy, cluttered background (or a subject only filling a
    small part of the frame) will segment poorly, same as it would with
    any automatic matting.

    Args:
        image_path: Path to the source photo.
        margin: Fraction of the image inset from each edge for the
            initial "probably foreground" rectangle GrabCut starts from.

    Returns:
        An RGBA PIL.Image with the background made transparent.

    Raises:
        ValueError: If `image_path` can't be read as an image.
    """
    bgr = cv2.imread(str(image_path))
    if bgr is None:
        raise ValueError(f"Could not read image: {image_path}")
    h, w = bgr.shape[:2]

    mask = np.zeros((h, w), np.uint8)
    bgd_model = np.zeros((1, 65), np.float64)
    fgd_model = np.zeros((1, 65), np.float64)

    x0, y0 = int(w * margin), int(h * margin)
    rect = (x0, y0, w - 2 * x0, h - 2 * y0)

    cv2.grabCut(bgr, mask, rect, bgd_model, fgd_model, 5, cv2.GC_INIT_WITH_RECT)
    alpha = np.where((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)

    rgba = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGBA)
    rgba[:, :, 3] = alpha
    return Image.fromarray(rgba, "RGBA")
