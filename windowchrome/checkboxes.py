"""Check boxes big enough to hit and light enough to see, native tick kept.

Like the scroll bars and the radio buttons: no setup, no platform
requirement, and nothing to call before or after the QApplication. A host
styles its boxes one widget at a time.

Two things are wrong with the native indicator. It is small, around 13px,
sized for a mouse that never misses. And on a dark palette Fusion fills it
with `Base`, darker than the window, and edges it in near-black, so an
unchecked box all but disappears. Here it is drawn larger, in the fill and
gray edge of the text fields.

Why this is a `QProxyStyle` and not a stylesheet, which is the one thing to
know before changing it. The indicator is sized by the style, not by the
font or the widget, so a check box cannot simply be made bigger from the
outside. A stylesheet `QCheckBox::indicator { width: …; height: … }` does
work — geometry is all it sets, so `QStyleSheetStyle` applies the size and
still lets the native style paint the box and its tick.

The trap is that it only works while the rule stays geometry. Add any
*appearance* property — a `border`, a `background` — and Qt takes the
drawing to be yours, stops delegating, and paints only what the rule names.
No CSS property draws a check mark (Qt's answer is `image: url(tick.png)`,
i.e. shipping images for every state), so the box renders empty and a
checked box no longer looks checked. Measured: `width`/`height` alone keeps
the tick; adding `border: 2px solid #444` loses it.

That failure is silent and one word away, which is the reason for the proxy
rather than the stylesheet: overriding the pixel metric changes the
rectangle the native style is handed and never leaves the native drawing
path at all. `radio_style()` goes the stylesheet route because a circle
*is* drawable in CSS and a tick is not. The colors keep to the same path: the
native style is handed a palette with a lighter `Base` and still draws the
box and the tick itself; only the edge is then drawn over its own.
"""

from __future__ import annotations

from PyQt6.QtCore import QRectF, Qt
from PyQt6.QtGui import QColor, QPainter, QPalette, QPen
from PyQt6.QtWidgets import (
    QApplication,
    QCheckBox,
    QProxyStyle,
    QStyle,
    QStyleOptionButton,
)

from .menus import DIVIDER_COLOR
from .textfields import text_field_background

# How much bigger than the desktop's own a check box's indicator is drawn.
# Same reasoning as the scroll bars: a bigger target is an easier one to hit.
CHECKBOX_SCALE = 2

# How round the indicator's corners are, close to Fusion's own so that the
# edge drawn here covers the native one.
CHECKBOX_RADIUS = 2


class LargeIndicatorStyle(QProxyStyle):
    """A style drawing check-box indicators larger, and light enough to see.

    Default-constructed on purpose: with no base style it proxies whatever
    QApplication is using at the time, and, unlike the constructor that takes
    a style, it does not take ownership of the application's shared one.

    Only the two indicator metrics and the check-box primitive are touched;
    everything else is the base style's answer, unchanged.
    """

    def __init__(self, scale: int = CHECKBOX_SCALE) -> None:
        super().__init__()
        self._scale = scale

    def pixelMetric(self, metric, option=None, widget=None):  
        size = super().pixelMetric(metric, option, widget)
        if metric in (
            QStyle.PixelMetric.PM_IndicatorWidth,
            QStyle.PixelMetric.PM_IndicatorHeight,
        ):
            return size * self._scale
        return size

    def drawPrimitive(self, element, option, painter, widget=None):
        if element != QStyle.PrimitiveElement.PE_IndicatorCheckBox:
            super().drawPrimitive(element, option, painter, widget)
            return
        enabled = bool(option.state & QStyle.StateFlag.State_Enabled)
        lighter = QStyleOptionButton(option)
        palette = QPalette(option.palette)
        if not enabled:
            # As a disabled text field does, show the window color.
            window = QApplication.palette().color(QPalette.ColorRole.Window)
            palette.setColor(QPalette.ColorRole.Base, window)
        else:
            # Fill and tick are set as a pair, both from the application's
            # palette. A host that recolors a box's label (black, say, while
            # its window is white) recolors the option's text too, and a
            # black tick would be lost on the dark fill.
            text = QApplication.palette().color(QPalette.ColorRole.WindowText)
            palette.setColor(QPalette.ColorRole.Base, text_field_background())
            palette.setColor(QPalette.ColorRole.Text, text)
            palette.setColor(QPalette.ColorRole.WindowText, text)
        lighter.palette = palette
        super().drawPrimitive(element, lighter, painter, widget)

        # The edge covers the native one, and with it the highlight Fusion
        # puts there when the box is reached with the keyboard.
        edge = QColor(DIVIDER_COLOR)
        keyboard = (
            QStyle.StateFlag.State_HasFocus | QStyle.StateFlag.State_KeyboardFocusChange
        )
        if option.state & keyboard == keyboard:
            edge = option.palette.color(QPalette.ColorRole.Highlight)

        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(QPen(edge, 1))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        # Half a pixel in, so the 1px line lands on whole pixels.
        painter.drawRoundedRect(
            QRectF(option.rect).adjusted(0.5, 0.5, -0.5, -0.5),
            CHECKBOX_RADIUS,
            CHECKBOX_RADIUS,
        )
        painter.restore()


def apply_checkboxes(*boxes: QCheckBox, scale: int = CHECKBOX_SCALE) -> None:
    """Draw each box's indicator larger and lighter, leaving its label alone.

    A style is built per box and parented to it, rather than one shared style
    or one installed on the application: this is one widget's affordance, not
    a change of theme. The parenting is also what keeps the style alive —
    `setStyle()` does not take ownership, and a style collected out from
    under a live widget crashes it.
    """
    for box in boxes:
        style = LargeIndicatorStyle(scale)
        style.setParent(box)
        box.setStyle(style)
