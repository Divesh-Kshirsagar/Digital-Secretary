import { test, expect } from '@playwright/test';

test.describe('Organizations', () => {
  test.beforeEach(async ({ page }) => {
    const uniqueEmail = `testuser_${Date.now()}@example.com`;
    await page.goto('/register');
    await page.fill('input[type="text"]', 'Test User'); 
    await page.fill('input[type="email"]', uniqueEmail); 
    await page.fill('input[type="password"]', 'Password123!');
    await page.click('button[type="submit"]');
    
    await page.waitForURL('**/login');
    
    // Log in
    await page.fill('input[type="email"]', uniqueEmail);
    await page.fill('input[type="password"]', 'Password123!');
    await page.click('button[type="submit"]');

    await page.waitForURL('**/dashboard');
  });

  test('can create an organization', async ({ page }) => {
    // Navigate to new organization page using the button on dashboard
    await page.getByRole('button', { name: 'Create Organization' }).click();
    await page.waitForURL('**/organizations/new');
    
    // Fill out the form
    const orgName = `Test Org ${Date.now()}`;
    await page.fill('input[placeholder*="Acme Corp"]', orgName);
    
    // Submit
    await page.click('button[type="submit"]');
    
    // Should be redirected to dashboard or org settings
    // Wait for the new URL
    await page.waitForURL('**/dashboard');
    
    // The org switcher should eventually contain the new org
    // This is hard to test directly without knowing the exact UI, 
    // but assuming there is an element showing the org name
    await expect(page.getByText(orgName).first()).toBeVisible();
  });
});
