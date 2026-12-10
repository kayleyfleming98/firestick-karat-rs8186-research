import re, os, glob, sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', 'extracted')
rows = []
for rc in glob.glob(os.path.join(ROOT, '**', '*.rc'), recursive=True):
    try:
        txt = open(rc, encoding='utf8', errors='replace').read()
    except Exception:
        continue
    rel = os.path.relpath(rc, ROOT).replace(os.sep, '/')
    part, inner = rel.split('/', 1)
    # display path: mount-point style
    if part == 'system':
        display = '/' + inner                      # SAR: image root == /
    else:
        display = '/' + part + '/' + inner         # vendor->/vendor/..., product->/product/...
    for m in re.finditer(r'^service\s+(\S+)\s+(\S+)(.*?)(?=^service\s|^on\s|\Z)', txt, re.M | re.S):
        name, binary, body = m.group(1), m.group(2), m.group(3)
        cls = re.search(r'class\s+(\S+)', body)
        user = re.search(r'user\s+(\S+)', body)
        secl = re.search(r'seclabel\s+(\S+)', body)
        caps = re.search(r'capabilities\s+(.+)', body)
        dis = bool(re.search(r'^\s*disabled\s*$', body, re.M))
        rows.append((name, binary,
                     cls.group(1) if cls else '',
                     user.group(1) if user else '',
                     secl.group(1) if secl else '',
                     caps.group(1).strip() if caps else '',
                     'yes' if dis else '',
                     display))

rows.sort(key=lambda r: (r[0], r[7]))
hdr = """# Init service inventory — karat / RS8186.3977N

Every `service` block parsed from the init .rc files extracted out of the
system/vendor/product images (see FIRMWARE-MAP.md for the SAR layout).

Notes:
- The same service name can appear in several files: factory_init.rc,
  meta_init.rc etc. are MTK boot-mode variants — only one set runs per boot.
- `disabled` = declared but only started by a property/event trigger.
- seclabel shows the SELinux domain where declared (blank = inherits).
- Paths are device-absolute (SAR root = system image root).

| service | binary | class | user | seclabel | capabilities | disabled | rc file |
|---|---|---|---|---|---|---|---|
"""
lines = [hdr]
for r in rows:
    lines.append('| ' + ' | '.join(x.replace('|', '/') for x in r) + ' |')
out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(__file__), '..', 'SERVICE-INVENTORY.md')
open(out, 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
print(len(rows), 'rows')
