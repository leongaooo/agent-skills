---
name: mobile-app-ui
description: Design and improve phone-first mobile app interfaces, H5 mobile screens, app onboarding, bottom navigation, mobile lists, detail pages, forms, gestures, keyboard behavior, safe areas, empty/loading/error states, and one-handed task flows. Use for移动app,手机端,H5移动端,移动应用,底部导航,手势,小屏表单,列表详情, and app-like mobile UX. Do not use for desktop admin pages, public landing pages, touch terminals, or trivial text edits.
---

# Mobile App UI

Design mobile app screens around small viewports, touch input, short attention windows, and frequent interruption. The goal is a clear task path with strong state feedback.

## First Action

1. Identify target device class, primary task, navigation model, and input burden.
2. Inspect existing platform conventions, component library, and safe-area handling.
3. Check the project’s accepted patterns and verify representative viewports, states and interactions.
4. Reuse relevant lessons documented in the current project when available.

## Principles

- Design for thumb reach and one-handed use when possible.
- Keep each screen centered on one main job.
- Prefer progressive disclosure over dense desktop-style panels.
- Use clear navigation: bottom tabs for peer destinations, stack navigation for drill-down, sheets for focused secondary tasks.
- Keep forms short; split or defer fields when the input burden is high.
- Treat keyboard overlap, safe areas, offline/slow-network, and permission states as first-class.

## Interaction Rules

- Touch targets should be comfortably tappable; avoid crowded icon-only controls without labels where meaning is not obvious.
- Swipes and gestures need visible fallback actions.
- Destructive actions need undo, confirmation, or clear recovery depending on risk.
- Loading should preserve context; avoid blank screens when refreshing lists.
- Empty states should tell the user what to do next, not just that nothing exists.

## Output Contract

```markdown
Mobile app plan:
- User/task:
- Navigation model:
- Screen structure:
- Primary interaction:
- Input strategy:
- States:
- Responsive/safe-area behavior:
- Verification:
```

## Verification

- Check 360, 390, and 414 width behavior.
- Check keyboard-open layout for forms.
- Check tap targets and focus/active feedback.
- Check loading, empty, error, offline, and permission states.
- Check long text, localization, and safe-area bottom controls.

## Learning

Capture reusable mobile constraints and fixes through the shared experience loop.
