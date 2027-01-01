"""Text fields: the fill, the edge, focus and disabled, on dark and light.

Like the menu tests these read pixels: whether Qt paints the field from the
sheet or hands it to the native style only shows in the rendered image.
"""

from __future__ import annotations

import pytest
from PyQt6.QtGui import QColor, QPalette
from PyQt6.QtWidgets import (
    QApplication,
    QLineEdit,
    QPlainTextEdit,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from windowchrome import (
    DIVIDER_COLOR,
    apply_text_fields,
    text_field_background,
    text_field_style,
)

GRAY = QColor(DIVIDER_COLOR)
RED = QColor("#ff0000")
FIELDS = (QLineEdit, QPlainTextEdit, QTextEdit)


def dark_palette(window="#2c2c2c"):
    palette = QPalette(QColor("#3a3a3a"), QColor(window))
    palette.setColor(QPalette.ColorRole.Base, QColor("#1e1e1e"))
    return palette


@pytest.fixture
def dark(qapp):
    """A dark *application* palette for one test: a styled widget does not
    inherit its parent's."""
    before = QPalette(QApplication.palette())
    QApplication.setPalette(dark_palette())
    yield
    QApplication.setPalette(before)


@pytest.fixture
def host(shown):
    """Show fields in a window, with focus on none of them."""

    def build(*fields):
        window = QWidget()
        layout = QVBoxLayout(window)
        for field in fields:
            layout.addWidget(field)
        shown(window, 300, 300)
        window.setFocus()
        return window

    return build


def edge(field):
    image = field.grab().toImage()
    return image.pixelColor(image.width() // 2, 0)


def fill(field):
    image = field.grab().toImage()
    return image.pixelColor(image.width() // 2, image.height() - 4)


@pytest.mark.parametrize("kind", FIELDS)
def test_a_dark_field_is_lighter_than_its_window_with_a_gray_edge(dark, host, kind):
    field = kind()
    apply_text_fields(field)
    window = host(field)
    color = QApplication.palette().color(QPalette.ColorRole.Window)
    assert window.isVisible()
    assert edge(field) == GRAY
    assert fill(field) == text_field_background()
    assert fill(field).lightness() > color.lightness() + 15


def test_the_fill_shows_on_a_black_window(dark):
    QApplication.setPalette(dark_palette("#000000"))
    assert text_field_background().lightness() > 15


def test_a_light_theme_keeps_its_own_base(qapp):
    palette = QApplication.palette()
    assert palette.color(QPalette.ColorRole.Window).lightness() >= 128
    assert text_field_background() == palette.color(QPalette.ColorRole.Base)


def test_focus_changes_the_edge_and_not_the_size(dark, host):
    field = QLineEdit()
    apply_text_fields(field, highlight=RED)
    window = host(field)
    before = field.sizeHint()
    window.activateWindow()
    field.setFocus()
    QApplication.processEvents()
    assert field.hasFocus()
    assert edge(field) == RED
    assert field.sizeHint() == before


def test_a_disabled_field_loses_its_fill(dark, host):
    field = QLineEdit()
    apply_text_fields(field)
    window = host(field)
    field.setEnabled(False)
    assert window.isVisible()
    assert fill(field) == QApplication.palette().color(QPalette.ColorRole.Window)


@pytest.mark.parametrize("base", ["#ff0000", RED])
def test_a_host_can_pass_its_own_fill(dark, host, base):
    field = QLineEdit()
    apply_text_fields(field, base=base)
    window = host(field)
    assert window.isVisible()
    assert fill(field) == RED


def test_every_field_passed_is_styled(qapp, qtbot):
    fields = [kind() for kind in FIELDS]
    for field in fields:
        qtbot.addWidget(field)
    apply_text_fields(*fields)
    assert all(field.styleSheet() == text_field_style() for field in fields)
