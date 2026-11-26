// Запись сайта в видео: прокрутка + проход мыши по первому экрану (3D часто реагирует на курсор).
// node record.mjs <url> <out.webm> [секунд=20]
// Окно браузера видимое: headless-Chromium не рисует WebGL (28.09.2026: таймауты скриншотов на 5/5 сайтов).
// Playwright: PW_PATH=<.../node_modules/playwright/index.mjs>, иначе голый импорт.
import { mkdtempSync, renameSync, readdirSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
const { chromium } = await import(process.env.PW_PATH || 'playwright');
const [,, url, out, secs = '20'] = process.argv;
const W = 1440, H = 900, dir = mkdtempSync(join(tmpdir(), 'rec-'));
const b = await chromium.launch({ headless: false });
const ctx = await b.newContext({ viewport: { width: W, height: H }, recordVideo: { dir, size: { width: W, height: H } } });
const p = await ctx.newPage();
try {
  await p.goto(url, { waitUntil: 'domcontentloaded', timeout: 60000 });
  const t0 = Date.now();
  await p.waitForLoadState('networkidle', { timeout: 45000 }).catch(() => {});  // прелоадеры 3D-сайтов идут до 20 с
  console.log(`загрузка ${((Date.now() - t0) / 1000).toFixed(1)} с`);
  await p.waitForTimeout(4000);                        // интро-анимация первого экрана
  for (let i = 0; i <= 20; i++) { await p.mouse.move(W * (0.15 + 0.035 * i), H * (0.35 + 0.3 * Math.sin(i / 3))); await p.waitForTimeout(60); }
  const end = Date.now() + (+secs - 6) * 1000;         // остаток после загрузки — плавная прокрутка
  while (Date.now() < end) { await p.mouse.wheel(0, 120); await p.waitForTimeout(150); }
} catch (e) { console.error('FAIL', url, e.message.split('\n')[0]); }
await ctx.close(); await b.close();
const f = readdirSync(dir).find(n => n.endsWith('.webm'));
if (f) { renameSync(join(dir, f), out); console.log(out); }
rmSync(dir, { recursive: true, force: true });
