import { test, expect } from '@playwright/test';

test.describe('Projects', () => {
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
    
    // Create organization (button on dashboard)
    await page.getByRole('button', { name: 'Create Organization' }).click();
    await page.waitForURL('**/organizations/new');
    
    const orgName = `Test Org ${Date.now()}`;
    await page.getByLabel('Organization name').fill(orgName);
    await page.click('button[type="submit"]');
    await page.waitForURL('**/dashboard');
    await expect(page.getByText(orgName).first()).toBeVisible();
  });

  test('can create a project', async ({ page }) => {
    // Navigate to projects dashboard via sidebar
    await page.getByRole('link', { name: 'Projects' }).click();
    await page.waitForURL('**/projects');
    
    // Click 'Create Project' button (since there are 0 projects initially)
    await page.getByRole('button', { name: 'Create Project' }).click();
    
    // Fill out the dialog form
    const projectName = `Test Project ${Date.now()}`;
    await page.fill('input[name="name"]', projectName);
    
    // Submit
    await page.click('button[type="submit"]');
    
    // Should be redirected to project settings or see it in the list
    await expect(page.getByText(projectName).first()).toBeVisible();
  });
});
