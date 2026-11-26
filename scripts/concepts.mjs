// node concepts.mjs <out_dir> <n> <запрос>...
// Карточки витрин дизайнеров под бриф: на каждый запрос до n шотов Dribbble (UI, веб, бренд) и до n карточек Cosmos
// (графика и настроение). Каждая карточка снимается отдельно, поэтому реклама и баннеры ленты на лист не попадают.
// Разметка снята 26.11.2026; если площадка дала 0 карточек при открытой странице, сверь селекторы в PLATFORMS.
import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { launch } from './browser.mjs';
const [,, out, n, ...queries] = process.argv;

const PLATFORMS = {
  dribbble: {
    url: q => `https://dribbble.com/search/${encodeURIComponent(q.trim().toLowerCase().replace(/\s+/g, '-'))}`,
    card: 'div.shot2-item:has(a[href*="/shots/"])',  // у рекламной карточки нет ссылки на /shots/
    thumb: '.shot2-item-thumbnail',
    link: async c => new URL(await c.locator('a[href*="/shots/"]').first().getAttribute('href'), 'https://dribbble.com').href,
  },
  cosmos: {  // у карточки нет своей ссылки, адрес в листе ведёт на выдачу
    url: q => `https://www.cosmos.so/search/${encodeURIComponent(q.trim())}`,
    card: 'button:has(img[src*="cdn.cosmos.so"])',
    thumb: 'img',
    link: async () => null,
  },
};

mkdirSync(join(out, 'shots'), { recursive: true });
const { browser, close } = await launch(true);
const found = [], seen = new Set();
for (const q of queries) for (const [name, pf] of Object.entries(PLATFORMS)) {
  const listing = pf.url(q);
  const page = await browser.newPage({ viewport: { width: 1440, height: 1600 }, deviceScaleFactor: 2 });
  let got = 0;
  try {
    await page.goto(listing, { waitUntil: 'load', timeout: 45000 });
    await page.waitForTimeout(6000);  // Dribbble собирает сетку скриптом: через 2,5 с карточки ещё пустые
    // Баннер cookies и липкая шапка иначе ложатся поверх карточки на её снимке.
    await page.evaluate(() => document.querySelectorAll('body *').forEach(el => {
      if (['fixed', 'sticky'].includes(getComputedStyle(el).position)) el.style.display = 'none'; }));
    const cards = page.locator(pf.card);
    const total = await cards.count();
    for (let i = 0; i < total && got < +n; i++) {
      const c = cards.nth(i), img = c.locator('img').first();
      const link = (await pf.link(c)) || listing;
      const key = link === listing ? await img.getAttribute('src') : link;
      if (seen.has(key)) continue;
      await c.scrollIntoViewIfNeeded();
      await page.waitForFunction(el => el.complete && el.naturalWidth > 1, await img.elementHandle(), { timeout: 6000 }).catch(() => {});
      const file = join(out, 'shots', `${String(found.length + 1).padStart(2, '0')}.png`);
      await c.locator(pf.thumb).first().screenshot({ path: file, timeout: 15000 });
      seen.add(key); got++;
      found.push({ n: found.length + 1, platform: name, query: q, url: link, listing, title: (await img.getAttribute('alt')) || '' });
    }
  } catch (e) { console.error(`${name} ${listing}: ${e.message.split('\n')[0]}`); }
  console.error(`${name.padEnd(9)} ${String(got).padStart(3)} карточек  ${listing}`);
  await page.close();
}
writeFileSync(join(out, 'concepts.json'), JSON.stringify(found, null, 1));
await close();
