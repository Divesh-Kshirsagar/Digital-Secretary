import { test, expect } from '@playwright/test';

test.describe('Projects', () => {
  test.beforeEach(async ({ page }) => {
    const uniqueEmail = `testuser_${Date.now()}@example.com`;
    await page.goto('/register');
    await page.fill('input[type="text"]', 'Test User'); 
    await page.fill('input[type="email"]', uniqueEmail); 
    await page.fill('input[type="password"]', 'Password123!');
    await page.click('button[type="submit"]');
    await page.waitForURL('**/dashboard');
  });

  test('can create a project', async ({ page }) => {
    // Navigate to projects dashboard
    await page.goto('/projects');
    
    // Click 'New Project' button
    await page.getByRole('button', { name: /New Project/i }).click();
    
    // Fill out the dialog form
    const projectName = `Test Project ${Date.now()}`;
    await page.fill('input[name="name"]', projectName);
    
    // Submit
    await page.click('button[type="submit"]');
    
    // Should be redirected to project settings or see it in the list
    await expect(page.getByText(projectName).first()).toBeVisible();
  });
});
