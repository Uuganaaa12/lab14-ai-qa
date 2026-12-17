import { test, expect } from '@playwright/test';
import { pathToFileURL } from 'url';
import path from 'path';

// demo файлыг file:// URL болгоно (зам дахь зай, кирилл үсгийг зөв кодлоно)
const pageUrl = (name: string) => pathToFileURL(path.resolve(__dirname, '..', name)).href;

// Аль хуудсыг шалгахаа орчны хувьсагчаар сольно:
//   DEMO=demo-v2.html npx playwright test
const DEMO = process.env.DEMO ?? 'demo-v1.html';

test(`id локатор — ${DEMO}`, async ({ page }) => {
  await page.goto(pageUrl(DEMO));
  await page.locator('#loginBtn').click();
});

// AI-iin sanal bolgoson lokator (prompts/ajil3.md). auth-form class zowhon v2-t baigaa tul v2-g shuud neene
test('self-healing локатор - demo-v2.html', async ({ page }) => {
  await page.goto(pageUrl('demo-v2.html'));
  const btn = page.locator('form.auth-form button[type="submit"]');
  await expect(btn).toHaveText('Нэвтрэх');
  await btn.click();
});

test(`семантик локатор - ${DEMO}`, async ({ page }) => {
  await page.goto(pageUrl(DEMO));
  await page.getByRole('button', { name: 'Нэвтрэх' }).click();
});
