"""Shared widget looks for PyQt6 apps on Linux: a viewer, scroll bars, indicators.

Nine unrelated things live here, and none of them has any setup or ordering
around the QApplication to get right.

The markdown viewer, for showing an application's own documentation inside
it:

    windowchrome.show_markdown(path, parent, title=..., shared_look=True)
    windowchrome.MarkdownView(...)     # the widget on its own, outside a dialog
    windowchrome.close_markdown_windows()

Scroll bars about twice the desktop's own thickness, so they are easier to
grab with the mouse:

    windowchrome.apply_scrollbars(area)          # per scroll area
    windowchrome.scrollbar_style()               # the stylesheet on its own

Radio buttons with an enlarged, visibly outlined indicator:

    windowchrome.apply_radios(*buttons)          # per button
    windowchrome.radio_style()                   # the stylesheet on its own

Check boxes with an enlarged, lighter indicator, keeping Qt's own tick — a style
rather than a stylesheet, for the reason given in the module:

    windowchrome.apply_checkboxes(*boxes)        # per box
    windowchrome.LargeIndicatorStyle()           # the style on its own

An on/off switch to put where a check box would have gone — a painted
widget rather than a stylesheet, because the shape itself differs:

    windowchrome.ToggleSwitch(parent, on_color=...)

A menu bar and drop-down menus with a light gray edge where Fusion draws a
near-black one, and room around each item:

    windowchrome.apply_menus(menu_bar, highlight=...)   # per bar or menu
    windowchrome.menu_style()                    # the stylesheet on its own

Text entry fields with a visible fill and a light gray edge, where Fusion on
a dark palette draws a near-black box:

    windowchrome.apply_text_fields(*fields)      # per field
    windowchrome.text_field_style()              # the stylesheet on its own

Push buttons with room around the label, and a fill named for what the
button does, so that every app's buttons match:

    windowchrome.apply_buttons(*buttons_or_boxes, background=BUTTON_PRIMARY)
    windowchrome.button_style()                  # the stylesheet on its own

A title bar and border drawn by the app, in place of the system's — one
call per top-level window, before it is shown:

    windowchrome.apply_frame(window, colors=FrameColors(...))

See README.md.
"""

from __future__ import annotations

from .buttons import (
    BUTTON_DANGER,
    BUTTON_NEUTRAL,
    BUTTON_PADDING,
    BUTTON_PRIMARY,
    BUTTON_RADIUS,
    BUTTON_TEXT,
    apply_buttons,
    button_style,
)
from .checkboxes import (
    CHECKBOX_RADIUS,
    CHECKBOX_SCALE,
    LargeIndicatorStyle,
    apply_checkboxes,
)
from .frame import (
    CAPTION_BUTTON_WIDTH,
    FRAME_BORDER_WIDTH,
    FRAME_CORNER_RADIUS,
    RESIZE_CORNER_LENGTH,
    RESIZE_GRAB_WIDTH,
    TITLE_BAR_MIN_HEIGHT,
    TITLE_LINE_WIDTH,
    CaptionButton,
    FrameColors,
    TitleBar,
    WindowFrame,
    apply_frame,
    edge_cursor,
    resize_edges,
)
from .markdowndialog import MarkdownDialog, close_markdown_windows, show_markdown
from .markdownview import MarkdownView, heading_slug, heading_slugs
from .menus import (
    DIVIDER_BORDER,
    DIVIDER_COLOR,
    MENU_BAR_ITEM_PADDING,
    MENU_BAR_PADDING,
    MENU_ITEM_MIN_WIDTH,
    MENU_ITEM_PADDING,
    MENU_PADDING,
    MENU_SEPARATOR_MARGIN,
    apply_menus,
    menu_style,
)
from .radiobuttons import (
    RADIO_BORDER_WIDTH,
    RADIO_INDICATOR_SIZE,
    apply_radios,
    radio_style,
)
from .scrollbars import (
    MIN_SCROLLBAR_EXTENT,
    SCROLLBAR_SCALE,
    apply_scrollbars,
    scrollbar_style,
)
from .textfields import (
    TEXT_FIELD_PADDING,
    TEXT_FIELD_RADIUS,
    TEXT_FIELD_TINT,
    apply_text_fields,
    text_field_background,
    text_field_style,
)
from .toggleswitch import (
    TOGGLE_HEIGHT,
    TOGGLE_KNOB_COLOR,
    TOGGLE_KNOB_MARGIN,
    TOGGLE_OFF_COLOR,
    TOGGLE_WIDTH,
    ToggleSwitch,
)

__all__ = [
    "BUTTON_DANGER",
    "BUTTON_NEUTRAL",
    "BUTTON_PADDING",
    "BUTTON_PRIMARY",
    "BUTTON_RADIUS",
    "BUTTON_TEXT",
    "CAPTION_BUTTON_WIDTH",
    "CHECKBOX_RADIUS",
    "CHECKBOX_SCALE",
    "DIVIDER_BORDER",
    "DIVIDER_COLOR",
    "FRAME_BORDER_WIDTH",
    "FRAME_CORNER_RADIUS",
    "MENU_BAR_ITEM_PADDING",
    "MENU_BAR_PADDING",
    "MENU_ITEM_MIN_WIDTH",
    "MENU_ITEM_PADDING",
    "MENU_PADDING",
    "MENU_SEPARATOR_MARGIN",
    "MIN_SCROLLBAR_EXTENT",
    "RADIO_BORDER_WIDTH",
    "RADIO_INDICATOR_SIZE",
    "RESIZE_CORNER_LENGTH",
    "RESIZE_GRAB_WIDTH",
    "SCROLLBAR_SCALE",
    "TEXT_FIELD_PADDING",
    "TEXT_FIELD_RADIUS",
    "TEXT_FIELD_TINT",
    "TITLE_BAR_MIN_HEIGHT",
    "TITLE_LINE_WIDTH",
    "TOGGLE_HEIGHT",
    "TOGGLE_KNOB_COLOR",
    "TOGGLE_KNOB_MARGIN",
    "TOGGLE_OFF_COLOR",
    "TOGGLE_WIDTH",
    "CaptionButton",
    "FrameColors",
    "LargeIndicatorStyle",
    "MarkdownDialog",
    "MarkdownView",
    "TitleBar",
    "ToggleSwitch",
    "WindowFrame",
    "apply_buttons",
    "apply_checkboxes",
    "apply_frame",
    "apply_menus",
    "apply_radios",
    "apply_scrollbars",
    "apply_text_fields",
    "button_style",
    "close_markdown_windows",
    "edge_cursor",
    "heading_slug",
    "heading_slugs",
    "menu_style",
    "radio_style",
    "resize_edges",
    "scrollbar_style",
    "show_markdown",
    "text_field_background",
    "text_field_style",
]
