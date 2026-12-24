"""检查并复制成品：python publish.py [id…]（不写就是全部）。只复制 mesh.json、mesh.bin、*.dds；清掉多余文件，但保留 Unity 的 .meta"""
import json, os, shutil, struct, sys, glob
S, D = 'D:/Unity/_work/props/hd', os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'Assets', 'StreamingAssets', 'hd')); ids = sys.argv[1:] or [f'herd_{i}' for i in range(19)] + ['loot_0', 'loot_1', 'loot_2', 'loot_bag', 'loot_star']; tot = 0
for i in ids:
    j = json.load(open(f'{S}/{i}/mesh.json', encoding='utf-8')); need = {'mesh.json', 'mesh.bin'} | {m[k] for m in j['mats'] for k in 'cnme' if m.get(k)}; bad = [f for f in need if not os.path.exists(f'{S}/{i}/{f}')]; assert not bad, (i, bad)
    L = [sum(p['lods'][min(k, len(p['lods']) - 1)]['t'] // 3 for p in j['parts']) for k in range(2 if i.startswith('herd') else 1)]; tex = {}; mb = 0
    for f in sorted(need):
        if f.endswith('.dds'): b = open(f'{S}/{i}/{f}', 'rb').read(32); h, w = struct.unpack('<II', b[12:20]); tex.setdefault(w, []).append(f[:-4]); mb += os.path.getsize(f'{S}/{i}/{f}') / 1e6
    os.makedirs(f'{D}/{i}', exist_ok=True); [os.remove(f'{D}/{i}/{f}') for f in os.listdir(f'{D}/{i}') if f not in need and not (f.endswith('.meta') and f[:-5] in need)]; [shutil.copy(f'{S}/{i}/{f}', f'{D}/{i}/{f}') for f in need]; tot += mb
    print(i, '三角形', L, '部件', [(p['name'], [l['t'] // 3 for l in p['lods']]) for p in j['parts']], '贴图', {k: len(v) for k, v in tex.items()}, f'{mb:.0f} MB', '发光' if any(m.get('emissive') for m in j['mats']) else '')
print('合计贴图', round(tot), 'MB')
