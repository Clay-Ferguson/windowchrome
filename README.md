# windowchrome

This project is a dependency that's required by Sonar, Start Menu, Postit, and Lingo which are the four PyQt6 apps available under the 'clay-ferguson' github repositories. To use any of those four applications you'll need to have this project in a sibling folder next to those folders

This package does nine unrelated things for a PyQt6 application on Linux:

1. **A markdown viewer** (§5), so an app can show its own documentation — whatever is in its `docs/` folder — inside itself, with working links and images.
2. **Wide scroll bars** (§9), about twice the thickness the desktop draws, so they are easier to grab with the mouse. Per scroll area, opt-in, and self-contained.
3. **Radio buttons** (§10) with an enlarged, visibly outlined indicator, in place of the small near-black one the desktop draws. Per button, opt-in, and self-contained in the same way.
4. **A toggle switch** (§11) — a track with a sliding knob, to put where a check box would have gone. A widget you construct rather than a style you apply, and self-contained in the same way.
5. **Check boxes** (§12) with an enlarged indicator, light enough to see on a dark window, keeping the tick Qt draws. A style rather than a stylesheet, for the reason §12 gives. Per box, opt-in, and self-contained in the same way.
6. **A title bar and window frame** (§13) drawn by the app itself — a navy title bar and a gray border in place of the system's. One call per top-level window, opt-in, and self-contained in the same way.
7. **Menus** (§14): a menu bar and drop-downs with a light gray edge and separators where Fusion draws near-black ones, and room around each item. Per menu bar, opt-in, and self-contained in the same way.
8. **Text fields** (§15) with a visible fill and a light gray edge, where Fusion on a dark palette draws a near-black box. Per field, opt-in, and self-contained in the same way.
9. **Buttons** (§16) with room around the label, in one look shared by every app. Per button, button box or message box, opt-in, and self-contained in the same way.

None of them needs a setup call, an ordering rule around `QApplication`, or any particular platform. Written for an AI agent integrating it into an existing app: §3 covers installation, and each of §5, §9, §10, §11, §12, §13, §14, §15 and §16 is self-contained.

**The window frame (§13) replaces an earlier one, and is built differently on purpose.** This library used to color the system's own title bar, by choosing Qt's `bradient` Wayland decoration plugin and repurposing application palette roles and the application font for it, handed back to every widget through an application-wide event filter. That was removed as too fragile — it rested on undocumented plugin internals and leaked into every consuming app. §13 draws its own frame on a frameless window with documented Qt API only, touches nothing application-wide, and depends on no decoration plugin. Do not bring back any part of the old approach.

The numbering is historical: the sections that described the old title bar (§1, §4, §6, §7) are gone, and the rest keep their numbers because the consuming apps cite them from their own `AGENTS.md`.

---

## 2. Requirements

- PyQt6 (≥ 6.6). No other dependency.
- No platform requirement: nothing here depends on Wayland, X11 or the window manager. §13 is written for Wayland and tested by hand only there, but uses no platform-specific API, so it works under X11 too.

## 3. Installation

`windowchrome` is **not published to PyPI**. Clone it from GitHub and consume it from a **sibling directory** of the project using it — the sibling relationship is what makes the `../windowchrome` path below resolve, so the directory has to be named this and has to sit beside the consumer:

```bash
cd ..                      # the directory holding your-app/
git clone https://github.com/<your-account>/windowchrome.git
```

```
projects/
├── windowchrome/     <- this repo
└── your-app/
```

In the consumer's `pyproject.toml`:

```toml
dependencies = [
    "PyQt6>=6.6",
    "windowchrome",
]

[tool.uv.sources]
windowchrome = { path = "../windowchrome", editable = true }
```

`editable = true` is what makes side-by-side development work: the clone is used in place, so there is nothing to build and an edit here is picked up by every consumer on its next run, with no reinstall. If the sibling checkout is missing, `uv run` fails with an unresolved path dependency rather than with anything subtle.

A consumer that is itself not an installable package keeps its own `[tool.uv] package = false`; that governs the consumer and does not conflict with the source above.

## 5. The markdown viewer

No setup and no platform requirement. Two names do the whole job.

```python
from windowchrome import show_markdown

show_markdown(
    docs_dir / "USER_GUIDE.md",
    parent=main_window,
    title="Sonar — User Guide",
    shared_look=True,
)
```

and, from the host's main window `closeEvent`:

```python
from windowchrome import close_markdown_windows
close_markdown_windows()
```

`show_markdown()` returns the dialog. `MarkdownView` is the widget on its own, for markdown shown somewhere that is not a dialog — which is why the rendering does not live inside `MarkdownDialog`.

`title` names the document the window is opened on. Anything navigated to from there is named by its own first heading instead — a window that can follow a link cannot keep the title it opened with, or it ends up headed "Query Syntax" while showing the user guide.

### The shared look

`shared_look=True` is what a new app should pass. It does everything the apps used to repeat after the call: the window goes in our frame (§13) with the default colors, the view gets the wide scroll bars (§9) with the GTK handle gray, the text is 13pt and the buttons 15pt. The document is black on white, on a dark theme too: Qt's links are always pure blue, which cannot be read on a dark background, and the view is given a light palette before anything is loaded rather than the links being recolored afterwards. It has the menus' light gray edge (`DIVIDER_BORDER`, §14) in place of Fusion's near-black one. On a dark theme the window's background is the palette's `Base` rather than its `Window`, because an app may have lightened `Window` for its own panes (Crenel does) and its help window would then not match the others. The sizes are fixed rather than taken from the app, so a document looks the same in all of them. `CredExpress/credexpress/help.py` and `Crenel/crenel/help.py` are the examples to follow.

It is off by default so that an app already calling `show_markdown()` and styling the result itself does not change. Do not combine it with those calls: remove them when turning it on.

### What Qt gives you, and what it does not

Qt renders markdown itself: `QTextBrowser.setMarkdown()` and `setSource(url, MarkdownResource)` handle headings, tables, fenced code, blockquotes, task lists, links and images. **No markdown package is a dependency and none should become one.** Measured on a real 632-line document: 21268 characters, 30 headings, 12 tables, 27 fenced code blocks.

Qt's own history is enough, too. `setSource` → navigate → `backward()` returned to the first document **and restored the scroll bar to the exact value it was left at** (2897). So there is no history stack in this library and no scroll bookkeeping: `backward()`, `isBackwardAvailable()` and the `backwardAvailable(bool)` signal are the whole of it, and the last drives the Back button's `setEnabled` directly.

What Qt does not do is give headings anchor names, so a `[Contents](#contents)` link has nothing to scroll to; fit an image to the view; or put any space above a heading. That is the entire gap, and all three are closed without changing the document.

### The rule everything else follows from: never modify the document

**This view renders what Qt renders.** It does not restyle it. There is no theme-aware link color and no code-block background, and that is a decision rather than an omission.

An earlier version had both, plus injected heading anchors, and the cost was out of all proportion. Each was a pass over the rendered document merging a format per fragment or per block — several hundred changes. Applied to a document Qt is laying out *incrementally*, which is what happens whenever the widget is already on screen when the content arrives, the layout stops part way through: every block past that point keeps a height of **zero**. On screen that is a run of paragraphs rendering as a band of blank space — text present, selectable and copyable, but invisible and occupying almost no height. Measured on the 632-line guide: 73 of its 302 paragraphs never laid out, and the document reported itself 5338px tall instead of 7480.

**Batching the changes into one `beginEditBlock()`/`endEditBlock()` is not a cure.** It looked like one, and gave a perfect render of the document it was first tried on. Tried again later, for heading margins, on random documents with the window resized, the font changed or Back pressed while they loaded, it made text vanish in 8 of 493 runs (4 different cases, since the same random runs were repeated), and the text was still missing 2 seconds later. An unmodified view had no failure in 246 runs. So the answer is to make no changes:

- **Fragment links do not need anchors in the document.** `scroll_to_heading()` reads the headings, matches the slug, asks the layout where that block sits, and sets the scroll bar. Nothing is written. It works from `sourceChanged` too, before Qt has laid out the rest, because asking for a block's rectangle lays the document out as far as that block. It also deletes a failure mode outright: injected anchors had to be re-applied after every `backward()`, since that re-renders; found headings never need re-applying.
- **The link color is Qt's.** For the record, it cannot be changed *except* by modifying the document: the importer sets an explicit `ForegroundBrush` of `#0000ff` on every link fragment, and `QPalette.Link` is ignored — verified by pixel-sampling a render with the role set to red and to green, which painted identical blue. A host that truly needs a different link color on a dark background is asking for the pass that broke the layout; weigh it against that.
- **Code blocks are monospace, with no background band.** Cosmetic, and not worth touching the document for.

The one piece of appearance that *is* set here is the white space around the text, and it is set without touching the document: `DOCUMENT_MARGIN` (20px, up from Qt's 4) goes onto the document's root frame in the view's constructor, before anything is loaded. Qt's default puts the first character hard against the frame and the longest line hard against the scroll bar, which reads as broken rather than as plain. A margin is a property *of* the document rather than a change *to* it — no format merges, no relayout of blocks already laid out — and, measured, it survives `setSource`, `backward()` and `set_markdown()` without being re-applied and leaves `isModified()` false, so `test_the_document_is_never_modified` still holds.

Two things scale with it, and are why it is a named constant rather than a number in a constructor: `loadResource`'s viewport fallback subtracts it from both sides, and `MarkdownDialog.CONTENT_INSET` is written as `60 + 2 * DOCUMENT_MARGIN`. Widen the margin without those and images start overflowing into a horizontal scroll bar.

**Room above headings is markdown, added before Qt parses it.** Qt gives a paragraph 8px above and below and a heading 0, so sections ran together. A default stylesheet is ignored for markdown, and setting the margins afterwards is the modification ruled out above. So `space_headings()` puts a paragraph holding one non-breaking space (`HEADING_SPACER`, `&nbsp;`) above every heading except one that starts the document. Qt then lays out an ordinary document: no text vanished in 389 runs of the same test. The file on disk is not touched. What to know about it:

- It is on for every host, with nothing to call.
- The gap is one line of the view's font, about 40px at 13pt with the paragraph margins. A lower spacer was tried as HTML with a small font size, and Qt showed no space at all.
- It follows fenced code blocks, because a `#` comment in a shell example is not a heading, and `&nbsp;` in a code block would be shown as those six characters.
- Only `#` headings get it. One underlined with `===` or `---` is left as it is.
- Text copied from across a heading has an extra, blank-looking line in it.

`MarkdownView` therefore implements exactly two things, and both are places Qt asks a subclass to fill in rather than places it has to be reached into:

**1. `loadResource()` — heading room and image fitting.** `setSource` asks for the markdown file here, on every load and on `backward()`, so this is where `space_headings()` is applied. (`set_markdown()` has no file to ask for, and applies it itself.) Images come the same way. Qt does not read image files itself: it calls `loadResource` during layout, **before the first paint**, and lays out whatever comes back at the size it comes back. So returning an already-scaled `QImage` is the whole of fitting one — no walking the document afterwards rewriting `QTextImageFormat` widths, no second layout pass, no flash of an oversized image. Measured with a 1153×935 screenshot in a 684px viewport: without it, horizontal scroll bar 477 and a 1161px document; with it, scroll bar **0** and a 682px document, on the first render.

Two details that are not obvious. The base implementation returns the file's raw bytes as a **`QByteArray`**, not an image, so decoding them is not optional. And scaling is **down only** — a small inline icon is already the size it wants to be.

The dialog pins its `minimumWidth` to the width it fitted images to. That is what makes "one render" true for the life of the window: measured, dragging narrower than the fitted width brings the overflow back (a 420px window put the scroll bar at 278), and the only cure would be dropping the image cache, re-rendering, and restoring the scroll position. Pinning the minimum means that path does not exist. Widening is free — an image stays its size rather than upscaling, which is right for a screenshot.

**2. Link handling.** `setOpenLinks(False)` and an `anchorClicked` handler, because Qt's own is unsafe here:

- **Nothing reaches `setSource` that has not been stat'd.** `setSource` does not fail on a URL it cannot load: measured, an `https://` URL and a missing local file each left the document at **1 character** and still pushed a history entry, and `setOpenExternalLinks(True)` did not prevent it — that flag is only consulted on the click path. A click on a target that does not exist does nothing, which is a better outcome than a blank window.
- **An in-page link scrolls; it never calls `setSource("#x")`.** With a source already set, `#x` resolves *against it* and reloads: measured, 21268 → 23149 characters and the scroll bar did not move.

Slugs are GitHub's rule over the *rendered* block text, `-1`/`-2` for repeats. Rendered, not source: the importer has already eaten the backticks, so `` ## `search.included` `` arrives as `search.included` and slugs to `searchincluded`, which is what GitHub produces for the same heading — so a link written against the file on GitHub resolves against the file in the widget. `heading_slugs()` is exported for exactly one reason: anything that *checks* a document's links must number repeats identically, and a checker with its own copy of the rule is one that will eventually disagree with the view.

`test_the_document_is_never_modified` asserts `document().isModified()` is false after loading and navigating. That is the guard on all of the above: any styling pass that creeps back in has to modify the document, and would fail it.

### Search

Above the document is a search field with Prev and Next buttons, in every host, with nothing to call. Enter always searches from the top of the document; Prev and Next go on from the current match, and both wrap round. Case is ignored, and a match cannot run from one paragraph into the next.

`MarkdownView.find_text(text, backward=False, restart=False)` does the work, for a view shown somewhere else. It is Qt's own `QTextDocument.find()`, and the match is shown by selecting it, which is not a change to the document. Two things in it are deliberate:

- **It asks the document, not `QTextEdit.find()`**, which moves the view's own cursor. Wrapping round with that scrolls the view to the end of the document even when there is nothing to find.
- **With no match the selection is cleared** and the view stays where it is, so the match of an earlier search is not left looking like the answer to this one.

The dialog turns `autoDefault` off on its buttons. A `QDialog` gives Enter to one of them as well as to the field, and that would be Prev, so a search would land on the last match. `test_enter_searches_from_the_top_and_the_buttons_go_on_from_there` is the guard.

### Buttons, and why there is a factory

The dialog's Prev, Next, Back and Close buttons wear the shared look (§16) without being asked. `button_factory` is for a host that has more to do to a button than that, such as fixing its size or giving it the app's own font size, and it wins over `shared_look`. It is typed `Callable[[str], QAbstractButton]`, so the button need not be a `QPushButton`.

Without `shared_look`, an app that frames its windows (§13) calls `apply_frame()` on the dialog `show_markdown()` hands back. It is already showing by then, which `apply_frame()` allows for.

`.view`, `.search` and `.button_row` are public for the styling a factory cannot reach — a host that widens its scroll bars everywhere calls `apply_scrollbars(dlg.view)` (§9) on what `show_markdown()` hands back. The dialog does not call it itself unless given `shared_look`: the wide bars are a host's decision, and an app that has not made it should not have them appear in its help window alone.

### The registry, and the two ways a dialog dies

Windows are modeless and kept in a module-level dict keyed by the resolved path, so asking for a document twice raises the window already showing it. Eviction is the subtle part, and it is measured:

- **A dismissed dialog must be evicted synchronously.** `close()`, `reject()` and Escape all emit `finished` immediately, but deletion is a `deleteLater` that lands on a later turn. Evicting only on `destroyed` leaves a dialog that is on its way out still registered — so the next open "raises" it and hands back a window that vanishes a moment later. Hence `finished`, with `destroyed` kept as the backstop for a dialog torn down without being closed.
- **Eviction compares identity, and never calls a method on the dialog.** `destroyed` arrives a turn late: close A, open B for the same path, and A's notification lands with B already registered. Without `_WINDOWS.get(key) is dialog`, B is evicted and a third open stacks a duplicate. The check is a Python wrapper comparison, which is also the only kind that is safe from a `destroyed` handler — by then the C++ object is gone and touching it raises.
- `close_markdown_windows()` iterates a **copy**, because each close mutates the dict.

**A parented modeless dialog does not hold the application open.** It has a transient parent, so it is not a "primary" window and `quitOnLastWindowClosed` still fires — measured, the app quit with a help window visible. But that window *is* still on screen for as long as that takes, so a host should still call `close_markdown_windows()` from its main window's `closeEvent`. An *unparented* window is a different story and would keep the process alive.

## 8. Troubleshooting

**The markdown viewer:**

| Symptom | Cause |
| --- | --- |
| The help window is blank, or one character long | Something handed `setSource` a URL that is not an existing local file. It does not fail; it renders nothing and pushes a history entry. Stat first — see §5 rule 2. |
| A Contents link does nothing | A heading was renamed, so its slug moved with it. `scroll_to_heading()` returns False when no heading matches. |
| A band of blank space mid-document; the text is there if you select and copy it | Something modified the document, and an incremental layout stopped part way through. The view must never write to it, not even in one batch — see §5. |
| A heading has no room above it | It is underlined with `===` or `---` rather than written with `#`, or a code block above it was never closed. See §5. |
| A wide screenshot scrolls sideways | `loadResource` was overridden without decoding the `QByteArray` the base class actually returns, or the window's `minimumWidth` was not pinned to the width images were fitted to. |
| Links are blue and hard to read on a dark background | Qt's color, and it cannot be changed without modifying the document. Pass `shared_look=True`, which shows the document on white. See §5. |
| Re-opening a document gives a window that vanishes | The registry is evicted only on `destroyed`. A dismissed dialog is still registered until its `deleteLater` runs — evict on `finished`. |
| `RuntimeError: wrapped C/C++ object has been deleted` | Something called a method on a registered dialog after it was dismissed, or eviction compares with `==` rather than `is`. |
| The app does not exit after its main window closes | Only possible with an *unparented* window: it becomes a primary window. Parent the dialog, and call `close_markdown_windows()` from `closeEvent`. |

**The window frame (§13):**

| Symptom | Cause |
| --- | --- |
| The system title bar is still there, above the drawn one | The window was never handed to `apply_frame()`. Call it once for each window, before the first `show()`. |
| The app's content overlaps the title bar | Something set the *window's* contents margins after the frame did, or the content was positioned by hand rather than by a layout. The frame owns the window's margins; put margins on the layout instead. |
| A dialog's title bar is the system's | That dialog was not handed to `apply_frame()` — typically a static `QMessageBox.critical()` call. Build the box, frame it, then `exec()` it. A desktop file chooser keeps the system's bar by design. |
| No resize cursor at an edge | The window is maximized or fullscreen, or fixed in that axis (`setFixedSize()`; a `QMessageBox` always is). |
| A crash, or `wrapped C/C++ object … has been deleted`, painting a title bar | Something in the frame holds a reference to its window, so the window is freed by the cycle collector at an arbitrary moment. See §13. |

**Menus (§14):**

| Symptom | Cause |
| --- | --- |
| A near-black line under the menu bar | The bar was never handed to `apply_menus()`, or a later `setStyleSheet()` on it replaced the sheet. |
| One drop-down has a near-black edge and cramped items | That `QMenu` was built on its own — `QMenu(self)`, or added with `addMenu(menu)` — so it is the window's child, not the bar's. Pass it to `apply_menus()` too. |
| A text field's right-click menu is unstyled | Qt builds it inside the widget on the fly; §14 does not reach it. |
| The menus are light on a dark desktop | The dark palette was set on the window, not the application. A styled bar does not inherit its parent's palette. |

---

## 9. Wide scroll bars

A desktop's own scroll bar is a few pixels wide and fiddly to hit with a mouse. `scrollbar_style()` returns a Qt stylesheet drawing one at `SCROLLBAR_SCALE` (2) times that, and `apply_scrollbars()` puts it where it goes:

```python
from windowchrome import apply_scrollbars

apply_scrollbars(self.results)                       # a QAbstractScrollArea
apply_scrollbars(self._text_edit, field_background)  # ... painted some other color
```

Nothing to call before or after the `QApplication`, and no platform requirement. It is opt-in per scroll area rather than an application-wide stylesheet, because an application-wide one would sever palette inheritance across every widget in the app to change two.

Four things about it are deliberate, and each looks like something worth simplifying until you know why:

- **The thickness is read, not assumed.** `QApplication.style().pixelMetric(PM_ScrollBarExtent)` is what the desktop would have drawn; the style doubles *that*, floored at `MIN_SCROLLBAR_EXTENT` (12) in case a style reports something implausibly small or nothing at all. A fixed pixel count would be double on the one theme it was measured against and wrong on the next.
- **The steppers have to be described.** Styling a scroll bar at all opts it out of native drawing, so the groove, the handle *and* both stepper buttons become this stylesheet's problem. `add-line`/`sub-line` are explicitly collapsed to zero size: left undescribed they render as blank boxes at each end. Zero-sized steppers also give the handle the whole length of the bar, which is the point of the extra width.
- **The contrast goes both ways.** The handle is `base.lighter(230)` on a dark pane and `base.darker(140)` on a light one, chosen by `base.lightness() < 128`, with hover a further step in the same direction. A single pinned gray suits exactly one of the two themes.
- **The stylesheet goes on the two `QScrollBar` children, never on the scroll area.** The area keeps its native rendering and only the bars change.

A host that wants a particular handle color — to match another toolkit's bars, say — passes `handle=` as well; the hover is still derived from it, a step further from `base`. Leave it out and the handle follows `base` as above, which is the right default: a pinned gray suits one theme.

```python
apply_scrollbars(self.tree, handle="#777777")
```

### The `base` argument

`base` is the color the bar sits *in*; the groove is painted with it so the bar reads as part of the pane rather than as a stripe laid over it. It defaults to the palette's `Base`, which is what a pane normally is. A host that paints its field some other color — one *derived* from `Base`, say — passes that color instead, or the groove shows through as a visibly different shade against the field:

```python
field = QApplication.palette().color(QPalette.ColorRole.Base).lighter(130)
edit.setStyleSheet(f"background-color: {field.name()};")
apply_scrollbars(edit, field)
```

---

## 10. Radio buttons

The native radio indicator is small — around 13px — and rings itself in a near-black that all but disappears against a dark dialog. `radio_style()` returns a Qt stylesheet drawing a bigger one in a color that shows, and `apply_radios()` puts it on the buttons:

```python
from windowchrome import apply_radios

apply_radios(self._file_radio, self._sh_radio,
             base=field_background, point_size=UI_POINT_SIZE)
```

Like the scroll bars (§9): nothing to call before or after the `QApplication`, no platform requirement, and opt-in per widget rather than an application-wide stylesheet that would sever palette inheritance everywhere.

Three things about it are deliberate:

- **The whole indicator has to be described.** Styling `::indicator` at all opts the button out of native drawing, so the circle, its ring and the checked state are all this stylesheet's problem. There is no "keep the native dot, just bigger".
- **The checked state is a filled circle, not a ring with a dot in it.** A stylesheet element has one border, so a gap between the ring and an inner dot cannot be drawn without giving up the ring — and the ring is what makes the *unchecked* state visible at all. At `RADIO_INDICATOR_SIZE` (22px) a solid fill is unambiguous.
- **The ring and the fill come from the palette's `Text`.** So the indicator reads as bright as the label beside it, and follows the desktop between a light theme and a dark one instead of pinning a gray that suits one of them.

`base` is the color painted inside an unchecked circle — the same argument, with the same reasoning, as the scroll bars' `base` (§9). It defaults to the palette's `Base`; a host whose dialog fields are painted some color derived from `Base` passes that instead. `point_size` sets the label's font size, and is left to the widget's own font when omitted.

---

## 11. The toggle switch

Where a setting is on or off and the app wants to *say* so — a mode you can see from across the room — `ToggleSwitch` draws the switch a phone's settings screen draws: a rounded track with a knob that slides to the far end when it is on.

```python
from windowchrome import ToggleSwitch

self.edit_toggle = ToggleSwitch(self, on_color=HIGHLIGHT_BG)
self.edit_toggle.toggled.connect(self._handle_edit_toggled)
```

Like the scroll bars (§9) and the radio buttons (§10): nothing to call before or after the `QApplication`, and no platform requirement.

Three things about it are worth knowing:

- **It is a painted widget, not a stylesheet.** The other two helpers are stylesheets because what was wrong with the native widget was its size and its color. Here the *shape* is wrong: a check box indicator is a square with a tick in it, and no stylesheet moves a knob from one end of a track to the other. Qt's own route would be a pair of images swapped on toggle, which pins the colors into files. A checkable `QAbstractButton` with its own `paintEvent` is a dozen lines and follows whatever colors it is handed.
- **It is still the button it inherits from.** `isChecked()`, `setChecked()`, `toggle()`, `toggled`/`clicked`, Space to flip it, and the focus and tab behavior are all `QAbstractButton`'s. Only the painting is this library's, so a host swapping a `QCheckBox` for one changes the constructor and nothing else. It has no label of its own — put a `QLabel` beside it, which is what a settings row wants anyway.
- **Its size is fixed, not laid out.** `TOGGLE_WIDTH`×`TOGGLE_HEIGHT` (40×22) by default, overridable per switch with `width=`/`height=`. A layout that stretched the track would not stretch the knob's travel with it, and the travel is what reads as a switch.

`on_color` is the track while checked — the host's accent, and the one argument worth passing; it defaults to the palette's `Highlight`. `off_color` (`#888888`) and `knob_color` (`#ffffff`) are pinned rather than taken from the palette: `Base` is the pane the switch is sitting on, so a switch painted from it would disappear into its background. Both are overridable. All three take a `QColor` or anything `QColor` accepts, since a host's accent is usually already a `"#rrggbb"` constant.

---

## 12. Check boxes

The native check box indicator is around 13px — sized for a mouse that never misses — and on a dark palette Fusion draws it as a near-black square that all but disappears when unchecked. `apply_checkboxes()` draws it at `CHECKBOX_SCALE` (2) times that size, in the fill and light gray edge of the text fields (§15), and leaves the label alone:

```python
from windowchrome import apply_checkboxes

apply_checkboxes(self.wrap_check, self.archive_check)
```

Like the scroll bars (§9), the radio buttons (§10) and the toggle switch (§11): nothing to call before or after the `QApplication`, no platform requirement, and opt-in per widget rather than an application-wide style.

Five things about it are deliberate:

- **It is a `QProxyStyle`, not a stylesheet, and that is not an oversight.** A stylesheet `QCheckBox::indicator { width: …; height: … }` does work: geometry is all it sets, so `QStyleSheetStyle` applies the size and still lets the native style paint the box and its tick. It works only while the rule stays geometry, though — add a `border` or a `background` and Qt takes the drawing to be yours, stops delegating, and paints only what the rule names. No CSS property draws a check mark (Qt's answer is `image: url(tick.png)`, i.e. images for every state), so the indicator renders empty and a checked box stops looking checked. Measured: `width`/`height` alone keeps the tick, `border: 2px solid #444` loses it. The proxy exists because that failure is silent and one word away — overriding the pixel metric changes the rectangle the native style is handed and never leaves the native drawing path. `radio_style()` (§10) goes the stylesheet route because a circle *is* drawable in CSS and a tick is not.
- **Only `PM_IndicatorWidth`/`PM_IndicatorHeight` are answered; every other metric is forwarded.** A style that scaled anything else would grow the widget's spacing and frames along with the box. `PM_ExclusiveIndicatorWidth` — the *radio* indicator — is among the metrics left alone, so the two helpers do not overlap. `test_every_other_metric_is_left_alone` is the guard.
- **A style is built per box and parented to it.** Not one shared instance and not `QApplication.setStyle()`: this is one widget's affordance, not a change of theme. The parenting is also load-bearing — `setStyle()` does not take ownership, so a style with no parent is collected out from under a live widget and crashes it.
- **The colors go in through the palette, and the native style still draws the box and its tick.** `drawPrimitive()` hands it a copy of the option whose `Base` is `text_field_background()`, then draws a `DIVIDER_COLOR` edge over the native one, whose color no palette role sets directly. The edge takes the palette's `Highlight` when the box is reached with the keyboard, as Fusion's own does. A disabled box is filled with the window color instead, as a disabled text field is.
- **The tick's color comes from the application's palette, not the box's.** Fill and tick have to be chosen together. A host that turns the label black for a moment, on a white window, recolors the option's text as well, and a black tick on the dark fill cannot be seen. `test_the_tick_shows_whatever_color_the_label_is` is the guard.

One thing to know before writing a test or debugging one: **`box.style()` does not necessarily hand this style back.** As soon as any ancestor widget carries a stylesheet, Qt slips its own `QStyleSheetStyle` in front of the widget's style and `style()` returns *that*. The metric still comes through it — the indicator is drawn at the enlarged size either way — but an `isinstance` check against `LargeIndicatorStyle` passes on a bare check box and fails on the same box inside a real window. Ask the box for the metric, or for `findChildren(LargeIndicatorStyle)`, and not for `style()`'s type.

The colors are read each time the box is painted, so they follow a palette change with no second call. As in §14 and §15, set a dark palette on the application, not on the window. `LargeIndicatorStyle` is exported for a host that wants the style object itself — to hand to a widget `apply_checkboxes()` does not cover, say — but the applier is the interface.

Where a check box is the wrong *shape* rather than the wrong size — an on/off setting the app wants to state loudly — `ToggleSwitch` (§11) is the other answer.

---

## 13. The window frame

The system title bar on GNOME under Wayland is drawn by a Qt decoration plugin (`adwaita` or `bradient`) with no color setting, and on a dark theme it comes out as dark as the window's own background, so nothing separates the window from its contents. `apply_frame()` hides it and draws one of the app's own: a title bar with the title centered and minimize, maximize and close buttons on the right, and a 2px border round the whole window, with rounded top corners and square bottom ones.

```python
from windowchrome import apply_frame

window = MainWindow()
apply_frame(window)        # once, before the window is first shown
window.show()
```

```python
box = QMessageBox(QMessageBox.Icon.Warning, title, text, parent=self)
apply_frame(box)           # a dialog: a close button only
box.exec()
```

Like §9–§12: nothing to call before or after the `QApplication`, no platform-specific code, and opt-in one window at a time. It takes any top-level `QWidget` — a plain one with a layout, a `QMainWindow`, a `QDialog`, or a `QMessageBox` built as an instance (the static `QMessageBox.critical()` and friends build and run their box in one call, so there is nothing to hand it; a host wraps them in a helper that builds the box, frames it and runs it).

### What it looks like

| Part | Active window | Inactive window |
|---|---|---|
| Title bar | `#1e3a5f` | `#112238` |
| Title and button glyphs | `#ffffff` | `#8fa1b8` |
| 2px line along the bar's bottom, inside it | `#2c6dbc` | `#1c3d5a` |
| Border, 2px | `#777777` | `#777777` |
| Top corners | 16px radius | 16px radius |
| Bottom corners | square | square |

These are `FrameColors`' defaults, taken from a GTK theme's CSS so a Qt window's frame matches the GTK apps beside it. Inactive is GTK's `:backdrop` — another window has focus — and follows Qt's window activation. The buttons light to `#2d5282` under the mouse and `#2c6dbc` while pressed; close turns red (`#c01c28`, pressed `#a51d2d`) with a white glyph. Override any of them:

```python
apply_frame(window, FrameColors(title_bg="#3b2a1e", title_line="#bc6d2c"))
frame.set_colors(...)      # later, on the WindowFrame apply_frame returned
```

The title bar's height comes from its (bold) font, at least `TITLE_BAR_MIN_HEIGHT` (44); with Ubuntu's default font it is 46px, the height of Ubuntu's own header bars. The title is centered in the space left of the buttons and elided if it doesn't fit, and follows `setWindowTitle()`. A `QDialog` (so a `QMessageBox` too) gets only a close button, as a dialog does on GNOME; `minimize=`/`maximize=` override that either way. Without a maximize button, double-clicking the bar does nothing.

| Action | Result |
|---|---|
| Drag the title bar | Moves the window (`QWindow.startSystemMove()`), once the mouse has moved the desktop's drag distance |
| Double-click the title bar | Maximize / restore |
| Drag within 8px of an edge, 16px of a corner | Resizes (`QWindow.startSystemResize()`), with the matching cursor |
| Maximized | No border, no resize zones, square corners; the title bar stays, and the maximize button shows a restore glyph |
| Fullscreen | No border, no resize zones, square corners, no title bar |

### How it is built, and why this way

Everything is attached to the one window it was handed. There is no event filter on `QApplication`, no application palette or stylesheet change, and nothing reaches into a decoration plugin — the three things that sank the old title-bar code (see the top of this README).

- **The window is made frameless** with `Qt.WindowType.FramelessWindowHint`, so no decoration plugin draws anything and nothing here depends on how one works inside.
- **The window stays the window, and the frame lives inside it.** `apply_frame()` sets the window's own contents margins: `FRAME_BORDER_WIDTH` (2) on every side, plus the title bar's height on top. Qt lays a layout out inside its widget's contents rectangle, so the app's layout — a `QMainWindow`'s menu bar, or a menu bar given to `QLayout.setMenuBar()` — lands below the title bar and inside the border with no change to the app's code. The title bar is a child widget placed in the top margin, outside the layout.
- **The border is a child widget, not the window's painting.** It covers the whole window, paints the window's background and the 2px ring round it, is transparent to the mouse, and is kept at the bottom of the stacking order, so the app's widgets cover it everywhere but the margin.
- **The corners are rounded by painting, on a translucent window.** `apply_frame()` gives the window `WA_TranslucentBackground` (that window only), so Qt stops filling its background and the pixels outside the curve stay transparent for the compositor to show the desktop through. The border widget paints the background in its place, as a rectangle whose top corners are rounded to `FRAME_CORNER_RADIUS` (16px; GNOME's own windows use 12) and whose bottom corners are square, and stays shown in every window state for that reason; the title bar, and a caption button's hover fill, round their top corners to sit inside it. It is still one buffer per window painted in the usual order — only the alpha channel, and who fills the background, are new.
- **A window that already has a native window gets a new one.** The usual case is one that is already showing, such as the dialog `show_markdown()` returns. A native window gets its alpha channel when it is made, and changing the window flags does not make another: measured on GNOME Wayland, the `QWindow` was the same one before and after, and both top corners were solid black. So `apply_frame()` destroys it (`QWidget.destroy()`) and shows the window again. Size, keyboard focus and the maximized state are kept, and the resize zones move to the new `QWindow`. Anything else holding the old `windowHandle()` has to ask for it again, which is one reason to frame a window before it is first shown where that is possible.
- **The resize zones are an event filter on the window's `QWindow`.** Every mouse event for a top-level window reaches its `QWindow` before Qt hands it to the child widget under the pointer, so a filter there sees an edge even where the app's tree view or scroll bar runs up to it — a filter on the frame's own widgets would see nothing there. In the zone it sets the resize cursor and swallows the event, so the child under it sees neither the moves nor the press and release; outside it, events pass through untouched. It is installed on the first `Show`, because a widget has no `QWindow` until then.

What the alternatives cost:

- **A wrapper widget around the app's content** takes the window's identity away from the app's code: `close()`, `setWindowTitle()`, the window state and activation all belong to the top-level widget, and would have to be forwarded. For a `QDialog` it cannot work at all — `exec()`, `accept()` and `reject()` need the dialog to *be* the window.
- **A margin around a child `QMainWindow`** is the same thing: an embedded `QMainWindow` stops being a window.
- **A stylesheet border on the content area** cascades into every child and severs palette inheritance — the reason §9 styles scroll bars one at a time — and does nothing for the title bar or for resizing.

### Things that are deliberate

- **The resize zone reaches into the content.** `RESIZE_GRAB_WIDTH` (8) from the outer edge: the 2px border plus 6px of whatever is inside, since 2px alone is too thin to hit. `RESIZE_CORNER_LENGTH` (16) along each edge from a corner counts as the corner. A window fixed in one axis (`setFixedWidth()`; a `QMessageBox` fixes both) offers no zones along it.
- **The move starts after the drag distance, not on the press.** Starting it on the press hands the pointer to the compositor before a second click can arrive, which makes double-click-to-maximize unreliable; GTK waits for the same threshold. On Wayland the compositor still accepts the move, because the button is held from the press it answers.
- **The button glyphs are painted, not icons.** Yaru ships only a close icon. Adwaita ships all four, but only as dark symbolic SVGs, which need Qt's SVG plugin to load at all (the `libqt6svg6` trap) and would then have to be recolored for this bar, for the inactive state and for the close button's hover. Each glyph is one to four 1px strokes in the color the state calls for — sharp at any scale factor, with no files.
- **Nothing in the frame holds a reference to its window.** The frame finds the window as its parent, and the buttons call the title bar's own methods rather than being connected to `window.close` and friends. A reference back would put the window in a reference cycle, so it would be freed whenever Python's cycle collector next ran instead of when its last reference went — measured, in the middle of painting the title bar, which crashed. `test_the_frame_does_not_keep_its_window_alive` is the guard.
- **The window's contents margins belong to the frame.** A host that sets them on the window itself is overwritten on the next resize. Margins on the window's *layout* are untouched and still apply inside the frame.
- **Translucency, not `setMask()`.** A mask is one bit per pixel, so its curve is jagged, and on Wayland a window without an alpha channel shows the masked-off corners black. Painting the shape on a translucent window is antialiased and needs nothing from the compositor beyond the alpha blending it does for every GTK window's corners.
- **No drop shadow.** GNOME draws none round an app-drawn frame, and faking one needs a translucent margin round the window. Qt has no public API to tell a Wayland compositor that margin is not part of the window, so maximizing and tiling would leave a visible gap. The border does the job.

### What the rounded corners ask of a host

- **Don't give a framed window a background of its own** — a stylesheet `background` on the window itself, or `setAutoFillBackground(True)`. Either paints the whole rectangle, square corners included. The frame paints the window's `Window` palette color for you; set the palette if you want another one.
- **Content running into a bottom corner needs nothing.** The bottom corners are square, so a status bar or pane flush against the border meets it cleanly. Only the top corners curve, and the title bar is what sits in them.
- **A window tiled to half the screen keeps its rounded top corners.** Qt exposes no tiled state on Wayland, so only maximized and fullscreen square them.

### What is lost against the system title bar

GNOME's window menu on a right-click of the title bar (Always on Top, Move to Workspace, …): opening it from an app needs Qt's private Wayland API. **Alt+Space** still opens it for the focused window, framed or not. An app cannot set always-on-top itself on Wayland — `Qt.WindowType.WindowStaysOnTopHint` works under X11, but the Wayland protocol has no request for it, so the user's choice in that menu is the only way.

File dialogs that Qt hands to the desktop (the GTK or portal file chooser) belong to another process and keep the system's title bar. That is expected, and not worth trading the native chooser for Qt's own.

### Testing it

What a test can reach is checked in `tests/test_frame.py`: `resize_edges()` (pure geometry) and `edge_cursor()`; where the frame puts the app's layout in each window state; which buttons there are and what they do; the painted colors, active and inactive; transparent top corners (square while maximized) and square bottom ones; that a window framed while showing gets a new `QWindow`; and that the `QWindow` filter swallows events in the zone and passes them through elsewhere. Offscreen paints transparent corners whether or not the native window has an alpha channel, so black corners only show on a real desktop. `startSystemMove()`/`startSystemResize()` are only checked for being called with the right edges — under `QT_QPA_PLATFORM=offscreen` nothing moves a window — so dragging, resizing and snapping have to be tried by hand on a real desktop.

---

## 14. Menus

Under Fusion on a dark palette, the line along the bottom of the menu bar, the edge round each drop-down and the separator lines inside one come out near-black, and vanish against the window behind them; the items are packed at the bare height of their text. `menu_style()` returns a Qt stylesheet that draws the edges and separators in a light gray, with room around each item, and `apply_menus()` puts it on a menu bar:

```python
from windowchrome import apply_menus

apply_menus(self.menuBar())                       # follows the palette
apply_menus(menu_bar, highlight=HIGHLIGHT_BG, highlighted_text=HIGHLIGHT_FG,
            hover=HOVER_BG, point_size=UI_POINT_SIZE - 1)
```

Like §9–§13: nothing to call before or after the `QApplication`, no platform requirement, and opt-in one menu bar at a time rather than an application-wide stylesheet. It sets a stylesheet on each widget it is handed and keeps nothing — no reference to the widget, nothing on the application.

### What reaches what

Set on a `QMenuBar`, the sheet reaches every drop-down and submenu made with `addMenu(title)`, because Qt makes that `QMenu` the bar's (or the menu's) child. A `QMenu` built on its own is not — a context menu made with `QMenu(self)` and `exec()`, or one handed to the bar with `addMenu(menu)`, is the window's child, and inherits nothing from the bar. Pass it to `apply_menus()` itself; any number of bars and menus can go in one call. The right-click menus Qt builds for a `QLineEdit`, a `QPlainTextEdit` or a `QTextBrowser` are made on the fly inside the widget, and this does not reach them.

### What a host passes

Only the parts an app may make its own, all keyword arguments:

| Argument | Is | Default |
|---|---|---|
| `highlight` | a selected item in a drop-down, and an open title on the bar | `palette(highlight)` |
| `highlighted_text` | the text on it | `palette(highlighted-text)` |
| `hover` | a title on the bar under the mouse, not yet open — a background only; the text keeps its color | the full highlight |
| `point_size` | the font size of the bar and its menus | the widgets' own font |

Colors take a `QColor` or a string. A string goes into the sheet as written, so `"#9e4b2e"`, `"rgba(158, 75, 46, 56)"` and `"palette(highlight)"` all work. A `QColor` is written out as `rgba(…)`, keeping its alpha (`QColor.name()` would drop it, and a hover wash depends on it). An app that leaves the colors out follows the desktop's highlight, as its unstyled menus did.

Everything else is the shared look, not an argument: `DIVIDER_BORDER`, the padding (`MENU_BAR_PADDING` `2px 4px`, `MENU_BAR_ITEM_PADDING` `6px 14px`, `MENU_PADDING` `6px 0`, `MENU_ITEM_PADDING` `8px 22px`, `MENU_SEPARATOR_MARGIN` `6px 12px`), and `MENU_ITEM_MIN_WIDTH` (200px).

### Things that are deliberate

- **The gray replaces Fusion's line rather than covering it.** The bar's rule carries `border-bottom: 1px solid #9a9a9a`; once a `QMenuBar` rule has a border, Qt paints the bar from the stylesheet instead of handing it to the native style, so Fusion's own line is not drawn at all. Measured: past the titles, every row of the bar but the last is the window color, and the last is the gray.
- **A drop-down with a border has its background stated beside it** (`background: palette(window)`). A bordered `QMenu` is no longer painted natively, and without a background the items can come out with no panel behind them.
- **The selected colors are restated, because an item rule draws a background.** `QMenu::item` carries `background: transparent`, and once an item rule draws anything Qt stops handing items to the native style — hover and selection included. A sheet that gave items padding and a background and stopped there would highlight nothing under the pointer. The same goes for the bar's titles.
- **The `min-width` is on the item, not the menu.** It is what opens a gap between a label and its right-aligned shortcut, which otherwise sit almost touching ("Undo Cut Ctrl+Z"). A width on `QMenu` widens the frame but leaves the items, and their highlight, at their natural width.
- **The highlight is `QMenu::item:selected:enabled`.** A disabled item the mouse is over is left exactly as it was. The obvious alternative, a `:disabled:selected` rule clearing the background, is not enough: measured, it cleared the background but the text kept the `:selected` rule's color, so a hovered disabled item turned bright as if it could be chosen.
- **The defaults are `palette()` references, not colors read at call time.** Qt resolves `palette(highlight)` and `palette(window)` against the widget's palette when it is polished, so the menus follow the palette the app actually runs with.
- **A separator is a 1px line in `DIVIDER_COLOR`, the gray of the drop-down's border.** A drop-down painted from the sheet (it is, because it has a border) draws a separator with no rule of its own as Fusion's sunken pair — a near-black line over one a shade lighter than the window — which on a dark palette can barely be seen, with no room above or below it. The items' text color was tried first and was too bright for a divider. The line is inset `MENU_SEPARATOR_MARGIN` from the sides and has the same room above and below.
- **The gray is pinned, not derived.** It has to read against a light surface and a dark one alike; a color derived from the palette suits one of them. `DIVIDER_BORDER` (`1px solid #9a9a9a`) and `DIVIDER_COLOR` are exported so that a host's other lines — under a header, above a status bar or a footer — are the same gray without a second copy of it.

### What the stylesheet asks of a host

- **Set a dark palette on the application, not on the window.** A widget carrying a stylesheet is cut off from its parent's palette, so a bar styled here does not see a palette set on the main window — it falls back to the application's. Every app this library serves sets its palette on the `QApplication`, where a desktop theme puts it anyway.
- **Don't style the bar or its menus a second time.** A later `setStyleSheet()` on the bar replaces this one outright. Rules of the app's own go in a sheet on some other widget, or are a case for an argument here.

### Testing it

`tests/test_menus.py` reads pixels from offscreen grabs (`WA_DontShowOnScreen`, `show()`, `processEvents()`, `grab()`) with `QImage.pixelColor()` — `QColor(image.pixel())` drops the alpha. Two things to know before adding to it:

- **Offscreen Fusion's palette is light**, so its own bar line there is a soft gray (`#d6d6d6`), not the near-black one. The dark case sets the *application* palette for the length of one test and puts it back, for the reason under "What the stylesheet asks of a host".
- **Offscreen Fusion never lets a disabled item become the active one** (`SH_Menu_AllowActiveAndDisabled` answers 0), so a test that hovers a disabled item and checks it is not highlighted passes without testing anything. The test gives its menu a parented `QProxyStyle` answering 1, and asserts the disabled action really is active before looking at the pixels.

The checks above — one line, not two; a hovered disabled item left alone; one gray separator line — fail when the rule they guard is taken out.

---

## 15. Text fields

Under Fusion on a dark palette, a text field is filled with `Base`, which is darker than the window, and edged in near-black, so it is hard to see where the field is. `text_field_style()` returns a Qt stylesheet with a lighter fill and the menus' light gray edge, and `apply_text_fields()` puts it on the fields:

```python
from windowchrome import apply_text_fields

apply_text_fields(self.name_edit, self.path_edit)             # follows the palette
apply_text_fields(self.notes, base=field_background, highlight=HIGHLIGHT_BG)
```

Like §9–§14: nothing to call before or after the `QApplication`, no platform requirement, and opt-in per widget. It covers `QLineEdit`, `QPlainTextEdit` and `QTextEdit`; spin boxes and combo boxes are not covered.

| Argument | Is | Default |
|---|---|---|
| `base` | the fill | `text_field_background()` |
| `highlight` | the edge of the focused field | `palette(highlight)` |

Both take a `QColor` or a string, as in §14. The edge (`DIVIDER_BORDER`), `TEXT_FIELD_PADDING` (`4px 6px`) and `TEXT_FIELD_RADIUS` (4px) are the shared look, not arguments.

### Things that are deliberate

- **The fill is mixed from the window and text colors on a dark theme**, `TEXT_FIELD_TINT` (0.12) of the way from one to the other. `QColor.lighter()` multiplies, so it would leave a black window's fields black. On a light theme the fill is the palette's `Base`, which already stands out.
- **The focused edge is stated.** Styling the border takes the frame off native drawing, and the native focus ring goes with it. The focused edge is the same width, so nothing moves.
- **No text color is set.** The palette's is right already, and setting one would replace the dimmed text of a disabled field. A disabled field also loses its fill.

### What the stylesheet asks of a host

- **Set a dark palette on the application, not on the window**, and before this call, for the reason in §14. The fill is worked out when `apply_text_fields()` runs, so an app that changes its palette while running calls it again.
- **It replaces a stylesheet the field already had.** Set a font size and the like with `setFont()`.
- **A multi-line field's wide scroll bars (§9) need the same fill as their `base`**, or the groove shows as a stripe: `apply_scrollbars(edit, text_field_background())`.

---

## 16. Buttons

Left to Fusion, a push button is barely bigger than its text. `button_style()` returns a Qt stylesheet that gives it room, a rounded edge and a fill, and `apply_buttons()` puts it on the buttons:

```python
from windowchrome import BUTTON_PRIMARY, apply_buttons

apply_buttons(self.browse, self.close)                  # ordinary buttons
apply_buttons(button_box)                               # every button in a QDialogButtonBox
apply_buttons(save, background=BUTTON_PRIMARY)          # the window's main action
apply_buttons(message_box)                              # a QMessageBox, before exec()
```

Like §9–§15: nothing to call before or after the `QApplication`, no platform requirement, and opt-in. It is for `QPushButton`s; a flat, icon-only `QToolButton` is left as it is.

| Argument | Is | Default |
|---|---|---|
| `background` | the fill, as a `QColor` or a color string | `BUTTON_NEUTRAL` |
| `point_size` | the label's font size | the widget's own font |
| `padding` | only for a button whose size is fixed, which passes `"0px"` | `BUTTON_PADDING` (`8px 20px`) |

The fills are named for what a button does: `BUTTON_NEUTRAL` (`#5a5a5a`) is any ordinary button, `BUTTON_PRIMARY` (`#4a6f45`) the main action of a window, `BUTTON_DANGER` (`#8a3b36`) one that destroys something. An app can pass a color of its own, dark enough for the light label (`BUTTON_TEXT`).

### Things that are deliberate

- **There is one padding.** The apps had several (`8px 20px`, `8px 24px`, `5px 16px`, and none at all), which is what this section exists to end. `padding=` is not for a denser row: padding inside a fixed size squeezes the content, so a square button holding an icon or an ellipsis drops it, and nothing else should.
- **The label is in the normal weight.** Bold was tried, and was too heavy across a whole row of buttons.
- **It is a function, not a button class.** Qt makes the buttons of a `QDialogButtonBox` and a `QMessageBox` itself, so a subclass could never reach them.
- **Every state is stated.** A fill takes the button off native drawing, and hover, pressed, disabled and focus feedback go with it. All of them are derived from the one background color.
- **The edge marks the focused button and the default one** in the palette's `Highlight`, since the native ring is gone. A stylesheet cannot tell a click from the Tab key, so a button that takes focus when clicked keeps the edge until focus moves on.
- **On a message box the sheet goes on the button box inside it**, not on the message box. That one is a framed window, and a window with a stylesheet stops passing its palette to its children (§13).
- **One button of a box can differ.** Style the box, then call again with that button: a widget's own sheet wins over its parent's.

### What the stylesheet asks of a host

- **Measure after styling.** A button's `sizeHint()` grows, so code that matches a field's height to a button, or fixes a button's width, reads the hint after `apply_buttons()`.
- **It replaces a stylesheet the button already had.**
