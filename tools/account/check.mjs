// node tools/account/check.mjs <path to playwright> [folder for screenshots]
import {createRequire} from 'node:module';
import assert from 'node:assert/strict';
import path from 'node:path';
import {start, CODE, RETURN_CODE} from './standin.mjs';
const {chromium} = createRequire(import.meta.url)(path.resolve(process.argv[2])), shots = process.argv[3];
const browser = await chromium.launch({channel: 'msedge'});

async function visit(options, width, work) {
  const server = await start(options), context = await browser.newContext({viewport: {width, height: 900}, locale: 'en-US'}), page = await context.newPage(), problems = [];
  // The provider's page sends the browser back with the outcome after the #, as the server does.
  await context.route(/accounts\.google\.com|appleid\.apple\.com/, (route) => {
    const id = new URL(route.request().url()).searchParams.get('state');
    const end = options.mailed ? `challenge_id=${id}&mailed=1` : options.declined ? 'error=declined' : `challenge_id=${id}&code=${RETURN_CODE}`;
    return route.fulfill({status: 302, headers: {Location: `${server.url}#${end}`}});
  });
  page.on('console', (m) => { if (m.type() === 'error' && !/status of (401|403|503)/.test(m.text())) problems.push(m.text()); });
  page.on('pageerror', (e) => problems.push(String(e)));
  await page.goto(server.url);
  const shot = async (name) => {
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), name + ' overflows');
    if (shots) await page.screenshot({path: path.join(shots, `account-${name}-${width}.png`), fullPage: true});
  };
  try { await work(page, server, shot, context); assert.deepEqual(problems, []); } finally { await context.close(); server.close(); }
}
const code = async (page, value) => { await page.fill('#digits', value); await page.click('#code-form button'); };
const flows = {
  'email, wrong code, reload, sign out': [{}, 1280, async (page, server, shot) => {
    await page.locator('#start').waitFor(); await shot('start');
    await page.click('#email-form button'); await page.getByText('Enter your full email address.').waitFor();
    await page.fill('#email', 'Someone@Example.org'); await page.press('#email', 'Enter');
    await page.getByText('We sent a code to someone@example.org').waitFor(); await shot('code');
    await code(page, '111111'); await page.getByText('That code is wrong').waitFor();
    await code(page, CODE); await page.locator('#account').waitFor(); await shot('signed-in');
    assert.equal(await page.textContent('#methods'), 'Email code');
    assert.equal(await page.locator('#devices li').count(), 2); assert.equal(await page.locator('#devices b').count(), 0);
    assert.deepEqual(await page.evaluate(() => [localStorage.length, sessionStorage.length, document.cookie]), [0, 0, '']);
    await page.reload(); await page.locator('#account').waitFor();
    await page.click('[data-action=sign-out]:visible'); await page.locator('#start').waitFor();
    await page.reload(); await page.locator('#start').waitFor();
    assert.deepEqual(server.seen.refused, ['invalid_session', 'invalid_code', 'invalid_session']);
  }],
  'Apple, then delete': [{}, 390, async (page, server, shot) => {
    await page.locator('#start').waitFor(); await shot('start');
    await page.click('[data-provider=apple]'); await page.locator('#account').waitFor(); await shot('signed-in');
    assert.ok(!page.url().includes('code='));
    await page.click('[data-action=ask-delete]'); assert.equal(server.seen.deleted, false); await shot('delete');
    await page.click('[data-action=delete]'); await page.locator('#deleted').waitFor(); await shot('deleted');
    assert.ok(server.seen.deleted && await page.isVisible('#apple-left'));
  }],
  'Google, address already has an account': [{mailed: true}, 390, async (page, server, shot) => {
    await page.click('[data-provider=google]'); await page.getByText('we emailed you a code').waitFor(); await shot('code-provider');
    await code(page, CODE); await page.locator('#account').waitFor();
    assert.ok(!page.url().includes('#'));
  }],
  'Google, declined': [{declined: true}, 1280, async (page) => {
    await page.click('[data-provider=google]'); await page.getByText('That sign-in did not work').waitFor();
    assert.ok(await page.isVisible('#start'));
  }],
  'delete after ten minutes': [{stale: true}, 390, async (page, server) => {
    await page.fill('#email', 'someone@example.org'); await page.press('#email', 'Enter'); await page.locator('#code').waitFor();
    await code(page, CODE); await page.locator('#account').waitFor();
    await page.click('[data-action=ask-delete]'); await page.click('[data-action=delete]');
    await page.getByText('sign in again first').waitFor(); assert.equal(server.seen.deleted, false);
  }],
  'provider not set up': [{unset: ['google']}, 390, async (page, server, shot) => {
    await page.click('[data-provider=google]'); await page.getByText('not available yet').waitFor();
    assert.ok(await page.isVisible('#start')); await shot('unavailable');
  }],
};
const results = await Promise.allSettled(Object.values(flows).map((flow) => visit(...flow)));
results.forEach((r, i) => console.log(r.status === 'fulfilled' ? 'Passed' : 'FAILED', Object.keys(flows)[i], r.reason?.message || ''));
await browser.close();
process.exitCode = results.some((r) => r.status === 'rejected') ? 1 : 0;
