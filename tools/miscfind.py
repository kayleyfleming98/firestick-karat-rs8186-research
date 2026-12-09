import struct, sys

data = open(r'C:\analysis\kernel-rs8186.elf', 'rb').read()
KOFF = 0x1c0
KADDR = 0xffffffc010010000   # elf-space base
KTRUE = 0xffffffc010000000   # stored-pointer base
KSIZE = 0x1d70054
seg = data[KOFF:KOFF + KSIZE]

def elfva(seg_off): return KADDR + seg_off
def trueva(seg_off): return KTRUE + seg_off

def find_all_q(v):
    n = struct.pack('<Q', v)
    out = []
    i = 0
    while True:
        i = seg.find(n, i)
        if i < 0: break
        out.append(i); i += 1
    return out

def q(seg_off):
    return struct.unpack_from('<Q', seg, seg_off)[0]

# name string candidates (elf-space vaddrs of "ashmem\0" etc found earlier)
for str_elf in [0xffffffc011585112, 0xffffffc0114bb0a2]:
    stored = str_elf - 0x10000
    hits = find_all_q(stored)
    print('str elf=0x%x stored=0x%x -> %d refs' % (str_elf, stored, len(hits)))
    for h in hits:
        print('  ref at seg 0x%x (true 0x%x):' % (h, trueva(h)))
        for d in range(-16, 72, 8):
            off = h + d
            if 0 <= off < len(seg) - 8:
                val = q(off)
            else:
                val = 0
            tag = ''
            if 0xffffffc010000000 <= val < 0xffffffc012000000:
                tag = ' PTR?'
            print('    %+4d: 0x%016x%s' % (d, val, tag))
