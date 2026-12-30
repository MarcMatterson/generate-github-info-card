"""Turns a photo (or hand-edited text) into ASCII art and renders it into
an SVG GitHub profile info card.

Modules:
    converter: Converts an image into ASCII text lines.
    background: Auto-segments a photo's subject from its background.
    svg: Renders ASCII text lines into a standalone SVG or patches them
        into a fresh copy of a card template.
    qr: Draws the row of labelled QR codes under a card's text panel.
    align: Recomputes each template's dot leaders and dash lines to a
        shared fixed width, so edited key/value text stays right-aligned.
    validate: Checks that the templates and generated cards are
        well-formed SVG/XML.

Data:
    templates/: Each mode's card layout, color scheme, and panel text --
        every `--target card` run copies these fresh into a new dated
        file in output/, so editing a template is the only edit that
        carries forward to future runs.
    text/: Editable, plain-text copy of each card's current ascii art.
"""
