# S Square Engineering Services

An industrial **B2B manufacturing and enquiry website** for S Square Engineering Services, Coimbatore. Next.js 15 / React 19 / Tailwind CSS on the frontend; NestJS 10 and optional MongoDB for RFQ storage.

This is **not an online shop**. There are no customer accounts, cart, checkout, online prices, payments or admin dashboards. Custom requirements are reviewed and quoted by the company.

## PDF catalogue

The 11-page [S Square industrial product catalogue](docs/SSquare-Product-Catalogue-2026.pdf) is a print-first **A4 portrait** publication with its own charcoal, off-white, lime, cobalt and orange visual system and bundled Space Grotesk typography; it does not reproduce the website layout. It covers S Square custom rubber, steel and aluminium components, Bichamp sawing products, Pidilite industrial adhesives and maintenance products, an enquiry checklist, and contact details.

Bichamp and Pidilite brand/product-family references are attributed to the source catalogues supplied for this edition. The Pidilite brochure is from 2020; confirm current products, specifications, TDS/SDS, authorization and availability before selection or quotation. The catalogue is an overview, not a technical datasheet, and its supplied-source images should not be republished until reuse permissions are confirmed. See [`scripts/catalogue_assets/README.md`](scripts/catalogue_assets/README.md).

Regenerate it after updating the catalogue source or assets:

```sh
python -m pip install -r scripts/requirements-catalogue.txt
python scripts/build_ssquare_catalogue.py
```

Space Grotesk and DejaVu Sans Mono font files are bundled under `scripts/fonts` with their license notices.

## Run locally

Use Node.js 22+ and npm.

```sh
# Terminal 1 — optional RFQ persistence service
cd backend
npm ci
cp .env.example .env
npm run start:dev

# Terminal 2 — website
cd frontend
npm ci
cp .env.example .env.local
npm run dev
```

- Website: port **3000**, bound to `0.0.0.0` for preview/deployment compatibility.
- RFQ storage API: port **4000**, `POST /api/v1/orders/rfq`.
- Local API documentation: `/api/docs` on port 4000.
- Browsers call only relative **`/api/quote`**. Backend hosts/keys are server-side; there is no browser-facing localhost API URL or wholesale API proxy.
- Without `MONGODB_URI`, the backend uses a single-process development JSON store in `backend/.data/store.json`. New stores are empty: no demo accounts, prices or purchase orders are seeded. Legacy commerce/auth source modules are not registered in the runtime. They cannot issue logins or expose enquiries through list/admin endpoints.

Production builds:

```sh
cd frontend && npm run build && npm run start
# In a separate terminal — only after the backend security gate below is cleared:
cd backend && npm run build && npm run start:prod
```

**Backend deployment is blocked pending dependency remediation.** The optional inherited NestJS 10 dependency tree currently reports 26 audit findings (11 high), including 12 production findings (7 high). Do not publicly deploy it until upgraded and regression-tested; the website can use configured email or an authenticated sales webhook without this optional service. `npm audit fix` did not resolve the findings, and a major framework migration was not forced into the redesign. See [`docs/QA.md`](docs/QA.md). The frontend audit reports zero findings. `start:prod` explicitly enables production mode, so missing `RFQ_API_KEY` fails closed even if a copied development `.env` is present.

## What is implemented

- **The original four-slide “Your Trusted Partner in Custom Metal & Rubber Solutions” hero stays first and unchanged**: dark background, scoped Poppins typography, framed local imagery and four selector cards (overview, rubber, steel and aluminium). Previous/next buttons, keyboard selection, 5.5-second autoplay, pause and real contextual quote prefills work without a hero canvas.
- **The homepage keeps the supplied company content with a distinct lower-page design**: About Us / Who We Are, Explore Our Products (Aluminium, Steel, Rubber), What We Do with four manufacturing capabilities, services, company facts and Quick Service. Following the user's newer screenshots, the last three sections now use an **ivory/forest-green engineering ledger, lime-accented fact readouts and a material-sample project desk**, not the old white-card/navy service grid, pastel counter strip or crimson split banner. The selected hero, section layouts and copy are preserved; the content below the hero now has optional directional scroll entrances.
- The user selected **current company details**, not the screenshot's animated intermediate counters or legacy blanket guarantees. The fixed fact values show **20+ years**, **03 material disciplines**, and **Coimbatore, India**; they never count up. Quality Assurance and Door Delivery describe inspection, coverage, charges and scheduling as agreed during quotation; no free-worldwide-delivery or 100% conformity promise is restored.
- A warm-paper, muted-sage, charcoal and copper visual system remains shared across the company, infrastructure, division index, catalog, three material pages, FAQ and contact page. The lower homepage's new forest/ivory/lime treatment is scoped in `service-editorial.css`; `home-content.css` retains the earlier About/product/capability styles. `ServiceBlueprint.tsx` contains static, visibly disclosed illustrative SVG geometry, not CAD, a production drawing or WebGL; only the whole figure participates in the optional entrance. The existing shared `studio.css`, genuine logos, header and footer are unchanged.
- The full **four-section travelling-component experience is preserved at `/material-experience`**, linked from the footer. Its real-WebGL arc supports drag/flick, raycast selection, arrows, optional 3.2-second autoplay, circular material-colour transitions and per-letter titles. A short, skippable intro uses the actual company logo. The older contained `ComponentInspector` source is retained but no longer mounted on the screenshot-based homepage; the homepage now has no WebGL canvas, even after scrolling.
- In that full experience, the same selected Three.js object travels through a pinned four-step story, flips through 0° / 180° / 360° / 720°, passes through a one-shot 20-fragment storm and lands on its matching division card. The three-slot project brief supports autofill, removal, duplicates and sequential flights before opening the contextual RFQ. It is **not** a cart, quote approval, order or payment.
- The photo slideshow uses one timeout, not a rendering loop. Hover/focus, open navigation or quote dialogs, offscreen state, hidden tabs, pause and reduced motion suspend autoplay. The existing material photo-plane enhancement remains pause-aware. No animated counters, travelling objects or journey animations are added to the homepage. The preserved 3D routes retain their existing renderer limits and motion alternatives; those limits are not hardware-performance guarantees.
- **Smooth scroll-triggered content entrances** now alternate from the left/right and below, with a subtle top entrance on the middle fact. About/What We Do copy and photography enter from opposing sides; product cards, service rows and facts have a bounded 0–180 ms stagger. A homepage-only IntersectionObserver/Web Animations hook uses 880 ms eased entrances (740 ms and shorter travel on phones), plays each target at most once per mounted homepage, and keeps native wheel/touch/keyboard scrolling. There is no new dependency, pinned section, scroll hijacking or continuous reveal loop.
- Live reduced motion and the existing hero Pause control stop entrances and photo planes immediately. Focus/pointer interaction, deep links, resize and hidden-tab interruptions settle relevant moving content. Unenhanced content is never hidden: missing/failed animation support or a silent observer leaves it readable. Without JavaScript, all new content, company facts, About/product/phone/email links and native `/contact#quote` paths remain usable. The Quick Service quotation link progressively opens the existing editable RFQ dialog with all three divisions when JavaScript is available; opening it does not submit an enquiry.
- Poppins remains scoped to the hero. Inter, Barlow Condensed and IBM Plex Mono supply the shared editorial presentation below it; the immersive experience retains Archivo Black, Inter and DM Mono. Fonts are locally served through Fontsource with swap display; no remote intro video or third-party runtime script is used.
- The reference's machining and aluminium-tooling photos are reused from the existing local official-site cache in the About, What We Do and product sections. Rubber uses the existing AI-generated gasket/O-ring/bellows assortment and remains visibly labelled illustrative. Unavailable official/catalog photos retain labelled illustrative local fallbacks. See [asset provenance](frontend/public/images/ssquare/README.md).
- The detailed **material → rotated detail → exploded assembly → specification** aluminium/CAD story remains on `/products/aluminium`, with its optional approved-GLB hook and near-viewport lazy loading.
- Searchable/filterable component catalog, accessible quick-spec dialogs and contextual enquiry prefills. Legacy category detail URLs permanently redirect to the matching product division. No commerce/auth/admin links are reintroduced.

This remains the existing **Next.js site adaptation**, not a standalone single-file/base64-font export or a claim of the reference's literal network-host restriction.

## Configure actual enquiry delivery

Copy the examples and configure **server-side environment variables**, never chat or client code:

| Variable              | Where           | Purpose                                                                        |
| --------------------- | --------------- | ------------------------------------------------------------------------------ |
| `BACKEND_URL`         | Frontend server | Internal NestJS origin                                                         |
| `RFQ_API_KEY`         | Both servers    | Same strong random server-to-server key; required by the backend in production |
| `MONGODB_URI`         | Backend         | Production RFQ persistence with access controls, backups and retention         |
| `RESEND_API_KEY`      | Frontend server | Automatic email delivery                                                       |
| `QUOTE_FROM_EMAIL`    | Frontend server | Sender on a verified domain                                                    |
| `QUOTE_TO_EMAIL`      | Frontend server | Company-approved sales inbox                                                   |
| `QUOTE_WEBHOOK_URL`   | Frontend server | Optional sales system endpoint; also attempted if email fails                  |
| `QUOTE_WEBHOOK_TOKEN` | Frontend server | Optional bearer token for that webhook                                         |

Enquiries are validated, assigned unique references, and submitted to the backend. If unavailable, Next.js attempts an append-only local fallback in `frontend/.data/inquiries.ndjson`. **Saved does not mean delivered.** Responses and UI separately report backend/local storage, email acceptance and webhook acceptance. If no delivery completes, buyers are explicitly prompted to send a pre-filled email or WhatsApp message themselves. A failed save and failed delivery returns an error—not a success screen. Provider acceptance is not a guarantee of inbox delivery.

Local files are a development/recovery mechanism, **not a production CRM**. Use a durable database or authenticated webhook/email service before launch, restrict access to enquiry data, configure an appropriate retention policy, and add distributed/edge rate limiting and spam protection. The route has bounded inputs, a honeypot and best-effort per-instance throttling, not a distributed abuse prevention service. Drawings are sent directly by email/WhatsApp; the form does not pretend to upload files.

## Replace the concept with approved CAD

For the detailed story on **`/products/aluminium`**, set `S_SQUARE_CAD_MODEL_URL` on the Next.js server, or edit `frontend/src/lib/visual-config.ts`. Supply an optimized **public GLB**, exported from an approved CAD model, ideally under a few MB and suitable for mobile. Do not put confidential source STEP/IGES files or large raw CAD in Git/public storage. The supplied GLB is centered and normalized automatically, rotates with scroll and receives a CAD-edge overlay. The procedural model demonstrates the exploded assembly; a real multi-part GLB needs part-name/transform mapping in `AluminiumScrollScene.tsx` for its own accurate exploded view. If a GLB cannot load, the labelled concept remains.

The homepage is composed in `frontend/src/features/studio/IndustrialHome.tsx`. `home-content.css` styles the earlier editorial content; `service-editorial.css` scopes the service ledger, technical facts and project desk. `ServiceBlueprint.tsx` supplies the labelled static geometry illustration. `useHomeScrollReveals.ts` progressively adds directional entrances to semantic elements without extra layout wrappers or hidden-by-default CSS. The shared `MotionPrimitives.tsx` and inner-page reveal behavior are unchanged. No font files, photo assets or dependencies are added. `features/products/HeroShowcase.tsx` and its scoped `hero-slideshow.css` retain the original four-slide hero restored in `64708b0`, including reviewed descriptions and project-specific delivery/inspection wording. `ComponentInspector.tsx` is retained as unmounted source; it is not part of the new homepage. `studio.css` and `components/shared/PageIntro.tsx` continue to define the shared presentation. The full experience remains in `features/journey/MaterialJourney.tsx`; `journey-engine.ts` owns its timing/anchors/interactions. The 3D views reuse the unmodified illustrative models in `journey-scene.ts` and matching `ComponentIllustration.tsx` SVGs. Replacing those models requires normalized geometry and appropriate part/camera mapping; the aluminium environment variable does not automatically replace them.

## Checks and handover

```sh
cd frontend
npm run typecheck
npm run build
npx playwright install chromium
npm run test:e2e
```

Playwright covers desktop (1440), tablet (768), mobile (390), small mobile (320), the homepage's section order/copy/facts, the new vertical service ledger and disclosed static illustration, responsive technical readouts, local photos and labelled fallbacks, About/product destinations, native no-JavaScript quotation paths, and pointer/keyboard Quick Service dialog focus/prefills without submission. `home-scroll-reveals.spec.ts` checks real entrance directions/timing/stagger, one-shot playback, live reduced motion/pause, focus/pointer cancellation, deep links, unsupported/failed animation fallbacks and per-frame overflow across five sizes. Existing suites cover public/removed routes, navigation, catalog filters/prefills, the original hero's four slides/arrows/autoplay/pause/keyboard controls, detailed aluminium motion alternatives and axe WCAG A/AA checks. Dedicated travelling-component/brief tests remain available for the unchanged full experience. Supplemental five-size layout matrices run once each; current results and scope are recorded in `docs/QA.md`. To test actual RFQ writes, use **a test instance with outbound email/webhooks disabled** and explicitly set `QA_ALLOW_RFQ_WRITES=1`. Never run write tests against live sales inboxes. `QA_BASE_URL` can target a running local preview; an existing server is reused by default.

See [`docs/QA.md`](docs/QA.md) for results/limitations and [`docs/LAUNCH-CHECKLIST.md`](docs/LAUNCH-CHECKLIST.md) for the required photography, CAD, company sign-off and delivery configuration.
