import { expect, test } from "@playwright/test";

let errors: string[];
test.beforeEach(async ({ page }) => {
  errors = [];
  page.on("pageerror", (error) => errors.push(error.message));
});
test.afterEach(() => expect(errors, "Application runtime errors").toEqual([]));

test("the service ledger retains its layout and disclosed drawing with reduced motion", async ({
  page,
}) => {
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto("/");
  const section = page.locator("#our-services");
  await section.scrollIntoViewIfNeeded();
  await expect(section).toHaveAttribute("data-design", "service-ledger");
  const rows = section.locator(".home-service-row");
  await expect(rows).toHaveCount(3);
  await expect(rows.locator("h3")).toHaveText([
    "Customization",
    "Quality Assurance",
    "Door Delivery",
  ]);
  const bounds = await rows.evaluateAll((nodes) =>
    nodes.map((node) => {
      const box = node.getBoundingClientRect();
      return { x: box.x, y: box.y, bottom: box.bottom, width: box.width };
    }),
  );
  for (let index = 1; index < bounds.length; index++) {
    expect(Math.abs(bounds[index].x - bounds[0].x)).toBeLessThan(1);
    expect(bounds[index].y).toBeGreaterThanOrEqual(
      bounds[index - 1].bottom - 1,
    );
    expect(Math.abs(bounds[index].width - bounds[0].width)).toBeLessThan(1);
  }
  const drawing = section.locator(".home-service-blueprint");
  await expect(drawing.locator("svg")).toHaveAttribute("aria-hidden", "true");
  await expect(drawing.locator("figcaption")).toContainText(
    "NOT A PRODUCTION DRAWING",
  );
  if (page.viewportSize()!.width > 900) await expect(drawing).toBeVisible();
  else await expect(drawing).not.toBeVisible();
  await expect(rows.locator("h3").first()).toHaveCSS(
    "font-family",
    /Inter Variable/,
  );
});

test("technical facts keep their fixed values and phone layout with reduced motion", async ({
  page,
}) => {
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto("/");
  const section = page.locator(".home-facts");
  await section.scrollIntoViewIfNeeded();
  await expect(section).toHaveAttribute("data-design", "technical-facts");
  await expect(section.locator("dd")).toHaveText(["20+", "03", "Coimbatore"]);
  const bounds = await section
    .locator(".home-facts-grid > div")
    .evaluateAll((nodes) =>
      nodes.map((node) => {
        const box = node.getBoundingClientRect();
        return { x: box.x, y: box.y, right: box.right, width: box.width };
      }),
    );
  expect(Math.abs(bounds[0].y - bounds[1].y)).toBeLessThan(1);
  expect(bounds[1].x).toBeGreaterThan(bounds[0].x);
  if (page.viewportSize()!.width <= 700) {
    expect(bounds[2].y).toBeGreaterThan(bounds[0].y);
    expect(Math.abs(bounds[2].x - bounds[0].x)).toBeLessThan(1);
    expect(Math.abs(bounds[2].right - bounds[1].right)).toBeLessThan(1);
  } else {
    expect(Math.abs(bounds[2].y - bounds[0].y)).toBeLessThan(1);
  }
  await page.locator("#quick-service").scrollIntoViewIfNeeded();
  for (const selector of ["#our-services", ".home-facts", "#quick-service"]) {
    expect(
      await page
        .locator(selector)
        .evaluate((node) => node.getAnimations({ subtree: true }).length),
    ).toBe(0);
  }
  await expect(page.locator("canvas")).toHaveCount(0);
});

test("the project desk quote is keyboard-operable, restores focus and never submits on opening", async ({
  page,
}) => {
  let submissions = 0;
  await page.route("**/api/quote", async (route) => {
    submissions++;
    await route.abort();
  });
  await page.goto("/");
  const section = page.locator("#quick-service");
  await expect(section).toHaveAttribute("data-design", "project-desk");
  const trigger = section.getByRole("link", {
    name: "Request a Quote",
    exact: true,
  });
  await trigger.focus();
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
  await expect(
    section.getByRole("link", { name: "Get in touch", exact: true }),
  ).toHaveAttribute("href", "/contact");
  await expect(section.locator(".home-contact-rubber-note")).toHaveText(
    "RUBBER / ILLUSTRATIVE",
  );
  expect(submissions).toBe(0);
});
