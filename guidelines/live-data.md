# Live data: activity and request pages

Rules for pages that show traffic as it happens: the **activity** page (a
dashboard of cards) and the **request** page (a compact list of connections
with an inspector). They apply to every client that has these pages and to
admin panels that show live traffic.

Rules are numbered (`L1`, …) like those in [`actions.md`](actions.md): a
number is never reused or renumbered. Tiers come from
[`density.md`](density.md), emphasis and scopes from `actions.md`, copy from
[`voice-and-tone.md`](voice-and-tone.md).

## 1. Information architecture

- **L1** Activity and requests are two pages. Activity answers "is the
  network healthy and where does the traffic go"; requests answers "what
  exactly happened to this connection". Desktop puts both in one sidebar
  group (zh-CN 「观察」, en "Observe"). On a phone, activity is the first tab
  and the request list is pushed from it; it is not a tab of its own.
- **L2** Activity is a comfortable page made of cards (`density.md` N3: a
  card may hold one short compact list). Requests is a compact page with
  three panes on desktop: source column, list, inspector. On a phone the
  inspector is a pushed page.
- **L3** Every value on activity links to the place that explains it: a
  card's count opens the request list filtered to that value; a rule opens
  the rule; a node opens the node.

## 2. Colour meaning

Live data uses fixed meanings so a colour reads the same on every card,
chart, chip and row. Values are tokens, never hex.

| Meaning | Token |
|---|---|
| Upload | `chart-3` |
| Download | `chart-2` |
| Through a proxy | `chart-1` |
| Direct | `success` |
| Rejected / failed | `danger` |
| Slow or changed (latency grade, node switch) | `warning` |
| Ended, idle | `label-3` |

- **L4** A meaning keeps its token everywhere in a product. A chart that
  needs more series than this table uses `chart-4`…`chart-8` in order, never
  a meaning token.
- **L5** Colour never carries a meaning alone (accessibility): a route is
  also written in its chip (代理 / 直连 / 拒绝), upload and download also
  carry ▲ / ▼, a status stripe also has a status filter and a column.

## 3. Activity page

- **L6** Context line first: network, profile, outbound mode, current node
  (group › node), exit address. Plain values, no cards, `--type-callout`
  label over `--type-headline` value.
- **L7** Throughput is one mirrored chart: upload above the axis, download
  below, same time scale, a 1 min / 10 min / 1 h segmented control. The
  current rate and the peak sit beside the chart in `--type-title-1` with a
  tabular-number unit. Events from the event log (node switch, reconnect)
  are marked on the curve at the time they happened.
- **L8** Latency is shown as a path, not as unrelated numbers: device →
  gateway → DNS → node → target, each hop coloured by latency grade, the
  slowest hop highlighted with its share of the total. A hop the platform
  cannot measure is drawn dashed with 「无法测量」; it is never omitted
  silently.
- **L9** Today's traffic is a 24-hour ribbon: one row of hour cells for
  proxied bytes, one for direct, opacity by volume. The total and the
  proxy / direct split are written under it. Today / 7 days / month is a
  segmented control.
- **L10** Active connections: the count, one stacked bar by route (proxy /
  direct / rejected) with its numbers, and the top three sources (apps on
  desktop, sites on a phone).
- **L11** Rule hits: the five rules with the most hits in the last hour,
  each with its route chip and a bar, then the share that fell through to
  the final rule. A high final share is the signal; it is not coloured as
  an error.
- **L12** Events: one line with the three latest events, newest first, a
  dot in the meaning colour, and a quiet "all events" link (E3).
- **L13** Live values update at most once per second and never animate
  the number itself; charts slide, numbers swap. With reduced motion the
  chart redraws without sliding ([`motion.md`](motion.md)).
- **L14** Cards keep their place. A user may hide or reorder cards; the
  product never reorders them by itself.

## 4. Request page

- **L15** Source column (desktop): a segmented control 按应用 / 按站点, then
  sources with a count, grouped as 本机 and 局域网设备 when the device
  shares its connection. Choosing a source adds a filter token; it does
  not replace the search.
- **L16** Filters are tokens in the search field (应用：…, 策略：…, 规则：…,
  状态：…), each removable. Free text after the tokens searches host,
  rule and node. The segmented control 全部 / 活跃 / 已结束 / 失败 sits
  beside the field.
- **L17** Columns, in this order: status stripe, time, source, host, rule,
  policy chip, bytes, duration, timeline. This order replaces `density.md`
  N8 for the request list, which is a time-ordered log; N9 (host is the one
  flexible column), N15 and N17 still apply. Time is 24-hour `HH:mm:ss` in
  tabular digits. The table never scrolls sideways: when the list pane is
  narrow (an open inspector, a small window), columns drop in this order —
  timeline, then duration, then rule — and the dropped values stay in the
  inspector. Stripe, time, host, policy and bytes are always shown. Rule
  text shows as type and value separated by a space and truncates at the
  end with the full text in a tooltip; host never truncates before rule
  does. A hostname never wraps; it truncates in the middle.
- **L18** The timeline column draws each connection as a bar between its
  start and end on the time range of the visible rows. An active connection
  reaches the right edge at full opacity; an ended one is drawn at 60%; a
  failed one in `danger`. It shows overlap and long-lived connections at a
  glance; it is not a precise axis and carries no labels.
- **L19** The status stripe is 3 pt at the row's leading edge: `success`
  active, `label-3` ended, `danger` failed or rejected.
- **L20** A footer states the selection and the totals only: 已选 S 条 ·
  共 M 条 · 合计 ▲ … ▼ …, with 共 M 条（全部 N 条） when a filter hides rows;
  no count of active connections. Recording can be paused (S scope: page);
  paused state is shown in the footer, not as a dialog.
- **L21** On a phone each row has two lines: host and duration, then the
  route chip (with node), the rule in `--label-3` and the bytes. Grouping
  is by site; a phone does not show apps it cannot identify.

## 5. Inspector

- **L22** Order: identity (host, source, process ID where known), chips
  (route, protocol, transport, status with live duration), 路由判定,
  throughput, addresses, then actions.
- **L23** 路由判定 lists the rules evaluated before the match as quiet lines
  with ✕, the matched rule in `--type-headline` with 命中, the rule set and
  position, then the policy group and the chosen node with the reason it
  was chosen (按延迟选出 · 42 ms). It explains the decision; it does not let
  the user edit it in place.
- **L24** Actions: 复制为规则 as E2; 断开连接 is E4 and goes in the ⋯ menu
  on desktop (D tier T0: the app reconnects by itself) and as the last
  button on a phone. No E1 in the inspector.
- **L25** Values the platform cannot know (process on a phone, region
  without a lookup database) are left out of the inspector, not shown as
  「未知」 or N/A.

## 6. Review checklist

- [ ] Activity and requests are separate pages in the Observe group (L1).
- [ ] Every colour comes from the table in section 2 and has a non-colour
      twin (L4, L5).
- [ ] Throughput is one mirrored chart with events marked (L7).
- [ ] Latency is drawn as a path; unmeasured hops are dashed and named (L8).
- [ ] Filters are removable tokens; sources add tokens (L15, L16).
- [ ] Columns follow L17; the timeline column follows L18.
- [ ] The inspector explains the route decision (L23) and has no E1 (L24).
- [ ] No 「未知」 / N/A placeholders (L25).
