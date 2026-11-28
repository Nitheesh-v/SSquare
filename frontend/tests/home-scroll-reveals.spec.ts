import { expect, test, type Page } from "@playwright/test";

type Entrance = {
  index: number;
  direction: string;
  delay: number;
  duration: number;
  easing: string;
  fill: string;
  iterations: number;
  frames: { opacity: string; translate: string }[];
};

declare global {
  interface Window {
    __homeRevealAudit: {
      entrances: Entrance[];
      sampledFrames: number;
      overflow: string[];
    };
  }
}

let errors: string[];
test.beforeEach(async ({ page }) => {
  errors = [];
  page.on("pageerror", (error) => errors.push(error.message));
  await page.emulateMedia({ reducedMotion: "no-preference" });
});
test.afterEach(() => expect(errors, "Application runtime errors").toEqual([]));

// Observe the real Web Animations API, without changing its timing or playback.
async function auditEntrances(page: Page) {
  await page.addInitScript(() => {
    const nativeAnimate = Element.prototype.animate;
    const active = new Set<Element>();
    const audit = (window.__homeRevealAudit = {
      entrances: [] as Entrance[],
      sampledFrames: 0,
      overflow: [] as string[],
    });
    const sample = () => {
      if (!active.size) return;
      audit.sampledFrames++;
      if (document.documentElement.scrollWidth > innerWidth + 1)
        audit.overflow.push(`document at ${innerWidth}px`);
      for (const node of active) {
        const box = node.getBoundingClientRect();
        if (box.left < -1 || box.right > innerWidth + 1)
          audit.overflow.push(`${node.className} at ${innerWidth}px`);
      }
      requestAnimationFrame(sample);
    };
    Element.prototype.animate = function (frames, options) {
      const animation = nativeAnimate.call(this, frames, options);
      if (
        !(this instanceof HTMLElement) ||
        !this.matches("[data-scroll-reveal]")
      )
        return animation;
      const effect = animation.effect as KeyframeEffect;
      const timing = effect.getTiming();
      audit.entrances.push({
        index: Array.from(
          document.querySelectorAll("[data-scroll-reveal]"),
        ).indexOf(this),
        direction: this.dataset.scrollReveal || "",
        delay: timing.delay ?? 0,
        duration: Number(timing.duration),
        easing: timing.easing ?? "linear",
        fill: timing.fill ?? "auto",
        iterations: timing.iterations ?? 1,
        frames: effect.getKeyframes().map((frame) => ({
          opacity: String(frame.opacity),
          translate: String(frame.translate),
        })),
      });
      const sampling = active.size > 0;
      active.add(this);
      const remove = () => active.delete(this);
      animation.finished.then(remove, remove);
      if (!sampling) requestAnimationFrame(sample);
      return animation;
    };
  });
}

async function enter(page: Page, path = "/") {
  await page.goto(path);
  await expect(page.getByTestId("industrial-home")).toHaveAttribute(
    "data-scroll-reveals",
    "active",
  );
}

async function settle(page: Page) {
  await expect
    .poll(() =>
      page.evaluate(
        () =>
          document
            .getAnimations()
            .filter((animation) => animation.id === "home-scroll-reveal")
            .length,
      ),
    )
    .toBe(0);
}

async function visitContent(page: Page) {
  for (const target of await page.locator("[data-scroll-reveal]").all()) {
    if (!(await target.isVisible())) continue; // The decorative drawing is omitted on phones.
    await target.evaluate((node) =>
      node.scrollIntoView({ block: "center", behavior: "instant" }),
    );
    await expect(target).not.toHaveAttribute("data-reveal-state", "waiting");
  }
  await settle(page);
}

async function nextFrame(page: Page) {
  await page.evaluate(
    () =>
      new Promise<void>((resolve) =>
        requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
      ),
  );
}

async function assertReadable(page: Page) {
  const nodes = page.locator("[data-scroll-reveal]");
  for (const node of await nodes.all()) {
    if (!(await node.isVisible())) continue;
    await expect(node).toHaveCSS("opacity", "1");
    await expect(node).toHaveCSS("translate", "none");
  }
  await expect(page.locator(".home-facts dd")).toHaveText([
    "20+",
    "03",
    "Coimbatore",
  ]);
  await expect(page.locator("canvas")).toHaveCount(0);
}

test("native-scroll entrances use four directions, bounded stagger and a single playback", async ({
  page,
}) => {
  await auditEntrances(page);
  await enter(page);
  const before = await page.evaluate(() => scrollY);
  await page.mouse.move(5, 5);
  await page.mouse.wheel(0, 360);
  await expect.poll(() => page.evaluate(() => scrollY)).toBeGreaterThan(before);
  await visitContent(page);
  const audit = await page.evaluate(() => window.__homeRevealAudit);
  expect(new Set(audit.entrances.map((item) => item.direction))).toEqual(
    new Set(["left", "right", "up", "down"]),
  );
  expect(audit.entrances.length).toBeGreaterThan(12);
  expect(new Set(audit.entrances.map((item) => item.index)).size).toBe(
    audit.entrances.length,
  );
  for (const entrance of audit.entrances) {
    expect(entrance.duration).toBe(
      page.viewportSize()!.width <= 700 ? 740 : 880,
    );
    expect(entrance.delay).toBeGreaterThanOrEqual(0);
    expect(entrance.delay).toBeLessThanOrEqual(180);
    expect(entrance.easing).toBe("cubic-bezier(0.22, 1, 0.36, 1)");
    expect(entrance.fill).toBe("backwards");
    expect(entrance.iterations).toBe(1);
    expect(entrance.frames.map((frame) => frame.opacity)).toEqual(["0", "1"]);
    const [x = 0, y = 0] = entrance.frames[0].translate
      .split(" ")
      .map(Number.parseFloat);
    if (entrance.direction === "left") expect(x).toBeLessThan(0);
    if (entrance.direction === "right") expect(x).toBeGreaterThan(0);
    if (entrance.direction === "up") expect(y).toBeGreaterThan(0);
    if (entrance.direction === "down") expect(y).toBeLessThan(0);
    expect(Math.abs(x)).toBeLessThanOrEqual(48);
    expect(Math.abs(y)).toBeLessThanOrEqual(28);
  }
  expect(audit.sampledFrames).toBeGreaterThan(0);
  expect(audit.overflow).toEqual([]);
  expect(audit.entrances.some((item) => item.delay > 0)).toBe(true);
  await page.evaluate(() => scrollTo({ top: 0, behavior: "instant" }));
  await visitContent(page);
  await nextFrame(page);
  expect(
    await page.evaluate(() => window.__homeRevealAudit.entrances.length),
  ).toBe(audit.entrances.length);
  await assertReadable(page);
  await expect(
    page.locator(".original-slideshow-hero [data-scroll-reveal]"),
  ).toHaveCount(0);
  expect(await page.evaluate(() => scrollX)).toBe(0);
});

test("a live reduced-motion change finishes an entrance and does not replay visible content on resume", async ({
  page,
}) => {
  await auditEntrances(page);
  await enter(page);
  const row = page.locator(".home-service-row").first();
  await row.evaluate((node) =>
    node.scrollIntoView({ block: "center", behavior: "instant" }),
  );
  await expect(row).toHaveAttribute("data-reveal-state", "running");
  await page.emulateMedia({ reducedMotion: "reduce" });
  await expect(page.getByTestId("industrial-home")).toHaveAttribute(
    "data-scroll-reveals",
    "reduced",
  );
  await settle(page);
  await assertReadable(page);
  for (const selector of [
    "#material-divisions",
    "#our-services",
    ".home-facts",
    "#quick-service",
  ]) {
    await page
      .locator(selector)
      .evaluate((node) => node.scrollIntoView({ behavior: "instant" }));
    await nextFrame(page);
    await settle(page);
  }
  const count = await page.evaluate(
    () => window.__homeRevealAudit.entrances.length,
  );
  await page.emulateMedia({ reducedMotion: "no-preference" });
  await expect(page.getByTestId("industrial-home")).toHaveAttribute(
    "data-scroll-reveals",
    "active",
  );
  await nextFrame(page);
  expect(
    await page.evaluate(() => window.__homeRevealAudit.entrances.length),
  ).toBe(count);
  await page.emulateMedia({ reducedMotion: "reduce" });
  await assertReadable(page);
});

test("the existing hero Pause control disables lower-page reveals and resumes unseen content", async ({
  page,
}) => {
  await auditEntrances(page);
  await enter(page);
  const hero = page.getByTestId("original-slideshow-hero");
  await hero
    .getByRole("button", { name: "Pause visual motion", exact: true })
    .click();
  await expect(page.getByTestId("industrial-home")).toHaveAttribute(
    "data-scroll-reveals",
    "paused",
  );
  for (const selector of [
    "#material-divisions",
    "#our-services",
    ".home-facts",
    "#quick-service",
  ]) {
    await page
      .locator(selector)
      .evaluate((node) => node.scrollIntoView({ behavior: "instant" }));
    await nextFrame(page);
  }
  expect(
    await page.evaluate(() => window.__homeRevealAudit.entrances.length),
  ).toBe(0);
  await assertReadable(page);
  await hero
    .getByRole("button", { name: "Resume visual motion", exact: true })
    .click();
  await expect(page.getByTestId("industrial-home")).toHaveAttribute(
    "data-scroll-reveals",
    "active",
  );
  const row = page.locator(".home-service-row").first();
  await row.evaluate((node) =>
    node.scrollIntoView({ block: "center", behavior: "instant" }),
  );
  await expect(row).toHaveAttribute("data-reveal-count", "1");
  // Interrupt in place: exercise the same control without scrolling back to the hero.
  await hero
    .getByRole("button", { name: "Pause visual motion", exact: true })
    .evaluate((node: HTMLButtonElement) => node.click());
  await expect(page.getByTestId("industrial-home")).toHaveAttribute(
    "data-scroll-reveals",
    "paused",
  );
  await settle(page);
  await assertReadable(page);
});

test("keyboard and pointer interaction settle moving content and preserve the real RFQ", async ({
  page,
}) => {
  let submissions = 0;
  await page.route("**/api/quote", async (route) => {
    submissions++;
    await route.abort();
  });
  await enter(page);
  const copy = page.locator(".home-quick-copy");
  await copy.evaluate((node) =>
    node.scrollIntoView({ block: "center", behavior: "instant" }),
  );
  await expect(copy).toHaveAttribute("data-reveal-state", "running");
  const trigger = copy.getByRole("link", {
    name: "Request a Quote",
    exact: true,
  });
  await trigger.focus();
  await expect(copy).toHaveAttribute("data-reveal-state", "revealed");
  await expect(copy).toHaveCSS("opacity", "1");
  await expect(copy).toHaveCSS("translate", "none");
  expect(await copy.evaluate((node) => node.getAnimations().length)).toBe(0);
  await page.keyboard.press("Enter");
  const dialog = page.getByRole("dialog", {
    name: "Request a Quote",
    exact: true,
  });
  await expect(dialog).toBeVisible();
  await expect(dialog.getByLabel("Material / product interest")).toHaveValue(
    "Rubber Products, Steel Products, Aluminium Products",
  );
  await page.keyboard.press("Escape");
  await expect(trigger).toBeFocused();
  await expect(trigger).toHaveAttribute("href", "/contact#quote");
  expect(submissions).toBe(0);

  await enter(page);
  const figure = page.locator(".home-contact-materials");
  await figure.evaluate((node) =>
    node.scrollIntoView({ block: "center", behavior: "instant" }),
  );
  await expect(figure).toHaveAttribute("data-reveal-state", "running");
  await figure.dispatchEvent("pointerdown", { pointerType: "touch" });
  await expect(figure).toHaveAttribute("data-reveal-state", "revealed");
  await expect(figure).toHaveCSS("opacity", "1");
  await expect(figure).toHaveCSS("translate", "none");
  expect(await figure.evaluate((node) => node.getAnimations().length)).toBe(0);
});

for (const failure of [
  "missing animation API",
  "animation throws",
  "observer never calls back",
] as const) {
  test(`${failure}: unenhanced content remains visible and interactive`, async ({
    page,
  }) => {
    await page.addInitScript((mode) => {
      if (mode === "missing animation API") {
        Object.defineProperty(Element.prototype, "animate", {
          configurable: true,
          value: undefined,
        });
      } else if (mode === "animation throws") {
        const nativeAnimate = Element.prototype.animate;
        Element.prototype.animate = function (frames, options) {
          if (this.matches("[data-scroll-reveal]"))
            throw new Error("Simulated unavailable animation");
          return nativeAnimate.call(this, frames, options);
        };
      } else {
        const NativeObserver = IntersectionObserver;
        window.IntersectionObserver = class extends NativeObserver {
          constructor(
            _callback: IntersectionObserverCallback,
            options?: IntersectionObserverInit,
          ) {
            super(() => {}, options);
          }
        };
      }
    }, failure);
    await page.goto("/");
    await expect(page.getByTestId("industrial-home")).toHaveAttribute(
      "data-scroll-reveals",
      failure === "missing animation API" ? "unsupported" : "active",
    );
    for (const selector of [
      "#who-we-are",
      "#material-divisions",
      "#what-we-do",
      "#our-services",
      ".home-facts",
      "#quick-service",
    ]) {
      await page
        .locator(selector)
        .evaluate((node) => node.scrollIntoView({ behavior: "instant" }));
      await nextFrame(page);
      await assertReadable(page);
    }
    const link = page.locator(".home-quick-quote");
    await link.focus();
    await expect(link).toBeFocused();
    await expect(link).toHaveAttribute("href", "/contact#quote");
    expect(
      await page.evaluate(() => document.documentElement.scrollWidth),
    ).toBeLessThanOrEqual(page.viewportSize()!.width + 1);
  });
}

test("native deep links arrive with readable headings and contact actions", async ({
  page,
}) => {
  for (const [fragment, selector] of [
    ["our-services", ".home-services-intro"],
    ["quick-service", ".home-quick-copy"],
  ]) {
    await enter(page, `/#${fragment}`);
    const content = page.locator(selector);
    await expect(content).toHaveCSS("opacity", "1");
    await expect(content).toHaveCSS("translate", "none");
    await expect(content.locator("h2")).toBeInViewport();
    expect(await content.evaluate((node) => node.getAnimations().length)).toBe(
      0,
    );
  }
});

test("resize and hidden-tab interruptions finish entrances without restarting them", async ({
  page,
}) => {
  await enter(page);
  const row = page.locator(".home-service-row").first();
  await row.evaluate((node) =>
    node.scrollIntoView({ block: "center", behavior: "instant" }),
  );
  await expect(row).toHaveAttribute("data-reveal-state", "running");
  const viewport = page.viewportSize()!;
  await page.setViewportSize({ ...viewport, height: viewport.height - 20 });
  await expect(row).toHaveAttribute("data-reveal-state", "revealed");
  await expect(row).toHaveCSS("opacity", "1");
  const copy = page.locator(".home-quick-copy");
  await copy.evaluate((node) =>
    node.scrollIntoView({ block: "center", behavior: "instant" }),
  );
  await expect(copy).toHaveAttribute("data-reveal-state", "running");
  await page.evaluate(() => {
    Object.defineProperty(document, "hidden", {
      configurable: true,
      get: () => true,
    });
    document.dispatchEvent(new Event("visibilitychange"));
  });
  await expect(copy).toHaveAttribute("data-reveal-state", "revealed");
  await settle(page);
  await page.evaluate(() => {
    delete (document as unknown as Record<string, unknown>).hidden;
    document.dispatchEvent(new Event("visibilitychange"));
  });
  await nextFrame(page);
  await expect(copy).toHaveAttribute("data-reveal-count", "1");
  await expect(copy).toHaveCSS("opacity", "1");
});

test("moving content stays inside all five target layouts on actual animation frames", async ({
  page,
}, info) => {
  test.skip(
    info.project.name !== "desktop",
    "Run the supplemental viewport matrix once.",
  );
  test.setTimeout(60000);
  await auditEntrances(page);
  for (const [width, height] of [
    [1440, 900],
    [768, 1024],
    [390, 844],
    [320, 844],
    [844, 390],
  ]) {
    await page.setViewportSize({ width, height });
    await enter(page);
    await visitContent(page);
    const audit = await page.evaluate(() => window.__homeRevealAudit);
    expect(audit.sampledFrames, `${width}px sampled motion`).toBeGreaterThan(0);
    expect(audit.overflow, `${width}px in-flight overflow`).toEqual([]);
    expect(new Set(audit.entrances.map((item) => item.direction))).toEqual(
      new Set(["left", "right", "up", "down"]),
    );
    await assertReadable(page);
  }
});
