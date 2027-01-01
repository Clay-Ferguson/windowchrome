"""Push buttons: the room around the label, the fill, the states, and what a
call reaches. Mostly pixels and size hints, since what matters is what Qt
makes of the sheet.
"""

from __future__ import annotations

import pytest
from PyQt6.QtGui import QColor, QPalette
from PyQt6.QtWidgets import (
    QApplication,
    QDialogButtonBox,
    QHBoxLayout,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QWidget,
)

from windowchrome import (
    BUTTON_DANGER,
    BUTTON_NEUTRAL,
    BUTTON_PRIMARY,
    MarkdownDialog,
    apply_buttons,
    apply_frame,
    button_style,
)

Standard = QDialogButtonBox.StandardButton


@pytest.fixture
def host(shown, qtbot):
    """Show widgets in a row, with the focus on a field beside them."""

    def build(*widgets):
        window = QWidget()
        row = QHBoxLayout(window)
        field = QLineEdit()
        row.addWidget(field)
        for widget in widgets:
            row.addWidget(widget)
        shown(window, 600, 80)
        window.activateWindow()
        qtbot.waitUntil(window.isActiveWindow)
        field.setFocus()
        return window

    return build


def edge_and_fill(button):
    image = button.grab().toImage()
    middle = image.width() // 2
    return image.pixelColor(middle, 0), image.pixelColor(middle, 3)


def test_the_label_gets_room_around_it(qapp, qtbot):
    button = QPushButton("Save")
    qtbot.addWidget(button)
    apply_buttons(button)
    text = button.fontMetrics().height()
    assert button.sizeHint().height() >= text + 16
    assert button.sizeHint().width() >= button.fontMetrics().horizontalAdvance("Save") + 40


def test_every_role_is_the_same_size(qapp, qtbot):
    sizes = set()
    for role in (BUTTON_NEUTRAL, BUTTON_PRIMARY, BUTTON_DANGER):
        button = QPushButton("Same")
        qtbot.addWidget(button)
        apply_buttons(button, background=role)
        size = button.sizeHint()
        sizes.add((size.width(), size.height()))
    assert len(sizes) == 1


@pytest.mark.parametrize("role", [BUTTON_NEUTRAL, BUTTON_PRIMARY, QColor(BUTTON_DANGER)])
def test_the_fill_is_the_one_asked_for(host, role):
    button = QPushButton("One")
    apply_buttons(button, background=role)
    window = host(button)
    assert window.isVisible()
    assert edge_and_fill(button)[1] == QColor(role)


def test_focus_and_default_show_on_the_edge_without_moving_anything(host):
    one, two = QPushButton("One"), QPushButton("Two")
    apply_buttons(one, two)
    window = host(one, two)
    assert window.isVisible()
    highlight = QApplication.palette().color(QPalette.ColorRole.Highlight)
    before = one.sizeHint()
    assert edge_and_fill(one)[0] != highlight
    one.setFocus()
    assert edge_and_fill(one)[0] == highlight
    assert edge_and_fill(two)[0] != highlight
    assert one.sizeHint() == before


def test_a_disabled_button_is_dimmed(host):
    button = QPushButton("One")
    apply_buttons(button)
    window = host(button)
    assert window.isVisible()
    button.setEnabled(False)
    assert edge_and_fill(button)[1].lightness() < QColor(BUTTON_NEUTRAL).lightness()


def test_a_button_box_is_reached_whole_and_one_button_can_differ(host):
    box = QDialogButtonBox(Standard.Save | Standard.Cancel)
    apply_buttons(box)
    apply_buttons(box.button(Standard.Save), background=BUTTON_PRIMARY)
    late = box.addButton("Late", QDialogButtonBox.ButtonRole.ActionRole)
    window = host(box)
    assert window.isVisible()
    assert edge_and_fill(box.button(Standard.Save))[1] == QColor(BUTTON_PRIMARY)
    assert edge_and_fill(box.button(Standard.Cancel))[1] == QColor(BUTTON_NEUTRAL)
    assert edge_and_fill(late)[1] == QColor(BUTTON_NEUTRAL)


def test_a_framed_message_box_is_styled_and_carries_no_sheet_itself(shown):
    box = QMessageBox(
        QMessageBox.Icon.Question,
        "Title",
        "Text",
        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
    )
    apply_buttons(box)
    apply_frame(box)
    shown(box)
    assert box.styleSheet() == ""
    for button in box.buttons():
        assert edge_and_fill(button)[1] == QColor(BUTTON_NEUTRAL)


def test_a_fixed_size_button_can_drop_the_padding(qapp):
    assert "padding: 0px;" in button_style(padding="0px")


def test_the_markdown_window_styles_its_own_buttons_by_default(docs, qapp):
    dialog = MarkdownDialog(docs / "a.md")
    assert dialog._close.styleSheet() == button_style()


def test_the_label_keeps_the_normal_weight(qapp, qtbot):
    button = QPushButton("Save")
    qtbot.addWidget(button)
    apply_buttons(button)
    button.ensurePolished()
    assert not button.font().bold()
