// node shot.mjs <html|url> <png> <w> <h> [window]
// mode "window": только окно w×h, без fullPage (проверка «без прокрутки»)
// Headless только chrome-headless-shell из ~/.cache/puppeteer: Chrome.app перехватывает клик по Dock.
// Playwright: PW_PATH=<.../node_modules/playwright/index.mjs>, иначе голый импорт.
import { readdirSync, existsSync } from 'node:fs';
import { homedir } from 'node:os';
import { join, resolve } from 'node:path';
import { lookup } from 'node:dns';
import net from 'node:net';
import http from 'node:http';
const { chromium } = await import(process.env.PW_PATH || 'playwright');
const [,, src, out, w, h, mode] = process.argv;

const root = join(homedir(), '.cache/puppeteer/chrome-headless-shell');
const shell = existsSync(root) && readdirSync(root).filter(v => !v.startsWith('.')).sort().reverse()
  .map(v => readdirSync(join(root, v)).filter(d => d.startsWith('chrome-headless-shell-')).map(d => join(root, v, d, 'chrome-headless-shell'))).flat()
  .find(existsSync);
if (!shell) { console.error(`нет chrome-headless-shell в ${root}: npx @puppeteer/browsers install chrome-headless-shell`); process.exit(1); }

// Удалённые адреса приходят из чужой разметки галерей. Проверка хоста до goto не спасает от редиректа
// и DNS-ребайндинга на localhost, а page.route не видит редиректы. Поэтому браузер ходит в сеть только
// через этот прокси: он сам резолвит имя, отказывает непубличным адресам и соединяется с проверенным IP.
// Запросы шлёт сам браузер, поэтому антиботы видят обычный Chrome, а не Node.
const V4_BLOCKED = [['0.0.0.0', 8], ['10.0.0.0', 8], ['100.64.0.0', 10], ['127.0.0.0', 8], ['169.254.0.0', 16],
  ['172.16.0.0', 12], ['192.0.0.0', 24], ['192.0.2.0', 24], ['192.168.0.0', 16], ['198.18.0.0', 15],
  ['198.51.100.0', 24], ['203.0.113.0', 24], ['224.0.0.0', 4], ['240.0.0.0', 4]];
const v4num = ip => ip.split('.').reduce((n, o) => n * 256 + +o, 0);
function v6words(ip) {
  const [head, tail] = ip.split('::');
  const part = s => (s ? s.split(':') : []).flatMap(x => x.includes('.')
    ? [((v4num(x) >>> 16) & 0xffff).toString(16), (v4num(x) & 0xffff).toString(16)] : [x]);
  const a = part(head), b = tail === undefined ? [] : part(tail);
  return [...a, ...Array(8 - a.length - b.length).fill('0'), ...b].map(x => parseInt(x, 16));
}
function isPublic(ip) {
  ip = ip.split('%')[0];
  if (net.isIP(ip) === 4) return !V4_BLOCKED.some(([n, bits]) => (v4num(ip) >>> (32 - bits)) === (v4num(n) >>> (32 - bits)));
  if (net.isIP(ip) !== 6) return false;
  const x = v6words(ip);
  if (x.slice(0, 5).every(v => v === 0) && (x[5] === 0xffff || x[5] === 0))  // ::ffff:a.b.c.d, ::a.b.c.d, ::, ::1
    return x[5] === 0xffff && isPublic(`${x[6] >> 8}.${x[6] & 255}.${x[7] >> 8}.${x[7] & 255}`);
  if (x[0] === 0x64 && x[1] === 0xff9b) return false;  // NAT64
  if ((x[0] & 0xfe00) === 0xfc00 || (x[0] & 0xffc0) === 0xfe80 || (x[0] & 0xff00) === 0xff00) return false;
  if (x[0] === 0x2001 && x[1] === 0xdb8) return false;
  return (x[0] & 0xe000) === 0x2000;  // глобальный юникаст 2000::/3
}
function safeLookup(host, opts, cb) {
  lookup(host.replace(/^\[|\]$/g, ''), { all: true }, (err, addrs) => {
    if (err) return cb(err);
    if (!addrs.length || !addrs.every(a => isPublic(a.address))) return cb(new Error(`непубличный адрес у ${host}`));
    return opts.all ? cb(null, addrs) : cb(null, addrs[0].address, addrs[0].family);
  });
}
function startProxy() {
  const proxy = http.createServer((req, res) => {  // обычный http: в req.url абсолютный адрес
    let u;
    try { u = new URL(req.url); } catch { res.writeHead(400).end(); return; }
    if (u.protocol !== 'http:') { res.writeHead(400).end(); return; }
    const headers = { ...req.headers }; delete headers['proxy-connection'];
    // Node не вызывает lookup для IP-литерала, поэтому адрес проверяется здесь, до соединения.
    safeLookup(u.hostname, {}, (err, addr) => {
      if (err) { res.writeHead(403).end(); return; }
      const up = http.request({ host: addr, port: u.port || 80, path: u.pathname + u.search, method: req.method, headers },
        r => { res.writeHead(r.statusCode, r.rawHeaders); r.pipe(res); });
      up.on('error', () => { if (!res.headersSent) res.writeHead(403); res.end(); });
      req.pipe(up);
    });
  });
  proxy.on('connect', (req, sock, head) => {  // https и wss
    const m = /^\[?([^\]]+?)\]?:(\d+)$/.exec(req.url);
    sock.on('error', () => {});
    if (!m) { sock.end('HTTP/1.1 400 Bad Request\r\n\r\n'); return; }
    safeLookup(m[1], {}, (err, addr) => {
      if (err) { sock.end('HTTP/1.1 403 Forbidden\r\n\r\n'); return; }
      const up = net.connect(+m[2], addr, () => {
        sock.write('HTTP/1.1 200 Connection Established\r\n\r\n');
        if (head.length) up.write(head);
        up.pipe(sock); sock.pipe(up);
      });
      up.on('error', () => sock.destroy());
      sock.on('close', () => up.destroy());
    });
  });
  return new Promise(ok => proxy.listen(0, '127.0.0.1', () => ok(proxy)));
}

const remote = /^https?:\/\//.test(src);
const proxy = remote ? await startProxy() : null;
// <-loopback> снимает встроенное исключение Chromium: иначе localhost шёл бы мимо прокси.
const b = await chromium.launch({ executablePath: shell, ...(proxy && {
  proxy: { server: `http://127.0.0.1:${proxy.address().port}` }, args: ['--proxy-bypass-list=<-loopback>'] }) });
const p = await b.newPage({ viewport: { width: +w, height: +h }, deviceScaleFactor: 1 });
// networkidle у живых сайтов с аналитикой и сокетами может не наступить никогда
await p.goto(remote ? src : 'file://' + resolve(src), { waitUntil: remote ? 'load' : 'networkidle', timeout: 45000 });
await p.waitForTimeout(remote ? 2500 : 800);
await p.screenshot({ path: out, fullPage: mode !== 'window' }); await b.close();
proxy?.close();
