// node shot.mjs <html|url> <png> <w> <h> [window]
// mode "window": только окно w×h, без fullPage (проверка «без прокрутки»)
// Headless только chrome-headless-shell из ~/.cache/puppeteer: Chrome.app перехватывает клик по Dock.
// Playwright: PW_PATH=<.../node_modules/playwright/index.mjs>, иначе голый импорт.
import { readdirSync, existsSync } from 'node:fs';
import { homedir } from 'node:os';
import { join, resolve } from 'node:path';
const { chromium } = await import(process.env.PW_PATH || 'playwright');
const [,, src, out, w, h, mode] = process.argv;

const root = join(homedir(), '.cache/puppeteer/chrome-headless-shell');
const shell = existsSync(root) && readdirSync(root).filter(v => !v.startsWith('.')).sort().reverse()
  .map(v => readdirSync(join(root, v)).filter(d => d.startsWith('chrome-headless-shell-')).map(d => join(root, v, d, 'chrome-headless-shell'))).flat()
  .find(existsSync);
if (!shell) { console.error(`нет chrome-headless-shell в ${root}: npx @puppeteer/browsers install chrome-headless-shell`); process.exit(1); }

const remote = /^https?:\/\//.test(src);
const b = await chromium.launch({ executablePath: shell });
const p = await b.newPage({ viewport: { width: +w, height: +h }, deviceScaleFactor: 1 });
// networkidle у живых сайтов с аналитикой и сокетами может не наступить никогда
await p.goto(remote ? src : 'file://' + resolve(src), { waitUntil: remote ? 'load' : 'networkidle', timeout: 45000 });
await p.waitForTimeout(remote ? 2500 : 800);
await p.screenshot({ path: out, fullPage: mode !== 'window' }); await b.close();
