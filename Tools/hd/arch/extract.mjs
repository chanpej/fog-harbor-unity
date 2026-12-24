// 把网页版的城市生成代码复制一份、插桩、跑一遍，导出门窗、墙体、屋顶清单（坐标仍是网页版：z 与 Unity 相反）
// 用法：node extract.mjs <网页版目录> <工作目录>
import { createRequire } from 'node:module'; import fs from 'node:fs'; import path from 'node:path'; import { pathToFileURL } from 'node:url';
const [src, work] = process.argv.slice(2), req = createRequire(path.join(src, 'package.json')), dir = path.join(work, 'extract'), sim = path.join(dir, 'sim');
fs.mkdirSync(sim, { recursive: true }); for (const f of fs.readdirSync(path.join(src, 'src/sim'))) fs.copyFileSync(path.join(src, 'src/sim', f), path.join(sim, f));
let t = fs.readFileSync(path.join(sim, 'world.ts'), 'utf8'); const sub = (a, b) => { if (!t.includes(a)) throw new Error('插桩点不存在：' + a); t = t.replace(a, b); };
sub('  private rnd() {', '  readonly rec: { houses: any[]; wins: any[]; halls: any[]; arches: any[] } = { houses: [], wins: [], halls: [], arches: [] }; private cur: any = null;\n  private rnd() {');
sub("trim = 0x8f887a;\n", "trim = 0x8f887a; const R: any = this.cur = { id: this.rec.houses.length, x, z, w, d, floors, f, open, ends, m, c, G, H, wins: [], chim: [], door: null }; this.rec.houses.push(R);\n");
sub("this.deco('plank', 0x3f2f26, x - w * 0.24, 0, zz, 1.25, 2.55, 0.12);", "R.door = [x - w * 0.24, zz]; this.deco('plank', 0x3f2f26, x - w * 0.24, 0, zz, 1.25, 2.55, 0.12);");
sub("const rh = d * (0.36 + this.rnd() * 0.16);", "const rh = d * (0.36 + this.rnd() * 0.16); R.rh = rh;");
sub("const cx = x + e * w * 0.36;", "const cx = x + e * w * 0.36; R.chim.push([cx, z - f * 1.2]);");
sub("this.smoke.push({ x: cx, y: H + rh + 2.1, z: z - f * 1.2, s: 0.6 }); }\n  }", "this.smoke.push({ x: cx, y: H + rh + 2.1, z: z - f * 1.2, s: 0.6 }); }\n  this.cur = null; }");
sub("lit: boolean, side = false) { ", "lit: boolean, side = false) { const Q = { x, y, z, w, h, lit, side }; if (this.cur) this.cur.wins.push(Q); else this.rec.wins.push(Q); ");
sub("const T = 0.45, H = b.h;\n", "const T = 0.45, H = b.h; this.rec.halls.push({ ...b, house: this.cur?.id ?? -1 });\n");
sub("const ry = alongX ? Math.PI / 2 : 0;", "const ry = alongX ? Math.PI / 2 : 0; this.rec.arches.push({ x, z, alongX });");
fs.writeFileSync(path.join(sim, 'world.ts'), t);
fs.writeFileSync(path.join(sim, '_run.ts'), `import RAPIER from '@dimforge/rapier3d-compat'; import fs from 'node:fs'; import { World } from './world'; await RAPIER.init(); const things: any[] = []; for (const k of ['carriage', 'cart', 'stack', 'casks', 'stall', 'column', 'cargo', 'monument', 'lowWall', 'arch', 'cathedral', 'manor', 'works', 'graveyard', 'park', 'square', 'market', 'harbor', 'house', 'rows', 'tree']) { const P: any = World.prototype, f = P[k]; P[k] = function (...a: any[]) { const r = { k, a, p: [this.parts.length, 0], q: [this.props.length, 0] }; f.apply(this, a); r.p[1] = this.parts.length; r.q[1] = this.props.length; things.push(r); }; } const w = new World(); fs.writeFileSync(process.argv[2], JSON.stringify({ ...w.rec, things, parts: w.parts, props: w.props, lamps: w.lamps, pads: w.pads, trees: w.trees, loot: w.loot, extracts: w.extracts }));`);
const vite = await import(pathToFileURL(req.resolve('vite')).href.replace(/index\.cjs$/, 'dist/node/index.js')); try { fs.symlinkSync(path.join(src, 'node_modules'), path.join(dir, 'node_modules'), 'junction'); } catch { }
await vite.build({ root: dir, configFile: false, logLevel: 'warn', build: { ssr: path.join(sim, '_run.ts'), outDir: path.join(dir, 'out'), emptyOutDir: true, minify: false } });
const f = fs.readdirSync(path.join(dir, 'out')).find(x => /\.m?js$/.test(x)); process.argv[2] = path.join(work, 'city.json'); await import(pathToFileURL(path.join(dir, 'out', f)).href); console.log('已导出', process.argv[2]);
