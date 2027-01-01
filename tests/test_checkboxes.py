"""The enlarged check-box indicator: the metric, what it leaves alone, where
the style lands, and the colors it is drawn in.

All but the colors are claims about the style object and about which widget
it was set on; the last group reads pixels. The one thing worth stating outright is
what the proxy does *not* do: every metric but the two indicator ones has to
come back untouched, or enlarging a check box quietly resizes the rest of
the widget's furniture with it.
"""

from __future__ import annotations

import pytest
from PyQt6.QtCore import QPoint, Qt
from PyQt6.QtGui import QColor, QPalette
from PyQt6.QtWidgets import (
    QApplication,
    QCheckBox,
    QStyle,
    QStyleOptionButton,
    QVBoxLayout,
    QWidget,
)

from windowchrome import (
    CHECKBOX_SCALE,
    DIVIDER_COLOR,
    LargeIndicatorStyle,
    apply_checkboxes,
    text_field_background,
)

INDICATOR = (
    QStyle.PixelMetric.PM_IndicatorWidth,
    QStyle.PixelMetric.PM_IndicatorHeight,
)


def native(metric):
    return QApplication.style().pixelMetric(metric)


# -- the metric -------------------------------------------------------------


def test_the_indicator_is_scaled_by_the_default(qapp):
    style = LargeIndicatorStyle()
    for metric in INDICATOR:
        assert style.pixelMetric(metric) == native(metric) * CHECKBOX_SCALE


def test_a_scale_can_be_asked_for(qapp):
    style = LargeIndicatorStyle(3)
    for metric in INDICATOR:
        assert style.pixelMetric(metric) == native(metric) * 3


def test_the_default_is_bigger_than_the_desktop_would_have_drawn(qapp):
    assert CHECKBOX_SCALE > 1


def test_every_other_metric_is_left_alone(qapp):
    """The proxy answers for two metrics and forwards the rest. A style that
    scaled anything else would grow the widget's spacing and frames too."""
    style = LargeIndicatorStyle()
    others = (
        QStyle.PixelMetric.PM_ExclusiveIndicatorWidth,
        QStyle.PixelMetric.PM_ButtonMargin,
        QStyle.PixelMetric.PM_DefaultFrameWidth,
        QStyle.PixelMetric.PM_ScrollBarExtent,
    )
    for metric in others:
        assert style.pixelMetric(metric) == native(metric)


def test_the_radio_indicator_is_not_touched(qapp):
    """A check box's indicator and a radio's are separate metrics; this
    helper is about the first only, and `radio_style()` about the second."""
    style = LargeIndicatorStyle()
    metric = QStyle.PixelMetric.PM_ExclusiveIndicatorWidth
    assert style.pixelMetric(metric) == native(metric)


# -- applying it ------------------------------------------------------------


def test_every_box_passed_is_styled(qapp, qtbot):
    one, two = QCheckBox("One"), QCheckBox("Two")
    qtbot.addWidget(one)
    qtbot.addWidget(two)
    apply_checkboxes(one, two)
    for box in (one, two):
        assert box.findChildren(LargeIndicatorStyle)


def test_each_box_gets_its_own_style_parented_to_it(qapp, qtbot):
    """Parenting is what keeps the style alive: `setStyle()` does not take
    ownership, and a style collected under a live widget crashes it.

    Asked of the box's *children* rather than of `box.style()`, deliberately.
    Once any ancestor carries a stylesheet Qt slips its own `QStyleSheetStyle`
    in front, so `style()` hands back that proxy rather than this one — the
    metric still comes through it, but the object does not. A check that
    reads `style()` passes on a bare box and fails inside a real window.
    """
    one, two = QCheckBox("One"), QCheckBox("Two")
    qtbot.addWidget(one)
    qtbot.addWidget(two)
    apply_checkboxes(one, two)
    first, second = one.findChildren(LargeIndicatorStyle), two.findChildren(
        LargeIndicatorStyle
    )
    assert len(first) == len(second) == 1
    assert first[0] is not second[0]


def test_the_box_reports_the_bigger_indicator(qapp, qtbot):
    """The point of the exercise, asked of the widget rather than the style."""
    box = QCheckBox("One")
    qtbot.addWidget(box)
    before = box.style().pixelMetric(QStyle.PixelMetric.PM_IndicatorWidth)
    apply_checkboxes(box)
    after = box.style().pixelMetric(QStyle.PixelMetric.PM_IndicatorWidth)
    assert after == before * CHECKBOX_SCALE


def test_a_scale_reaches_the_box(qapp, qtbot):
    box = QCheckBox("One")
    qtbot.addWidget(box)
    before = box.style().pixelMetric(QStyle.PixelMetric.PM_IndicatorWidth)
    apply_checkboxes(box, scale=3)
    after = box.style().pixelMetric(QStyle.PixelMetric.PM_IndicatorWidth)
    assert after == before * 3


def test_the_box_is_still_a_check_box(qapp, qtbot):
    """Only the drawing changes; the tick and the state are Qt's own."""
    box = QCheckBox("One")
    qtbot.addWidget(box)
    apply_checkboxes(box)
    box.setChecked(True)
    assert box.isChecked()
    box.toggle()
    assert not box.isChecked()


# -- the colors -------------------------------------------------------------


@pytest.fixture
def dark(qapp):
    """A dark *application* palette for the length of one test."""
    before = QPalette(QApplication.palette())
    palette = QPalette(QColor("#3a3a3a"), QColor("#2c2c2c"))
    palette.setColor(QPalette.ColorRole.Base, QColor("#1e1e1e"))
    QApplication.setPalette(palette)
    yield
    QApplication.setPalette(before)


def indicator(box):
    """The part of a grab of `box` that is its indicator."""
    option = QStyleOptionButton()
    box.initStyleOption(option)
    rect = box.style().subElementRect(
        QStyle.SubElement.SE_CheckBoxIndicator, option, box
    )
    return box.grab(rect).toImage()


def edge_and_fill(box):
    image = indicator(box)
    return image.pixelColor(image.width() // 2, 0), image.pixelColor(4, 4)


def test_a_dark_box_is_lighter_than_its_window_with_a_gray_edge(dark, shown):
    box = QCheckBox("One")
    apply_checkboxes(box)
    shown(box, 200, 60)
    edge, fill = edge_and_fill(box)
    window = QApplication.palette().color(QPalette.ColorRole.Window)
    assert edge == QColor(DIVIDER_COLOR)
    assert fill == text_field_background()
    assert fill.lightness() > window.lightness() + 15


def test_a_disabled_box_loses_its_fill(dark, shown):
    box = QCheckBox("One")
    apply_checkboxes(box)
    shown(box, 200, 60)
    box.setEnabled(False)
    _, fill = edge_and_fill(box)
    assert fill == QApplication.palette().color(QPalette.ColorRole.Window)


def test_the_edge_shows_keyboard_focus_and_not_a_click(dark, shown, qtbot):
    window = QWidget()
    layout = QVBoxLayout(window)
    one, two = QCheckBox("One"), QCheckBox("Two")
    layout.addWidget(one)
    layout.addWidget(two)
    apply_checkboxes(one, two)
    shown(window, 200, 100)
    window.activateWindow()
    qtbot.waitUntil(window.isActiveWindow)

    qtbot.mouseClick(one, Qt.MouseButton.LeftButton, pos=QPoint(8, one.height() // 2))
    assert one.hasFocus()
    assert edge_and_fill(one)[0] == QColor(DIVIDER_COLOR)

    qtbot.keyClick(one, Qt.Key.Key_Tab)
    assert two.hasFocus()
    highlight = QApplication.palette().color(QPalette.ColorRole.Highlight)
    assert edge_and_fill(two)[0] == highlight
    assert edge_and_fill(one)[0] == QColor(DIVIDER_COLOR)


@pytest.mark.parametrize("sheet", ["", "QCheckBox { color: #000000; }"])
def test_the_tick_shows_whatever_color_the_label_is(dark, shown, sheet):
    """A host may turn the label black for a moment, on a white window. The
    indicator's fill stays dark, so its tick has to stay light."""
    box = QCheckBox("One")
    box.setStyleSheet(sheet)
    apply_checkboxes(box)
    shown(box, 200, 60)
    box.setChecked(True)
    image = indicator(box)
    lightest = max(
        image.pixelColor(x, y).lightness()
        for x in range(4, image.width() - 4)
        for y in range(4, image.height() - 4)
    )
    assert lightest > text_field_background().lightness() + 80
