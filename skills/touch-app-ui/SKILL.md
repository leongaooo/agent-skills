---
name: touch-app-ui
description: Design and improve touch-first apps for tablets, kiosks, production terminals, industrial/device panels, exhibition screens, floor workstations, POS-like systems, and large touch displays. Use for触摸app,触摸屏,Pad端,工控屏,设备屏,展厅屏,产线操作屏,大屏触控,弱输入,大按钮,抗误触, and operator-facing touch workflows. Do not use for ordinary phone apps, public landing pages, dense desktop admin pages, or trivial edits.
---

# Touch App UI

Design touch-first interfaces for physical environments: production floors, kiosks, tablets, device panels, exhibitions, and other screens where users may stand, move, wear gloves, or have limited input precision.

## First Action

1. Identify screen size, mounting distance, lighting, input method, operator expertise, and failure risk.
2. Inspect existing workflow, device constraints, and component conventions.
3. Check the project’s accepted patterns and verify representative viewports, states and interactions.
4. Reuse relevant lessons documented in the current project when available.

## Principles

- Make the next action obvious from a distance.
- Use large targets, clear spacing, and strong state feedback.
- Reduce typing; prefer scan, select, stepper, segmented controls, presets, barcode/QR, or guided choices.
- Separate normal operation from maintenance/debug controls.
- Design for low experience and interruption: each step should explain status, required action, and recovery.
- Avoid dense desktop tables unless the screen size and task truly support them.

## Touch-Specific Rules

- Primary controls need generous hit areas and spacing.
- Critical actions need deliberate confirmation, hold-to-confirm, role gate, or physical workflow safeguard.
- Status colors need text/icon labels; color alone is insufficient.
- Use persistent progress and current-step context for multi-step operations.
- Avoid hover-only affordances.
- Ensure large text hierarchy for standing distance and varied lighting.

## 顶部状态栏

设计工控屏、横屏 Pad 或触摸终端的设备状态栏时，查阅 [顶部状态栏样板](references/top-status-bar.md)，按当前设备的状态来源、可读性和告警优先级实现。

设计设备报警列表或弹窗时，查阅 [设备报警弹窗样板](references/device-alarm-dialog.md)，核实报警等级、触摸尺寸和清空、静音、关闭的实际作用。

## Output Contract

```markdown
Touch app plan:
- Physical context:
- Operator:
- Primary workflow:
- Screen layout:
- Control model:
- Status and feedback:
- Error recovery:
- Verification:
```

## Verification

- Check touch target size and spacing.
- Check readability at expected distance.
- Check accidental activation risk.
- Check no-hover operation.
- Check low-experience operator path.
- Check recovery from error, pause, interruption, and device communication delay.

## Learning

Capture production, kiosk, tablet, or device-panel lessons through the shared experience loop.
