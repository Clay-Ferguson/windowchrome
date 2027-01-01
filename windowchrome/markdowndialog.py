"""A window around a `MarkdownView`: `MarkdownDialog` and `show_markdown`.

Modeless, because help is read *beside* the thing it is about rather than on
top of it, and because a second request for a document people already have
open should raise that window rather than stack another copy of it.

By default the dialog owns no look of its own beyond its layout. Its buttons
wear the shared button look (README §16); a host that has more to do to a
button, such as fixing its size, makes them itself through `button_factory`.

`shared_look=True` is the whole look in one word: our frame, the wide scroll
bars, and text and buttons at a comfortable reading size. An app that wants
its help window to match the other apps' passes that and nothing else.
"""

from __future__ import annotations

import os
from collections.abc import Callable
from pathlib import Path

from PyQt6.QtCore import Qt, QUrl
from PyQt6.QtGui import QColor, QPalette
from PyQt6.QtWidgets import (
    QAbstractButton,
    QApplication,
    QDialog,
    QHBoxLayout,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from .buttons import apply_buttons
from .frame import apply_frame
from .markdownview import DOCUMENT_MARGIN, MarkdownView
from .menus import DIVIDER_BORDER
from .scrollbars import apply_scrollbars
from .textfields import apply_text_fields

# Wide enough for a document with tables in it; the old hand-built help
# dialogs these replace were around 520 and wrapped every table row.
DEFAULT_WIDTH = 900
DEFAULT_HEIGHT = 700

# What the frame, the layout margins and a (possibly widened) scroll bar take
# out of the window's width before the text starts, plus the view's own
# margin on both sides. Images are fitted to what is left. Generous rather
# than exact: fitting an image a little narrower than it could be costs
# nothing, and one pixel too wide costs a scroll bar. The document margin is
# named rather than folded into the number so that widening it cannot quietly
# start overflowing images.
CONTENT_INSET = 60 + 2 * DOCUMENT_MARGIN

# What `shared_look` sets. The sizes are fixed rather than taken from the app,
# so that a document looks the same in every app that shows one. The handle is
# the gray of the GTK theme's own scroll bars.
SHARED_TEXT_POINT_SIZE = 13
SHARED_BUTTON_POINT_SIZE = 15
SHARED_SCROLLBAR_HANDLE = "#777777"

ButtonFactory = Callable[[str], QAbstractButton]


def _shared_palette() -> QPalette:
    """The window's palette under `shared_look`: the same surface in every app.

    An app may lighten the application's `Window` color to set its own panes
    apart, as Crenel does, and its help window would then be a different gray
    from the others'. So on a dark theme the surface is `Base`, which the apps
    leave alone. A light theme keeps its `Window`: `Base` is plain white
    there, like the document.
    """
    palette = QPalette(QApplication.palette())
    base = palette.color(QPalette.ColorRole.Base)
    if base.lightness() < 128:
        palette.setColor(QPalette.ColorRole.Window, base)
    return palette


def _document_palette() -> QPalette:
    """The view's palette under `shared_look`: black on white, on any theme.

    Qt's markdown importer makes every link pure blue whatever the palette
    says, and that cannot be read on a dark background. Changing the links
    means modifying the document, which breaks its layout (README §5), so the
    page is given the light colors the blue was meant for. The view gets them
    before anything is loaded, and the document is never touched.

    Qt works the other roles out from the gray it is given. Selected text
    keeps the desktop's own colors.
    """
    palette = QPalette(QColor("#efefef"))
    palette.setColor(QPalette.ColorRole.Base, QColor("white"))
    palette.setColor(QPalette.ColorRole.Text, QColor("black"))
    desktop = QApplication.palette()
    for role in (QPalette.ColorRole.Highlight, QPalette.ColorRole.HighlightedText):
        palette.setColor(role, desktop.color(role))
    return palette


def _button(text: str, point_size: int | None = None) -> QPushButton:
    """The default `button_factory`: a button in the shared look."""
    button = QPushButton(text)
    apply_buttons(button, point_size=point_size)
    return button


def _shared_button(text: str) -> QPushButton:
    """The default `button_factory` under `shared_look`."""
    return _button(text, SHARED_BUTTON_POINT_SIZE)


class MarkdownDialog(QDialog):
    """One markdown document in a modeless window, with search, Back and Close.

    `view`, `search` and `button_row` are public: an application that needs to style
    what the button factory cannot reach — a scroll bar, an extra button —
    reaches them through the dialog `show_markdown()` hands back.

    `shared_look` puts the window in our frame and gives it the wide scroll
    bars and the shared text sizes. A `button_factory` still wins for the
    buttons.
    """

    def __init__(
        self,
        path: str | os.PathLike[str],
        parent: QWidget | None = None,
        *,
        title: str | None = None,
        button_factory: ButtonFactory | None = None,
        shared_look: bool = False,
        width: int = DEFAULT_WIDTH,
        height: int = DEFAULT_HEIGHT,
    ) -> None:
        super().__init__(parent)
        # A real window rather than a bare dialog frame, so the decoration
        # draws minimise and maximise. A long document wants maximise.
        self.setWindowFlag(Qt.WindowType.Window, True)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        self.resize(width, height)
        # Pinned to the width images were fitted to, which is what keeps this
        # to a single render for the life of the window: the images can never
        # be too wide for the view, so nothing ever has to be re-scaled.
        # Widening is free — an image stays its size rather than upscaling.
        self.setMinimumWidth(width)

        self.view = MarkdownView(self)
        self.view.set_image_width(max(width - CONTENT_INSET, 1))

        if shared_look:
            # All before the document is loaded and the window is shown, so
            # the text is laid out once and the window is made framed.
            self.setPalette(_shared_palette())
            apply_frame(self)
            # On the view alone, in place of Fusion's near-black edge.
            self.view.setStyleSheet(f"QTextBrowser {{ border: {DIVIDER_BORDER}; }}")
            page = _document_palette()
            self.view.setPalette(page)
            apply_scrollbars(
                self.view,
                page.color(QPalette.ColorRole.Base),
                SHARED_SCROLLBAR_HANDLE,
            )
            font = self.view.font()
            font.setPointSize(SHARED_TEXT_POINT_SIZE)
            self.view.setFont(font)

        make: ButtonFactory = button_factory or (
            _shared_button if shared_look else _button
        )
        self._back = make("Back")
        self._close = make("Close")
        self._back.setEnabled(False)
        self._back.clicked.connect(self.view.back)
        self._close.clicked.connect(self.reject)
        self.view.backwardAvailable.connect(self._back.setEnabled)

        self.button_row = QHBoxLayout()
        self.button_row.addWidget(self._back)
        self.button_row.addStretch(1)
        self.button_row.addWidget(self._close)

        # Enter searches from the top; Prev and Next go on from the match.
        self.search = QLineEdit()
        self.search.setPlaceholderText("Search")
        self.search.setFont(self.view.font())
        apply_text_fields(self.search)
        self.search.returnPressed.connect(self._find_first)
        prev_button, next_button = make("Prev"), make("Next")
        prev_button.clicked.connect(self._find_previous)
        next_button.clicked.connect(self._find_next)

        search_row = QHBoxLayout()
        search_row.addWidget(self.search, 1)
        search_row.addWidget(prev_button)
        search_row.addWidget(next_button)

        layout = QVBoxLayout(self)
        layout.addLayout(search_row)
        layout.addWidget(self.view)
        layout.addLayout(self.button_row)

        # A dialog gives Enter to one of its buttons as well, and it would be
        # Prev: every search would land on the last match instead of the first.
        for button in self.findChildren(QPushButton):
            button.setAutoDefault(False)

        self._title = title
        self._home = str(Path(path).resolve())
        # Connected after the view's own handler, which is what decorates the
        # document — so `document_title()` is answerable by the time this runs.
        self.view.sourceChanged.connect(self._retitle)
        self.view.load(path)
        self._retitle(self.view.source())

    def _find_first(self) -> None:
        self.view.find_text(self.search.text(), restart=True)

    def _find_next(self) -> None:
        self.view.find_text(self.search.text())

    def _find_previous(self) -> None:
        self.view.find_text(self.search.text(), backward=True)

    def _retitle(self, url: QUrl) -> None:
        """Name the window after whatever it is currently showing.

        A window that can be navigated cannot keep the title it opened with:
        following a link out of the Query Syntax page left a window headed
        "Query Syntax" showing the User Guide. The caller's title still wins
        for the document the window was opened on, since that is the one the
        host has a name for; anything reached from there is named by its own
        first heading.
        """
        at_home = url.isEmpty() or url.toLocalFile() == self._home
        if at_home and self._title:
            self.setWindowTitle(self._title)
            return
        self.setWindowTitle(self.view.document_title() or Path(self._home).name)


# Open windows by the resolved path of what they are showing. Module state
# rather than something the host holds, because "is this document already
# open?" is a question about the desktop, not about any one caller.
_WINDOWS: dict[str, MarkdownDialog] = {}


def _forget(key: str, dialog: MarkdownDialog) -> None:
    # Identity, and never a method call on `dialog` — this also runs from
    # `destroyed`, by which point the C++ object is gone and touching it
    # raises. The check matters because a dialog is forgotten twice, and the
    # second notification arrives a turn late: close A, open B for the same
    # path, and A's `destroyed` lands with B already registered. Without the
    # check B is evicted, and a third open stacks a duplicate window.
    if _WINDOWS.get(key) is dialog:
        del _WINDOWS[key]


def show_markdown(
    path: str | os.PathLike[str],
    parent: QWidget | None = None,
    *,
    title: str | None = None,
    button_factory: ButtonFactory | None = None,
    shared_look: bool = False,
    width: int = DEFAULT_WIDTH,
    height: int = DEFAULT_HEIGHT,
) -> MarkdownDialog:
    """Show `path` in a modeless window, or raise the one already showing it.

    The keyword arguments are `MarkdownDialog`'s, and are ignored for a
    window that is already open.
    """
    key = str(Path(path).resolve())
    existing = _WINDOWS.get(key)
    if existing is not None:
        try:
            existing.showNormal()
            existing.raise_()
            existing.activateWindow()
            return existing
        except RuntimeError:
            # Closed with Escape a moment ago: `reject()` deletes the widget
            # without ever calling `closeEvent`, and `destroyed` has not been
            # delivered yet. Drop it and open a fresh one.
            _WINDOWS.pop(key, None)

    dialog = MarkdownDialog(
        path,
        parent,
        title=title,
        button_factory=button_factory,
        shared_look=shared_look,
        width=width,
        height=height,
    )
    _WINDOWS[key] = dialog
    # `finished` first, and it is the one that matters: it is emitted
    # synchronously by close(), reject() and Escape, whereas deletion is a
    # `deleteLater` that lands on a later turn. Evicting only on `destroyed`
    # leaves a window that has been dismissed still registered, so the next
    # open "raises" a dialog on its way to being deleted and hands back a
    # window that vanishes a moment later. `destroyed` stays as the backstop
    # for a dialog that is torn down without ever being closed — with its
    # parent, say.
    dialog.finished.connect(lambda *_: _forget(key, dialog))
    dialog.destroyed.connect(lambda *_: _forget(key, dialog))
    dialog.show()
    return dialog


def close_markdown_windows() -> None:
    """Close every window this module opened.

    Worth calling from a main window's `closeEvent`. A parented dialog does
    not keep the application alive — it has a transient parent, so it is not
    the "last window" as far as `quitOnLastWindowClosed` is concerned — but it
    does stay on screen for as long as it takes the application to notice,
    and a help window outliving the window it is about is wrong on its face.
    """
    # A copy: closing each one mutates the dict it would otherwise be walking.
    for dialog in list(_WINDOWS.values()):
        dialog.close()
