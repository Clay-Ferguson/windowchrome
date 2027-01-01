"""Text entry fields that can be told apart from the window behind them.

Like the scroll bars and the menus: no setup, no platform requirement, and
nothing to call before or after the QApplication. A host styles its fields
one at a time, or all of them in one call.

Left to Fusion on a dark palette, a field is filled with `Base`, which is
darker than the window, and edged in near-black, so it all but disappears.
Both are fixed here from a stylesheet: a fill a step lighter than the
window, and the gray edge the menus already use.
"""

from __future__ import annotations

from PyQt6.QtGui import QColor, QPalette
from PyQt6.QtWidgets import QApplication

from .menus import DIVIDER_BORDER, _css_color

# How far a field's fill is taken from the window color toward the text
# color on a dark theme, from 0 (the window) to 1 (the text).
TEXT_FIELD_TINT = 0.12

# Room between the edge and the text, and how round the corners are.
TEXT_FIELD_PADDING = "4px 6px"
TEXT_FIELD_RADIUS = 4


def text_field_background() -> QColor:
    """The fill a field gets when the host does not pass a `base`.

    On a dark theme, the window color taken `TEXT_FIELD_TINT` of the way to
    the text color. Mixed rather than `lighter()`, which multiplies, and so
    does nothing at all to a black window. On a light theme the palette's
    own `Base` (white, normally) already stands out, and is used as it is.

    Public because a scroll bar in a styled field needs the same color:
    `apply_scrollbars(edit, text_field_background())`.
    """
    palette = QApplication.palette()
    window = palette.color(QPalette.ColorRole.Window)
    if window.lightness() >= 128:
        return palette.color(QPalette.ColorRole.Base)
    text = palette.color(QPalette.ColorRole.WindowText)

    def mix(a: int, b: int) -> int:
        return round(a + (b - a) * TEXT_FIELD_TINT)

    return QColor(
        mix(window.red(), text.red()),
        mix(window.green(), text.green()),
        mix(window.blue(), text.blue()),
    )


def text_field_style(
    base: QColor | str | None = None,
    *,
    highlight: QColor | str | None = None,
) -> str:
    """Qt stylesheet for a QLineEdit, QPlainTextEdit or QTextEdit.

    The edge is `DIVIDER_BORDER`, the gray of the menus. Giving the field a
    border at all takes its frame off native drawing, and Fusion's focus
    ring goes with it, so the focused edge is stated here: `highlight`,
    which defaults to the palette's `Highlight`. It is the same width as the
    unfocused one, so nothing moves when a field gains focus.

    `base` is the fill, defaulting to `text_field_background()`. A disabled
    field drops the fill and shows the window color instead.

    No text color is set, on purpose: the palette's is right already, and
    a `color` here would also replace the dimmed one of a disabled field.
    """
    fill = _css_color(base if base is not None else text_field_background())
    focus = _css_color(highlight if highlight is not None else "palette(highlight)")

    def rule(state: str, body: str) -> str:
        fields = ("QLineEdit", "QPlainTextEdit", "QTextEdit")
        return f"{', '.join(field + state for field in fields)} {{ {body} }}"

    return "\n".join(
        (
            rule(
                "",
                f"background-color: {fill}; border: {DIVIDER_BORDER};"
                f" border-radius: {TEXT_FIELD_RADIUS}px;"
                f" padding: {TEXT_FIELD_PADDING};",
            ),
            rule(":focus", f"border-color: {focus};"),
            rule(":disabled", "background-color: palette(window);"),
        )
    )


def apply_text_fields(
    *fields,
    base: QColor | str | None = None,
    highlight: QColor | str | None = None,
) -> None:
    """Give each text field the shared fill and edge.

    The sheet is built once and set on every field passed, and nothing is
    kept. It replaces any stylesheet a field already had. The keyword
    arguments are passed straight through to `text_field_style()`.
    """
    sheet = text_field_style(base, highlight=highlight)
    for field in fields:
        field.setStyleSheet(sheet)
