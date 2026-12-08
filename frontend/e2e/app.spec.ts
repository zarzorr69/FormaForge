import { test, expect } from "@playwright/test";
test("health, responsive navigation, search and cached offline read", async ({
  page,
  context,
  request,
}, info) => {
  expect((await request.get("/api/health")).ok()).toBeTruthy();
  await page.goto("/");
  await expect(
    page.getByRole("heading", { name: "Knowledge is your strongest weapon." }),
  ).toBeVisible();
  await expect(page.locator(".item-card").first()).toBeVisible();
  await page.getByRole("textbox", { name: "Global search" }).fill("Serration");
  await expect(page.locator(".item-card").first()).toBeVisible();
  await expect(page.locator(".item-card").first()).toContainText("Serration");
  await page.locator(".item-card").first().click();
  await expect(
    page.getByRole("heading", { name: "Provenance & revisions" }),
  ).toBeVisible();
  if (info.project.name === "mobile")
    await page.getByRole("button", { name: "Open navigation" }).click();
  await page
    .getByRole("navigation")
    .getByRole("button", { name: "Synchronization" })
    .click();
  await expect(
    page.getByRole("heading", { name: "Individual source health" }),
  ).toBeVisible();
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= window.innerWidth,
    ),
  ).toBeTruthy();
  await page.screenshot({
    path: `test-results/${info.project.name}-sync.png`,
    fullPage: true,
  });
  if (info.project.name === "mobile")
    await page.getByRole("button", { name: "Open navigation" }).click();
  await page
    .getByRole("navigation")
    .getByRole("button", { name: "Overview" })
    .click();
  await expect(page.locator(".item-card").first()).toBeVisible();
  await page.evaluate(async () => {
    await navigator.serviceWorker.ready;
  });
  await page.reload();
  await expect(page.locator(".item-card").first()).toBeVisible();
  await page.screenshot({
    path: `test-results/${info.project.name}-overview.png`,
    fullPage: true,
  });
  await context.setOffline(true);
  await page.reload();
  await expect(
    page.getByText(/Offline — showing previously cached/),
  ).toBeVisible();
  await expect(page.locator(".item-card").first()).toBeVisible();
  await context.setOffline(false);
});
