---
name: admin-management-ui
description: Design and improve admin management interfaces, internal operations systems, dashboards, CRUD pages, tables, forms, filters, permissioned actions, approvals, finance/procurement/reimbursement flows, dense data views, and workflow status screens. Use for后台管理,管理后台,admin,后台系统,表格操作,审批流,报销,采购,BOM,权限,数据看板, and operational UI design. Do not use for public landing pages, phone-first apps, touch terminals, or tiny text/style edits.
---

# Admin Management UI

Design admin and operations interfaces for repeated work, data clarity, and low error rate. The goal is not visual spectacle; it is fast comprehension, safe action, and durable consistency.

## First Action

1. Identify the operator, task frequency, risk level, and primary object.
2. Inspect existing product conventions before proposing new patterns.
3. Check the project’s accepted patterns and verify representative viewports, states and interactions.
4. Reuse relevant lessons documented in the current project when available.

## Design Principles

- Prioritize scanning, comparison, filtering, and repeated action.
- Keep navigation, filter, table, detail, and action regions predictable.
- Make status semantics explicit: current state, allowed next actions, blocked reason, and owner.
- Separate primary workflow actions from secondary row utilities.
- Use destructive actions sparingly and require clear reason/confirmation when domain risk is high.
- Avoid marketing composition, oversized hero sections, decorative card grids, and vague "premium" styling.

## Common Patterns

### List And Table Pages

- Put search/filter controls above the table with stable density.
- Keep table actions small, themed, and grouped by priority.
- Show batch actions only when selection exists or the workflow expects batch operation.
- Keep columns aligned with the user's comparison job; do not expose backend fields just because they exist.
- Provide loading, empty, error, no-permission, and filtered-empty states.

### Detail And Review Flows

- Lead with decision-relevant summary, then evidence/details.
- Make timeline/status flow read as a sequence, not tabs.
- Show reject/close/payment reasons where the user needs accountability.
- Keep attachments, receipts, files, and audit records in predictable preview surfaces.

### Forms

- Group by business concept, not database table order.
- Make required fields and validation recovery obvious.
- Preserve drafts when losing work would be costly.
- Prefer inline validation for recoverable input issues.

## Output Contract

For design planning:

```markdown
Admin UI plan:
- Operator:
- Primary job:
- Information architecture:
- Layout:
- Components:
- States:
- Risk controls:
- Verification:
```

For implementation, inspect the repo and follow existing components, tokens, and framework conventions.

## Verification

- Dense table still scans at the expected viewport.
- Primary action is obvious; dangerous action is protected.
- Empty/loading/error/permission states exist.
- Keyboard focus and visible labels are preserved.
- Responsive behavior does not hide critical actions.

## Learning

Capture a reusable lesson in the project’s existing documentation when requested and supported by verification.

## Proactive quality contract

For substantive UI work, follow project quality rules and reuse accepted patterns. Verify representative supported sizes and states when the scope calls for rendered acceptance. Report which states were checked and which still need review.

Read `references/page-patterns.md` for list/form/detail structure, candidate-baseline registration and representative verification. Project business rules and approved visual conventions override generic defaults.
