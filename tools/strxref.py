import struct, sys

ELF = r'C:\analysis\kernel-rs8186.elf'
data = open(ELF, 'rb').read()
KOFF = 0x1c0
KADDR = 0xffffffc010010000
KSIZE = 0x1d70054
seg = data[KOFF:KOFF + KSIZE]

def va(off): return KADDR + off

def find_all(needle):
    out = []
    i = 0
    while True:
        i = seg.find(needle, i)
        if i < 0: break
        out.append(i)
        i += 1
    return out

def q(off): return struct.unpack_from('<Q', seg, off)[0]

name = sys.argv[1] if len(sys.argv) > 1 else 'ashmem'
needle = name.encode() + b'\x00'
strs = find_all(needle)
print('string "%s" occurrences: %d' % (name, len(strs)))
for so in strs[:20]:
    sva = va(so)
    refs = find_all(struct.pack('<Q', sva))
    print('  str@0x%x  refs=%d %s' % (sva, len(refs),
          ' '.join('0x%x' % va(r) for r in refs[:8])))
