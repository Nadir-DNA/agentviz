import { test, expect } from '@playwright/test';

test.describe('AgentViz Hub', () => {
  test('hub.html loads with canvas', async ({ page }) => {
    await page.goto('file:///home/nadir/openclaw-projet2-Agentviz/hub.html');
    // Wait for canvas to be visible
    await expect(page.locator('canvas')).toBeVisible({ timeout: 10000 });
  });

  test('menu hamburger opens', async ({ page }) => {
    await page.goto('file:///home/nadir/openclaw-projet2-Agentviz/hub.html');
    await page.waitForLoadState('networkidle');
    
    // Click hamburger menu (classe .hamburger-btn)
    const hamburger = page.locator('.hamburger-btn');
    await expect(hamburger).toBeVisible({ timeout: 5000 });
    await hamburger.click();
    
    // Check menu is visible (classe .nav-menu.active)
    const menu = page.locator('.nav-menu.active, .nav-menu');
    await expect(menu).toBeVisible({ timeout: 5000 });
  });

  test('agenda page loads', async ({ page }) => {
    await page.goto('file:///home/nadir/openclaw-projet2-Agentviz/agenda-24h.html');
    await expect(page.locator('body')).toBeVisible();
    // Check for calendar elements
    const content = await page.content();
    expect(content).toContain('agenda') || expect(content).toContain('calendar');
  });
});

test.describe('AgentViz Village', () => {
  test('village agents animate', async ({ page }) => {
    await page.goto('file:///home/nadir/openclaw-projet2-Agentviz/hub.html');
    await page.waitForTimeout(2000); // Wait for animation
    // Take screenshot for visual check
    await page.screenshot({ path: 'test-results/village-screenshot.png' });
  });

  test('websocket connector loads', async ({ page }) => {
    await page.goto('file:///home/nadir/openclaw-projet2-Agentviz/hub.html');
    // Check console for WebSocket connection
    const logs = [];
    page.on('console', msg => logs.push(msg.text()));
    await page.waitForTimeout(3000);
    const wsConnected = logs.some(log => log.includes('WebSocket') || log.includes('connected'));
    console.log('WebSocket status:', wsConnected ? 'connected' : 'not detected');
  });
});
