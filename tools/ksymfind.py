import json, re, sys
s = json.load(open(r'C:\analysis\kallsyms.json'))
pats = sys.argv[1:]
for pat in pats:
    rx = re.compile(pat)
    hits = [(n, v) for n, v in s.items() if rx.search(n) and 'cfi_jt' not in n]
    hits.sort(key=lambda x: x[1])
    for n, v in hits[:12]:
        print('0x%x  %s' % (v, n[:80]))
    if not hits:
        print('(none for %s)' % pat)
    print('---')
