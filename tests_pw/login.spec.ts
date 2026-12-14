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

// Ажил 3: AI-ийн санал болгосон self-healing локатор (demo-v2 дээр #loginBtn алга).
// AI санал: шинэ DOM-д товч нь class="btn btn-primary", form class="auth-form",
// type="submit" хэвээр. Хамгийн тогтвортой нь семантик үүрэг боловч "засвар" болгож
// бүтцэд суурилсан CSS локатор санал болгов: form.auth-form button[type="submit"].
test('self-healing локатор — demo-v2', async ({ page }) => {
  await page.goto(pageUrl('demo-v2.html'));
  await page.locator('form.auth-form button[type="submit"]').click();
});

// Ажил 3: семантик локатор — v1, v2 хоёуланд нь ижил ажиллана (DEMO-гоор солино).
test(`семантик локатор (getByRole) — ${DEMO}`, async ({ page }) => {
  await page.goto(pageUrl(DEMO));
  await page.getByRole('button', { name: 'Нэвтрэх' }).click();
});
