import re, sys
x = open(sys.argv[1], encoding='utf8', errors='replace').read()
seen = []
for m in re.finditer(r'(?:text|content-desc)="([^"]+)"', x):
    v = m.group(1).strip()
    if v and v not in seen:
        seen.append(v)
for v in seen:
    print(v)
