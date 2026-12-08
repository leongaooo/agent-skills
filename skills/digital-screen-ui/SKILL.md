---
name: digital-screen-ui
description: Design and improve digital big-screen dashboards, command-center screens, data walls, operations war rooms, exhibition data screens, KPI cockpits, and Vue/ECharts-style data visualization pages where visual presentation is the product surface. Use for 数字大屏, 数据大屏, 可视化大屏, 指挥中心, 驾驶舱, 作战室, 态势屏, 展厅数据屏, ECharts 大屏, 1920x1080/2K/4K 大屏适配, and tasks asking who handles beautiful titles, screen layout partitioning, color systems, decorative frames, data hierarchy, chart palettes, glowing tech style, or restrained big-screen motion. Do not use for ordinary admin CRUD dashboards, public marketing landing pages, touch operation terminals, phone apps, or tiny text/color edits.
---

# Digital Screen UI

Design digital big-screen pages where the screen is read at a glance, often from a distance, and the interface must feel impressive without becoming noisy. The skill owns visual expression and information architecture for data display; framework implementation belongs to Vue, React, ECharts, or project-specific skills after the visual system is clear.

## First Action

1. Identify the physical display context: resolution, aspect ratio, viewing distance, ambient light, operating duration, and whether the screen is passive display or occasionally interactive.
2. Identify the decision job: monitoring, command, exhibition, reporting, warning, comparison, or narrative presentation.
3. Inspect existing brand colors, chart themes, layout conventions, and data contracts when working inside a repo.
4. Check the project’s accepted patterns and verify representative viewports, states and interactions.
5. Add `web-motion` only when motion language, animated atmosphere, data refresh transitions, or attention choreography is a first-class deliverable.

## Scope

Use this skill to decide:

- Big-screen title systems: main title, subtitle, timestamp, region labels, section titles, metric labels, and unit treatment.
- Layout partitioning: central map/scene, top KPI belt, left/right analysis rails, bottom trends, alert strips, and secondary panels.
- Visual hierarchy: primary decision zone, supporting metrics, trend evidence, warnings, and low-priority context.
- Color and chart palettes: background, neutral layers, accent, warning, success, risk, category, sequential, and diverging colors.
- Decorative language: frames, corner marks, separators, luminous strokes, grid textures, scan lines, map halos, data flow lines, and panel depth.
- Big-screen motion: number tickers, map pulses, alert emergence, rolling rankings, flow animation, refresh feedback, and reduced-motion variants.
- Screen adaptation: 1920x1080 baseline, 2K/4K scaling, 16:9 safe zones, browser zoom, full-screen mode, and text overflow.

Avoid using this skill for:

- Ordinary internal admin dashboards where users filter, edit, approve, and operate dense tables. Use `admin-management-ui`.
- Public product websites or marketing pages with conversion goals. Use `landing-page-ui`.
- Touch-first terminals, kiosk operation panels, production screens, or device controls. Use `touch-app-ui`.
- Generic visual polish without a big-screen data display context. Use `impeccable`.
- Pure ECharts API, Vue lifecycle, build, or data-fetching problems. Use framework/library skills after project evidence.
- Tiny copy, color, or CSS timing edits that should stay no-skill.

## Design Model

### 1. Screen Job

Classify the screen before drawing the layout:

| Job | Primary Question | Layout Bias |
|---|---|---|
| Monitoring | Is the system healthy right now? | KPI belt, alerts, trends, current state |
| Command | Where should attention or action go? | Central map/scene, event queue, priority warnings |
| Exhibition | What should visitors understand and remember? | Strong title, central visual, sparse metrics, polished atmosphere |
| Reporting | What changed over the period? | Comparison, trend, ranking, summary panels |
| Operations war room | What is happening, where, and who owns it? | Map + event stream + resource/status panels |

### 2. Layout Partitioning

Use a 16:9 stage as the starting point. Favor stable zones over free-floating decorations.

- Top: title, global filters, time, location, and headline KPIs.
- Center: the main story, usually map, topology, flow, 3D scene, or dominant composite chart.
- Left rail: causes, categories, resource inventory, or upstream context.
- Right rail: consequences, alerts, rankings, downstream context, or action priorities.
- Bottom: trends, timelines, distribution, and comparison evidence.

Keep one dominant center. If every panel is equally bright, the screen has no reading order.

### 3. Title System

Big-screen titles must signal authority without eating the data area.

- Main title: literal business subject, not vague slogans.
- Subtitle: scope, region, period, or data source when useful.
- Time/status: visible but secondary; avoid making the clock compete with the title.
- Section titles: short noun phrases that explain the panel's decision job.
- Units: place units near values or axes; do not hide units only in legends.

Recommended title treatments:

- Solid high-contrast type with a restrained outer glow.
- Thin luminous underline, bracket, or corner construction when it supports the grid.
- Slightly condensed sans for display titles only; keep labels and data in a readable UI sans.

Avoid:

- Gradient text, illegible glow, decorative English filler, title bars taller than the information they label, or all panel titles using the same oversized treatment.

### 4. Color Strategy

Pick a strategy before picking colors.

| Strategy | Use When | Notes |
|---|---|---|
| Command dark | 24/7 monitoring, low-light command rooms | Dark background, high contrast, strict semantic colors |
| Exhibition vivid | Visitor-facing showroom or demo screen | More saturated accent, fewer metrics, stronger central visual |
| Brand anchored | Company/product identity must be visible | Brand color anchors title and accents; charts still need readable palettes |
| Operational neutral | Screen sits beside ordinary admin tools | Quieter dark/neutral surfaces, less glow, clearer labels |

Color rules:

- Use one background family, one neutral layer family, one primary accent, and clear semantic colors.
- Keep warning/risk colors reserved for actual risk; do not use red/orange as decoration.
- Give chart categories enough separation; avoid five near-identical cyan/blue series.
- Use opacity, line weight, and luminance hierarchy before adding more hues.
- Check contrast from the expected viewing distance, not only from a laptop preview.

### 5. Decoration Language

Decoration should reveal structure, not cover uncertainty.

Useful decoration:

- Panel frames that clarify grouping.
- Corner marks that emphasize screen zones.
- Fine grid or map mesh when it supports geospatial or technical context.
- Flow lines that correspond to real movement, supply, risk, or dependency.
- Soft halo behind the central visual to separate it from side rails.

Decoration needs a named job:

- Grouping: show what belongs together.
- Focus: guide attention to the central story.
- Status: signal normal, warning, critical, or offline.
- Atmosphere: make a passive display feel alive without blocking reading.

Avoid:

- Random decorative particles, dense fake circuitry, repeated neon borders on every card, heavy glass panels, duplicated corner ornaments, and decorations that look like controls.

### 6. Chart Visual Language

Charts on a big screen must read faster than desktop analytics charts.

- Prefer fewer series with stronger hierarchy.
- Use direct labels when legends would force eye travel.
- Keep axis labels short and high contrast.
- Use tabular numbers for metrics and rankings.
- Make alert thresholds visible only when they affect interpretation.
- For maps, separate base geography, active region, flow, point, and alert layers.
- For rankings, keep row height stable and show value, delta, and state in predictable positions.

If a chart needs a tooltip to be understood, the big-screen version is incomplete.

### 7. Motion

Motion should help the room notice change.

Good motion jobs:

- Data refresh: number changes, trend update, new event.
- Attention: new alert, critical region, anomaly crossing threshold.
- Continuity: map flow, logistics movement, process state.
- Atmosphere: subtle background activity on passive exhibition screens.

Motion limits:

- Frequent UI feedback: 150-250ms.
- Data updates: 300-800ms depending on magnitude.
- Ambient loops: slow, low contrast, and never in the main reading path.
- Rolling rankings: pause or slow enough to read; do not animate every row at once.
- Respect `prefers-reduced-motion`; keep the state visible without large movement.

## Output Contract

For planning or critique, use this structure:

```markdown
Digital screen plan:
- Display context:
- Screen job:
- Primary story:
- Layout partition:
- Title system:
- Color strategy:
- Decoration language:
- Chart language:
- Motion rules:
- Adaptation checks:
- Verification:
```

For implementation handoff, add:

```markdown
Implementation handoff:
- Framework owner:
- Chart owner:
- Components:
- Tokens:
- Data states:
- Resolution test matrix:
```

## Verification

Before calling a big-screen design ready, check:

- The first 5 seconds reveal the main story and current status.
- The central visual has one clear focal point.
- Titles, units, legends, labels, and values are readable at expected viewing distance.
- 1920x1080, 2560x1440, and 3840x2160 layouts keep stable proportions.
- Full-screen mode, browser zoom, and viewport scaling do not crop critical content.
- Chart colors remain distinguishable and semantic colors are not decorative.
- Loading, empty, stale-data, disconnected, and error states exist.
- Motion does not obscure labels, delay comprehension, or create constant distraction.
- Reduced-motion mode still communicates data changes.

## Skill Pairing

- Pair with `vue-best-practices`, `vue3`, `vite`, `pinia`, or `vueuse-functions` only after project evidence shows Vue implementation work.
- Pair with ECharts documentation or chart-specific skills when chart APIs, renderer choices, map data, or performance details matter.
- Pair with `web-motion` for motion vocabulary or choreography.
- Pair with `ui-design-system` when the output must become reusable tokens/components.
- Pair with `a11y-audit` when the big screen includes interactive controls or compliance requirements.
