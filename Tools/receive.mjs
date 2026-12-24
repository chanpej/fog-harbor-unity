// 接收网页版导出的数据，写进 Unity 工程。用法：node receive.mjs
import { createServer } from 'node:http'; import { mkdirSync, writeFileSync, readFileSync } from 'node:fs'; import { dirname, resolve, sep } from 'node:path';
const root = resolve(import.meta.dirname, '../Assets');
createServer((q, r) => { r.setHeader('Access-Control-Allow-Origin', '*'); r.setHeader('Access-Control-Allow-Headers', '*'); if (q.method === 'OPTIONS') return r.end();
  if (q.method === 'GET') { r.setHeader('Content-Type', 'text/javascript'); return r.end(readFileSync(resolve(import.meta.dirname, 'export.js'))); }
  const f = resolve(root, '.' + decodeURIComponent(q.url)); if (!f.startsWith(root + sep)) { r.statusCode = 403; return r.end(); } const b = []; q.on('data', d => b.push(d)).on('end', () => { mkdirSync(dirname(f), { recursive: true }); const d = Buffer.concat(b); writeFileSync(f, d); console.log(f, d.length); r.end('ok'); }); }).listen(7788, '127.0.0.1', () => console.log('ready'));
setTimeout(() => process.exit(), 30 * 60e3);
