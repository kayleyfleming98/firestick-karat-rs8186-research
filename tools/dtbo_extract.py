import struct, sys, os

src = r'C:\analysis\firmware\RS8186-extracted\images\dtbo.img'
outdir = r'C:\analysis\dtbo'
os.makedirs(outdir, exist_ok=True)

d = open(src,'rb').read()
magic = struct.unpack('>I', d[:4])[0]
print(f'magic=0x{magic:08x}')
assert magic == 0xd7b7ab1e, 'not dtbo table'
total, hsize, esize, ecount, eoff, psize, reserved = struct.unpack('>7I', d[4:32])
print(f'total={total} hdr={hsize} entry_size={esize} count={ecount} entries_off={eoff} page={psize}')
base = ((hsize + psize - 1)//psize)*psize
for i in range(ecount):
    e = eoff + i*esize
    dtsize, dtoff, dtid, dtrev = struct.unpack('>4I', d[e:e+16])
    blob = d[dtoff:dtoff+dtsize]
    fn = os.path.join(outdir, f'dtbo_{i}_id{dtid}_rev{dtrev}.dtb')
    open(fn,'wb').write(blob)
    print(f'entry {i}: size={dtsize} id={dtid} rev={dtrev} fdt_magic={blob[:4].hex()} -> {fn}')
