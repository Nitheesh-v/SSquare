# S Square — service, facts and contact redesign QA

Review date: **2026-11-23**

Branch: `arena/8987795b-ssquare`

Pushed baseline: `bde6578`

## Request and scope

The user supplied `image-11.png` and `image-12.png` showing the existing Services, company-facts and Quick Service areas, and asked for a different, unique style rather than the existing website's layout.

Only those three homepage surfaces are redesigned:

- **Services:** ivory/forest-green editorial ledger with three complete numbered rows, specification/verification/dispatch labels and a static engineering geometry study. This replaces the white-card grid on navy.
- **Company facts:** left-aligned dark-green technical readouts with lime emphasis. Phones show two readouts plus a full-width location, not the former pastel strip or three stacked counters.
- **Quick Service:** an open ivory project desk with large contact typography, a lime quote action, real email/phone links and overlapping material-photo prints. This replaces the edge-to-edge crimson/photo split.

The original four-slide **“Your Trusted Partner in Custom Metal & Rubber Solutions”** hero, trust strip, About Us, products, What We Do, shared navigation/footer and inner pages are retained. The service descriptions, approved current facts (**20+ years / 03 material disciplines / Coimbatore, India**), Monday–Saturday hours, genuine contacts and project-specific inspection/delivery terms are unchanged. Those business details were previously selected by the user, not independently audited here.

No animation package, count-up, canvas, travelling object, new photo asset, font or dependency is added. The SVG is decorative, static and visibly labelled **“Illustrative Engineering Study / Not a Production Drawing.”** The contact rubber image has an always-visible **“Rubber / Illustrative”** caption; official-photo failure retains the shared labelled illustration fallback.

## Implementation and preservation evidence

- `frontend/src/features/studio/IndustrialHome.tsx`: new markup for the requested three surfaces; the existing progressive quote handler is retained.
- `service-editorial.css`: scoped lower-homepage layout, typography, palette and responsive rules.
- `ServiceBlueprint.tsx`: static SVG geometry study, with no browser/rendering loop.
- `home-content.css`: obsolete service/facts/contact rules removed; earlier editorial rules retained.
- `home-service-design.spec.ts`: new ledger, static/readout layout and keyboard quotation coverage. Existing content assertions use the new service-row selector without weakening their copy, terms or factual checks.

A source comparison against `bde6578` found the markup from `HeroShowcase` through What We Do **byte-identical**. A PostCSS comparison found all **40 earlier-homepage selector/media/declaration sets identical**. Before documentation updates, **155 of the 158 previously tracked files were byte-identical**; only the homepage composition, its old stylesheet and its content-test selector changed among existing files. Three new implementation/test files are added.

The selected hero's component/CSS, shared `studio.css`, company/material data, header/footer, all images, product/inner routes, RFQ transport/storage, package manifests/lockfiles, backend and all existing 3D sources/models are untouched. The latest pushed `ThreeEngineeringScene`, `SSQ3DScrollHero` and `src/three` files are also retained unchanged and are not newly mounted. The full experience remains at `/material-experience`; the detailed aluminium story remains at `/products/aluminium`.

## Build and dependency checks

| Check                                      | Result                                              |
| ------------------------------------------ | --------------------------------------------------- |
| Frontend `npm ci`                          | Pass, existing lockfile retained                    |
| `npm run typecheck`                        | Pass                                                |
| `npm run build`                            | Pass — Next.js 15.5.29, 19 generated static pages   |
| Homepage framework estimate                | 9.42 kB route / 120 kB first-load JS; 103 kB shared |
| Full experience framework estimate         | 9.16 kB route / 120 kB first-load JS                |
| Fresh frontend `npm audit`                 | 0 findings, including development dependencies      |
| Formatting / `git diff --check`            | Pass                                                |
| Dependencies, lockfiles, photo/font assets | Unchanged                                           |

The new surfaces use the already-installed Inter and IBM Plex Mono faces; the selected hero retains Poppins. Framework bundle estimates are not Lighthouse or hardware-performance results.

## Fresh production-build browser regression

All **five affected suites** passed in a single final run: **119 passed, 17 intentionally skipped, zero failures**, one worker, approximately **6.0 minutes**.

- [`home-service-design.spec.ts`](../frontend/tests/home-service-design.spec.ts)
- [`homepage-content.spec.ts`](../frontend/tests/homepage-content.spec.ts)
- [`original-slideshow.spec.ts`](../frontend/tests/original-slideshow.spec.ts)
- [`studio-pages.spec.ts`](../frontend/tests/studio-pages.spec.ts)
- [`industrial-site.spec.ts`](../frontend/tests/industrial-site.spec.ts)

| Project              | Viewport         | Result                            |
| -------------------- | ---------------- | --------------------------------- |
| Desktop              | 1440 × 1000      | 32 pass, 2 skip                   |
| Tablet / touch       | 768 × 1024       | 29 pass, 5 skip                   |
| Mobile / touch       | 390 × 844        | 29 pass, 5 skip                   |
| Small mobile / touch | 320 × 844        | 29 pass, 5 skip                   |
| **Total**            | Production build | **119 pass, 17 skip, 0 failures** |

Skips are **eight disabled real RFQ-write cases** and **nine duplicate supplemental-layout invocations**. The original-slide, homepage-content and inner-page five-size matrices each run once in the desktop project. No real enquiry is submitted.

Coverage includes:

- Three vertically aligned service rows, complete safe descriptions and correct drawing visibility/disclosure.
- Static current company facts, desktop three-column and phone two-plus-one arrangements, and no new-section animations or homepage canvas even with ordinary motion preferences.
- Native contact/quote destinations, keyboard and pointer RFQ opening, editable three-division prefill, Escape/focus restoration, and zero submissions on opening. The implementation still preserves modifier/new-tab navigation.
- Existing homepage content order/copy, About/product destinations, local photo loading, labelled failure alternatives and no-JavaScript content/contact/quote paths.
- Original slideshow selectors, wrapping arrows, keyboard controls, 5.5-second autoplay, pause, offscreen/hidden-tab/menu/dialog suspension and live reduced motion.
- Public/removed routes, legacy redirects, catalog filters/quick specs, mocked RFQ failure retention and detailed aluminium-story motion/fallback behavior.
- **Zero axe WCAG 2 A/AA / 2.1 AA tagged violations** on the checked core/inner pages and quote dialog across all projects. No application `pageerror` events occurred. Automated subset checks do not establish accessibility conformance.

The unchanged dedicated `material-journey.spec.ts` animation suite was **not rerun**. Public-route and inner-page axe checks include `/material-experience`; its source/models and detailed tests are unchanged.

## Visual and responsive review

Final layout/image checks and section captures cover **1440 × 900, 390 × 844, 320 × 844, 768 × 1024 and 844 × 390**. Every size had document width equal to viewport width, loaded visible section images, no application errors, zero new-section animations and no homepage canvas.

Desktop and phone captures were inspected for the new ledger/readouts/contact desk and the phone quotation/email layout. The engineering figure is omitted below 901 px while all service information remains visible. The sample-photo prints reflow beneath contact details. The sticky header is hidden only in section screenshots to prevent it covering the crop; separate viewport captures retain it. Very tall full-page mobile captures are not used as visual evidence because of the headless compositor artifacts previously observed in this environment.

Review captures, layout/image checks, baseline hashes and the final regression log are in ignored `.cache/qa/unique-service/`. Software-rendered Chromium, emulated touch, controlled-clock and synthetic visibility/WebGL tests do not replace real-device/browser/assistive-technology review.

## RFQ and production safety

Preview email/webhooks are explicitly disabled and the optional backend is offline. `QA_ALLOW_RFQ_WRITES=0` is explicit. Quote-opening tests intercept/count any submission and confirm none. **No local frontend inquiry log was created.** No RFQ transport/storage implementation or backend enquiry data is changed.

Saved is not delivered; provider acceptance does not prove inbox receipt, and local files are not a durable production CRM. Actual notification receipt, durable retention, shared rate limiting, privacy/legal wording, monitoring, access controls and backups remain launch requirements.

The optional inherited NestJS 10 backend still has its **previously recorded** dependency gate: **26 overall findings (11 high, 12 moderate, 3 low)** and **12 production findings (7 high, 5 moderate)**. It was not re-audited or remediated for this visual change. Do not publicly deploy it before remediation and regression testing. A clean frontend audit does not resolve that gate.

Human approval of the new design, company imagery/CAD usage permissions, Safari/iOS, Firefox, Android, assistive technology and a real lower-powered phone remain outstanding checks.

## Reproduce

```sh
cd frontend
npm ci
npx playwright install chromium
npm run typecheck
npm run build
# Start the production site separately, then run the affected suites:
QA_ALLOW_RFQ_WRITES=0 npx playwright test tests/home-service-design.spec.ts tests/homepage-content.spec.ts tests/original-slideshow.spec.ts tests/studio-pages.spec.ts tests/industrial-site.spec.ts
# Complete repository suite, including the dedicated full journey:
npm run test:e2e
```

Playwright reuses an existing local server by default or starts a dev server. `QA_BASE_URL` targets an isolated preview; `PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH` supports a custom Chromium binary. Enable RFQ-write tests only on an isolated instance with outbound notifications disabled, never against a live sales inbox.

See [README](../README.md), [launch checklist](LAUNCH-CHECKLIST.md) and [asset provenance](../frontend/public/images/ssquare/README.md). Secrets, enquiries, builds, dependencies, traces and screenshots stay excluded from Git.
