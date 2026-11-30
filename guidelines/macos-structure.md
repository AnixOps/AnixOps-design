# macOS app structure

How an AnixOps macOS app lays out its windows so that it reads as a Mac app and
not as a stretched iOS app. This file takes the three-column native approach:
sidebar, content and inspector, with settings in a window of their own.

Rules are numbered (`X1`, `X2`, …) like those in [`density.md`](density.md) and
[`alignment.md`](alignment.md): a number is never reused or renumbered, so a
review and a CI failure can cite it. Where a rule can be measured it is stated
with numbers; geometry checks use the 1 pt tolerance of `alignment.md`. Rules
already defined in `density`, `alignment`, `keyboard` and `actions` are cited
here, not restated.

Each rule ends with its reason and how it is checked: **static** (read or grep
the source, nothing runs), **geometry** (measure a screenshot or the
accessibility tree) or **review** (a reviewer goes through the list by eye).
UI strings stay in Chinese, as in the product.

## 1. Window frame

- **X1** The main window is a `NavigationSplitView`: sidebar, content and an
  optional inspector (`.inspector`). The sidebar lists objects, not only
  pages. Under proxy it lists every subscription and "策略组"; under rules it
  lists "我的规则", "规则集" and "DNS"; under networking it lists overview,
  members, subnets, paths and this device; the "观察" group lists activity and
  requests; extensions are one item of their own. Settings are not in the
  sidebar (X6).
  - Reason: the sidebar is the navigation of a Mac app; the user reaches an
    object directly instead of opening a page and searching it.
  - Check: static (the root view is a `NavigationSplitView`, no `TabView` as
    top-level navigation); review (the groups and items above).
- **X2** The content area has no maximum width: it is never capped and centred
  with `.frame(maxWidth: <constant>)`; tables and forms fill the window. The
  only exception is empty states and onboarding copy, as a text block with a
  width limit of 520.
  - Reason: a capped, centred column is a phone layout scaled up; side margins
    on a wide window take away the room tables need for side-by-side
    comparison.
  - Check: static (in main-window views `maxWidth:` followed by a number
    appears only on empty-state text blocks); geometry (at a 1600 wide window
    the content keeps the margin of G3 on both sides).

## 2. Content

- **X3** Two or more columns of like objects (nodes, policy groups, rules, rule
  sets, members, subnets, requests, events) are a SwiftUI `Table` with sortable
  columns, resizable column widths, multiple selection and `⌘A`. Rows or cards
  are never drawn by hand in a `ScrollView` or `VStack` to imitate a table.
  Column order, widths, visibility and grouping follow density N8, N9, N17, N18
  and N29. On macOS main windows lists of objects are tables, not cards:
  alignment G4's rounded sections apply to forms (the settings window,
  inspector groups, sheets), not to lists of objects.
  - Reason: the native table brings sorting, column widths, multiple
    selection, keyboard navigation and accessibility; every one of them must be
    rebuilt for a hand-drawn list.
  - Check: static (the list view of each object above contains `Table(`, and
    its file has no `ForEach` in a `ScrollView` drawing whole rows); review
    (drag a column edge, click a header to sort, press `⌘A`).
- **X4** Detail and editing live in the right-hand inspector: selecting a table
  row shows its details there and edits happen in place. The main window's
  detail area never pushes a sub-page with `NavigationLink` or
  `navigationDestination`. The settings window's former sub-pages
  (notifications, privacy, advanced) are its tabs (X6), not pushed pages. A new
  object is made in a sheet sized to its content (forms: `actions.md` section
  7). The inspector toggle is a toolbar item with the shortcut `⌥⌘I`
  (`keyboard.md` section 3).
  - Reason: pushing a page is a phone navigation habit; on a Mac it hides the
    list, so the user cannot edit the next item against it.
  - Check: static (no `navigationDestination` and no `NavigationLink` in the
    main-window sources, except sidebar links); review (selecting a row changes
    the inspector, `⌥⌘I` toggles it).

## 3. Toolbar, settings, overview and status bar

- **X5** Page-level actions (test latency, update subscription, new, filter,
  inspector toggle) and search are in the window toolbar, with search as
  `.searchable`; the content area has no row of page-level buttons. The window
  title is the name of the object selected in the sidebar and the subtitle
  gives the key count, such as "42 个节点". Order and emphasis of the actions
  follow `actions.md` section 3.
  - Reason: the toolbar is where a Mac window keeps page actions; the user does
    not hunt for buttons inside the content.
  - Check: static (page `Button`s are inside `.toolbar {}`, no `HStack` of
    buttons at the top of a page); review (title and subtitle follow the
    sidebar selection).
- **X6** Settings are a window of their own: a `Settings {}` scene opened with
  `⌘,`. Its top is tabs with an icon and a text label (通用, 连接, 外观, 通知,
  隐私, 高级); each tab is one `Form` with `.formStyle(.grouped)`. The window
  width is fixed and its height follows the content. A choice of one value uses
  a pop-up button (`Picker` with `.menu`), not a segmented control; switches
  follow alignment G1 and G2.
  - Reason: Mac users open settings with `⌘,`; settings in the sidebar mix
    preferences with objects.
  - Check: static (a `Settings {` scene exists, no `.pickerStyle(.segmented)`
    on a settings page); review (`⌘,` opens it, every tab has icon and text).
- **X7** The overview is compact: no dark hero card and no gradient. At the top
  is one row of key-value summary (status, node, mode, throughput), below it
  native tables (policy groups, recent events), and subscription usage is in
  the bottom status bar (X8). The connection switch stays at the bottom of the
  sidebar and matches the menu bar icon. Key-value alignment in the summary row
  follows alignment G8.
  - Reason: the overview is where the user wants the state at a glance; a large
    card takes the height the tables need.
  - Check: static (the overview has no gradient fill and no full-size
    `RoundedRectangle` hero); geometry (the summary is one row); review (the
    connection switch and the menu bar icon show the same state).
- **X8** A table page may have a status bar at the bottom showing the selection
  count and totals, such as "已选 1 项" and subscription usage. It is 28 pt
  high and its text is `.footnote`. It holds no action buttons (X5).
  - Reason: counts and totals are passive information; a fixed narrow strip
    does not take content space or jump.
  - Check: geometry (status bar height 28 pt, footnote text size).

## 4. Interaction, size and density

- **X9** Mac interaction is complete: table rows have a context menu that
  matches the toolbar and inspector actions, the `Delete` key deletes
  (`.onDeleteCommand`; deletion is still confirmed as in `actions.md` D1 and
  D2), and rows that the app draws itself (not a native `Table` or `List`)
  highlight on hover; a native `Table` keeps the system behaviour, which has
  no hover highlight (Finder, Mail). The main window accepts a dropped
  subscription link or configuration file as an import. `.swipeActions` never
  appears on macOS.
  - Reason: right click, `Delete` and drag and drop are gestures a Mac user
    tries without a hint; swipe actions have no counterpart on a trackpad.
  - Check: static (tables have `.contextMenu` and `.onDeleteCommand`, the main
    window has `.onDrop` or `.dropDestination`, no `.swipeActions` in macOS
    targets); review (the context menu matches the toolbar).
- **X10** Window size: the main window opens at 1240×800 and its minimum is
  900×560. When the window narrows, the inspector collapses first, then
  secondary columns hide in the order density gives (`live-data.md` L17 for the
  request list), and the sidebar collapses last; there is never sideways
  scrolling.
  - Reason: a narrow window gives up the least used parts first, so the main
    table stays readable.
  - Check: geometry (screenshots at 1240, 1000 and 900 wide: inspector, columns
    and sidebar disappear in that order and the content has no horizontal
    scroll bar; default and minimum sizes equal the numbers above).
- **X11** Density: body text is 13 pt (`.body`), table rows use the system
  medium row height of 28 pt (density N7), and rows of grouped forms are at
  most 28 pt. Click areas are not enlarged for touch.
  - Reason: a Mac is used with a pointer and shows more per screen than touch;
    larger click areas make a table look like an iPad.
  - Check: geometry (table row height 28 pt, form row height at most 28 pt,
    body text 13 pt).
- **X12** Menus and shortcuts: every toolbar action has a command and a
  shortcut in the menu bar (`keyboard.md` K17 and K3), and the top-level
  sidebar items switch with `⌘1` … `⌘9` (`keyboard.md` section 3).
  - Reason: the menu bar is the Mac's shortcut list; an action in the toolbar
    but not in a menu is out of reach of the keyboard.
  - Check: static (each `.toolbar` action has a command of the same name in
    `.commands {}`); review (`⌘1` … `⌘9` switch the top-level items).
