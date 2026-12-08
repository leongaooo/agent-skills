# Motion Experience Design For Landing Pages

Use this reference when a landing page needs motion judgment, even if the user does not explicitly say "animation". Landing-page motion is part of persuasion, comprehension, and brand feel; it should not be treated as decoration layered on top of a finished static page.

## Field

This belongs to Web Motion Experience Design, also described as Motion UX, Interface Animation, Scroll Experience Design, or Kinetic Interface Design.

Useful source families:

- Material Design motion: motion should be informative, focused, and expressive.
- Apple Human Interface Guidelines motion: motion should clarify and enhance, not exhaust users through constant effect.
- Nielsen Norman Group animation guidance: animation needs a clear purpose, trigger, frequency, and comprehension value.
- Val Head and Rachel Nabors interface animation writing: animation belongs in the design system and brand language, not only in implementation polish.
- MDN, Chrome, and WCAG guidance: scroll-driven animation, reduced motion, and interaction-triggered motion must remain accessible and performant.

## Context Signals

Consider motion experience even when the user does not name animation if the prompt mentions any of these:

- Feeling words: high-end, premium, lively, energetic, breathing, fluid, smooth, elegant, playful, immersive, cinematic, modern, not static, less template-like.
- Landing-page jobs: first-screen impact, product storytelling, scroll narrative, section rhythm, conversion focus, brand atmosphere, hero experience, CTA attention.
- Interaction words: hover, press, reveal, transition, parallax, floating, magnetic, follow, sticky, pinned, scroll, section alignment, micro-interaction.
- User reaction goals: feel professional, feel alive, make users want to continue, guide the eye, reduce dullness, improve perceived quality.
- Reference-site language: like Stripe, Linear, Apple, Framer, Vercel, Arc, Webflow showcase, Awwwards, product launch page, interactive story.

Do not escalate to motion work for a tiny copy edit, a simple color change, or an admin/productivity page where motion would slow repeated work.

## Motion Experience Brief

For non-trivial landing-page motion tasks, include this brief in the output or implementation plan:

```markdown
Motion experience:
- Page emotional curve:
- Motion jobs:
- Section beat map:
- Choreography:
- Ambient layer:
- Interaction feedback:
- Scroll model:
- Reduced-motion fallback:
- Performance constraints:
- Verification:
```

## Vocabulary Mapping

| User language | Motion design meaning | Landing-page use |
|---|---|---|
| 活力 / lively | energy, responsiveness, expressive feedback | Snappy micro-interactions, rhythmic reveals, occasional elastic details when brand-appropriate |
| 呼吸感 / breathing | ambient motion, pacing, spatial rhythm | Slow low-amplitude loops, stillness between beats, generous timing around dense claims |
| 配合 / coordination | choreography, sequencing, orchestration | Parent-child timing, meaningful stagger, hero/product/proof elements entering by priority |
| 收敛 / convergence | settling, closure, attention landing | Motion ends by focusing the CTA, headline, proof point, or next scroll target |
| 高级感 / premium | restraint, precision, material feel | Fewer effects, sharper easing, stable final states, subtle depth and continuity |
| 主流设计水平 | design-system motion, accessibility, performance | Motion tokens, reduced-motion alternatives, verified scroll behavior and no jank |

## Principles

1. Give every motion a job: feedback, orientation, continuity, perceived performance, atmosphere, or attention focus. Remove motion with no job.
2. Design the emotional curve before choosing effects. A landing page usually moves from hook, to understanding, to trust, to action.
3. Treat scroll as pacing, not forced paging. Prefer natural scrolling and meaningful section beats.
4. Choreography matters more than isolated effects. Decide what moves first, what follows, what stays still, and where attention lands.
5. Create breathing room through contrast between motion and stillness. Continuous animation everywhere feels cheap and tiring.
6. Use energy through responsiveness. Hover, press, reveal, and state feedback can feel alive without turning the whole page into spectacle.
7. Make motion converge. The final frame should clarify what the user should read, understand, or click.
8. Match brand and domain. B2B, industrial, finance, and developer products usually need restrained precision; consumer and campaign pages can carry more expressive motion.
9. Preserve control. Avoid wheel hijacking, forced long transitions, motion that delays reading, or scroll behavior that fights the user.
10. Build reduced-motion and performance constraints into the concept from the start, not as a cleanup pass.

## Motion Jobs By Landing Section

| Section | Good motion jobs | Avoid |
|---|---|---|
| Hero | Establish identity, reveal product, focus primary CTA | Long intro that blocks content, decorative particle overload |
| Problem/value | Stage information in reading order | Animating every paragraph or metric |
| Product demo | Preserve continuity between states, explain cause and effect | Fake interactions that hide real product behavior |
| Feature grid | Use small reveals to organize scan order | Cascades so long they slow scanning |
| Proof/trust | Give metrics and logos stable authority | Bouncy or playful motion that weakens credibility |
| Workflow/story | Use scroll beats to clarify sequence | Full-screen snap when content height varies |
| Pricing/contact | Reduce friction and focus action | Distracting background loops near forms or CTAs |

## Pattern Choices

- Entry reveal: use for first exposure of a meaningful section; keep distance short and final state stable.
- Stagger: use only when order communicates hierarchy or relationship; do not stagger every card by default.
- Parallax: use for depth and atmosphere; keep amplitude small and never make text hard to read.
- Sticky/pinned scene: use for one strong explanatory moment; provide mobile simplification and reduced-motion fallback.
- Ambient loop: use for brand atmosphere; slow, subtle, low contrast, and pausable when distracting.
- Micro-interaction: use for hover/press/focus/selection; fast, reversible, and interruptible.
- Shared continuity: use for product states, screenshots, diagrams, tabs, accordions, and before/after comparisons.

## Reduced-Motion Strategy

Reduced motion should preserve comprehension:

- Replace large translate, parallax, zoom, rotation, and pinned choreography with fade, instant state change, highlight, or static sequence.
- Keep important content visible even if animation scripts fail.
- Disable smooth scroll and automatic end-of-scroll alignment when reduced motion is requested.
- Do not use animation as the only signal for state, hierarchy, progress, or success.

## Verification

Check:

- First frame, mid-motion, and final frame.
- Fast scroll, slow scroll, reverse scroll, hash entry, and nav clicks.
- Desktop and mobile viewport readability.
- `prefers-reduced-motion: reduce`.
- Keyboard focus and CTA reachability.
- Text overlap, horizontal overflow, sticky header coverage, and layout shift.
- Whether repeated viewing still feels helpful instead of noisy.
