// node shot.mjs <html|url> <png> <w> <h> [window]
// mode "window": только окно w×h, без fullPage (проверка «без прокрутки»)
// Удалённые адреса идут через прокси из browser.mjs, он не пускает браузер на непубличные адреса.
import { resolve } from 'node:path';
import { launch } from './browser.mjs';
const [,, src, out, w, h, mode] = process.argv;

const remote = /^https?:\/\//.test(src);
const { browser: b, close } = await launch(remote);
const p = await b.newPage({ viewport: { width: +w, height: +h }, deviceScaleFactor: 1 });
// networkidle у живых сайтов с аналитикой и сокетами может не наступить никогда
await p.goto(remote ? src : 'file://' + resolve(src), { waitUntil: remote ? 'load' : 'networkidle', timeout: 45000 });
await p.waitForTimeout(remote ? 2500 : 800);
await p.screenshot({ path: out, fullPage: mode !== 'window' }); await close();
