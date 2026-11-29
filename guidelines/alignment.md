# Alignment and native controls

How rows, icons, text and controls line up inside a page, and which system
controls a native client uses unchanged. These rules come from reviews of
AnixOps Net on macOS where every component was a system component and the
page still did not look native: content ran to the window edge, separators
started at different insets, text sat low in its row, and a hand-styled
switch replaced the system one.

Every rule here is measurable. Clients check them in CI on their screenshots
with a tolerance of **1 pt** (2 px at 2×, 3 px at 3×); "equal" below means
within that tolerance. Numbers are stable: a number is never reused or
renumbered, so a review and a CI failure can cite it.

## 1. Native controls

- **G1** A setting that takes effect immediately is the platform's native
  switch, on every platform (A5): SwiftUI `Toggle` (on macOS with
  `.toggleStyle(.switch)`, because the macOS default is a checkbox), Compose
  `Switch`, WinUI `ToggleSwitch`, GTK `GtkSwitch`, `role="switch"` on the
  web. A checkbox is only for an option submitted with a button (a form in a
  dialog or sheet) and for selecting several items of a list.
- **G2** Switches, checkboxes, radio buttons, sliders and segmented controls
  are drawn by the system: no custom style, no tint, no custom colour, size or
  border, and no hand-drawn replacement. They follow the system accent and the
  size the system uses in that container.

## 2. Margins and grouped sections

- **G3** Page content never touches the window or screen edge. It keeps the
  side gutter from [`layout.md`](layout.md) (16 on phones, 24 on tablets,
  at least 24 on desktop), or the inset the platform's grouped form draws
  where the platform draws it.
- **G4** Grouped rows sit inside rounded sections: the platform's inset
  grouped list or form, or a card on `--bg-elevated` with `--radius-md`.
  A page is never a stack of full-width bands. A notice inside a list is a
  row of its section with a coloured icon (F2), not a full-width tinted band
  across the list. On macOS main windows a list of objects is a table
  ([macos-structure](macos-structure.md) X3), not a card.
- **G5** Inside one section every separator starts at the same inset: the
  leading edge of the row text when rows have leading icons or controls,
  otherwise the section's content inset, and they all end at the same
  trailing inset. A row with a switch or checkbox does not move its
  separator.

## 3. Rows

- **G6** A row's content is centred vertically: the space above the first
  line of text equals the space below the last line. Rows of the same kind in
  one section have the same height.
- **G7** A section's padding matches its rows: the section adds no space of
  its own above the first row or below the last row, so the space above the
  first row's text equals that row's own padding (the space below its text),
  and likewise for the last row. With rows of one height this is the row
  spacing inside the section. The leading padding equals the trailing
  padding.
- **G8** A key-value row puts the label and the value on one baseline and
  one vertical centre, in the same font size. The value uses the system font;
  only addresses, domain names, keys and other identifiers use the monospaced
  font, at the same point size, baseline-aligned with the label. The value
  is trailing-aligned on pointer platforms.
- **G9** An icon next to text is centred on the text: on the line's centre
  for one line, on the centre of the text block for two or more lines.
  Status dots, leading icons, copy buttons and disclosure chevrons follow the
  same rule. Icons take their size from the text style next to them (SF
  Symbols scale with the font; other platforms use the icon size of that
  type token), not from a fixed frame.

## 4. Type and emphasis

- **G10** Text uses the platform's text styles mapped to the type scale in
  [`typography.md`](typography.md). Code does not set point sizes or font
  families directly; the token files and the platform text styles are the
  only sources.
- **G11** Colour in a row carries state only (H4). A row has at most one
  pill (N34); roles, kinds and properties that are not a state are plain
  `--label-2` text or a column, never a second or third coloured badge.

## 5. Review checklist

1. Is every instant setting a native switch, unstyled? (G1, G2)
2. Does the content keep its gutter and sit in rounded sections? (G3, G4)
3. Do all separators in a section start at one inset? (G5)
4. Is each row's text centred, with equal padding above and below? (G6, G7)
5. Do key-value rows share one baseline and one font size? (G8)
6. Are icons centred on their text, sized by the text style? (G9)
7. Are fonts only from text styles, and badges at most one per row? (G10, G11)
