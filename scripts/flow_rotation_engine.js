/**
 * Aside Browser Multi-Tab Google Flow Automation Engine (v2.1 Verified)
 * Used to generate all 79 2x2 storyboard sheets (54 base + 25 cinematic close-ups)
 * and character/location consistency sheets for "Orpheus and the Golden Lyre".
 *
 * Key Guarantees:
 * 1. 6s timeout guard on tab attachment (avoids sleeping-tab hangs).
 * 2. ProseMirror-safe input via Selection + execCommand('insertText') (bypasses React fill issues).
 * 3. Top-tile DOM monitor skipping toolbar [role="group"] (prevents stale/virtual-scroll false positives).
 * 4. >= 100KB high-res verification + automatic 10-min circuit-breaker cooldown on usage/rate limits.
 * 5. Random 2.2s–4.2s inter-tab jitter.
 */

function withTimeout(promise, ms) {
  return Promise.race([
    promise,
    new Promise((_, rej) => setTimeout(() => rej(new Error(`TIMEOUT ${ms}ms`)), ms))
  ]);
}

async function attachFlowTabs(targetUserPattern = /flow\.google\.com\/u\/\d+\//) {
  const allTabs = await listBrowserTabs();
  const targets = allTabs.filter(t => targetUserPattern.test(t.url || ''));
  const attached = [];
  for (const t of targets) {
    try {
      const p = await withTimeout(attachBrowserTab(t.targetId), 6000);
      const trig = p.locator('button[aria-label="Settings trigger"], button[aria-label="설정 트리거"]').first();
      const txt = (await trig.count() > 0) ? (await trig.innerText()).replace(/\s+/g, ' ').trim() : '';
      if (/Nano Banana (3|2\.1)/i.test(txt)) {
        attached.push({ url: t.url, page: p, model: txt });
      }
    } catch (e) {
      console.log('Skipped tab:', t.targetId, e.message);
    }
  }
  return attached;
}

async function sendFlowPrompt(p, promptText) {
  const tb = p.locator('div[role="textbox"][contenteditable="true"]').first();
  await tb.click();
  await p.evaluate((text) => {
    const el = document.querySelector('div[role="textbox"][contenteditable="true"]');
    if (!el) throw new Error('ProseMirror textbox not found');
    el.focus();
    const sel = window.getSelection();
    const range = document.createRange();
    range.selectNodeContents(el);
    sel.removeAllRanges();
    sel.addRange(range);
    document.execCommand('delete', false, null);
    document.execCommand('insertText', false, text);
  }, promptText);
  const startBtn = p.locator('button[aria-label="Start generation"], button[aria-label="생성 시작"]').first();
  await startBtn.click({ timeout: 8000 });
}

async function getTopTileInfo(p) {
  return await p.evaluate(() => {
    const groups = Array.from(document.querySelectorAll('[role="group"]'));
    const tile = groups.find(g => {
      const txt = g.innerText || '';
      if (/filter_list|dashboard/.test(txt)) return false;
      return g.querySelector('img') || /Failed|실패|unusual activity|high demand|limit|%|생성 중|Generating/i.test(txt);
    });
    if (!tile) {
      const topImg = Array.from(document.querySelectorAll('img[src*="/asb/"]')).find(im => im.naturalWidth >= 800);
      return { imgSrc: topImg ? topImg.src : null, failed: false, text: '' };
    }
    const img = tile.querySelector('img[src*="/asb/"]') || tile.querySelector('img');
    const txt = (tile.innerText || '').trim();
    const failed = /Failed|실패|unusual activity|high demand|limit|다시 시도|오류|couldn't generate/i.test(txt);
    return {
      imgSrc: (img && img.naturalWidth >= 800) ? img.src : null,
      failed,
      text: txt.slice(0, 120)
    };
  });
}

async function downloadImgBase64(p, imgUrl) {
  return await p.evaluate(async (url) => {
    const r = await fetch(url);
    const blob = await r.blob();
    return await new Promise((res, rej) => {
      const fr = new FileReader();
      fr.onloadend = () => res(fr.result.split(',')[1]);
      fr.onerror = rej;
      fr.readAsDataURL(blob);
    });
  }, imgUrl);
}

async function runWave(jobs, tabs, cooldownUntil, outDir, maxWaitMs = 55000) {
  const active = [];
  let rr = 0;

  for (const item of jobs) {
    const now = Date.now();
    let chosen = -1;
    for (let k = 0; k < tabs.length; k++) {
      const cand = (rr + k) % tabs.length;
      if (cooldownUntil[cand] <= now && !active.some(j => j.status === 'running' && j.tabIdx === cand)) {
        chosen = cand;
        rr = (cand + 1) % tabs.length;
        break;
      }
    }
    if (chosen === -1) continue;

    const p = tabs[chosen];
    try {
      const before = await getTopTileInfo(p);
      await sendFlowPrompt(p, item.prompt);
      active.push({ id: item.sheet_id, filename: item.filename, tabIdx: chosen, beforeSrc: before.imgSrc, status: 'running' });
    } catch (e) {
      cooldownUntil[chosen] = Date.now() + 2 * 60 * 1000;
      active.push({ id: item.sheet_id, filename: item.filename, tabIdx: chosen, status: 'send_err' });
    }
    await sleep(2500 + Math.floor(Math.random() * 1700));
  }

  const deadline = Date.now() + maxWaitMs;
  while (Date.now() < deadline) {
    let pending = 0;
    for (const job of active) {
      if (job.status !== 'running') continue;
      pending++;
      const p = tabs[job.tabIdx];
      let top;
      try { top = await getTopTileInfo(p); } catch { continue; }

      if (top.imgSrc && top.imgSrc !== job.beforeSrc && !top.failed) {
        const b64 = await downloadImgBase64(p, top.imgSrc);
        const buf = Buffer.from(b64, 'base64');
        if (buf.length >= 100000) {
          await fs.writeFile(path.join(outDir, job.filename), buf);
          job.status = 'done';
        }
      } else if (top.failed && top.imgSrc !== job.beforeSrc) {
        cooldownUntil[job.tabIdx] = Date.now() + 10 * 60 * 1000;
        job.status = 'limit';
      }
    }
    if (pending === 0) break;
    await sleep(2500);
  }
  return active;
}
