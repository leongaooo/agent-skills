---
name: landing-page-ui
description: Design and improve landing pages, product websites, campaign pages, brand/product first screens, conversion flows, long-form product pages, scroll-driven storytelling, CTA hierarchy, motion experience, micro-interactions, and scroll behavior. Use for落地页,官网,产品站,营销页,首屏,转化,滚动行为,scroll,section rhythm,motion,parallax,reveal,CTA, public-facing Web pages, and when the user asks for feeling qualities such as活力,呼吸感,高级感,顺滑,沉浸,动感,配合,收敛,不死板, or主流设计水平 in a landing-page context, even if they do not explicitly say animation. Do not use for internal admin CRUD, phone-app task flows, touch terminals, or trivial copy/color edits.
---

# Landing Page UI

Design landing pages that persuade, explain, and convert without becoming a generic hero-template. Motion and scroll behavior are part of the reading rhythm, not decoration.

## First Action

1. Identify the offer, audience, conversion goal, trust needs, and page length.
2. Inspect existing brand, assets, sections, CSS tokens, and motion libraries.
3. Read `references/motion-experience-design.md` when the prompt asks for motion, scroll experience, interaction feel, premium/lively/breathing/fluid qualities, or any context where the page's body feel matters to conversion.
4. For long-scroll pages, review sticky navigation, anchors and reveals in the target viewport.
5. Check the project’s accepted patterns and verify representative viewports, states and interactions.
6. When using a reference, extract its layout, typography and motion choices and adapt them to the current brand.
7. Reuse relevant lessons documented in the current project when available.

## Page Strategy

- Make the first viewport identify the product, offer, or brand clearly.
- Choose a section rhythm that matches the content, not the default hero -> features -> CTA template.
- Place CTAs where intent naturally peaks; do not spam repeated buttons without decision context.
- Use proof only when real: customer logos, metrics, testimonials, and claims must come from supplied or verified content.
- Let visual identity come from structure, typography, color strategy, assets, and interaction rhythm.

## Motion And Interaction

- Motion must serve feedback, orientation, continuity, perceived performance, or atmosphere.
- Treat words like 活力, 呼吸感, 高级感, 顺滑, 沉浸, 配合, 收敛, 不死板, and 主流设计水平 as motion-experience signals in landing-page contexts, not just visual-style adjectives.
- For non-trivial motion work, produce a Motion Experience Brief covering emotional curve, motion jobs, section beat map, choreography, ambient layer, interaction feedback, scroll model, reduced-motion fallback, performance constraints, and verification.
- Use `web-motion` as a supplemental skill when motion vocabulary, choreography, scroll experience, or reduced-motion design is central.
- Prefer transform/opacity for frequent animation.
- Avoid scroll-jacking. Do not intercept wheel/touchpad events to simulate page travel.
- Ensure reduced-motion mode preserves comprehension.

## Scroll Behavior

For product long pages, use the scroll guidance below:

- Prefer natural scrolling plus optional end-of-scroll proximity alignment on desktop.
- Do not default to `100vh` full-screen paging for mixed-height content.
- Use a shared sticky-header offset token for `scroll-padding-block-start` and `scroll-margin-block-start`.
- Give main sections clear top anchors; split long sections into meaningful sub-block anchors.
- Keep mobile scrolling natural; do not force automatic snapping on narrow screens.
- Verify hash entry, nav clicks, sticky header coverage, fast wheel/touchpad scroll, small up/down scroll, reduced motion, and no horizontal overflow.

## Output Contract

```markdown
Landing page plan:
- Audience:
- Conversion goal:
- Narrative arc:
- Section rhythm:
- Visual direction:
- Motion/scroll model:
- Motion experience:
- CTAs:
- Trust/proof:
- Responsive behavior:
- Verification:
```

## Verification

- Desktop and mobile first viewport show the product/offer clearly.
- CTA and next-section hint are visible where expected.
- Sticky nav does not cover section headings.
- Motion does not hide content or cause jank.
- Reduced-motion mode works.
- No horizontal overflow or overlapping text.

## Learning

Append reusable scroll, motion, conversion, or anti-template lessons through the shared experience loop rather than editing this skill directly.
