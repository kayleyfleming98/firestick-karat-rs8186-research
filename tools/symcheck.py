import json, struct
from capstone import *

data = open(r'C:\analysis\kernel-rs8186.elf', 'rb').read()
KOFF = 0x1c0
KADDR = 0xffffffc010010000
KSIZE = 0x1d70054
seg = data[KOFF:KOFF + KSIZE]
syms = json.load(open(r'C:\analysis\kallsyms.json'))

# unique addrs sorted
items = sorted(set(syms.values()))
items = [v for v in items if KADDR <= v < KADDR + KSIZE]

md = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
md.detail = False

PROLOGUE = {'paciasp', 'bti', 'pacia1716', 'bti_c'}
good = mid = bad = 0
samples_mid = []
N = 400
for v in items[:N]:
    off = v - KADDR
    ins = list(md.disasm(seg[off:off + 4], v, count=1))
    if not ins:
        bad += 1
        continue
    i = ins[0]
    m = i.mnemonic
    if m in PROLOGUE or m.startswith('paci') or (m == 'stp' and 'x29' in i.op_str) or (m == 'sub' and 'sp, sp' in i.op_str) or m == 'nop' or m == 'hint' or m == 'bti':
        good += 1
    elif m in ('b', 'b.eq', 'b.ne', 'cbz', 'cbnz', 'tbz', 'tbnz', 'ret', 'blr'):
        mid += 1
        if len(samples_mid) < 15:
            samples_mid.append((hex(v), m, i.op_str))
    else:
        mid += 1
        if len(samples_mid) < 15:
            samples_mid.append((hex(v), m, i.op_str))

print('checked %d symbols: prologue-ish=%d branchy/other=%d bad=%d' % (N, good, mid, bad))
for s in samples_mid:
    print('  mid:', s)
