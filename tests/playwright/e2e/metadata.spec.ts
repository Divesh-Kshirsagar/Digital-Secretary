import { test, expect } from '@playwright/test';

test.describe('Metadata Engine', () => {
  test.beforeEach(async ({ page }) => {
    const uniqueEmail = `testuser_${Date.now()}@example.com`;
    await page.goto('/register');
    await page.fill('input[type="text"]', 'Test User'); 
    await page.fill('input[type="email"]', uniqueEmail); 
    await page.fill('input[type="password"]', 'Password123!');
    await page.click('button[type="submit"]');
    
    // We get redirected to /dashboard -> /login because we aren't logged in yet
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

  test('can create a tag, create an entity, assign the tag, and view dependency graph', async ({ page }) => {
    // Click 'Projects' link in sidebar
    await page.getByRole('link', { name: 'Projects' }).click();
    await page.waitForURL('**/projects');
    
    // Click 'Create Project' button (since there are 0 projects initially)
    await page.getByRole('button', { name: 'Create Project' }).click();
    
    const projectName = `Tag Test Project ${Date.now()}`;
    await page.fill('input[name="name"]', projectName);
    await page.click('button[type="submit"]');
    
    await expect(page.getByText(projectName).first()).toBeVisible();

    // Navigate to the project settings to create a tag via project card dropdown
    await page.getByRole('button', { name: 'Open menu' }).first().click();
    await page.getByRole('menuitem', { name: 'Settings' }).click();
    
    // Click on Tags tab
    await page.getByRole('tab', { name: /Tags/i }).click();
    
    // Create a new Tag
    await page.getByPlaceholder('e.g., bug, feature').fill('Urgent');
    
    // For select element color - wait for the dialog/popover
    await page.click('button[role="combobox"]');
    await page.getByRole('option', { name: 'red' }).click();
    await page.getByRole('button', { name: 'Add Tag' }).click();
    
    // Ensure tag appears in list
    await expect(page.getByText('Urgent', { exact: true })).toBeVisible();

    // Navigate back to Workspace via Projects dashboard
    await page.getByRole('link', { name: 'Projects' }).click();
    await page.waitForURL('**/projects');
    await page.getByText(projectName).click();

    // 2. Create an Entity
    await page.getByRole('button', { name: 'New Entity' }).click();
    await page.fill('input[name="title"]', 'Test Metadata Entity');
    await page.click('button[type="submit"]:has-text("Create")');

    // 3. Inspect Entity & Add Tag
    await expect(page.getByText('Test Metadata Entity')).toBeVisible();
    
    await page.getByRole('button', { name: 'Add Tag' }).click();
    // Wait for popover
    await page.waitForSelector('[role="dialog"], .popover-content', { state: 'visible' });
    await page.getByRole('option', { name: 'Urgent' }).click();
    
    // The tag badge should now be visible in the inspector under tags
    await expect(page.locator('.space-y-2').getByText('Urgent').first()).toBeVisible();

    // 4. Open Dependency Graph Sidebar
    await page.getByRole('button', { name: 'View Dependency Graph' }).click();
    
    await expect(page.getByRole('dialog', { name: 'Dependency Graph' })).toBeVisible();
    await expect(page.locator('.react-flow')).toBeVisible();
  });
});
