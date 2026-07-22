import { test, expect } from '@playwright/test';
import { randomUUID } from 'crypto';

test('Check billing settings current plan', async ({ page }) => {
  const email = `test_${randomUUID()}@example.com`;
  const password = 'TestPassword123!';

  // Use the API directly for registration to avoid UI timeouts
  const response = await page.request.post('/api/v1/auth/register', {
    data: {
      email,
      password,
      name: 'Test User'
    }
  });
  
  await page.goto('/login');
  await page.fill('input[name="email"]', email);
  await page.fill('input[name="password"]', password);
  await page.click('button[type="submit"]');

  await page.waitForURL('**/dashboard');
  
  // Go to billing
  await page.goto('/settings/billing');

  // Wait for the h1 to appear indicating the page loaded
  await page.waitForSelector('h1:has-text("Billing")');
  await page.waitForTimeout(2000);

  // Dump the text of the Current Plan h2
  const text = await page.locator('h2').first().textContent();
  console.log('CURRENT PLAN TEXT:', text);
  
  // Dump the full HTML of the page
  const html = await page.content();
  const fs = require('fs');
  fs.writeFileSync('billing_page_dump.html', html);
});
