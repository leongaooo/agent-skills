# 本地技能完整清单

2026-12-08 盘点。本清单覆盖个人能力层的 **121 项技能**，逐项列出用途、本机生命周期和公开入口。按目录计数，归档中有 2 个已列技能的旧版本快照，合并到同名条目。

| 公开情况 | 数量 | 公开入口 |
| --- | ---: | --- |
| 本仓可安装 | 16 | 技能页与 [安装说明](README.md#安装) |
| Daily Media Lab | 3 | 媒体技能的公开维护仓库 |
| 上游公开 | 35 | 已核对的第三方技能页 |
| 仅公开目录 | 67 | 技能名称、用途和本机状态 |

表中的本机状态来自登记表。`active` 为常用维护状态，`experimental` 为试用，`router` 为选型入口，`platform-specific` 为平台专用。运行时按具体任务选择技能。

第三方技能从各自项目获取并遵循相应许可证。仅公开目录的条目仍有待核对的源码来源、再分发条件或独立运行依赖。清单公开用途摘要和可公开的链接。

## 工程研发

| 技能 | 本机状态 | 公开入口 | 用途 |
| --- | --- | --- | --- |
| `code-reviewer` | `active` | [上游技能页](https://github.com/alirezarezvani/claude-skills/blob/HEAD/engineering-team/skills/code-reviewer/SKILL.md) | Review code, PRs, risk, complexity, missing tests. |
| `dependency-auditor` | `active` | [上游技能页](https://github.com/alirezarezvani/claude-skills/blob/HEAD/engineering/skills/dependency-auditor/SKILL.md) | Dependency risk, vulnerable packages, stale libraries. |
| `diagnose` | `active` | 仅公开目录 | Bugs, regressions, broken behavior, performance symptoms. |
| `handoff` | `active` | 仅公开目录 | Compact work for another agent or future session. |
| `improve-codebase-architecture` | `active` | 仅公开目录 | Find refactoring and architecture improvement opportunities. |
| `mermaid-diagrams` | `active` | 仅公开目录 | Software diagrams, flows, architecture visualization. |
| `migrate-to-shoehorn` | `active` | 仅公开目录 | Test data migration from `as` assertions to shoehorn. |
| `performance-profiler` | `active` | [上游技能页](https://github.com/alirezarezvani/claude-skills/blob/HEAD/engineering/skills/performance-profiler/SKILL.md) | Performance profiling and optimization investigations. |
| `prototype` | `active` | 仅公开目录 | Throwaway runnable or UI prototypes to validate ideas. |
| `qa` | `active` | 仅公开目录 | Conversational QA and bug intake. |
| `scaffold-exercises` | `active` | 仅公开目录 | Course exercise scaffolding. |
| `senior-architect` | `active` | 仅公开目录 | System design, scalability, ADRs, architecture choices. |
| `senior-frontend` | `active` | 仅公开目录 | React, Next.js, TypeScript, Tailwind frontend implementation. |
| `tdd` | `active` | [上游技能页](https://github.com/mattpocock/skills/blob/HEAD/skills/engineering/tdd/SKILL.md) | Test-first feature or bug work. |
| `tech-debt-tracker` | `active` | 仅公开目录 | Technical debt scans, scoring, cleanup planning. |
| `zoom-out` | `active` | 仅公开目录 | Need broader context before local changes. |

## 前端、Vue 与 Web

| 技能 | 本机状态 | 公开入口 | 用途 |
| --- | --- | --- | --- |
| `bootstrap-vue3` | `active` | 仅公开目录 | Bootstrap Vue 3 UI work. |
| `chrome-extensions` | `active` | [上游技能页](https://github.com/GoogleChrome/modern-web-guidance/blob/HEAD/skills/chrome-extensions/SKILL.md) | Chrome Extension Manifest V3 build, debug, API, and Chrome Web Store publishing guidance. |
| `emil-design-eng` | `active` | [上游技能页](https://github.com/emilkowalski/skills/blob/HEAD/skills/emil-design-eng/SKILL.md) | Primary UI animation craft and design-engineering skill for building, tuning, and implementing product UI motion, component animation feel, easing, duration, transform-origin, feedback, gestures, interruptibility, and perceived performance. |
| `frontend-scenario-fixer` | `active` | [本仓可安装](skills/frontend-scenario-fixer/SKILL.md) | Natural-language frontend UI/layout/interaction/style/component scenario fixes with diagnosis, minimal repair, and verification. |
| `gsap-core` | `active` | [上游技能页](https://github.com/greensock/gsap-skills/blob/HEAD/skills/gsap-core/SKILL.md) | GSAP core tweens, easing, stagger, defaults, responsive and reduced-motion animation. |
| `gsap-frameworks` | `active` | [上游技能页](https://github.com/greensock/gsap-skills/blob/HEAD/skills/gsap-frameworks/SKILL.md) | GSAP lifecycle, selector scoping, and cleanup in Vue, Nuxt, Svelte, SvelteKit, and non-React frameworks. |
| `gsap-performance` | `active` | [上游技能页](https://github.com/greensock/gsap-skills/blob/HEAD/skills/gsap-performance/SKILL.md) | GSAP animation performance, jank reduction, transform/opacity guidance, batching, and smooth FPS work. |
| `gsap-plugins` | `active` | [上游技能页](https://github.com/greensock/gsap-skills/blob/HEAD/skills/gsap-plugins/SKILL.md) | GSAP plugin registration and plugin-specific work such as Flip, Draggable, SplitText, SVG plugins, easing plugins, and GSDevTools. |
| `gsap-react` | `active` | [上游技能页](https://github.com/greensock/gsap-skills/blob/HEAD/skills/gsap-react/SKILL.md) | GSAP in React or Next.js with useGSAP, refs, context, SSR, and cleanup. |
| `gsap-scrolltrigger` | `active` | [上游技能页](https://github.com/greensock/gsap-skills/blob/HEAD/skills/gsap-scrolltrigger/SKILL.md) | ScrollTrigger, scroll-linked animation, scrub, pinning, parallax, and scroll animation setup. |
| `gsap-timeline` | `active` | [上游技能页](https://github.com/greensock/gsap-skills/blob/HEAD/skills/gsap-timeline/SKILL.md) | GSAP timelines, sequencing, nesting, playback controls, and position parameter work. |
| `gsap-utils` | `active` | [上游技能页](https://github.com/greensock/gsap-skills/blob/HEAD/skills/gsap-utils/SKILL.md) | gsap.utils helpers such as clamp, mapRange, normalize, interpolate, snap, toArray, wrap, and pipe. |
| `layui-vue3` | `active` | 仅公开目录 | Layui Vue 3 UI work. |
| `modern-web-guidance` | `active` | [上游技能页](https://github.com/GoogleChrome/modern-web-guidance/blob/HEAD/skills/modern-web-guidance/SKILL.md) | Modern HTML/CSS/client-side JS guidance lookup for Web platform APIs, Baseline support, forms, layout, performance, accessibility, security, and privacy. |
| `nuxt` | `active` | [上游技能页](https://github.com/antfu/skills/blob/HEAD/skills/nuxt/SKILL.md) | Nuxt app/server route/data fetching work. |
| `nuxt-ui` | `active` | 仅公开目录 | Nuxt UI components and theming. |
| `pinia` | `active` | [上游技能页](https://github.com/antfu/skills/blob/HEAD/skills/pinia/SKILL.md) | Vue state management with Pinia. |
| `review-animations` | `active` | [上游技能页](https://github.com/emilkowalski/skills/blob/HEAD/skills/review-animations/SKILL.md) | Review-only animation and motion code critique skill for diffs, PRs, snippets, CSS/JS/Framer Motion/GSAP animation implementations, and high-craft motion approval decisions. |
| `text-to-lottie` | `experimental` | [上游技能页](https://github.com/diffusionstudio/lottie/blob/HEAD/skills/text-to-lottie/SKILL.md) | Lottie/Bodymovin JSON asset authoring and verification in the Diffusion Studio Skia/Skottie CanvasKit player. |
| `vite` | `active` | [上游技能页](https://github.com/antfu/skills/blob/HEAD/skills/vite/SKILL.md) | Vite config, plugins, build, SSR. |
| `vitest` | `active` | [上游技能页](https://github.com/antfu/skills/blob/HEAD/skills/vitest/SKILL.md) | Unit tests, mocking, coverage with Vitest. |
| `vue` | `router` | [上游技能页](https://github.com/antfu/skills/blob/HEAD/skills/vue/SKILL.md) | Selector-only entry when Vue version is unknown. |
| `vue-best-practices` | `active` | 仅公开目录 | Any Vue task unless project is explicitly Vue 2 only. |
| `vue-i18n` | `experimental` | 仅公开目录 | Vue 3 app internationalization with Vue I18n, locale persistence, lazy messages, interpolation, pluralization, fallback, and TypeScript schemas. |
| `vue-router` | `router` | 仅公开目录 | Router-only selector when Vue Router version is unknown; must hand off to `vue-router-v4` or `vue-router-v3` before implementation. |
| `vue-router-best-practices` | `active` | 仅公开目录 | Supplemental skill for complex Vue Router 4 design, guard pitfalls, route lifecycle gotchas, and permission/meta models. |
| `vue-router-v3` | `active` | 仅公开目录 | Version-gated execution skill for Vue 2 / Vue Router 3 projects only. |
| `vue-router-v4` | `active` | [上游技能页](https://github.com/full-stack-skills/vue-skills/blob/HEAD/skills/vue-router-v4/SKILL.md) | Canonical execution skill for Vue 3 / Vue Router 4 implementation, guards, dynamic routes, navigation failures, and route meta. |
| `vue-testing-best-practices` | `active` | 仅公开目录 | Vue component and E2E testing. |
| `vue2` | `active` | 仅公开目录 | Vue 2 projects only. |
| `vue3` | `active` | [上游技能页](https://github.com/full-stack-skills/vue-skills/blob/HEAD/skills/vue3/SKILL.md) | Vue 3 Composition API and SFC implementation details. |
| `vueuse-functions` | `active` | 仅公开目录 | VueUse composables when the project uses VueUse. |
| `vuex-vue2` | `active` | 仅公开目录 | Vuex in Vue 2 projects only. |
| `web-motion` | `experimental` | 仅公开目录 | Web interface motion design vocabulary, animation pattern selection, and motion critique for UI/product/creative Web work. |

## Node.js 框架

| 技能 | 本机状态 | 公开入口 | 用途 |
| --- | --- | --- | --- |
| `express` | `active` | 仅公开目录 | Express HTTP servers, middleware, REST APIs. |
| `fastify` | `active` | 仅公开目录 | Fastify APIs, plugins, schema validation, performance. |
| `koa` | `active` | 仅公开目录 | Koa middleware composition and APIs. |
| `nestjs` | `active` | 仅公开目录 | NestJS modules, controllers, providers, guards, testing. |

## 界面设计与组件库

| 技能 | 本机状态 | 公开入口 | 用途 |
| --- | --- | --- | --- |
| `a11y-audit` | `active` | [上游技能页](https://github.com/alirezarezvani/claude-skills/blob/HEAD/engineering-team/a11y-audit/skills/a11y-audit/SKILL.md) | WCAG accessibility audit and fixes. |
| `admin-management-ui` | `experimental` | [本仓可安装](skills/admin-management-ui/SKILL.md) | Admin management systems, internal operations tools, CRUD pages, dense tables, forms, approvals, permissions, dashboards, finance/procurement/reimbursement flows. |
| `apple-hig-expert` | `active` | [上游技能页](https://github.com/alirezarezvani/claude-skills/blob/HEAD/product-team/apple-hig-expert/skills/apple-hig-expert/SKILL.md) | Apple HIG guidance. |
| `banner-design` | `active` | 仅公开目录 | Social, ad, hero, and print banner assets. |
| `brand` | `active` | 仅公开目录 | Brand voice, visual identity, messaging, consistency. |
| `design-an-interface` | `active` | 仅公开目录 | Compare multiple API/interface designs. |
| `design-director` | `router` | [本仓可安装](skills/design-director/SKILL.md) | 根据工作任务和设备选择后台、大屏、落地页、手机应用或触摸终端设计技能。 |
| `design-md` | `active` | 仅公开目录 | External brand/design-system references. |
| `digital-screen-ui` | `experimental` | [本仓可安装](skills/digital-screen-ui/SKILL.md) | Digital big-screen dashboards, command centers, data walls, visualization cockpits, title systems, layout partitioning, colors, decoration, chart visual language, and large-screen adaptation. |
| `element-plus-vue3` | `active` | [上游技能页](https://github.com/full-stack-skills/vue-ui-skills/blob/HEAD/skills/element-plus-vue3/SKILL.md) | Element Plus with Vue 3. |
| `hallmark` | `active` | 仅公开目录 | Anti-AI-slop design skill for greenfield pages, audits, redesigns, and design extraction from URLs or screenshots. |
| `impeccable` | `active` | [上游技能页](https://github.com/pbakaus/impeccable/blob/HEAD/.agents/skills/impeccable/SKILL.md) | General modern frontend/UI design command skill; infer sub-commands such as shape, craft, critique, audit, polish, harden, layout, clarify, adapt, animate, colorize, typeset, extract, and live from user intent. |
| `landing-page-ui` | `experimental` | [本仓可安装](skills/landing-page-ui/SKILL.md) | Landing pages, product websites, conversion pages, brand/product first screens, motion experience, micro-interactions, long-page scroll behavior, and feeling-quality asks such as 活力, 呼吸感, 高级感, 配合, 收敛, and 主流设计水平 in landing-page contexts. |
| `mobile-app-ui` | `experimental` | [本仓可安装](skills/mobile-app-ui/SKILL.md) | Phone-first mobile app and H5 app screens, bottom navigation, mobile forms, gestures, safe areas, and small-screen state handling. |
| `slides` | `active` | 仅公开目录 | Strategic HTML presentations. |
| `tdesign-mobile-vue` | `experimental` | [上游技能页](https://github.com/liweijie0812/tdesign-skills/blob/HEAD/skills/tdesign-mobile-vue/SKILL.md) | Exact tdesign-mobile-vue or mobile-vue documentation request, including Vant migration and Pad touch integration. On-demand, not core. |
| `tdesign-vue-next` | `experimental` | [上游技能页](https://github.com/yunfeizhu/tdesign-vue-next-skill/blob/HEAD/skills/tdesign-vue-next/SKILL.md) | Exact desktop tdesign-vue-next component work; excludes Mobile Vue. On-demand, not core. |
| `touch-app-ui` | `experimental` | [本仓可安装](skills/touch-app-ui/SKILL.md) | Touch-first tablet, kiosk, production terminal, device panel, exhibition screen, and large touch display workflows. |
| `ui-design-system` | `active` | 仅公开目录 | Design systems, tokens, component documentation. |
| `ui-styling` | `active` | 仅公开目录 | Tailwind, shadcn/ui, accessible UI implementation. |
| `ui-ux-pro-max` | `experimental` | [上游技能页](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/blob/HEAD/.claude/skills/ui-ux-pro-max/SKILL.md) | 按需检索界面风格、颜色、字体、图表、图标和技术栈资料。 |
| `ux-researcher-designer` | `active` | 仅公开目录 | UX research, personas, journeys, usability synthesis. |
| `vant-vue3` | `active` | 仅公开目录 | Vant mobile Vue 3 UI. |
| `web-design-guidelines` | `active` | 仅公开目录 | UI/UX review against web guidelines. |

## uni-app 与跨端

| 技能 | 本机状态 | 公开入口 | 用途 |
| --- | --- | --- | --- |
| `lime-echart` | `active` | 仅公开目录 | ECharts integration in uni-app/uni-app-x. |
| `ucharts` | `active` | 仅公开目录 | uCharts chart configuration. |
| `uniapp-ad` | `active` | 仅公开目录 | uni-ad monetization. |
| `uniapp-cloud` | `active` | 仅公开目录 | uniCloud database, functions, storage. |
| `uniapp-mini` | `active` | 仅公开目录 | Mini-program compatibility. |
| `uniapp-native-app` | `active` | 仅公开目录 | Native Android/iOS packaging. |
| `uniapp-native-plugin` | `active` | 仅公开目录 | Native plugin development. |
| `uniapp-plugin` | `active` | 仅公开目录 | uni-app plugin market discovery and integration. |
| `uniapp-project` | `active` | 仅公开目录 | Official uni-app APIs, components, compatibility. |
| `uniapp-project-creator` | `active` | 仅公开目录 | Create new uni-app projects. |
| `uniapp-ucharts` | `active` | 仅公开目录 | uCharts integration in uni-app. |
| `uniapp-uview` | `active` | 仅公开目录 | uView integration in uni-app. |
| `uniappx-project` | `active` | 仅公开目录 | uni-app-x APIs, components, compatibility. |
| `uniappx-project-creator` | `active` | 仅公开目录 | Create new uni-app-x projects. |
| `uniappx-uview-pro` | `active` | 仅公开目录 | uView Pro in uni-app-x. |
| `uview-pro-vue3` | `active` | 仅公开目录 | uView Pro Vue 3 UI. |
| `uview-vue2` | `active` | 仅公开目录 | uView UI in Vue 2 uni-app projects. |

## 产品、规划与写作

| 技能 | 本机状态 | 公开入口 | 用途 |
| --- | --- | --- | --- |
| `edit-article` | `active` | 仅公开目录 | Edit article drafts. |
| `grill-me` | `active` | 仅公开目录 | Stress-test a plan through user interview. |
| `grill-with-docs` | `active` | 仅公开目录 | Stress-test plans against project docs and update documentation. |
| `obsidian-vault` | `active` | 仅公开目录 | Search, create, and organize Obsidian notes. |
| `ubiquitous-language` | `active` | 仅公开目录 | DDD-style glossary and terminology hardening. |

## 平台工具与技能维护

| 技能 | 本机状态 | 公开入口 | 用途 |
| --- | --- | --- | --- |
| `agent-reach` | `active` | [上游技能页](https://github.com/Panniantong/Agent-Reach/blob/HEAD/agent_reach/skill/SKILL.md) | Internet, social, GitHub, web, and video reach. |
| `experience-summarizer` | `active` | [本仓可安装](skills/experience-summarizer/SKILL.md) | Capture reusable experience after complex problem solving. |
| `exportGitHistory` | `active` | [安装名 `export-git-history`](skills/export-git-history/SKILL.md) | Export remote-first, SHA-deduplicated Git workload history to a verified Excel workbook grouped by person. |
| `feishu-cli-docs` | `experimental` | 仅公开目录 | 使用飞书官方 CLI 读取、搜索、创建和编辑 Docx 或 Wiki 文档。 |
| `find-skills` | `active` | [上游技能页](https://github.com/vercel-labs/skills/blob/HEAD/skills/find-skills/SKILL.md) | Discover installable skills. |
| `pnpm` | `active` | [上游技能页](https://github.com/antfu/skills/blob/HEAD/skills/pnpm/SKILL.md) | pnpm workspaces, catalogs, patches, dependencies. |
| `setup-pre-commit` | `active` | 仅公开目录 | Husky/lint-staged/pre-commit setup. |
| `skill-creator` | `active` | [上游技能页](https://github.com/anthropics/skills/blob/HEAD/skills/skill-creator/SKILL.md) | Create, revise, evaluate, and optimize skills. |
| `skill-update` | `active` | 仅公开目录 | Check and update installed `.agents` skills from explicit upstream sources. |
| `split-to-prs` | `platform-specific` | 仅公开目录 | Split current work into reviewable pull requests when explicitly requested. |

## 资讯与媒体

| 技能 | 本机状态 | 公开入口 | 用途 |
| --- | --- | --- | --- |
| `frontend-news-digest` | `active` | 仅公开目录 | 核验前端、互联网与计算技术资讯，按时效、来源和读者需求编排，保留去重台账。 |
| `idc-compute-news-digest` | `experimental` | [Daily Media Lab](https://github.com/leongaooo/daily-media-lab/blob/HEAD/skills/idc-compute-news-digest/SKILL.md) | Verified IDC/AI data-center news; independent script/text modes, delegated evidence packages for news-to-video; experimental expert-long-tail, exact domain only. |
| `news-to-video` | `experimental` | [Daily Media Lab](https://github.com/leongaooo/daily-media-lab/blob/HEAD/skills/news-to-video/SKILL.md) | 将资讯或已有剧本制作成中文横屏视频，覆盖脚本、Blender 画面、字幕与合成。 |
| `web3-tech-news-digest` | `experimental` | [Daily Media Lab](https://github.com/leongaooo/daily-media-lab/blob/HEAD/skills/web3-tech-news-digest/SKILL.md) | Verified Web3 technical/application/roadmap news; independent script/text modes, delegated evidence packages for news-to-video; exact domain news intent, no core expansion. |

## 文档、发布与协作

| 技能 | 本机状态 | 公开入口 | 用途 |
| --- | --- | --- | --- |
| `generateDocJson` | `experimental` | [安装名 `generate-doc-json`](skills/generate-doc-json/SKILL.md) | Aligned Chinese JSONC field comments followed by complete field/type/description tables. |
| `jiang-ming-bai` | `experimental` | [本仓可安装](skills/jiang-ming-bai/SKILL.md) | 用户要求快速梳理对话、文档、代码或规则中的上下文与意图，指出当前决策点、关键事实、约束、未知和下一步建议；展示名为“讲明白”。 |
| `new-codex-conversition` | `experimental` | [本仓可安装](skills/new-codex-conversition/SKILL.md) | 经明确请求创建独立 Codex 会话，并按需携带当前任务摘要。 |
| `personal-intent` | `experimental` | [本仓可安装](skills/personal-intent/SKILL.md) | 按项目检索已确认的决策和工程经验，并按授权维护可复用资料。 |
| `release-note-generator` | `experimental` | [本仓可安装](skills/release-note-generator/SKILL.md) | 根据用户明确的功能、修复、优化、废弃或移除范围生成可直接发布的中文发版日志；版本、日期、收益和影响未提供时不臆造。 |
| `release-preparer` | `experimental` | [本仓可安装](skills/release-preparer/SKILL.md) | Prepare a manual multi-repository release against a production MySQL baseline: consolidated SQL, deployment handoff and verification evidence. |

## 插画

| 技能 | 本机状态 | 公开入口 | 用途 |
| --- | --- | --- | --- |
| `svg-illustration` | `experimental` | [本仓可安装](skills/svg-illustration/SKILL.md) | 原创 SVG 缺省图、操作引导和设备示意。可用实物参考提炼轮廓，交付源码与渲染预览。 |
