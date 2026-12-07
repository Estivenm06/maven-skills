#!/usr/bin/env node

/**
 * maven-cli.js
 * Fast, token-efficient CLI helper for Appen Maven Oberon Image Captioning tasks.
 * Avoids verbose playwright scripts and round-trips.
 *
 * Usage:
 *   node maven-cli.js status       - Returns JSON status (session, timer, remaining seconds, hasTask)
 *   node maven-cli.js capture      - Captures task image to a local PNG and prints image URL
 *   node maven-cli.js fill <json>  - Fills form fields ({ short, detailed, viewpoint, style, issue })
 *   node maven-cli.js validate    - Clicks Validate Captions and polls until final result (valid or issues)
 *   node maven-cli.js wait-submit  - Waits until 3-minute mark (remaining <= 120s) and clicks Submit
 *   node maven-cli.js skip         - Reports issue and skips current task
 *   node maven-cli.js release      - Releases session (e.g. at Session 20)
 *   node maven-cli.js start        - Clicks Start button on dashboard
 */

const { chromium } = require('/home/luigiwonka/.local/share/mise/installs/npm-playwright/1.64.1/node_modules/playwright');
const fs = require('fs');
const path = require('path');

const CDP_URL = 'http://localhost:9222';
const SCREENSHOT_PATH = '/tmp/maven_task.png';

async function getMavenPage() {
  const browser = await chromium.connectOverCDP(CDP_URL);
  for (const ctx of browser.contexts()) {
    for (const page of ctx.pages()) {
      if (page.url().includes('appen-maven')) {
        return { browser, page, frame: page.frames()[1] || page.frames()[0] };
      }
    }
  }
  await browser.close();
  throw new Error('Maven tab not found at ' + CDP_URL);
}

async function main() {
  const cmd = process.argv[2];
  if (!cmd) {
    console.error('Command required: status, capture, fill, validate, wait-submit, skip, release, start');
    process.exit(1);
  }

  const { browser, page, frame } = await getMavenPage();

  try {
    if (cmd === 'status') {
      const f0 = page.frames()[0];
      const body = await f0.innerText('body');
      const sessionMatch = body.match(/Session\s+(\d+)/i);
      const timerMatch = body.match(/REMAINING\s+(\d+):(\d+)/i);
      const session = sessionMatch ? parseInt(sessionMatch[1], 10) : null;
      let remainingSeconds = null;
      if (timerMatch) {
        remainingSeconds = parseInt(timerMatch[1], 10) * 60 + parseInt(timerMatch[2], 10);
      }
      const isDashboard = body.includes('All Projects') && body.includes('Oberon Captioning');
      console.log(JSON.stringify({
        session,
        timerText: timerMatch ? timerMatch[0] : null,
        remainingSeconds,
        isDashboard,
        url: page.url()
      }));
    } else if (cmd === 'capture') {
      const imgLocator = frame.locator('img[alt="Task Image"], .image-panel img');
      await imgLocator.screenshot({ path: SCREENSHOT_PATH });
      const imgSrc = await imgLocator.getAttribute('src');
      console.log(JSON.stringify({
        screenshotPath: SCREENSHOT_PATH,
        imgSrc
      }));
    } else if (cmd === 'fill') {
      const payload = JSON.parse(process.argv[3] || '{}');
      const { short, detailed, viewpoint = '', style = '', issue = 'N' } = payload;

      if (issue === 'Y') {
        await frame.check('#image_error_Y');
      } else {
        await frame.check('#image_error_N');
      }

      await frame.fill('#short_caption', short || '');
      await frame.fill('#detailed_caption', detailed || '');
      await frame.fill('#angle_viewpoint', viewpoint || '');

      if (style) {
        await frame.selectOption('#image_style_type', style);
      } else {
        await frame.selectOption('#image_style_type', '');
      }

      console.log(JSON.stringify({ success: true, shortWords: (short || '').trim().split(/\s+/).length, detailedWords: (detailed || '').trim().split(/\s+/).length }));
    } else if (cmd === 'validate') {
      await frame.click('#prompt_validate_btn');
      
      let finalState = null;
      for (let i = 0; i < 25; i++) {
        await page.waitForTimeout(1000);
        const st = await frame.evaluate(() => {
          const gate = document.getElementById('gate_status_msg')?.innerText || '';
          const isValidating = gate.includes('wait') || gate.includes('Validating') || gate.includes('duplicate');
          const isSuccess = gate.includes('valid') && !gate.includes('invalid') && !gate.includes('issues');
          const isError = gate.includes('invalid') || gate.includes('issues') || gate.includes('blocked');
          const errors = document.body.innerText.match(/INVALID[^\n]*/g) || [];
          const overrideList = document.getElementById('override_issue_list')?.innerText || '';
          return { gate, isValidating, isSuccess, isError, errors, overrideList };
        });

        if (!st.isValidating) {
          finalState = st;
          break;
        }
      }
      console.log(JSON.stringify(finalState || { error: 'Validation timed out' }));
    } else if (cmd === 'wait-submit') {
      const f0 = page.frames()[0];
      const timerMatch = (await f0.innerText('body')).match(/REMAINING\s+(\d+):(\d+)/i);
      if (timerMatch) {
        const remSecs = parseInt(timerMatch[1], 10) * 60 + parseInt(timerMatch[2], 10);
        if (remSecs > 120) {
          const waitTime = remSecs - 118;
          await page.waitForTimeout(waitTime * 1000);
        }
      }
      await frame.click('#submit-btn');
      console.log(JSON.stringify({ submitted: true }));
    } else if (cmd === 'skip') {
      const reportBtn = await page.$('button:has-text("Report")');
      if (reportBtn) {
        await reportBtn.click();
        await page.waitForTimeout(1000);
        const broken = await page.$('input[value*="Broken"], label:has-text("Broken or unresponsive applet")');
        if (broken) await broken.click();
        const submitReport = await page.$('button:has-text("Submit Report")');
        if (submitReport) await submitReport.click();
        await page.waitForTimeout(1500);
      }
      const skipBtn = await page.$('button:has-text("Skip")');
      if (skipBtn) await skipBtn.click();
      console.log(JSON.stringify({ skipped: true }));
    } else if (cmd === 'release') {
      const releaseBtn = await page.$('button:has-text("Release")');
      if (releaseBtn) {
        await releaseBtn.click();
        await page.waitForTimeout(2000);
      }
      console.log(JSON.stringify({ released: true }));
    } else if (cmd === 'start') {
      const startBtn = await page.$('button:has-text("Start")');
      if (startBtn) {
        await startBtn.click();
        await page.waitForTimeout(3000);
      }
      console.log(JSON.stringify({ started: true }));
    }
  } finally {
    await browser.close();
  }
}

main().catch(err => {
  console.error(JSON.stringify({ error: err.message }));
  process.exit(1);
});
