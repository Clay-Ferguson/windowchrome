"""Push buttons with room around the label, and one look in every app.

Like the scroll bars and the text fields: no setup, no platform requirement,
and nothing to call before or after the QApplication. A host styles its
buttons one at a time, or a whole button box or message box in one call.

Left to Fusion, a button is barely bigger than its text. Padding alone would
fix that, but the apps then came to differ in everything else: some buttons
native, some filled, each at a padding of its own. So the whole look is here:
the padding, the edge, the corners, and a fill named for what the button does.
"""

from __future__ import annotations

from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import QDialogButtonBox, QMessageBox

# Room around the label: above and below, then left and right.
BUTTON_PADDING = "8px 20px"
BUTTON_RADIUS = 4

# The fills, named for the *role* of a button rather than for any one of them.
# NEUTRAL is any ordinary button (Cancel, Close, Browse), PRIMARY the main
# action of a window (Save, Search), DANGER one that destroys something. Muted,
# and pinned together with the label's color: light text reads on all three, on
# a light desktop and a dark one.
BUTTON_NEUTRAL = "#5a5a5a"
BUTTON_PRIMARY = "#4a6f45"
BUTTON_DANGER = "#8a3b36"
BUTTON_TEXT = "#f0f2ef"


def button_style(
    background: QColor | str = BUTTON_NEUTRAL,
    *,
    point_size: int | None = None,
    padding: str = BUTTON_PADDING,
) -> str:
    """Qt stylesheet for a QPushButton filled with `background`.

    A fill opts the button out of native drawing, its hover, pressed, disabled
    and focus feedback included, so each state is stated here. All are derived
    from `background`, so a button's color stays a single value. The label is
    always `BUTTON_TEXT`, so a fill of the host's own has to be dark enough
    to carry light text.

    The edge takes the palette's `Highlight` on the button that has the
    keyboard focus, and on the one Enter would press.

    `point_size` sets the label's font size and is left to the widget's own
    font when omitted. `padding` is only for a button whose size the host
    fixes, such as a square one holding an icon or an ellipsis: padding inside
    a fixed size squeezes the content, so such a button passes "0px". Any
    other button leaves it alone, or it stops matching the rest.
    """
    base = QColor(background)
    font = f" font-size: {point_size}pt;" if point_size is not None else ""
    return f"""
        QPushButton {{{font}
            background-color: {base.name()};
            color: {BUTTON_TEXT};
            border: 1px solid {base.darker(125).name()};
            border-radius: {BUTTON_RADIUS}px;
            padding: {padding};
        }}
        QPushButton:hover {{ background-color: {base.lighter(115).name()}; }}
        QPushButton:pressed {{ background-color: {base.darker(115).name()}; }}
        QPushButton:default, QPushButton:focus {{ border-color: palette(highlight); }}
        QPushButton:disabled {{
            background-color: {base.darker(150).name()};
            color: {QColor(BUTTON_TEXT).darker(180).name()};
            border-color: {base.darker(160).name()};
        }}
    """


def apply_buttons(
    *widgets,
    background: QColor | str = BUTTON_NEUTRAL,
    point_size: int | None = None,
    padding: str = BUTTON_PADDING,
) -> None:
    """Give each button, button box or message box the shared button styling.

    Set on a QDialogButtonBox, the sheet reaches every button in it, ones
    added later included. A QMessageBox keeps its buttons in a
    QDialogButtonBox, and the sheet goes on that rather than on the message
    box itself, which as a framed window has to keep passing its palette down
    (README §13). To give one button of a box a color of its own, call this
    again with that button: a widget's own sheet wins over its parent's.

    The sheet is built once and set on every widget passed, and nothing is
    kept. The keyword arguments are passed straight through to
    `button_style()`.
    """
    sheet = button_style(background, point_size=point_size, padding=padding)
    for widget in widgets:
        if isinstance(widget, QMessageBox):
            widget = widget.findChild(QDialogButtonBox)
        widget.setStyleSheet(sheet)
