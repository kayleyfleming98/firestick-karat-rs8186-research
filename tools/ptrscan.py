import json, struct, sys

ELF = r'C:\analysis\kernel-rs8186.elf'
KSYM = r'C:\analysis\kallsyms.json'
KOFF = 0x1c0
KADDR = 0xffffffc010010000   # vmlinux-to-elf base (0x10000 too high)
KSIZE = 0x1d70054
DELTA = -0x10000             # stored pointers use true base ...0000000

data = open(ELF, 'rb').read()[KOFF:KOFF + KSIZE]
syms = json.load(open(KSYM))

def vaddr(name):
    cands = [(n, v) for n, v in syms.items()
             if n.split('$')[0] == name and 'cfi_jt' not in n]
    if not cands:
        return None
    cands.sort(key=lambda x: x[1])
    return cands[0][1]

targets = {}
for name in sys.argv[1:]:
    v = vaddr(name)
    if v is None:
        print('MISSING', name)
    else:
        targets[name] = v + DELTA
        print('%-40s stored=0x%x' % (name, v + DELTA))

print('\n== pointer hits ==')
for name, v in targets.items():
    needle = struct.pack('<Q', v)
    hits = []
    i = 0
    while True:
        i = data.find(needle, i)
        if i < 0:
            break
        hits.append(i)
        i += 1
    print('%-40s %d hits: %s' % (name, len(hits),
          ' '.join('0x%x' % (KADDR + DELTA + h) for h in hits[:24])))
