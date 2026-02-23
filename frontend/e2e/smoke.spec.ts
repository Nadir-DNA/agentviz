import { test, expect } from '@playwright/test';

test.describe('AgentViz Frontend', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('/');
  });

  test('has correct title', async ({ page }) => {
    await expect(page).toHaveTitle(/AgentViz/);
  });

  test('displays agent cards', async ({ page }) => {
    // Wait for agents to load via WebSocket
    await page.waitForTimeout(2000);
    
    // Check for agent cards
    const agentCards = await page.locator('.agent-card').count();
    expect(agentCards).toBeGreaterThan(0);
  });

  test('navigation works', async ({ page }) => {
    // Check navigation links exist
    await expect(page.locator('nav')).toBeVisible();
    
    // Vérifier le lien de navigation (s'il existe)
    const links = await page.locator('nav a').count();
    if (links > 0) {
      await expect(page.locator('nav a').first()).toBeVisible();
    }
  });

  test('WebSocket connection indicator', async ({ page }) => {
    // Check connection status indicator
    await expect(page.locator('.connection-status')).toBeVisible({ timeout: 5000 });
  });

  test('responsive layout', async ({ page }) => {
    // Test mobile viewport
    await page.setViewportSize({ width: 375, height: 667 });
    await page.reload();
    await page.waitForTimeout(1000);
    
    // Check that content is still visible
    await expect(page.locator('main')).toBeVisible();
  });
});
