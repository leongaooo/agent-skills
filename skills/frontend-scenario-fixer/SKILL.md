---
name: frontend-scenario-fixer
description: Frontend repair workflow for concrete existing-codebase UI, layout, styling, interaction, responsive, accessibility, component-structure, or component-library problems where a visual complaint needs diagnosis across structure, CSS, state, and library APIs. Use for prompts like "fix this UI", "layout looks wrong", "mobile display is broken", or "don't just tweak CSS". Do not use for tiny CSS edits, greenfield design, pure runtime bugs, or simple code explanations; preserve the no-skill fast path when ordinary inspection and a minimal edit are enough.
---

# Frontend Scenario Fixer

Use this skill to repair concrete frontend scenes where the user describes a visual, interaction, layout, responsiveness, structure, style, or UI-state problem in natural language. The goal is not to make speculative design improvements; the goal is to translate the complaint into verifiable UI targets, locate the real implementation surface, classify the root cause, make the smallest correct change, and verify the result.

## Operating Model

Think like a frontend repair engineer, not a CSS-only stylist. Many UI complaints look visual but are caused by component structure, state logic, component-library API usage, over-rendered actions, conditional rendering, or responsive constraints. Preserve business behavior unless the user explicitly asks to change it.

Default to making code changes when the user asks for a fix. Ask one short question only when the target result cannot be safely inferred from the prompt, code, or existing UI patterns.

## Skill Pairing

Load the smallest useful combination:

- Vue task: use `vue-best-practices`, then `vue3` or `vue2` after version evidence.
- Vue Router state/route-driven UI: add the versioned router skill only if route behavior is part of the issue.
- Element Plus, Vant, Bootstrap Vue, Layui, Nuxt UI, shadcn/ui, Tailwind, or another UI library: use the relevant UI/library skill after confirming the project uses it.
- Broken behavior, regression, flaky state, or unclear runtime symptom: add `diagnose`.
- Accessibility-sensitive icon buttons, tooltips, forms, keyboard behavior, labels, or focus flow: add `a11y-audit`.
- Product hierarchy or interaction-pattern problem where no code bug is reported: use the matching surface skill (for example `admin-management-ui`) or `impeccable`; use `ui-styling` only for implementation within an established direction.

Avoid loading many skills at once. Inspect project evidence before choosing framework/library-specific skills.

## Repair Workflow

### 1. Extract Goal

Convert the user's complaint into observable target results before editing.

Clarify these targets when relevant:

- Elements to keep, remove, merge, collapse, or convert to icons.
- Alignment, grouping, wrapping, density, width, height, overflow, and spacing goals.
- Desktop and mobile differences.
- State changes such as active, expanded, collapsed, loading, disabled, selected, hovered, or errored.
- Tooltip, label, aria-label, title, keyboard, and focus requirements.
- Behaviors and business functions that must remain unchanged.

If the prompt says "looks wrong" or "layout is unreasonable", infer from nearby code and existing patterns. Do not invent a redesign when a smaller repair satisfies the stated target.

### 2. Locate Surface

Find the actual implementation before proposing concrete edits.

Inspect likely surfaces:

- Page entry, route, layout, and parent component.
- Child components and reusable controls.
- Template, JSX, HTML, render functions, slots, and conditional rendering.
- CSS module, scoped style, SCSS, global CSS, Tailwind classes, theme tokens, and style overrides.
- State variables, derived state, computed values, watchers/effects, event handlers, and async loading paths.
- Component-library APIs such as Button, Tooltip, Icon, Dropdown, Popover, Form, Table, Tree, Menu, Tabs, and layout primitives.

Do not cite exact file paths until you have inspected them.

### 3. Classify Root Cause

Name the primary cause before editing. More than one may apply.

- `CSS-only fix`: flex/grid, spacing, overflow, size, wrapping, z-index, position, or style override issue.
- `Structure fix`: DOM/component hierarchy, slot placement, grouping, or wrapper structure does not match the target layout.
- `State fix`: active/expanded/collapsed/loading/disabled/selected/error display logic is wrong or duplicated.
- `Component API fix`: library props, variants, slots, size, icons, tooltip/dropdown/popover patterns, or controlled/uncontrolled APIs are misused.
- `Design hierarchy fix`: too many visible actions, weak grouping, unclear priority, noisy information density, or duplicated controls.
- `Responsive fix`: desktop and mobile need different layout, wrapping, density, or overflow behavior.
- `A11y fix`: icon-only controls, tooltip-only information, forms, keyboard controls, focus order, or semantic labels are incomplete.

This classification prevents random style tweaks and helps choose the smallest correct repair.

### 4. Plan Minimal Fix

Prefer the least invasive repair that satisfies the extracted goal.

- Change CSS/classes when structure and behavior are already right.
- Adjust markup/component grouping when CSS cannot express the target cleanly.
- Modify state only when the UI target depends on state correctness.
- Use existing components, icons, tokens, and project naming conventions.
- Reuse existing refresh, create, expand, collapse, submit, save, or navigation handlers unless behavior must change.
- Do not introduce a new UI library for a localized repair.
- Do not rewrite a component, store, table, tree, form, or data model just to fix layout.

State what behavior must stay intact before making a risky edit.

### 5. Apply Fix

Make focused changes across the actual root-cause surfaces:

- Template/JSX/HTML for structure and conditional rendering.
- CSS/SCSS/module/scoped styles/Tailwind classes for layout and visual repair.
- JS/TS state logic for toggles, derived display state, event handlers, and disabled/loading/active behavior.
- Component-library props, slots, variants, icons, sizes, tooltip wrappers, popovers, dropdowns, and form/table/tree APIs.
- A11y semantics such as `aria-label`, `aria-expanded`, button text alternatives, focusable controls, and keyboard-preserving interactions.

Keep edits local. Preserve existing style conventions even if you would choose different ones in a new project.

For skeleton flicker, query feedback, or content disappearing during refresh, apply the async feedback contract below. Fix the request/rendering lifecycle before adjusting animation or color.

### 6. Verify Result

Verification should prove the user-visible target, not just that files changed.

Use what the repo supports:

- Type check, lint, unit tests, component tests, build, or targeted test command.
- Visual/manual verification notes when automated UI checks are unavailable.
- Desktop and mobile checks when the issue affects responsive behavior.
- State checks for expanded/collapsed, loading, disabled, selected, active, hover/focus, or error states.
- Accessibility checks for icon buttons, tooltips, keyboard flow, labels, focus, and aria state.

If a verification step cannot be run, say exactly what was not verified and why.

### 7. Explain Outcome

Report the result in a concise repair summary:

```markdown
Target result: ...
Root cause: CSS-only fix | Structure fix | State fix | Component API fix | Design hierarchy fix | Responsive fix | A11y fix
Changed: ...
Verification: ...
Risks or not verified: ...
```

For small fixes, compress this into a short paragraph, but still include cause and verification.

## Async Query and Refresh Feedback

Separate the actual request state (`pending`) from delayed visual feedback. A fast request should deliver its result immediately; showing a spinner is not a reason to slow the request or hold back completed data. The following defaults are adjustable after checking the product's latency and existing conventions; **200ms is a default threshold, not a universal rule**.

### Content and Feedback

- **First load without a usable snapshot:** reserve a stable content container from the first render. Start the request immediately; show a skeleton only if it remains pending after about 200ms. A faster response renders real content directly. Do not replace the reserved shell with a collapsing blank region while the delay runs.
- **Query or refresh with existing content:** keep the existing content and table DOM mounted. Do not toggle a whole-page skeleton, change component keys, or rebuild a table solely to indicate loading. Preserve scroll, expansion, selection, and draft state according to the existing business rules; stable row keys remain required when changing table rendering.
- Lock duplicate submissions immediately using actual `pending`, even before the spinner appears. After the threshold, prefer a lightweight indicator in the initiating button; use a local content indicator only when needed by the established interaction. Preserve button dimensions and accessible names; avoid a dark page mask or blocking overlay for ordinary refresh.
- Expose `aria-busy` from actual pending state where applicable, and respect reduced-motion preferences. Delaying a spinner must not delay the action lock or accessible busy state.
- Apply a successful result as soon as it arrives, including an empty result, and clear feedback immediately. Do not enforce a minimum skeleton/spinner duration by delaying data or blocking interaction. A response just past the threshold can briefly show the lightweight indicator; preserving the content DOM addresses the disruptive page flash.
- Old visible data remains the previous snapshot until success. Check data-changing actions against the request, identity, permission, and version contract so retained content cannot silently submit an operation against a different task or invalid authority.

### Request Ownership and Recovery

- Trace the whole user operation, including sequential summary/detail requests, nested component callbacks, refreshes after mutations, and cached-tab activation. Return and await the real completion promise; keep the immediate lock and delayed feedback owned by that full chain rather than ending them after its first request.
- Keep content, committed filters, request generation, and timers scoped to the stable business identity. Do not use an editable value or revision-only key as a loading mechanism. If a revision genuinely changes component identity, preserve the required reset while planning the visible transition; do not remove a business-required key without checking its contract.
- Preserve existing request deduplication and latest-response-wins behavior. An old response or `finally` must not overwrite newer data or clear a newer operation's lock/feedback. Cancel or invalidate stale work on identity change, deactivation, and unmount as appropriate.
- Clear stale feedback timers on completion, cancellation, replacement, KeepAlive deactivation, and unmount. A continuous pending cycle for the same business identity may deliberately transfer its elapsed delay to its current owner; do not restart the delay between stages of one operation. A late timer must not display loading on another task or inactive tab; activation must use the current request generation.
- On ordinary network/refresh failure, keep the usable previous snapshot and restore the retry action using the project's existing toast/message responsibility. Initial failure ends the placeholder and exposes the established retry/empty state. Identity/source mismatch, deleted resources, or revoked permissions may invalidate the old snapshot: clear or restrict it according to the authoritative contract instead of applying a blanket "keep old content" rule. Avoid duplicate error notifications across interceptors and pages.
- Reuse an existing request/feedback helper when its contract fits. If several callers need a shared helper, keep it small and limited to pending/feedback timing and cleanup; leave business data, permissions, caching, errors, and transport in their existing owners.

### Verification

Use controlled responses or fake timers where supported. Verify first load and refresh separately, including a fast response, a slow response, and responses just below/above the configured threshold. Check that completed data appears without an artificial minimum wait, content DOM remains mounted during refresh, and duplicate actions are blocked immediately.

Also cover successful empty results, ordinary failure and retry, invalid identity/source/permission, a multi-stage summary-to-detail query, overlapping requests, revision changes, and deactivation/unmount before the timer fires. Verify relevant scroll/expanded/selected state and stable keys. Record whether evidence comes from unit/component checks, an authenticated UI, or code review; do not call a written regression specification or a structural text check a browser or live-agent test.

## Example: Compact Tree Toolbar

User prompt:

```text
fix: The menu tree header wastes space. Refresh and add should become icon buttons with tooltips. Expand all and collapse all should become one toggle icon button. The three buttons should sit horizontally at the top right.
```

Interpretation:

- This is not just CSS. Inspect the tree header structure, button components, tooltip components, expand/collapse state, icon-button semantics, and layout container.
- Target result: refresh icon button, add icon button, one expand/collapse toggle button, all with tooltip and accessible labels, right-aligned in a compact horizontal group.
- Preserve refresh, add, expand, and collapse business behavior.
- Likely root causes: `Design hierarchy fix`, `Structure fix`, `State fix`, `Component API fix`, `CSS-only fix`, and `A11y fix`.
- Minimal strategy: reuse existing handlers, derive or reuse an `allExpanded` state, use existing Tooltip/Icon/Button APIs, group actions with flex and auto-left margin or equivalent, and avoid rewriting tree data or menu rendering.

## Avoid

- Do not only say "adjust CSS" without checking structure and behavior.
- Do not change business data structures for a layout repair.
- Do not rewrite whole components without evidence that local changes cannot work.
- Do not remove functionality the user did not ask to remove.
- Do not convert text buttons to icon-only buttons without tooltip and accessible name.
- Do not ignore mobile layout when the surface is responsive.
- Do not fight existing project conventions or component-library patterns.
- Do not load unrelated skills just because the task is frontend.

## Proactive quality contract

For substantive UI work, follow project quality rules and reuse accepted patterns. Verify representative supported sizes and states when the scope calls for rendered acceptance. Report which states were checked and which still need review.
