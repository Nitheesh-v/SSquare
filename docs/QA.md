# S Square — directional homepage scroll-reveal QA

Review date: **2026-11-23**

Branch: `arena/8987795b-ssquare`

Pushed baseline: **`df49781`** — completed Services/facts/Quick Service redesign.

## Request and scope

The user asked for smooth content appearances from different directions while scrolling. This follow-up explicitly authorizes bounded scroll reveals; it does not restore the previously reverted travelling objects, particles, carousel hero or full-homepage journey.

The homepage below the selected hero now has:

- Opposing left/right entrances for About and What We Do copy/photography.
- Bottom-up section introductions and left/up/right product-card entrances.
- Alternating service-row entrances and a left entrance for the disclosed engineering figure.
- Up/down/up fact-panel entrances, retaining the exact **20+ / 03 / Coimbatore** values without count-ups.
- Opposing copy/material-photo entrances in Quick Service.

The original four-slide **“Your Trusted Partner in Custom Metal & Rubber Solutions”** hero, trust strip, lower-page design, text, approved company details, quotation-specific inspection/delivery terms, photos, navigation, footer and RFQ behavior are preserved. The SVG's geometry remains static and visibly labelled **“Illustrative Engineering Study / Not a Production Drawing.”** The contact rubber image retains its visible **“Rubber / Illustrative”** caption.

## Motion implementation and alternatives

- `frontend/src/features/studio/useHomeScrollReveals.ts` is homepage-only. One IntersectionObserver starts compositor-friendly opacity/translation entrances near the viewport edge. Web Animations owns playback; the reveal code adds no scroll listener, recurring animation-frame loop, smooth-scroll replacement, pinning or new dependency.
- Entrances last **880 ms**, or **740 ms** at widths up to 700 px, with `cubic-bezier(.22,1,.36,1)` easing and **0–180 ms** bounded stagger. Horizontal travel is limited to **48 px desktop / 22 px phone** and further clamped to the available viewport gutter; vertical travel is **28 / 20 px**.
- Each target animates at most once per mounted homepage. Finished animations are canceled/removed, observers unobserve entered targets, and effects/listeners are cleaned up on unmount. Content already visible or passed when motion is enabled is not replayed on hydration/resume.
- Live reduced motion and the existing hero Pause control cancel running entrances and leave content static. Focus and pointer interaction settle the relevant block immediately, without preventing native link actions. Deep links, resize and hidden-tab interruptions also finish relevant motion.
- There is **no hidden-by-default CSS** and no opacity/transform added to server markup. Waiting content remains readable if the observer never calls back; a missing Web Animations API or an animation exception fails open. No-JavaScript copy, images and native destinations remain available.
- `IndustrialHome.tsx` and `ServiceBlueprint.tsx` annotate existing semantic elements. The old product-card `Reveal` wrapper becomes an equivalent `div`, avoiding double entrances. The shared `MotionPrimitives.tsx`, its inner-page consumers and the existing material-photo parallax implementation are untouched.

## Preservation evidence

The baseline was captured before implementation at `df49781`:

- A fresh **JavaScript-disabled DOM comparison is exactly equal** for homepage text, heading tags/text, link URLs/labels/text, image sources/alt text and buttons/labels. No copy, contacts, facts or destinations changed.
- Both homepage stylesheets are **byte-identical after stripping comments**; only their explanatory header comments change. The service ledger, phone two-plus-one facts and project-desk layouts retain every existing CSS declaration.
- Before documentation changes, **155 of 161 previously tracked files were byte-identical**. The six changed existing files were the two annotated homepage components, two comment-only stylesheets and two adapted homepage test suites. This task adds the isolated hook and its test file.
- The selected hero component/CSS, shared styles/motion primitives, company/material data, header/footer, product/inner routes, images/fonts, package manifests/lockfiles, RFQ transport/storage, backend and all existing 3D source/models remain unchanged. Preserved user-added 3D files are not newly mounted.

The earlier static redesign's **119-pass** result belongs to `df49781`; the fresh animation-enhancement results below supersede it for this working tree.

## Build and dependency checks

| Check                                      | Result                                              |
| ------------------------------------------ | --------------------------------------------------- |
| `npm run typecheck`                        | Pass                                                |
| `npm run build`                            | Pass — Next.js 15.5.29, 19 generated static pages   |
| Homepage framework estimate                | 10.6 kB route / 121 kB first-load JS; 103 kB shared |
| Full experience framework estimate         | Unchanged at 9.16 kB route / 120 kB first-load JS   |
| Fresh frontend `npm audit`                 | 0 findings, including development dependencies      |
| Formatting / `git diff --check`            | Pass                                                |
| Dependencies, lockfiles, photo/font assets | Unchanged                                           |

Framework bundle estimates and bounded transform distances are not Lighthouse, frame-rate or hardware-performance results.

## Fresh production-build browser regression

All **six affected suites** passed in one final run: **156 passed, 20 intentionally skipped, zero failures** out of 176 cases, one worker, approximately **8.7 minutes**.

- [`home-scroll-reveals.spec.ts`](../frontend/tests/home-scroll-reveals.spec.ts)
- [`home-service-design.spec.ts`](../frontend/tests/home-service-design.spec.ts)
- [`homepage-content.spec.ts`](../frontend/tests/homepage-content.spec.ts)
- [`original-slideshow.spec.ts`](../frontend/tests/original-slideshow.spec.ts)
- [`studio-pages.spec.ts`](../frontend/tests/studio-pages.spec.ts)
- [`industrial-site.spec.ts`](../frontend/tests/industrial-site.spec.ts)

| Project              | Viewport         | Result                            |
| -------------------- | ---------------- | --------------------------------- |
| Desktop              | 1440 × 1000      | 42 pass, 2 skip                   |
| Tablet / touch       | 768 × 1024       | 38 pass, 6 skip                   |
| Mobile / touch       | 390 × 844        | 38 pass, 6 skip                   |
| Small mobile / touch | 320 × 844        | 38 pass, 6 skip                   |
| **Total**            | Production build | **156 pass, 20 skip, 0 failures** |

Skips are **eight disabled real RFQ-write cases** and **12 duplicate supplemental-layout invocations**. The four supplemental five-size matrices each run once in the desktop project. No real enquiry is submitted.

New motion coverage observes the **real, normal-rate Web Animations API** without replacing playback. It checks all four actual entrance directions, bounded timings/stagger, easing, finite iterations, removal on completion, no replay after revisiting content, and native wheel scrolling. Animation-frame samples check the document and moving-element bounds for horizontal overflow at **1440 × 900, 768 × 1024, 390 × 844, 320 × 844 and 844 × 390**.

Other checks include:

- Mid-entrance live reduced-motion changes, pause/resume, resize and synthetic hidden-tab interruption; no residual hidden content or reveal animations.
- Immediate keyboard-focus and synthetic pointer interruption, editable RFQ prefill, Enter/Escape, focus restoration and zero submissions on opening.
- Missing animation API, thrown animation calls and a silent observer; content/links stay readable and usable. Native section deep links arrive with readable headings/actions.
- All existing content/order/facts/safe terms, local photo loading and labelled failures, product/About destinations, no-JavaScript native quotation paths, and explicit no-JavaScript opacity/visibility checks.
- The preserved service ledger/readout arrangements are checked with reduced motion; ordinary-motion assertions now allow the newly requested finite entrances to settle. Factual, layout, disclosure and RFQ assertions are retained.
- Original slideshow selectors/arrows/keyboard/autoplay/pause, hover/focus/menu/dialog/offscreen/hidden-tab suspension, and live reduced motion.
- Public/removed routes, legacy redirects, catalog filters/quick specs, mocked RFQ failure retention and the detailed aluminium story's existing motion/fallback behavior.
- **Zero axe WCAG 2 A/AA / 2.1 AA tagged violations** on the checked core/inner pages and quote dialog across all projects, with no application `pageerror` events. Automated subset checks do not establish accessibility conformance.

The unchanged dedicated `material-journey.spec.ts` suite was **not rerun**. Public-route and inner-page axe checks still include `/material-experience`; no journey source/model was changed.

## Visual review and evidence

Products, Services and Quick Service were inspected in intermediate and settled viewport captures at **1440 × 900** and **390 × 844**, with the real header left intact. Intermediate captures use deliberately slowed live native-animation playback near 12% progress to inspect direction/position; they are not timing or performance measurements. Early paused/seek-only captures showed stale software-compositor pixels and were discarded/replaced. Additional normal-rate captures verify actual fade/translation progression. No production code was changed to accommodate screenshot tooling.

Settled typography, service information, native phone/email/quote actions, illustration disclosures and photo layouts remain as designed. The illustrative engineering figure is still omitted below 901 px, without losing service information. Document width equals viewport width in the reviewed captures; no homepage canvas is mounted.

Ignored evidence: `.cache/qa/scroll-reveals/` contains baseline hashes/sources/DOM data, the fresh equal-content snapshot, final Playwright log, audit output and visual captures/review data. Software-rendered Chromium, emulated touch, controlled visual playback and synthetic visibility/pointer tests do not replace real-device/browser/assistive-technology review.

## RFQ and production safety

Preview email/webhooks are explicitly disabled and the optional backend is offline. `QA_ALLOW_RFQ_WRITES=0` is explicit. Quote-opening tests intercept/count submissions and confirm none. **No local frontend inquiry log was created.** No enquiry transport, storage or backend data was changed.

Saved is not delivered; provider acceptance does not prove inbox receipt, and local files are not a durable production CRM. Actual notification receipt, durable retention, shared rate limiting, privacy/legal wording, monitoring, access controls and backups remain launch requirements.

The optional inherited NestJS 10 backend retains its **previously recorded** dependency gate: **26 overall findings (11 high, 12 moderate, 3 low)** and **12 production findings (7 high, 5 moderate)**. It was not re-audited or remediated for this animation change. A clean frontend audit does not resolve that gate; do not publicly deploy the backend before remediation and regression testing.

Human approval of the motion/design, Safari/iOS, Firefox, Android, assistive technology and a real lower-powered phone remain outstanding checks. Company imagery/CAD usage permissions and the other launch requirements also remain open.

## Reproduce

```sh
cd frontend
npm ci
npx playwright install chromium
npm run typecheck
npm run build
# Start the production site separately, then run the affected suites:
QA_ALLOW_RFQ_WRITES=0 npx playwright test tests/home-scroll-reveals.spec.ts tests/home-service-design.spec.ts tests/homepage-content.spec.ts tests/original-slideshow.spec.ts tests/studio-pages.spec.ts tests/industrial-site.spec.ts
# Complete repository suite, including the dedicated full journey:
npm run test:e2e
```

Playwright reuses an existing local server by default or starts a dev server. `QA_BASE_URL` targets an isolated preview; `PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH` supports a custom Chromium binary. Enable RFQ-write tests only on an isolated instance with outbound notifications disabled, never against a live sales inbox.

See [README](../README.md), [launch checklist](LAUNCH-CHECKLIST.md) and [asset provenance](../frontend/public/images/ssquare/README.md). Secrets, enquiries, builds, dependencies, traces and screenshots stay excluded from Git.
